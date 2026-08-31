import json
import shutil
import zipfile
from datetime import date
from pathlib import Path
from jinja2 import Environment, FileSystemLoader
from pipeline.models.venue import Venue
from pipeline.stages.extractor import extract, find_main_tex
from pipeline.stages.formatter import venue_format_key


def package(paper_dir: Path, venue: Venue, templates_dir: Path) -> Path:
    format_key = venue_format_key(venue)
    formatted_dir = paper_dir / "formatted" / format_key
    # Compatibility with packages produced by older pipeline versions.
    if not formatted_dir.exists():
        legacy = paper_dir / "formatted" / f"{venue.family}-{venue.mode}"
        formatted_dir = legacy if legacy.exists() else formatted_dir
    if not formatted_dir.exists():
        raise FileNotFoundError(
            f"Formatted output not found at {formatted_dir}. Run 'pipeline format' first."
        )

    out_name = f"{venue.id}-{date.today().isoformat()}"
    out_dir = paper_dir / "submissions" / out_name
    out_dir.mkdir(parents=True, exist_ok=True)

    for f in formatted_dir.rglob("*"):
        if f.is_file():
            destination = out_dir / f.relative_to(formatted_dir)
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, destination)

    _copy_source_assets(paper_dir / "source", out_dir, blind=venue.blind)

    cover = _render_cover_letter(paper_dir, venue, templates_dir)
    cover_path = out_dir / "cover_letter.md"
    cover_path.write_text(cover, encoding="utf-8")

    tex_names = sorted(f.name for f in formatted_dir.glob("*.tex"))
    readme = _build_readme(venue, tex_names[0] if tex_names else "paper.tex")
    (out_dir / "README.txt").write_text(readme)

    zip_path = paper_dir / "submissions" / f"{out_name}.zip"
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for f in out_dir.rglob("*"):
            # Cover letters contain author identity and are not part of a
            # double-blind source submission.
            if f.is_file() and not (venue.blind and f.name == "cover_letter.md"):
                zf.write(f, f.relative_to(out_dir))

    return zip_path


def _render_cover_letter(paper_dir: Path, venue: Venue, templates_dir: Path) -> str:
    score_path = paper_dir / "artifacts" / f"score-{venue.id}.json"
    score_data = json.loads(score_path.read_text()) if score_path.exists() else {}

    extract_path = paper_dir / "artifacts" / "extract.json"
    extract_data = json.loads(extract_path.read_text()) if extract_path.exists() else {}
    if not extract_data:
        try:
            extract_data = extract(find_main_tex(paper_dir / "source"))
        except FileNotFoundError:
            extract_data = {}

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
        author_name="" if venue.blind else "Souradeepta Biswas",
        author_affiliation="" if venue.blind else "American Express",
        author_email="" if venue.blind else "sdb.svnit@gmail.com",
        submission_date=date.today().isoformat(),
    )


def _copy_source_assets(source_dir: Path, out_dir: Path, *, blind: bool = False) -> None:
    """Copy source dependencies while retaining paths used by LaTeX.

    The generated document lives at package root.  Source trees commonly put
    the entry point under ``paper/`` while keeping bibliography files beside
    it, so bibliography basenames are also made available at package root.
    Other files retain their source-relative paths (including results,
    figures, assets, and auxiliary TeX/macros).
    """
    if not source_dir.exists():
        return
    try:
        main_tex = find_main_tex(source_dir)
    except FileNotFoundError:
        main_tex = None
    for source in sorted(source_dir.rglob("*"), key=lambda p: p.relative_to(source_dir).as_posix()):
        if not source.is_file() or source == main_tex:
            continue
        rel = source.relative_to(source_dir)
        if blind and source.stem.lower() in {"cover_letter", "coverletter", "response"}:
            continue
        dest = out_dir / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, dest)
        if main_tex and main_tex.parent != source_dir and source.is_relative_to(main_tex.parent):
            # TeX resolves paths relative to the entry point.  Once that file
            # is emitted at package root, provide an equivalent root-relative
            # alias for dependencies that lived beside it.
            alias = out_dir / source.relative_to(main_tex.parent)
            if not alias.exists():
                alias.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(source, alias)
        if source.suffix.lower() == ".bib":
            # biblatex/BibTeX commands in the rendered root TeX refer to the
            # bibliography name, not the original source directory.
            root_dest = out_dir / source.name
            if not root_dest.exists():
                shutil.copy2(source, root_dest)


def _build_readme(venue: Venue, tex_name: str = "paper.tex") -> str:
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
        f"BUILD: pdflatex {tex_name} && bibtex {Path(tex_name).stem} && pdflatex {tex_name} && pdflatex {tex_name}",
    ]
    return "\n".join(lines)
