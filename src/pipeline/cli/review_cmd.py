import json
import click
from datetime import date
from pathlib import Path
from pipeline.stages.scorer import score
from pipeline.stages.analyzer import analyze
from pipeline.stages.venue_loader import load_venue

PAPERS_DIR = Path(__file__).parent.parent.parent.parent / "papers"
VENUES_DIR = Path(__file__).parent.parent.parent.parent / "venues"


@click.command()
@click.argument("paper_id")
@click.option("--venue", required=True, help="Venue ID")
@click.option("--deep", is_flag=True, help="Include LLM prose commentary")
def review_cmd(paper_id: str, venue: str, deep: bool):
    """Generate full review report for PAPER_ID targeting --venue."""
    extract_path = PAPERS_DIR / paper_id / "artifacts" / "extract.json"
    if not extract_path.exists():
        raise click.ClickException("Run 'pipeline extract' first")
    features = json.loads(extract_path.read_text())
    v = load_venue(venue, VENUES_DIR)
    score_report = score(features, v)
    analysis = analyze(features, v, deep=deep)

    lines = [
        f"# Review: {paper_id} → {v.name}",
        f"**Confidence: {score_report.confidence_pct}% | "
        f"Recommendation: {score_report.recommendation.upper()}**",
        f"Generated: {date.today().isoformat()}",
        "",
        "## Blockers (must fix before submitting)",
    ]
    lines += [f"- {b}" for b in score_report.blockers] if score_report.blockers else ["- None"]
    lines += ["", "## Warnings (fix for best chance)"]
    lines += [f"- {w}" for w in score_report.warnings] if score_report.warnings else ["- None"]
    lines += [
        "", "## Dimension Scores",
        "| Dimension | Score | Notes |",
        "|---|---|---|",
        f"| Novelty | {score_report.dimensions.novelty}/100 | Theorems + contribution framing |",
        f"| Rigor | {score_report.dimensions.rigor}/100 | Baseline, dataset, statistical tests |",
        f"| Presentation | {score_report.dimensions.presentation}/100 | Structure, abstract, references |",
        f"| Venue fit | {score_report.dimensions.venue_fit}/100 | Keywords, page limit |",
        f"| Compliance | {score_report.dimensions.compliance}/100 | Macro file, blind review |",
        "", "## Rule-Based Analysis",
    ]
    for f in analysis.findings:
        icon = {"pass": "✓", "warn": "⚠", "fail": "✗"}.get(f.severity, "·")
        lines.append(f"- {icon} [{f.severity.upper()}] {f.message}")

    if analysis.llm_commentary:
        lines += ["", "## LLM Prose Review (--deep)", analysis.llm_commentary]

    report_md = "\n".join(lines)
    out = PAPERS_DIR / paper_id / "artifacts" / f"review-{venue}.md"
    out.write_text(report_md)
    click.echo(report_md)
    click.echo(f"\nSaved to {out}")
