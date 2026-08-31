from pipeline.models.venue import Venue
from pipeline.models.review import AnalysisReport, Finding
from pipeline.stages.section_matching import canonical_sections


def analyze(features: dict, venue: Venue, deep: bool = False) -> AnalysisReport:
    findings = []

    # Section structure
    required = canonical_sections(venue.criteria.required_sections)
    found = canonical_sections(features.get("sections", []))
    missing = required - found
    if missing:
        findings.append(Finding("fail", "section_structure",
            f"Missing required sections: {', '.join(sorted(missing))}"))
    else:
        findings.append(Finding("pass", "section_structure",
            f"Section structure complete ({len(required)}/{len(required)} required sections)"))

    # Abstract length
    words = features.get("abstract_words", 0)
    if words > 200:
        findings.append(Finding("warn", "abstract_length",
            f"Abstract {words} words — most venues prefer ≤ 200"))
    elif words < 80:
        findings.append(Finding("warn", "abstract_length",
            f"Abstract {words} words — very short, aim for 100-200"))
    else:
        findings.append(Finding("pass", "abstract_length",
            f"Abstract {words} words — within acceptable range"))

    # Page limit
    pages = features.get("estimated_pages", 0)
    if pages > venue.page_limit * 1.20:
        findings.append(Finding("fail", "page_limit",
            f"Page estimate {pages} exceeds {venue.page_limit}-page limit by >20% — must reduce"))
    elif pages > venue.page_limit:
        findings.append(Finding("warn", "page_limit",
            f"Page estimate {pages} slightly over {venue.page_limit}-page limit"))
    else:
        findings.append(Finding("pass", "page_limit",
            f"Page estimate {pages} within {venue.page_limit}-page limit"))

    # References
    refs = features.get("references", 0)
    if refs < venue.criteria.min_references:
        findings.append(Finding("warn", "reference_count",
            f"References ({refs}) below venue minimum ({venue.criteria.min_references})"))
    else:
        findings.append(Finding("pass", "reference_count",
            f"References ({refs}) meet venue minimum ({venue.criteria.min_references})"))

    # Baseline comparison
    if venue.criteria.needs_baseline_comparison:
        if features.get("has_baseline_comparison"):
            findings.append(Finding("pass", "baseline_comparison", "Baseline comparison present"))
        else:
            findings.append(Finding("warn", "baseline_comparison",
                "This venue expects a baseline comparison — none detected"))

    # Dataset description
    if venue.criteria.needs_dataset_description:
        if features.get("has_dataset"):
            findings.append(Finding("pass", "dataset_description", "Dataset description present"))
        else:
            findings.append(Finding("warn", "dataset_description",
                "This venue expects a dataset description — none detected"))

    # Statistical test
    if venue.criteria.needs_statistical_test:
        if features.get("has_statistical_test"):
            findings.append(Finding("pass", "statistical_test",
                "Statistical significance test present"))
        else:
            findings.append(Finding("warn", "statistical_test",
                "This venue expects statistical testing — none detected"))

    # Reproducibility is a venue-specific requirement, separate from merely
    # having a results macro file.
    if venue.criteria.needs_reproducibility_statement:
        if features.get("has_reproducibility_statement"):
            findings.append(Finding("pass", "reproducibility",
                "Reproducibility statement or artifact release detected"))
        else:
            findings.append(Finding("warn", "reproducibility",
                "This venue expects a reproducibility statement or artifact release"))

    # Formal results
    formal = (features.get("theorems", 0) + features.get("lemmas", 0) +
              features.get("propositions", 0))
    if formal > 0:
        findings.append(Finding("pass", "formal_results",
            f"Formal results present: {features['theorems']} theorem(s), "
            f"{features['lemmas']} lemma(s), {features['propositions']} proposition(s)"))
    else:
        findings.append(Finding("warn", "formal_results",
            "No formal theorems or lemmas detected — consider adding formal results"))

    # Macro file
    if features.get("macro_file_present"):
        findings.append(Finding("pass", "macro_file",
            "Results macro file detected — reproducible numbers"))
    else:
        findings.append(Finding("warn", "macro_file",
            "No results macro file detected — hardcoded numbers cannot be verified"))

    llm_commentary = None
    if deep:
        llm_commentary = _run_llm_review(features, findings)

    return AnalysisReport(
        paper_id=features.get("paper_id", "unknown"),
        findings=findings,
        llm_commentary=llm_commentary,
    )


def _run_llm_review(features: dict, findings: list) -> str:
    try:
        from pipeline.llm.ollama_client import run_ollama
        from pipeline.llm.prompts import load_prompt
        prompt = load_prompt("reviewer.md").format(
            title=features.get("title", ""),
            findings_summary="\n".join(
                f"[{f.severity.upper()}] {f.message}" for f in findings
            ),
        )
        return run_ollama("qwen2.5:7b-instruct-q4_K_M", prompt)
    except Exception as e:
        return f"LLM review unavailable: {e}"
