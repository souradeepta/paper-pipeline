from pathlib import Path
from pipeline.stages.formatter import apply_format

FIXTURE_DIR = Path(__file__).parent / "fixtures"
TEMPLATES_DIR = Path(__file__).parent.parent / "templates"


def test_format_ieee_conference_produces_file():
    out_dir = apply_format(
        tex_path=FIXTURE_DIR / "sample_paper.tex",
        family="ieee-conference",
        templates_dir=TEMPLATES_DIR,
        out_dir=FIXTURE_DIR / "formatted_test",
    )
    assert (out_dir / "sample_paper.tex").exists()


def test_format_ieee_conference_contains_documentclass():
    out_dir = apply_format(
        tex_path=FIXTURE_DIR / "sample_paper.tex",
        family="ieee-conference",
        templates_dir=TEMPLATES_DIR,
        out_dir=FIXTURE_DIR / "formatted_test",
    )
    content = (out_dir / "sample_paper.tex").read_text()
    assert "\\documentclass[conference]{IEEEtran}" in content


def test_format_acm_produces_acmart_class():
    out_dir = apply_format(
        tex_path=FIXTURE_DIR / "sample_paper.tex",
        family="acm",
        templates_dir=TEMPLATES_DIR,
        out_dir=FIXTURE_DIR / "formatted_test_acm",
    )
    content = (out_dir / "sample_paper.tex").read_text()
    assert "acmart" in content


def test_format_produces_checklist():
    out_dir = apply_format(
        tex_path=FIXTURE_DIR / "sample_paper.tex",
        family="ieee-conference",
        templates_dir=TEMPLATES_DIR,
        out_dir=FIXTURE_DIR / "formatted_test",
    )
    assert (out_dir / "checklist.md").exists()
