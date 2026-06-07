import type { SwarmState } from "@swarmforge/shared";
import { FileText, ShieldCheck } from "lucide-react";
import { ConfidenceMeter } from "@/components/swarm/confidence-meter";

export function DecisionPacket({ state }: { state: SwarmState | null }) {
  return (
    <section className="panel print-full p-5">
      <div className="flex items-start justify-between gap-4">
        <div>
          <div className="text-xs font-semibold uppercase text-muted-foreground">
            Final Output
          </div>
          <h2 className="mt-1 text-xl font-bold">Decision packet</h2>
        </div>
        <FileText className="h-5 w-5 text-cyan-700" />
      </div>

      <div className="mt-5">
        <ConfidenceMeter value={state?.confidence ?? 0} />
      </div>

      <div className="mt-5 rounded-md border border-border bg-white p-4">
        {!state?.finalSummary ? (
          <p className="text-sm leading-6 text-muted-foreground">
            PresenterAgent will synthesize the final plan, evidence, risks, and
            next actions after validation passes.
          </p>
        ) : (
          <>
            <div className="flex items-center gap-2 text-sm font-bold text-emerald-700">
              <ShieldCheck className="h-4 w-4" />
              Validator-backed summary
            </div>
            <p className="mt-3 text-sm leading-6 text-muted-foreground">
              {state.finalSummary}
            </p>
          </>
        )}
      </div>

      {state?.nextActions.length ? (
        <div className="mt-5">
          <div className="text-xs font-semibold uppercase text-muted-foreground">
            Next Actions
          </div>
          <ol className="mt-3 space-y-2">
            {state.nextActions.map((action, index) => (
              <li
                key={action}
                className="flex gap-3 rounded-md border border-border bg-white p-3 text-sm"
              >
                <span className="grid h-6 w-6 shrink-0 place-items-center rounded-sm bg-foreground text-xs font-bold text-white">
                  {index + 1}
                </span>
                <span className="leading-6 text-muted-foreground">
                  {action}
                </span>
              </li>
            ))}
          </ol>
        </div>
      ) : null}

      {state?.validatorFindings.length ? (
        <div className="mt-5 rounded-md border border-emerald-200 bg-emerald-50 p-4">
          <div className="text-xs font-semibold uppercase text-emerald-900">
            Validator Findings
          </div>
          <ul className="mt-2 space-y-1 text-sm leading-6 text-emerald-950">
            {state.validatorFindings.map((finding) => (
              <li key={finding}>- {finding}</li>
            ))}
          </ul>
        </div>
      ) : null}
    </section>
  );
}
