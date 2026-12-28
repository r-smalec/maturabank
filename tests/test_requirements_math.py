from maturabank.requirements_math import extract_requirements


def found(text):
    return [(r.code, r.stage, r.text) for r in extract_requirements([text])["1"]]


def test_entries_until_2020():
    text = """Zadanie 1. (0–2)
IV. Użycie strategii.
8. Geometria. Zdający oblicza odległość
dwóch punktów (8.6, G10.7). Zdający oblicza odległość punktu od prostej (R8.4).
Rozwiązanie
"""
    assert found(text) == [
        ("8.6, G10.7", "P", "oblicza odległość dwóch punktów"),
        ("R8.4", None, "oblicza odległość punktu od prostej"),
    ]


def test_entries_since_2021():
    text = """Zadanie 1. (0–2)
III. Modelowanie.
Zdający:
R3.1) stosuje wzory Viète’a;
XIII.R5) stosuje pochodną;
G10.6) oblicza pole koła […].
Zasady oceniania
1.1) to nie jest wymaganie
"""
    assert found(text) == [
        ("R3.1", None, "stosuje wzory Viète’a"),
        ("XIII.R5", None, "stosuje pochodną"),
        ("G10.6", "G", "oblicza pole koła [...]"),
    ]


def test_task_without_requirements():
    assert found("Zadanie 1. (0–2)\nZasady oceniania\n2 pkt – odpowiedź poprawna\n") == []
