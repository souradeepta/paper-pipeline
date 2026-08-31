from pathlib import Path
from pipeline.stages.extractor import extract
from pipeline.stages.scorer import score
from pipeline.stages.venue_loader import load_venue

FIXTURE = Path(__file__).parent / "fixtures" / "sample_paper.tex"
VENUES_DIR = Path(__file__).parent.parent / "venues"


def _get_extract_and_venue():
    features = extract(FIXTURE)
    venue = load_venue("ieee-tdsc", VENUES_DIR)
    return features, venue


def test_score_returns_report():
    features, venue = _get_extract_and_venue()
    report = score(features, venue)
    assert 0 <= report.confidence_pct <= 100


def test_score_recommendation_type():
    features, venue = _get_extract_and_venue()
    report = score(features, venue)
    assert report.recommendation in ("submit", "revise", "wrong-venue")


def test_score_dimensions_in_range():
    features, venue = _get_extract_and_venue()
    report = score(features, venue)
    d = report.dimensions
    for val in [d.novelty, d.rigor, d.presentation, d.venue_fit, d.compliance]:
        assert 0 <= val <= 100


def test_score_blocker_exceeds_page_limit():
    features, venue = _get_extract_and_venue()
    features = dict(features)
    features["estimated_pages"] = 20.0  # way over 14-page limit
    report = score(features, venue)
    assert len(report.blockers) > 0
    assert report.dimensions.venue_fit == 0


def test_score_missing_eval_section_blocker():
    features, venue = _get_extract_and_venue()
    features = dict(features)
    features["sections"] = ["Introduction", "Background", "Conclusion"]
    report = score(features, venue)
    assert len(report.blockers) > 0


def test_score_canonicalizes_human_section_headings():
    features, venue = _get_extract_and_venue()
    features = dict(features)
    features["sections"] = [
        "Introduction",
        "Background",
        "Methodology",
        "Evaluation",
        "Related Work",
        "Conclusion",
    ]

    report = score(features, venue)

    assert report.dimensions.presentation >= 70
    assert not any("Missing evaluation" in blocker for blocker in report.blockers)
