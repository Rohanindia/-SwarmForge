from __future__ import annotations

from app.agents.base import AgentContext, AgentResult, BaseAgent, clamp
from app.llm import LLMClient
from app.models import AgentName


class ValidatorAgent(BaseAgent):
    name = AgentName.validator
    threshold = 0.82

    async def run(self, context: AgentContext, llm: LLMClient) -> AgentResult:
        score, findings = self._score(context)
        force_rework = bool(
            context.scenario and context.scenario.forceRework and context.state.validationPasses == 0
        )

        if force_rework:
            score = min(score, 0.74)
            findings = [
                "First pass is promising but not judge-ready: proof artifacts are not explicit enough.",
                "Add a tighter owner/checkpoint model before presenting this to executives.",
                "Tie each high-severity risk to a concrete mitigation and review artifact.",
            ]

        passed = score >= self.threshold and not force_rework
        instructions = [] if passed else self._instructions(findings)

        return AgentResult(
            summary=(
                f"ValidatorAgent approved the packet at {round(score * 100)}% confidence."
                if passed
                else f"ValidatorAgent blocked approval at {round(score * 100)}% and requested rework."
            ),
            confidence=score,
            artifacts={
                "passed": passed,
                "score": score,
                "findings": findings,
                "reworkInstructions": instructions,
            },
        )

    def _score(self, context: AgentContext) -> tuple[float, list[str]]:
        state = context.state
        findings: list[str] = []
        score = 0.45

        if len(state.plan) >= 5:
            score += 0.15
        else:
            findings.append("Plan should contain at least five decision-grade steps.")

        if len(state.evidence) >= 3:
            score += 0.14
        else:
            findings.append("Evidence panel needs at least three relevant source notes.")

        if all(step.owner and step.successCriteria for step in state.plan):
            score += 0.1
        else:
            findings.append("Every plan step needs an owner and success criteria.")

        if len(state.risks) >= 3 and all(risk.mitigation for risk in state.risks):
            score += 0.08
        else:
            findings.append("Risk list is too thin or lacks mitigations.")

        if len(state.nextActions) >= 4:
            score += 0.08
        else:
            findings.append("Next actions need clear immediate moves.")

        if state.reworkCount > 0:
            score += 0.08

        if not findings:
            findings.append("Quality gate passed: plan is specific, evidence-backed, and executive-readable.")

        return clamp(score, maximum=0.94), findings

    def _instructions(self, findings: list[str]) -> list[str]:
        return [
            "Add proof artifacts and named owners to the weakest workstreams.",
            "Increase evidence coverage or make source-note limitations explicit.",
            "Re-score risks after mitigation and expose residual uncertainty.",
            *findings[:2],
        ]
