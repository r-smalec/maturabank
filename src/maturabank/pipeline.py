"""PDFs -> canonical exam JSON."""

from __future__ import annotations

import hashlib
import re
from pathlib import Path

from .classify import classify
from .extract import ExtractedTask, extract_tasks, read_pages
from .extract_legacy import extract_guide, extract_paper
from .fetch import fetch
from .models import (
    Community,
    Document,
    Exam,
    Official,
    Requirement,
    Source,
    Task,
    Taxonomy,
    VerificationStatus,
)
from .requirements_math import extract_requirements
from .requirements_science import extract_guide as extract_science_guide
from .store import DATA, ROOT, load_sources, write_json

CACHE = ROOT / ".cache" / "pdf"
STAGES = {None: "extended", "P": "basic", "SP": "lower", "G": "lower"}
LEVELS = {"extended": "ext", "basic": "basic"}


def exam_id(subject: str, source: Source) -> str:
    level = LEVELS[source.level]
    return f"{subject}-{source.year}-main-f{source.formula}-{level}"


def pdf_paths(subject: str, source: Source) -> tuple[Path, Path]:
    base = exam_id(subject, source)
    return CACHE / f"{base}-paper.pdf", CACHE / f"{base}-scoring.pdf"


def on_cover(code: str, cover: str) -> bool:
    """The 2014 covers have a broken text layer that splits the code or drops its first letter."""
    stem, _, session = code.rpartition("-")
    # Mathematics: "MA-P1_1P-1", with the rest of the session number elsewhere on the page.
    broken = rf"-({session}|{session[0]})(?!\d)"
    return code in cover or (stem[1:] in cover and re.search(broken, cover) is not None)


def read_tasks(
    subject: str, source: Source, paper: list[str], answers: list[str]
) -> tuple[dict[str, ExtractedTask], dict[str, ExtractedTask | None]]:
    """Tasks on the paper and their counterparts in the answer document."""
    if source.formula != "2005":
        on_paper = {t.number: t for t in extract_tasks(paper)}
        if subject in ("biology", "chemistry"):
            in_guide = extract_science_guide(answers)
        else:
            in_guide = {t.number: t for t in extract_tasks(answers)}
        if on_paper.keys() != in_guide.keys():
            raise ValueError(f"tasks differ: {on_paper.keys() ^ in_guide.keys()}")
        if subject == "mathematics":
            for number, requirements in extract_requirements(answers).items():
                in_guide[number].requirements = requirements
        return on_paper, in_guide
    on_paper = {t.number: ExtractedTask(t.number, t.points, t.page) for t in extract_paper(paper)}
    first, last = source.answers_pages or (1, len(answers))
    entries = extract_guide(answers[first - 1 : last], list(on_paper))
    return on_paper, {
        n: ExtractedTask(n, entries[n].points, entries[n].page + first - 1)
        if n in entries
        else None
        for n in on_paper
    }


def build_exam(
    subject: str, source: Source, taxonomy: Taxonomy, previous: Exam | None = None
) -> Exam:
    """Build one exam. Human work stored in `previous` is preserved."""
    paper_pdf, scoring_pdf = pdf_paths(subject, source)
    paper_pages, scoring_pages = read_pages(paper_pdf), read_pages(scoring_pdf)
    if not on_cover(source.paper_code, paper_pages[0]):
        raise ValueError(f"{paper_pdf.name}: cover does not mention {source.paper_code}")
    paper, scoring = read_tasks(subject, source, paper_pages, scoring_pages)

    eid = exam_id(subject, source)
    topics = classify({n: t.requirements if t else [] for n, t in scoring.items()}, taxonomy)
    kept = {t.id: t for t in previous.tasks} if previous else {}
    tasks = []
    for number, on_paper in paper.items():
        in_guide = scoring[number]
        guide_points = in_guide.points if in_guide else None
        # Solutions are a copy of the paper, so they confirm nothing.
        agree = source.answers_kind == "scoring_guide" and guide_points == on_paper.points
        conflict = guide_points is not None and guide_points != on_paper.points
        task = Task(
            id=f"{eid}-{number.replace('.', '-')}",
            official=Official(
                number=number,
                points=on_paper.points,
                paper_page=on_paper.page,
                scoring_page=in_guide.page if in_guide else None,
                requirements=[
                    Requirement(code=r.code, stage=STAGES[r.stage], text=r.text)
                    for r in (in_guide.requirements if in_guide else [])
                ],
            ),
            community=Community(
                topics=topics[number][0],
                basis=topics[number][1],
                note=None
                if not conflict
                else f"Arkusz podaje maksymalnie {on_paper.points} pkt, a nagłówek zadania "
                f"w zasadach oceniania {guide_points} pkt. Przyjęto punktację z arkusza.",
            ),
            verification=VerificationStatus.CROSS_CHECKED
            if agree
            else VerificationStatus.EXTRACTED,
        )
        if old := kept.get(task.id):
            if old.community.basis in ("manual", "content") or old.community.difficulty:
                task.community = old.community
            if old.verification == VerificationStatus.HUMAN_VERIFIED:
                if old.official != task.official:
                    raise ValueError(f"{task.id}: extraction contradicts a human-verified record")
                task.verification = old.verification
        tasks.append(task)

    def document(kind: str, url: object, path: Path, pages: int) -> Document:
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        return Document(kind=kind, url=url, sha256=digest, pages=pages)

    return Exam(
        id=eid,
        subject=subject,
        year=source.year,
        session="main",
        cover_date=source.cover_date,
        formula=source.formula,
        level=source.level,
        paper_code=source.paper_code,
        total_points=source.total_points,
        documents=[
            document("paper", source.paper_url, paper_pdf, len(paper_pages)),
            document(source.answers_kind, source.answers_url, scoring_pdf, len(scoring_pages)),
        ],
        tasks=tasks,
    )


def run(subject: str, data: Path = DATA) -> list[Exam]:
    sources = load_sources(subject, data)
    fetch(
        [
            (str(url), path)
            for s in sources
            for url, path in zip((s.paper_url, s.answers_url), pdf_paths(subject, s), strict=True)
        ]
    )
    taxonomy = Taxonomy.model_validate_json((data / subject / "taxonomy.json").read_bytes())
    exams = []
    for source in sources:
        path = data / subject / "exams" / f"{exam_id(subject, source)}.json"
        previous = Exam.model_validate_json(path.read_bytes()) if path.exists() else None
        exam = build_exam(subject, source, taxonomy, previous)
        write_json(path, exam.model_dump(mode="json"))
        exams.append(exam)
    return exams
