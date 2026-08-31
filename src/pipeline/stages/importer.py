import re
import shutil
from datetime import date
from pathlib import Path
from pipeline.stages.portfolio import load_portfolio, save_portfolio
from pipeline.models.paper import Paper, PaperStatus
from pipeline.stages.extractor import find_main_tex


def import_paper(src_path: Path, paper_id: str, papers_dir: Path) -> Path:
    dest = papers_dir / paper_id / "source"
    dest.mkdir(parents=True, exist_ok=True)

    for pattern in ["**/*.tex", "**/*.bib", "results/*.tex", "results/*.pdf"]:
        for f in src_path.glob(pattern):
            rel = f.relative_to(src_path)
            target = dest / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, target)

    for fig_dir in ["results", "src/figures", "figures"]:
        fig_path = src_path / fig_dir
        if fig_path.exists():
            shutil.copytree(fig_path, dest / fig_dir, dirs_exist_ok=True)

    portfolio_path = papers_dir / "portfolio.yaml"
    portfolio = load_portfolio(portfolio_path)
    existing_ids = {p.id for p in portfolio}

    if paper_id not in existing_ids:
        title = _guess_title(dest)
        portfolio.append(Paper(
            id=paper_id,
            title=title,
            repo=str(src_path),
            imported=date.today().isoformat(),
            status=PaperStatus.IMPORTED,
        ))
        save_portfolio(portfolio_path, portfolio)

    return dest


def _guess_title(source_dir: Path) -> str:
    try:
        tex = find_main_tex(source_dir)
    except FileNotFoundError:
        tex = None
    if tex:
        text = tex.read_text(errors="replace")
        m = re.search(r"\\title\{(.+?)\}", text, re.DOTALL)
        if m:
            return re.sub(r"\s+", " ", m.group(1)).strip()
    return "Unknown Title"
