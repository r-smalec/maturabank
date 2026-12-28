import pytest

from maturabank.extract_legacy import extract_guide, extract_paper
from maturabank.pipeline import on_cover

PAPER = ["Zadanie 1. (1 pkt)\n16. Mars (4 pkt)\n16.1. (2 pkt)\n", "Zadanie 16.2 (2 pkt)\n16.1\n"]


def test_paper_keeps_the_smallest_units():
    tasks = [(t.number, t.points, t.page) for t in extract_paper(PAPER)]
    assert tasks == [("1", 1, 1), ("16.1", 2, 1), ("16.2", 2, 2)]


def test_parts_must_add_up():
    with pytest.raises(ValueError, match="do not add up"):
        extract_paper(["Zadanie 1. Balon (10 pkt)\n1.1 (2 pkt)\n"])


def test_guide_with_points_in_the_heading_or_below():
    guide = extract_guide(
        ["1.1. (0–2)\n1 p. – opis\n", "Zadanie 1.2. \nOpis\n0–3\n"], ["1.1", "1.2"]
    )
    assert [(g.page, g.points) for g in guide.values()] == [(1, 2), (2, 3)]


def test_task_missing_from_the_guide_is_not_invented():
    assert list(extract_guide(["Zadanie 2. \n0–1\nZadanie 4. \n0–1\n"], ["2", "3", "4"])) == [
        "2",
        "4",
    ]


def test_guide_table_gives_pages_but_no_points():
    guide = extract_guide(["Nr zad.\n11\n12\n", "10\n13\n"], ["11", "12", "13"])
    assert [(g.page, g.points) for g in guide.values()] == [(1, None), (1, None), (2, None)]


def test_paper_code_split_by_a_broken_text_layer():
    assert on_cover("MFA-P1_1P-142", "MFA-P1_1P\n014\nP-142")
    assert not on_cover("MFA-P1_1P-142", "MFA-P1_1P-132")
    assert on_cover("MMA-P1_1P-142", "MA-P1_1P-1\ny:\n42")
    assert not on_cover("MMA-P1_1P-142", "MA-R1_1P-1\ny:\n42")


def test_points_of_lettered_parts_add_up():
    guide = ["Zadanie 1.\na)\n0–2\nb)\n0–1\nZadanie 2.\n0–3\n"]
    assert [e.points for e in extract_guide(guide, ["1", "2"]).values()] == [3, 3]


def test_points_from_a_table_header_cover_the_whole_table():
    guide = ["Zadanie 1.\nodpowiedź\n(1 p.)\nC\nZadanie 2.\nB\nZadanie 26. (0–2)\nZadanie 27.\n"]
    entries = extract_guide(guide, ["1", "2", "26", "27"])
    assert [e.points for e in entries.values()] == [1, 1, 2, None]


def test_table_with_numbered_steps():
    guide = ["Nr\n1.1\n2\n1.2\n2.1\n", "2.2\n"]
    assert [e.page for e in extract_guide(guide, ["1", "2"]).values()] == [1, 1]


def test_table_with_dotted_numbers_ignores_points():
    page = "1.\n- za odp. C\n1\n2\n2. - za podanie symbolu\n1\n"
    found = extract_guide([page, "3.\n1\n"], ["1", "2", "3"])
    assert {n: (e.page, e.points) for n, e in found.items()} == {
        "1": (1, None),
        "2": (1, None),
        "3": (2, None),
    }


def test_heading_cut_off_in_the_text_layer():
    assert extract_guide(["ie 12. (0–2)\nanie 19. (0–1)\n"], ["12", "19"])["12"].points == 2
