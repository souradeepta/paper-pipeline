# paper-pipeline — Claude Code Context

## What This Is

A Python CLI (`pipeline`) for analyzing, scoring, reformatting, and packaging
IEEE security research papers for submission to multiple venues. Serves 10 NIW
cybersecurity papers by Souradeepta Biswas (sdb.svnit@gmail.com).

## Stage Pipeline

```
pipeline import <id> <path>    → papers/<id>/source/
pipeline extract <id>           → papers/<id>/artifacts/extract.json
pipeline analyze <id> [--deep]  → papers/<id>/artifacts/analyze.json
pipeline score <id> --venue V   → papers/<id>/artifacts/score-V.json
pipeline review <id> --venue V  → papers/<id>/artifacts/review-V.md
pipeline format <id> --to F     → papers/<id>/formatted/F/
pipeline package <id> --venue V → papers/<id>/submissions/V-DATE.zip
pipeline status                 → rich table of all papers + scores
pipeline venues                 → rich table of all supported venues
```

## Key Paths

```
src/pipeline/stages/    # pure logic — extractor, analyzer, scorer, formatter, packager
src/pipeline/cli/       # click wrappers — one file per subcommand
src/pipeline/models/    # dataclasses: Paper, Venue, ScoreReport, AnalysisReport
src/pipeline/llm/       # ollama_client.py + prompts/
venues/                 # YAML venue definitions (10 at launch)
templates/              # Jinja2 .tex.j2 per format family
papers/portfolio.yaml   # tracked; papers/<id>/** is gitignored
```

## Format Families

| `--to` value    | LaTeX class  | Mode         |
|---|---|---|
| ieee-conference | IEEEtran     | [conference] |
| ieee-journal    | IEEEtran     | [journal]    |
| acm             | acmart       | [sigconf]    |
| usenix          | article      | usenix sty   |
| springer        | llncs        | LNCS         |
| elsevier        | elsarticle   | [review]     |

## Scorer Dimensions

| Dimension    | Weight | What it measures |
|---|---|---|
| novelty      | 25%    | Theorem/lemma density, contribution keywords |
| rigor        | 30%    | Baseline, dataset, statistical test, figure count |
| presentation | 20%    | Section structure, abstract length, reference count |
| venue_fit    | 15%    | Keyword overlap, page limit compliance |
| compliance   | 10%    | Macro file, blind review requirements |

Calibration: `confidence_pct = raw_score × (1.0 − (0.5 − acceptance_rate))`

## Adding a Venue

1. Copy any `venues/*.yaml` as a starting point
2. Set `id`, `name`, `family`, `mode`, `template`, `page_limit`, `acceptance_rate`
3. Fill `keywords[]` — these drive keyword-overlap scoring
4. Set `criteria.*` — required sections, minimums, blocker flags
5. Ensure `scoring_weights.*` sums to 1.0
6. Run `pipeline venues` to verify it loads

## Testing

```bash
pytest tests/ -v           # all unit tests
pytest tests/ -v --tb=long # verbose on failure
```

Tests target `stages/` directly. No CLI subprocess calls in tests.
Fixture: `tests/fixtures/sample_paper.tex` — minimal IEEEtran paper.

## Git Identity

```bash
git config user.email "sdb.svnit@gmail.com"
git config user.name "Souradeepta Biswas"
```

## LLM (--deep flag)

Requires ollama running locally with these models:
- `qwen2.5:7b-instruct-q4_K_M` — reviewer + cover letter prompts
- `qwen2.5-coder:7b` — formatter check prompt

Check availability: `ollama list`

## Known Extractor Limitations

- Multi-line `\title{}` with newlines: regex collapses them (correct behavior)
- Theorems inside custom environments (not `\begin{theorem}`): not counted
- Page estimate is a heuristic — actual PDF page count may differ ±20%
- `.bib` reference counting: counts entries, not actual citations in text

## Current Improvement Notes

- TeX extraction follows nested `\\input` and `\\include` files with cycle protection.
- `extract.json` records resolved TeX dependencies.
- Section matching canonicalizes common variants such as `Related Work` and
  `related_work` for analyzer/scorer comparisons.
- Explicit `--main` values must be source-relative and remain under
  `papers/<id>/source/`.
- See `docs/improvement_plan.md` for remaining packaging, anonymity, and
  installability work.
