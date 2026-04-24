from pathlib import Path
from typing import List
import yaml
from pipeline.models.paper import Paper, PaperStatus, Submission


def load_portfolio(portfolio_path: Path) -> List[Paper]:
    if not portfolio_path.exists():
        return []
    data = yaml.safe_load(portfolio_path.read_text()) or {}
    papers = []
    for p in data.get("papers", []):
        subs = [Submission(**s) for s in p.get("submissions", [])]
        papers.append(Paper(
            id=p["id"],
            title=p.get("title", ""),
            repo=p.get("repo", ""),
            imported=p.get("imported"),
            status=PaperStatus(p.get("status", "imported")),
            scores=p.get("scores", {}),
            submissions=subs,
        ))
    return papers


def save_portfolio(portfolio_path: Path, papers: List[Paper]) -> None:
    data = {"papers": []}
    for p in papers:
        data["papers"].append({
            "id": p.id,
            "title": p.title,
            "repo": p.repo,
            "imported": p.imported,
            "status": p.status.value,
            "scores": p.scores,
            "submissions": [
                {"venue": s.venue, "submitted": s.submitted, "decision": s.decision}
                for s in p.submissions
            ],
        })
    portfolio_path.write_text(
        yaml.dump(data, default_flow_style=False, allow_unicode=True)
    )


def update_paper_status(portfolio_path: Path, paper_id: str, **kwargs) -> None:
    papers = load_portfolio(portfolio_path)
    for p in papers:
        if p.id == paper_id:
            for k, v in kwargs.items():
                if k == "scores" and isinstance(v, dict):
                    p.scores.update(v)
                else:
                    setattr(p, k, v)
    save_portfolio(portfolio_path, papers)
