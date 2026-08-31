# paper-pipeline

A Python CLI for analyzing, scoring, reformatting, and packaging IEEE security research papers for submission to multiple venues. Serves the 10-paper NIW cybersecurity portfolio.

## Quickstart

```bash
pip install -e .

# Import a paper from its repo
pipeline import paper08 ~/github/cwo-compliance-siem

# Extract features from LaTeX source
pipeline extract paper08

# Score against a venue
pipeline score paper08 --venue ieee-tdsc

# Full review report
pipeline review paper08 --venue ieee-tdsc

# Reformat for a different journal family
pipeline format paper08 --to acm

# Build submission zip
pipeline package paper08 --venue ieee-tdsc

# See all papers + scores
pipeline status

# See all supported venues
pipeline venues
```

## Stage Pipeline

```
import → extract → analyze → score → review → format → package
```

Each stage writes a JSON/Markdown artifact to `papers/<id>/artifacts/`. Stages are independently re-runnable.

## Supported Venues (10)

| ID | Name | Mode | Acceptance Rate |
|---|---|---|---|
| ieee-tdsc | IEEE Trans. Dependable and Secure Computing | journal | 18% |
| ieee-tifs | IEEE Trans. Information Forensics and Security | journal | 20% |
| ieee-sp | IEEE Symposium on Security and Privacy | conference | 15% |
| ieee-cns | IEEE Conference on Communications and Network Security | conference | 25% |
| ieee-eurosp | IEEE European Symposium on Security and Privacy | conference | 20% |
| acm-ccs | ACM CCS | conference | 15% |
| usenix-security | USENIX Security | conference | 18% |
| usenix-nsdi | USENIX NSDI | conference | 18% |
| springer-lncs | Springer LNCS (FC/ESORICS/PKC) | conference | 25% |
| elsevier-compsec | Elsevier Computers and Security | journal | 30% |

## Format Families

| `--to` | LaTeX class | Notes |
|---|---|---|
| ieee-conference | IEEEtran [conference] | IEEE S&P, CNS, EuroS&P |
| ieee-journal | IEEEtran [journal] | IEEE TDSC, TIFS |
| acm | acmart [sigconf] | ACM CCS |
| usenix | article + usenix sty | USENIX Security, NSDI |
| springer | llncs | Springer LNCS venues |
| elsevier | elsarticle | Elsevier journals |

## Scorer

5-dimension weighted score (0–100) calibrated against venue acceptance rate:

- **Novelty** (25%): theorem density, contribution keywords
- **Rigor** (30%): baseline comparison, dataset, statistical test, figures
- **Presentation** (20%): section structure, abstract length, reference count
- **Venue fit** (15%): keyword overlap, page limit compliance
- **Compliance** (10%): macro file present, blind review requirements

Confidence: `raw_score × (1.0 − (0.5 − acceptance_rate))`

## LLM Layer (--deep)

Requires [ollama](https://ollama.com) with:
- `qwen2.5:7b-instruct-q4_K_M` — prose reviewer + cover letter
- `qwen2.5-coder:7b` — formatter check

The `--deep` flag appends LLM prose commentary to the rules-based analysis. Rules always run; LLM is optional.

## Adding a Venue

1. Copy `venues/ieee-tdsc.yaml` as template
2. Edit `id`, `name`, `family`, `mode`, `template`, `page_limit`, `acceptance_rate`
3. Update `keywords`, `criteria`, `scoring_weights` (weights must sum to 1.0)
4. Run `pipeline venues` to verify

See `docs/adding_a_venue.md` for step-by-step guide.

## Development

```bash
pip install -e .
pytest tests/ -v
```

More detail is available in the [user guide](docs/user_guide.md),
[developer guide](docs/developer_guide.md), and [improvement plan](docs/improvement_plan.md).

## NIW Paper → Venue Mapping

| Paper | Primary | Secondary | Score target |
|---|---|---|---|
| 04 CT Poisoning | ieee-sp | ieee-eurosp | ≥ 65% |
| 05 ZTRCM | ieee-cns | ieee-sp | ≥ 70% |
| 06 NetChain | ieee-tifs | ieee-sp | ≥ 65% |
| 07 ACME Timing | ieee-sp | usenix-security | ≥ 60% |
| 08 CWO-SIEM | ieee-tdsc | ieee-cns | ≥ 70% |
| 09 NATbreak | ieee-tifs | ieee-sp | ≥ 65% |
| 10 PQC Agility | ieee-tifs | ieee-sp | ≥ 70% |
| 01 PKI Drift | ieee-tifs | usenix-security | ≥ 72% |
| 02 Policy-as-Code | ieee-sp | acm-ccs | ≥ 60% |
| 03 Diff-Private TLS | ieee-tdsc | ieee-sp | ≥ 65% |

## Author

Souradeepta Biswas — sdb.svnit@gmail.com
