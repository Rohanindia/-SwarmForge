from __future__ import annotations

from datetime import UTC, datetime
from enum import StrEnum
from typing import Any, Literal
from uuid import uuid4

from pydantic import BaseModel, Field


def utc_now() -> str:
    return datetime.now(UTC).isoformat()


class AgentName(StrEnum):
    planner = "PlannerAgent"
    research = "ResearchAgent"
    executor = "ExecutorAgent"
    validator = "ValidatorAgent"
    presenter = "PresenterAgent"


AgentStatus = Literal["pending", "running", "reworking", "completed", "failed"]
RunStatus = Literal["queued", "running", "validating", "reworking", "completed", "failed"]


class PlanStep(BaseModel):
    id: str
    title: str
    owner: str
    objective: str
    actions: list[str]
    successCriteria: list[str]
    dependencies: list[str] = Field(default_factory=list)
    estimatedEffort: str


class EvidenceNote(BaseModel):
    id: str
    title: str
    sourceType: Literal["research", "demo", "llm", "user", "system"]
    citation: str | None = None
    summary: str
    relevance: str
    confidence: float = Field(ge=0, le=1)


class RiskItem(BaseModel):
    id: str
    title: str
    severity: Literal["low", "medium", "high"]
    mitigation: str


class AgentTrace(BaseModel):
    name: AgentName
    status: AgentStatus = "pending"
    summary: str = ""
    confidence: float = Field(default=0, ge=0, le=1)
    iteration: int = 0
    startedAt: str | None = None
    completedAt: str | None = None
    artifacts: dict[str, Any] = Field(default_factory=dict)
    identity: dict[str, Any] | None = None
    entraAgentId: str | None = None


class SwarmEvent(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid4()))
    runId: str
    type: Literal[
        "run.created",
        "run.started",
        "agent.started",
        "agent.completed",
        "agent.failed",
        "validation.failed",
        "validation.passed",
        "run.reworking",
        "run.completed",
        "run.failed",
    ]
    timestamp: str = Field(default_factory=utc_now)
    agent: AgentName | None = None
    message: str
    payload: dict[str, Any] = Field(default_factory=dict)


def default_agents() -> dict[str, AgentTrace]:
    return {
        agent.value: AgentTrace(name=agent)
        for agent in [
            AgentName.planner,
            AgentName.research,
            AgentName.executor,
            AgentName.validator,
            AgentName.presenter,
        ]
    }


class SwarmState(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid4()))
    goal: str
    status: RunStatus = "queued"
    demoMode: bool = True
    scenarioId: str | None = None
    agents: dict[str, AgentTrace] = Field(default_factory=default_agents)
    plan: list[PlanStep] = Field(default_factory=list)
    evidence: list[EvidenceNote] = Field(default_factory=list)
    risks: list[RiskItem] = Field(default_factory=list)
    nextActions: list[str] = Field(default_factory=list)
    finalSummary: str = ""
    decisionPacketMarkdown: str = ""
    validatorFindings: list[str] = Field(default_factory=list)
    validationPasses: int = 0
    reworkCount: int = 0
    confidence: float = Field(default=0, ge=0, le=1)
    executionTimeMs: int = 0
    createdAt: str = Field(default_factory=utc_now)
    updatedAt: str = Field(default_factory=utc_now)

    def touch(self) -> None:
        self.updatedAt = utc_now()


class StartSwarmRequest(BaseModel):
    goal: str = Field(min_length=8, max_length=2000)
    demoMode: bool = True
    scenarioId: str | None = None


class RetrySwarmRequest(BaseModel):
    reason: str | None = Field(default=None, max_length=1000)


class Scenario(BaseModel):
    id: str
    title: str
    goal: str
    accent: Literal["cyan", "emerald", "amber", "rose"]
    sourceNotes: list[EvidenceNote]
    forceRework: bool = True
