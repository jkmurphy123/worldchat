from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass
class DraftContext:
    task_id: str
    section_id: str
    task_title: str
    allow_creativity: bool
    author_answers: dict[str, Any]
    known_facts: dict[str, Any]
    atoms_summary: dict[str, Any]
    allowed_fields: dict[str, list[str]]
    samples: dict[str, Any]


class Drafter:
    """
    Replace draft() with an OpenAI API call later.
    For now this returns a deterministic mock envelope so the loop works.
    """
    def __init__(self, model: str = "mock"):
        self.model = model

    def draft(self, ctx: DraftContext) -> dict[str, Any]:
        # Minimal mock logic: if overview.expand, produce an update to world.world
        if ctx.task_id == "overview.expand":
            blurb = ctx.author_answers.get("blurb", "").strip() or "A world of tight corridors and tighter rules."
            return {
                "intent": "draft_changes",
                "task_id": ctx.task_id,
                "changes": [
                    {
                        "op": "update_atom",
                        "atom_type": "world",
                        "atom_id": "world.main",
                        "payload": {
                            "summary": blurb,
                            "tone_keywords": ctx.author_answers.get("tone_keywords", ["procedural", "quiet-dread"])
                        },
                        "reason": "Expand the author blurb into structured world fields.",
                        "links": []
                    }
                ],
                "preview": {
                    "summary_bullets": [
                        "Update world.main with summary + tone keywords."
                    ],
                    "risk_notes": []
                },
                "questions": []
            }

        # Generic placeholder change
        return {
            "intent": "draft_changes",
            "task_id": ctx.task_id,
            "changes": [
                {
                    "op": "create_atom",
                    "atom_type": "note",
                    "atom_id": f"note.{ctx.task_id.replace('.', '_')}",
                    "payload": {
                        "id": f"note.{ctx.task_id.replace('.', '_')}",
                        "text": f"Placeholder draft for task {ctx.task_id}."
                    },
                    "reason": "Placeholder while API integration is pending.",
                    "links": []
                }
            ],
            "preview": {
                "summary_bullets": [f"Create placeholder note for {ctx.task_id}."],
                "risk_notes": ["Replace this mock drafter with the OpenAI-backed drafter."]
            },
            "questions": []
        }
