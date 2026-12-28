"""Extraction for the formula used until 2014.

Papers print the points of a whole task and of its parts ("Zadanie 1. Balon (10 pkt)",
"1.1 (2 pkt)"). Scoring guides list no curriculum requirements and use several layouts.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

PAPER_HEADING = re.compile(
    r"^\s*(?:Zadanie\s+)?(?P<number>\d{1,2}(?:\.\d{1,2})?)\.?\s*"
    r"(?:[^\d()][^()]{0,60}?)?\s*\(\s*(?P<points>\d{1,2})\s*pkt\s*\)\s*$"
)
GUIDE_HEADING = re.compile(  # with the typos and cut-off words found in official keys
    r"^\s*(?:Z?a?d?a?n?i?[ae]\s+)?(?P<number>\d{1,2}(?:\.\d{1,2})?)\.?\s*"
    r"(?:[^\d()][^()]{0,60}?)?\s*"
    r"\(\s*(?:0\s*[–−-]\s*)?(?P<points>\d{1,2})\s*(?:pkt)?\s*\)\s*$"
)
GUIDE_BARE_HEADING = re.compile(
    r"^\s*Zadanie\s+(?P<number>\d{1,2}(?:\.\d{1,2})?)\.?\s*(?:[^\d\s].*)?$"
)
TABLE_POINTS = re.compile(r"^\s*\((\d) p\.\)\s*$")  # column header for closed tasks
BARE_POINTS = re.compile(r"^\s*0\s*[–−-]\s*(\d{1,2})\s*$")


@dataclass
class PaperTask:
    number: str
    points: int
    page: int


@dataclass
class GuideEntry:
    page: int
    points: int | None


def extract_paper(pages: list[str]) -> list[PaperTask]:
    """Return the smallest numbered units: parts where a task has them, else the task."""
    found: dict[str, PaperTask] = {}
    for page_number, page in enumerate(pages, start=1):
        for line in page.splitlines():
            if (m := PAPER_HEADING.match(line)) and m["number"] not in found:
                found[m["number"]] = PaperTask(m["number"], int(m["points"]), page_number)
    leaves = []
    for task in found.values():
        parts = [t for t in found.values() if t.number.startswith(task.number + ".")]
        if not parts:
            leaves.append(task)
        elif sum(t.points for t in parts) != task.points:
            raise ValueError(f"task {task.number}: parts do not add up to {task.points}")
    return leaves


def extract_guide(pages: list[str], numbers: list[str]) -> dict[str, GuideEntry]:
    """Entries for the given task numbers; missing ones are left out."""
    found: dict[str, GuideEntry] = {}
    pending: GuideEntry | None = None
    column: int | None = None  # points given once, in the header of a table of closed tasks
    for page_number, page in enumerate(pages, start=1):
        for line in page.splitlines():
            if m := GUIDE_HEADING.match(line):
                pending = column = None
                found.setdefault(m["number"], GuideEntry(page_number, int(m["points"])))
            elif m := GUIDE_BARE_HEADING.match(line):
                pending = None
                if m["number"] not in found:
                    pending = found[m["number"]] = GuideEntry(page_number, column)
            elif pending and (m := TABLE_POINTS.match(line)):
                pending.points = column = int(m[1])
                pending = None
            elif (
                pending and not column and (m := BARE_POINTS.match(line))
            ):  # one line per lettered part
                pending.points = (pending.points or 0) + int(m[1])
    if not found.keys() & set(numbers):  # 2005: a table with the number in its own cell
        return _from_table(pages, numbers)
    return {n: found[n] for n in numbers if n in found}


def _from_table(pages: list[str], numbers: list[str]) -> dict[str, GuideEntry]:
    """Numbers appear in order. Points share cells with formulas, so they are not read."""
    lines = [(p, line.strip()) for p, page in enumerate(pages, 1) for line in page.splitlines()]
    found: dict[str, GuideEntry] = {}
    position = 0
    # Rows are steps ("1.1", "1.2"), numbers with a dot ("1.", "31. - text") or bare numbers.
    # Bare numbers come last, because cells with points look the same.
    styles = [r"{}\.1$", r"{}\.(\s+\D|$)", r"{}$"]
    style = next(
        (
            s
            for s in styles
            if all(any(re.match(s.format(n), t) for _, t in lines) for n in numbers)
        ),
        styles[-1],
    )
    for number in numbers:
        for index in range(position, len(lines)):
            if re.match(style.format(number), lines[index][1]):
                found[number] = GuideEntry(lines[index][0], None)
                position = index + 1
                break
    return found
