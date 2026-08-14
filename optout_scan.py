#!/usr/bin/env python3
"""Find which data brokers actually have you, by reading your own mailbox.

Most opt-out guides hand you a list of two hundred brokers and wish you luck.
That list is the same for everyone, so most of it is wasted effort and the few
entries that matter for you are buried in it. Your mailbox already knows which
ones have your address, because they have been writing to it.

This reads Apple Mail's local index, matches senders against a registry of
brokers with working opt-out routes, and prints a worklist ordered by evidence:
who has demonstrably got you, when they last wrote, and the URL that removes
you.

READ ONLY. The index is opened with SQLite's read-only URI and nothing is ever
written to it. Nothing leaves the machine: there is no network call in this
file. Your address is never printed in full unless you pass --show-addresses.

Usage:
    python3 optout_scan.py                  # the worklist
    python3 optout_scan.py --days 730       # only senders seen in 2 years
    python3 optout_scan.py --all            # include the baseline actions
    python3 optout_scan.py --json           # machine-readable
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from registry import BASELINE, BROKERS  # noqa: E402

#: Apple Mail keeps one SQLite index per major version. Newest wins.
MAIL_ROOT = Path.home() / "Library" / "Mail"


def find_index() -> Path | None:
    """The newest Envelope Index under ~/Library/Mail, or None."""
    if not MAIL_ROOT.is_dir():
        return None
    candidates = sorted(MAIL_ROOT.glob("V*/MailData/Envelope Index"))
    return candidates[-1] if candidates else None


def senders(index: Path, days: int | None) -> list[tuple[str, int, str]]:
    """(address, message_count, last_seen_iso) for every sender in the index.

    Reading Mail's index needs Full Disk Access on macOS. Without it the open
    fails with "unable to open database file", which is a permissions problem
    wearing the costume of a missing file, so it is named explicitly below.
    """
    uri = f"file:{index}?mode=ro"
    try:
        con = sqlite3.connect(uri, uri=True)
    except sqlite3.OperationalError as e:
        raise SystemExit(
            f"cannot open the Mail index ({e}).\n"
            "On macOS this is almost always Full Disk Access rather than a "
            "missing file. Grant it to your terminal in System Settings > "
            "Privacy & Security > Full Disk Access, then run this again."
        ) from e
    where = ""
    if days:
        where = f"where m.date_sent > strftime('%s','now','-{int(days)} days')"
    sql = f"""
        select a.address,
               count(*) as n,
               date(max(m.date_sent), 'unixepoch') as last_seen
        from messages m
        join addresses a on a.ROWID = m.sender
        {where}
        group by a.address
    """
    try:
        return [(r[0] or "", r[1], r[2] or "") for r in con.execute(sql)]
    finally:
        con.close()


def mask(address: str) -> str:
    """Keep the domain, hide the mailbox. The domain is the identifying part
    for this purpose, and the local part is the reader's own address."""
    local, _, domain = address.partition("@")
    keep = local[:2] if len(local) > 2 else local
    return f"{keep}{'*' * max(0, len(local) - len(keep))}@{domain}"


def scan(rows, brokers=BROKERS) -> list[dict]:
    """Brokers with evidence in the mailbox, most recently active first."""
    found = []
    for b in brokers:
        pat = re.compile(b["match"], re.I)
        hits = [(a, n, last) for a, n, last in rows if pat.search(a)]
        if not hits:
            continue
        found.append({
            **{k: v for k, v in b.items() if k != "match"},
            "messages": sum(h[1] for h in hits),
            "last_seen": max(h[2] for h in hits),
            "senders": sorted({h[0] for h in hits}),
        })
    found.sort(key=lambda f: (f["last_seen"], f["messages"]), reverse=True)
    return found


_EFFORT_NOTE = {
    "instant": "web form, about a minute",
    "email":   "you must send mail and wait",
    "id":      "demands a photo ID; that is its own privacy decision",
    "account": "you must log in, or make an account to leave",
}


def report(found: list[dict], show_addresses: bool, include_baseline: bool):
    if not found:
        print("No broker in the registry has written to this mailbox.")
        print("That is good news about these brokers and says nothing about "
              "the ones that never mail you.\n")
    else:
        print(f"{len(found)} broker(s) have written to this mailbox.\n")
        by_kind: dict[str, list[dict]] = {}
        for f in found:
            by_kind.setdefault(f["kind"], []).append(f)
        for kind, items in by_kind.items():
            print(f"── {kind} " + "─" * (58 - len(kind)))
            for f in items:
                print(f"\n  {f['name']}  ({f['messages']} message(s), "
                      f"last {f['last_seen']})")
                for s in f["senders"]:
                    print(f"      {s if show_addresses else mask(s)}")
                print(f"      opt out: {f['optout']}")
                print(f"      effort : {_EFFORT_NOTE.get(f['effort'], f['effort'])}")
                if f.get("note"):
                    print(f"      note   : {f['note']}")
            print()

    if include_baseline:
        print("── do these regardless " + "─" * 41 + "\n")
        for b in BASELINE:
            print(f"  {b['name']}\n      {b['url']}\n      {b['why']}\n")

    print("A sweep decays. Brokers relist from the same upstream sources, so "
          "expect to run this again in a few months.")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--days", type=int, default=None,
                    help="only senders seen in the last N days")
    ap.add_argument("--all", action="store_true",
                    help="also print the baseline actions everyone should take")
    ap.add_argument("--show-addresses", action="store_true",
                    help="print sender addresses unmasked")
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    ap.add_argument("--index", type=Path, default=None,
                    help="path to an Envelope Index (default: newest under "
                         "~/Library/Mail)")
    args = ap.parse_args(argv)

    index = args.index or find_index()
    if index is None or not index.exists():
        print("No Apple Mail index found under ~/Library/Mail.\n"
              "This tool reads Apple Mail. If you use a different client, the "
              "registry in registry.py is still the useful half.", file=sys.stderr)
        return 2

    rows = senders(index, args.days)
    found = scan(rows)

    if args.json:
        json.dump({"index": str(index), "senders_scanned": len(rows),
                   "found": found, "baseline": BASELINE},
                  sys.stdout, indent=2)
        print()
        return 0

    print(f"index   : {index}")
    print(f"scanned : {len(rows)} distinct senders"
          + (f" from the last {args.days} days" if args.days else "") + "\n")
    report(found, args.show_addresses, args.all)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
