import type { SwarmEvent, SwarmState } from "@swarmforge/shared";
import { CheckCircle2, CircleDot, RotateCcw, XCircle } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { cn } from "@/lib/utils";

function eventIcon(type: SwarmEvent["type"]) {
  if (type.includes("failed")) return XCircle;
  if (type.includes("reworking")) return RotateCcw;
  if (type.includes("completed") || type.includes("passed"))
    return CheckCircle2;
  return CircleDot;
}

export function AgentTimeline({
  state,
  events,
}: {
  state: SwarmState | null;
  events: SwarmEvent[];
}) {
  const visible = events.slice(-12).reverse();

  return (
    <section className="panel p-5">
      <div className="flex items-center justify-between gap-3">
        <div>
          <div className="text-xs font-semibold uppercase text-muted-foreground">
            Live Timeline
          </div>
          <h2 className="mt-1 text-xl font-bold">Agent messages</h2>
        </div>
        <Badge>{state?.status ?? "idle"}</Badge>
      </div>

      <div className="mt-5 space-y-3">
        {visible.length === 0 ? (
          <div className="rounded-md border border-dashed border-border p-4 text-sm text-muted-foreground">
            Start a swarm run to watch the agents coordinate.
          </div>
        ) : (
          visible.map((event) => {
            const Icon = eventIcon(event.type);
            return (
              <div key={event.id} className="flex gap-3">
                <div
                  className={cn(
                    "mt-0.5 grid h-8 w-8 shrink-0 place-items-center rounded-md border",
                    event.type.includes("failed")
                      ? "border-rose-200 bg-rose-50 text-rose-700"
                      : event.type.includes("reworking")
                        ? "border-amber-200 bg-amber-50 text-amber-700"
                        : "border-emerald-200 bg-emerald-50 text-emerald-700",
                  )}
                >
                  <Icon className="h-4 w-4" />
                </div>
                <div className="min-w-0 flex-1">
                  <div className="flex flex-wrap items-center gap-2">
                    <span className="text-sm font-semibold">
                      {event.agent ?? event.type}
                    </span>
                    <span className="text-xs text-muted-foreground">
                      {new Date(event.timestamp).toLocaleTimeString()}
                    </span>
                  </div>
                  <p className="mt-1 text-sm leading-5 text-muted-foreground">
                    {event.message}
                  </p>
                </div>
              </div>
            );
          })
        )}
      </div>
    </section>
  );
}
