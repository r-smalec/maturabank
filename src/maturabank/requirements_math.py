"""Requirements printed in mathematics scoring guides (formulas 2015 and 2023).

Until 2020: "4. Funkcje. Zdający wyznacza wzór funkcji (4.9, G8.4)."
From 2021: "Zdający:" followed by items such as "R3.1) ...", "11.1R) ..." or "XIII.R2) ...".
"""

from __future__ import annotations

import re
import unicodedata

from .extract import HEADING, Requirement

MAX_LINES = 60
CODE = r"(?:SP|[GPR])?\s?\d{1,2}\.\s?\d{1,2}"
OLD = re.compile(
    rf"Zdający[:,]?\s+(?P<text>.*?)\s*\((?P<codes>{CODE}(?:\s*[,;i]\s*{CODE})*)\.?\s*\)", re.S
)
ITEM = re.compile(
    r"^\s*(?P<code>(?:[IVX]+\.\s?R?\d{1,2}|[IVX]+(?=\))|[GPR]?\d{1,2}\.\d{1,2}R?|\d{1,2}(?=\.\s))[).]*)\s+(?=\S)",
    re.M,
)
UNCODED = re.compile(  # one 2019 entry names the section only
    r"^\s*(?P<code>\d{1,2})\. [^.]+\.\s+Zdający\s+(?P<text>[^.]+)\.", re.M
)
END = re.compile(
    r"^\s*(Zasady oceniania|Schemat (punktowania|oceniania)|Przykładow|Rozwiązani[ea]|Wersja|"
    r"Uwaga|Zadania otwarte|Strona \d)",
    re.M,
)


def blocks(pages: list[str]) -> dict[str, str]:
    """Task number -> text that follows its first heading."""
    found: dict[str, list[str]] = {}
    seen: set[str] = set()
    current: list[str] | None = None
    for line in "\n".join(pages).splitlines():
        if match := HEADING.match(line):
            label = match["number"] + (match["part"] or "")
            current = None if label in seen else found.setdefault(match["number"], [])
            seen.add(label)
        elif current is not None and len(current) < MAX_LINES:
            current.append(line)
    return {number: "\n".join(lines) for number, lines in found.items()}


# Formulas fall apart in the PDF text layer. The wording comes from guides where they survived.
REPAIRS = [
    (r"(?:Egzamin maturalny z matematyki|Łącznie za zadanie).*$", ""),
    (
        r"(wzor(?:ów|y) skróconego mnożenia)(?: na)? [^a-z\[]*2 (?:2 )?a b.*$",
        r"\1 na (a ± b)² oraz a² – b²",
    ),
    (r"(?<=mnożenia na) oraz$", " (a ± b)² oraz a² – b²"),
    (r"(wzor(?:ów|y) skróconego mnożenia)(?: na)? [^a-z\[]*3 .*$", r"\1 na (a ± b)³ oraz a³ ± b³"),
    (r"(rozwiązywaniu równań typu)(?: \( ?\).*)?$", r"\1 x(x + 1)(x – 7) = 0"),
    (
        r"(między funkcjami trygonometrycznymi:) (?=[2α]|sin2α).*$",
        r"\1 sin² α + cos² α = 1, tg α = sin α / cos α oraz sin(90° – α) = cos α",
    ),
    (r"(równaniem okręgu) +2 2 2 x a y b r", r"\1 (x – a)² + (y – b)² = r²"),
    (r"typu 1 n , 2 1 n", "typu 1/n, 1/n²"),
    (r"1/n2", "1/n²"),
    (r", np(?:\. 1 2 3.*)?$|, w tym np\. przekształca.*$", ""),
    (r"(równań i nierówności typu): b a x.*$", r"\1: |x – a| = b, |x – a| > b, |x – a| < b"),
    (r"V\(x\) W\(x\) = 0", "V(x)/W(x) = 0"),
    (r"= 1 2 ,", "= 1/2,"),
    (r"P= 1 2 ⋅a⋅b⋅sin γ", "P = 1/2 · a · b · sin γ"),
    (r"tg α= sin ?α cos ?α", "tg α = sin α / cos α"),
    (r"po wierzchni", "powierzchni"),
    (r"bez względnej", "bezwzględnej"),
    (r"powtórzenia mi", "powtórzeniami"),
    (r"(sin|cos)2 ?α", r"\1² α"),
    (r"(\)|\b[abr])2\b", r"\1²"),
    (r"(\)|\b[abr])3\b", r"\1³"),
    (r"(?<=[\w)²³])= ", " = "),
]


def tidy(text: str) -> str:
    text = "".join(
        c for c in unicodedata.normalize("NFKC", text) if unicodedata.category(c) != "Co"
    )
    text = re.sub(r"\s+", " ", text).strip()
    for pattern, replacement in REPAIRS:
        text = re.sub(pattern, replacement, text)
    return re.sub(r"\s+", " ", text).strip(" ;,.")


def stage(code: str) -> str | None:
    """None stands for the extended level, as in `extract.Requirement`."""
    if "R" in code:
        return None
    lower = all(part.strip().startswith(("G", "SP")) for part in code.split(","))
    return "G" if lower else "P"


def requirement(code: str, text: str) -> Requirement:
    code = re.sub(r"\s+", "", code).rstrip(").").replace(",", ", ")
    return Requirement(code, stage(code), tidy(text))


def parse(block: str) -> list[Requirement]:
    old = [
        requirement(re.sub(r"[;i]", ",", m["codes"]), m["text"]) for m in OLD.finditer(block)
    ] or [requirement(m["code"], m["text"]) for m in UNCODED.finditer(block)]
    if old:
        return old
    start = re.search(r"Zdający:?", block)
    if not start:
        return []
    body = block[start.end() :]
    if end := END.search(body):
        body = body[: end.start()]
    items = list(ITEM.finditer(body))
    ends = [*(m.start() for m in items[1:]), len(body)][: len(items)]
    return [requirement(m["code"], body[m.end() : e]) for m, e in zip(items, ends, strict=True)]


def extract_requirements(pages: list[str]) -> dict[str, list[Requirement]]:
    return {number: parse(block) for number, block in blocks(pages).items()}
