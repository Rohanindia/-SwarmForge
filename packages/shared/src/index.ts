export type AgentName =
  | "PlannerAgent"
  | "ResearchAgent"
  | "ExecutorAgent"
  | "ValidatorAgent"
  | "PresenterAgent";

export type AgentStatus =
  | "pending"
  | "running"
  | "reworking"
  | "completed"
  | "failed";
export type RunStatus =
  | "queued"
  | "running"
  | "validating"
  | "reworking"
  | "completed"
  | "failed";

export interface PlanStep {
  id: string;
  title: string;
  owner: string;
  objective: string;
  actions: string[];
  successCriteria: string[];
  dependencies: string[];
  estimatedEffort: string;
}

export interface EvidenceNote {
  id: string;
  title: string;
  sourceType: "research" | "demo" | "llm" | "user" | "system";
  citation?: string;
  summary: string;
  relevance: string;
  confidence: number;
}

export interface RiskItem {
  id: string;
  title: string;
  severity: "low" | "medium" | "high";
  mitigation: string;
}

export interface AgentTrace {
  name: AgentName;
  status: AgentStatus;
  summary: string;
  confidence: number;
  iteration: number;
  startedAt?: string;
  completedAt?: string;
  artifacts: Record<string, unknown>;
  identity?: Record<string, any>;
  entraAgentId?: string;
}

export interface SwarmEvent {
  id: string;
  runId: string;
  type:
    | "run.created"
    | "run.started"
    | "agent.started"
    | "agent.completed"
    | "agent.failed"
    | "validation.failed"
    | "validation.passed"
    | "run.reworking"
    | "run.completed"
    | "run.failed";
  timestamp: string;
  agent?: AgentName;
  message: string;
  payload: Record<string, unknown>;
}

export interface SwarmState {
  id: string;
  goal: string;
  status: RunStatus;
  demoMode: boolean;
  scenarioId?: string;
  agents: Record<AgentName, AgentTrace>;
  plan: PlanStep[];
  evidence: EvidenceNote[];
  risks: RiskItem[];
  nextActions: string[];
  finalSummary: string;
  decisionPacketMarkdown: string;
  validatorFindings: string[];
  validationPasses: number;
  reworkCount: number;
  confidence: number;
  executionTimeMs: number;
  createdAt: string;
  updatedAt: string;
}

export interface SampleScenario {
  id: string;
  title: string;
  goal: string;
  accent: "cyan" | "emerald" | "amber" | "rose";
}

export const sampleScenarios: SampleScenario[] = [
  {
    id: "market-entry",
    title: "Market Entry",
    goal: "Build a 90-day execution plan for launching a privacy-first AI meeting assistant into mid-market healthcare teams.",
    accent: "cyan",
  },
  {
    id: "incident-response",
    title: "Incident Response",
    goal: "Create an executive-ready response plan for a suspected credential leak affecting a SaaS platform's enterprise customers.",
    accent: "rose",
  },
  {
    id: "cost-optimization",
    title: "Cloud Cost",
    goal: "Design a cross-functional program to reduce cloud spend by 22% in two quarters without slowing product delivery.",
    accent: "emerald",
  },
  {
    id: "grant-proposal",
    title: "Grant Sprint",
    goal: "Produce a verified workback plan for a climate-tech research team submitting a federal grant in 14 days.",
    accent: "amber",
  },
];
