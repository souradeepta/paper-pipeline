import json
import shutil
import zipfile
from datetime import date
from pathlib import Path
from jinja2 import Environment, FileSystemLoader
from pipeline.models.venue import Venue


def package(paper_dir: Path, venue: Venue, templates_dir: Path) -> Path:
    formatted_dir = paper_dir / "formatted" / f"{venue.family}-{venue.mode}"
    if not formatted_dir.exists():
        raise FileNotFoundError(
            f"Formatted output not found at {formatted_dir}. Run 'pipeline format' first."
        )

    out_name = f"{venue.id}-{date.today().isoformat()}"
    out_dir = paper_dir / "submissions" / out_name
    out_dir.mkdir(parents=True, exist_ok=True)

    for f in formatted_dir.iterdir():
        shutil.copy2(f, out_dir / f.name)

    results_dir = paper_dir / "source" / "results"
    if results_dir.exists():
        shutil.copytree(results_dir, out_dir / "results", dirs_exist_ok=True)

    cover = _render_cover_letter(paper_dir, venue, templates_dir)
    (out_dir / "cover_letter.md").write_text(cover)

    readme = _build_readme(venue)
    (out_dir / "README.txt").write_text(readme)

    zip_path = paper_dir / "submissions" / f"{out_name}.zip"
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for f in out_dir.rglob("*"):
            if f.is_file():
                zf.write(f, f.relative_to(out_dir))

    return zip_path


def _render_cover_letter(paper_dir: Path, venue: Venue, templates_dir: Path) -> str:
    score_path = paper_dir / "artifacts" / f"score-{venue.id}.json"
    score_data = json.loads(score_path.read_text()) if score_path.exists() else {}

    extract_path = paper_dir / "artifacts" / "extract.json"
    extract_data = json.loads(extract_path.read_text()) if extract_path.exists() else {}

    env = Environment(loader=FileSystemLoader(str(templates_dir / "shared")))
    tmpl = env.get_template("cover_letter.md.j2")
    abstract = extract_data.get("abstract", "")
    return tmpl.render(
        venue_name=venue.name,
        title=extract_data.get("title", ""),
        abstract=abstract[:300] if abstract else "",
        keywords_str=", ".join(venue.keywords[:5]),
        formal_count=extract_data.get("theorems", 0) + extract_data.get("propositions", 0),
        dataset_desc="synthetic" if extract_data.get("has_dataset") else "benchmark",
        author_name="Souradeepta Biswas",
        author_affiliation="American Express",
        author_email="sdb.svnit@gmail.com",
        submission_date=date.today().isoformat(),
    )


def _build_readme(venue: Venue) -> str:
    lines = [
        f"SUBMISSION PACKAGE — {venue.name}",
        f"Submission system: {venue.submission_system}",
        f"Page limit: {venue.page_limit}",
        f"Blind review: {'Yes' if venue.blind else 'No'}",
        "",
        "FILES:",
        "  *.tex          — formatted LaTeX source",
        "  *.bib          — bibliography",
        "  results/       — figures and results macros",
        "  cover_letter.md — cover letter (convert to PDF or paste)",
        "  checklist.md   — manual steps before submission",
        "",
        "BUILD: pdflatex paper.tex && bibtex paper && pdflatex paper.tex && pdflatex paper.tex",
    ]
    return "\n".join(lines)
