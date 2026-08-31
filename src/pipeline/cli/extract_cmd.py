import json
import click
from pathlib import Path
from pipeline.stages.extractor import extract, find_main_tex

PAPERS_DIR = Path(__file__).parent.parent.parent.parent / "papers"


@click.command()
@click.argument("paper_id")
@click.option("--main", "main_tex", default=None, help="Source-relative path to the main TeX file")
def extract_cmd(paper_id: str, main_tex: str | None):
    """Extract features from PAPER_ID's imported source."""
    source_dir = PAPERS_DIR / paper_id / "source"
    try:
        tex_path = find_main_tex(source_dir, main_tex)
    except (FileNotFoundError, ValueError) as exc:
        raise click.ClickException(str(exc)) from exc
    result = extract(tex_path)
    artifact = PAPERS_DIR / paper_id / "artifacts"
    artifact.mkdir(parents=True, exist_ok=True)
    out = artifact / "extract.json"
    out.write_text(json.dumps(result, indent=2))
    click.echo(f"Extracted {paper_id} → {out}")
    click.echo(
        f"  Sections: {len(result['sections'])}  Figures: {result['figures']}  "
        f"Refs: {result['references']}  Est. pages: {result['estimated_pages']}"
    )
