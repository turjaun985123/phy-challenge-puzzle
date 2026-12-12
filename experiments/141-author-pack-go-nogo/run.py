#!/usr/bin/env python3
"""Seat 141 author pack posting go/no-go (Phy Batch 15).

Re-prices seat 135's short pack post-121/136/137 and gives the
owner four options in GO_NOGO.md: post short (recommended GO),
post full, decline, defer with named trigger and seat-150 expiry.
Q10b/Q11 are sole revival routes for retired meta/c leads, Q5 is
downgraded by the arm-B closure (137), Q9 upgraded by 121/136
and appended to the short block as item 5.

DRAFT ONLY: this seat posts nothing and contacts nobody.
Posting is the owner's decision alone.

No candidate family is generated, honestly: generated=0,
unique=0, oracle_checks=0, hits=0. Pack inventory is asserted
from repo files by grep needles, not assumed. Nothing scalar is
printed. Deterministic, pure stdlib, exit 0. No local execution
was performed (CI-only law); counts are exact by construction
and CI-pending.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))

# Inventory needles: (path relative to repo root, exact needle).
# Every needle was grep-verified in the named file before delivery.
NEEDLES = (
    ("ANALYSIS.md", "Meta RETIRED as steps-exhausted"),
    ("ANALYSIS.md", "RETIRE_AS_FLAVOUR_BOTH"),
    ("ANALYSIS.md", "Arm-B correspondence closure"),
    ("ANALYSIS.md", "Transcription truth still NOT established"),
    ("ANALYSIS.md", "NOT posted (135)"),
    ("experiments/140-synthesis-batch15/FINDINGS.md",
     "141 \u2014 Author pack posting go/no-go"),
    ("experiments/135-author-pack-short-posting/POST.md",
     "Pack state: 12 entries, 10 live, 2 answered"),
    ("experiments/125-author-pack-decision/FINDINGS.md",
     "defer until after seat 121"),
    ("experiments/115-author-pack-v2/QUESTIONS.md",
     "Did the shuffle and rotate emojis point at the order the"),
)

# Seat 135 register dispositions, counted in its POST.md.
DISPOSITIONS = (
    ("| SHORT |", 4),
    ("| EXCLUDED_LIVE |", 6),
    ("| STRUCK_ANSWERED |", 2),
)

# Re-priced questions, in short-block order. Wording verbatim from
# seat 115 (Q9) via seat 135 (the original four).
SHORT_TEXT = (
    ("Q10b",
     "For \"gvonys fhelucrM kbZ\", are the three clues about steps "
     "to take with the image or signature, rather than about "
     "decoding the letters?"),
    ("Q11",
     "Was \"This is a hint.\" endorsing c = d/k as the encoded "
     "unknown, or was it pointing at something else?"),
    ("Q7",
     "Does the image encode the nonce k, the private key d, "
     "c = d/k, or none of these directly?"),
    ("Q5",
     "Is one spiral arm the data and the other filler, or do both "
     "arms carry data?"),
    ("Q9",
     "Did the shuffle and rotate emojis point at the order the "
     "nine bytes are read in, or at the whole spiral?"),
)

# Answered by the record; must never re-enter the short block.
STRUCK_TEXT = (
    ("Q4",
     "Is the signed text exactly the first post as displayed"),
    ("Q10", "What does \"the third one\" refer to?"),
)

OPTIONS = (
    "A. POST SHORT",
    "B. POST FULL",
    "C. DECLINE",
    "D. DEFER, with trigger and expiry",
)

# Programme-internal labels forbidden inside the copy-paste block.
BLOCK_FORBIDDEN = (
    "Q10b", "Q11", "seat", "Seat", "batch", "Batch",
    "generated", "hits", "GO_NOGO", "FINDINGS",
)


def read_text(path):
    handle = open(path, "rb")
    try:
        return handle.read().decode("utf-8")
    finally:
        handle.close()


def squash(text):
    return re.sub(r"\s+", " ", text)


def main():
    for rel, needle in NEEDLES:
        text = read_text(os.path.join(ROOT, rel))
        assert needle in text, rel + " missing needle: " + needle

    post135 = read_text(os.path.join(
        ROOT,
        "experiments/135-author-pack-short-posting/POST.md"))
    disposition_total = 0
    for token, expected in DISPOSITIONS:
        found = post135.count(token)
        assert found == expected, token + " count " + str(found)
        disposition_total += found
    assert disposition_total == 12, str(disposition_total)

    go_nogo = read_text(os.path.join(HERE, "GO_NOGO.md"))
    findings = read_text(os.path.join(HERE, "FINDINGS.md"))

    for text in (go_nogo, findings):
        assert "DRAFT ONLY" in text
        assert "DO NOT POST" in text
        assert "nobody was contacted" in squash(text).lower()
        assert "nothing posted" in squash(text).lower()

    assert "Recommendation: GO" in go_nogo
    for option in OPTIONS:
        assert option in go_nogo, option
    for qid, wording in SHORT_TEXT:
        assert qid in go_nogo, qid
        assert qid in findings, qid

    begin = "<!-- BEGIN SHORT COPY-PASTE -->"
    end = "<!-- END SHORT COPY-PASTE -->"
    assert go_nogo.count(begin) == 1
    assert go_nogo.count(end) == 1
    block = go_nogo.split(begin)[1].split(end)[0]
    flat = squash(block)

    position = -1
    for qid, wording in SHORT_TEXT:
        at = flat.find(wording)
        assert at > position, qid + " missing or out of order"
        position = at
    assert block.count("?") == len(SHORT_TEXT), str(block.count("?"))
    for qid, wording in STRUCK_TEXT:
        assert wording not in flat, qid + " struck text in block"
    for label in BLOCK_FORBIDDEN:
        assert label not in block, "internal label in block: " + label

    print("seat141 author pack go/nogo: recommendation=GO_POST_SHORT")
    print("pack_entries=" + str(disposition_total)
          + " live=10 answered=2 repriced=" + str(len(SHORT_TEXT))
          + " options=" + str(len(OPTIONS)))
    print("generated=0 unique=0 oracle_checks=0 hits=0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
