import click
from pathlib import Path
from pipeline.stages.formatter import apply_format, FAMILY_TEMPLATE_MAP

PAPERS_DIR = Path(__file__).parent.parent.parent.parent / "papers"
TEMPLATES_DIR = Path(__file__).parent.parent.parent.parent / "templates"


@click.command()
@click.argument("paper_id")
@click.option("--to", "family", required=True,
              type=click.Choice(list(FAMILY_TEMPLATE_MAP.keys())),
              help="Target format family")
def format_cmd(paper_id: str, family: str):
    """Reformat PAPER_ID source for --to format family."""
    source_dir = PAPERS_DIR / paper_id / "source"
    tex_files = list(source_dir.glob("paper/*.tex")) + list(source_dir.glob("*.tex"))
    if not tex_files:
        raise click.ClickException(f"No .tex file in {source_dir}")
    out_dir = PAPERS_DIR / paper_id / "formatted" / family
    result = apply_format(tex_files[0], family, TEMPLATES_DIR, out_dir)
    click.echo(f"Formatted {paper_id} → {result}")
    click.echo(f"Review checklist: {result / 'checklist.md'}")
