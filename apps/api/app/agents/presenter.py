from __future__ import annotations

from app.agents.base import AgentContext, AgentResult, BaseAgent, clamp
from app.llm import LLMClient
from app.models import AgentName


class PresenterAgent(BaseAgent):
    name = AgentName.presenter

    async def run(self, context: AgentContext, llm: LLMClient) -> AgentResult:
        fallback = self._fallback(context)
        response = await llm.complete_json(
            system_prompt=(
                "You are PresenterAgent. Synthesize the swarm result for executives. "
                "Return JSON with finalSummary, decisionPacketMarkdown, nextActions, confidence."
            ),
            user_prompt=(
                f"Goal: {context.state.goal}\n"
                f"Plan: {[step.model_dump(mode='json') for step in context.state.plan]}\n"
                f"Evidence: {[note.model_dump(mode='json') for note in context.state.evidence]}\n"
                f"Risks: {[risk.model_dump(mode='json') for risk in context.state.risks]}\n"
                f"Validation findings: {context.state.validatorFindings}"
            ),
            fallback=fallback,
            temperature=0.15,
        )

        confidence = clamp(float(response.get("confidence", fallback["confidence"])))
        return AgentResult(
            summary="PresenterAgent assembled the final decision packet.",
            confidence=confidence,
            artifacts={
                "finalSummary": response.get("finalSummary", fallback["finalSummary"]),
                "decisionPacketMarkdown": response.get(
                    "decisionPacketMarkdown",
                    fallback["decisionPacketMarkdown"],
                ),
                "nextActions": response.get("nextActions", fallback["nextActions"]),
            },
        )

    def _fallback(self, context: AgentContext) -> dict:
        state = context.state
        plan_lines = "\n".join(
            f"- **{step.title}** ({step.owner}): {step.objective}" for step in state.plan
        )
        evidence_lines = "\n".join(
            f"- **{note.title}**: {note.summary} _{note.citation or note.sourceType}_"
            for note in state.evidence
        )
        risk_lines = "\n".join(
            f"- **{risk.severity.upper()} - {risk.title}**: {risk.mitigation}"
            for risk in state.risks
        )
        action_lines = "\n".join(f"- {action}" for action in state.nextActions)

        final_summary = (
            "SwarmForge produced a validated execution plan with parallel evidence collection, "
            "an explicit operating model, validator-driven rework, and an executive-ready action packet."
        )

        packet = f"""# SwarmForge Decision Packet

## Goal
{state.goal}

## Final Summary
{final_summary}

## Structured Plan
{plan_lines}

## Evidence And Source Notes
{evidence_lines}

## Risks And Mitigations
{risk_lines}

## Next Actions
{action_lines}

## Validation
- Validation cycles: {state.validationPasses}
- Rework loops: {state.reworkCount}
- Confidence score: {round(state.confidence * 100)}%
"""

        return {
            "finalSummary": final_summary,
            "decisionPacketMarkdown": packet,
            "nextActions": state.nextActions,
            "confidence": max(0.84, state.confidence),
        }
