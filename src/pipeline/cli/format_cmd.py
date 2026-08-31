import click
from pathlib import Path
from pipeline.stages.formatter import apply_format, FAMILY_TEMPLATE_MAP, venue_format_key
from pipeline.stages.extractor import find_main_tex
from pipeline.stages.venue_loader import load_venue

PAPERS_DIR = Path(__file__).parent.parent.parent.parent / "papers"
TEMPLATES_DIR = Path(__file__).parent.parent.parent.parent / "templates"
VENUES_DIR = Path(__file__).parent.parent.parent.parent / "venues"


@click.command()
@click.argument("paper_id")
@click.option("--to", "family", required=False,
              type=click.Choice(list(FAMILY_TEMPLATE_MAP.keys())),
              help="Target format family")
@click.option("--venue", required=False, help="Target venue ID (selects family and mode)")
@click.option("--main", "main_tex", default=None, help="Source-relative path to the main TeX file")
def format_cmd(paper_id: str, family: str | None, venue: str | None, main_tex: str | None):
    """Reformat PAPER_ID source for a format family or venue."""
    if family and venue:
        raise click.UsageError("choose either --to FORMAT or --venue VENUE_ID, not both")
    if not family and not venue:
        raise click.UsageError("provide either --to FORMAT or --venue VENUE_ID")
    try:
        target_venue = load_venue(venue, VENUES_DIR) if venue else None
    except (FileNotFoundError, ValueError) as exc:
        raise click.ClickException(str(exc)) from exc
    if target_venue:
        family = venue_format_key(target_venue)
    source_dir = PAPERS_DIR / paper_id / "source"
    try:
        tex_path = find_main_tex(source_dir, main_tex)
    except (FileNotFoundError, ValueError) as exc:
        raise click.ClickException(str(exc)) from exc
    out_dir = PAPERS_DIR / paper_id / "formatted" / family
    result = apply_format(tex_path, family, TEMPLATES_DIR, out_dir, venue=target_venue)
    click.echo(f"Formatted {paper_id} → {result}")
    click.echo(f"Review checklist: {result / 'checklist.md'}")
