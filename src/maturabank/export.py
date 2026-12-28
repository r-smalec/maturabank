"""Markdown export of tasks. Only metadata and links: wording is not republished."""

from __future__ import annotations

from collections.abc import Iterable

from .models import Exam, Task


def points_label(points: int) -> str:
    return f"{points} pkt"


def page_link(exam: Exam, task: Task, kind: str) -> str:
    document = next(d for d in exam.documents if d.kind == kind)
    page = task.official.paper_page if kind == "paper" else task.official.scoring_page
    return f"{document.url}#page={page}"


def to_markdown(rows: Iterable[tuple[Exam, Task]], topic_names: dict[str, str]) -> str:
    rows = list(rows)
    total = sum(t.official.points for _, t in rows)
    lines = ["# Zestaw zadań – MaturaBank", "", f"Zadań: {len(rows)}. Razem: {total} pkt.", ""]
    for index, (exam, task) in enumerate(rows, start=1):
        o = task.official
        topics = ", ".join(topic_names[t] for t in task.community.topics) or "bez klasyfikacji"
        lines.append(
            f"{index}. **Matura {exam.year}, formuła {exam.formula}, zadanie {o.number}** "
            f"({points_label(o.points)}) – {topics}. "
            f"[Arkusz, s. {o.paper_page}]({page_link(exam, task, 'paper')}), "
            f"[zasady oceniania, s. {o.scoring_page}]({page_link(exam, task, 'scoring_guide')})"
        )
    lines += ["", "Treść zadań znajduje się w oficjalnych arkuszach CKE."]
    return "\n".join(lines) + "\n"
