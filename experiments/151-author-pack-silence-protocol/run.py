#!/usr/bin/env python3
"""Seat 151 author pack silence protocol (Phy Batch 16).

Owner-gated draft protocol in PROTOCOL.md: final post text is
seat 135's short pack (Q10b/Q11/Q7/Q5) with Q9 appended per seat
141's GO_POST_SHORT, plus pre-registered response triage, a
passive silence clock, and decline / silence-expiry closure
certificate templates. Seat 150 ranked this seat first because
park trigger (c) cannot be evaluated until posting or decline
is actual.

DRAFT ONLY: this seat posts nothing and contacts nobody.
Posting or declining is the owner's decision alone.

No candidate family is generated, honestly: generated=0,
unique=0, oracle_checks=0, hits=0. Pack contents are verified
against repo files with whitespace-normalized needles (bold
markers and backticks stripped, so line wrapping cannot break
an assert). Nothing scalar is printed. Deterministic, pure
stdlib, exit 0. No local execution was performed (CI-only law);
counts are exact by construction and CI-pending.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))

# Inventory needles: (path relative to repo root, needle).
# Compared after normalization on both sides.
NEEDLES = (
    ("ANALYSIS.md", "Meta RETIRED as steps-exhausted"),
    ("ANALYSIS.md", "Arm-B correspondence closure"),
    ("ANALYSIS.md", "recommendation GO_POST_SHORT, 5 questions"),
    ("ANALYSIS.md", "(Q10b/Q11/Q7/Q5/Q9), options priced, "
     "draft only, NOT posted"),
    ("experiments/150-synthesis-batch16/FINDINGS.md",
     "151 \u2014 Author pack posting execution and silence protocol"),
    ("experiments/150-synthesis-batch16/FINDINGS.md",
     "pack posted with silence or owner declines posting outright"),
    ("experiments/141-author-pack-go-nogo/FINDINGS.md",
     "GO \u2014 post short (option A), owner executes or not"),
    ("experiments/141-author-pack-go-nogo/FINDINGS.md",
     "silence confirms no fork"),
    ("experiments/135-author-pack-short-posting/POST.md",
     "Pack state: 12 entries, 10 live, 2 answered"),
    ("experiments/135-author-pack-short-posting/POST.md",
     "4 questions only \u2014 Q10b, Q11, Q7, Q5, in that order"),
    ("experiments/115-author-pack-v2/QUESTIONS.md",
     "Did the shuffle and rotate emojis point at the order the "
     "nine bytes are read in, or at the whole spiral?"),
)

# Seat 135 register dispositions, counted in its POST.md.
DISPOSITIONS = (
    ("| SHORT |", 4),
    ("| EXCLUDED_LIVE |", 6),
    ("| STRUCK_ANSWERED |", 2),
)

# Final block questions, in order (135 four verbatim + Q9).
FINAL_TEXT = (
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

# Answered by the record; must never re-enter the final block.
STRUCK_TEXT = (
    ("Q4", "Is the signed text exactly the first post as displayed"),
    ("Q10", "What does \"the third one\" refer to?"),
)

# Programme-internal labels forbidden inside the copy-paste block.
BLOCK_FORBIDDEN = (
    "Q10b", "Q11", "seat", "Seat", "batch", "Batch",
    "generated", "hits", "PROTOCOL", "FINDINGS", "triage",
)

TRIAGE_CODES = ("R0", "R1", "R2", "R3", "R4", "R5", "R6")

BRANCH_CODES = (
    ("Q10b", ("Q10b-STEPS", "Q10b-LETTERS", "Q10b-OTHER",
              "Q10b-SILENT")),
    ("Q11", ("Q11-C_YES", "Q11-SOMETHING_ELSE", "Q11-OTHER",
             "Q11-SILENT")),
    ("Q7", ("Q7-K", "Q7-D", "Q7-C", "Q7-NONE", "Q7-PARTIAL",
            "Q7-SILENT")),
    ("Q5", ("Q5-ONE_ARM", "Q5-BOTH_ARMS", "Q5-OTHER",
            "Q5-SILENT")),
    ("Q9", ("Q9-NINE_BYTE", "Q9-WHOLE_SPIRAL", "Q9-BOTH",
            "Q9-NEITHER_OTHER", "Q9-SILENT")),
)

CONFLICT_CODES = ("C1", "C2", "C3", "C4")
CHECKPOINTS = ("T+7d", "T+30d", "T+90d")
FORBIDDEN_CODES = ("F1", "F2", "F3", "F4", "F5", "F6")
TEMPLATES = (
    "Template A \u2014 decline closure certificate",
    "Template B \u2014 silence-expiry closure certificate",
)


def read_text(path):
    handle = open(path, "rb")
    try:
        return handle.read().decode("utf-8")
    finally:
        handle.close()


def normalize(text):
    # Robust to line wrapping and emphasis markers: strip bold
    # markers and backticks, collapse all whitespace runs.
    text = text.replace("**", "").replace("`", "")
    return re.sub(r"\s+", " ", text)


def extract_block(text, begin, end):
    assert text.count(begin) == 1, begin
    assert text.count(end) == 1, end
    return text.split(begin)[1].split(end)[0]


def main():
    for rel, needle in NEEDLES:
        text = normalize(read_text(os.path.join(ROOT, rel)))
        assert normalize(needle) in text, rel + " missing: " + needle

    post135 = read_text(os.path.join(
        ROOT, "experiments/135-author-pack-short-posting/POST.md"))
    disposition_total = 0
    for token, expected in DISPOSITIONS:
        found = post135.count(token)
        assert found == expected, token + " count " + str(found)
        disposition_total += found
    assert disposition_total == 12, str(disposition_total)

    # Pack accounting: 5 final + 5 excluded live + 2 struck = 12.
    # Seat 135 had 4 short + 6 excluded live; seat 141 moved Q9
    # from excluded to final.
    final_count = len(FINAL_TEXT)
    excluded_live = 6 - 1
    struck = 2
    assert final_count + excluded_live + struck == 12
    assert final_count + excluded_live == 10

    protocol = read_text(os.path.join(HERE, "PROTOCOL.md"))
    findings = read_text(os.path.join(HERE, "FINDINGS.md"))
    flat_protocol = normalize(protocol)

    for text in (protocol, findings):
        flat = normalize(text)
        assert "DRAFT ONLY" in flat
        assert "DO NOT POST" in flat
        assert "nobody was contacted" in flat.lower()
        assert "nothing posted" in flat.lower()

    # Final block: wording, order, question marks, struck absent,
    # no internal labels, and byte-equal (modulo wrapping) to the
    # seat 141 GO_POST_SHORT block it finalizes.
    block = extract_block(protocol,
                          "<!-- BEGIN FINAL COPY-PASTE -->",
                          "<!-- END FINAL COPY-PASTE -->")
    flat_block = normalize(block)
    position = -1
    for qid, wording in FINAL_TEXT:
        at = flat_block.find(wording)
        assert at > position, qid + " missing or out of order"
        position = at
        assert qid in flat_protocol, qid
    assert block.count("?") == final_count, str(block.count("?"))
    for qid, wording in STRUCK_TEXT:
        assert wording not in flat_block, qid + " struck in block"
    for label in BLOCK_FORBIDDEN:
        assert label not in block, "internal label in block: " + label

    go_nogo = read_text(os.path.join(
        ROOT, "experiments/141-author-pack-go-nogo/GO_NOGO.md"))
    block141 = extract_block(go_nogo,
                             "<!-- BEGIN SHORT COPY-PASTE -->",
                             "<!-- END SHORT COPY-PASTE -->")
    assert normalize(block141) == flat_block, "block drift vs 141"

    # Pre-registered structure counts.
    for code in TRIAGE_CODES:
        assert "| " + code + " |" in protocol, code
    branch_total = 0
    for qid, codes in BRANCH_CODES:
        for code in codes:
            assert protocol.count(code) == 1, code
            branch_total += 1
    assert branch_total == 23, str(branch_total)
    for code in CONFLICT_CODES + FORBIDDEN_CODES:
        assert "| " + code + " |" in protocol, code
    position = -1
    for checkpoint in CHECKPOINTS:
        at = protocol.find(checkpoint)
        assert at > position, checkpoint + " missing or out of order"
        position = at
    for template in TEMPLATES:
        assert normalize(template) in flat_protocol, template
    assert protocol.count("TEMPLATE ONLY") == len(TEMPLATES)
    for branch in ("Branch POST", "Branch DECLINE"):
        assert branch in flat_protocol, branch

    print("seat151 author pack silence protocol: owner_gated=1"
          " posted=0 contacted=0")
    print("pack_entries=" + str(disposition_total)
          + " live=10 answered=2 final=" + str(final_count)
          + " excluded_live=" + str(excluded_live)
          + " struck=" + str(struck))
    print("triage=" + str(len(TRIAGE_CODES))
          + " branch_codes=" + str(branch_total)
          + " conflict_rules=" + str(len(CONFLICT_CODES))
          + " checkpoints=" + str(len(CHECKPOINTS))
          + " templates=" + str(len(TEMPLATES))
          + " forbidden=" + str(len(FORBIDDEN_CODES)))
    print("generated=0 unique=0 oracle_checks=0 hits=0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
