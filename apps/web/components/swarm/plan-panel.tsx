import type { SwarmState } from "@swarmforge/shared";
import { AlertTriangle, ListChecks } from "lucide-react";
import { Badge } from "@/components/ui/badge";

export function PlanPanel({ state }: { state: SwarmState | null }) {
  return (
    <section className="panel p-5">
      <div className="flex items-center justify-between gap-3">
        <div>
          <div className="text-xs font-semibold uppercase text-muted-foreground">
            Structured Plan
          </div>
          <h2 className="mt-1 text-xl font-bold">Execution steps</h2>
        </div>
        <ListChecks className="h-5 w-5 text-cyan-700" />
      </div>

      <div className="mt-5 grid gap-3 lg:grid-cols-2">
        {!state?.plan.length ? (
          <div className="rounded-md border border-dashed border-border p-4 text-sm text-muted-foreground lg:col-span-2">
            PlannerAgent will decompose the goal into execution steps.
          </div>
        ) : (
          state.plan.map((step) => (
            <article
              key={step.id}
              className="rounded-md border border-border bg-white p-4"
            >
              <div className="flex items-start justify-between gap-3">
                <h3 className="text-sm font-bold leading-5">{step.title}</h3>
                <Badge>{step.owner}</Badge>
              </div>
              <p className="mt-2 text-sm leading-5 text-muted-foreground">
                {step.objective}
              </p>
              <div className="mt-3 text-xs font-semibold uppercase text-muted-foreground">
                Success bar
              </div>
              <ul className="mt-2 space-y-1 text-sm text-muted-foreground">
                {step.successCriteria.slice(0, 2).map((criterion) => (
                  <li key={criterion}>- {criterion}</li>
                ))}
              </ul>
            </article>
          ))
        )}
      </div>

      {state?.risks.length ? (
        <div className="mt-5 rounded-md border border-amber-200 bg-amber-50 p-4">
          <div className="flex items-center gap-2 text-sm font-bold text-amber-950">
            <AlertTriangle className="h-4 w-4" />
            Risk Register
          </div>
          <div className="mt-3 grid gap-2 md:grid-cols-3">
            {state.risks.map((risk) => (
              <div key={risk.id} className="rounded-md bg-white p-3 text-sm">
                <div className="font-bold">{risk.title}</div>
                <p className="mt-1 text-muted-foreground">{risk.mitigation}</p>
              </div>
            ))}
          </div>
        </div>
      ) : null}
    </section>
  );
}
