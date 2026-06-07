from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import router
from app.config import get_settings
from app.core.events import EventBus
from app.llm import LLMClient
from app.logging_config import configure_logging
from app.orchestrator import SwarmOrchestrator
from app.storage import SQLiteSwarmStorage


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    configure_logging(settings.log_level)
    storage = SQLiteSwarmStorage(settings.sqlite_path)
    storage.setup()
    event_bus = EventBus(storage)
    llm = LLMClient(settings)
    app.state.settings = settings
    app.state.storage = storage
    app.state.event_bus = event_bus
    app.state.orchestrator = SwarmOrchestrator(settings, storage, event_bus, llm)
    yield


app = FastAPI(
    title="SwarmForge API",
    version="0.1.0",
    description="Multi-agent swarm orchestration API for verified execution plans.",
    lifespan=lifespan,
)

settings = get_settings()
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(router)


@app.get("/health")
async def health():
    return {"status": "ok", "service": "swarmforge-api"}
