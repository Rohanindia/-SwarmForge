import { BadgeCheck, FileText, Scale } from "lucide-react";
import type { Verdict } from "@/lib/types";

type VerdictCardProps = {
  verdict: Verdict | null;
};

export default function VerdictCard({ verdict }: VerdictCardProps) {
  if (!verdict) {
    return (
      <section className="rounded-lg border border-zinc-800 bg-zinc-950/72 p-5">
        <h2 className="text-sm font-semibold uppercase tracking-wide text-zinc-200">
          Verdict
        </h2>
        <p className="mt-3 text-sm text-zinc-500">
          The Judge will render a verdict after positions, challenges, and grounding complete.
        </p>
      </section>
    );
  }

  const agreeingAgents = Math.round(verdict.agreement_ratio * 5);

  return (
    <section className="rounded-lg border border-zinc-700 bg-zinc-950 p-5 shadow-2xl shadow-black/25">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-2">
          <Scale size={18} className="text-amber-300" />
          <h2 className="text-sm font-semibold uppercase tracking-wide text-zinc-100">
            Verdict
          </h2>
        </div>
        <span className="rounded border border-emerald-500/30 bg-emerald-500/10 px-3 py-1 text-xs text-emerald-100">
          {agreeingAgents}/5 agents agree
        </span>
      </div>

      <p className="mt-4 text-lg leading-7 text-white">{verdict.verdict_summary}</p>
      <div className="mt-4 rounded-lg border border-blue-500/20 bg-blue-500/10 p-3 text-sm text-blue-50">
        {verdict.confidence_label}
      </div>

      {verdict.dissent.length > 0 && (
        <div className="mt-5 rounded-lg border border-amber-500/30 bg-amber-500/10 p-4">
          <h3 className="flex items-center gap-2 text-sm font-semibold text-amber-100">
            <BadgeCheck size={16} />
            Explicit dissent
          </h3>
          <div className="mt-3 space-y-3">
            {verdict.dissent.map((entry) => (
              <div className="text-sm leading-6 text-amber-50" key={`${entry.agent}-${entry.claim}`}>
                <span className="font-medium">{entry.agent}: </span>
                {entry.claim}
                {entry.citation_ref && (
                  <p className="mt-1 text-xs text-amber-200/80">{entry.citation_ref}</p>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      <div className="mt-5 grid gap-3 md:grid-cols-4">
        <Stat label="Rounds" value={verdict.debate_trace.rounds} />
        <Stat label="Exchanges" value={verdict.debate_trace.exchanges} />
        <Stat label="Claims challenged" value={verdict.debate_trace.claims_challenged} />
        <Stat label="Claims revised" value={verdict.debate_trace.claims_revised} />
      </div>

      <div className="mt-5">
        <h3 className="flex items-center gap-2 text-sm font-semibold text-zinc-200">
          <FileText size={16} />
          Citations
        </h3>
        <div className="mt-3 space-y-2">
          {verdict.citations.length === 0 ? (
            <p className="text-sm text-zinc-500">No supporting citations returned.</p>
          ) : (
            verdict.citations.map((citation) => (
              <div
                className="rounded border border-zinc-800 bg-zinc-900/70 p-3 text-sm"
                key={citation.source}
              >
                <p className="font-medium text-zinc-100">{citation.source}</p>
                <p className="mt-1 text-xs leading-5 text-zinc-400">{citation.relevance}</p>
              </div>
            ))
          )}
        </div>
      </div>
    </section>
  );
}

function Stat({ label, value }: { label: string; value: number }) {
  return (
    <div className="rounded-lg border border-zinc-800 bg-zinc-900/70 p-3">
      <div className="text-xl font-semibold text-white">{value}</div>
      <div className="mt-1 text-xs text-zinc-500">{label}</div>
    </div>
  );
}
