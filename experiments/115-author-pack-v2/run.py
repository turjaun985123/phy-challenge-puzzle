#!/usr/bin/env python3
"""Seat 115 author pack v2 (Phy Batch 12) -- draft only.

Builds the post-ready v2 author question pack in QUESTIONS.md
beside this file and asserts its shape. Q1-Q9 were drafted at
seat 050; Q10 (third-one referent) was added at seat 090 and
answered by the record at seat 091, so it is retired as
ANSWERED_BY_RECORD and replaced by Q10b (which three steps) and
Q11 (does "This is a hint." endorse c = d/k), per seat 110.
Q7 is widened to k, d, c, or none. The short version is
Q4/Q10b/Q11: exact signed bytes, meta-clue steps, encoded
unknown -- the three forks that decide the most after Batch 11
closed negative without retiring either lead (seat 110 criteria).

DRAFT ONLY: this seat posts nothing and contacts nobody. Posting
is the owner's decision; the author has asked for no DMs and no
LLM essays (HINTS.md, 2026-08-28), so the pack is one short
thread post at most, either/or questions only.

No candidate family is generated here, honestly: generated=0,
unique=0, oracle_checks=0, hits=0. This seat's deliverable is
the pack and its fork map, not a scalar search; inventing a
token family to dress up the counts would be exactly the kind
of un-named grinding seat 110's criteria exist to prevent.
Nothing scalar is printed. Deterministic, pure stdlib, exit 0.
No local execution was performed (CI-only law); counts are exact
by construction.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")

# Stable pack: (id, status, fork, question). Order is the pack
# order; Q10 sits between Q9 and Q10b so the numbering history
# stays auditable even though it is retired.
PACK = (
    ("Q1", "LIVE", "coin role",
     "Is the gold coin in the centre part of the data, or only "
     "the centre the spiral is drawn around?"),
    ("Q2", "LIVE", "headline/date payload",
     "Do the headline sentence and the 2026/06/05 date carry any "
     "data, or are they only there to be signed?"),
    ("Q3", "LIVE", "cracking-face referent",
     "When you asked about the cracking face emoji, did you mean a "
     "specific emoji in the image, the face category, or something "
     "breaking?"),
    ("Q4", "LIVE", "exact signed bytes z / P6 necessity",
     "Is the signed text exactly the first post as displayed, "
     "including the extra line break, or was it signed before the "
     "forum formatted it?"),
    ("Q5", "LIVE", "arm B data or filler",
     "Is one spiral arm the data and the other filler, or do both "
     "arms carry data?"),
    ("Q6", "LIVE", "point H checkpoint intent",
     "Is the point formed by the nine selected emojis meant as a "
     "checkpoint that the reading rules are right?"),
    ("Q7", "LIVE", "encoded unknown k/d/c/none",
     "Does the image encode the nonce k, the private key d, "
     "c = d/k, or none of these directly?"),
    ("Q8", "LIVE", "equivalence relation definition",
     "For the proof-of-equivalence, which differences between "
     "emojis are meant to be ignored: skin tone, gender, or "
     "something else?"),
    ("Q9", "LIVE", "shuffle/rotate referent",
     "Did the shuffle and rotate emojis point at the order the "
     "nine bytes are read in, or at the whole spiral?"),
    ("Q10", "ANSWERED_BY_RECORD", "third-one referent (retired)",
     "What does \"the third one\" refer to?"),
    ("Q10b", "LIVE", "meta-clue steps or letters",
     "For \"gvonys fhelucrM kbZ\", are the three clues about steps "
     "to take with the image or signature, rather than about "
     "decoding the letters?"),
    ("Q11", "LIVE", "c endorsement by adjacency post",
     "Was \"This is a hint.\" endorsing c = d/k as the encoded "
     "unknown, or was it pointing at something else?"),
)

SHORT_IDS = ("Q4", "Q10b", "Q11")


def read_text(path):
    with open(path, "r", encoding="utf-8") as handle:
        return handle.read()


def squash(text):
    return re.sub(r"\s+", " ", text)


def block(text, name):
    begin = "<!-- BEGIN " + name + " COPY-PASTE -->"
    end = "<!-- END " + name + " COPY-PASTE -->"
    assert begin in text, name
    assert end in text, name
    return text.split(begin, 1)[1].split(end, 1)[0]


def main():
    questions = read_text(os.path.join(HERE, "QUESTIONS.md"))
    findings = read_text(os.path.join(HERE, "FINDINGS.md"))
    hints = read_text(os.path.join(ROOT, "HINTS.md"))
    flat = squash(questions)

    # --- pack shape: 12 entries, exactly 1 answered, 11 live ---
    ids = [entry[0] for entry in PACK]
    assert ids == ["Q1", "Q2", "Q3", "Q4", "Q5", "Q6", "Q7", "Q8",
                   "Q9", "Q10", "Q10b", "Q11"], ids
    assert len(PACK) == 12
    answered = [e for e in PACK if e[1] == "ANSWERED_BY_RECORD"]
    live = [e for e in PACK if e[1] == "LIVE"]
    assert len(answered) == 1, len(answered)
    assert answered[0][0] == "Q10"
    assert len(live) == 11, len(live)
    assert set(e[1] for e in PACK) == {"LIVE", "ANSWERED_BY_RECORD"}

    # Every entry: unique fork, a real question, short enough to
    # post, present verbatim (modulo line wrapping) in the pack.
    forks = [entry[2] for entry in PACK]
    assert len(set(forks)) == 12
    by_id = {}
    for qid, status, fork, question in PACK:
        by_id[qid] = (status, fork, question)
        assert question.endswith("?"), qid
        assert 20 <= len(question) <= 180, (qid, len(question))
        assert squash(question) in flat, qid
        assert ("| " + qid + " | " + status + " |") in questions, qid

    # --- copy-paste blocks: live questions only, Q10 absent ---
    short_block = squash(block(questions, "SHORT"))
    full_block = squash(block(questions, "FULL"))
    for qid in SHORT_IDS:
        assert squash(by_id[qid][2]) in short_block, qid
    for qid, status, fork, question in PACK:
        if status == "LIVE":
            assert squash(question) in full_block, qid
        else:
            assert squash(question) not in full_block, qid
            assert squash(question) not in short_block, qid
    # Short block carries exactly its three questions, no more.
    assert short_block.count("?") == 3, short_block.count("?")
    assert full_block.count("?") == 11, full_block.count("?")
    # Neither block leaks programme-internal labels to the author.
    for token in ("P1", "P5", "P6", "seat ", "Batch", "dead list",
                  "DM me", "send me"):
        assert token not in short_block, token
        assert token not in full_block, token

    # --- draft-only guardrails stated in both files ---
    for text in (questions, findings):
        assert "DRAFT ONLY" in text
        assert "DO NOT POST" in text or "do not post" in text.lower()
    assert "owner" in questions.lower()

    # --- record anchors the pack rests on (HINTS.md) ---
    for anchor in ("The third one helps as well.",
                   "This is a hint.",
                   "gvonys fhelucrM kbZ",
                   "stop sending DMs"):
        assert anchor in hints, anchor

    # --- fork map present for every entry in QUESTIONS.md ---
    for qid, status, fork, question in PACK:
        assert ("| " + qid + " |") in questions, qid

    generated = 0
    unique = 0
    oracle_checks = 0
    hits = 0
    print("seat115 author pack v2: entries=12 live=11 "
          "answered_by_record=1 short=Q4,Q10b,Q11")
    print("generated=%d unique=%d oracle_checks=%d hits=%d"
          % (generated, unique, oracle_checks, hits))
    print("draft only: nothing posted, nobody contacted")
    return 0


if __name__ == "__main__":
    sys.exit(main())
