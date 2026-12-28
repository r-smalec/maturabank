from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .export import to_markdown
from .models import Exam, Taxonomy
from .store import DATA, ROOT, load_all, load_subject, write_json


def main(argv: list[str] | None = None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(
        prog="maturabank", description="Otwarty bank zadań maturalnych"
    )
    parser.add_argument("--subject", help="np. physics; domyślnie wszystkie przedmioty")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("ingest", help="pobierz PDF-y i zbuduj dane JSON")
    commands.add_parser("validate", help="sprawdź wszystkie dane")
    commands.add_parser("stats", help="pokaż statystyki bazy")
    commands.add_parser("schema", help="zapisz JSON Schema do schemas/")
    search = commands.add_parser("search", help="wyszukaj zadania")
    search.add_argument("--topic", help="identyfikator lub slug działu albo zagadnienia")
    search.add_argument("--year-from", type=int, default=0)
    search.add_argument("--year-to", type=int, default=9999)
    search.add_argument("--formula", choices=["2005", "2015", "2023"])
    search.add_argument("--level", choices=["basic", "extended"])
    search.add_argument("--points", type=int)
    search.add_argument("--format", choices=["md", "json"], default="md")
    site = commands.add_parser("site", help="wygeneruj statyczną stronę")
    site.add_argument("--out", type=Path, default=ROOT / "dist")
    args = parser.parse_args(argv)

    if args.command == "ingest":
        from .pipeline import run

        names = (
            [args.subject] if args.subject else [p.parent.name for p in DATA.glob("*/sources.json")]
        )
        for exam in (exam for name in names for exam in run(name)):
            print(f"{exam.id}: {len(exam.tasks)} zadań")
        return 0
    if args.command == "schema":
        for model in (Exam, Taxonomy):
            path = ROOT / "schemas" / f"{model.__name__.lower()}.schema.json"
            write_json(path, model.model_json_schema())
        return 0

    subjects = [load_subject(args.subject)] if args.subject else load_all()
    if args.command in ("validate", "stats"):
        print(json.dumps({s.taxonomy.subject: s.stats() for s in subjects}, indent=2))
    elif args.command == "search":
        topics = {t.id: t for s in subjects for t in s.topics.values()}
        rows = [row for s in subjects for row in s.tasks()]
        if args.topic:
            ids = {t.id for t in topics.values() if args.topic in (t.id, t.slug)}
            if not ids:
                parser.error(f"nieznane zagadnienie: {args.topic}")
            rows = [row for s in subjects for i in ids & s.topics.keys() for row in s.tasks_in(i)]
        rows = [
            (e, t)
            for e, t in rows
            if args.year_from <= e.year <= args.year_to
            and args.formula in (None, e.formula)
            and args.level in (None, e.level)
            and args.points in (None, t.official.points)
        ]
        if args.format == "json":
            payload = [{"exam": e.id, **t.model_dump(mode="json")} for e, t in rows]
            print(json.dumps(payload, ensure_ascii=False, indent=2))
        else:
            names = {s.taxonomy.subject: s.taxonomy.name for s in subjects}
            print(to_markdown(rows, {t.id: t.name for t in topics.values()}, names), end="")
    elif args.command == "site":
        from .site import build

        print(f"{build(subjects, args.out)} stron -> {args.out}")
    return 0
