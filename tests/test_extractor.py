from pathlib import Path
from pipeline.stages.extractor import extract

FIXTURE = Path(__file__).parent / "fixtures" / "sample_paper.tex"


def test_extract_title():
    result = extract(FIXTURE)
    assert "Sample Security Paper" in result["title"]


def test_extract_sections():
    result = extract(FIXTURE)
    sections = [s.lower() for s in result["sections"]]
    assert "introduction" in sections
    assert "evaluation" in sections
    assert "conclusion" in sections


def test_extract_counts():
    result = extract(FIXTURE)
    assert result["theorems"] == 1
    assert result["propositions"] == 1
    assert result["figures"] == 1
    assert result["tables"] == 1


def test_extract_references():
    result = extract(FIXTURE)
    assert result["references"] >= 5


def test_extract_flags():
    result = extract(FIXTURE)
    assert result["has_baseline_comparison"] is True
    assert result["has_statistical_test"] is True
    assert result["has_dataset"] is True


def test_extract_abstract_words():
    result = extract(FIXTURE)
    assert result["abstract_words"] >= 80


def test_extract_page_estimate_positive():
    result = extract(FIXTURE)
    assert result["estimated_pages"] > 0


def test_extract_keywords():
    result = extract(FIXTURE)
    assert len(result["keywords_detected"]) > 0
