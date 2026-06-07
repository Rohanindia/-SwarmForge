"use client";

import { useEffect, useRef, useState } from "react";
import type {
  SampleScenario,
  SwarmEvent,
  SwarmState,
} from "@swarmforge/shared";
import { sampleScenarios } from "@swarmforge/shared";
import { Play, RefreshCcw, Sparkles } from "lucide-react";
import { AgentTimeline } from "@/components/swarm/agent-timeline";
import { AuditTrail } from "@/components/swarm/audit-trail";
import { DecisionPacket } from "@/components/swarm/decision-packet";
import { EvidencePanel } from "@/components/swarm/evidence-panel";
import { ExportActions } from "@/components/swarm/export-actions";
import { MetricsStrip } from "@/components/swarm/metrics-strip";
import { PlanPanel } from "@/components/swarm/plan-panel";
import { SamplePrompts } from "@/components/swarm/sample-prompts";
import { SwarmGraph } from "@/components/swarm/swarm-graph";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Textarea } from "@/components/ui/textarea";
import { retrySwarm, startSwarm } from "@/lib/api";
import { cn } from "@/lib/utils";

function isTerminal(status?: SwarmState["status"]) {
  return status === "completed" || status === "failed";
}

export function SwarmConsole() {
  const [activeScenario, setActiveScenario] = useState(sampleScenarios[0].id);
  const [goal, setGoal] = useState(sampleScenarios[0].goal);
  const [state, setState] = useState<SwarmState | null>(null);
  const [events, setEvents] = useState<SwarmEvent[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const eventSourceRef = useRef<EventSource | null>(null);

  useEffect(() => {
    return () => eventSourceRef.current?.close();
  }, []);

  const connectEvents = (runId: string) => {
    eventSourceRef.current?.close();
    const source = new EventSource(`/api/swarm/${runId}/events`);
    eventSourceRef.current = source;

    source.addEventListener("swarm-event", (message) => {
      const event = JSON.parse(message.data) as SwarmEvent;
      setEvents((current) => {
        if (current.some((item) => item.id === event.id)) return current;
        return [...current, event];
      });

      const payload = event.payload as { state?: SwarmState };
      if (payload.state) {
        setState(payload.state);
        if (isTerminal(payload.state.status)) {
          setBusy(false);
          source.close();
        }
      }
    });

    source.onerror = () => {
      if (!isTerminal(state?.status)) {
        setError(
          "Live event stream disconnected. The run state can still be refreshed from the API.",
        );
      }
      source.close();
      setBusy(false);
    };
  };

  const start = async () => {
    setBusy(true);
    setError(null);
    setEvents([]);
    try {
      const nextState = await startSwarm({
        goal,
        demoMode: false,
        scenarioId: undefined,
      });
      setState(nextState);
      connectEvents(nextState.id);
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Unable to start swarm run.",
      );
      setBusy(false);
    }
  };

  const retry = async () => {
    if (!state) return;
    setBusy(true);
    setError(null);
    try {
      const nextState = await retrySwarm(
        state.id,
        "Dashboard retry requested: increase proof artifacts and re-run validation.",
      );
      setState(nextState);
      connectEvents(nextState.id);
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Unable to retry swarm run.",
      );
      setBusy(false);
    }
  };

  const selectScenario = (scenario: SampleScenario) => {
    setActiveScenario(scenario.id);
    setGoal(scenario.goal);
  };

  return (
    <main className="mx-auto min-h-screen w-full max-w-[1500px] px-4 py-5 sm:px-6 lg:px-8">
      <header className="no-print mb-5 flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">
        <div>
          <div className="flex items-center gap-3">
            <div className="grid h-11 w-11 place-items-center rounded-md bg-foreground text-white">
              <Sparkles className="h-5 w-5" />
            </div>
            <div>
              <h1 className="text-3xl font-bold">SwarmForge</h1>
              <p className="text-sm text-muted-foreground">
                Verified multi-agent execution planning
              </p>
            </div>
          </div>
        </div>
        <div className="flex items-center gap-2">
          <Badge>live mode</Badge>
          <ExportActions state={state} />
        </div>
      </header>

      <div className="no-print mb-5">
        <MetricsStrip state={state} />
      </div>

      <div className="grid gap-5 xl:grid-cols-[420px_1fr_430px]">
        <section className="panel no-print p-5">
          <div className="flex items-start justify-between gap-3">
            <div>
              <div className="text-xs font-semibold uppercase text-muted-foreground">
                Mission Input
              </div>
              <h2 className="mt-1 text-xl font-bold">One goal, five agents</h2>
            </div>
          </div>

          <div className="mt-5">
            <Textarea
              value={goal}
              onChange={(event) => setGoal(event.target.value)}
            />
          </div>

          <div className="mt-4 flex gap-2">
            <Button
              type="button"
              size="lg"
              className="flex-1"
              onClick={start}
              disabled={busy || goal.length < 8}
            >
              <Play className="h-4 w-4" />
              Start Swarm
            </Button>
            <Button
              type="button"
              variant="outline"
              size="lg"
              onClick={retry}
              disabled={!state || busy}
            >
              <RefreshCcw className="h-4 w-4" />
              Retry
            </Button>
          </div>

          {error ? (
            <div className="mt-4 rounded-md border border-rose-200 bg-rose-50 p-3 text-sm text-rose-800">
              {error}
            </div>
          ) : null}

          <div className="mt-6">
            <div className="mb-3 text-xs font-semibold uppercase text-muted-foreground">
              Sample prompts
            </div>
            <SamplePrompts
              activeId={activeScenario}
              onSelect={selectScenario}
            />
          </div>
        </section>

        <div className="space-y-5">
          <SwarmGraph state={state} />
          <PlanPanel state={state} />
        </div>

        <div className="space-y-5">
          <AgentTimeline state={state} events={events} />
          <EvidencePanel state={state} />
          <DecisionPacket state={state} />
          <AuditTrail state={state} events={events} />
        </div>
      </div>
    </main>
  );
}
