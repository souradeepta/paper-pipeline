import click
from pathlib import Path
from rich.console import Console
from rich.table import Table
from pipeline.stages.portfolio import load_portfolio
from pipeline.stages.venue_loader import load_venue, list_venues

PAPERS_DIR = Path(__file__).parent.parent.parent.parent / "papers"
VENUES_DIR = Path(__file__).parent.parent.parent.parent / "venues"


@click.command()
def status_cmd():
    """Show status of all imported papers."""
    papers = load_portfolio(PAPERS_DIR / "portfolio.yaml")
    console = Console()
    if not papers:
        console.print("[yellow]No papers imported yet. Run 'pipeline import' to add papers.[/yellow]")
        return
    table = Table(title="Paper Pipeline Status")
    table.add_column("Paper ID", style="bold cyan")
    table.add_column("Title")
    table.add_column("Status")
    table.add_column("Scores")
    for p in papers:
        score_str = " ".join(f"{v}:{s}%" for v, s in p.scores.items())
        table.add_row(p.id, p.title[:50], p.status.value, score_str or "—")
    console.print(table)


@click.command()
def venues_cmd():
    """List all supported venues."""
    console = Console()
    table = Table(title="Supported Venues")
    table.add_column("ID", style="bold cyan")
    table.add_column("Name")
    table.add_column("Family")
    table.add_column("Mode")
    table.add_column("Page Limit")
    table.add_column("Acceptance Rate")
    for vid in list_venues(VENUES_DIR):
        v = load_venue(vid, VENUES_DIR)
        table.add_row(v.id, v.name[:45], v.family, v.mode,
                      str(v.page_limit), f"{int(v.acceptance_rate * 100)}%")
    console.print(table)
