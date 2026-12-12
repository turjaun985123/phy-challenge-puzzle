#!/usr/bin/env python3
"""Seat 135 author pack short posting pack (Phy Batch 14).

Cuts seat 115/125's pack to the short posting pack seat 130
ranked: Q10b/Q11/Q7/Q5 only, in that order, with Q4 struck as
answered by the record (seat 116 exact signed text) beside Q10
(seat 091 quoted context). POST.md is the post-ready draft with
exactly one owner action; FINDINGS.md records hypothesis,
method, counts, verdict and next step. Meta (seat 121) and c
stay retired unless a Q10b/Q11 author yes resurrects them.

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

# Stable pack register: (id, status, disposition, fork).
# Disposition is SHORT (in the copy-paste block), EXCLUDED_LIVE
# (live but not in the short pack) or STRUCK_ANSWERED (answered
# by the record, must not be asked).
PACK = (
    ("Q1", "LIVE", "EXCLUDED_LIVE", "coin role"),
    ("Q2", "LIVE", "EXCLUDED_LIVE", "headline/date payload"),
    ("Q3", "LIVE", "EXCLUDED_LIVE", "cracking-face referent"),
    ("Q4", "ANSWERED_BY_RECORD", "STRUCK_ANSWERED",
     "exact signed bytes (seat 116)"),
    ("Q5", "LIVE", "SHORT", "arm B data or filler"),
    ("Q6", "LIVE", "EXCLUDED_LIVE",
     "point H checkpoint intent"),
    ("Q7", "LIVE", "SHORT", "encoded unknown k/d/c/none"),
    ("Q8", "LIVE", "EXCLUDED_LIVE",
     "equivalence relation definition"),
    ("Q9", "LIVE", "EXCLUDED_LIVE", "shuffle/rotate referent"),
    ("Q10", "ANSWERED_BY_RECORD", "STRUCK_ANSWERED",
     "third-one referent (seat 091)"),
    ("Q10b", "LIVE", "SHORT", "meta-clue steps or letters"),
    ("Q11", "LIVE", "SHORT",
     "c endorsement by adjacency post"),
)

# Verbatim seat 115 wording. Short four, in posting order; the
# other eight must be absent from the copy-paste block.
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
)
STRUCK_TEXT = (
    ("Q4",
     "Is the signed text exactly the first post as displayed, "
     "including the extra line break, or was it signed before the "
     "forum formatted it?"),
    ("Q10", "What does \"the third one\" refer to?"),
)
EXCLUDED_TEXT = (
    ("Q1",
     "Is the gold coin in the centre part of the data, or only "
     "the centre the spiral is drawn around?"),
    ("Q2",
     "Do the headline sentence and the 2026/06/05 date carry any "
     "data, or are they only there to be signed?"),
    ("Q3",
     "When you asked about the cracking face emoji, did you mean a "
     "specific emoji in the image, the face category, or something "
     "breaking?"),
    ("Q6",
     "Is the point formed by the nine selected emojis meant as a "
     "checkpoint that the reading rules are right?"),
    ("Q8",
     "For the proof-of-equivalence, which differences between "
     "emojis are meant to be ignored: skin tone, gender, or "
     "something else?"),
    ("Q9",
     "Did the shuffle and rotate emojis point at the order the "
     "nine bytes are read in, or at the whole spiral?"),
)

# Phrases that would claim something reached the author. None
# may appear in POST.md or FINDINGS.md, even negated by hand.
POSTING_CLAIMS = (
    "was posted", "has been posted", "posted on", "i posted",
    "we posted", "message sent", "author replied",
    "contacted the author",
)


def read_text(path):
    with open(path, "r", encoding="utf-8") as handle:
        return handle.read()


def squash(text):
    return re.sub(r"\s+", " ", text)


def main():
    post = read_text(os.path.join(HERE, "POST.md"))
    findings = read_text(os.path.join(HERE, "FINDINGS.md"))

    # --- census derived from PACK, not asserted into existence ---
    ids = [entry[0] for entry in PACK]
    live = [entry for entry in PACK if entry[1] == "LIVE"]
    answered = [entry for entry in PACK
                if entry[1] == "ANSWERED_BY_RECORD"]
    short = [entry for entry in PACK if entry[2] == "SHORT"]
    excluded = [entry for entry in PACK
                if entry[2] == "EXCLUDED_LIVE"]
    struck = [entry for entry in PACK
              if entry[2] == "STRUCK_ANSWERED"]
    live_ids = [entry[0] for entry in live]
    answered_ids = [entry[0] for entry in answered]
    excluded_ids = [entry[0] for entry in excluded]
    struck_ids = [entry[0] for entry in struck]
    forks = [entry[3] for entry in PACK]
    assert ids == ["Q1", "Q2", "Q3", "Q4", "Q5", "Q6", "Q7",
                   "Q8", "Q9", "Q10", "Q10b", "Q11"], ids
    assert len(set(ids)) == len(ids)
    assert len(set(forks)) == len(forks)
    assert set(entry[1] for entry in PACK) == {
        "LIVE", "ANSWERED_BY_RECORD"}
    assert set(entry[2] for entry in PACK) == {
        "SHORT", "EXCLUDED_LIVE", "STRUCK_ANSWERED"}
    assert answered_ids == ["Q4", "Q10"], answered_ids
    assert struck_ids == answered_ids, struck_ids
    assert excluded_ids == ["Q1", "Q2", "Q3", "Q6", "Q8",
                            "Q9"], excluded_ids
    assert len(live) + len(answered) == len(PACK)
    assert len(short) + len(excluded) + len(struck) == len(PACK)
    assert len(short) + len(excluded) == len(live)
    # Short pack is exactly Q10b/Q11/Q7/Q5, in posting order.
    short_ids = [entry[0] for entry in SHORT_TEXT]
    assert short_ids == ["Q10b", "Q11", "Q7", "Q5"], short_ids
    assert sorted(short_ids) == sorted(
        entry[0] for entry in short)
    for qid in short_ids:
        assert qid in live_ids, qid
    assert [entry[0] for entry in STRUCK_TEXT] == struck_ids
    assert [entry[0] for entry in EXCLUDED_TEXT] == excluded_ids
    for qid, text in SHORT_TEXT + STRUCK_TEXT + EXCLUDED_TEXT:
        assert text.endswith("?"), qid
        assert 20 <= len(text) <= 180, (qid, len(text))

    # --- POST.md agrees with the census and register ---
    assert ("Pack state: %d entries, %d live, %d answered"
            % (len(PACK), len(live), len(answered))) in post
    for qid, status, disposition, _fork in PACK:
        if disposition == "STRUCK_ANSWERED":
            row = "| ~~" + qid + "~~ | " + status + " | " \
                + disposition + " |"
        else:
            row = "| " + qid + " | " + status + " | " \
                + disposition + " |"
        assert row in post, qid
    assert "**The one owner action:**" in post
    for anchor in ("Q10b, Q11, Q7, Q5", "struck",
                   "seat 116", "seat 091", "seat 121"):
        assert anchor in post, anchor

    # --- copy-paste block: short four verbatim, in order ---
    begin = "<!-- BEGIN SHORT COPY-PASTE -->"
    end = "<!-- END SHORT COPY-PASTE -->"
    assert begin in post and end in post
    block = squash(post.split(begin, 1)[1].split(end, 1)[0])
    positions = []
    for qid, text in SHORT_TEXT:
        assert squash(text) in block, qid
        positions.append(block.index(squash(text)))
    assert positions == sorted(positions), positions
    assert block.count("?") == len(SHORT_TEXT)
    # Answered struck and excluded live: absent from the block.
    for qid, text in STRUCK_TEXT + EXCLUDED_TEXT:
        assert squash(text) not in block, qid
    # No programme-internal labels or question IDs reach author.
    for token in ("P1", "P5", "P6", "seat ", "Batch", "Q10b",
                  "Q11", "Q7", "Q5", "Q4", "Q10", "DM me",
                  "send me", "dead list"):
        assert token not in block, token

    # --- draft-only guardrails; no posting claim anywhere ---
    for text in (post, findings):
        assert "DO NOT POST" in text
        assert "Nobody was contacted" in text or \
            "nobody was contacted" in text
        assert "nothing posted" in text
        lowered = text.lower()
        for claim in POSTING_CLAIMS:
            assert claim not in lowered, claim
    assert "owner" in post.lower()
    assert "generated=0" in findings
    assert "hits=0" in findings

    generated = 0
    unique = 0
    oracle_checks = 0
    hits = 0
    print("seat135 author pack short: entries=%d live=%d "
          "answered_by_record=%d short=%s struck=%s"
          % (len(PACK), len(live), len(answered),
             ",".join(short_ids), ",".join(struck_ids)))
    print("excluded_live=%s owner_actions=1"
          % ",".join(excluded_ids))
    print("generated=%d unique=%d oracle_checks=%d hits=%d"
          % (generated, unique, oracle_checks, hits))
    print("draft only: nothing posted, nobody contacted")
    return 0


if __name__ == "__main__":
    sys.exit(main())
