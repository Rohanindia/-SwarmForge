import type { SwarmEvent, SwarmState } from "@swarmforge/shared";
import { Badge } from "@/components/ui/badge";
import { cn, formatDuration } from "@/lib/utils";

function getAgentBadgeClass(name: string) {
  switch (name) {
    case "PlannerAgent":
      return "border-cyan-200 bg-cyan-50 text-cyan-800";
    case "ResearchAgent":
      return "border-emerald-200 bg-emerald-50 text-emerald-800";
    case "ExecutorAgent":
      return "border-amber-200 bg-amber-50 text-amber-800";
    case "ValidatorAgent":
      return "border-rose-200 bg-rose-50 text-rose-800";
    case "PresenterAgent":
      return "border-violet-200 bg-violet-50 text-violet-800";
    default:
      return "border-border bg-muted text-muted-foreground";
  }
}

function getStatusClass(status: string) {
  switch (status) {
    case "completed":
      return "text-emerald-600 font-medium";
    case "failed":
      return "text-rose-600 font-medium";
    case "running":
    case "reworking":
      return "text-amber-600 font-medium animate-pulse";
    default:
      return "text-muted-foreground";
  }
}

export function AuditTrail({
  state,
  events,
}: {
  state: SwarmState | null;
  events: SwarmEvent[];
}) {
  const agents = state?.agents ? Object.values(state.agents) : [];
  return (
    <section className="panel p-5">
      <div className="text-xs font-semibold uppercase text-muted-foreground">
        Audit Trail
      </div>
      <h2 className="mt-1 text-xl font-bold">Agent decision log</h2>
      <div className="mt-4 space-y-3">
        {agents.length === 0 ? (
          <p className="text-sm text-muted-foreground">
            Start a swarm run to see the audit log.
          </p>
        ) : (
          agents.map((agent) => {
            const startTime = agent.startedAt
              ? new Date(agent.startedAt).toLocaleTimeString()
              : null;
            let durationStr = "";
            if (agent.startedAt) {
              if (agent.completedAt) {
                const ms =
                  new Date(agent.completedAt).getTime() -
                  new Date(agent.startedAt).getTime();
                durationStr = formatDuration(ms);
              } else if (
                agent.status === "running" ||
                agent.status === "reworking"
              ) {
                durationStr = "running";
              } else {
                durationStr = "pending";
              }
            }

            return (
              <div
                key={agent.name}
                className="rounded-md border border-border bg-white p-3 space-y-2"
              >
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <Badge
                      className={cn(
                        "px-2 py-0.5",
                        getAgentBadgeClass(agent.name),
                      )}
                    >
                      {agent.name}
                    </Badge>
                    {agent.entraAgentId && (
                      <div className="flex items-center gap-1 mt-1">
                        <span className="text-[10px] bg-blue-50 text-blue-700 border border-blue-200 rounded px-2 py-0.5 font-mono">
                          🔐 Entra ID: {agent.entraAgentId}
                        </span>
                      </div>
                    )}
                  </div>
                  <span className="text-xs text-muted-foreground mt-0.5">
                    {Math.round((agent.confidence ?? 0) * 100)}% confidence
                  </span>
                </div>
                <div className="flex items-center justify-between text-xs">
                  <span className={getStatusClass(agent.status)}>
                    {agent.status}
                  </span>
                  {(startTime || durationStr) && (
                    <span className="text-muted-foreground">
                      {startTime && `Started: ${startTime}`}
                      {startTime && durationStr && " • "}
                      {durationStr && `Duration: ${durationStr}`}
                    </span>
                  )}
                </div>
                <p className="text-sm text-foreground leading-relaxed">
                  {agent.summary ||
                    "Waiting for agent to produce decision output..."}
                </p>
              </div>
            );
          })
        )}
      </div>
      <div className="mt-4 rounded-md bg-blue-50 border border-blue-200 p-3 text-xs text-blue-800">
        🛡️ All agents governed by Microsoft Entra Agent ID — each identity is
        cryptographically scoped to this run, enabling full audit lineage and
        access control.
      </div>
    </section>
  );
}
