from pathlib import Path
from pipeline.stages.venue_loader import load_venue

VENUES_DIR = Path(__file__).parent.parent / "venues"


def test_load_ieee_tdsc():
    venue = load_venue("ieee-tdsc", VENUES_DIR)
    assert venue.id == "ieee-tdsc"
    assert venue.family == "ieee"
    assert venue.mode == "journal"
    assert venue.page_limit == 14
    assert venue.acceptance_rate == 0.18
    assert "compliance" in venue.keywords
    assert venue.criteria.min_references == 25
    assert venue.scoring_weights.novelty == 0.25


def test_load_unknown_venue_raises():
    import pytest
    with pytest.raises(FileNotFoundError):
        load_venue("nonexistent-venue", VENUES_DIR)
