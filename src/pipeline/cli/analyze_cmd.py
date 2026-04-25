import json
import click
from pathlib import Path
from pipeline.stages.analyzer import analyze
from pipeline.stages.venue_loader import load_venue

PAPERS_DIR = Path(__file__).parent.parent.parent.parent / "papers"
VENUES_DIR = Path(__file__).parent.parent.parent.parent / "venues"


@click.command()
@click.argument("paper_id")
@click.option("--venue", default="ieee-tdsc", help="Venue to analyze against")
@click.option("--deep", is_flag=True, help="Run LLM prose review (qwen, ~30s)")
def analyze_cmd(paper_id: str, venue: str, deep: bool):
    """Analyze PAPER_ID against a venue's criteria."""
    artifact_dir = PAPERS_DIR / paper_id / "artifacts"
    extract_path = artifact_dir / "extract.json"
    if not extract_path.exists():
        raise click.ClickException("Run 'pipeline extract' first")
    features = json.loads(extract_path.read_text())
    v = load_venue(venue, VENUES_DIR)
    report = analyze(features, v, deep=deep)
    artifact_dir.mkdir(parents=True, exist_ok=True)
    out = artifact_dir / "analyze.json"
    out.write_text(json.dumps({
        "paper_id": report.paper_id,
        "findings": [
            {"severity": f.severity, "rule": f.rule, "message": f.message}
            for f in report.findings
        ],
        "llm_commentary": report.llm_commentary,
    }, indent=2))

    from rich.console import Console
    from rich.table import Table
    console = Console()
    table = Table(title=f"Analysis: {paper_id} → {venue}")
    table.add_column("Severity", style="bold")
    table.add_column("Rule")
    table.add_column("Finding")
    icons = {"pass": "[green]✓[/]", "warn": "[yellow]⚠[/]", "fail": "[red]✗[/]"}
    for f in report.findings:
        table.add_row(icons.get(f.severity, f.severity), f.rule, f.message)
    console.print(table)
    if report.llm_commentary:
        console.print("\n[bold]LLM Commentary:[/bold]")
        console.print(report.llm_commentary)
