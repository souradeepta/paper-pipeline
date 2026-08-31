from pathlib import Path
from pipeline.stages.extractor import extract
from pipeline.stages.analyzer import analyze
from pipeline.stages.venue_loader import load_venue

FIXTURE = Path(__file__).parent / "fixtures" / "sample_paper.tex"
VENUES_DIR = Path(__file__).parent.parent / "venues"


def test_analyze_returns_report():
    features = extract(FIXTURE)
    venue = load_venue("ieee-tdsc", VENUES_DIR)
    report = analyze(features, venue, deep=False)
    assert report.paper_id == "sample_paper"
    assert len(report.findings) > 0


def test_analyze_severities_valid():
    features = extract(FIXTURE)
    venue = load_venue("ieee-tdsc", VENUES_DIR)
    report = analyze(features, venue, deep=False)
    for f in report.findings:
        assert f.severity in ("pass", "warn", "fail")


def test_analyze_no_llm_without_deep():
    features = extract(FIXTURE)
    venue = load_venue("ieee-tdsc", VENUES_DIR)
    report = analyze(features, venue, deep=False)
    assert report.llm_commentary is None


def test_analyze_detects_abstract_length_warn():
    features = extract(FIXTURE)
    features = dict(features)
    features["abstract_words"] = 250
    venue = load_venue("ieee-tdsc", VENUES_DIR)
    report = analyze(features, venue, deep=False)
    severities = {f.rule: f.severity for f in report.findings}
    assert "abstract_length" in severities
    assert severities["abstract_length"] == "warn"


def test_analyze_canonicalizes_human_section_headings():
    features = extract(FIXTURE)
    venue = load_venue("ieee-tdsc", VENUES_DIR)
    report = analyze(features, venue, deep=False)

    section_finding = next(f for f in report.findings if f.rule == "section_structure")
    assert section_finding.severity == "pass"
