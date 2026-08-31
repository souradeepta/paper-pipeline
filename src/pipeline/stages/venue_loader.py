from pathlib import Path
import yaml
from pipeline.models.venue import Venue, VenueCriteria, ScoringWeights


def validate_venue_data(data: dict, venue_id: str | None = None) -> None:
    """Validate venue YAML at the boundary so bad scoring is never silent."""
    if not isinstance(data, dict):
        raise ValueError("Venue YAML must contain a mapping")
    required = {"id", "name", "family", "mode", "template", "page_limit",
                "columns", "blind", "acceptance_rate", "criteria", "scoring_weights"}
    missing = required - set(data)
    if missing:
        raise ValueError(f"Venue is missing required fields: {', '.join(sorted(missing))}")
    if venue_id and data["id"] != venue_id:
        raise ValueError(f"Venue id mismatch: requested {venue_id!r}, got {data['id']!r}")
    if data["mode"] not in {"conference", "journal"}:
        raise ValueError(f"Invalid venue mode: {data['mode']!r}")
    if not isinstance(data["blind"], bool):
        raise ValueError("Venue blind must be a boolean")
    if not isinstance(data["page_limit"], int) or data["page_limit"] <= 0:
        raise ValueError("Venue page_limit must be a positive integer")
    if not isinstance(data["columns"], int) or data["columns"] <= 0:
        raise ValueError("Venue columns must be a positive integer")
    if not 0 <= float(data["acceptance_rate"]) <= 1:
        raise ValueError("Venue acceptance_rate must be between 0 and 1")
    if not isinstance(data["criteria"], dict) or not isinstance(data["scoring_weights"], dict):
        raise ValueError("Venue criteria and scoring_weights must be mappings")
    weights = data["scoring_weights"]
    weight_names = {"novelty", "rigor", "presentation", "venue_fit", "compliance"}
    if set(weights) != weight_names:
        raise ValueError("scoring_weights must contain novelty, rigor, presentation, venue_fit, compliance")
    if any(float(weights[name]) < 0 for name in weight_names):
        raise ValueError("scoring_weights cannot be negative")
    if abs(sum(float(weights[name]) for name in weight_names) - 1.0) > 1e-6:
        raise ValueError("scoring_weights must sum to 1.0")


def load_venue(venue_id: str, venues_dir: Path) -> Venue:
    path = venues_dir / f"{venue_id}.yaml"
    if not path.exists():
        raise FileNotFoundError(f"Venue not found: {path}")
    data = yaml.safe_load(path.read_text())
    validate_venue_data(data, venue_id)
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
