"""Tally visits per bot, page and status."""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass, field
from datetime import datetime

from .bots import Bot, identify
from .logs import parse_line


@dataclass
class Entry:
    bot: Bot
    hits: int = 0
    bytes: int = 0
    errors: int = 0
    first: datetime | None = None
    last: datetime | None = None
    read_robots: bool = False
    pages: Counter = field(default_factory=Counter)
    ips: set[str] = field(default_factory=set)


@dataclass
class Ledger:
    lines: int = 0
    unreadable: int = 0
    entries: dict[str, Entry] = field(default_factory=dict)
    problems: Counter = field(default_factory=Counter)  # (status, path) -> hits

    @property
    def bot_hits(self) -> int:
        return sum(e.hits for e in self.entries.values())

    def add(self, line: str) -> None:
        if not line.strip():
            return
        self.lines += 1
        hit = parse_line(line)
        if hit is None:
            self.unreadable += 1
            return
        bot = identify(hit.agent)
        if bot is None:
            return
        entry = self.entries.setdefault(bot.token, Entry(bot))
        entry.hits += 1
        entry.bytes += hit.size
        entry.ips.add(hit.ip)
        entry.first = min(entry.first or hit.time, hit.time)
        entry.last = max(entry.last or hit.time, hit.time)
        if hit.path == "/robots.txt":
            entry.read_robots = True
        elif hit.status < 400:
            entry.pages[hit.path] += 1
        if hit.status >= 400 and hit.path != "/robots.txt":
            entry.errors += 1
            self.problems[hit.status, hit.path] += 1

    def ranked(self) -> list[Entry]:
        return sorted(self.entries.values(), key=lambda e: (-e.hits, e.bot.token))

    def pages(self, purpose: str | None = None) -> Counter:
        total: Counter = Counter()
        for entry in self.entries.values():
            if purpose in (None, entry.bot.purpose):
                total.update(entry.pages)
        return total


def tally(lines: Iterable[str]) -> Ledger:
    ledger = Ledger()
    for line in lines:
        ledger.add(line)
    return ledger
