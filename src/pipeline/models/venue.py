from dataclasses import dataclass, field
from typing import List


@dataclass
class VenueCriteria:
    required_sections: List[str]
    min_references: int
    min_figures: int
    needs_baseline_comparison: bool
    needs_dataset_description: bool
    needs_statistical_test: bool
    needs_reproducibility_statement: bool
    page_limit_blocker: bool = True
    missing_eval_blocker: bool = True


@dataclass
class ScoringWeights:
    novelty: float
    rigor: float
    presentation: float
    venue_fit: float
    compliance: float


@dataclass
class Venue:
    id: str
    name: str
    family: str
    mode: str
    template: str
    page_limit: int
    columns: int
    blind: bool
    acceptance_rate: float
    submission_system: str
    keywords: List[str]
    criteria: VenueCriteria
    scoring_weights: ScoringWeights
