from __future__ import annotations

import asyncio
import hashlib
import logging
import time
from typing import Awaitable, Callable

def generate_entra_id(agent_name: str, run_id: str) -> str:
    raw = f"swarmforge-{agent_name}-{run_id}"
    hash = hashlib.sha256(raw.encode()).hexdigest()[:12]
    return f"sf-{agent_name.lower()}-{hash}"

from app.agents import ExecutorAgent, PlannerAgent, PresenterAgent, ResearchAgent, ValidatorAgent
from app.agents.base import AgentContext, AgentResult
from app.config import Settings
from app.core.events import EventBus
from app.demo_scenarios import get_scenario
from app.llm import LLMClient
from app.models import (
    AgentName,
    EvidenceNote,
    PlanStep,
    RiskItem,
    StartSwarmRequest,
    SwarmEvent,
    SwarmState,
    utc_now,
)
from app.storage import SQLiteSwarmStorage

logger = logging.getLogger(__name__)


class SwarmOrchestrator:
    def __init__(
        self,
        settings: Settings,
        storage: SQLiteSwarmStorage,
        event_bus: EventBus,
        llm: LLMClient,
    ):
        self.settings = settings
        self.storage = storage
        self.event_bus = event_bus
        self.llm = llm
        self.planner = PlannerAgent()
        self.researcher = ResearchAgent()
        self.executor = ExecutorAgent()
        self.validator = ValidatorAgent()
        self.presenter = PresenterAgent()

    async def create_run(self, request: StartSwarmRequest) -> SwarmState:
        scenario = get_scenario(request.scenarioId)
        goal = scenario.goal if scenario and request.demoMode else request.goal
        scenarioId = request.scenarioId if request.demoMode else None
        state = SwarmState(goal=goal, demoMode=request.demoMode, scenarioId=scenarioId)
        for name, trace in state.agents.items():
            trace.entraAgentId = generate_entra_id(name, state.id)
        self.storage.save_state(state)
        await self._emit(
            state,
            "run.created",
            "Orchestrator received the goal and initialized the shared task state.",
        )
        asyncio.create_task(self.run(state.id))
        return state

    async def retry(self, run_id: str, reason: str | None = None) -> SwarmState | None:
        state = self.storage.get_state(run_id)
        if not state:
            return None

        state.status = "reworking"
        state.reworkCount += 1
        state.validatorFindings = [reason or "Manual retry requested from the dashboard."]
        for agent in [AgentName.research, AgentName.executor, AgentName.validator, AgentName.presenter]:
            trace = state.agents[agent.value]
            trace.status = "pending"
            trace.summary = ""
            trace.completedAt = None
        self.storage.save_state(state)
        await self._emit(state, "run.reworking", "Manual retry queued a new validation pass.")
        asyncio.create_task(self._run_rework(state.id, state.validatorFindings))
        return state

    async def run(self, run_id: str) -> None:
        state = self.storage.get_state(run_id)
        if not state:
            return

        started = time.perf_counter()
        scenario = get_scenario(state.scenarioId)

        try:
            state.status = "running"
            self.storage.save_state(state)
            await self._emit(state, "run.started", "Swarm execution started.")

            planner_result = await self._execute_agent(
                state,
                AgentName.planner,
                lambda ctx: self.planner.run(ctx, self.llm),
                scenario=scenario,
            )
            state = self.storage.get_state(run_id) or state
            self._apply_planner(state, planner_result)
            self.storage.save_state(state)

            await asyncio.gather(
                self._run_research_phase(state.id),
                self._run_executor_phase(state.id),
            )

            state = self.storage.get_state(run_id) or state
            await self._validate_with_rework(state, scenario)

            state = self.storage.get_state(run_id) or state
            presenter_result = await self._execute_agent(
                state,
                AgentName.presenter,
                lambda ctx: self.presenter.run(ctx, self.llm),
                scenario=scenario,
            )
            state = self.storage.get_state(run_id) or state
            self._apply_presenter(state, presenter_result)
            state.executionTimeMs = int((time.perf_counter() - started) * 1000)
            state.status = "completed"
            self.storage.save_state(state)
            await self._emit(
                state,
                "run.completed",
                "SwarmForge completed the verified decision packet.",
            )
        except Exception as exc:
            logger.exception("Swarm run failed.")
            failed_state = self.storage.get_state(run_id) or state
            failed_state.status = "failed"
            failed_state.executionTimeMs = int((time.perf_counter() - started) * 1000)
            self.storage.save_state(failed_state)
            await self._emit(failed_state, "run.failed", f"Swarm run failed: {exc}")

    async def _run_research_phase(self, run_id: str, feedback: list[str] | None = None) -> None:
        state = self.storage.get_state(run_id)
        if not state:
            return
        scenario = get_scenario(state.scenarioId)
        result = await self._execute_agent(
            state,
            AgentName.research,
            lambda ctx: self.researcher.run(ctx, self.llm),
            scenario=scenario,
            feedback=feedback or [],
            reworking=bool(feedback),
        )
        state = self.storage.get_state(run_id) or state
        self._apply_research(state, result)
        self.storage.save_state(state)
        await self._emit(state, "agent.completed", "Research artifacts merged into shared state.", AgentName.research)

    async def _run_executor_phase(self, run_id: str, feedback: list[str] | None = None) -> None:
        state = self.storage.get_state(run_id)
        if not state:
            return
        scenario = get_scenario(state.scenarioId)
        result = await self._execute_agent(
            state,
            AgentName.executor,
            lambda ctx: self.executor.run(ctx, self.llm),
            scenario=scenario,
            feedback=feedback or [],
            reworking=bool(feedback),
        )
        state = self.storage.get_state(run_id) or state
        self._apply_executor(state, result)
        self.storage.save_state(state)
        await self._emit(state, "agent.completed", "Execution workstreams merged into shared state.", AgentName.executor)

    async def _validate_with_rework(self, state: SwarmState, scenario) -> None:
        while True:
            state.status = "validating"
            self.storage.save_state(state)
            validator_result = await self._execute_agent(
                state,
                AgentName.validator,
                lambda ctx: self.validator.run(ctx, self.llm),
                scenario=scenario,
            )
            state = self.storage.get_state(state.id) or state
            state.validationPasses += 1
            self._apply_validator(state, validator_result)
            self.storage.save_state(state)

            passed = bool(validator_result.artifacts.get("passed"))
            if passed:
                await self._emit(state, "validation.passed", "Validator approved the decision packet.")
                return

            await self._emit(
                state,
                "validation.failed",
                "Validator blocked approval and generated targeted rework instructions.",
            )
            if state.reworkCount >= self.settings.max_rework_loops:
                return

            feedback = list(validator_result.artifacts.get("reworkInstructions", []))
            state.status = "reworking"
            state.reworkCount += 1
            state.validatorFindings = feedback
            self.storage.save_state(state)
            await self._emit(state, "run.reworking", "ResearchAgent and ExecutorAgent are reworking in parallel.")
            await asyncio.gather(
                self._run_research_phase(state.id, feedback),
                self._run_executor_phase(state.id, feedback),
            )
            state = self.storage.get_state(state.id) or state

    async def _run_rework(self, run_id: str, feedback: list[str]) -> None:
        state = self.storage.get_state(run_id)
        if not state:
            return
        scenario = get_scenario(state.scenarioId)
        await asyncio.gather(
            self._run_research_phase(run_id, feedback),
            self._run_executor_phase(run_id, feedback),
        )
        state = self.storage.get_state(run_id) or state
        await self._validate_with_rework(state, scenario)
        state = self.storage.get_state(run_id) or state
        presenter_result = await self._execute_agent(
            state,
            AgentName.presenter,
            lambda ctx: self.presenter.run(ctx, self.llm),
            scenario=scenario,
        )
        state = self.storage.get_state(run_id) or state
        self._apply_presenter(state, presenter_result)
        state.status = "completed"
        self.storage.save_state(state)
        await self._emit(state, "run.completed", "Retry completed and the decision packet was refreshed.")

    def _get_agent_instance(self, agent: AgentName):
        if agent == AgentName.planner:
            return self.planner
        elif agent == AgentName.research:
            return self.researcher
        elif agent == AgentName.executor:
            return self.executor
        elif agent == AgentName.validator:
            return self.validator
        elif agent == AgentName.presenter:
            return self.presenter
        raise ValueError(f"Unknown agent: {agent}")

    async def _execute_agent(
        self,
        state: SwarmState,
        agent: AgentName,
        runner: Callable[[AgentContext], Awaitable[AgentResult]],
        scenario=None,
        feedback: list[str] | None = None,
        reworking: bool = False,
    ) -> AgentResult:
        state = self.storage.get_state(state.id) or state
        trace = state.agents[agent.value]
        if not trace.entraAgentId:
            trace.entraAgentId = generate_entra_id(agent.value, state.id)
        trace.status = "reworking" if reworking else "running"
        trace.startedAt = utc_now()
        trace.completedAt = None
        trace.iteration += 1
        state = self._save_agent_trace(state, agent)
        await self._emit(state, "agent.started", f"{agent.value} started.", agent)

        try:
            result = await runner(AgentContext(state=state, scenario=scenario, feedback=feedback or []))
            state = self.storage.get_state(state.id) or state
            trace.status = "completed"
            trace.completedAt = utc_now()
            trace.summary = result.summary
            trace.confidence = result.confidence
            trace.artifacts = result.artifacts
            try:
                agent_instance = self._get_agent_instance(agent)
                trace.identity = agent_instance.get_identity().to_dict()
            except Exception as e:
                logger.warning(f"Failed to attach identity for agent {agent.value}: {e}")
            state = self._save_agent_trace(state, agent, trace)
            await self._emit(state, "agent.completed", result.summary, agent)
            return result
        except Exception:
            state = self.storage.get_state(state.id) or state
            trace.status = "failed"
            trace.completedAt = utc_now()
            try:
                agent_instance = self._get_agent_instance(agent)
                trace.identity = agent_instance.get_identity().to_dict()
            except Exception as e:
                logger.warning(f"Failed to attach identity for agent {agent.value}: {e}")
            state = self._save_agent_trace(state, agent, trace)
            await self._emit(state, "agent.failed", f"{agent.value} failed.", agent)
            raise

    def _save_agent_trace(
        self,
        state: SwarmState,
        agent: AgentName,
        trace=None,
    ) -> SwarmState:
        latest = self.storage.get_state(state.id) or state
        latest.agents[agent.value] = trace or state.agents[agent.value]
        self.storage.save_state(latest)
        return latest

    def _apply_planner(self, state: SwarmState, result: AgentResult) -> None:
        state.plan = [PlanStep.model_validate(step) for step in result.artifacts.get("plan", [])]
        state.risks = [RiskItem.model_validate(risk) for risk in result.artifacts.get("risks", [])]
        state.confidence = max(state.confidence, result.confidence * 0.75)

    def _apply_research(self, state: SwarmState, result: AgentResult) -> None:
        by_id = {note.id: note for note in state.evidence}
        for note in result.artifacts.get("evidence", []):
            evidence = EvidenceNote.model_validate(note)
            by_id[evidence.id] = evidence
        state.evidence = list(by_id.values())
        state.confidence = max(state.confidence, result.confidence * 0.82)

    def _apply_executor(self, state: SwarmState, result: AgentResult) -> None:
        if result.artifacts.get("plan"):
            state.plan = [PlanStep.model_validate(step) for step in result.artifacts["plan"]]
        state.nextActions = result.artifacts.get("nextActions", state.nextActions)
        state.confidence = max(state.confidence, result.confidence * 0.86)

    def _apply_validator(self, state: SwarmState, result: AgentResult) -> None:
        findings = result.artifacts.get("findings", [])
        state.validatorFindings = findings
        state.confidence = max(state.confidence, float(result.artifacts.get("score", result.confidence)))

    def _apply_presenter(self, state: SwarmState, result: AgentResult) -> None:
        state.finalSummary = result.artifacts.get("finalSummary", "")
        state.decisionPacketMarkdown = result.artifacts.get("decisionPacketMarkdown", "")
        state.nextActions = result.artifacts.get("nextActions", state.nextActions)
        state.confidence = max(state.confidence, result.confidence)

    async def _emit(
        self,
        state: SwarmState,
        event_type: SwarmEvent.model_fields["type"].annotation,
        message: str,
        agent: AgentName | None = None,
    ) -> None:
        await self.event_bus.publish(
            SwarmEvent(
                runId=state.id,
                type=event_type,
                agent=agent,
                message=message,
                payload={"state": state.model_dump(mode="json")},
            )
        )
