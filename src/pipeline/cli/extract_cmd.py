import json
import click
from pathlib import Path
from pipeline.stages.extractor import extract

PAPERS_DIR = Path(__file__).parent.parent.parent.parent / "papers"


@click.command()
@click.argument("paper_id")
def extract_cmd(paper_id: str):
    """Extract features from PAPER_ID's imported source."""
    source_dir = PAPERS_DIR / paper_id / "source"
    tex_files = list(source_dir.glob("paper/*.tex")) + list(source_dir.glob("*.tex"))
    if not tex_files:
        raise click.ClickException(f"No .tex file found in {source_dir}")
    result = extract(tex_files[0])
    artifact = PAPERS_DIR / paper_id / "artifacts"
    artifact.mkdir(parents=True, exist_ok=True)
    out = artifact / "extract.json"
    out.write_text(json.dumps(result, indent=2))
    click.echo(f"Extracted {paper_id} → {out}")
    click.echo(
        f"  Sections: {len(result['sections'])}  Figures: {result['figures']}  "
        f"Refs: {result['references']}  Est. pages: {result['estimated_pages']}"
    )
