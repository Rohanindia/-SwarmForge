import { Check, CircleDot } from "lucide-react";

const ROUNDS = [
  { round: 1, name: "Formation" },
  { round: 2, name: "Challenge" },
  { round: 3, name: "Grounding" },
  { round: 4, name: "Verdict" },
];

type RoundTrackerProps = {
  currentRound: number;
  status: "idle" | "running" | "done" | "error";
};

export default function RoundTracker({ currentRound, status }: RoundTrackerProps) {
  return (
    <div className="grid grid-cols-2 gap-2 md:grid-cols-4">
      {ROUNDS.map((item) => {
        const complete = status === "done" || currentRound > item.round;
        const active = status === "running" && currentRound === item.round;
        return (
          <div
            className={`rounded-lg border px-4 py-3 ${
              active
                ? "border-white/30 bg-white/10 text-white"
                : complete
                  ? "border-emerald-500/30 bg-emerald-500/10 text-emerald-100"
                  : "border-zinc-800 bg-zinc-950/70 text-zinc-400"
            }`}
            key={item.round}
          >
            <div className="flex items-center gap-2 text-sm font-medium">
              {complete ? <Check size={16} /> : <CircleDot size={16} />}
              Round {item.round}
            </div>
            <div className="mt-1 text-xs">{item.name}</div>
          </div>
        );
      })}
    </div>
  );
}
