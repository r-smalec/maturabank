import json
import re
from html.parser import HTMLParser
from pathlib import Path

import pytest

import maturabank
from maturabank.site import Config, build, plural
from maturabank.store import load_subject

BASE = "/maturabank"
ROOT_FILES = {p.name for p in (Path(maturabank.__file__).parent / "root").iterdir()}
SITE = f"https://example.github.io{BASE}"


class Page(HTMLParser):
    def __init__(self, text: str) -> None:
        super().__init__()
        self.links: list[str] = []
        self.h1 = 0
        self.robots = self.canonical = self.description = ""
        self.feed(text)
        self.title = re.search("<title>(.*?)</title>", text)[1]

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.h1 += tag == "h1"
        if tag in ("a", "link", "script") and (target := a.get("href") or a.get("src")):
            self.links.append(target)
        if a.get("rel") == "canonical":
            self.canonical = a["href"]
        if a.get("name") == "robots":
            self.robots = a["content"]
        if a.get("name") == "description":
            self.description = a["content"]


@pytest.fixture(scope="module")
def site(tmp_path_factory):
    out = tmp_path_factory.mktemp("site")
    build([load_subject("physics")], out, Config(SITE, "https://github.com/example/maturabank"))
    pages = {p: Page(p.read_text("utf-8")) for p in out.rglob("*.html") if p.name not in ROOT_FILES}
    return out, pages


def test_internal_links_resolve(site):
    out, pages = site
    targets = {link for p in pages.values() for link in p.links if link.startswith("/")}
    assert targets
    for link in targets:
        assert link.startswith(BASE + "/"), link
        path: Path = out / link.removeprefix(BASE).split("?")[0].strip("/")
        assert (path / "index.html").exists() or path.is_file(), link


def test_seo_basics(site):
    _, pages = site
    for path, page in pages.items():
        assert page.h1 == 1, path
        assert page.canonical.startswith(SITE), path
        assert 0 < len(page.description) <= 200, path
    assert len({p.title for p in pages.values()}) == len(pages)
    assert len({p.canonical for p in pages.values()}) == len(pages)


def test_sitemap_lists_exactly_the_indexable_pages(site):
    out, pages = site
    listed = set(re.findall("<loc>(.*?)</loc>", (out / "sitemap.xml").read_text("utf-8")))
    assert listed == {p.canonical for p in pages.values() if not p.robots}


def test_structured_data_is_valid_json(site):
    _, pages = site
    for path in pages:
        for block in re.findall(r'ld\+json">(.*?)</script>', path.read_text("utf-8")):
            assert json.loads(block)["@context"] == "https://schema.org"


def test_api_matches_pages(site):
    out, _ = site
    api = json.loads((out / "api/v1/tasks.json").read_text("utf-8"))
    assert api["stats"]["tasks"] == len(api["tasks"])
    for task in api["tasks"]:
        assert (out / "zadania" / task["id"] / "index.html").exists()


def test_root_files_are_published_verbatim(site):
    out, _ = site
    source = Path(maturabank.__file__).parent / "root"
    for name in ROOT_FILES:
        assert (out / name).read_bytes() == (source / name).read_bytes()


def test_home_page_has_search_console_tag(site):
    out, _ = site
    head = (out / "index.html").read_text("utf-8").split("</head>")[0]
    assert 'name="google-site-verification"' in head


def test_refuses_to_wipe_a_foreign_directory(tmp_path):
    (tmp_path / "notes.txt").write_text("x")
    with pytest.raises(ValueError, match="not generated"):
        build([load_subject("physics")], tmp_path, Config(SITE, None))


def test_polish_plurals():
    forms = ("zadanie", "zadania", "zadań")
    assert [plural(n, *forms) for n in (1, 3, 5, 12, 22)] == [
        "1 zadanie",
        "3 zadania",
        "5 zadań",
        "12 zadań",
        "22 zadania",
    ]
