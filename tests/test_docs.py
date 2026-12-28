from maturabank.site import summary
from maturabank.store import ROOT, load_all


def test_readme_statistics_are_current():
    stats = summary(load_all())
    readme = (ROOT / "README.md").read_text("utf-8")
    assert f"| Zadania | {stats['tasks']} |" in readme
    assert f"| Arkusze | {stats['exams']} (" in readme
    assert f"| Lata | {stats['year_from']}–{stats['year_to']} |" in readme
    assert f"dokumentach | {stats['cross_checked']} |" in readme
    assert f"człowieka | {stats['human_verified']} |" in readme
