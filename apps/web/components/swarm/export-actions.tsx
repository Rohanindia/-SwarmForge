"use client";

import type { SwarmState } from "@swarmforge/shared";
import { Download, Printer } from "lucide-react";
import { downloadMarkdown } from "@/lib/export";
import { Button } from "@/components/ui/button";

export function ExportActions({ state }: { state: SwarmState | null }) {
  const disabled = !state || state.status !== "completed";

  return (
    <div className="flex items-center gap-2">
      <Button
        type="button"
        variant="outline"
        size="icon"
        title="Download Markdown"
        disabled={disabled}
        onClick={() => state && downloadMarkdown(state)}
      >
        <Download className="h-4 w-4" />
      </Button>
      <Button
        type="button"
        variant="outline"
        size="icon"
        title="Print or Save PDF"
        disabled={disabled}
        onClick={() => window.print()}
      >
        <Printer className="h-4 w-4" />
      </Button>
    </div>
  );
}
