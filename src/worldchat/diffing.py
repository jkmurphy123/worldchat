from __future__ import annotations

from typing import Any


def summarize_envelope(envelope: dict[str, Any]) -> list[str]:
    """
    Human-friendly summary bullets.
    """
    bullets: list[str] = []
    for ch in envelope.get("changes", []):
        op = ch.get("op")
        atom_id = ch.get("atom_id")
        atom_type = ch.get("atom_type")
        reason = ch.get("reason", "")
        line = f"{op}: {atom_type} {atom_id}"
        if reason:
            line += f"  ({reason})"
        bullets.append(line)
    return bullets


def compact_json(obj: Any, max_len: int = 900) -> str:
    import json
    s = json.dumps(obj, ensure_ascii=False, indent=2)
    if len(s) <= max_len:
        return s
    return s[:max_len] + "\n…(truncated)…"
