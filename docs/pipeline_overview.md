# Pipeline Architecture Overview

## Stage Flow

```
pipeline import <id> <src>    papers/<id>/source/          (copy-on-use)
pipeline extract <id>         papers/<id>/artifacts/extract.json
pipeline analyze <id>         papers/<id>/artifacts/analyze.json
pipeline score <id> --venue   papers/<id>/artifacts/score-<venue>.json
pipeline review <id> --venue  papers/<id>/artifacts/review-<venue>.md
pipeline format <id> --to <format-key>     papers/<id>/formatted/<format-key>/
pipeline format <id> --venue <venue-id>    # resolves family/mode automatically
pipeline package <id> --venue papers/<id>/submissions/<venue>-DATE.zip
```

Each stage writes a JSON/Markdown artifact. Artifacts persist between runs, so `pipeline score` can be re-run with different venues without re-running `extract`.

## Layer Architecture

```
CLI (cli/*.py)          ← thin click wrappers, Rich terminal output
    ↓
Stages (stages/*.py)    ← pure logic, no CLI concerns
    ↓
Models (models/*.py)    ← Paper, Venue, ScoreReport dataclasses
    ↓
LLM (llm/)             ← ollama subprocess wrapper + prompt templates
```

## Extractor

Reads a single `.tex` file. Uses regex to extract:
- `\section{}` → sections list
- `\begin{theorem}`, `\begin{lemma}`, etc. → formal results count
- `\begin{figure}`, `\begin{table}` → figure/table counts
- `.bib` file → reference count
- Pattern matching for dataset/baseline/statistical test flags
- Security keyword detection from `SECURITY_KEYWORDS` list

Page estimate: `sections*0.8 + theorems*0.4 + lemmas*0.3 + figures*0.6 + tables*0.5 + refs/10`

## Scorer

Five weighted dimensions → raw score → calibration → `confidence_pct`.

Calibration: `confidence_pct = raw × (1.0 − (0.5 − venue.acceptance_rate))`

Blockers: Any criterion tagged `page_limit_blocker: true` or `missing_eval_blocker: true` in venue YAML that is violated sets the relevant dimension to 0 and appends to `blockers[]`, forcing `recommendation: "revise"` regardless of overall score.

## Formatter

Extracts `body` content (everything after `\maketitle`, before `\bibliography`) from the source `.tex`. Renders a Jinja2 template with:
- New `\documentclass` and preamble for the target family
- Original body content injected verbatim
- Generates `checklist.md` listing manual steps that automation cannot handle

## Packager

Assembles the submission zip from:
1. Formatted `.tex` + `.bib` files
2. `results/` figures directory (copied from source)
3. Generated cover letter (`cover_letter.md` via Jinja2)
4. Submission instructions (`README.txt`)

The zip is written to `papers/<id>/submissions/<venue>-DATE.zip`.

## Portfolio Tracking

`papers/portfolio.yaml` tracks all imported papers, their status, scores, and submission history. This file is committed to git. All other content under `papers/` is gitignored.
