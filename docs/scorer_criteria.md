# Scorer Criteria Reference

## Overview

The scorer computes a `confidence_pct` (0–100) from five weighted dimensions, then calibrates against the venue's historical acceptance rate.

**Calibration formula:** `confidence_pct = raw_score × (1.0 − (0.5 − acceptance_rate))`

A venue with 15% acceptance rate scales scores down; 30% acceptance rate scales them up. This prevents overconfidence when targeting highly competitive venues.

**Recommendation thresholds:**
- `confidence_pct ≥ 65` → `submit`
- `45 ≤ confidence_pct < 65` → `revise`
- `confidence_pct < 45` → `wrong-venue`
- Any blocker → always `revise` regardless of score

---

## Dimension: Novelty (default 25%)

What it measures: How much original intellectual contribution the paper presents.

| Signal | Points |
|---|---|
| Each theorem/lemma/proposition/corollary | +20 (capped at 100) |
| Contribution keyword in title | +10 per keyword |
| Related work section present | +30 |
| Base score | +20 |

Contribution keywords: "we propose", "we present", "we introduce", "we demonstrate", "novel", "first", "new approach", "our contribution"

---

## Dimension: Rigor (default 30%)

What it measures: How well the paper's claims are supported experimentally.

| Signal | Points |
|---|---|
| Baseline comparison present | +30 |
| Dataset described | +25 |
| Statistical significance test | +20 |
| Figure count / venue minimum (capped at 1.0) | ×25 |

**Blocker:** If `missing_eval_blocker: true` and no evaluation section detected, rigor = 0 and a blocker is added.

---

## Dimension: Presentation (default 20%)

What it measures: Structural completeness and writing quality signals.

| Signal | Points |
|---|---|
| Required sections present (ratio) | ×50 |
| Abstract 80–200 words | +20 |
| Abstract outside range | +5 |
| References / venue minimum (capped at 1.0) | ×30 |

---

## Dimension: Venue Fit (default 15%)

What it measures: How well the paper matches the specific venue's scope.

| Signal | Points |
|---|---|
| Keyword overlap (detected / venue keywords) | ×60 |
| Page within limit | +40 |

**Blocker:** If `page_limit_blocker: true` and estimated pages exceed limit by >20%, venue_fit = 0 and a blocker is added.

---

## Dimension: Compliance (default 10%)

What it measures: Submission-ready formatting compliance.

| Signal | Points |
|---|---|
| Base | 50 |
| Results macro file (`\input{...results...}`) | +30 |
| Blind venue + author not anonymized | warning (no deduction) |
| All other cases | +20 |

---

## Blocker Logic

Blockers are hard failures from criteria marked `blocker: true` in venue YAML:

- `page_limit_blocker: true` → page estimate >20% over limit triggers a blocker
- `missing_eval_blocker: true` → no evaluation/experiments section triggers a blocker

Any blocker forces `recommendation: "revise"` regardless of the confidence score, and sets the affected dimension to 0.
