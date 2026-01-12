from __future__ import annotations

import json
import secrets
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def utcnow_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass
class SessionPaths:
    root: Path
    session_dir: Path
    state_path: Path
    log_path: Path
    drafts_dir: Path


def get_session_paths(root: Path) -> SessionPaths:
    wc = root / ".worldchat"
    session_dir = wc / "session"
    drafts_dir = session_dir / "drafts"
    return SessionPaths(
        root=root,
        session_dir=session_dir,
        state_path=session_dir / "session_state.json",
        log_path=session_dir / "log.jsonl",
        drafts_dir=drafts_dir,
    )


def ensure_dirs(paths: SessionPaths) -> None:
    paths.session_dir.mkdir(parents=True, exist_ok=True)
    paths.drafts_dir.mkdir(parents=True, exist_ok=True)
    paths.log_path.parent.mkdir(parents=True, exist_ok=True)


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, obj: Any) -> None:
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def append_log(log_path: Path, entry: dict[str, Any]) -> None:
    line = json.dumps(entry, ensure_ascii=False)
    with log_path.open("a", encoding="utf-8") as f:
        f.write(line + "\n")


def new_session_id() -> str:
    return secrets.token_hex(8)


def load_samples(sample_atoms_path: Path | None) -> dict[str, Any]:
    if not sample_atoms_path:
        return {}
    p = sample_atoms_path.expanduser()
    if not p.exists() or not p.is_dir():
        return {}
    out: dict[str, Any] = {}
    for fp in sorted(p.glob("*.json")):
        atom_type = fp.stem.strip()
        try:
            out[atom_type] = read_json(fp)
        except Exception:
            # Ignore bad sample files; they'll be obvious in UI later if needed
            continue
    return out


def infer_allowed_fields(samples: dict[str, Any]) -> dict[str, list[str]]:
    allowed: dict[str, list[str]] = {}
    for atom_type, sample in samples.items():
        if isinstance(sample, dict):
            allowed[atom_type] = sorted(list(sample.keys()))
    return allowed
