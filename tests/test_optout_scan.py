"""Tests for optout-scan. Fully offline, no mailbox required.

The scan builds a throwaway SQLite database in Apple Mail's shape rather than
reading a real one, so the suite runs anywhere and proves the query works
without needing Full Disk Access or a mailbox.
"""

from __future__ import annotations

import os
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import optout_scan  # noqa: E402
from registry import BASELINE, BROKERS  # noqa: E402


def make_index(rows) -> Path:
    """A minimal Envelope Index: messages joined to addresses, as Mail has it."""
    d = Path(tempfile.mkdtemp())
    p = d / "Envelope Index"
    con = sqlite3.connect(p)
    con.executescript("""
        create table addresses (ROWID integer primary key, address text);
        create table messages (ROWID integer primary key, sender integer,
                               date_sent integer);
    """)
    for i, (addr, when) in enumerate(rows, 1):
        con.execute("insert into addresses values (?,?)", (i, addr))
        con.execute("insert into messages values (?,?,?)", (i, i, when))
    con.commit()
    con.close()
    return p


class RegistryIsUsable(unittest.TestCase):
    """An entry you cannot act on is worse than no entry: it reads as progress."""

    def test_every_broker_has_a_working_shape(self):
        for b in BROKERS:
            with self.subTest(broker=b.get("name")):
                for field in ("name", "match", "kind", "optout", "effort"):
                    self.assertTrue(b.get(field), f"{field} missing")
                self.assertTrue(b["optout"].startswith("https://"),
                                "opt-out route must be an https URL")
                self.assertIn(b["effort"],
                              {"instant", "email", "id", "account"})

    def test_every_baseline_action_has_a_reason(self):
        for b in BASELINE:
            with self.subTest(action=b.get("name")):
                self.assertTrue(b["url"].startswith("https://"))
                self.assertGreater(len(b["why"]), 40,
                                   "a bare link is not advice")

    def test_broker_names_are_unique(self):
        names = [b["name"] for b in BROKERS]
        self.assertEqual(len(names), len(set(names)))

    def test_patterns_are_domain_shaped_not_word_shaped(self):
        """`dice` matches `prejudice`. A scan that cries wolf stops being run."""
        for b in BROKERS:
            with self.subTest(broker=b["name"]):
                self.assertIn(".", b["match"],
                              "match should pin a domain, not a bare word")


class ScanFindsWhatIsThere(unittest.TestCase):
    def rows(self, *pairs):
        return [(a, n, last) for a, n, last in pairs]

    def test_a_known_broker_is_found(self):
        found = optout_scan.scan(self.rows(("noreply@spokeo.com", 3, "2026-01-01")))
        self.assertEqual([f["name"] for f in found], ["Spokeo"])
        self.assertEqual(found[0]["messages"], 3)

    def test_an_unknown_sender_is_ignored(self):
        self.assertEqual(
            optout_scan.scan(self.rows(("a@example.com", 9, "2026-01-01"))), [])

    def test_results_are_ordered_by_recency(self):
        found = optout_scan.scan(self.rows(
            ("x@spokeo.com", 1, "2020-01-01"),
            ("y@lensa.com", 1, "2026-08-14"),
        ))
        self.assertEqual([f["name"] for f in found], ["Lensa", "Spokeo"])

    def test_several_senders_for_one_broker_collapse(self):
        found = optout_scan.scan(self.rows(
            ("a@peoplelooker.com", 2, "2024-01-01"),
            ("b@e.peoplelooker.com", 5, "2024-09-22"),
        ))
        self.assertEqual(len(found), 1)
        self.assertEqual(found[0]["messages"], 7)
        self.assertEqual(found[0]["last_seen"], "2024-09-22")
        self.assertEqual(len(found[0]["senders"]), 2)

    def test_the_match_pattern_is_not_carried_into_output(self):
        """The regex is an implementation detail; leaking it into JSON output
        invites people to treat it as an interface."""
        found = optout_scan.scan(self.rows(("x@spokeo.com", 1, "2026-01-01")))
        self.assertNotIn("match", found[0])

    def test_a_lookalike_domain_does_not_match(self):
        self.assertEqual(
            optout_scan.scan(self.rows(("hi@notspokeo.com.evil.example", 1,
                                        "2026-01-01"))),
            [])


class MaskingKeepsTheUsefulHalf(unittest.TestCase):
    def test_the_domain_survives_and_the_mailbox_does_not(self):
        self.assertEqual(optout_scan.mask("support@spokeo.com"), "su*****@spokeo.com")

    def test_a_short_local_part_is_not_padded_into_a_lie(self):
        self.assertEqual(optout_scan.mask("me@x.com"), "me@x.com")


class ReadingTheIndex(unittest.TestCase):
    def test_senders_are_grouped_and_counted(self):
        p = make_index([("a@spokeo.com", 1_700_000_000),
                        ("a@spokeo.com", 1_700_100_000),
                        ("b@example.com", 1_700_000_000)])
        rows = dict((a, n) for a, n, _ in optout_scan.senders(p, None))
        self.assertEqual(rows["a@spokeo.com"], 2)
        self.assertEqual(rows["b@example.com"], 1)

    def test_the_index_is_opened_read_only(self):
        """The whole promise of this tool is that it does not touch your mail."""
        p = make_index([("a@spokeo.com", 1_700_000_000)])
        before = os.stat(p).st_mtime_ns
        optout_scan.senders(p, None)
        self.assertEqual(os.stat(p).st_mtime_ns, before)


if __name__ == "__main__":
    unittest.main()
