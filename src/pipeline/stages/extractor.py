import re
from pathlib import Path

SECURITY_KEYWORDS = [
    "compliance", "SIEM", "CVSS", "SOX", "PCI-DSS", "PKI", "TLS", "SSL",
    "certificate", "cryptography", "intrusion", "adversarial", "supply chain",
    "zero-trust", "ACME", "post-quantum", "PQC", "SIFI", "F5", "BIG-IP",
    "differential privacy", "NAT", "CT log", "transparency",
]


def extract(tex_path: Path) -> dict:
    text = tex_path.read_text(encoding="utf-8", errors="replace")

    title = _extract_title(text)
    abstract_words = _count_abstract_words(text)
    sections = _extract_sections(text)
    theorems = len(re.findall(r"\\begin\{theorem\}", text))
    lemmas = len(re.findall(r"\\begin\{lemma\}", text))
    propositions = len(re.findall(r"\\begin\{proposition\}", text))
    corollaries = len(re.findall(r"\\begin\{corollary\}", text))
    figures = len(re.findall(r"\\begin\{figure", text))
    tables = len(re.findall(r"\\begin\{table", text))
    references = _count_references(text, tex_path)
    has_dataset = bool(re.search(r"\b(dataset|corpus|CICIDS|benchmark)\b", text, re.I))
    has_baseline = bool(re.search(r"\b(baseline|comparison|compared to|vs\.)\b", text, re.I))
    has_stat_test = bool(re.search(r"\b(wilcoxon|t-test|p-value|p<|p \<|significance)\b", text, re.I))
    macro_present = bool(re.search(r"\\input\{.*results", text))
    macro_count = len(re.findall(r"\\newcommand", text))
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
        "abstract_words": abstract_words,
        "sections": sections,
        "theorems": theorems,
        "lemmas": lemmas,
        "propositions": propositions,
        "corollaries": corollaries,
        "figures": figures,
        "tables": tables,
        "references": references,
        "estimated_pages": estimated_pages,
        "has_dataset": has_dataset,
        "has_baseline_comparison": has_baseline,
        "has_statistical_test": has_stat_test,
        "macro_file_present": macro_present,
        "results_macro_count": macro_count,
        "keywords_detected": keywords,
    }


def _extract_title(text: str) -> str:
    m = re.search(r"\\title\{(.+?)\}", text, re.DOTALL)
    if not m:
        return "Unknown Title"
    return re.sub(r"\\\\|\s+", " ", m.group(1)).strip()


def _count_abstract_words(text: str) -> int:
    m = re.search(r"\\begin\{abstract\}(.+?)\\end\{abstract\}", text, re.DOTALL)
    if not m:
        return 0
    clean = re.sub(r"\\[a-zA-Z]+\{[^}]*\}|\\[a-zA-Z]+|\$[^$]*\$", " ", m.group(1))
    return len(clean.split())


def _extract_sections(text: str) -> list:
    return re.findall(r"\\section\{([^}]+)\}", text)


def _count_references(text: str, tex_path: Path) -> int:
    bibitems = len(re.findall(r"\\bibitem", text))
    if bibitems:
        return bibitems
    bib_path = tex_path.with_suffix(".bib")
    if bib_path.exists():
        return len(re.findall(r"^@\w+\{", bib_path.read_text(), re.MULTILINE))
    return 0
