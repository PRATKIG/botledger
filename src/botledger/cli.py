from __future__ import annotations

import argparse
import json
import sys

from . import Ledger, __version__, tally
from .bots import PURPOSE, SEARCH, TRAINING, USER
from .logs import read_lines


def size(count: float) -> str:
    for unit in ("B", "KB", "MB"):
        if count < 1024:
            return f"{count:.0f} {unit}"
        count /= 1024
    return f"{count:.1f} GB"


def render(ledger: Ledger, top: int) -> str:
    lines = [f"{ledger.lines:,} requests, {ledger.bot_hits:,} from AI crawlers"]
    if ledger.unreadable:
        lines.append(f"{ledger.unreadable:,} lines were not in combined log format and were skipped")
    for purpose in (SEARCH, USER, TRAINING):
        entries = [e for e in ledger.ranked() if e.bot.purpose == purpose]
        if not entries:
            continue
        lines += ["", f"{purpose.capitalize()}: {PURPOSE[purpose]}"]
        for e in entries:
            robots = "read robots.txt" if e.read_robots else ""
            lines.append(f"  {e.bot.token:<20}{e.hits:>6} hits {len(e.pages):>5} pages {e.errors:>4} errors "
                         f"{size(e.bytes):>8}  {e.last:%d %b}  {robots}".rstrip())
    if pages := ledger.pages(SEARCH).most_common(top):
        lines += ["", "Pages AI search reads most"]
        lines += [f"  {count:>5}  {path}" for path, count in pages]
    if ledger.problems:
        lines += ["", "Errors served to AI crawlers"]
        lines += [f"  {n:>5}  {status}  {path}" for (status, path), n in ledger.problems.most_common(top)]
    return "\n".join(lines)


def as_json(ledger: Ledger) -> str:
    return json.dumps({
        "requests": ledger.lines,
        "unreadable": ledger.unreadable,
        "bots": [{
            "bot": e.bot.token, "company": e.bot.company, "purpose": e.bot.purpose, "hits": e.hits,
            "errors": e.errors, "bytes": e.bytes, "ips": len(e.ips), "read_robots": e.read_robots,
            "first": e.first.isoformat(), "last": e.last.isoformat(), "pages": dict(e.pages.most_common()),
        } for e in ledger.ranked()],
        "problems": [{"status": s, "path": p, "hits": n} for (s, p), n in ledger.problems.most_common()],
    }, indent=2)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="botledger", description="See which AI crawlers read your site.")
    parser.add_argument("logs", nargs="+", help="access logs, .gz files, or - for standard input")
    parser.add_argument("--top", type=int, default=10, help="rows per list (default 10)")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--version", action="version", version=__version__)
    args = parser.parse_args(argv)
    try:
        ledger = tally(read_lines(args.logs))
    except OSError as error:
        print(f"botledger: {error}", file=sys.stderr)
        return 1
    if ledger.lines and ledger.unreadable == ledger.lines:
        print("botledger: no line matched the combined log format", file=sys.stderr)
        return 1
    print(as_json(ledger) if args.json else render(ledger, args.top))
    return 0
