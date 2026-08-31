"""Shared normalization for manuscript section names."""

import re


_SECTION_ALIASES = {
    "introduction": ("introduction", "intro"),
    "background": ("background", "preliminaries", "preliminaries and background"),
    "methodology": (
        "methodology",
        "method",
        "methods",
        "materials and methods",
        "approach",
    ),
    "evaluation": (
        "evaluation",
        "experiments",
        "experimental evaluation",
        "experimental setup",
        "results",
    ),
    "related_work": (
        "related work",
        "related_work",
        "related-work",
        "literature review",
        "prior work",
    ),
    "conclusion": ("conclusion", "conclusions"),
}


def _normalize_words(name: str) -> str:
    """Normalize a heading without assigning it a semantic alias."""
    name = name.replace(r"\&", " and ")
    name = re.sub(r"\\[a-zA-Z@]+\*?", " ", name)
    name = name.replace("{", " ").replace("}", " ")
    name = name.casefold().replace("_", " ")
    return re.sub(r"[^\w]+", " ", name, flags=re.UNICODE).strip()


_ALIASES_BY_NORMALIZED_NAME = {
    _normalize_words(alias): canonical
    for canonical, aliases in _SECTION_ALIASES.items()
    for alias in aliases
}


def canonical_section_name(name: str) -> str:
    """Return a stable comparison key for a human or venue section name."""
    normalized = _normalize_words(name)
    return _ALIASES_BY_NORMALIZED_NAME.get(normalized, normalized.replace(" ", "_"))


def canonical_sections(names: list[str]) -> set[str]:
    """Canonicalize a collection of section names for set comparisons."""
    return {canonical_section_name(name) for name in names}
