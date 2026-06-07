from __future__ import annotations

from app.agents.base import AgentContext, AgentResult, BaseAgent, clamp
from app.llm import LLMClient
from app.models import AgentName, EvidenceNote


class ResearchAgent(BaseAgent):
    name = AgentName.research

    async def run(self, context: AgentContext, llm: LLMClient) -> AgentResult:
        fallback = self._fallback(context)

        print(f"=== LLM AVAILABLE: {llm.available} | DEMO MODE: {context.state.demoMode} ===")
        if llm.available and not context.state.demoMode:
            try:
                from tavily import TavilyClient
                import os
                tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))
                results = tavily.search(
                    query=context.state.goal,
                    max_results=5,
                    search_depth="advanced"
                )
                search_context = "\n".join([
                    f"- {r['title']}: {r['content']} (source: {r['url']})"
                    for r in results.get("results", [])
                ])
            except Exception:
                search_context = "No web search results available."

            response = await llm.complete_json(
                system_prompt=(
                    "You are ResearchAgent. Convert web search results into "
                    "structured evidence notes. Return ONLY valid JSON with this "
                    "exact structure:\n"
                    "{\n"
                    "  'evidence': [\n"
                    "    {\n"
                    "      'id': 'ev-1',\n"
                    "      'title': 'string',\n"
                    "      'summary': 'string',\n"
                    "      'citation': 'actual URL from search results',\n"
                    "      'confidence': 0.85,\n"
                    "      'sourceType': 'llm',\n"
                    "      'relevance': 'how this evidence supports the goal'\n"
                    "    }\n"
                    "  ],\n"
                    "  'summary': 'string',\n"
                    "  'confidence': 0.85\n"
                    "}\n"
                    "No markdown, no extra text. JSON only."
                ),
                user_prompt=(
                    f"Goal: {context.state.goal}\n\n"
                    f"Web Search Results:\n{search_context}\n\n"
                    "Create 3-5 evidence notes from real search results. "
                    "Use actual URLs as citations."
                ),
                fallback=fallback,
                temperature=0.1,
            )
            print(f"=== RESEARCH RAW RESPONSE === {response}")
        else:
            response = fallback

        evidence = [
            EvidenceNote.model_validate(note)
            for note in response.get("evidence", fallback["evidence"])
        ]
        confidence = clamp(float(response.get("confidence", fallback["confidence"])))

        return AgentResult(
            summary=response.get("summary", fallback["summary"]),
            confidence=confidence,
            artifacts={"evidence": [note.model_dump(mode="json") for note in evidence]},
        )


    def _fallback(self, context: AgentContext) -> dict:
        if context.scenario:
            evidence = [note.model_dump(mode="json") for note in context.scenario.sourceNotes]
        else:
            evidence = [
                EvidenceNote(
                    id="ev-source-1",
                    title="Stakeholder alignment is the fastest path to reducing execution risk",
                    sourceType="system",
                    citation="Source note generated from swarm planning heuristics.",
                    summary=(
                        "Plans with explicit decision owners, operating cadence, and escalation rules "
                        "are easier to validate and execute."
                    ),
                    relevance="Supports early ownership and cadence design.",
                    confidence=0.76,
                ).model_dump(mode="json"),
                EvidenceNote(
                    id="ev-source-2",
                    title="Parallel research should map findings to decisions",
                    sourceType="system",
                    citation="Source note generated from swarm research pattern library.",
                    summary=(
                        "Evidence is most useful when each note states the decision it informs, "
                        "the risk it reduces, and its confidence level."
                    ),
                    relevance="Defines the evidence panel structure and validator rubric.",
                    confidence=0.78,
                ).model_dump(mode="json"),
                EvidenceNote(
                    id="ev-source-3",
                    title="Validation gates prevent polished but weak plans",
                    sourceType="system",
                    citation="Source note generated from quality assurance playbook.",
                    summary=(
                        "A plan should be forced through quality gates for specificity, feasibility, "
                        "risk mitigation, and executive actionability."
                    ),
                    relevance="Justifies the ValidatorAgent rework loop.",
                    confidence=0.81,
                ).model_dump(mode="json"),
            ]

        if context.feedback:
            evidence.append(
                EvidenceNote(
                    id=f"ev-rework-{context.state.reworkCount + 1}",
                    title="Validator feedback converted into a rework source note",
                    sourceType="system",
                    citation="Internal validation feedback loop.",
                    summary="; ".join(context.feedback[:3]),
                    relevance="Ensures the second pass directly addresses the quality gate.",
                    confidence=0.84,
                ).model_dump(mode="json")
            )

        return {
            "summary": "ResearchAgent completed parallel source-note collection across market, execution, and risk lanes.",
            "confidence": 0.83 if not context.feedback else 0.88,
            "evidence": evidence,
        }
