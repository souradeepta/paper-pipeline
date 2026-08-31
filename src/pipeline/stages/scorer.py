from pipeline.models.venue import Venue
from pipeline.models.review import ScoreReport, DimensionScore
from pipeline.stages.section_matching import canonical_sections

CONTRIBUTION_KEYWORDS = [
    "we propose", "we present", "we introduce", "we demonstrate",
    "novel", "first", "new approach", "our contribution",
]


def score(features: dict, venue: Venue) -> ScoreReport:
    blockers = []
    warnings = []

    # --- novelty (0-100) ---
    formal_count = (features["theorems"] + features["lemmas"] +
                    features["propositions"] + features["corollaries"])
    keyword_hits = sum(1 for k in CONTRIBUTION_KEYWORDS if k in features.get("title", "").lower())
    found_sections = canonical_sections(features.get("sections", []))
    has_related = "related_work" in found_sections
    novelty = min(100, formal_count * 20 + keyword_hits * 10 + (30 if has_related else 0) + 20)

    # --- rigor (0-100) ---
    rigor = 0
    if features.get("has_baseline_comparison"):
        rigor += 30
    if features.get("has_dataset"):
        rigor += 25
    if features.get("has_statistical_test"):
        rigor += 20
    fig_ratio = min(1.0, features.get("figures", 0) / max(1, venue.criteria.min_figures))
    rigor += int(fig_ratio * 25)

    # --- presentation (0-100) ---
    required = canonical_sections(venue.criteria.required_sections)
    section_ratio = len(required & found_sections) / max(1, len(required))
    abstract_ok = 80 <= features.get("abstract_words", 0) <= 200
    ref_ratio = min(1.0, features.get("references", 0) / max(1, venue.criteria.min_references))
    presentation = int(section_ratio * 50 + (20 if abstract_ok else 5) + ref_ratio * 30)

    # --- venue fit (0-100) — blocker zone ---
    venue_fit = 0
    page_ok = features.get("estimated_pages", 0) <= venue.page_limit
    if not page_ok and venue.criteria.page_limit_blocker:
        overage = features.get("estimated_pages", 0) - venue.page_limit
        if overage / venue.page_limit > 0.20:
            blockers.append(
                f"Page estimate {features['estimated_pages']} exceeds "
                f"{venue.page_limit}-page limit by >20%"
            )
            venue_fit = 0
        else:
            warnings.append(
                f"Page estimate {features['estimated_pages']} slightly over "
                f"{venue.page_limit}-page limit"
            )
            venue_fit = 30
    else:
        kw_overlap = len(
            set(k.lower() for k in features.get("keywords_detected", [])) &
            set(k.lower() for k in venue.keywords)
        )
        venue_fit = min(100, int(kw_overlap / max(1, len(venue.keywords)) * 60) + (40 if page_ok else 0))

    # check missing eval blocker
    has_eval = "evaluation" in found_sections
    if not has_eval and venue.criteria.missing_eval_blocker:
        blockers.append("Missing evaluation/experiments section — required by this venue")
        rigor = 0

    # --- compliance (0-100) ---
    compliance = 50
    if features.get("macro_file_present"):
        compliance += 30
    if venue.blind and "anonymous" not in features.get("title", "").lower():
        warnings.append("Venue requires blind submission — remove author info")
    else:
        compliance += 20
    if venue.criteria.needs_reproducibility_statement:
        if features.get("has_reproducibility_statement"):
            compliance += 10
        else:
            compliance -= 20
            warnings.append("Venue requires a reproducibility statement or artifact release")
    compliance = max(0, min(100, compliance))

    # --- weighted total ---
    w = venue.scoring_weights
    raw = (
        novelty * w.novelty +
        rigor * w.rigor +
        presentation * w.presentation +
        venue_fit * w.venue_fit +
        compliance * w.compliance
    )
    cal = 1.0 - (0.5 - venue.acceptance_rate)
    confidence_pct = max(0, min(100, int(raw * cal)))

    if blockers:
        recommendation = "revise"
    elif confidence_pct >= 65:
        recommendation = "submit"
    elif confidence_pct >= 45:
        recommendation = "revise"
    else:
        recommendation = "wrong-venue"

    if features.get("abstract_words", 0) > 200:
        warnings.append(f"Abstract {features['abstract_words']} words — most venues prefer ≤ 200")
    if features.get("references", 0) < venue.criteria.min_references:
        warnings.append(
            f"References ({features['references']}) below venue minimum "
            f"({venue.criteria.min_references})"
        )

    return ScoreReport(
        venue=venue.id,
        confidence_pct=confidence_pct,
        recommendation=recommendation,
        dimensions=DimensionScore(
            novelty=novelty,
            rigor=rigor,
            presentation=presentation,
            venue_fit=venue_fit,
            compliance=compliance,
        ),
        warnings=warnings,
        blockers=blockers,
    )
