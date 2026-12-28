from maturabank.extract import clean, extract_tasks

GUIDE = """Zadanie 1.1. (0–2)
Wymagania ogólne
Wymagania szczegółowe
IV. Budowa prostych modeli
Zdający:
II.13) stosuje zasady dynamiki do opisu
zachowania się ciał.
12.6 (G). opisuje coś […].
Zasady oceniania
2.5 pkt – to nie jest wymaganie
Zadanie 2. (0−1)
"""


def test_tasks_points_and_requirements():
    first, second = extract_tasks([GUIDE])
    assert (first.number, first.points, first.page) == ("1.1", 2, 1)
    assert [(r.code, r.stage, r.text) for r in first.requirements] == [
        ("II.13", None, "stosuje zasady dynamiki do opisu zachowania się ciał."),
        ("12.6", "G", "opisuje coś […]."),
    ]
    assert (second.number, second.points) == ("2", 1)  # U+2212 minus sign


def test_lettered_parts_are_merged_and_running_headers_ignored():
    pages = ["Zadanie 11.1a. (0–3)\n", "Zadanie 11.1a. (0–3)\nZadanie 11.1b. (0–2)\n"]
    (task,) = extract_tasks(pages)
    assert (task.number, task.points) == ("11.1", 5)


def test_clean_drops_page_furniture():
    text = "(P) Zdający opisuje ruch 1 Rozporządzenie Ministra Edukacji"
    assert clean(text) == "opisuje ruch"
