import json
import click
from pathlib import Path
from pipeline.stages.scorer import score
from pipeline.stages.venue_loader import load_venue
from pipeline.stages.portfolio import update_paper_status

PAPERS_DIR = Path(__file__).parent.parent.parent.parent / "papers"
VENUES_DIR = Path(__file__).parent.parent.parent.parent / "venues"


@click.command()
@click.argument("paper_id")
@click.option("--venue", required=True, help="Venue ID (e.g. ieee-tdsc)")
def score_cmd(paper_id: str, venue: str):
    """Score PAPER_ID's acceptance confidence for --venue."""
    extract_path = PAPERS_DIR / paper_id / "artifacts" / "extract.json"
    if not extract_path.exists():
        raise click.ClickException("Run 'pipeline extract' first")
    features = json.loads(extract_path.read_text())
    v = load_venue(venue, VENUES_DIR)
    report = score(features, v)

    out = PAPERS_DIR / paper_id / "artifacts" / f"score-{venue}.json"
    out.write_text(json.dumps({
        "venue": report.venue,
        "confidence_pct": report.confidence_pct,
        "recommendation": report.recommendation,
        "dimensions": {
            "novelty": report.dimensions.novelty,
            "rigor": report.dimensions.rigor,
            "presentation": report.dimensions.presentation,
            "venue_fit": report.dimensions.venue_fit,
            "compliance": report.dimensions.compliance,
        },
        "warnings": report.warnings,
        "blockers": report.blockers,
    }, indent=2))

    update_paper_status(PAPERS_DIR / "portfolio.yaml", paper_id,
                        scores={venue: report.confidence_pct})

    click.echo(
        f"[{paper_id} → {venue}] Confidence: {report.confidence_pct}% | "
        f"Recommendation: {report.recommendation.upper()}"
    )
    if report.blockers:
        click.echo("BLOCKERS:")
        for b in report.blockers:
            click.echo(f"  ✗ {b}")
    if report.warnings:
        click.echo("Warnings:")
        for w in report.warnings:
            click.echo(f"  ⚠ {w}")
