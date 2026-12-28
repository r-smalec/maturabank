"""Extract task metadata from official exam PDFs (papers and scoring guides).

Only facts are extracted: task numbers, points, page numbers and the codes of
curriculum requirements. Task wording is deliberately not stored.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

HEADING = re.compile(
    r"^\s*Zadanie\s+(?P<number>\d+(?:\.\d+)*)(?P<part>[a-z])?\.?\s*"
    r"\((?P<low>\d+)(?:\s*[–−-]\s*(?P<high>\d+))?\s*(?:pkt)?\)"
)
# "II.13) ...", "I.7) ...", "2.7. ...", "12.6) ...", optionally preceded by "Zdający:".
REQUIREMENT = re.compile(
    r"^\s*(?:Zdający:?\s*)?(?P<code>(?:[IVX]+|\d{1,2})\.\s?\d{1,2})(?:[.)]|\s)\s*(?P<text>.*)$"
)
STAGE = re.compile(r"[(\[](SP|P|G|III etap)[)\]]")
END_OF_REQUIREMENTS = re.compile(
    r"^\s*(Zasady oceniania|Schemat (punktowania|oceniania)|Poprawna odpowiedź|"
    r"Pełne rozwiązanie|Przykładow|Rozwiązanie|Oczekiwan)"
)


@dataclass
class Requirement:
    code: str
    stage: str | None
    text: str


@dataclass
class ExtractedTask:
    number: str
    points: int | None
    page: int
    requirements: list[Requirement] = field(default_factory=list)


NOISE = re.compile(
    r"\s*(\d?\s*Rozporządzenie Ministra|Egzamin maturalny z|Strona \d|Przykład|Zasady oceniania|"
    r"Wymagania (ogólne|szczegółowe|egzaminacyjne)|[IVX]+(\.| \() ?[A-ZIŻŹŚ]).*$",
    re.S,
)


def clean(text: str) -> str:
    """Drop page furniture, the education stage marker and the 'Zdający' boilerplate."""
    text = re.sub(r"^[\s.)]*([(\[](SP|P|G|III etap)[)\]]\.?)?\s*(Zdający:?)?\s*", "", text)
    text = NOISE.sub("", text)
    text = "".join(c for c in text if not 0x1D400 <= ord(c) <= 0x1D7FF)
    return re.sub(r"\.{2,}$", ".", re.sub(r"\s+", " ", text).strip(" ;,"))


def read_pages(pdf: Path) -> list[str]:
    import pymupdf  # imported lazily: only the pipeline needs it, not the site

    with pymupdf.open(pdf) as doc:
        return [page.get_text() for page in doc]


def extract_tasks(pages: list[str]) -> list[ExtractedTask]:
    """Return tasks in document order.

    Scoring guides sometimes split one task into lettered parts (11.1a, 11.1b);
    these are merged, because the paper presents them as a single task.
    """
    seen: set[str] = set()
    tasks: dict[str, ExtractedTask] = {}
    current: ExtractedTask | None = None
    for page_number, page in enumerate(pages, start=1):
        for line in page.splitlines():
            if match := HEADING.match(line):
                number = match["number"]
                label = number + (match["part"] or "")
                points = int(match["high"] or match["low"])
                if label in seen:  # repeated running header
                    current = None
                elif number in tasks:
                    current = tasks[number]
                    current.points += points
                else:
                    current = tasks[number] = ExtractedTask(number, points, page_number)
                seen.add(label)
                continue
            if current is None:
                continue
            if END_OF_REQUIREMENTS.match(line):
                current = None
            elif match := REQUIREMENT.match(line):
                current.requirements.append(
                    Requirement(match["code"].replace(" ", ""), None, match["text"].strip())
                )
            elif (
                line.strip()
                and current.requirements
                # A full stop ends the requirement; what follows is a footnote or a solution.
                and not re.search(r"\w{3}\.\s*$|\]\.\s*$", current.requirements[-1].text)
            ):
                current.requirements[-1].text += " " + line.strip()
    for task in tasks.values():
        for requirement in task.requirements:
            if stage := STAGE.search(requirement.text):
                requirement.stage = {"III etap": "G"}.get(stage[1], stage[1])
            requirement.text = clean(requirement.text)
    return list(tasks.values())
