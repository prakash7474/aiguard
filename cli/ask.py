#!/usr/bin/env python3
"""
Ask command
Send prompts to local Ollama through GuardedRunner
"""

import typer
from rich.console import Console
from rich.panel import Panel

from ai.guarded_runner import GuardedRunner
from database.models import SessionDB

console = Console()
app = typer.Typer()


@app.command()
def run(
    prompt: str = typer.Argument(..., help="Prompt to send to Ollama"),
    model: str = typer.Option("llama3.1", "--model", "-m", help="Ollama model name"),
    record: bool = typer.Option(True, "--record/--no-record", help="Record to SQLite")
):
    runner = GuardedRunner(model=model)
    session_id = None
    db = None

    if record:
        db = SessionDB()
        session_id = db.create_session(".")

    try:
        answer = runner.ask(prompt, session_id=session_id)
        console.print(
            Panel(
                answer,
                title="Ollama Response",
                border_style="green"
            )
        )
        if session_id and db:
            db.end_session(session_id, "completed")
    except Exception as e:
        if session_id and db:
            db.end_session(session_id, "error")
        console.print(f"[red]Error:[/red] {e}")


if __name__ == "__main__":
    app()
