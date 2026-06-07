from __future__ import annotations

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import StreamingResponse

from app.demo_scenarios import list_scenarios
from app.models import RetrySwarmRequest, StartSwarmRequest
from app.orchestrator import SwarmOrchestrator

router = APIRouter(prefix="/api/swarm", tags=["swarm"])


def get_orchestrator(request: Request) -> SwarmOrchestrator:
    return request.app.state.orchestrator


@router.get("/scenarios")
async def scenarios():
    return [scenario.model_dump(mode="json") for scenario in list_scenarios()]


@router.post("/start")
async def start_swarm(payload: StartSwarmRequest, request: Request):
    orchestrator = get_orchestrator(request)
    state = await orchestrator.create_run(payload)
    return state.model_dump(mode="json")


@router.get("/{run_id}")
async def get_swarm(run_id: str, request: Request):
    state = request.app.state.storage.get_state(run_id)
    if not state:
        raise HTTPException(status_code=404, detail="Swarm run not found")
    return state.model_dump(mode="json")


@router.get("/{run_id}/events")
async def stream_events(run_id: str, request: Request):
    if not request.app.state.storage.get_state(run_id):
        raise HTTPException(status_code=404, detail="Swarm run not found")

    return StreamingResponse(
        request.app.state.event_bus.stream(run_id),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


@router.post("/{run_id}/retry")
async def retry_swarm(run_id: str, payload: RetrySwarmRequest, request: Request):
    orchestrator = get_orchestrator(request)
    state = await orchestrator.retry(run_id, payload.reason)
    if not state:
        raise HTTPException(status_code=404, detail="Swarm run not found")
    return state.model_dump(mode="json")
