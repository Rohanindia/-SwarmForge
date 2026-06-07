from __future__ import annotations

import sqlite3
import threading
from pathlib import Path

from app.models import SwarmEvent, SwarmState


class SQLiteSwarmStorage:
    """Small SQLite-backed state store with JSON payloads for hackathon portability."""

    def __init__(self, database_path: Path):
        self.database_path = database_path
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.RLock()
        self._connection = sqlite3.connect(database_path, check_same_thread=False)
        self._connection.row_factory = sqlite3.Row

    def setup(self) -> None:
        with self._lock:
            self._connection.executescript(
                """
                create table if not exists runs (
                    id text primary key,
                    state_json text not null,
                    created_at text not null,
                    updated_at text not null
                );

                create table if not exists events (
                    id text primary key,
                    run_id text not null,
                    event_json text not null,
                    created_at text not null,
                    foreign key(run_id) references runs(id)
                );

                create index if not exists idx_events_run_id_created_at
                on events(run_id, created_at);
                """
            )
            self._connection.commit()

    def save_state(self, state: SwarmState) -> None:
        state.touch()
        payload = state.model_dump_json()
        with self._lock:
            self._connection.execute(
                """
                insert into runs (id, state_json, created_at, updated_at)
                values (?, ?, ?, ?)
                on conflict(id) do update set
                  state_json = excluded.state_json,
                  updated_at = excluded.updated_at
                """,
                (state.id, payload, state.createdAt, state.updatedAt),
            )
            self._connection.commit()

    def get_state(self, run_id: str) -> SwarmState | None:
        with self._lock:
            row = self._connection.execute(
                "select state_json from runs where id = ?",
                (run_id,),
            ).fetchone()
        if not row:
            return None
        return SwarmState.model_validate_json(row["state_json"])

    def list_states(self, limit: int = 20) -> list[SwarmState]:
        with self._lock:
            rows = self._connection.execute(
                "select state_json from runs order by updated_at desc limit ?",
                (limit,),
            ).fetchall()
        return [SwarmState.model_validate_json(row["state_json"]) for row in rows]

    def append_event(self, event: SwarmEvent) -> None:
        with self._lock:
            self._connection.execute(
                """
                insert or ignore into events (id, run_id, event_json, created_at)
                values (?, ?, ?, ?)
                """,
                (event.id, event.runId, event.model_dump_json(), event.timestamp),
            )
            self._connection.commit()

    def list_events(self, run_id: str) -> list[SwarmEvent]:
        with self._lock:
            rows = self._connection.execute(
                "select event_json from events where run_id = ? order by created_at asc",
                (run_id,),
            ).fetchall()
        return [SwarmEvent.model_validate_json(row["event_json"]) for row in rows]
