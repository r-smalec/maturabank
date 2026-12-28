"""Loading and saving of the canonical JSON files."""

from __future__ import annotations

import json
from collections.abc import Iterator
from dataclasses import dataclass, field
from pathlib import Path

from pydantic import TypeAdapter

from .models import Exam, Source, Task, Taxonomy, Topic, VerificationStatus

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"


def write_json(path: Path, payload: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
    path.write_text(text, encoding="utf-8", newline="\n")


def load_sources(subject: str, data: Path = DATA) -> list[Source]:
    raw = (data / subject / "sources.json").read_bytes()
    return TypeAdapter(list[Source]).validate_json(raw)


@dataclass
class Subject:
    taxonomy: Taxonomy
    exams: list[Exam]
    topics: dict[str, Topic] = field(init=False)
    parents: dict[str, Topic] = field(init=False)

    def __post_init__(self) -> None:
        self.topics, self.parents = {}, {}
        for area in self.taxonomy.topics:
            self.topics[area.id] = area
            for leaf in area.children:
                self.topics[leaf.id] = leaf
                self.parents[leaf.id] = area

    def tasks(self) -> Iterator[tuple[Exam, Task]]:
        for exam in self.exams:
            for task in exam.tasks:
                yield exam, task

    def tasks_in(self, topic_id: str) -> list[tuple[Exam, Task]]:
        ids = {topic_id, *(c.id for c in self.topics[topic_id].children)}
        return [(e, t) for e, t in self.tasks() if ids & set(t.community.topics)]

    def stats(self) -> dict[str, object]:
        tasks = [t for _, t in self.tasks()]
        years = [e.year for e in self.exams]
        return {
            "tasks": len(tasks),
            "exams": len(self.exams),
            "year_from": min(years),
            "year_to": max(years),
            "cross_checked": sum(t.verification != VerificationStatus.EXTRACTED for t in tasks),
            "human_verified": sum(
                t.verification == VerificationStatus.HUMAN_VERIFIED for t in tasks
            ),
            "unclassified": sum(not t.community.topics for t in tasks),
        }


def load_all(data: Path = DATA) -> list[Subject]:
    """Every subject in data/, by name. Topic ids must be unique across subjects."""
    subjects = [load_subject(p.parent.name, data) for p in data.glob("*/taxonomy.json")]
    ids = [topic for s in subjects for topic in s.topics]
    if repeated := {i for i in ids if ids.count(i) > 1}:
        raise ValueError(f"topic ids used by two subjects: {sorted(repeated)}")
    return sorted(subjects, key=lambda s: s.taxonomy.name)


def load_subject(subject: str, data: Path = DATA) -> Subject:
    base = data / subject
    taxonomy = Taxonomy.model_validate_json((base / "taxonomy.json").read_bytes())
    exams = [Exam.model_validate_json(p.read_bytes()) for p in (base / "exams").glob("*.json")]
    exams.sort(key=lambda e: (e.year, e.formula, e.level == "extended"), reverse=True)
    loaded = Subject(taxonomy, exams)
    check_references(loaded)
    return loaded


def check_references(subject: Subject) -> None:
    """Checks that span files: unique ids and known topics."""
    ids = [t.id for _, t in subject.tasks()]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate task ids")
    for _, task in subject.tasks():
        for topic in task.community.topics:
            if topic not in subject.parents:
                raise ValueError(f"{task.id}: unknown or non-leaf topic {topic!r}")
    for topic in subject.topics.values():
        for related in topic.related:
            if related not in subject.topics:
                raise ValueError(f"{topic.id}: unknown related topic {related!r}")
