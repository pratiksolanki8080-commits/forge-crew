from __future__ import annotations

from dataclasses import dataclass, field
from threading import Lock
from typing import Any


@dataclass
class Blackboard:
    """
    Shared structured memory for a crew.

    - facts: durable observations (key -> value)
    - tasks: open work items (id -> dict)
    - artifacts: larger outputs (name -> payload)
    - log: append-only event trail
    """

    facts: dict[str, Any] = field(default_factory=dict)
    tasks: dict[str, dict[str, Any]] = field(default_factory=dict)
    artifacts: dict[str, Any] = field(default_factory=dict)
    log: list[dict[str, Any]] = field(default_factory=list)
    _lock: Lock = field(default_factory=Lock, repr=False)

    def set_fact(self, key: str, value: Any, *, by: str = "system") -> None:
        with self._lock:
            self.facts[key] = value
            self.log.append({"type": "fact", "key": key, "by": by})

    def get_fact(self, key: str, default: Any = None) -> Any:
        return self.facts.get(key, default)

    def add_task(self, task_id: str, title: str, *, by: str = "system", **meta: Any) -> None:
        with self._lock:
            self.tasks[task_id] = {"title": title, "status": "open", "by": by, **meta}
            self.log.append({"type": "task_add", "id": task_id, "by": by})

    def complete_task(self, task_id: str, *, by: str = "system") -> None:
        with self._lock:
            if task_id in self.tasks:
                self.tasks[task_id]["status"] = "done"
                self.log.append({"type": "task_done", "id": task_id, "by": by})

    def open_tasks(self) -> list[tuple[str, dict[str, Any]]]:
        return [(tid, t) for tid, t in self.tasks.items() if t.get("status") == "open"]

    def put_artifact(self, name: str, payload: Any, *, by: str = "system") -> None:
        with self._lock:
            self.artifacts[name] = payload
            self.log.append({"type": "artifact", "name": name, "by": by})

    def note(self, message: str, *, by: str = "system") -> None:
        with self._lock:
            self.log.append({"type": "note", "message": message, "by": by})

    def snapshot(self) -> dict[str, Any]:
        with self._lock:
            return {
                "facts": dict(self.facts),
                "tasks": dict(self.tasks),
                "artifacts_keys": list(self.artifacts.keys()),
                "log_len": len(self.log),
            }
