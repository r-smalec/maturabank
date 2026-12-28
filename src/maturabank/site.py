"""Static site generator: canonical JSON -> plain HTML that works without JavaScript."""

from __future__ import annotations

import json
import os
import shutil
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import quote, urlsplit

from jinja2 import Environment, PackageLoader, StrictUndefined
from markupsafe import Markup

from .export import LEVELS, answers_label, page_link
from .models import Exam, Task, Topic
from .store import Subject, write_json

PACKAGE = Path(__file__).parent
MIN_TASKS_TO_INDEX = 3
STATUS = {
    "extracted": "odczytane automatycznie, bez potwierdzenia punktacji w drugim dokumencie",
    "cross_checked": "uzgodnione automatycznie z arkuszem i zasadami oceniania",
    "human_verified": "sprawdzone przez człowieka",
}
STAGES = {"extended": "", "basic": "zakres podstawowy", "lower": "wcześniejszy etap edukacji"}


@dataclass(frozen=True)
class Config:
    site_url: str
    repo_url: str | None

    @classmethod
    def from_env(cls) -> Config:
        """SITE_URL / REPO_URL win; on GitHub Actions both follow from the repository name."""
        repository = os.environ.get("GITHUB_REPOSITORY")
        site, repo = "http://localhost:8000", None
        if repository:
            owner, name = repository.split("/")
            site, repo = (
                f"https://{owner.lower()}.github.io/{name}",
                f"https://github.com/{repository}",
            )
        return cls(
            (os.environ.get("SITE_URL") or site).rstrip("/"), os.environ.get("REPO_URL") or repo
        )

    @property
    def base(self) -> str:
        return urlsplit(self.site_url).path


def plural(count: int, one: str, few: str, many: str) -> str:
    if count == 1:
        form = one
    elif count % 10 in (2, 3, 4) and count % 100 not in (12, 13, 14):
        form = few
    else:
        form = many
    return f"{count} {form}"


def number_key(number: str) -> list[int]:
    return [int(part) for part in number.split(".")]


def summary(subjects: list[Subject]) -> dict[str, int]:
    """Totals for the whole bank."""
    stats = [s.stats() for s in subjects]
    return {
        "tasks": sum(s["tasks"] for s in stats),
        "exams": sum(s["exams"] for s in stats),
        "subjects": len(stats),
        "max_points": max(t.official.points for s in subjects for _, t in s.tasks()),
        "year_from": min(s["year_from"] for s in stats),
        "year_to": max(s["year_to"] for s in stats),
        "cross_checked": sum(s["cross_checked"] for s in stats),
        "human_verified": sum(s["human_verified"] for s in stats),
    }


class Site:
    def __init__(self, subjects: list[Subject], out: Path, config: Config) -> None:
        self.subjects, self.out, self.config = subjects, out, config
        self.sitemap: list[str] = []
        self.pages = 0
        self.env = Environment(
            loader=PackageLoader("maturabank"),
            autoescape=True,
            undefined=StrictUndefined,
            trim_blocks=True,
            lstrip_blocks=True,
        )
        self.env.globals.update(
            url=lambda path: config.base + path,
            repo_url=config.repo_url,
            page_link=page_link,
            answers_label=answers_label,
            host=lambda url: urlsplit(str(url)).netloc,
            LEVELS=LEVELS,
            nav=[(s.taxonomy.name, f"/{s.taxonomy.slug}/") for s in subjects],
            plural=plural,
            tasks_label=lambda n: plural(n, "zadanie", "zadania", "zadań"),
            points_label=lambda n: plural(n, "punkt", "punkty", "punktów"),
            topic_path=self.topic_path,
            task_path=self.task_path,
            issue_url=self.issue_url,
            task_data=self.task_data,
            STATUS=STATUS,
            STAGES=STAGES,
        )

    # -- URLs -----------------------------------------------------------------

    def topic_path(self, subject: Subject, topic: Topic) -> str:
        parent = subject.parents.get(topic.id)
        middle = f"{parent.slug}/" if parent else ""
        return f"/{subject.taxonomy.slug}/{middle}{topic.slug}/"

    @staticmethod
    def task_path(task: Task) -> str:
        return f"/zadania/{task.id}/"

    def issue_url(self, template: str, task: Task | None = None) -> str | None:
        if not self.config.repo_url:
            return None
        query = f"template={template}.yml"
        if task:
            query += f"&task_id={quote(task.id)}&title={quote(f'[{task.id}] ')}"
        return f"{self.config.repo_url}/issues/new?{query}"

    # -- Rendering --------------------------------------------------------------

    def page(
        self,
        path: str,
        template: str,
        *,
        title: str,
        description: str,
        crumbs: list[tuple[str, str]] | None = None,
        index: bool = True,
        schema: dict[str, object] | None = None,
        **context: object,
    ) -> None:
        canonical = self.config.site_url + path
        graph: list[dict[str, object]] = []
        if schema:
            graph.append({"url": canonical, "inLanguage": "pl", **schema})
        if crumbs:
            graph.append(
                {
                    "@type": "BreadcrumbList",
                    "itemListElement": [
                        {
                            "@type": "ListItem",
                            "position": i,
                            "name": name,
                            "item": self.config.site_url + target,
                        }
                        for i, (name, target) in enumerate(crumbs, start=1)
                    ],
                }
            )
        json_ld = None
        if graph:
            payload = {"@context": "https://schema.org", "@graph": graph}
            text = json.dumps(payload, ensure_ascii=False).replace("<", "\\u003c")
            json_ld = Markup(text)  # noqa: S704 - "<" is escaped above
        html = self.env.get_template(template).render(
            title=title,
            description=description,
            canonical=canonical,
            crumbs=crumbs or [],
            index=index,
            json_ld=json_ld,
            **context,
        )
        target = (
            self.out / path.strip("/") / "index.html"
            if path != "/404.html"
            else (self.out / "404.html")
        )
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(html, encoding="utf-8", newline="\n")
        self.pages += 1
        if index:
            self.sitemap.append(canonical)

    def task_data(self, subject: Subject, exam: Exam, task: Task) -> dict[str, object]:
        """Compact record used by the browser and by the static JSON API."""
        return {
            "id": task.id,
            "subject": subject.taxonomy.subject,
            "subject_name": subject.taxonomy.name,
            "year": exam.year,
            "formula": exam.formula,
            "level": exam.level,
            "number": task.official.number,
            "points": task.official.points,
            "topics": task.community.topics,
            "topic_names": [subject.topics[t].name for t in task.community.topics],
            "requirements": [r.model_dump(mode="json") for r in task.official.requirements],
            "url": self.config.site_url + self.task_path(task),
            "paper_url": page_link(exam, task, "paper"),
            "scoring_guide_url": page_link(exam, task, "answers"),
            "answers_kind": exam.answers.kind,
            "verification": str(task.verification),
            "content_policy": task.content_policy,
        }

    def build(self) -> int:
        totals = summary(self.subjects)
        self.env.globals["totals"] = totals
        self.page(
            "/",
            "home.html",
            title="MaturaBank – zadania maturalne według tematów",
            description="Otwarty bank zadań maturalnych. Znajdź zadania z oficjalnych arkuszy CKE "
            "według działu, roku i punktacji, z odnośnikami do zasad oceniania.",
            schema={"@type": "WebSite", "name": "MaturaBank"},
            subjects=self.subjects,
        )
        for subject in self.subjects:
            self.subject_pages(subject)
        self.exam_pages()
        self.static_pages(totals)
        self.machine_files(totals)
        return self.pages

    def subject_pages(self, subject: Subject) -> None:
        tax = subject.taxonomy
        root = [("MaturaBank", "/"), (tax.name, f"/{tax.slug}/")]
        self.page(
            f"/{tax.slug}/",
            "subject.html",
            title=f"Zadania maturalne z {tax.name_genitive} według działów | MaturaBank",
            description=f"Zadania maturalne z {tax.name_genitive} z lat "
            f"{subject.stats()['year_from']}–{subject.stats()['year_to']} podzielone na działy. "
            "Odnośniki do arkuszy CKE i zasad oceniania.",
            crumbs=root,
            schema={
                "@type": "CollectionPage",
                "name": f"Zadania maturalne z {tax.name_genitive}",
            },
            subject=subject,
        )
        for topic in subject.topics.values():
            rows = subject.tasks_in(topic.id)
            if not rows:
                continue  # no empty topic pages
            parent = subject.parents.get(topic.id)
            crumbs = [*root]
            if parent:
                crumbs.append((parent.name, self.topic_path(subject, parent)))
            crumbs.append((topic.name, self.topic_path(subject, topic)))
            years = [e.year for e, _ in rows]
            span = f"{min(years)}–{max(years)}" if min(years) != max(years) else str(years[0])
            self.page(
                self.topic_path(subject, topic),
                "topic.html",
                title=f"{topic.name} – zadania maturalne z {tax.name_genitive} | MaturaBank",
                description=f"{topic.name}: {plural(len(rows), 'zadanie', 'zadania', 'zadań')} "
                f"z arkuszy maturalnych CKE ({span}). Wybierz według roku i punktacji, sprawdź "
                "arkusze oraz zasady oceniania.",
                crumbs=crumbs,
                index=len(rows) >= MIN_TASKS_TO_INDEX,
                schema={
                    "@type": "CollectionPage",
                    "name": f"{topic.name} – zadania maturalne z {tax.name_genitive}",
                },
                subject=subject,
                topic=topic,
                rows=rows,
                span=span,
                related=[subject.topics[r] for r in topic.related if subject.tasks_in(r)],
            )
        for exam in subject.exams:
            for position, task in enumerate(exam.tasks):
                self.task_page(subject, exam, task, position, root)

    def task_page(
        self,
        subject: Subject,
        exam: Exam,
        task: Task,
        position: int,
        root: list[tuple[str, str]],
    ) -> None:
        topics = [subject.topics[t] for t in task.community.topics]
        crumbs = [*root]
        if topics:
            area = subject.parents[topics[0].id]
            crumbs += [(t.name, self.topic_path(subject, t)) for t in (area, topics[0])]
        name = f"Zadanie {task.official.number}, matura {exam.year}, {LEVELS[exam.level]}"
        crumbs.append((name, self.task_path(task)))
        related = []
        if topics:
            related = [
                (e, t)
                for e, t in subject.tasks_in(topics[0].id)
                if t.community.topics[0] == topics[0].id and e.id != exam.id
            ][:5]
        description = (
            f"Matura z {subject.taxonomy.name_genitive} {exam.year}, formuła {exam.formula}, "
            f"{LEVELS[exam.level]}, zadanie {task.official.number}: zagadnienia i punktacja. "
            "Odnośniki do arkusza CKE i odpowiedzi."
        )
        self.page(
            self.task_path(task),
            "task.html",
            title=f"{name} (formuła {exam.formula}) – {subject.taxonomy.name.lower()} | MaturaBank",
            description=description,
            crumbs=crumbs,
            # Metadata-only pages have little value in search results.
            index=task.content_policy != "metadata_only",
            schema={
                "@type": "LearningResource",
                "name": name,
                "educationalLevel": f"matura, {LEVELS[exam.level]}",
                "learningResourceType": "zadanie egzaminacyjne",
                "about": [t.name for t in topics],
                "isBasedOn": str(exam.documents[0].url),
            },
            subject=subject,
            exam=exam,
            task=task,
            topics=topics,
            related=related,
            previous=exam.tasks[position - 1] if position else None,
            following=exam.tasks[position + 1] if position + 1 < len(exam.tasks) else None,
        )

    def exam_pages(self) -> None:
        exams = [(s, e) for s in self.subjects for e in s.exams]
        years = sorted({e.year for _, e in exams}, reverse=True)
        genitives = [s.taxonomy.name_genitive for s in self.subjects]
        names = " i ".join(filter(None, [", ".join(genitives[:-1]), genitives[-1]]))
        missing = {
            s.taxonomy.name: sorted(set(range(years[-1], years[0])) - {e.year for e in s.exams})
            for s in self.subjects
        }
        root = [("MaturaBank", "/"), ("Arkusze", "/arkusze/")]
        self.page(
            "/arkusze/",
            "exams.html",
            title=f"Arkusze maturalne z {names}, zasady oceniania | MaturaBank",
            description=f"Oficjalne arkusze maturalne z lat {years[-1]}–{years[0]} wraz z zasadami "
            "oceniania i spisem zadań według tematów.",
            crumbs=root,
            schema={"@type": "CollectionPage", "name": "Arkusze maturalne"},
            subjects=self.subjects,
            missing=missing,
        )
        for year in years:
            self.page(
                f"/arkusze/{year}/",
                "year.html",
                title=f"Matura {year} – arkusze i zadania z {names} | MaturaBank",
                description=f"Arkusze maturalne z {year} roku: wszystkie zadania z punktacją "
                "i zagadnieniami, odnośniki do CKE i zasad oceniania.",
                crumbs=[*root, (str(year), f"/arkusze/{year}/")],
                schema={"@type": "CollectionPage", "name": f"Matura {year}"},
                year=year,
                names=names,
                exams=[(s, e) for s, e in exams if e.year == year],
            )

    def static_pages(self, totals: dict[str, object]) -> None:
        def simple(slug: str, name: str, title: str, description: str, **extra: object) -> None:
            self.page(
                f"/{slug}/",
                f"{slug}.html",
                title=f"{title} | MaturaBank",
                description=description,
                crumbs=[("MaturaBank", "/"), (name, f"/{slug}/")],
                **extra,
            )

        simple(
            "wyszukiwarka",
            "Wyszukiwarka",
            "Wyszukiwarka zadań maturalnych",
            "Wyszukaj zadania maturalne według działu, zagadnienia, roku, formuły, punktacji "
            "i wymagań podstawy programowej.",
            subjects=self.subjects,
            all_tasks=sorted(
                ((s, e, t) for s in self.subjects for e, t in s.tasks()),
                key=lambda row: -row[1].year,
            ),
        )
        simple(
            "zestaw",
            "Twój zestaw",
            "Twój zestaw zadań",
            "Ułóż własny zestaw zadań maturalnych, zmień kolejność, wydrukuj lub udostępnij.",
            index=False,
        )
        simple(
            "o-projekcie",
            "O projekcie",
            "O projekcie",
            "Skąd pochodzą dane MaturaBank, jak powstaje klasyfikacja zadań i co oznacza status "
            "weryfikacji.",
        )
        simple(
            "dla-programistow",
            "Dla programistów i AI",
            "Dane dla programistów i systemów AI",
            "Otwarte dane o zadaniach maturalnych w formacie JSON: struktura, pliki do pobrania "
            "i zasady cytowania źródeł.",
            subjects=self.subjects,
        )
        self.page(
            "/404.html",
            "404.html",
            title="Nie ma takiej strony | MaturaBank",
            description="Nie znaleziono strony.",
            index=False,
        )

    def machine_files(self, totals: dict[str, object]) -> None:
        shutil.copytree(PACKAGE / "static", self.out / "static", dirs_exist_ok=True)
        # Files served verbatim from the site root, e.g. search engine verification.
        shutil.copytree(PACKAGE / "root", self.out, dirs_exist_ok=True)
        (self.out / ".nojekyll").touch()
        records = [self.task_data(s, e, t) for s in self.subjects for e, t in s.tasks()]
        write_json(self.out / "api/v1/tasks.json", {"stats": totals, "tasks": records})
        for subject in self.subjects:
            write_json(
                self.out / f"api/v1/{subject.taxonomy.subject}/taxonomy.json",
                subject.taxonomy.model_dump(mode="json"),
            )
        urls = "".join(f"  <url><loc>{u}</loc></url>\n" for u in self.sitemap)
        (self.out / "sitemap.xml").write_text(
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n',
            encoding="utf-8",
            newline="\n",
        )
        (self.out / "robots.txt").write_text(
            f"User-agent: *\nAllow: /\n\nSitemap: {self.config.site_url}/sitemap.xml\n",
            encoding="utf-8",
            newline="\n",
        )


def build(subjects: list[Subject], out: Path, config: Config | None = None) -> int:
    if out.exists():
        if any(out.iterdir()) and not (out / ".nojekyll").exists():
            raise ValueError(f"{out} is not empty and was not generated by this tool")
        shutil.rmtree(out)
    out.mkdir(parents=True)
    return Site(subjects, out, config or Config.from_env()).build()
