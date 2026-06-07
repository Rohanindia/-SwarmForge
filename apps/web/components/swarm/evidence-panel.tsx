import type { SwarmState } from "@swarmforge/shared";
import { ExternalLink, Layers3 } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { formatPercent } from "@/lib/utils";

export function EvidencePanel({ state }: { state: SwarmState | null }) {
  return (
    <section className="panel p-5">
      <div className="flex items-center justify-between gap-3">
        <div>
          <div className="text-xs font-semibold uppercase text-muted-foreground">
            Evidence
          </div>
          <h2 className="mt-1 text-xl font-bold">Source notes</h2>
        </div>
        <Layers3 className="h-5 w-5 text-emerald-700" />
      </div>

      <div className="mt-5 space-y-3">
        {!state?.evidence.length ? (
          <div className="rounded-md border border-dashed border-border p-4 text-sm text-muted-foreground">
            ResearchAgent will attach source notes here.
          </div>
        ) : (
          state.evidence.map((note) => (
            <article
              key={note.id}
              className="rounded-md border border-border bg-white p-4"
            >
              <div className="flex items-start justify-between gap-3">
                <h3 className="text-sm font-bold leading-5">{note.title}</h3>
                <Badge>{formatPercent(note.confidence)}</Badge>
              </div>
              <p className="mt-2 text-sm leading-5 text-muted-foreground">
                {note.summary}
              </p>
              <div className="mt-3 flex items-start gap-2 text-xs text-muted-foreground">
                <ExternalLink className="mt-0.5 h-3.5 w-3.5 shrink-0" />
                <span>{note.citation ?? note.sourceType}</span>
              </div>
            </article>
          ))
        )}
      </div>
    </section>
  );
}
