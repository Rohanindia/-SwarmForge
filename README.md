# SwarmForge

SwarmForge is a production-ready hackathon project that turns one user goal into a verified execution plan using a visible multi-agent swarm. It demonstrates planning, parallel research, execution, validation, rework, and final synthesis through a polished live dashboard.

## What It Shows

- A central orchestrator creates shared task state and coordinates five specialized agents.
- PlannerAgent decomposes the goal into an executive-grade plan.
- ResearchAgent gathers evidence/source notes in parallel lanes.
- ExecutorAgent converts the plan into owned workstreams and next actions.
- ValidatorAgent scores quality and can trigger rework before approval.
- PresenterAgent assembles the final decision packet with risks, evidence, confidence, and next actions.

## Stack

- Frontend: Next.js, TypeScript, Tailwind, shadcn-style UI primitives
- Backend: Python, FastAPI, Pydantic
- AI orchestration: AutoGen/Semantic Kernel style typed multi-agent flow
- LLM provider: Azure OpenAI-compatible interface
- Storage: SQLite-backed run/event store
- Streaming: Server-Sent Events
- Containerization: Docker and Docker Compose
- Optional queue profile: Redis service included for extension

## Quick Start

1. Copy environment variables:

```bash
cp .env.example .env
```

2. Install frontend dependencies:

```bash
pnpm install
```

3. Install API dependencies:

```bash
cd apps/api
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
```

On Windows PowerShell, activate the API environment with:

```powershell
apps\api\.venv\Scripts\Activate.ps1
```

4. Run both services:

```bash
pnpm dev
```

Open `http://localhost:3000`.

## Docker

```bash
cp .env.example .env
docker compose up --build
```

Frontend: `http://localhost:3000`

API: `http://localhost:8000`

## Azure OpenAI

SwarmForge runs in deterministic demo mode when Azure OpenAI variables are empty. To use a live Azure OpenAI-compatible deployment, set:

```env
AZURE_OPENAI_ENDPOINT=
AZURE_OPENAI_API_KEY=
AZURE_OPENAI_DEPLOYMENT=
AZURE_OPENAI_API_VERSION=2024-10-21
DEMO_MODE=false
```

The API uses JSON-mode completions and falls back to deterministic agent outputs if the provider is unavailable.

## API

### `POST /api/swarm/start`

Starts a run.

```json
{
  "goal": "Build a 90-day market entry plan for a privacy-first AI meeting assistant.",
  "demoMode": true,
  "scenarioId": "market-entry"
}
```

### `GET /api/swarm/:id`

Returns structured run state for the frontend.

### `GET /api/swarm/:id/events`

Streams live `swarm-event` Server-Sent Events. Each event includes a state snapshot in `payload.state`.

### `POST /api/swarm/:id/retry`

Queues a validator-driven retry pass.

```json
{
  "reason": "Increase proof artifacts and re-run validation."
}
```

## Architecture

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

## Demo Flow

1. Open the dashboard and keep Demo mode enabled.
2. Click a sample prompt such as Market Entry or Incident Response.
3. Start the swarm.
4. Watch PlannerAgent complete first, then ResearchAgent and ExecutorAgent work in parallel.
5. ValidatorAgent blocks the first demo pass, creates rework instructions, and sends the swarm back through research/execution.
6. PresenterAgent creates the final decision packet.
7. Export the packet as Markdown or use print to save as PDF.

## Project Structure

```text
apps/
  api/
    app/
      agents/          Specialized swarm agents
      api/             FastAPI routes
      core/            SSE event bus
      llm/             Azure OpenAI-compatible client
      storage/         SQLite run/event persistence
      orchestrator.py  Shared-state orchestration and rework loop
  web/
    app/               Next.js app router
    components/        Dashboard and UI components
    lib/               API/export utilities
packages/
  shared/              TypeScript contracts and sample scenarios
```

## Hackathon Notes

- The UI intentionally shows topology, timeline, evidence, validation, metrics, and the final packet at once, so judges can see swarm behavior without reading logs.
- Demo mode is deterministic and self-contained for unreliable venue Wi-Fi.
- The validator is not cosmetic: it scores the shared state and triggers parallel rework when the quality gate fails.
- SQLite stores full run state and events, making demos replayable and easy to inspect.

## Useful Commands

```bash
pnpm dev
pnpm build
pnpm typecheck
cd apps/api && python -m uvicorn app.main:app --reload --port 8000
docker compose up --build
```
