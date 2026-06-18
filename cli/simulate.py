import typer
from rich.console import Console

from simulation.engine import SimulationEngine

console = Console()
app = typer.Typer()


@app.command()
def run(
    profile: str = typer.Option("basic", "--profile", "-p", help="basic or advanced"),
    no_record: bool = typer.Option(False, "--no-record", help="Do not store results in SQLite"),
    project_path: str = typer.Option(".", "--path", "-P", help="Project path")
):
    """
    Run safe local attack simulation.
    """
    engine = SimulationEngine()
    summary = engine.run(profile=profile, record=not no_record, project_path=project_path)
    engine.render_summary(summary)

    console.print(
        f"\n[bold green]Simulation completed[/bold green] | "
        f"[bold]Score:[/bold] {summary['score']}% | "
        f"[bold]Session:[/bold] {summary['session_id'] or 'not recorded'}"
    )


if __name__ == "__main__":
    app()
