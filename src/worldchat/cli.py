from __future__ import annotations

from pathlib import Path
from typing import Optional

import typer

from .config import load_config
from .loaders import get_session_paths, read_json
from .runtime import run_loop
from .ui import show_status, console


app = typer.Typer(add_completion=False, help="WorldChat: guided world-building workflow")


@app.command()
def start(
    root: Path = typer.Option(..., "--root", help="World root folder (store root)"),
    store_id: str = typer.Option(..., "--store-id", help="World/store identifier"),
    config: Optional[Path] = typer.Option(None, "--config", help="Path to worldchat config JSON"),
    sample_atoms: Optional[Path] = typer.Option(None, "--sample-atoms", help="Folder containing sample atom JSON files"),
    model: str = typer.Option("mock", "--model", help="Model name (use 'mock' until API integration)"),
):
    """
    Start (or create) a session and run the guided loop.
    """
    cfg = load_config(config)
    if sample_atoms is not None:
        cfg = cfg.__class__(
            sample_atoms_path=sample_atoms,
            use_samples_for_validation=cfg.use_samples_for_validation,
            use_samples_for_prompting=cfg.use_samples_for_prompting,
        )
    run_loop(root=root, store_id=store_id, cfg=cfg, model=model)


@app.command()
def resume(
    root: Path = typer.Option(..., "--root", help="World root folder (store root)"),
    store_id: str = typer.Option(..., "--store-id", help="World/store identifier"),
    config: Optional[Path] = typer.Option(None, "--config", help="Path to worldchat config JSON"),
    sample_atoms: Optional[Path] = typer.Option(None, "--sample-atoms", help="Folder containing sample atom JSON files"),
    model: str = typer.Option("mock", "--model", help="Model name (use 'mock' until API integration)"),
):
    """
    Resume an existing session.
    """
    # start() already creates if missing, so resume is currently the same.
    cfg = load_config(config)
    if sample_atoms is not None:
        cfg = cfg.__class__(
            sample_atoms_path=sample_atoms,
            use_samples_for_validation=cfg.use_samples_for_validation,
            use_samples_for_prompting=cfg.use_samples_for_prompting,
        )
    run_loop(root=root, store_id=store_id, cfg=cfg, model=model)


@app.command()
def status(
    root: Path = typer.Option(..., "--root", help="World root folder (store root)")
):
    """
    Show session status (sections + tasks).
    """
    paths = get_session_paths(root)
    if not paths.state_path.exists():
        console.print("[yellow]No session found yet. Run 'worldchat start ...' first.[/yellow]")
        raise typer.Exit(code=1)

    state = read_json(paths.state_path)
    tb = state.get("taskboard", {})
    show_status(tb.get("sections", []), tb.get("tasks", []))
