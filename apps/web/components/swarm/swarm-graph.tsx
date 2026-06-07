import type { AgentName, AgentStatus, SwarmState } from "@swarmforge/shared";
import {
  Brain,
  FileCheck2,
  Hammer,
  Presentation,
  Search,
  ShieldCheck,
} from "lucide-react";
import { cn } from "@/lib/utils";

const agents: Array<{
  name: AgentName;
  label: string;
  icon: typeof Brain;
  position: string;
  color: string;
}> = [
  {
    name: "PlannerAgent",
    label: "Planner",
    icon: Brain,
    position: "left-[4%] top-1/2 -translate-y-1/2",
    color: "text-cyan-300",
  },
  {
    name: "ResearchAgent",
    label: "Research",
    icon: Search,
    position: "right-[4%] top-1/2 -translate-y-1/2",
    color: "text-emerald-300",
  },
  {
    name: "ExecutorAgent",
    label: "Executor",
    icon: Hammer,
    position: "left-[4%] bottom-0",
    color: "text-amber-300",
  },
  {
    name: "ValidatorAgent",
    label: "Validator",
    icon: ShieldCheck,
    position: "right-[4%] bottom-0",
    color: "text-rose-300",
  },
  {
    name: "PresenterAgent",
    label: "Presenter",
    icon: Presentation,
    position: "left-1/2 top-0 -translate-x-1/2",
    color: "text-violet-300",
  },
];

const statusClass: Record<AgentStatus, string> = {
  pending: "border-white/15 bg-[#14161c] text-white/62",
  running: "border-cyan-300/70 bg-[#13212c] text-white",
  reworking: "border-amber-300/80 bg-[#251e16] text-white",
  completed: "border-emerald-300/80 bg-[#12221a] text-white",
  failed: "border-rose-300/80 bg-[#261619] text-white",
};

export function SwarmGraph({ state }: { state: SwarmState | null }) {
  return (
    <div className="dark-panel relative min-h-[560px] overflow-hidden pt-12 px-5 pb-5 flex flex-col justify-between">
      <div className="flex items-start justify-between gap-4">
        <div>
          <div className="text-xs font-semibold uppercase text-white/58">
            Live Swarm Topology
          </div>
          <h2 className="mt-1 text-2xl font-bold">
            Orchestrated parallel work
          </h2>
        </div>
        <div className="rounded-md border border-white/10 bg-white/10 px-3 py-2 text-xs font-semibold text-white/78">
          {state?.status ?? "idle"}
        </div>
      </div>

      <div className="relative w-full flex-1 mt-16 min-h-[380px]">
        <svg className="absolute inset-0 h-full w-full" aria-hidden="true">
          <line
            x1="50%"
            y1="50%"
            x2="14%"
            y2="50%"
            stroke="rgba(255,255,255,.18)"
            strokeWidth="2"
          />
          <line
            x1="50%"
            y1="50%"
            x2="86%"
            y2="50%"
            stroke="rgba(255,255,255,.18)"
            strokeWidth="2"
          />
          <line
            x1="50%"
            y1="50%"
            x2="14%"
            y2="90%"
            stroke="rgba(255,255,255,.18)"
            strokeWidth="2"
          />
          <line
            x1="50%"
            y1="50%"
            x2="86%"
            y2="90%"
            stroke="rgba(255,255,255,.18)"
            strokeWidth="2"
          />
          <line
            x1="50%"
            y1="50%"
            x2="50%"
            y2="10%"
            stroke="rgba(255,255,255,.18)"
            strokeWidth="2"
          />
        </svg>

        <div className="absolute left-1/2 top-1/2 grid h-28 w-28 -translate-x-1/2 -translate-y-1/2 place-items-center rounded-full border border-white/20 bg-[#151a17] shadow-2xl">
          <div className="absolute inset-0 rounded-full bg-emerald-300/20 agent-pulse" />
          <div className="relative text-center">
            <FileCheck2 className="mx-auto h-7 w-7 text-white" />
            <div className="mt-2 text-xs font-bold uppercase text-white/76">
              Orchestrator
            </div>
          </div>
        </div>

        {agents.map((agent) => {
          const trace = state?.agents[agent.name];
          const Icon = agent.icon;
          const status = trace?.status ?? "pending";
          return (
            <div
              key={agent.name}
              className={cn(
                "absolute min-w-[140px] w-40 rounded-md border p-3 shadow-lg transition",
                agent.position,
                statusClass[status],
              )}
            >
              <div className="flex items-center gap-2">
                <Icon className={cn("h-5 w-5", agent.color)} />
                <span className="text-sm font-bold">{agent.label}</span>
              </div>
              <div className="mt-2 text-xs uppercase text-white/62">{status}</div>
              <div className="mt-1 h-1.5 overflow-hidden rounded-full bg-white/12">
                <div
                  className="h-full rounded-full bg-white"
                  style={{
                    width: `${Math.max(8, Math.round((trace?.confidence ?? 0.08) * 100))}%`,
                  }}
                />
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
