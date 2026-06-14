"use client";

import AgentCard from "@/components/AgentCard";
import DebateTrace from "@/components/DebateTrace";
import QuestionForm from "@/components/QuestionForm";
import RoundTracker from "@/components/RoundTracker";
import VerdictCard from "@/components/VerdictCard";
import { useDeliberation } from "@/lib/useDeliberation";
import type { AgentName } from "@/lib/types";

const AGENTS: AgentName[] = [
  "Empiricist",
  "Rationalist",
  "Devils Advocate",
  "Synthesizer",
  "Judge",
];

export default function Home() {
  const { state, start, reset } = useDeliberation();

  return (
    <main className="mx-auto flex min-h-screen w-full max-w-[1600px] flex-col gap-5 px-4 py-5 md:px-6 lg:px-8">
      <QuestionForm onReset={reset} onStart={start} status={state.status} />
      {state.error && (
        <div className="rounded-lg border border-red-500/30 bg-red-500/10 px-4 py-3 text-sm text-red-100">
          {state.error}
        </div>
      )}
      <RoundTracker currentRound={state.currentRound} status={state.status} />

      <section className="grid gap-3 sm:grid-cols-2 xl:grid-cols-5">
        {AGENTS.map((agent) => (
          <AgentCard
            isActive={state.status === "running" && state.currentRound <= 2}
            key={agent}
            name={agent}
            position={state.positions[agent]}
          />
        ))}
      </section>

      <section className="grid gap-5 xl:grid-cols-[minmax(0,1fr)_minmax(420px,0.72fr)]">
        <DebateTrace items={state.timeline} />
        <VerdictCard verdict={state.verdict} />
      </section>
    </main>
  );
}
