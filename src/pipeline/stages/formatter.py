import re
from pathlib import Path
from jinja2 import Environment, FileSystemLoader
from pipeline.models.venue import Venue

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


def format_key(family: str, mode: str | None = None) -> str:
    """Return the template/output key for a family and optional venue mode."""
    if isinstance(family, Venue):
        return venue_format_key(family)
    if family == "ieee":
        if mode not in {"conference", "journal"}:
            raise ValueError("IEEE formatting requires mode 'conference' or 'journal'")
        return f"ieee-{mode}"
    return family


def venue_format_key(venue: Venue) -> str:
    return format_key(venue.family, venue.mode)


def resolve_format_key(venue_or_family: Venue | str, mode: str | None = None) -> str:
    """Resolve either a Venue object or family/mode pair to a format key."""
    if isinstance(venue_or_family, Venue):
        return venue_format_key(venue_or_family)
    return format_key(venue_or_family, mode)


def apply_format(
    tex_path: Path,
    family: str | None = None,
    templates_dir: Path | None = None,
    out_dir: Path | None = None,
    *,
    venue: Venue | None = None,
    blind: bool | None = None,
) -> Path:
    if isinstance(family, Venue) and venue is None:
        venue, family = family, None
    if venue is not None:
        family = venue_format_key(venue)
        if blind is None:
            blind = venue.blind
    if family is None or templates_dir is None or out_dir is None:
        raise TypeError("family, templates_dir, and out_dir are required")
    # Keep existing callers working with explicit template keys while also
    # accepting a bare non-IEEE family.
    if family == "ieee":
        raise ValueError("IEEE formatting requires mode, or pass a Venue")
    if family not in FAMILY_TEMPLATE_MAP:
        raise ValueError(
            f"Unknown format family: {family}. Choose from: {list(FAMILY_TEMPLATE_MAP)}"
        )

    text = tex_path.read_text(encoding="utf-8", errors="replace")
    context = _build_context(text, tex_path, blind=bool(blind))

    env = Environment(loader=FileSystemLoader(str(templates_dir)), autoescape=False)
    template = env.get_template(FAMILY_TEMPLATE_MAP[family])
    rendered = template.render(**context)

    out_dir.mkdir(parents=True, exist_ok=True)
    out_tex = out_dir / tex_path.name
    out_tex.write_text(rendered, encoding="utf-8")

    checklist = _build_checklist(family)
    (out_dir / "checklist.md").write_text(checklist, encoding="utf-8")

    return out_dir


def _extract_body(text: str) -> str:
    abstract_end = re.search(r"\\end\{abstract\}", text)
    if abstract_end:
        body = text[abstract_end.end():]
        # Elsevier wraps title/abstract in frontmatter; it must not leak into
        # the body of a target template.
        body = re.sub(r"^\s*\\end\{frontmatter\}", "", body, count=1)
    else:
        title_end = re.search(r"\\maketitle", text)
        body = text[title_end.end():] if title_end else text
    body = re.split(r"\\bibliographystyle|\\bibliography|\\addbibresource|\\end\{document\}", body, maxsplit=1)[0]
    # A source may contain a bibliography command before a final document
    # section; discard only the command itself and everything after it.
    # The rendered document is rooted at the package directory.  Relative
    # references that climbed out of a nested source ``paper/`` directory
    # must be rooted again so copied results/figures remain reachable.
    body = re.sub(
        r"(\\(?:includegraphics|input|include)\s*(?:\[[^]]*\])?\{)\.\./+",
        r"\1",
        body,
    )
    return body.strip()


def _extract_abstract(text: str) -> str:
    m = re.search(r"\\begin\{abstract\}(.*?)\\end\{abstract\}", text, re.DOTALL)
    if not m:
        return ""
    value = re.sub(r"(?m)%.*$", " ", m.group(1))
    value = re.sub(r"\\[a-zA-Z@]+\*?(?:\s*\[[^]]*\])?\{([^{}]*)\}", r"\1", value)
    value = re.sub(r"\\[a-zA-Z@]+\*?", " ", value)
    value = value.replace("{", " ").replace("}", " ")
    return re.sub(r"\s+", " ", value).strip()


def _extract_title(text: str) -> str:
    m = re.search(r"\\title\{(.+?)\}", text, re.DOTALL)
    return re.sub(r"\s+", " ", m.group(1)).strip() if m else "Untitled"


def _extract_bibfile(text: str, tex_path: Path) -> str:
    m = re.search(r"\\bibliography\{([^}]+)\}", text)
    if m:
        return ",".join(part.strip() for part in m.group(1).split(",") if part.strip())
    m = re.search(r"\\addbibresource(?:\[[^]]*\])?\{([^}]+)\}", text)
    return m.group(1).strip() if m else tex_path.stem


def _build_context(text: str, tex_path: Path, blind: bool = False) -> dict:
    return {
        "title": _extract_title(text),
        "abstract": _extract_abstract(text),
        "body": _extract_body(text),
        "author_name": "" if blind else "Souradeepta Biswas",
        "author_email": "" if blind else "sdb.svnit@gmail.com",
        "author_affiliation": "" if blind else "American Express",
        "shorttitle": _extract_title(text)[:40],
        "bibfile": _extract_bibfile(text, tex_path),
        # Formatted output and packages have a common root, so this path is
        # valid both when compiling a package and when compiling formatted/.
        "macro_file": "results/results.tex" if re.search(r"\\(?:input|include)\s*\{[^}]*results[^}]*\}", text) else None,
        "blind": blind,
        "keywords_str": "network security, PKI, compliance, cryptography",
    }


def _build_checklist(family: str) -> str:
    items = FAMILY_CHECKLISTS.get(family, ["Review formatted output manually"])
    lines = [f"# Pre-Submission Checklist ({family})\n"]
    for item in items:
        lines.append(f"- [ ] {item}")
    return "\n".join(lines)
