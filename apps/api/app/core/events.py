from __future__ import annotations

import asyncio
import json
from collections import defaultdict
from typing import AsyncIterator

from app.models import SwarmEvent
from app.storage import SQLiteSwarmStorage


class EventBus:
    def __init__(self, storage: SQLiteSwarmStorage):
        self.storage = storage
        self._subscribers: dict[str, set[asyncio.Queue[SwarmEvent]]] = defaultdict(set)

    async def publish(self, event: SwarmEvent) -> None:
        self.storage.append_event(event)
        for queue in list(self._subscribers[event.runId]):
            queue.put_nowait(event)

    async def stream(self, run_id: str) -> AsyncIterator[str]:
        queue: asyncio.Queue[SwarmEvent] = asyncio.Queue()
        self._subscribers[run_id].add(queue)
        try:
            for event in self.storage.list_events(run_id):
                yield self._format_sse(event)

            while True:
                try:
                    event = await asyncio.wait_for(queue.get(), timeout=15)
                    yield self._format_sse(event)
                    if event.type in {"run.completed", "run.failed"}:
                        break
                except TimeoutError:
                    yield ": heartbeat\n\n"
        finally:
            self._subscribers[run_id].discard(queue)

    @staticmethod
    def _format_sse(event: SwarmEvent) -> str:
        data = json.dumps(event.model_dump(mode="json"), ensure_ascii=False)
        return f"event: swarm-event\ndata: {data}\n\n"
