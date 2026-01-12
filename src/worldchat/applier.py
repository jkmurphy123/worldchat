from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .loaders import read_json, write_json


@dataclass
class ApplyResult:
    applied: bool
    errors: list[str]


class Applier:
    """
    Adapter layer: replace mock apply() with calls to your World Building CLI.
    For now we write atom JSON files into root/atoms/<atom_type>/<atom_id>.json
    """
    def __init__(self, root: Path):
        self.root = root

    def _atom_path(self, atom_type: str, atom_id: str) -> Path:
        # Simple file layout for mock mode
        base = self.root / "atoms" / atom_type
        base.mkdir(parents=True, exist_ok=True)
        # world.main -> world.main.json
        return base / f"{atom_id}.json"

    def apply_envelope(self, envelope: dict[str, Any]) -> ApplyResult:
        errors: list[str] = []
        for ch in envelope.get("changes", []):
            op = ch.get("op")
            atom_type = ch.get("atom_type")
            atom_id = ch.get("atom_id")
            payload = ch.get("payload", {})

            try:
                if op == "create_atom":
                    path = self._atom_path(atom_type, atom_id)
                    if path.exists():
                        # idempotent
                        continue
                    write_json(path, payload)

                elif op == "update_atom":
                    path = self._atom_path(atom_type, atom_id)
                    if not path.exists():
                        # create if missing in mock mode
                        write_json(path, payload)
                    else:
                        cur = read_json(path)
                        if not isinstance(cur, dict) or not isinstance(payload, dict):
                            raise ValueError("Non-object atom or patch.")
                        cur.update(payload)  # simplistic merge; swap with your MERGE_JSON
                        write_json(path, cur)

                elif op == "delete_atom":
                    path = self._atom_path(atom_type, atom_id)
                    if path.exists():
                        path.unlink()

                else:
                    errors.append(f"Unknown op: {op}")

            except Exception as e:
                errors.append(f"{op} {atom_type} {atom_id}: {e}")

        return ApplyResult(applied=(len(errors) == 0), errors=errors)
