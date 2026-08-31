# User Guide

## Typical workflow

```bash
pipeline import paper08 ~/github/cwo-compliance-siem
pipeline extract paper08
pipeline analyze paper08 --venue ieee-tdsc
pipeline score paper08 --venue ieee-tdsc
pipeline format paper08 --venue ieee-tdsc
pipeline package paper08 --venue ieee-tdsc
```

Use `--main` when the source contains more than one document root:

```bash
pipeline extract paper08 --main paper/main.tex
pipeline format paper08 --venue ieee-tdsc --main paper/main.tex
```

The path is relative to the imported paper's `source/` directory. Absolute
paths and `..` traversal outside that directory are rejected.

## Choosing a target format

Use `--venue` when preparing a submission. It selects the correct family and
mode automatically and applies the venue's blind-review setting. Use `--to`
only when you want a family-level formatting preview, for example
`--to acm`. The two options are mutually exclusive.

Run `pipeline venues` to list supported venues and their page limits.

## Modular TeX support

The extractor follows brace-form `\\input{...}` and `\\include{...}` commands,
including extensionless references and nested directories. It avoids cycles
and stores the resolved files in `papers/<id>/artifacts/extract.json`.

Section names are normalized for scoring, so common forms such as `Related
Work`, `Literature Review`, and `Methods` can satisfy venue requirements.

## Troubleshooting

- If extraction reports multiple document roots, pass `--main`.
- If a venue is unknown, run `pipeline venues` and use its exact ID.
- If packaging says formatted output is missing, run `pipeline format` first.
- Review the generated checklist and compile the formatted TeX with the
  target venue's class/style files before submission.
