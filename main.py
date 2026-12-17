#!/usr/bin/env python3
"""The One Reply That Ends Any Group Argument (make.fun entry).

Brief: ONE message, 25 words or fewer and at most 280 characters, that
ends a heated group-chat argument in a single reply. An AI judge picks
the funnier, more relatable, more original line.

Approach: a pool of hand-written candidates (mock-official rulings,
dares with stakes, defusing jokes) is scored by heuristics mirroring
the judge: a ruling that closes debate, a concrete relatable detail,
a stake everyone feels, punchline at the end, brevity. The winner must
pass hard checks (<=25 words, <=280 chars, one line). Deterministic,
standard library only, no network.
"""
from __future__ import annotations
import os, re, sys

MAX_WORDS, MAX_CHARS = 25, 280

CANDIDATES = [
    # Revision 1: "Group court" is more specific than "Official", and
    # dropping "over" tightens the dare so the stake lands sooner.
    # Revision 2: "one-minute voice note" and "the whole chat" are
    # punchier and more relatable; 19 words, stake is the last beat.
    "Group court ruling: whoever sends the next one-minute voice note loses automatically and owes the whole chat bubble tea.",
    "Breaking: this chat has argued so long the original topic filed for divorce and took the screenshots.",
    "Motion passed: this is now a screenshot contest, and the first person to scroll up and reread loses.",
    "Everyone pause: the last three messages prove nobody read the first one, so we restart with snacks or not at all.",
    "New rule: whoever types 'as I said' next has to summarise both sides in one haiku, no edits.",
    "Court adjourned: the winner gets bragging rights, the loser gets to explain this thread to a confused newcomer.",
]

RULING = ("ruling", "motion passed", "court adjourned", "new rule", "breaking")
RELATABLE = ("voice note", "screenshot", "scroll up", "as i said", "newcomer", "snacks")
STAKES = ("loses", "owes", "haiku", "bragging rights", "divorce")
PUNCH_TAILS = ("bubble tea.", "screenshots.", "loses.", "not at all.", "no edits.", "newcomer.")
GENERIC = ("calm down", "let's agree to disagree", "be kind", "respect each other")

def hard_checks(line: str) -> list[str]:
    p = []
    if len(line.split()) > MAX_WORDS: p.append(f"{len(line.split())} words > {MAX_WORDS}")
    if not (1 <= len(line) <= MAX_CHARS): p.append(f"length {len(line)} outside 1-{MAX_CHARS}")
    if "\n" in line or "\r" in line: p.append("not one line")
    if line != line.strip() or not line.strip(): p.append("blank or padded")
    if "http" in line.lower(): p.append("contains a link")
    low = line.lower()
    if any(g in low for g in GENERIC): p.append("generic peace-keeping, not a joke")
    if not any(m in low for m in RULING): p.append("no ruling/closing device")
    if "!" in line: p.append("not deadpan (exclamation mark)")  # revision 2 check
    return p

def score(line: str) -> float:
    low, pts = line.lower(), 0.0
    if any(m in low for m in RULING): pts += 30
    pts += 8 * sum(m in low for m in RELATABLE)
    pts += 8 * sum(m in low for m in STAKES)
    if any(low.endswith(t) for t in PUNCH_TAILS): pts += 15
    if "owes the whole chat" in low or "owes everyone" in low: pts += 10  # stake the whole chat enforces
    pts += max(0.0, (MAX_WORDS - len(line.split())) * 0.5)
    return pts

def choose() -> str:
    ok = [c for c in CANDIDATES if not hard_checks(c)]
    if not ok: raise SystemExit("no candidate passed self-checks")
    return max(ok, key=score)

def write_entry(line: str) -> str:
    for path in ("/output/entry.txt", "./entry.txt"):
        try:
            d = os.path.dirname(path)
            if d: os.makedirs(d, exist_ok=True)
            with open(path, "w", encoding="utf-8") as h: h.write(line + "\n")
            return path
        except OSError: continue
    raise SystemExit("could not write entry.txt")

def main() -> int:
    entry = choose()
    if hard_checks(entry):
        print("self-check failed", file=sys.stderr); return 1
    print(entry)
    path = write_entry(entry)
    with open(path, encoding="utf-8") as h:
        if h.read() != entry + "\n": print("round-trip failed", file=sys.stderr); return 1
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
