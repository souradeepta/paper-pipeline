from pathlib import Path
import yaml
from pipeline.models.venue import Venue, VenueCriteria, ScoringWeights


def load_venue(venue_id: str, venues_dir: Path) -> Venue:
    path = venues_dir / f"{venue_id}.yaml"
    if not path.exists():
        raise FileNotFoundError(f"Venue not found: {path}")
    data = yaml.safe_load(path.read_text())
    c = data["criteria"]
    w = data["scoring_weights"]
    return Venue(
        id=data["id"],
        name=data["name"],
        family=data["family"],
        mode=data["mode"],
        template=data["template"],
        page_limit=data["page_limit"],
        columns=data["columns"],
        blind=data["blind"],
        acceptance_rate=data["acceptance_rate"],
        submission_system=data.get("submission_system", ""),
        keywords=data.get("keywords", []),
        criteria=VenueCriteria(
            required_sections=c.get("required_sections", []),
            min_references=c.get("min_references", 0),
            min_figures=c.get("min_figures", 0),
            needs_baseline_comparison=c.get("needs_baseline_comparison", False),
            needs_dataset_description=c.get("needs_dataset_description", False),
            needs_statistical_test=c.get("needs_statistical_test", False),
            needs_reproducibility_statement=c.get("needs_reproducibility_statement", False),
            page_limit_blocker=c.get("page_limit_blocker", True),
            missing_eval_blocker=c.get("missing_eval_blocker", True),
        ),
        scoring_weights=ScoringWeights(
            novelty=w["novelty"],
            rigor=w["rigor"],
            presentation=w["presentation"],
            venue_fit=w["venue_fit"],
            compliance=w["compliance"],
        ),
    )


def list_venues(venues_dir: Path) -> list:
    return sorted(p.stem for p in venues_dir.glob("*.yaml"))
