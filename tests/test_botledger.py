import contextlib
import gzip
import io
import tempfile
import unittest
from pathlib import Path

from botledger import BOTS, identify, parse_line, tally
from botledger.cli import main
from botledger.logs import read_lines

EXAMPLE = Path(__file__).parent.parent / "examples" / "access.log"


def line(agent="GPTBot/1.2", path="/a", status=200, size="100", day=1):
    return f'192.0.2.1 - - [{day:02}/Dec/2026:10:00:00 +0000] "GET {path} HTTP/1.1" {status} {size} "-" "{agent}"'


class Parsing(unittest.TestCase):
    def test_fields(self):
        hit = parse_line(line(path="/a?utm=1", size="-"))
        self.assertEqual((hit.path, hit.status, hit.size, hit.time.day), ("/a", 200, 0, 1))

    def test_escaped_quotes_in_the_agent(self):
        self.assertEqual(parse_line(line(agent='x \\"y\\" GPTBot')).agent, 'x \\"y\\" GPTBot')

    def test_common_format_has_no_agent(self):
        self.assertEqual(parse_line(line().rsplit(' "-"', 1)[0]).agent, "")

    def test_garbage(self):
        self.assertIsNone(parse_line("not a log line"))
        self.assertIsNone(parse_line(line().replace("Dec", "Foo")))

    def test_broken_request_line(self):
        self.assertEqual(parse_line(line().replace("GET /a HTTP/1.1", "\\x16\\x03")).path, "")


class Identifying(unittest.TestCase):
    def test_purpose_is_split_within_one_company(self):
        self.assertEqual(identify("OAI-SearchBot/1.0").purpose, "search")
        self.assertEqual(identify("GPTBot/1.2").purpose, "training")
        self.assertEqual(identify("ChatGPT-User/1.0").purpose, "user")

    def test_people_are_not_bots(self):
        self.assertIsNone(identify("Mozilla/5.0 Safari/605.1.15"))

    def test_every_token_identifies_itself(self):
        for bot in BOTS:
            self.assertEqual(identify(f"Mozilla/5.0 (compatible; {bot.token}/1.0)"), bot)


class Tallying(unittest.TestCase):
    def test_counts(self):
        ledger = tally([line(day=3), line(day=1), line(path="/gone", status=404), line(path="/robots.txt"), "bad", ""])
        entry = ledger.entries["GPTBot"]
        self.assertEqual((ledger.lines, ledger.unreadable), (5, 1))
        self.assertEqual((entry.hits, entry.errors, dict(entry.pages)), (4, 1, {"/a": 2}))
        self.assertEqual((entry.first.day, entry.last.day, entry.read_robots), (1, 3, True))
        self.assertEqual(ledger.problems, {(404, "/gone"): 1})

    def test_pages_by_purpose(self):
        ledger = tally([line(), line(agent="PerplexityBot", path="/b")])
        self.assertEqual(dict(ledger.pages("search")), {"/b": 1})

    def test_gzip_matches_plain(self):
        with tempfile.TemporaryDirectory() as folder:
            packed = Path(folder) / "access.log.gz"
            packed.write_bytes(gzip.compress(EXAMPLE.read_bytes()))
            self.assertEqual(tally(read_lines([str(packed)])), tally(read_lines([str(EXAMPLE)])))

    def test_wrong_format_fails_loudly(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "x.log"
            path.write_text('{"json": "log"}\n')
            with contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(main([str(path)]), 1)


if __name__ == "__main__":
    unittest.main()
