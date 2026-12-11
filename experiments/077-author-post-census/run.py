#!/usr/bin/env python3
"""Seat 077 (Batch 08) - complete obtainable author-post census.

Census scope, stated honestly: every kTimesG post in the Phy thread
(topic 5584952) that the obtainable record carries - the agntn hint
record (18 official hints over 14 msg-identified posts plus the
2026-09-23 post), thread pages 1-2 read directly, HINTS.md - plus
the second-hand deleted shuffle/rotate post, plus every obtainable
kTimesG post around the prior 80-bit challenge (topic 1306983) and
one sarcastic prior-thread post. Thread pages 3-7 would not render
past the header in text fetch on 2026-12-11 (7 pages, self-moderated,
3 posts by 2+ users deleted), so non-hint author posts there, and
any post after 2026-11-18, are explicitly NOT censused; the census
is complete over the obtainable record, not proven complete over
the thread. The author was not contacted.

Labels: CLAIM = author statement as recorded; SECOND-HAND = deleted
post reported by SecretAdmirere; SOURCE = secondary record
(agntn / writteninbitcoin) for prior-thread posts whose text was
not directly fetched; INFERENCE is kept in FINDINGS.md, not here.

Candidate grid (pre-registered in FINDINGS.md): census numbers as
offsets / strides / byte-shifts / multipliers over core low-byte
streams (full/arm, first-codepoint and all-codepoint). Seat 065
used headline/date numbers only; seat 049 used author constants as
affine multipliers over 4 fixed bases. This seat's new content is
the full census parameter set (incl. 3, 4, 8, 20, 28, 39, 40, 97,
112, 130 and emoji low bytes) in stride/shift/multiplier roles
over window bases. Generated 9160, asserted; unique asserted
under 25000; one mul_jac per unique scalar, checked as k
(x mod n == r, z-free) and as d (target pubkey). A hit prints HIT
plus family only - never the scalar. No local execution was
performed (CI-only law); counts are exact by construction.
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

# Census rows: (scope, date, msg_id_or_0, label, numbers, emoji_cps,
# key_phrase). Numbers are explicit numerals / counted quantities in
# the post as recorded; dates themselves are in the date field.
POSTS = (
    ("phy", "2026-06-05", 66802369, "CLAIM", (2, 2026, 6, 5, 2022, 17),
     (), "no loose ends, no hashing"),
    ("phy", "2026-06-21", 66860784, "CLAIM", (2,),
     (), "missing char in the second code; prize as of today; "
         "direct and indirect clues; password's already mentioned"),
    ("phy", "2026-06-29", 66888088, "CLAIM", (),
     (), "Congrats on decoding the puzzle hint. But it's not the "
         "missing char."),
    ("phy", "2026-07-23", 66971742, "CLAIM", (8,),
     (), "hints are already inside-out; stuck at the ASCII 8 cat "
         "incident"),
    ("phy", "2026-07-29", 66991304, "CLAIM", (3,),
     (), "cat created the J incident; 3 days to create and "
         "validate; data speaks for itself; no Kangaroo hinted"),
    ("phy", "2026-08-13", 67040416, "CLAIM", (),
     (), "Why would you think the address is wrong, since the "
         "signature verifies?"),
    ("phy", "2026-08-17", 0, "SECOND-HAND", (9,),
     (0x1F500, 0x1F504), "deleted: shuffle + rotate/repeat emoji "
         "reply to small-s (9 bytes) observation"),
    ("phy", "2026-08-22", 67070333, "CLAIM", (97,),
     (), "97% of the recoloring; easier precise normalization than "
         "grayscale-to-tone if overall observations are made"),
    ("phy", "2026-08-28", 67090189, "CLAIM", (),
     (), "extra LF cannot be fixed; stop DMs and LLM essays; "
         "everything required is in the first post; much easier "
         "than anticipated; already gave too many hints"),
    ("phy", "2026-09-05", 67116131, "CLAIM", (),
     (), "meta-clue gvonys fhelucrM kbZ to wake up or confuse "
         "LLMs"),
    ("phy", "2026-09-06", 67117836, "CLAIM", (),
     (), "no useless information added; LLMs cannot deduct plain "
         "sight"),
    ("phy", "2026-09-07", 67122008, "CLAIM", (),
     (), "only if you already know image was redrawn and requires "
         "to test the skin-tone to fix the image"),
    ("phy", "2026-09-15", 67146555, "CLAIM", (3, 4),
     (), "The third one helps as well; clues already in the "
         "puzzle; smart approach finds solution in 4 milliseconds"),
    ("phy", "2026-09-23", 0, "CLAIM", (),
     (), "This is a hint."),
    ("phy", "2026-10-07", 67218400, "CLAIM", (),
     (0x1FAEB,), "So what does everyone think about the cracking "
         "face emoji? (named, glyph not posted)"),
    ("phy", "2026-11-18", 67359054, "CLAIM", (),
     (0x1F914, 0x1F4E6), "nothing weird to assume; logical and "
         "self-contained; think out of the box emoji; no longer "
         "worried difficulty was extreme (secondary paraphrase)"),
    ("prior", "2024-09-27", 0, "CLAIM", (130, 32, 112, 256, 0),
     (), "sarcastic bits-thread post: 130 parts, reduce to 32, "
         "divide by zero, base 112, split circle in 256"),
    ("prior", "2024-10-16", 64639847, "SOURCE", (80, 24),
     (), "80-bit challenge announced; 0.005 BTC; NOT for you if "
         "you argue it is not 80-bit secure"),
    ("prior", "2024-10-31", 0, "SOURCE", (20,),
     (), "prize address shown early; wait about 20 hours"),
    ("prior", "2024-11-01", 64691846, "SOURCE", (80, 511, 361, 20, 28),
     (), "range post 00:01:53 UTC; min/max 511-bit, 80 unknown "
         "bits at shift 361; SHA-256 commitment to solving steps; "
         "wait 20 to 28 hours"),
    ("prior", "2024-11-02", 64695204, "SOURCE", (39, 40, 80),
     (), "disappointed spend sat 39 minutes; with a real 80-bit "
         "puzzle nobody gets 40"),
    ("prior", "2024-11-03", 64696210, "SOURCE", (1, 1),
     (), "one addition (sub) and one multiplication in the EC "
         "group switch internal subinterval to sequential interval"),
    ("prior", "2024-11-03", 0, "SOURCE", (361,),
     (), "solving steps published, matching earlier hash; shift "
         "361 in last lines"),
    ("prior", "2024-11-04", 0, "SOURCE", (),
     (), "generation script posted (text not retrieved)"),
)

OFFSETS = (2, 3, 4, 8, 17, 20, 28, 32, 39, 40, 80, 97, 112, 130,
           256, 361, 511)
STRIDES = (2, 3, 4, 8, 17, 39, 80, 97)
SHIFTS = (0, 3, 8, 97, 235)
MULTIPLIERS = (3, 4, 8, 17, 39, 80, 97, 112, 130, 361, 511)
ADDS = (0, 8, 97)
EMOJI_OFFSETS = (0, 4, 20, 230, 235)
EMOJI_STRIDES = (4, 20, 235)
EMOJI_SHIFTS = (0, 235)
EXPECTED_A = 5 * 17 * 8 * 5
EXPECTED_B = 5 * 17 * 22 * 3
EXPECTED_D = 5 * 5 * 3 * 2
EXPECTED_TOTAL = EXPECTED_A + EXPECTED_B + EXPECTED_D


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


def all_bytes(rows):
    return bytes(cp & 0xFF for r in rows for cp in r[2])


STREAMS = (("full_first", first_bytes(ROWS)),
           ("armA_first", first_bytes(ARM_A)),
           ("armB_first", first_bytes(ARM_B)),
           ("full_all", all_bytes(ROWS)),
           ("armA_all", all_bytes(ARM_A)))


def on_curve_body(body):
    x = int.from_bytes(body, "big")
    if x >= P:
        return False
    y2 = (pow(x, 3, P) + 7) % P
    y = pow(y2, (P + 1) // 4, P)
    return (y * y) % P == y2


def census_numbers():
    nums = set()
    for post in POSTS:
        nums.update(post[4])
    return nums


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
    # Cracking face absent; its Emoji 17 neighbours present.
    all_cps = set(cp for r in ROWS for cp in r[2])
    assert 0x1FAEB not in all_cps
    assert 0x1FAE8 in all_cps and 0x1FAEA in all_cps
    # Census shape.
    assert len(POSTS) == 24
    assert sum(1 for p in POSTS if p[0] == "phy") == 16
    assert sum(1 for p in POSTS if p[0] == "prior") == 8
    assert sum(1 for p in POSTS if p[3] == "SECOND-HAND") == 1
    assert sum(1 for p in POSTS if p[2] != 0) == 18
    nums = census_numbers()
    for group in (OFFSETS, STRIDES, MULTIPLIERS):
        for v in group:
            assert v in nums, v
    for v in SHIFTS + ADDS:
        assert v == 0 or v == 235 or v in nums, v
    # Emoji low bytes are derived, labelled as such.
    lows = set(cp & 0xFF for p in POSTS for cp in p[5])
    assert lows == set(EMOJI_OFFSETS)
    assert EXPECTED_TOTAL == 9160
    assert EXPECTED_TOTAL < 25000
    return True


def pick(stream, offset, stride, shift):
    ln = len(stream)
    picked = bytes((stream[(offset + stride * i) % ln] + shift) & 0xFF
                   for i in range(32))
    return int.from_bytes(picked, "big") % N


def main():
    t0 = time.time()
    assert anchors()
    nums = census_numbers()
    print("anchor_ok=True")
    print("posts_censused=%d phy=%d prior=%d second_hand=%d "
          "msg_identified=%d" % (
              len(POSTS),
              sum(1 for p in POSTS if p[0] == "phy"),
              sum(1 for p in POSTS if p[0] == "prior"),
              sum(1 for p in POSTS if p[3] == "SECOND-HAND"),
              sum(1 for p in POSTS if p[2] != 0)))
    print("census_numbers_distinct=%d values=%s" % (
        len(nums), ",".join(str(v) for v in sorted(nums))))
    print("cracking_face_in_transcription=False neighbours_"
          "1FAE8_1FAEA_present=True context=OPEN")

    candidates = {}

    def add(family, scalar):
        if scalar == 0:
            return
        if scalar not in candidates:
            candidates[scalar] = family

    generated = 0
    for _name, stream in STREAMS:
        for offset in OFFSETS:
            for stride in STRIDES:
                for shift in SHIFTS:
                    generated += 1
                    add("census_stride_shift",
                        pick(stream, offset, stride, shift))
    assert generated == EXPECTED_A
    gen_b = 0
    for _name, stream in STREAMS:
        for offset in OFFSETS:
            base = pick(stream, offset, 1, 0)
            for mult in MULTIPLIERS:
                for form in (mult, pow(mult, -1, N)):
                    for addend in ADDS:
                        gen_b += 1
                        add("census_window_multiplier",
                            (base * form + addend) % N)
    assert gen_b == EXPECTED_B
    gen_d = 0
    for _name, stream in STREAMS:
        for offset in EMOJI_OFFSETS:
            for stride in EMOJI_STRIDES:
                for shift in EMOJI_SHIFTS:
                    gen_d += 1
                    add("emoji_lowbyte_params",
                        pick(stream, offset, stride, shift))
    assert gen_d == EXPECTED_D
    total_generated = generated + gen_b + gen_d
    assert total_generated == EXPECTED_TOTAL
    assert len(candidates) < 25000

    hits = 0
    target = oracle.TARGET_PUBKEY
    for scalar, family in candidates.items():
        point = oracle.mul_jac(scalar)
        if point is not None and point[0] % N == R_REAL:
            hits += 1
            print("HIT family=%s role=k" % family)
        if point is not None and oracle.compress(point) == target:
            hits += 1
            print("HIT family=%s role=d" % family)
    print("generated=%d unique=%d oracle_muls=%d hits=%d" % (
        total_generated, len(candidates), len(candidates), hits))
    print("elapsed=%.1fs" % (time.time() - t0))
    return 0


if __name__ == "__main__":
    sys.exit(main())
