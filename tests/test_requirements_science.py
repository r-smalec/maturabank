"""Layouts of chemistry and biology scoring guides (texts shortened)."""

from maturabank.requirements_science import extract_guide

BIOLOGY = """Zadanie 1. (0–2)
1.1. (0–1)
Wymagania ogólne
Wymagania szczegółowe
V. Rozumowanie i argumentacja.
Zdający objaśnia informacje […].
III. Metabolizm.
3. Oddychanie wewnątrzkomórkowe. Zdający:
3) opisuje przebieg
[…] dekarboksylacji.
GIMNAZJUM
III. Systematyka. Uczeń:
9) wymienia cechy ssaków.
Schemat punktowania
1 p. – za poprawną odpowiedź.
1.2. (0–1)
Rozwiązanie
A.
"""

CHEMISTRY = """Zadanie 8.
Wymagania ogólne
II. Rozumowanie
i zastosowanie nabytej
wiedzy.
IV etap edukacyjny – poziom podstawowy
8. Niemetale. Zdający:
8.12) opisuje właściwości kwasów.
Zadanie 8.1. (0–1)
Schemat punktowania
1 p. – za wybór.
Zadanie 8.2. (0–2)
Zasady oceniania
2 pkt – za zapis.
"""


def test_parts_headed_by_the_number_alone():
    tasks = extract_guide([BIOLOGY])
    assert list(tasks) == ["1.1", "1.2"]
    assert [(r.code, r.stage, r.text) for r in tasks["1.1"].requirements] == [
        ("III.3.3", None, "Metabolizm, Oddychanie wewnątrzkomórkowe: opisuje przebieg [...] "
         "dekarboksylacji"),
        ("III.9", "G", "Systematyka: wymienia cechy ssaków"),
    ]  # fmt: skip


def test_requirements_of_the_whole_task_go_to_its_parts():
    tasks = extract_guide(["", CHEMISTRY])
    assert {n: (t.points, t.page) for n, t in tasks.items()} == {"8.1": (1, 2), "8.2": (2, 2)}
    for task in tasks.values():
        assert [(r.code, r.stage, r.text) for r in task.requirements] == [
            ("8.12", "P", "Niemetale: opisuje właściwości kwasów")
        ]
