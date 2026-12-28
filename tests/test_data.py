"""Checks of the real data in data/."""

import json

import pytest

from maturabank.classify import classify, match_all, match_requirement
from maturabank.extract import Requirement
from maturabank.models import Exam, Taxonomy
from maturabank.store import DATA, ROOT, load_subject


@pytest.fixture(scope="module")
def physics():
    return load_subject("physics")


@pytest.fixture(scope="module", params=["biology", "chemistry", "mathematics", "physics"])
def subject(request):
    return load_subject(request.param)


def test_every_requirement_is_recognised(subject):
    unknown = {
        r.text
        for _, t in subject.tasks()
        for r in t.official.requirements
        if match_requirement(r.text, subject.taxonomy) is None
    }
    assert not unknown


def test_requirement_texts_are_clean(subject):
    for _, task in subject.tasks():
        for r in task.official.requirements:
            assert 8 < len(r.text) < 450, (task.id, r.text)
            assert "Strona" not in r.text and "Rozporządzenie" not in r.text, task.id


def test_stored_topics_match_the_rules(subject):
    for exam in subject.exams:
        if exam.formula == "2005":
            assert {t.community.basis for t in exam.tasks} <= {"content", "manual"}, exam.id
            continue
        rules = classify(
            {
                t.official.number: [
                    Requirement(r.code, None, r.text) for r in t.official.requirements
                ]
                for t in exam.tasks
            },
            subject.taxonomy,
        )
        for task in exam.tasks:
            if task.community.basis == "content":
                assert not task.official.requirements, task.id
            elif task.community.basis != "manual":
                assert (task.community.topics, task.community.basis) == rules[task.official.number]


def test_unconfirmed_points_are_explained(subject):
    """Either a note says what is wrong, or no points could be read from the whole document."""
    for exam, task in subject.tasks():
        whole_exam = all(t.verification == "extracted" for t in exam.tasks)
        unconfirmed = task.verification == "extracted"
        assert unconfirmed == (whole_exam or bool(task.community.note)), task.id


def test_solutions_never_confirm_points(subject):
    for exam, task in subject.tasks():
        if exam.answers.kind == "solutions":
            assert task.verification != "cross_checked", task.id


@pytest.mark.parametrize(
    ("text", "topic"),
    [
        ("stosuje pierwszą zasadę termodynamiki", "laws-of-thermodynamics"),
        ("interpretuje II prawo Keplera jako konsekwencję zachowania momentu pędu", "orbits"),
        ("opisuje rozchodzenie się fal elektromagnetycznych", "wave-optics"),
        ("szacuje wartość spodziewanego wyniku obliczeń", ""),
        ("zupełnie nieznane wymaganie", None),
    ],
)
def test_classification_pitfalls(physics, text, topic):
    assert match_requirement(text, physics.taxonomy) == topic


@pytest.mark.parametrize(
    ("code", "text", "topics"),
    [
        ("10.2", "oblicza prawdopodobieństwa w prostych sytuacjach", ["classical-probability"]),
        ("7.3", "rozpoznaje trójkąty podobne i wykorzystuje cechy podobieństwa", ["triangles"]),
        ("10.1", "oblicza średnią ważoną, interpretuje te parametry", ["statistics"]),
        (
            "8.5, 8.4",
            "wyznacza współrzędne środka odcinka oraz współrzędne punktu przecięcia dwóch prostych",
            ["segments", "lines"],
        ),
    ],
)
def test_mathematics_classification(code, text, topics):
    taxonomy = load_subject("mathematics").taxonomy
    assert match_all(Requirement(code, None, text), taxonomy) == topics


def test_wrong_total_is_rejected():
    raw = json.loads(next((DATA / "physics/exams").glob("*.json")).read_text("utf-8"))
    raw["tasks"].pop()
    with pytest.raises(ValueError, match="points add up"):
        Exam.model_validate(raw)


@pytest.mark.parametrize("model", [Exam, Taxonomy])
def test_published_schema_is_current(model):
    path = ROOT / "schemas" / f"{model.__name__.lower()}.schema.json"
    assert json.loads(path.read_text("utf-8")) == model.model_json_schema()
