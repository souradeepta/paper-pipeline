# Adding a New Venue

## Step 1: Create the YAML file

Copy an existing venue as a starting point:

```bash
cp venues/ieee-tdsc.yaml venues/my-new-venue.yaml
```

## Step 2: Fill in the required fields

```yaml
id: my-new-venue           # must match filename (minus .yaml)
name: Full Venue Name
family: ieee               # ieee | acm | usenix | springer | elsevier
mode: conference           # conference | journal
template: ieee/conference.tex.j2   # must exist in templates/
page_limit: 12
columns: 2
blind: true
acceptance_rate: 0.20      # historical; used for score calibration
submission_system: HotCRP  # for README.txt in submission package
```

## Step 3: Set keywords

Keywords drive the `venue_fit` dimension of the scorer. Include 5-10 terms that match the venue CFP:

```yaml
keywords:
  - network security
  - intrusion detection
  - cryptography
```

## Step 4: Set criteria

```yaml
criteria:
  required_sections:
    - introduction
    - background
    - methodology
    - evaluation
    - related_work
    - conclusion
  min_references: 20
  min_figures: 3
  needs_baseline_comparison: true
  needs_dataset_description: false
  needs_statistical_test: false
  needs_reproducibility_statement: false
  page_limit_blocker: true     # set to false to make page limit a warning, not blocker
  missing_eval_blocker: true   # set to false if venue accepts position/survey papers
```

## Step 5: Set scoring weights (must sum to 1.0)

```yaml
scoring_weights:
  novelty: 0.25
  rigor: 0.30
  presentation: 0.20
  venue_fit: 0.15
  compliance: 0.10
```

## Step 6: Verify it loads

```bash
pipeline venues
```

The new venue should appear in the table. If not, check for YAML syntax errors.

## Step 7: Score a paper

```bash
pipeline score paper08 --venue my-new-venue
```

## Template Families

If the venue uses a format not covered by existing templates, add a new template:

1. Create `templates/<family>/template.tex.j2`
2. Add the mapping to `FAMILY_TEMPLATE_MAP` in `src/pipeline/stages/formatter.py`
3. Add a checklist entry to `FAMILY_CHECKLISTS` in the same file

Template context variables: `title`, `abstract`, `body`, `author_name`, `author_email`,
`author_affiliation`, `bibfile`, `macro_file`, `blind`, `keywords_str`, `shorttitle`.
