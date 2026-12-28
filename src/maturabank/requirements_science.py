"""Scoring guides for chemistry and biology (formulas 2015 and 2023).

Unlike in physics, parts of a task may be headed by the number alone ("1.1. (0–1)"),
and a requirement is a numbered item below a section title:

    III. Metabolizm.
    3. Oddychanie wewnątrzkomórkowe. Zdający:
    3) opisuje na podstawie schematów przebieg [...]
"""

from __future__ import annotations

import re
import unicodedata

from .extract import ExtractedTask, Requirement

HEADING = re.compile(
    r"^\s*(?:Zadanie\s+)?(?P<number>\d{1,2}(?:\.\d{1,2})?)\.?\s*"
    r"\(\s*0\s*[–−-]\s*(?P<points>\d{1,2})\s*\)\s*$"
)
PARENT = re.compile(r"^\s*Zadanie\s+(?P<number>\d{1,2})\.\s*$")
END = re.compile(
    r"^\s*(Zasady oceniania(?! rozwi)|Schemat (punktowania|oceniania)|Przykładow|Rozwiązani[ea]|"
    r"Poprawn[ae] odpowied|Oczekiwan|\d p(kt)?\.? –)"
)
NOISE = re.compile(
    r"^\s*(\d{0,2}\s*Załącznik nr|(podstawy )?programowej kształcenia ogólnego|"
    r".*[Rr]ozporządzeni[ae] Ministra|.*Dz\. ?U\.|Strona \d|"
    r"Egzamin maturalny z|Zasady oceniania rozwiązań|Wymagani[ae] (ogóln|szczegół|egzamin|określ)|"
    r"\d{1,3}\s*$)"
)
STAGE = re.compile(
    r"^\s*((?P<stage>III|IV|V)\.? etap (edukacyjny|kształcenia)|(?P<lower>GIMNAZJUM)|"
    r"(Zakres|P(?i:oziom)) (?=(?i:pod|roz)))"
    r"[^\w(]*(\w+ )?(?P<level>(?i:podstawowy|rozszerzony))?\W*(\(gimnazjum\)\s*)?$"
)
START = re.compile(r"^\s*Wymagani[ae] (ogólne|egzaminacyjne)")
SECTION = re.compile(r"^\s*(?P<code>[IVX]+)(?:\.\s*|\s+)(?=[A-ZŁŚŻ][a-ząćęłńóśźż])")
SUBSECTION = re.compile(r"^\s*(?P<code>\d{1,2})\.\s*(?=[A-ZŁŚŻ])")
ITEM = re.compile(r"^\s*(?P<code>(?:\d{1,2}\.\s?)?\d{1,2})\)\s*")
# Skills listed next to the content of the curriculum. They say nothing about the topic.
GENERAL = re.compile(
    r"^(Poznanie świata|Pogłębi[ae]nie|Poszukiwanie|Rozumowanie|Postawa|Rozwijanie|Posługiwanie|"
    r"Wykorzystanie|Pozyskiwanie|Opanowanie)"
)
# The text layer of a few tables mixes in the neighbouring column, a footnote or the solution.
STRAY = [
    r"\. dotyczących budowy i funkcjonowania organizmu ludzkiego\. Zdający objaśnia.*$",
    r"\. \[\.\.\.\] i przetwarza informacje pozyskane z różnorodnych źródeł.*$",
    r"(?<=zjawiska biologiczne \[\.\.\.\],) przedstawia związki między strukturą a funkcją na "
    r"różnych poziomach organizacji życia \[\.\.\.\]\.",
    r"\. (Hipokotyl siewek|Uwaga: |R! R! |źródłowych$|lustro$|CH2OH CHO$|obserwacji \[).*$",
    r"\. organizmu ludzkiego na różnych poziomach złożoności.*$",
    r"i tworzenie informacji\. Zdający odczytuje .* źródeł \[\.\.\.\]\. (?=jednogenowe)",
    r"Zdający rozumie znaczenie ochrony .* zrównoważonego rozwoju\. (?=i ekosystemów)",
    r"poziomach organizacji życia\. Zdający .* organizacji życia \[\.\.\.\]\. (?=materii)",
    r"przedstawia i wyjaśnia procesy i zjawiska biologiczne\. (?=poszczególnych)",
    r"\. szczególnych rozwiązań w okresie czasowego.*$",
    r"\. egzaminacyjnych dla egzaminu maturalnego.*$",
    r"\. Zdający objaśnia funkcjonowanie organizmu.*$",
    r"\. złożoności; dostrzega związki.*$",
    r"^Zdający (?=pisze)",
]


def tidy(text: str) -> str:
    text = unicodedata.normalize("NFKC", text)
    text = "".join(c for c in text if unicodedata.category(c) != "Co")
    text = re.sub(r"\[\s*(?:\.\.\.|…)\s*\]", "[...]", text)
    text = re.sub(r"(?<=\w)- (?=-?\w)", "-", re.sub(r"\s+", " ", text))
    return re.sub(r"\s*Zdający\s*:?\s*$", "", text.strip()).strip(" ;,.:")


LOWER = re.compile(r"\((G|SP)\)")


def heading(text: str) -> str:
    """A section title without the phrase that introduces its items."""
    text = LOWER.sub("", tidy(text)).replace("−", "–")
    text = re.sub(r"[.;,]?\s*(Zdający|Zadający|Uczeń)\b.*$", "", text)
    text = re.sub(r"\. (?=[a-ząćęłńóśźż]).*$", "", text)
    return re.sub(r"\s+", " ", re.sub(r"(?<=\.) \d{1,2}\. ", " ", text)).strip(" .,;:")


def requirements(lines: list[str]) -> list[Requirement]:
    """Items of the detailed requirements, each preceded by the titles of its sections."""
    stage: str | None = None
    target: list[str] = []
    items: list[tuple[str, str | None, list[list[str]]]] = []
    titles: dict[str, list[str]] = {"section": [], "subsection": []}
    codes = {"section": "", "subsection": ""}
    for line in lines:
        if NOISE.match(line):
            continue
        if m := STAGE.match(line):
            basic = (m["level"] or "").lower() == "podstawowy"
            stage = "G" if m["stage"] == "III" or m["lower"] else "P" if basic else None
            titles = {"section": [], "subsection": []}
            codes = {"section": "", "subsection": ""}
            target = []
        elif m := SECTION.match(line):
            target = [line[m.end() :]]
            titles = {"section": target, "subsection": []}
            codes = {"section": m["code"], "subsection": ""}
        elif m := SUBSECTION.match(line):
            target = [line[m.end() :]]
            if GENERAL.match(" ".join(titles["section"])):  # chemistry numbers its sections 1, 2
                titles, codes = {"section": []}, {"section": ""}
            titles = {**titles, "subsection": target}
            codes = {**codes, "subsection": m["code"]}
        elif m := ITEM.match(line):
            number = m["code"].replace(" ", "")
            above = [codes["section"], "" if "." in number else codes["subsection"]]
            code = ".".join(filter(None, [*above, number]))
            target = [line[m.end() :]]
            items.append((code, stage, [titles["section"], titles["subsection"], target]))
        else:
            target.append(line)
    found = []
    for code, level, parts in items:
        text = re.sub(r"(?<=\]\.) \d.*$", "", tidy(" ".join(parts.pop())))
        for pattern in STRAY:
            text = re.sub(pattern, "", text)
        text = text.strip(" .")
        above = [heading(" ".join(part)) for part in parts]
        if text and not (above[0] and GENERAL.match(above[0])):
            if LOWER.search(" ".join(parts[0] + parts[1])):
                level = "G"
            title = ", ".join(filter(None, above))
            found.append(Requirement(code, level, f"{title}: {text}" if title else text))
    return found


def extract_guide(pages: list[str]) -> dict[str, ExtractedTask]:
    """Smallest numbered units. Requirements given once for a whole task go to all its parts."""
    tasks: dict[str, ExtractedTask] = {}
    blocks: dict[str, list[str]] = {}
    current: list[str] | None = None
    skipped = False
    for page_number, page in enumerate(pages, start=1):
        for line in page.splitlines():
            if m := HEADING.match(line):
                number = m["number"]
                current = None
                if number not in tasks:
                    tasks[number] = ExtractedTask(number, int(m["points"]), page_number)
                    current = blocks[number] = []
                skipped = False
            elif m := PARENT.match(line):  # requirements for all parts, no points
                current, skipped = None, False
                if m["number"] not in blocks:
                    current = blocks[m["number"]] = []
            elif current is not None:
                if END.match(line):
                    skipped = True
                elif START.match(line) and not requirements(current):
                    skipped = False  # printed below the solution
                if not skipped and line.strip():
                    current.append(line)
    for number, task in tasks.items():
        parent = number.split(".")[0]
        task.requirements = requirements(blocks[number]) or requirements(blocks.get(parent, []))
    parents = {number.split(".")[0] for number in tasks if "." in number}
    return {number: task for number, task in tasks.items() if number not in parents}
