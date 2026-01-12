from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any


DEFAULT_CONFIG_FILENAMES = ["worldchat.json", "config/worldchat.json"]


@dataclass(frozen=True)
class WorldChatConfig:
    sample_atoms_path: Path | None = None
    use_samples_for_validation: bool = True
    use_samples_for_prompting: bool = True

    @staticmethod
    def from_dict(d: dict[str, Any]) -> "WorldChatConfig":
        wc = d.get("worldchat", d)  # allow either top-level or nested
        sap = wc.get("sample_atoms_path")
        return WorldChatConfig(
            sample_atoms_path=Path(sap).expanduser() if sap else None,
            use_samples_for_validation=bool(wc.get("use_samples_for_validation", True)),
            use_samples_for_prompting=bool(wc.get("use_samples_for_prompting", True)),
        )


def find_config_file(cwd: Path | None = None) -> Path | None:
    cwd = cwd or Path.cwd()
    for rel in DEFAULT_CONFIG_FILENAMES:
        p = cwd / rel
        if p.exists() and p.is_file():
            return p
    return None


def load_config(path: Path | None = None) -> WorldChatConfig:
    if path is None:
        path = find_config_file()
    if path is None:
        return WorldChatConfig()
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return WorldChatConfig.from_dict(data)
    except Exception:
        # Config should never crash the program; fall back safely.
        return WorldChatConfig()
