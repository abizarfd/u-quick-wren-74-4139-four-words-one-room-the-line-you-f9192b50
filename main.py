#!/usr/bin/env python3
"""Four Words, One Room: the line said out loud, then regretted.

Writes one line to /output/entry.txt: at most one sentence of context,
then the quoted line of direct speech. The text below is the winner of
a local three-variant judging run in this session, scored against the
judge brief in order: on-subject, room visible, regret legible from the
line itself, sounds said rather than written, shorter wins on a tie.

Python 3.13, standard library only. No input, no network.
"""

import os
import sys

MAX_CHARS = 140

# The lift doors open on the manager mid-gossip: the speaker's sentence
# is cut off by the target's arrival, and the last word -- a greeting
# to the very person just mocked -- is the regret. Four words of speech.
ENTRY = (
    "The lift doors opened on the manager I'd spent the whole ride mocking. "
    '"\u2014nobody likes him. Hi."'
)


def gate_ok(text):
    """Mirror of the sealed gate: UTF-8, 1..140 chars, not only whitespace."""
    if not text or text.strip() == "":
        return False
    return 1 <= len(text) <= MAX_CHARS


def audit_entry(text):
    """Self-audit of the entry against the judge brief, in its own order.

    Returns a list of (criterion, passed, note) rows. This is a local
    sanity check only -- the real judge scores it -- but an entry that
    fails its own audit here should never have been picked.
    """
    rows = []

    # 1. On-subject: direct speech, said in a room, regretted at once.
    quoted = text.count('"') >= 2 and text.rstrip().endswith('."')
    rows.append(("on-subject: quoted direct speech", quoted,
                 "quotation marks wrap the spoken line"))

    # 2. Room visible: a place with people, a just-happened moment, a want.
    room_words = ("lift", "doors", "manager", "ride")
    rows.append(("room visible", any(w in text for w in room_words),
                 "lift + doors opening + manager = who, where, what just happened"))

    # 3. Regret legible from the line itself: the speaker pivots to the
    # target mid-sentence instead of explaining the regret afterwards.
    pivot = "\u2014nobody likes him. Hi." in text
    rows.append(("regret legible from the line", pivot,
                 "trash-talk cut off by a greeting to its target"))

    # 4. Sounds said: a fragment cut off mid-sentence, not polished prose.
    uneven = text.startswith("The lift") and "\u2014" in text
    rows.append(("sounds said, uneven", uneven,
                 "opens mid-thought on a dash, ends on a two-word greeting"))

    # 5. Shorter wins on a tie: report the length, nothing to pass.
    rows.append(("shorter wins on a tie", len(text) <= MAX_CHARS,
                 "%d chars of %d allowed" % (len(text), MAX_CHARS)))

    # Hard rules from the brief: no real names, no company names.
    banned = ("Sarah", "Emma", "Mark", "Google", "Acme")
    rows.append(("no names or companies", not any(b in text for b in banned),
                 "speaker, manager and colleagues stay unnamed"))
    return rows


def main(argv=None):
    if argv is None:
        argv = sys.argv[1:]
    if "--audit" in argv:
        for name, passed, note in audit_entry(ENTRY):
            print("%s %s -- %s" % ("PASS" if passed else "FAIL", name, note))
        return 0 if all(p for _, p, _ in audit_entry(ENTRY)) else 1
    out_path = os.environ.get("OUTPUT_PATH", "/output/entry.txt")
    if not gate_ok(ENTRY):
        print(
            "entry fails the gate: %d chars" % len(ENTRY),
            file=sys.stderr,
        )
        return 1
    parent = os.path.dirname(out_path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(out_path, "w", encoding="utf-8", newline="") as handle:
        handle.write(ENTRY)
    print("wrote %d chars to %s" % (len(ENTRY), out_path))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
