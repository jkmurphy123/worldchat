from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from rich.console import Console
from rich.panel import Panel
from rich.table import Table


console = Console()


@dataclass
class Choice:
    code: str
    label: str


DEFAULT_CHOICES = [
    Choice("1", "Approve & apply"),
    Choice("2", "Revise (tell me what to change)"),
    Choice("3", "Regenerate (fresh attempt)"),
    Choice("4", "Skip this task"),
    Choice("5", "Jump to section"),
    Choice("6", "Quit (save state)"),
]


def show_header(title: str, subtitle: str | None = None) -> None:
    txt = title if subtitle is None else f"{title}\n[dim]{subtitle}[/dim]"
    console.print(Panel(txt, title="worldchat", expand=False))


def ask_free_text(prompt: str) -> str:
    console.print(f"\n[bold]{prompt}[/bold]")
    return console.input("> ").strip()


def show_task(task_id: str, title: str, section_id: str) -> None:
    console.print(Panel(f"[bold]{title}[/bold]\n[dim]task: {task_id}   section: {section_id}[/dim]", expand=False))


def show_preview(envelope: dict[str, Any], summary_bullets: list[str], warnings: list[str], raw_json: str) -> None:
    tbl = Table(title="Planned Changes", show_lines=True)
    tbl.add_column("Summary", overflow="fold")
    tbl.add_row("\n".join(f"• {b}" for b in summary_bullets) or "(none)")
    console.print(tbl)

    if warnings:
        console.print(Panel("\n".join(f"⚠ {w}" for w in warnings), title="Warnings", style="yellow", expand=False))

    preview = envelope.get("preview", {})
    risk = preview.get("risk_notes", [])
    if risk:
        console.print(Panel("\n".join(f"• {r}" for r in risk), title="Risk notes", style="magenta", expand=False))

    console.print(Panel(raw_json, title="Draft JSON (envelope)", style="dim", expand=False))


def choose_action(choices: list[Choice] | None = None) -> str:
    choices = choices or DEFAULT_CHOICES
    console.print("\n[bold]Choose:[/bold]")
    for c in choices:
        console.print(f"  {c.code}) {c.label}")
    return console.input("> ").strip()


def show_status(sections: list[dict[str, Any]], tasks: list[dict[str, Any]]) -> None:
    console.print(Panel("Session status", expand=False))

    st = Table(title="Sections", show_lines=True)
    st.add_column("Section")
    st.add_column("Title")
    st.add_column("Status")
    for s in sections:
        st.add_row(s["section_id"], s["title"], s["status"])
    console.print(st)

    tt = Table(title="Tasks", show_lines=True)
    tt.add_column("Task")
    tt.add_column("Section")
    tt.add_column("Status")
    tt.add_column("Attempts")
    for t in tasks:
        tt.add_row(t["task_id"], t["section_id"], t["status"], str(t.get("attempts", 0)))
    console.print(tt)
