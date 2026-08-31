import re
from pathlib import Path

SECURITY_KEYWORDS = [
    "compliance", "SIEM", "CVSS", "SOX", "PCI-DSS", "PKI", "TLS", "SSL",
    "certificate", "cryptography", "intrusion", "adversarial", "supply chain",
    "zero-trust", "ACME", "post-quantum", "PQC", "SIFI", "F5", "BIG-IP",
    "differential privacy", "NAT", "CT log", "transparency",
]


def find_main_tex(source_dir: Path, main_tex: Path | str | None = None) -> Path:
    """Find a paper's entry-point TeX file deterministically.

    Imported papers frequently have nested source trees and do not necessarily
    call their entry point ``paper.tex``.  A document containing a
    ``\\documentclass`` is an entry point. Multiple document roots are rejected
    so callers do not accidentally analyze the wrong manuscript.
    """
    source_dir = Path(source_dir).resolve()
    if main_tex is not None:
        candidate = Path(main_tex)
        if candidate.is_absolute():
            raise ValueError("Main TeX path must be source-relative, not absolute")
        candidate = (source_dir / candidate).resolve()
        if not candidate.is_relative_to(source_dir):
            raise ValueError(
                f"Main TeX path must stay within source directory: {main_tex}"
            )
        if not candidate.is_file() or candidate.suffix.lower() != ".tex":
            raise FileNotFoundError(f"Main TeX file not found: {candidate}")
        return candidate

    candidates = sorted(
        (p for p in source_dir.rglob("*.tex") if p.is_file()),
        key=lambda p: p.relative_to(source_dir).as_posix(),
    )
    if not candidates:
        raise FileNotFoundError(f"No .tex file found in {source_dir}")
    document_files = []
    for candidate in candidates:
        text = candidate.read_text(encoding="utf-8", errors="replace")
        if re.search(r"(?m)^\s*\\documentclass(?:\[[^]]*\])?\{", text):
            document_files.append(candidate)
    if len(document_files) > 1:
        roots = ", ".join(
            path.relative_to(source_dir).as_posix() for path in document_files
        )
        raise ValueError(
            f"Multiple document roots found in {source_dir}: {roots}. "
            "Pass --main with the source-relative entry point."
        )
    return document_files[0] if document_files else candidates[0]


def extract(tex_path: Path) -> dict:
    tex_path = Path(tex_path).resolve()
    if not tex_path.is_file():
        raise FileNotFoundError(f"TeX file not found: {tex_path}")
    sources = _resolve_tex_sources(tex_path)
    text = "\n".join(source_text for _, source_text in sources)
    root_text = sources[0][1]

    title = _extract_title(root_text)
    abstract = _extract_abstract(text)
    abstract_words = _count_abstract_words(text)
    sections = _extract_sections(text)
    theorems = len(re.findall(r"\\begin\{theorem\}", text))
    lemmas = len(re.findall(r"\\begin\{lemma\}", text))
    propositions = len(re.findall(r"\\begin\{proposition\}", text))
    corollaries = len(re.findall(r"\\begin\{corollary\}", text))
    figures = len(re.findall(r"\\begin\{figure", text))
    tables = len(re.findall(r"\\begin\{table", text))
    bibliography_files = []
    for source_path, source_text in sources:
        bibliography_files.extend(_bibliography_paths(source_text, source_path))
    bibliography_files = _unique_paths(bibliography_files)
    references = _count_references(text, tex_path, bibliography_files)
    has_dataset = bool(re.search(r"\b(dataset|corpus|CICIDS|benchmark)\b", text, re.I))
    has_baseline = bool(re.search(r"\b(baseline|comparison|compared to|vs\.)\b", text, re.I))
    has_stat_test = bool(re.search(r"\b(wilcoxon|t-test|p-value|p<|p \<|significance)\b", text, re.I))
    macro_present = bool(re.search(r"\\(?:input|include)\s*\{[^}]*results", text))
    macro_count = len(re.findall(r"\\newcommand", text))
    has_reproducibility = bool(re.search(
        r"\b(reproducib(?:ility|le)|open[- ]source|artifact(?:s)?|code (?:and )?data|released as)",
        text,
        re.I,
    ))
    keywords = [k for k in SECURITY_KEYWORDS if k.lower() in text.lower()]
    section_count = len(sections)
    estimated_pages = round(
        section_count * 0.8 + theorems * 0.4 + lemmas * 0.3 +
        figures * 0.6 + tables * 0.5 + references / 10, 1
    )
    paper_id = tex_path.stem

    return {
        "paper_id": paper_id,
        "title": title,
        "abstract": abstract,
        "abstract_words": abstract_words,
        "sections": sections,
        "theorems": theorems,
        "lemmas": lemmas,
        "propositions": propositions,
        "corollaries": corollaries,
        "figures": figures,
        "tables": tables,
        "references": references,
        "bibliography_files": [str(path) for path in bibliography_files],
        "dependencies": [str(path) for path, _ in sources],
        "estimated_pages": estimated_pages,
        "has_dataset": has_dataset,
        "has_baseline_comparison": has_baseline,
        "has_statistical_test": has_stat_test,
        "has_reproducibility_statement": has_reproducibility,
        "macro_file_present": macro_present,
        "results_macro_count": macro_count,
        "keywords_detected": keywords,
    }


def _resolve_tex_sources(tex_path: Path) -> list[tuple[Path, str]]:
    """Read the entry point and its TeX includes once, in traversal order."""
    resolved_sources: list[tuple[Path, str]] = []
    visited: set[Path] = set()
    visiting: set[Path] = set()

    def visit(path: Path) -> None:
        path = path.resolve()
        if path in visited or path in visiting or not path.is_file():
            return
        visiting.add(path)
        source_text = path.read_text(encoding="utf-8", errors="replace")
        resolved_sources.append((path, source_text))
        for include_ref in _included_paths(source_text):
            included_path = _resolve_include_path(path.parent, include_ref)
            if included_path is not None:
                visit(included_path)
        visiting.remove(path)
        visited.add(path)

    visit(tex_path)
    return resolved_sources


def _included_paths(text: str) -> list[str]:
    """Find brace-form TeX input/include commands, ignoring comments."""
    uncommented = re.sub(r"(?m)(?<!\\)%.*$", "", text)
    return [
        match.group(1).strip()
        for match in re.finditer(r"\\(?:input|include)\s*\{([^{}]+)\}", uncommented)
    ]


def _resolve_include_path(parent: Path, reference: str) -> Path | None:
    reference_path = Path(reference)
    candidates = [parent / reference_path]
    if reference_path.suffix == "":
        candidates.append(parent / reference_path.with_suffix(".tex"))
    for candidate in candidates:
        candidate = candidate.resolve()
        if candidate.is_file():
            return candidate
    return None


def _unique_paths(paths: list[Path]) -> list[Path]:
    unique = []
    seen = set()
    for path in paths:
        path = path.resolve()
        if path not in seen:
            seen.add(path)
            unique.append(path)
    return unique


def _extract_title(text: str) -> str:
    m = re.search(r"\\title\{(.+?)\}", text, re.DOTALL)
    if not m:
        return "Unknown Title"
    return re.sub(r"\\\\|\s+", " ", m.group(1)).strip()


def _count_abstract_words(text: str) -> int:
    return len(_extract_abstract(text).split())


def _extract_abstract(text: str) -> str:
    m = re.search(r"\\begin\{abstract\}(.*?)\\end\{abstract\}", text, re.DOTALL)
    if not m:
        return ""
    return _clean_latex(m.group(1))


def _clean_latex(value: str) -> str:
    """Turn abstract markup into stable plain text for reports and letters."""
    value = re.sub(r"(?m)%.*$", " ", value)
    value = re.sub(r"\\[a-zA-Z@]+\*?(?:\s*\[[^]]*\])?\{([^{}]*)\}", r"\1", value)
    value = re.sub(r"\\[a-zA-Z@]+\*?", " ", value)
    value = value.replace("{", " ").replace("}", " ")
    value = re.sub(r"\$+", " ", value)
    return re.sub(r"\s+", " ", value).strip()


def _extract_sections(text: str) -> list:
    return re.findall(r"\\section\{([^}]+)\}", text)


def _count_references(
    text: str, tex_path: Path, bibliography_files: list[Path] | None = None
) -> int:
    bibitems = len(re.findall(r"\\bibitem", text))
    if bibitems:
        return bibitems
    total = 0
    seen = set()
    paths = bibliography_files or _bibliography_paths(text, tex_path)
    for bib_path in paths:
        if bib_path in seen or not bib_path.exists():
            continue
        seen.add(bib_path)
        total += len(re.findall(
            r"^\s*@(?:\w+|string|preamble|comment)\s*\{",
            bib_path.read_text(encoding="utf-8", errors="replace"),
            re.MULTILINE | re.IGNORECASE,
        ))
    return total


def _bibliography_paths(text: str, tex_path: Path) -> list[Path]:
    """Resolve all BibTeX and BibLaTeX resources referenced by ``tex_path``."""
    refs = []
    for match in re.finditer(r"\\bibliography\{([^}]*)\}", text):
        refs.extend(part.strip() for part in match.group(1).split(",") if part.strip())
    for match in re.finditer(r"\\addbibresource(?:\[[^]]*\])?\{([^}]*)\}", text):
        refs.append(match.group(1).strip())

    # A legacy document may omit the bibliography command but sit beside a
    # same-named .bib file.
    if not refs:
        refs.append(tex_path.stem)

    paths = []
    for ref in refs:
        ref_path = Path(ref)
        if ref_path.suffix.lower() != ".bib":
            ref_path = ref_path.with_suffix(".bib")
        # Search from the TeX directory through its ancestors.  This covers
        # both conventional colocated bibliographies and imported nested
        # trees with a shared source-root bibliography.
        candidates = [parent / ref_path for parent in (tex_path.parent, *tex_path.parent.parents)]
        for candidate in candidates:
            if candidate.exists():
                paths.append(candidate.resolve())
                break
    return paths


def bibliography_paths(text: str, tex_path: Path) -> list[Path]:
    """Public wrapper used by packaging to include every bibliography file."""
    return _bibliography_paths(text, tex_path)
