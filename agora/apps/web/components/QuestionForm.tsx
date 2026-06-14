"use client";

import { Play, RotateCcw } from "lucide-react";
import { FormEvent, useState } from "react";

const DEMO_QUESTION =
  "Should this patient be started on metformin or insulin?\n\nPatient context: Type 2 diabetes, eGFR 52 (reduced kidney function), no prior medication.";

type QuestionFormProps = {
  onStart: (question: string) => void;
  onReset: () => void;
  status: "idle" | "running" | "done" | "error";
};

export default function QuestionForm({ onStart, onReset, status }: QuestionFormProps) {
  const [question, setQuestion] = useState(DEMO_QUESTION);
  const isRunning = status === "running";

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!question.trim() || isRunning) {
      return;
    }
    onStart(question);
  }

  return (
    <form className="rounded-lg border border-zinc-800 bg-zinc-950/76 p-4" onSubmit={submit}>
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-semibold text-white">Agora</h1>
          <p className="mt-1 text-sm text-zinc-400">
            Adversarial deliberation with explicit dissent and local citations.
          </p>
        </div>
        <div className="flex gap-2">
          <button
            aria-label="Reset debate"
            className="inline-flex h-10 w-10 items-center justify-center rounded border border-zinc-700 bg-zinc-900 text-zinc-200 hover:bg-zinc-800"
            onClick={onReset}
            type="button"
          >
            <RotateCcw size={17} />
          </button>
          <button
            className="inline-flex h-10 items-center gap-2 rounded bg-white px-4 text-sm font-semibold text-zinc-950 hover:bg-zinc-200 disabled:cursor-not-allowed disabled:opacity-55"
            disabled={isRunning}
            type="submit"
          >
            <Play size={16} />
            {isRunning ? "Running" : "Start Deliberation"}
          </button>
        </div>
      </div>
      <textarea
        className="mt-4 min-h-[132px] w-full resize-y rounded-lg border border-zinc-800 bg-zinc-900/82 p-4 text-sm leading-6 text-zinc-100 placeholder:text-zinc-600"
        onChange={(event) => setQuestion(event.target.value)}
        value={question}
      />
    </form>
  );
}
