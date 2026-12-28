"""Polite download of official PDFs. robots.txt is always honoured."""

from __future__ import annotations

import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from pathlib import Path
from urllib.parse import urlsplit
from urllib.robotparser import RobotFileParser

USER_AGENT = "MaturaBank/0.1"
WORKERS = 3


@lru_cache
def _robots(origin: str) -> RobotFileParser:
    parser = RobotFileParser(f"{origin}/robots.txt")
    parser.read()
    return parser


def allowed(url: str) -> bool:
    parts = urlsplit(url)
    return _robots(f"{parts.scheme}://{parts.netloc}").can_fetch(USER_AGENT, url)


def _download(job: tuple[str, Path]) -> None:
    url, target = job
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=60) as response:
        body = response.read()
    if not body.startswith(b"%PDF"):
        raise ValueError(f"not a PDF: {url}")
    target.parent.mkdir(parents=True, exist_ok=True)
    partial = target.with_suffix(".part")
    partial.write_bytes(body)
    partial.replace(target)
    time.sleep(0.5)


def fetch(jobs: list[tuple[str, Path]]) -> int:
    """Download missing files and return how many were fetched."""
    missing = [(url, path) for url, path in jobs if not path.exists()]
    for url, _ in missing:
        if not allowed(url):
            raise PermissionError(f"robots.txt forbids fetching {url}; download it by hand")
    with ThreadPoolExecutor(WORKERS) as pool:
        list(pool.map(_download, missing))
    return len(missing)
