from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from app.models import AgentName, Scenario, SwarmState
from app.core.entra_identity import get_agent_identity


def clamp(value: float, minimum: float = 0, maximum: float = 1) -> float:
    return max(minimum, min(maximum, value))


@dataclass
class AgentResult:
    summary: str
    confidence: float
    artifacts: dict[str, Any] = field(default_factory=dict)


@dataclass
class AgentContext:
    state: SwarmState
    scenario: Scenario | None = None
    feedback: list[str] = field(default_factory=list)


class BaseAgent:
    name: AgentName

    def get_identity(self):
        return get_agent_identity(self.name.value)

    async def run(self, context: AgentContext, llm: Any) -> AgentResult:
        raise NotImplementedError
