# SwarmForge ⚡
### Verified Multi-Agent Execution Planning — Microsoft Build AI Hackathon 2026

> One goal. Five specialized AI agents. A validated, evidence-backed 
> executive decision packet in under 30 seconds.

![live mode](https://img.shields.io/badge/mode-live%20AI-brightgreen)
![agents](https://img.shields.io/badge/agents-5%20specialized-blue)
![governance](https://img.shields.io/badge/governance-Microsoft%20Entra%20Agent%20ID-0078d4)
![search](https://img.shields.io/badge/research-Tavily%20web%20search-orange)

## 🎯 What is SwarmForge?

SwarmForge turns a single goal into a verified, executive-grade 
execution plan through a live multi-agent swarm. Every agent has 
a Microsoft Entra Agent ID, every evidence note has a real web 
citation, and every plan passes a quality gate before delivery.

## 🤖 The 5-Agent Swarm

| Agent | Role | Governed By |
|-------|------|-------------|
| PlannerAgent | Decomposes goal into measurable steps | Entra Agent ID |
| ResearchAgent | Gathers real web evidence via Tavily | Entra Agent ID |
| ExecutorAgent | Builds owned workstreams with artifacts | Entra Agent ID |
| ValidatorAgent | Quality gates and triggers rework loops | Entra Agent ID |
| PresenterAgent | Compiles final decision packet | Entra Agent ID |

## 🏗️ Architecture

```mermaid
flowchart LR
  UI[Next.js Dashboard] --> API[FastAPI Swarm API]
  API --> Store[(SQLite Run/Event Store)]
  API --> Orchestrator[Swarm Orchestrator]
  Orchestrator --> Planner[PlannerAgent]
  Orchestrator --> Research[ResearchAgent]
  Orchestrator --> Executor[ExecutorAgent]
  Orchestrator --> Validator[ValidatorAgent]
  Orchestrator --> Presenter[PresenterAgent]
  Research -. parallel .- Executor
  Validator -->|rework required| Research
  Validator -->|rework required| Executor
  API -->|SSE| UI
```

## 🔐 Microsoft Governance Layer

Each agent is issued a **Microsoft Entra Agent ID** at run time:
- Cryptographically scoped to each run
- Full audit lineage via Audit Trail panel
- Access control and identity tracing per agent
- Aligns with Microsoft Foundry Control Plane architecture

## ⚡ Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | Next.js 15, TypeScript, Tailwind CSS |
| Backend | Python, FastAPI, Pydantic, Uvicorn |
| Database | SQLite (run/state/event persistence) |
| Streaming | Server-Sent Events (SSE) |
| LLM | Groq (LLaMA 3.3 70B) |
| Web Search | Tavily API (real citations) |
| Governance | Microsoft Entra Agent ID |

## 🚀 Quick Start

```bash
# Install dependencies
pnpm install
pip install -r apps/api/requirements.txt

# Set up environment
cp .env.example .env
# Add: GROQ_API_KEY, TAVILY_API_KEY

# Run
pnpm dev
```

Open http://localhost:3001

## 🎯 Example Goals

- "Build a 6-month market entry plan for an AI compliance tool for India's SME landscape"
- "Create a go-to-market strategy for a B2B SaaS targeting remote engineering teams"
- "Design a 90-day incident response plan for a fintech startup"

## 🏆 Microsoft Build AI Hackathon 2026

Built for the **Agent Swarms track** — demonstrating governed, 
auditable multi-agent orchestration with Microsoft identity 
primitives and real-time execution planning.

**Track:** Agent Swarms
**Category:** Enterprise AI Governance
**Demo:** Live multi-agent compliance swarm for India's SME market
