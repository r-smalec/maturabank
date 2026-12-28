"""Canonical data model. JSON files in data/ must validate against it.

Every task separates `official` facts (read from CKE documents) from
`community` data (classification made by MaturaBank).
"""

from __future__ import annotations

from datetime import date
from enum import StrEnum
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, HttpUrl, model_validator


class Model(BaseModel):
    model_config = ConfigDict(extra="forbid")


class VerificationStatus(StrEnum):
    EXTRACTED = "extracted"  # read automatically, points not confirmed by a second source
    CROSS_CHECKED = "cross_checked"  # paper and scoring guide agree
    HUMAN_VERIFIED = "human_verified"  # confirmed by a person against the PDF


class Requirement(Model):
    code: str
    stage: Literal["extended", "basic", "lower"] = "extended"
    text: str


class Official(Model):
    number: Annotated[str, Field(pattern=r"^\d+(\.\d+)*$")]
    points: Annotated[int, Field(ge=1, le=10)]
    paper_page: Annotated[int, Field(ge=1)]
    # None: the official guide does not show where this task is.
    scoring_page: Annotated[int, Field(ge=1)] | None
    requirements: list[Requirement]


class Community(Model):
    """Not official CKE data."""

    topics: list[str]  # leaf topic ids, primary first
    # "content": assigned by reading the task, for papers whose guides list no requirements.
    basis: Literal["requirements", "sibling_tasks", "content", "manual"] | None = None
    difficulty: Literal["easy", "medium", "hard"] | None = None
    note: str | None = None


class Task(Model):
    id: Annotated[str, Field(pattern=r"^[a-z0-9-]+$")]
    official: Official
    community: Community
    verification: VerificationStatus
    # Only facts and links are published, never the task wording (docs/decyzje.md, 3).
    content_policy: Literal["metadata_only"] = "metadata_only"


class Document(Model):
    # "solutions": the paper with answers filled in, published instead of a scoring guide.
    kind: Literal["paper", "scoring_guide", "solutions"]
    url: HttpUrl
    sha256: Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
    pages: Annotated[int, Field(ge=1)]


class Exam(Model):
    id: str
    subject: str
    year: Annotated[int, Field(ge=2005)]
    session: Literal["main"]
    # As printed on the paper. In 2020 the exams were postponed, so it may not be the actual day.
    # None: covers printed until 2014 give only the month and year.
    cover_date: date | None
    formula: Literal["2005", "2015", "2023"]
    level: Literal["basic", "extended"]
    paper_code: str
    total_points: int
    documents: list[Document]
    tasks: list[Task]

    @property
    def paper(self) -> Document:
        return self.documents[0]

    @property
    def answers(self) -> Document:
        return self.documents[1]

    @model_validator(mode="after")
    def _consistent(self) -> Exam:
        total = sum(t.official.points for t in self.tasks)
        if total != self.total_points:
            raise ValueError(f"{self.id}: points add up to {total}, expected {self.total_points}")
        if len(self.documents) != 2 or self.documents[0].kind != "paper":
            raise ValueError(f"{self.id}: needs one paper followed by one answer document")
        if self.answers.kind == "paper":
            raise ValueError(f"{self.id}: needs an answer document")
        if self.cover_date and self.cover_date.year != self.year:
            raise ValueError(f"{self.id}: cover date outside {self.year}")
        for t in self.tasks:
            if t.id != f"{self.id}-{t.official.number.replace('.', '-')}":
                raise ValueError(f"unexpected task id {t.id}")
            if t.official.paper_page > self.paper.pages:
                raise ValueError(f"{t.id}: page outside the paper")
            if (t.official.scoring_page or 1) > self.answers.pages:
                raise ValueError(f"{t.id}: page outside the scoring guide")
        return self


class Topic(Model):
    id: str
    slug: Annotated[str, Field(pattern=r"^[a-z0-9-]+$")]
    name: str
    description: str
    related: list[str] = []
    # Regular expressions tested against the text of official requirements.
    patterns: list[str] = []
    children: list[Topic] = []


class Taxonomy(Model):
    subject: str
    slug: str
    name: str
    name_genitive: str
    description: str
    # Requirements about skills rather than physics content; never decide the topic.
    transversal_patterns: list[str]
    topics: list[Topic]


class Source(Model):
    year: Annotated[int, Field(ge=2005)]
    cover_date: date | None = None
    formula: Literal["2005", "2015", "2023"]
    level: Literal["basic", "extended"]
    paper_code: str
    total_points: int
    paper_url: HttpUrl
    answers_url: HttpUrl
    answers_kind: Literal["scoring_guide", "solutions"] = "scoring_guide"
    # Inclusive page range, when one document covers both levels.
    answers_pages: tuple[int, int] | None = None
