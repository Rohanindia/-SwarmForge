import type { SwarmState } from "@swarmforge/shared";

export function buildMarkdown(state: SwarmState) {
  if (state.decisionPacketMarkdown) return state.decisionPacketMarkdown;

  const plan = state.plan
    .map((step) => `- **${step.title}**: ${step.objective}`)
    .join("\n");
  const evidence = state.evidence
    .map((note) => `- **${note.title}**: ${note.summary}`)
    .join("\n");
  const risks = state.risks
    .map((risk) => `- **${risk.severity}** ${risk.title}: ${risk.mitigation}`)
    .join("\n");

  return `# SwarmForge Decision Packet

## Goal
${state.goal}

## Summary
${state.finalSummary}

## Plan
${plan}

## Evidence
${evidence}

## Risks
${risks}

## Next Actions
${state.nextActions.map((action) => `- ${action}`).join("\n")}
`;
}

export function downloadMarkdown(state: SwarmState) {
  const blob = new Blob([buildMarkdown(state)], {
    type: "text/markdown;charset=utf-8",
  });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = `swarmforge-${state.id}.md`;
  link.click();
  URL.revokeObjectURL(url);
}
