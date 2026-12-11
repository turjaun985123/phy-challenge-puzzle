#!/usr/bin/env python3
"""Seat 125 author-pack posting decision pack (Phy Batch 13).

Updates seat 115's pack for seat 116's exact signed-text
recovery: Q4 joins Q10 as ANSWERED_BY_RECORD, leaving 10 live
questions of 12 entries, and the short post-ready text shrinks
from Q4/Q10b/Q11 to Q10b/Q11. DECISION.md is the one-page owner
decision (options, cost/benefit, park-criterion consequence);
FINDINGS.md records hypothesis/method/counts/verdict/next.

DRAFT ONLY: this seat posts nothing and contacts nobody.
Posting is the owner's decision alone.

No candidate family is generated, honestly: generated=0,
unique=0, oracle_checks=0, hits=0. Counts below are derived
from the PACK data structure in this seat, not hardcoded into
the printout. Nothing scalar is printed. Deterministic, pure
stdlib, exit 0. No local execution was performed (CI-only law);
counts are exact by construction and CI-pending.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

# Stable pack register after z-recovery: (id, status, fork).
# Q4 was LIVE at seat 115; seat 116 recovered the exact signed
# text (joins=1222, trail=0, recid=0), so Q4 is retired here.
PACK = (
    ("Q1", "LIVE", "coin role"),
    ("Q2", "LIVE", "headline/date payload"),
    ("Q3", "LIVE", "cracking-face referent"),
    ("Q4", "ANSWERED_BY_RECORD", "exact signed bytes (seat 116)"),
    ("Q5", "LIVE", "arm B data or filler"),
    ("Q6", "LIVE", "point H checkpoint intent"),
    ("Q7", "LIVE", "encoded unknown k/d/c/none"),
    ("Q8", "LIVE", "equivalence relation definition"),
    ("Q9", "LIVE", "shuffle/rotate referent"),
    ("Q10", "ANSWERED_BY_RECORD", "third-one referent (seat 091)"),
    ("Q10b", "LIVE", "meta-clue steps or letters"),
    ("Q11", "LIVE", "c endorsement by adjacency post"),
)

# Verbatim question text for the short block and the two retired
# questions (seat 115 wording). Retired text must be absent from
# the copy-paste block; short text must be present verbatim.
SHORT_TEXT = (
    ("Q10b",
     "For \"gvonys fhelucrM kbZ\", are the three clues about steps "
     "to take with the image or signature, rather than about "
     "decoding the letters?"),
    ("Q11",
     "Was \"This is a hint.\" endorsing c = d/k as the encoded "
     "unknown, or was it pointing at something else?"),
)
RETIRED_TEXT = (
    ("Q4",
     "Is the signed text exactly the first post as displayed, "
     "including the extra line break, or was it signed before the "
     "forum formatted it?"),
    ("Q10", "What does \"the third one\" refer to?"),
)

OPTIONS = ("A", "B", "C", "D")


def read_text(path):
    with open(path, "r", encoding="utf-8") as handle:
        return handle.read()


def squash(text):
    return re.sub(r"\s+", " ", text)


def main():
    decision = read_text(os.path.join(HERE, "DECISION.md"))
    findings = read_text(os.path.join(HERE, "FINDINGS.md"))
    flat = squash(decision)

    # --- census derived from PACK, not asserted into existence ---
    ids = [entry[0] for entry in PACK]
    live = [entry for entry in PACK if entry[1] == "LIVE"]
    answered = [entry for entry in PACK
                if entry[1] == "ANSWERED_BY_RECORD"]
    live_ids = [entry[0] for entry in live]
    answered_ids = [entry[0] for entry in answered]
    forks = [entry[2] for entry in PACK]
    assert ids == ["Q1", "Q2", "Q3", "Q4", "Q5", "Q6", "Q7", "Q8",
                   "Q9", "Q10", "Q10b", "Q11"], ids
    assert len(set(ids)) == len(ids)
    assert len(set(forks)) == len(forks)
    assert set(entry[1] for entry in PACK) == {
        "LIVE", "ANSWERED_BY_RECORD"}
    assert answered_ids == ["Q4", "Q10"], answered_ids
    assert len(live) + len(answered) == len(PACK)
    # Short block is exactly the two surviving seat-115 short ids.
    short_ids = [entry[0] for entry in SHORT_TEXT]
    assert short_ids == ["Q10b", "Q11"], short_ids
    for qid in short_ids:
        assert qid in live_ids, qid
    for qid, _text in RETIRED_TEXT:
        assert qid in answered_ids, qid

    # --- DECISION.md agrees with the census ---
    assert ("Pack state: %d entries, %d live, %d answered"
            % (len(PACK), len(live), len(answered))) in decision
    for qid, status, _fork in PACK:
        assert ("| " + qid + " | " + status + " |") in decision, qid
    for letter in OPTIONS:
        assert ("**" + letter + ".") in decision, letter
    for anchor in ("joins=1222", "ANSWERED_BY_RECORD",
                   "park criterion 2", "standing order",
                   "seat 121", "seat 130"):
        assert anchor in decision, anchor

    # --- copy-paste block: short two verbatim, retired absent ---
    begin = "<!-- BEGIN SHORT COPY-PASTE -->"
    end = "<!-- END SHORT COPY-PASTE -->"
    assert begin in decision and end in decision
    short_block = squash(decision.split(begin, 1)[1].split(end, 1)[0])
    for qid, text in SHORT_TEXT:
        assert squash(text) in short_block, qid
    for qid, text in RETIRED_TEXT:
        assert squash(text) not in short_block, qid
    assert short_block.count("?") == len(SHORT_TEXT)
    for token in ("P1", "P5", "P6", "seat ", "Batch", "DM me",
                  "send me"):
        assert token not in short_block, token

    # --- draft-only guardrails in both files ---
    for text in (decision, findings):
        assert "DO NOT POST" in text
        assert "Nobody was contacted" in text or \
            "nobody was contacted" in text
    assert "owner" in decision.lower()
    assert squash("Q4") in flat

    generated = 0
    unique = 0
    oracle_checks = 0
    hits = 0
    print("seat125 author pack decision: entries=%d live=%d "
          "answered_by_record=%d short=%s"
          % (len(PACK), len(live), len(answered),
             ",".join(short_ids)))
    print("live_ids=%s answered_ids=%s options=%d"
          % (",".join(live_ids), ",".join(answered_ids),
             len(OPTIONS)))
    print("generated=%d unique=%d oracle_checks=%d hits=%d"
          % (generated, unique, oracle_checks, hits))
    print("draft only: nothing posted, nobody contacted")
    return 0


if __name__ == "__main__":
    sys.exit(main())
