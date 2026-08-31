# Pipeline Improvement Plan

This plan follows Terra's audit and the Luna implementation pass.

## Completed in this pass

- Resolve `\\input` and `\\include` recursively with cycle protection.
- Aggregate sections, figures, tables, formal results, datasets, and other
  features from modular TeX sources.
- Record resolved TeX dependencies in `extract.json`.
- Canonicalize section names, including `Related Work` and `related_work`.
- Reject absolute or out-of-tree `--main` paths.
- Fail clearly when automatic main-file discovery finds multiple document roots.
- Improve CLI errors for invalid and ambiguous formatting requests.

## Next priorities

1. Give each venue its own formatted output directory and manifest containing
   the venue, blind-review state, source hash, and selected entry point.
2. Make packaging require a matching manifest and scan blind submissions for
   identity leaks before creating a zip.
3. Replace broad source copying with a dependency allowlist and validate all
   TeX, BibTeX, class, style, and figure dependencies.
4. Make formatted output self-contained and optionally compile it in a
   temporary directory as part of packaging.
5. Persist stage transitions and submission records in the portfolio.
6. Package templates and venue definitions so a non-editable installation can
   locate its resources reliably.
