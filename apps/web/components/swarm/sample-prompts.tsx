import { sampleScenarios, type SampleScenario } from "@swarmforge/shared";
import { cn } from "@/lib/utils";

const accentClasses: Record<SampleScenario["accent"], string> = {
  cyan: "border-cyan-300 bg-cyan-50 text-cyan-950",
  emerald: "border-emerald-300 bg-emerald-50 text-emerald-950",
  amber: "border-amber-300 bg-amber-50 text-amber-950",
  rose: "border-rose-300 bg-rose-50 text-rose-950",
};

export function SamplePrompts({
  activeId,
  onSelect,
}: {
  activeId: string;
  onSelect: (scenario: SampleScenario) => void;
}) {
  return (
    <div className="grid gap-2 sm:grid-cols-2">
      {sampleScenarios.map((scenario) => (
        <button
          key={scenario.id}
          type="button"
          onClick={() => onSelect(scenario)}
          className={cn(
            "rounded-md border px-3 py-2 text-left text-sm font-semibold transition hover:-translate-y-0.5 hover:shadow-sm",
            accentClasses[scenario.accent],
            activeId === scenario.id && "ring-2 ring-foreground/20",
          )}
        >
          <span>{scenario.title}</span>
        </button>
      ))}
    </div>
  );
}
