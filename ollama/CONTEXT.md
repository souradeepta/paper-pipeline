# paper-pipeline — Ollama Context

This file is auto-prepended to every qwen query for this project.

## Project: paper-pipeline

A Python CLI for analyzing, scoring, reformatting, and packaging IEEE security
research papers. Author: Souradeepta Biswas (sdb.svnit@gmail.com).

## CLI Commands

```bash
pipeline import <id> <path>      # import paper source
pipeline extract <id>             # parse .tex → extract.json
pipeline analyze <id> [--deep]    # rules + optional LLM review
pipeline score <id> --venue V     # compute confidence score
pipeline review <id> --venue V    # full Markdown review report
pipeline format <id> --to F       # reformat for a journal family
pipeline package <id> --venue V   # build submission zip
pipeline status                   # all papers + scores table
pipeline venues                   # all supported venues table
```

## Key Files

- `src/pipeline/stages/extractor.py` — regex-based .tex parser
- `src/pipeline/stages/scorer.py` — 5-dimension weighted scorer
- `src/pipeline/stages/analyzer.py` — rules engine
- `src/pipeline/stages/formatter.py` — Jinja2 template renderer
- `src/pipeline/stages/packager.py` — zip builder
- `src/pipeline/llm/ollama_client.py` — ollama subprocess wrapper
- `venues/*.yaml` — 10 venue definitions
- `templates/*/` — Jinja2 .tex.j2 templates per family
- `papers/portfolio.yaml` — paper status and submission tracking

## Scorer Dimensions

novelty (25%) + rigor (30%) + presentation (20%) + venue_fit (15%) + compliance (10%)
Calibration: confidence_pct = raw × (1.0 − (0.5 − acceptance_rate))

## Python Stack

Python 3.10+, click, jinja2, pyyaml, rich, pytest

## NIW Papers (10 total, 7 complete)

04 CT Log Poisoning → ieee-sp
05 ZTRCM → ieee-cns
06 NetChain → ieee-tifs
07 ACME Timing → ieee-sp
08 CWO-SIEM → ieee-tdsc
09 NATbreak → ieee-tifs
10 PQC Agility → ieee-tifs
01-03 planned
