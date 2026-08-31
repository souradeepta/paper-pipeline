import click
from pathlib import Path
from pipeline.stages.packager import package
from pipeline.stages.venue_loader import load_venue

PAPERS_DIR = Path(__file__).parent.parent.parent.parent / "papers"
VENUES_DIR = Path(__file__).parent.parent.parent.parent / "venues"
TEMPLATES_DIR = Path(__file__).parent.parent.parent.parent / "templates"


@click.command()
@click.argument("paper_id")
@click.option("--venue", required=True, help="Venue ID")
def package_cmd(paper_id: str, venue: str):
    """Build submission package zip for PAPER_ID targeting --venue."""
    paper_dir = PAPERS_DIR / paper_id
    try:
        v = load_venue(venue, VENUES_DIR)
        zip_path = package(paper_dir, v, TEMPLATES_DIR)
    except (FileNotFoundError, ValueError) as exc:
        raise click.ClickException(str(exc)) from exc
    click.echo(f"Package ready: {zip_path}")
