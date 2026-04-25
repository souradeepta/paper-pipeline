import click
from pathlib import Path
from pipeline.stages.importer import import_paper

PAPERS_DIR = Path(__file__).parent.parent.parent.parent / "papers"


@click.command()
@click.argument("paper_id")
@click.argument("src_path", type=click.Path(exists=True, path_type=Path))
def import_cmd(paper_id: str, src_path: Path):
    """Import paper source from SRC_PATH into the pipeline as PAPER_ID."""
    dest = import_paper(src_path, paper_id, PAPERS_DIR)
    click.echo(f"Imported {paper_id} → {dest}")
