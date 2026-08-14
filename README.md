# optout-scan

[![tests](https://github.com/alikhxn5/optout-scan/actions/workflows/tests.yml/badge.svg)](https://github.com/alikhxn5/optout-scan/actions/workflows/tests.yml)

Find which data brokers actually have you, by reading your own mailbox.

Most opt-out guides hand you two hundred brokers and wish you luck. That list is
the same for everyone, so nearly all of the work is wasted and the few entries
that matter for you are buried in it. Your mailbox already knows which brokers
have your address, because they have been writing to it.

`optout-scan` reads Apple Mail's local index, matches senders against a registry
of brokers that have a working opt-out route, and prints a worklist ordered by
evidence: who demonstrably has you, when they last wrote, and the URL that
removes you.

```
$ python3 optout_scan.py --all
index   : /Users/you/Library/Mail/V10/MailData/Envelope Index
scanned : 2645 distinct senders

3 broker(s) have written to this mailbox.

── job-scraper ───────────────────────────────────────────────

  ExampleJobs  (2 message(s), last 2026-08-14)
      no*****@examplejobs.com
      opt out: https://examplejobs.com/privacy
      effort : you must log in, or make an account to leave
      note   : Creates profiles from applications made elsewhere. Delete the
               account, do not merely unsubscribe.
```

## It does not touch your mail, and nothing leaves the machine

The index is opened through SQLite's read-only URI and a test asserts the file's
mtime is unchanged after a scan. There is no network call anywhere in this
repository, so nothing is uploaded, checked against a service, or phoned home.
Sender addresses are masked to their domain unless you pass `--show-addresses`,
because the domain is the part that identifies the broker and the mailbox half
is yours.

On macOS, reading Apple Mail's index needs Full Disk Access. Without it SQLite
reports "unable to open database file", which is a permissions problem wearing
the costume of a missing one, so the error message says which it is.

## Use

```sh
git clone https://github.com/alikhxn5/optout-scan
cd optout-scan
python3 optout_scan.py            # the worklist
python3 optout_scan.py --all      # plus the actions worth doing regardless
python3 optout_scan.py --days 730 # only brokers seen in the last two years
python3 optout_scan.py --json     # machine-readable
```

Python 3.10 or newer. No dependencies, standard library only.

## Why evidence beats a checklist

A broker that has never mailed you may still hold your data, and this tool says
so rather than implying a clean bill of health. What it gives you is an ordering:
the ones writing to you this month are the ones actively trading on your address,
and they are where the first hour of effort belongs.

The registry is deliberately small. Every entry carries a route that works and an
honest note about what it costs you, because an entry you cannot act on is worse
than no entry at all: it reads like progress. Four levels of `effort` are
recorded, and the one worth pausing on is `id`, where a broker demands a photo
identity document before it will delete you. Handing a data broker a government
ID to make it forget you is a trade, not a formality, and the registry labels it
so you can decide rather than discover.

Job aggregators are in here for a reason that is not obvious. They republish real
postings, so leaving entirely can cost you genuine inbound while you are looking
for work. The advice for those is to kill the alerts and keep the account only if
you actually applied through them, which is different from the advice for a
people-search site, where the right move is to leave completely.

## A sweep decays

Brokers relist from the same upstream sources, so removals are not permanent.
Re-run this every few months. That is also the honest argument for the paid
continuous services listed under `--all`: not that they know something you do
not, but that they keep filing the same requests after you have lost interest.

## Adding a broker

Add a dict to `BROKERS` in `registry.py`. The suite enforces that every entry has
a name, an https opt-out URL, a recognised effort level, and a `match` pattern
that pins a domain rather than a bare word. That last rule exists because a
pattern like `dice` matches `prejudice`, and a scan that cries wolf is a scan
people stop running.

```sh
python3 -m unittest discover -s tests
```

## Licence

MIT.
