from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class PaperStatus(str, Enum):
    IMPORTED = "imported"
    EXTRACTED = "extracted"
    ANALYZED = "analyzed"
    REVIEWED = "reviewed"
    READY = "ready"
    SUBMITTED = "submitted"
    ACCEPTED = "accepted"
    REJECTED = "rejected"


@dataclass
class Submission:
    venue: str
    submitted: Optional[str] = None
    decision: Optional[str] = None


@dataclass
class Paper:
    id: str
    title: str
    repo: str
    imported: Optional[str] = None
    status: PaperStatus = PaperStatus.IMPORTED
    scores: dict = field(default_factory=dict)
    submissions: list = field(default_factory=list)
