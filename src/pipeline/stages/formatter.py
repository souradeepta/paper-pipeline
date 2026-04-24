import re
from pathlib import Path
from jinja2 import Environment, FileSystemLoader

FAMILY_TEMPLATE_MAP = {
    "ieee-conference": "ieee/conference.tex.j2",
    "ieee-journal":    "ieee/journal.tex.j2",
    "acm":             "acm/template.tex.j2",
    "usenix":          "usenix/template.tex.j2",
    "springer":        "springer/template.tex.j2",
    "elsevier":        "elsevier/template.tex.j2",
}

FAMILY_CHECKLISTS = {
    "ieee-conference": [
        "Verify IEEEtran.cls is in paper/ directory",
        "Run: pdflatex paper.tex && bibtex paper && pdflatex paper.tex (x2)",
        "Check figure references resolve",
    ],
    "ieee-journal": [
        "Verify IEEEtran.cls is in paper/ directory",
        "Add \\IEEEmembership{} if applicable",
        "Verify journal-mode page count meets venue minimum",
    ],
    "acm": [
        "Download acmart.cls from ACM website",
        "Add ORCID to \\author{} block",
        "Run: pdflatex → bibtex → pdflatex → pdflatex",
        "Verify ACM rights block (add after acceptance)",
    ],
    "usenix": [
        "Download usenix-2020-09.sty from USENIX",
        "Blind: remove author block for double-blind submission",
        "Verify page count with USENIX template (18-page limit)",
    ],
    "springer": [
        "Download llncs.cls from Springer",
        "Use \\institute{} not \\affiliation{}",
        "Run: pdflatex → bibtex → pdflatex → pdflatex",
        "Verify LNCS author order (all authors must be listed)",
    ],
    "elsevier": [
        "Download elsarticle.cls from Elsevier",
        "Change [review] to [final] before camera-ready",
        "Add graphical abstract if required by journal",
    ],
}


def apply_format(tex_path: Path, family: str, templates_dir: Path, out_dir: Path) -> Path:
    if family not in FAMILY_TEMPLATE_MAP:
        raise ValueError(
            f"Unknown format family: {family}. Choose from: {list(FAMILY_TEMPLATE_MAP)}"
        )

    text = tex_path.read_text(encoding="utf-8", errors="replace")
    context = _build_context(text, tex_path)

    env = Environment(loader=FileSystemLoader(str(templates_dir)))
    template = env.get_template(FAMILY_TEMPLATE_MAP[family])
    rendered = template.render(**context)

    out_dir.mkdir(parents=True, exist_ok=True)
    out_tex = out_dir / tex_path.name
    out_tex.write_text(rendered, encoding="utf-8")

    checklist = _build_checklist(family)
    (out_dir / "checklist.md").write_text(checklist, encoding="utf-8")

    return out_dir


def _extract_body(text: str) -> str:
    m = re.search(
        r"\\maketitle(.+?)(?:\\bibliographystyle|\\bibliography|\\end\{document\})",
        text, re.DOTALL
    )
    if m:
        return m.group(1).strip()
    m = re.search(r"\\begin\{document\}(.+?)\\end\{document\}", text, re.DOTALL)
    return m.group(1).strip() if m else ""


def _extract_abstract(text: str) -> str:
    m = re.search(r"\\begin\{abstract\}(.+?)\\end\{abstract\}", text, re.DOTALL)
    return m.group(1).strip() if m else ""


def _extract_title(text: str) -> str:
    m = re.search(r"\\title\{(.+?)\}", text, re.DOTALL)
    return re.sub(r"\s+", " ", m.group(1)).strip() if m else "Untitled"


def _extract_bibfile(text: str, tex_path: Path) -> str:
    m = re.search(r"\\bibliography\{([^}]+)\}", text)
    return m.group(1) if m else tex_path.stem


def _build_context(text: str, tex_path: Path) -> dict:
    return {
        "title": _extract_title(text),
        "abstract": _extract_abstract(text),
        "body": _extract_body(text),
        "author_name": "Souradeepta Biswas",
        "author_email": "sdb.svnit@gmail.com",
        "author_affiliation": "American Express",
        "shorttitle": _extract_title(text)[:40],
        "bibfile": _extract_bibfile(text, tex_path),
        "macro_file": "../results/results.tex" if "\\input{../results" in text else None,
        "blind": False,
        "keywords_str": "network security, PKI, compliance, cryptography",
    }


def _build_checklist(family: str) -> str:
    items = FAMILY_CHECKLISTS.get(family, ["Review formatted output manually"])
    lines = [f"# Pre-Submission Checklist ({family})\n"]
    for item in items:
        lines.append(f"- [ ] {item}")
    return "\n".join(lines)
