import { AlertTriangle, Quote, SearchCheck } from "lucide-react";
import type { TimelineItem } from "@/lib/types";

type DebateTraceProps = {
  items: TimelineItem[];
};

export default function DebateTrace({ items }: DebateTraceProps) {
  return (
    <section className="rounded-lg border border-zinc-800 bg-zinc-950/72 p-4">
      <div className="mb-4 flex items-center justify-between gap-3">
        <h2 className="text-sm font-semibold uppercase tracking-wide text-zinc-200">
          Live Debate Trace
        </h2>
        <span className="text-xs text-zinc-500">{items.length} events</span>
      </div>
      <div className="max-h-[460px] space-y-3 overflow-y-auto pr-1">
        {items.length === 0 ? (
          <p className="text-sm text-zinc-500">
            Challenges and grounding results will stream here.
          </p>
        ) : (
          items.map((item) => <TraceItem item={item} key={item.id} />)
        )}
      </div>
    </section>
  );
}

function TraceItem({ item }: { item: TimelineItem }) {
  if (item.type === "challenge") {
    const challenge = item.data;
    return (
      <article className="rounded-lg border border-zinc-800 bg-zinc-900/70 p-3">
        <div className="flex flex-wrap items-center gap-2 text-xs text-zinc-400">
          <Quote size={14} />
          <span>{item.time}</span>
          <span className="text-zinc-600">/</span>
          <span className="text-zinc-200">{challenge.agent}</span>
          <span>challenged</span>
          <span className="text-zinc-200">{challenge.target_agent}</span>
          <span className="rounded bg-red-500/10 px-2 py-0.5 text-red-200">
            {challenge.challenge_type}
          </span>
        </div>
        <p className="mt-2 text-sm leading-6 text-zinc-100">{challenge.content}</p>
        <p className="mt-2 text-xs leading-5 text-zinc-500">{challenge.target_claim}</p>
      </article>
    );
  }

  if (item.type === "grounding_result") {
    const result = item.data;
    return (
      <article className="rounded-lg border border-zinc-800 bg-zinc-900/70 p-3">
        <div className="flex flex-wrap items-center gap-2 text-xs text-zinc-400">
          <SearchCheck size={14} />
          <span>{item.time}</span>
          <span className="rounded bg-blue-500/10 px-2 py-0.5 text-blue-200">
            {result.status}
          </span>
          <span>{result.citations.length} citations</span>
        </div>
        <p className="mt-2 text-sm leading-6 text-zinc-100">{result.claim}</p>
        {result.citations.slice(0, 2).map((citation) => (
          <p className="mt-2 text-xs leading-5 text-zinc-400" key={citation.source}>
            {citation.source}: {citation.relevance}
          </p>
        ))}
      </article>
    );
  }

  return (
    <article className="rounded-lg border border-amber-500/30 bg-amber-500/10 p-3">
      <div className="flex items-center gap-2 text-xs text-amber-200">
        <AlertTriangle size={14} />
        <span>{item.time}</span>
      </div>
      <p className="mt-2 text-sm text-amber-50">{item.data.message}</p>
    </article>
  );
}
