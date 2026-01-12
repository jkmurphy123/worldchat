from __future__ import annotations

from pathlib import Path
from typing import Any

from .config import WorldChatConfig
from .diffing import summarize_envelope, compact_json
from .drafter import Drafter, DraftContext
from .loaders import (
    append_log,
    ensure_dirs,
    get_session_paths,
    load_samples,
    infer_allowed_fields,
    read_json,
    utcnow_iso,
    write_json,
    new_session_id,
)
from .planner import default_taskboard, pick_next_task
from .ui import (
    console,
    show_header,
    show_task,
    ask_free_text,
    show_preview,
    choose_action,
)
from .validate import soft_validate_patch_envelope, soft_validate_changes_against_samples
from .applier import Applier


def _default_state(store_id: str) -> dict[str, Any]:
    tb = default_taskboard()
    return {
        "version": 1,
        "store_id": store_id,
        "session_id": new_session_id(),
        "created_at": utcnow_iso(),
        "updated_at": utcnow_iso(),
        "cursor": {"section_id": "overview", "task_id": "overview.blurb"},
        "author_prefs": {
            "tone": {"keywords": [], "avoid": [], "target_reading_level": "default"},
            "boundaries": {"hard_facts": [], "no_go": [], "must_include": []},
            "style_profiles": [],
            "notes": ""
        },
        "taskboard": tb,
        "created_atoms": []
    }


def load_or_create_state(root: Path, store_id: str) -> tuple[dict[str, Any], Path]:
    paths = get_session_paths(root)
    ensure_dirs(paths)
    if paths.state_path.exists():
        return read_json(paths.state_path), paths.state_path
    state = _default_state(store_id)
    write_json(paths.state_path, state)
    return state, paths.state_path


def run_loop(root: Path, store_id: str, cfg: WorldChatConfig, model: str = "mock") -> None:
    state, state_path = load_or_create_state(root, store_id)
    paths = get_session_paths(root)
    ensure_dirs(paths)

    samples = load_samples(cfg.sample_atoms_path)
    allowed_fields = infer_allowed_fields(samples)

    drafter = Drafter(model=model)
    applier = Applier(root=root)

    show_header("WorldChat session", f"root={root}  store_id={store_id}")

    while True:
        state["updated_at"] = utcnow_iso()

        cursor_task_id = state.get("cursor", {}).get("task_id")
        task = pick_next_task(state["taskboard"], cursor_task_id=cursor_task_id)
        if task is None:
            console.print("\n[bold green]All tasks complete (or none pending).[/bold green]")
            write_json(state_path, state)
            return

        state["cursor"]["task_id"] = task["task_id"]
        state["cursor"]["section_id"] = task["section_id"]

        show_task(task["task_id"], task["title"], task["section_id"])

        # Collect author input for certain tasks
        if task["task_id"] == "overview.blurb" and not task["inputs"].get("blurb"):
            blurb = ask_free_text("Give me a 2-3 sentence description of your world:")
            task["inputs"]["blurb"] = blurb
            task["status"] = "drafted"  # we have the seed
            task["history"].append({"ts": utcnow_iso(), "event": "answered", "detail": "Captured world blurb."})
            append_log(paths.log_path, {"ts": utcnow_iso(), "event": "answered", "task_id": task["task_id"], "blurb": blurb})
            write_json(state_path, state)
            # move to expand
            state["cursor"]["task_id"] = "overview.expand"
            continue

        # Draft a patch envelope for tasks that require drafting
        task["attempts"] += 1
        ctx = DraftContext(
            task_id=task["task_id"],
            section_id=task["section_id"],
            task_title=task["title"],
            allow_creativity=bool(task.get("allow_creativity", False)),
            author_answers=dict(task.get("inputs", {})),
            known_facts={},         # TODO: load from atoms/views
            atoms_summary={},       # TODO: load from atoms/views
            allowed_fields=allowed_fields,
            samples=samples,
        )

        envelope = drafter.draft(ctx)

        # Validate envelope
        try:
            soft_validate_patch_envelope(envelope)
            warnings = soft_validate_changes_against_samples(envelope, allowed_fields) if cfg.use_samples_for_validation else []
            task["last_error"] = None
            task["status"] = "drafted"
        except Exception as e:
            task["last_error"] = str(e)
            task["status"] = "failed"
            write_json(state_path, state)
            console.print(f"[red]Draft failed validation:[/red] {e}")
            continue

        # Save draft
        draft_path = paths.drafts_dir / f"task_{task['task_id'].replace('.', '_')}_draft.json"
        write_json(draft_path, envelope)
        task["draft_path"] = str(draft_path)
        task["history"].append({"ts": utcnow_iso(), "event": "drafted", "detail": f"Draft saved: {draft_path.name}"})
        append_log(paths.log_path, {"ts": utcnow_iso(), "event": "drafted", "task_id": task["task_id"], "draft_path": str(draft_path)})

        # Preview
        summary_bullets = envelope.get("preview", {}).get("summary_bullets") or summarize_envelope(envelope)
        raw = compact_json(envelope)
        show_preview(envelope, summary_bullets, warnings, raw)

        # Approval loop
        action = choose_action()
        if action == "1":
            res = applier.apply_envelope(envelope)
            if res.applied:
                task["status"] = "applied"
                task["applied_at"] = utcnow_iso()
                task["history"].append({"ts": utcnow_iso(), "event": "applied", "detail": "Applied changes."})
                append_log(paths.log_path, {"ts": utcnow_iso(), "event": "applied", "task_id": task["task_id"]})
                write_json(state_path, state)
                continue
            else:
                task["status"] = "failed"
                task["last_error"] = "; ".join(res.errors)
                task["history"].append({"ts": utcnow_iso(), "event": "error", "detail": task["last_error"]})
                append_log(paths.log_path, {"ts": utcnow_iso(), "event": "error", "task_id": task["task_id"], "errors": res.errors})
                write_json(state_path, state)
                console.print(Panel("\n".join(res.errors), title="Apply errors", style="red"))
                continue

        if action == "2":
            revision = ask_free_text("What should I change in the draft? (free text)")
            task["inputs"]["revision_request"] = revision
            task["history"].append({"ts": utcnow_iso(), "event": "revised", "detail": revision[:120]})
            append_log(paths.log_path, {"ts": utcnow_iso(), "event": "revised", "task_id": task["task_id"], "note": revision})
            write_json(state_path, state)
            continue

        if action == "3":
            task["history"].append({"ts": utcnow_iso(), "event": "regenerated", "detail": "User requested regenerate."})
            append_log(paths.log_path, {"ts": utcnow_iso(), "event": "regenerated", "task_id": task["task_id"]})
            write_json(state_path, state)
            continue

        if action == "4":
            task["status"] = "skipped"
            task["history"].append({"ts": utcnow_iso(), "event": "skipped", "detail": "User skipped task."})
            append_log(paths.log_path, {"ts": utcnow_iso(), "event": "skipped", "task_id": task["task_id"]})
            write_json(state_path, state)
            continue

        if action == "5":
            sec = ask_free_text("Enter section_id to jump to (e.g. places, characters):")
            # naive: set cursor to first task in that section
            for t in state["taskboard"]["tasks"]:
                if t["section_id"] == sec:
                    state["cursor"]["section_id"] = sec
                    state["cursor"]["task_id"] = t["task_id"]
                    task["history"].append({"ts": utcnow_iso(), "event": "jumped", "detail": f"Jumped to {sec}."})
                    append_log(paths.log_path, {"ts": utcnow_iso(), "event": "jumped", "to_section": sec})
                    write_json(state_path, state)
                    break
            continue

        if action == "6":
            write_json(state_path, state)
            console.print("\n[bold]Saved session state. Bye.[/bold]")
            return

        console.print("[yellow]Unrecognized choice. Try again.[/yellow]")
        write_json(state_path, state)
