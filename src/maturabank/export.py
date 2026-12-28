"""Markdown export of tasks. Only metadata and links: wording is not republished."""

from __future__ import annotations

from collections.abc import Iterable

from .models import Exam, Task


def points_label(points: int) -> str:
    return f"{points} pkt"


LEVELS = {"extended": "poziom rozszerzony", "basic": "poziom podstawowy"}
ANSWERS = {"scoring_guide": "Zasady oceniania", "solutions": "Rozwiązania"}


def page_link(exam: Exam, task: Task, kind: str) -> str:
    """Link to the page with the task; kind is "paper" or "answers"."""
    paper = kind == "paper"
    document = exam.paper if paper else exam.answers
    page = task.official.paper_page if paper else task.official.scoring_page
    return f"{document.url}#page={page}" if page else str(document.url)


def answers_label(exam: Exam, task: Task | None = None, unit: str = "s.") -> str:
    label = ANSWERS[exam.answers.kind]
    page = task.official.scoring_page if task else None
    return f"{label}, {unit} {page}" if page else label


def to_markdown(
    rows: Iterable[tuple[Exam, Task]], topic_names: dict[str, str], subject_names: dict[str, str]
) -> str:
    rows = list(rows)
    total = sum(t.official.points for _, t in rows)
    lines = ["# Zestaw zadań – MaturaBank", "", f"Zadań: {len(rows)}. Razem: {total} pkt.", ""]
    for index, (exam, task) in enumerate(rows, start=1):
        o = task.official
        topics = ", ".join(topic_names[t] for t in task.community.topics) or "bez klasyfikacji"
        lines.append(
            f"{index}. **{subject_names[exam.subject]}, matura {exam.year}, "
            f"formuła {exam.formula}, {LEVELS[exam.level]}, zadanie {o.number}** "
            f"({points_label(o.points)}) – {topics}. "
            f"[Arkusz, s. {o.paper_page}]({page_link(exam, task, 'paper')}), "
            f"[{answers_label(exam, task)}]({page_link(exam, task, 'answers')})"
        )
    lines += ["", "Treść zadań znajduje się w oficjalnych arkuszach CKE."]
    return "\n".join(lines) + "\n"
