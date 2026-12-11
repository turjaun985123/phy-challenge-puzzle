#!/usr/bin/env python3
"""Seat 091 (Batch 10) - quoted-context recovery + pages 3-7 census.

Recovery route that worked (2026-12-11, search + page-text fetch
only, author not contacted): the normal thread view returns full
text for pages 1-2 (.0, .20) but only the header for pages 3-7
(.40-.120) and for the msg67146555 anchor, exactly as seat 077
recorded. The SMF wap2 view of the same offsets returns full post
text, 5 posts per offset step. Fetching wap2 offsets 40,45,...,120
censuses every post on normal pages 3-7: the thread holds 121
posts total (OP + 120 replies, 7 normal pages, 3 posts by 2+
users deleted, self-moderated).

Recovered quoted context for msg67146555 (2026-09-15 16:46:29):
it quotes KarTonP (2026-09-12 13:59:39, reply 74), last sentence
only: "This phrase provides two clues right away." In KarTonP's
full post that sentence follows a quote of the 2026-09-05
meta-clue post and the claim that the question is what steps to
take, not what the Latin alphabet says. So "The third one helps
as well" most literally says the meta-clue phrase provides a
third clue about the steps, beyond the two KarTonP claimed.
unaimous (quoted inside reply 75, no standalone post in the
census - plausibly one of the 3 deleted) guessed the two are
reversal and rot-13; KarTonP replied exploring reversal and
rot-13, then "UPD ROT-13 = No". This reopens seat 019's
close-as-bait on its own stated reopen condition.

Census result: 8 author posts on pages 3-7, one of them new to
the repo (2026-09-06 21:04:58, the AI-slop-playground post, no
hint content), and fuller texts for five known posts than the
secondary record carries (see FINDINGS.md). No author post after
2026-11-18; last thread post is reply 120.

Candidate families (pre-registered in FINDINGS.md, bounded):
recovered-number grid (numbers first seen in the recovered
pages, as offset/stride/shift over first-codepoint streams),
meta-clue three-operation index streams (reversal / rot13 /
atbash combinations - the two guessed operations plus a third -
as a1z26 indices into the transcription), and every unique
candidate additionally checked in the c-ratio role c*R == Q
that the recovered 2026-09-23 context points at, besides the
usual k role (x(kG) mod n == r) and d role (oracle.is_hit).
A hit prints HIT + family/role only, never the scalar.
No local execution was performed (CI-only law); counts are
exact by construction.
"""
import csv
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
sys.path.insert(0, os.path.join(ROOT, "tools"))
import oracle  # noqa: E402

P, N = oracle.P, oracle.N
HEADER, R_REAL, S_REAL = oracle.decode_signature()
S_BYTES = list(S_REAL.to_bytes(9, "big"))
SEL = sorted(S_BYTES)
H_BODY = bytes.fromhex(
    "1dffd7ff0d400f0afcc3fdcefc0d400"
    "f0da10f3a390f77ff0d400f68fe0d080f")
META = "gvonysfhelucrMkbZ"

# Fetch routes tried 2026-12-11: (route, outcome)
ROUTES = (
    ("topic.0 normal", "full text, page 1"),
    ("topic.20 normal", "full text, page 2"),
    ("topic.40/.60/.80/.100/.120 normal", "header only, pages 3-7"),
    ("topic.msg67146555 anchor normal", "header only, page 5 shown"),
    ("topic.40;wap2 .. .120;wap2 step 5", "full text, 17 fetches"),
    ("topic.50;wap", "full text, confirms wap2"),
    ("agntn phy record", "20 hints, no quoted context"),
    ("writteninbitcoin phy", "no quoted context"),
    ("loyce merit history kTimesG", "merit to clark2346547 2026-09-08"),
    ("web search exact phrases", "no thread text beyond agntn"),
)

# Author posts on normal pages 3-7 (wap2 census, offsets 40-120):
# (reply_offset, datetime, msg_id_or_0, numbers, key_phrase, new)
AUTHOR_PAGES_3_7 = (
    (42, "2026-09-05 23:04:03", 67116131, (),
     "meta-clue gvonys fhelucrM kbZ, wake/confuse LLMs", False),
    (51, "2026-09-06 16:16:07", 67117836, (3,),
     "no useless information; repeating myself a third time; "
     "structural things a human brain would instantly see", False),
    (54, "2026-09-06 21:04:58", 0, (),
     "This is not an AI slop playground. Grow up.", True),
    (64, "2026-09-07 21:09:41", 67122008, (),
     "quotes clark2346547 skin-tone question + own useless line; "
     "only if you already know image was redrawn", False),
    (83, "2026-09-15 16:46:29", 67146555, (3, 4, 3),
     "quotes KarTonP two-clues sentence; The third one helps as "
     "well; 4 milliseconds; matrix coefficients probabilistic "
     "activation approach struggling 3+ months", False),
    (88, "2026-09-23 00:05:18", 0, (),
     "This is a hint. (immediately after detechs c-ratio post)",
     False),
    (96, "2026-10-07 23:22:40", 67218400, (),
     "So what does everyone think about the cracking face emoji?",
     False),
    (107, "2026-11-18 15:21:01", 67359054, (),
     "actual progress made recently; nothing weird to assume; "
     "think out of the box emoji; Good luck!", False),
)

# Recovered context rows: (reply_offset, author, datetime, text)
CONTEXT = (
    (74, "KarTonP", "2026-09-12 13:59:39",
     "s nine emojis, inside reading gives H; is k found roughly "
     "the same way, what bit width; quotes meta-clue post; here "
     "too the question is what steps to take, not the Latin "
     "alphabet; This phrase provides two clues right away."),
    (-1, "unaimous", "2026-09-12 14:19:56",
     "quoted inside reply 75 only, no standalone post censused; "
     "guesses reversal and rot-13(half?)"),
    (75, "KarTonP", "2026-09-12 after 14:19",
     "explore reversal and rot-13; UPD ROT-13 = No"),
    (87, "detechs", "2026-09-17..23",
     "c = d/k ratio; k = e*(s-r*c)^-1 mod n; test c*R == Q"),
    (83, "kTimesG", "2026-09-15 16:46:29",
     "quotes only KarTonP last sentence; The third one helps "
     "as well."),
)

# Numbers first appearing in the recovered pages (author or
# quoted-context community posts), used as grid offsets.
NEW_NUMBERS = (12, 15, 23, 34, 72, 85, 99, 124, 184)
STRIDES = (2, 3, 13)
SHIFTS = (0, 13)
EXPECTED_A = 3 * 9 * 3 * 2
EXPECTED_B = 8 * 3 * 2
EXPECTED_TOTAL = EXPECTED_A + EXPECTED_B


def load_rows():
    path = os.path.join(ROOT, "experiments",
                        "002-emoji-transcription", "transcription.csv")
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            cps = [int(tok, 16) for tok in row["codepoints_hex"].split()]
            rows.append((int(row["index"]), row["arm"].strip(), cps))
    rows.sort(key=lambda r: r[0])
    assert len(rows) == 256
    assert [r[0] for r in rows] == list(range(1, 257))
    return rows


ROWS = load_rows()
BY_POS = dict((r[0], r) for r in ROWS)
ARM_A = [r for r in ROWS if r[1] == "A"]
ARM_B = [r for r in ROWS if r[1] == "B"]


def first_bytes(rows):
    return bytes(r[2][0] & 0xFF for r in rows)


STREAMS = (("full_first", first_bytes(ROWS)),
           ("armA_first", first_bytes(ARM_A)),
           ("armB_first", first_bytes(ARM_B)))


def on_curve_body(body):
    x = int.from_bytes(body, "big")
    if x >= P:
        return False
    y2 = (pow(x, 3, P) + 7) % P
    y = pow(y2, (P + 1) // 4, P)
    return (y * y) % P == y2


def anchors():
    assert HEADER == 39
    assert len(S_BYTES) == 9
    assert all(b % 2 == 1 for b in S_BYTES)
    assert len(set(S_BYTES)) == 9
    assert SEL == [11, 41, 43, 91, 137, 161, 171, 177, 217]
    assert all(BY_POS[p][1] == "A" for p in SEL)
    assert len(ARM_A) == 128 and len(ARM_B) == 128
    body = bytes(cp & 0xFF for p in SEL for cp in BY_POS[p][2])
    assert body == H_BODY
    assert on_curve_body(H_BODY)
    assert oracle.mul_jac(1) == oracle.G
    # R point for the c-ratio role: header 39 means recid 0,
    # compressed prefix 02, x coordinate exactly r.
    r_point = oracle.decompress(bytes([2]) + R_REAL.to_bytes(32, "big"))
    assert r_point[0] == R_REAL
    q_point = oracle.decompress(oracle.TARGET_PUBKEY)
    assert oracle.compress(q_point) == oracle.TARGET_PUBKEY
    # Census shape, exact by construction of the embedded record.
    assert len(ROUTES) == 10
    assert len(AUTHOR_PAGES_3_7) == 8
    offsets = [p[0] for p in AUTHOR_PAGES_3_7]
    assert offsets == sorted(offsets)
    assert all(40 <= o <= 120 for o in offsets)
    assert sum(1 for p in AUTHOR_PAGES_3_7 if p[5]) == 1
    assert sum(1 for p in AUTHOR_PAGES_3_7 if p[2] != 0) == 6
    assert AUTHOR_PAGES_3_7[4][2] == 67146555
    assert CONTEXT[0][0] == 74 and CONTEXT[0][0] < 83
    assert len(META) == 17 and len(set(META.lower())) == 17
    assert EXPECTED_TOTAL == 210
    return r_point, q_point


def pick(stream, offset, stride, shift):
    ln = len(stream)
    picked = bytes((stream[(offset + stride * i) % ln] + shift) & 0xFF
                   for i in range(32))
    return int.from_bytes(picked, "big") % N


def rot13(text):
    out = []
    for ch in text:
        if "a" <= ch <= "z":
            out.append(chr((ord(ch) - 97 + 13) % 26 + 97))
        elif "A" <= ch <= "Z":
            out.append(chr((ord(ch) - 65 + 13) % 26 + 65))
        else:
            out.append(ch)
    return "".join(out)


def atbash(text):
    out = []
    for ch in text:
        if "a" <= ch <= "z":
            out.append(chr(122 - (ord(ch) - 97)))
        elif "A" <= ch <= "Z":
            out.append(chr(90 - (ord(ch) - 65)))
        else:
            out.append(ch)
    return "".join(out)


def meta_transforms():
    forms = []
    for rev in (False, True):
        for rot in (False, True):
            for atb in (False, True):
                text = META
                if rev:
                    text = text[::-1]
                if rot:
                    text = rot13(text)
                if atb:
                    text = atbash(text)
                forms.append(text)
    assert len(forms) == 8
    return forms


def main():
    t0 = time.time()
    r_point, q_point = anchors()
    print("anchor_ok=True")
    print("routes_tried=%d wap2_offsets=40..120 step5" % len(ROUTES))
    print("thread_posts_total=121 author_pages3_7=%d new_author=%d "
          "msg_identified=%d" % (
              len(AUTHOR_PAGES_3_7),
              sum(1 for p in AUTHOR_PAGES_3_7 if p[5]),
              sum(1 for p in AUTHOR_PAGES_3_7 if p[2] != 0)))
    print("quoted_context=KarTonP reply74 2026-09-12 two-clues "
          "sentence; third=meta-clue phrase third step clue")
    print("context_rows=%d" % len(CONTEXT))

    candidates = {}

    def add(family, scalar):
        if scalar == 0:
            return
        if scalar not in candidates:
            candidates[scalar] = family

    generated = 0
    for _name, stream in STREAMS:
        for offset in NEW_NUMBERS:
            for stride in STRIDES:
                for shift in SHIFTS:
                    generated += 1
                    add("recovered_number_grid",
                        pick(stream, offset, stride, shift))
    assert generated == EXPECTED_A

    gen_b = 0
    for text in meta_transforms():
        values = [ord(ch.lower()) - 96 for ch in text]
        assert len(values) == 16
        assert all(1 <= v <= 26 for v in values)
        for mode in (0, 1, 2):
            if mode == 0:
                positions = [v for v in values]
            elif mode == 1:
                positions = [v + 230 for v in values]
            else:
                positions = [257 - v for v in values]
            stream = bytes(BY_POS[p][2][0] & 0xFF for p in positions)
            assert len(stream) == 16
            for form in (stream, stream[::-1]):
                gen_b += 1
                padded = form + bytes(16)
                add("metaclue_three_op_indices",
                    int.from_bytes(padded, "big") % N)
    assert gen_b == EXPECTED_B
    total_generated = generated + gen_b
    assert total_generated == EXPECTED_TOTAL
    assert len(candidates) <= EXPECTED_TOTAL

    hits = 0
    for scalar, family in candidates.items():
        point = oracle.mul_jac(scalar)
        if point is not None and point[0] % N == R_REAL:
            hits += 1
            print("HIT family=%s role=k" % family)
        if oracle.is_hit(scalar):
            hits += 1
            print("HIT family=%s role=d" % family)
        c_point = oracle.mul_jac(scalar, r_point)
        if c_point is not None and c_point == q_point:
            hits += 1
            print("HIT family=%s role=c_ratio" % family)
    print("generated=%d unique=%d hits=%d" % (
        total_generated, len(candidates), hits))
    print("elapsed=%.1fs" % (time.time() - t0))
    return 0


if __name__ == "__main__":
    sys.exit(main())
