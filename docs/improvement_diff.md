# Before/After Improvement Diff

Baseline: repository `HEAD` plus the pre-existing working-tree changes before
the Terra/Luna pass. After: the current working tree.

| Area | Before | After |
|---|---|---|
| TeX discovery | Selected a file lexically, including ambiguous document roots. | Explicit paths are constrained to `source/`; multiple roots require `--main`. |
| Modular papers | Extraction read only the entry-point file. | `\\input`/`\\include` trees are traversed once, cycle-safely. |
| Feature counts | Sections and metrics in included files were missed. | Counts and content signals aggregate across resolved sources. |
| Dependencies | Extraction did not expose included TeX files. | `extract.json` records resolved `dependencies`. |
| Section matching | `Related Work` did not satisfy `related_work`. | Shared canonical matching is used by analysis and scoring. |
| CLI behavior | Invalid venue errors could surface as tracebacks; format targets could conflict. | User-facing Click errors and mutually exclusive target selection. |
| Verification | No regression coverage for modular TeX or path safety. | New `tmp_path` tests cover recursion, cycles, ambiguity, and traversal. |

The complete machine-readable patch remains available through:

```bash
git diff HEAD
```
