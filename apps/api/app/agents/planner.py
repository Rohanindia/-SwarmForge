from __future__ import annotations

from app.agents.base import AgentContext, AgentResult, BaseAgent, clamp
from app.llm import LLMClient
from app.models import AgentName, PlanStep, RiskItem


class PlannerAgent(BaseAgent):
    name = AgentName.planner

    async def run(self, context: AgentContext, llm: LLMClient) -> AgentResult:
        fallback = self._fallback(context)
        response = await llm.complete_json(
            system_prompt=(
                "You are PlannerAgent. Return ONLY valid JSON with these exact keys:\n"
                "{\n"
                '  "plan": [\n'
                "    {\n"
                '      "id": "step-1",\n'
                '      "title": "string",\n'
                '      "owner": "string",\n'
                '      "objective": "string",\n'
                '      "actions": ["string"],\n'
                '      "successCriteria": ["string"],\n'
                '      "dependencies": [],\n'
                '      "estimatedEffort": "string"\n'
                "    }\n"
                "  ],\n"
                '  "risks": [\n'
                "    {\n"
                '      "id": "risk-1",\n'
                '      "title": "string",\n'
                '      "severity": "high|medium|low",\n'
                '      "mitigation": "string"\n'
                "    }\n"
                "  ],\n"
                '  "summary": "string",\n'
                '  "confidence": 0.85\n'
                "}\n"
                "No markdown, no extra keys, no explanation. JSON only."
            ),
            user_prompt=(
                f"Goal: {context.state.goal}\n"
                f"Validator feedback to address: {context.feedback or 'none'}\n\n"
                "Return a JSON object. Each item in the 'plan' array MUST have exactly these keys: "
                "id, title, owner, objective, actions, successCriteria, dependencies, estimatedEffort. "
                "Each item in the 'risks' array MUST have exactly these keys: id, title, severity, mitigation. "
                "Do NOT use alternative key names like 'phase', 'M1', 'milestone', or 'criteria'. "
                "Use the EXACT key names specified above."
            ),
            fallback=fallback,
        )

        try:
            plan = [PlanStep.model_validate(step) for step in response.get("plan", fallback["plan"])]
        except (ValueError, KeyError, TypeError):
            plan = [PlanStep.model_validate(step) for step in fallback["plan"]]

        try:
            risks = [RiskItem.model_validate(risk) for risk in response.get("risks", fallback["risks"])]
        except (ValueError, KeyError, TypeError):
            risks = [RiskItem.model_validate(risk) for risk in fallback["risks"]]

        confidence = clamp(float(response.get("confidence", fallback["confidence"])))

        return AgentResult(
            summary=response.get("summary", fallback["summary"]),
            confidence=confidence,
            artifacts={
                "plan": [step.model_dump(mode="json") for step in plan],
                "risks": [risk.model_dump(mode="json") for risk in risks],
            },
        )

    def _fallback(self, context: AgentContext) -> dict:
        goal = context.state.goal
        feedback_suffix = (
            " Incorporates validator feedback on evidence, ownership, and measurable gates."
            if context.feedback
            else ""
        )
        plan = [
            PlanStep(
                id="step-1",
                title="Frame the mission and quality bar",
                owner="PlannerAgent",
                objective=f"Translate the goal into measurable outcomes: {goal}",
                actions=[
                    "Define the decision owner, expected audience, and approval threshold.",
                    "Convert the goal into three to five measurable outcomes.",
                    "List constraints, time horizon, assumptions, and non-goals.",
                ],
                successCriteria=[
                    "Outcome metrics are explicit.",
                    "Assumptions are visible for validation.",
                    "The plan can be judged without hidden context.",
                ],
                dependencies=[],
                estimatedEffort="0.5 day",
            ),
            PlanStep(
                id="step-2",
                title="Run parallel evidence collection",
                owner="ResearchAgent",
                objective="Collect source notes that confirm demand, feasibility, constraints, and failure modes.",
                actions=[
                    "Split research into market, operational, risk, and stakeholder lanes.",
                    "Attach each finding to a decision it supports.",
                    "Flag weak or missing evidence for validator review.",
                ],
                successCriteria=[
                    "At least three high-relevance evidence notes exist.",
                    "Each note has confidence and source context.",
                ],
                dependencies=["step-1"],
                estimatedEffort="1 day",
            ),
            PlanStep(
                id="step-3",
                title="Build the execution operating model",
                owner="ExecutorAgent",
                objective="Turn the strategy into owned workstreams, checkpoints, and delivery artifacts.",
                actions=[
                    "Map workstreams to owners and concrete deliverables.",
                    "Sequence dependencies so parallel work is visible.",
                    "Define operating cadence, escalation path, and review artifacts.",
                ],
                successCriteria=[
                    "Every workstream has an owner and artifact.",
                    "Dependencies and review dates are explicit.",
                ],
                dependencies=["step-1", "step-2"],
                estimatedEffort="1.5 days",
            ),
            PlanStep(
                id="step-4",
                title="Validate and trigger rework where needed",
                owner="ValidatorAgent",
                objective="Stress-test the plan against evidence, risk coverage, and executive usefulness.",
                actions=[
                    "Score completeness, evidence quality, feasibility, and risk treatment.",
                    "Send targeted feedback to executor and researcher if score is below threshold.",
                    "Record the final confidence score and residual risks.",
                ],
                successCriteria=[
                    "Confidence score is at least 0.82.",
                    "High-severity risks have mitigations.",
                    "Rework instructions are resolved or explicitly deferred.",
                ],
                dependencies=["step-2", "step-3"],
                estimatedEffort="0.5 day",
            ),
            PlanStep(
                id="step-5",
                title="Package the executive decision brief",
                owner="PresenterAgent",
                objective="Synthesize plan, evidence, risks, and next actions into a judge-ready packet.",
                actions=[
                    "Write a concise final summary.",
                    "Prioritize next actions by immediacy and owner.",
                    "Expose citations, confidence, validation passes, and unresolved risks.",
                ],
                successCriteria=[
                    "Decision packet is skimmable in under two minutes.",
                    "The audience can approve, reject, or request more evidence.",
                ],
                dependencies=["step-4"],
                estimatedEffort="0.5 day",
            ),
        ]

        risks = [
            RiskItem(
                id="risk-evidence-gap",
                title="Evidence gaps could hide critical constraints",
                severity="medium",
                mitigation="Use parallel research lanes and require each major decision to cite a source note.",
            ),
            RiskItem(
                id="risk-owner-drift",
                title="Execution may stall if owners and checkpoints stay implicit",
                severity="medium",
                mitigation="Assign a named owner and review artifact for every workstream.",
            ),
            RiskItem(
                id="risk-overconfidence",
                title="The plan may look polished before it is actually validated",
                severity="high",
                mitigation="Let ValidatorAgent score the packet and trigger rework below the threshold.",
            ),
        ]

        return {
            "summary": f"PlannerAgent decomposed the goal into five coordinated swarm phases.{feedback_suffix}",
            "confidence": 0.78 if not context.feedback else 0.86,
            "plan": [step.model_dump(mode="json") for step in plan],
            "risks": [risk.model_dump(mode="json") for risk in risks],
        }
