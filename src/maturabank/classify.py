"""Topic classification derived from the wording of official requirements.

Codes are not used: their numbering changed between years within one formula.
"""

from __future__ import annotations

import re
from collections import Counter

from .extract import Requirement
from .models import Taxonomy


def match_requirement(text: str, taxonomy: Taxonomy) -> str | None:
    """Leaf topic for a requirement, "" for a transversal skill, None if unknown."""
    if any(re.search(p, text, re.I) for p in taxonomy.transversal_patterns):
        return ""
    for area in taxonomy.topics:
        for leaf in area.children:
            if any(re.search(p, text, re.I) for p in leaf.patterns):
                return leaf.id
    return None


def match_all(requirement: Requirement, taxonomy: Taxonomy) -> list[str]:
    """Topics of one entry. Older mathematics guides join several requirements in one sentence."""
    if "," not in requirement.code:
        topic = match_requirement(requirement.text, taxonomy)
        return [topic] if topic else []
    leaves = [leaf for area in taxonomy.topics for leaf in area.children]
    hits = {
        leaf.id: min(m.start() for p in leaf.patterns if (m := re.search(p, text, re.I)))
        for leaf in leaves
        if (text := requirement.text) and any(re.search(p, text, re.I) for p in leaf.patterns)
    }
    return sorted(hits, key=hits.__getitem__)


def rank(topics: list[str]) -> list[str]:
    """Most frequent first; ties keep the order used by the scoring guide."""
    return [topic for topic, _ in Counter(topics).most_common()]


def classify(
    tasks: dict[str, list[Requirement]], taxonomy: Taxonomy
) -> dict[str, tuple[list[str], str | None]]:
    """Map task number -> (topics, basis)."""
    direct = {
        number: rank([m for r in reqs for m in match_all(r, taxonomy)])
        for number, reqs in tasks.items()
    }
    result: dict[str, tuple[list[str], str | None]] = {}
    for number, topics in direct.items():
        if topics:
            result[number] = (topics, "requirements")
            continue
        # Only skills are listed: use the topic shared by the other parts of the same task.
        group = number.split(".")[0]
        siblings = [t for n, ts in direct.items() if n.split(".")[0] == group for t in ts]
        result[number] = (rank(siblings)[:1], "sibling_tasks") if siblings else ([], None)
    return result
