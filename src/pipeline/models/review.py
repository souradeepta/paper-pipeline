from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class DimensionScore:
    novelty: int
    rigor: int
    presentation: int
    venue_fit: int
    compliance: int


@dataclass
class ScoreReport:
    venue: str
    confidence_pct: int
    recommendation: str  # "submit" | "revise" | "wrong-venue"
    dimensions: DimensionScore
    warnings: List[str] = field(default_factory=list)
    blockers: List[str] = field(default_factory=list)


@dataclass
class Finding:
    severity: str  # "pass" | "warn" | "fail"
    rule: str
    message: str


@dataclass
class AnalysisReport:
    paper_id: str
    findings: List[Finding] = field(default_factory=list)
    llm_commentary: Optional[str] = None
