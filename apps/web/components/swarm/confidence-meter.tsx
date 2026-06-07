import { Activity } from "lucide-react";
import { formatPercent } from "@/lib/utils";

export function ConfidenceMeter({ value }: { value: number }) {
  const percent = Math.round(value * 100);
  return (
    <div className="flex items-center gap-4">
      <div
        className="grid h-24 w-24 place-items-center rounded-full"
        style={{
          background: `conic-gradient(#10b981 ${percent * 3.6}deg, #e5e7eb 0deg)`,
        }}
      >
        <div className="grid h-20 w-20 place-items-center rounded-full bg-white">
          <div className="text-center">
            <div className="text-2xl font-bold text-foreground">
              {formatPercent(value)}
            </div>
            <div className="text-[10px] font-semibold uppercase text-muted-foreground">
              score
            </div>
          </div>
        </div>
      </div>
      <div>
        <div className="flex items-center gap-2 text-sm font-semibold">
          <Activity className="h-4 w-4 text-emerald-600" />
          Confidence Meter
        </div>
        <p className="mt-1 max-w-48 text-sm leading-5 text-muted-foreground">
          Composite score from planner clarity, evidence coverage, execution
          specificity, and validator approval.
        </p>
      </div>
    </div>
  );
}
