import type { SwarmState } from "@swarmforge/shared";
import { Bot, CheckCheck, Clock3, Gauge } from "lucide-react";
import { formatDuration, formatPercent } from "@/lib/utils";

export function MetricsStrip({ state }: { state: SwarmState | null }) {
  const completedAgents = state
    ? Object.values(state.agents).filter(
        (agent) => agent.status === "completed",
      ).length
    : 0;
  const metrics = [
    { label: "agents used", value: state ? "5" : "0", icon: Bot },
    { label: "completed", value: `${completedAgents}/5`, icon: CheckCheck },
    {
      label: "validation passes",
      value: String(state?.validationPasses ?? 0),
      icon: Gauge,
    },
    {
      label: "execution time",
      value: formatDuration(state?.executionTimeMs ?? 0),
      icon: Clock3,
    },
    {
      label: "confidence",
      value: formatPercent(state?.confidence ?? 0),
      icon: Gauge,
    },
  ];

  return (
    <div className="grid grid-cols-2 gap-3 md:grid-cols-5">
      {metrics.map((metric) => (
        <div key={metric.label} className="panel px-4 py-3">
          <div className="flex items-center justify-between gap-2">
            <span className="text-xs font-semibold uppercase text-muted-foreground">
              {metric.label}
            </span>
            <metric.icon className="h-4 w-4 text-cyan-700" />
          </div>
          <div className="mt-2 text-xl font-bold">{metric.value}</div>
        </div>
      ))}
    </div>
  );
}
