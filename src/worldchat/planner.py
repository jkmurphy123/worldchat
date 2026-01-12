from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from .constants import SECTIONS, TASKS


@dataclass
class TaskDef:
    task_id: str
    section_id: str
    title: str
    priority: int
    allow_creativity: bool


def default_taskboard() -> dict[str, Any]:
    sections = [{"section_id": sid, "title": title, "status": "pending"} for sid, title in SECTIONS]
    tasks = []
    for task_id, section_id, title, priority, allow_creativity in TASKS:
        tasks.append({
            "task_id": task_id,
            "section_id": section_id,
            "title": title,
            "status": "pending",
            "priority": priority,
            "allow_creativity": allow_creativity,
            "attempts": 0,
            "last_error": None,
            "inputs": {},
            "draft_path": None,
            "applied_at": None,
            "history": [],
        })
    return {"sections": sections, "tasks": tasks}


def pick_next_task(taskboard: dict[str, Any], cursor_task_id: str | None = None) -> dict[str, Any] | None:
    tasks = taskboard["tasks"]

    if cursor_task_id:
        for t in tasks:
            if t["task_id"] == cursor_task_id and t["status"] in ("pending", "drafted", "failed", "blocked"):
                return t

    # Otherwise pick highest priority pending/failed
    candidates = [t for t in tasks if t["status"] in ("pending", "failed", "blocked")]
    if not candidates:
        return None
    candidates.sort(key=lambda x: (-int(x.get("priority", 0)), x["task_id"]))
    return candidates[0]


def find_section(taskboard: dict[str, Any], section_id: str) -> dict[str, Any] | None:
    for s in taskboard["sections"]:
        if s["section_id"] == section_id:
            return s
    return None
