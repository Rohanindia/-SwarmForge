import type { AgentName, Position } from "@/lib/types";

type AgentCardProps = {
  name: AgentName;
  position?: Position;
  isActive: boolean;
};

const ACCENT: Record<AgentCardProps["name"], string> = {
  Empiricist: "border-blue-500",
  Rationalist: "border-purple-500",
  "Devils Advocate": "border-red-500",
  Synthesizer: "border-green-500",
  Judge: "border-amber-500",
};

const BADGE: Record<AgentCardProps["name"], string> = {
  Empiricist: "bg-blue-500/12 text-blue-200",
  Rationalist: "bg-purple-500/12 text-purple-200",
  "Devils Advocate": "bg-red-500/12 text-red-200",
  Synthesizer: "bg-green-500/12 text-green-200",
  Judge: "bg-amber-500/12 text-amber-200",
};

export default function AgentCard({ name, position, isActive }: AgentCardProps) {
  return (
    <div
      className={`min-h-[240px] rounded-lg border border-zinc-800 border-l-4 bg-zinc-950/78 p-4 shadow-xl shadow-black/18 ${ACCENT[name]} ${
        isActive ? "ring-2 ring-white/20" : ""
      }`}
    >
      <div className="flex items-center justify-between gap-3">
        <h3 className="text-sm font-semibold uppercase tracking-wide text-zinc-100">
          {name}
        </h3>
        <span className={`rounded px-2 py-1 text-[11px] font-medium ${BADGE[name]}`}>
          {position ? "Positioned" : isActive ? "Thinking" : "Queued"}
        </span>
      </div>
      {position ? (
        <>
          <p className="mt-4 text-sm leading-6 text-zinc-100">{position.claim}</p>
          <p className="mt-3 text-xs leading-5 text-zinc-400">{position.reasoning}</p>
          <div className="mt-4 flex flex-wrap gap-2">
            {position.devils_advocate_mode && (
              <span className="rounded border border-red-500/30 bg-red-500/10 px-2 py-1 text-[11px] text-red-200">
                Red team mode
              </span>
            )}
            {position.revising && (
              <span className="rounded border border-yellow-500/30 bg-yellow-500/10 px-2 py-1 text-[11px] text-yellow-200">
                Revised position
              </span>
            )}
            {position.cited_flags?.slice(0, 2).map((flag) => (
              <span
                className="rounded border border-zinc-700 bg-zinc-900 px-2 py-1 text-[11px] text-zinc-300"
                key={`${flag.claim}-${flag.status}`}
              >
                {flag.status}: {flag.claim}
              </span>
            ))}
          </div>
        </>
      ) : (
        <p className="mt-4 text-xs italic leading-5 text-zinc-500">
          Waiting for this agent's independent position.
        </p>
      )}
    </div>
  );
}
