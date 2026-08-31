# Developer Guide

## Layout

- `src/pipeline/stages/` contains stage logic.
- `src/pipeline/cli/` contains Click adapters.
- `src/pipeline/models/` contains dataclasses and serialized report models.
- `venues/` contains venue policy data.
- `templates/` contains Jinja2 format templates.
- `tests/` contains stage-level regression tests.

## Extraction contract

`extract(path)` resolves the entry point and recursively reads TeX includes.
The result is a JSON-compatible feature dictionary. `dependencies` contains
absolute resolved paths for the entry point and every readable included TeX
file. Keep traversal cycle-safe and do not count the same source twice.

Main-file selection belongs in `find_main_tex()`. Callers must pass a
source-relative path when selecting explicitly and should surface `ValueError`
and `FileNotFoundError` as user-facing CLI errors.

## Section matching

Use `pipeline.stages.section_matching.canonical_sections()` anywhere a venue
requirement is compared with extracted headings. Keep aliases centralized so
analysis and scoring cannot drift apart.

## Testing

```bash
pytest -q
make lint
git diff --check
```

Tests that write generated output should use `tmp_path`; this keeps the source
tree clean. For changes affecting packaging, add an archive-content assertion
and, where the required TeX toolchain is available, a temporary compilation
test.

## Contribution guidance

Keep venue-specific policy in YAML rather than hard-coding it in stages. Keep
CLI modules thin. Add a regression test for every parser edge case, especially
relative paths, nested includes, missing dependencies, and blind-review data.
