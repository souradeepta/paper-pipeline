from pathlib import Path
import pytest
from pipeline.stages.extractor import extract
from pipeline.stages.extractor import find_main_tex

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


def test_extract_resolves_nested_inputs_cycle_safely_and_aggregates(tmp_path):
    source_dir = tmp_path / "source"
    sections_dir = source_dir / "sections"
    sections_dir.mkdir(parents=True)

    main = source_dir / "main.tex"
    intro = sections_dir / "intro.tex"
    nested = sections_dir / "nested.tex"
    evaluation = sections_dir / "evaluation.tex"
    bibliography = source_dir / "refs.bib"

    main.write_text(
        r"""\documentclass{article}
\title{Modular Paper}
\begin{abstract}A short modular abstract for testing.</abstract>
\begin{document}
\input{sections/intro}
\include{sections/evaluation}
\bibliography{refs}
\end{document}
""",
        encoding="utf-8",
    )
    intro.write_text(
        r"""\section{Introduction}
\input{nested}
""",
        encoding="utf-8",
    )
    nested.write_text(
        r"""\section{Related Work}
\begin{theorem}A modular theorem.\end{theorem}
\input{intro}
""",
        encoding="utf-8",
    )
    evaluation.write_text(
        r"""\section{Evaluation}
We compare against a baseline on a benchmark dataset.
\begin{figure}figure\end{figure}
\begin{table}table\end{table}
""",
        encoding="utf-8",
    )
    bibliography.write_text(
        "@article{one, title={One}}\n@inproceedings{two, title={Two}}\n",
        encoding="utf-8",
    )

    result = extract(main)
    dependencies = {Path(path) for path in result["dependencies"]}

    assert dependencies == {main.resolve(), intro.resolve(), nested.resolve(), evaluation.resolve()}
    assert result["sections"] == ["Introduction", "Related Work", "Evaluation"]
    assert result["theorems"] == 1
    assert result["figures"] == 1
    assert result["tables"] == 1
    assert result["references"] == 2
    assert result["has_baseline_comparison"] is True
    assert result["has_dataset"] is True


def test_find_main_tex_rejects_absolute_and_outside_paths(tmp_path):
    source_dir = tmp_path / "source"
    source_dir.mkdir()
    (source_dir / "main.tex").write_text(r"\documentclass{article}", encoding="utf-8")

    with pytest.raises(ValueError, match="source-relative"):
        find_main_tex(source_dir, (source_dir / "main.tex").resolve())
    with pytest.raises(ValueError, match="within source directory"):
        find_main_tex(source_dir, "../outside.tex")


def test_find_main_tex_rejects_ambiguous_document_roots(tmp_path):
    source_dir = tmp_path / "source"
    source_dir.mkdir()
    for name in ("first.tex", "second.tex"):
        (source_dir / name).write_text(r"\documentclass{article}", encoding="utf-8")

    with pytest.raises(ValueError, match="Multiple document roots"):
        find_main_tex(source_dir)
