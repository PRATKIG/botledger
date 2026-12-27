"""Read access logs in the combined format used by nginx and Apache."""

from __future__ import annotations

import gzip
import re
import sys
from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

LINE = re.compile(
    r'^(?P<ip>\S+) \S+ \S+ \[(?P<time>[^\]]+)\] "(?P<request>(?:[^"\\]|\\.)*)" '
    r'(?P<status>\d{3}) (?P<size>\d+|-)(?: "(?P<referer>(?:[^"\\]|\\.)*)" "(?P<agent>(?:[^"\\]|\\.)*)")?'
)


@dataclass
class Hit:
    ip: str
    time: datetime
    path: str
    status: int
    size: int
    agent: str


def parse_line(line: str) -> Hit | None:
    match = LINE.match(line)
    if not match:
        return None
    try:
        when = datetime.strptime(match["time"], "%d/%b/%Y:%H:%M:%S %z")
    except ValueError:
        return None
    request = match["request"].split(" ")
    path = request[1].split("?", 1)[0] if len(request) >= 2 else ""
    size = 0 if match["size"] == "-" else int(match["size"])
    return Hit(match["ip"], when, path, int(match["status"]), size, match["agent"] or "")


def read_lines(sources: Iterable[str]) -> Iterator[str]:
    """Stream lines from files, .gz files or "-" for standard input. Nothing is loaded whole."""
    for source in sources:
        if source == "-":
            yield from sys.stdin
            continue
        opener = gzip.open if source.endswith(".gz") else open
        with opener(Path(source), "rt", encoding="utf-8", errors="replace") as file:
            yield from file
