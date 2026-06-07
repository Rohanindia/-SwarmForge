from __future__ import annotations

from copy import deepcopy

from app.agents.base import AgentContext, AgentResult, BaseAgent, clamp
from app.llm import LLMClient
from app.models import AgentName, PlanStep


class ExecutorAgent(BaseAgent):
    name = AgentName.executor

    async def run(self, context: AgentContext, llm: LLMClient) -> AgentResult:
        fallback = self._fallback(context)
        response = await llm.complete_json(
            system_prompt=(
                "You are ExecutorAgent. Convert the plan into operational workstreams. "
                "Return JSON with plan, nextActions, summary, confidence."
            ),
            user_prompt=(
                f"Goal: {context.state.goal}\n"
                f"Current plan: {[step.model_dump(mode='json') for step in context.state.plan]}\n"
                f"Evidence count: {len(context.state.evidence)}\n"
                f"Validator feedback: {context.feedback or 'none'}"
            ),
            fallback=fallback,
        )

        raw_plan = response.get("plan", fallback.get("plan", []))
        plan_dicts = [s for s in raw_plan if isinstance(s, dict)]

        try:
            plan = [PlanStep.model_validate(step) for step in plan_dicts] if plan_dicts else [
                PlanStep.model_validate(step) for step in fallback["plan"]
            ]
        except (ValueError, KeyError, TypeError):
            plan = [PlanStep.model_validate(step) for step in fallback["plan"]]

        raw_actions = response.get("nextActions", fallback.get("nextActions", []))
        next_actions = [a for a in raw_actions if isinstance(a, str)] or fallback["nextActions"]

        confidence = clamp(float(response.get("confidence", fallback["confidence"])))

        return AgentResult(
            summary=response.get("summary", fallback["summary"]),
            confidence=confidence,
            artifacts={
                "plan": [step.model_dump(mode="json") for step in plan],
                "nextActions": next_actions,
            },
        )

    def _fallback(self, context: AgentContext) -> dict:
        plan = [deepcopy(step) for step in context.state.plan]
        reworked = bool(context.feedback)

        if reworked:
            for step in plan:
                if "ValidatorAgent" not in step.owner:
                    step.successCriteria.append("Validator feedback has an explicit owner and proof artifact.")
                if step.id in {"step-2", "step-3", "step-4"}:
                    step.actions.append(
                        "Attach a named proof artifact to the workstream before the next checkpoint."
                    )

        next_actions = [
            "Name an executive decision owner and working-group lead.",
            "Confirm the evidence lanes and assign source-note owners.",
            "Create the first operating review with plan, risk, and validation artifacts.",
            "Publish the decision packet to stakeholders and capture approval conditions.",
        ]

        if reworked:
            next_actions.insert(
                1,
                "Close validator feedback by adding proof artifacts for weak assumptions.",
            )

        return {
            "summary": (
                "ExecutorAgent converted the plan into owned workstreams, artifacts, and a review cadence."
                if not reworked
                else "ExecutorAgent reworked the operating model to satisfy validator feedback."
            ),
            "confidence": 0.8 if not reworked else 0.89,
            "plan": [step.model_dump(mode="json") for step in plan],
            "nextActions": next_actions,
        }
