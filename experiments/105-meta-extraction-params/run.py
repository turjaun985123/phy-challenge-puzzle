#!/usr/bin/env python3
"""Seat 105 (Batch 11) - meta phrase as extraction parameters.

Mission: treat 'gvonys fhelucrM kbZ' not as a cipher to decode
(seats 008/019 closed that) but as a parameter source, per seat
091's recovered context: the phrase provides three clues about
the steps to take. Letter values (a1z26 / a0z25 / ASCII /
ASCII-64), distinct-letter ranks, letter differences, word
lengths, and capital positions are used as starts, steps,
strides, counts, shifts, and selectors over the 256-emoji
transcription (experiments/002) and the signed text
(tools/oracle.py SIGNED_TEXT). Every unique extracted scalar is
checked in three roles: k (x(kG) mod n == r), d (point == Q),
and c (c*R == Q, the c-ratio role from seat 091).

Correction recorded: the phrase is 6-8-3 = 17 letters, not
6-7-3 = 16 as seats 008/019 (and this seat's brief) stated.
Both triples are gridded as parameters, so the brief's grid is
covered and the true lengths are covered too.

No hashing of candidates. A hit prints HIT + family/role only,
never the scalar. No local execution was performed (CI-only
law); counts are exact by construction and asserted.
"""
import csv
import itertools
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

META_WORDS = ("gvonys", "fhelucrM", "kbZ")
META = "".join(META_WORDS)
LOWER = META.lower()

A1 = [ord(ch) - 96 for ch in LOWER]
A0 = [v - 1 for v in A1]
ASCII = [ord(ch) for ch in META]
ASCII64 = [v - 64 for v in ASCII]
SORTED_LETTERS = sorted(set(LOWER))
RANK = [SORTED_LETTERS.index(ch) + 1 for ch in LOWER]
RANK_REV = [18 - v for v in RANK]
DIFF_MOD = [(A1[i + 1] - A1[i]) % 26 for i in range(len(A1) - 1)]
ABSDIFF = [abs(A1[i + 1] - A1[i]) for i in range(len(A1) - 1)]
WORDLEN_PER_LETTER = [6] * 6 + [8] * 8 + [3] * 3

SEQS = (
    ("a1z26", A1),
    ("a0z25", A0),
    ("ascii", ASCII),
    ("ascii_minus64", ASCII64),
    ("rank_sorted", RANK),
    ("rank_rev", RANK_REV),
    ("diff_mod26", DIFF_MOD),
    ("absdiff", ABSDIFF),
    ("wordlen_per_letter", WORDLEN_PER_LETTER),
)
SEQ_BY_NAME = dict(SEQS)
CORE_SEQS = ("a1z26", "ascii", "rank_sorted")
SHIFT_SEQS = ("a1z26", "ascii", "rank_sorted")

CAPITAL_IDX0 = [i for i, ch in enumerate(META) if ch.isupper()]
CAPITAL_POS1 = [i + 1 for i in CAPITAL_IDX0]
WORDLEN_ACTUAL = tuple(len(w) for w in META_WORDS)
WORDLEN_BRIEF = (6, 7, 3)
TRIPLES = (list(itertools.permutations(WORDLEN_ACTUAL))
           + list(itertools.permutations(WORDLEN_BRIEF)))

F4_STARTS = (0, 2, 7, 13, 14, 16, 17, 77, 90)
F5_STARTS = (2, 7, 13, 14, 16, 17, 77, 90)
F5_STEPS = (2, 3, 8, 13, 14, 17, 26, 77, 90)
F5_SHIFTS = (0, 13, 26)
F3_STEPS = (3, 6, 7, 8)
F3_COUNTS = (3, 6, 7, 8, 13, 17, 26)
F7_STRIDES = (1, 8)

EXPECTED = {
    "selector_positions": 6 * 9 * 2 * 2 * 4,
    "start_step_stride": 6 * 3 * 17 * 17,
    "start_step_count": 6 * 17 * 4 * 7,
    "wordlen_triples": 6 * 12 * 9 * 2,
    "capital_grid": 6 * 8 * 9 * 3,
    "walk_variable_steps": 6 * 9 * 4 * 2 * 2,
    "segment_shift_xor": 6 * 17 * 2 * 3 * 3,
}
EXPECTED_TOTAL = sum(EXPECTED.values())
UNIQUE_CAP = 20000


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


TEXT_BYTES = oracle.SIGNED_TEXT.encode("utf-8")
TEXT_ALPHA = bytes(ord(ch) for ch in oracle.SIGNED_TEXT.lower()
                   if "a" <= ch <= "z")
STREAMS = (
    ("emoji_full_first", first_bytes(ROWS)),
    ("emoji_armA_first", first_bytes(ARM_A)),
    ("emoji_armB_first", first_bytes(ARM_B)),
    ("emoji_all_low", bytes(cp & 0xFF for r in ROWS for cp in r[2])),
    ("text_bytes", TEXT_BYTES),
    ("text_alpha_lower", TEXT_ALPHA),
)


def on_curve_body(body):
    x = int.from_bytes(body, "big")
    if x >= P:
        return False
    y2 = (pow(x, 3, P) + 7) % P
    y = pow(y2, (P + 1) // 4, P)
    return (y * y) % P == y2


def anchors():
    # Phrase shape: actual lengths 6-8-3, brief triple also gridded.
    assert WORDLEN_ACTUAL == (6, 8, 3)
    assert len(META) == 17
    assert len(set(LOWER)) == 17
    assert SORTED_LETTERS == list("bcefghklmnorsuvyz")
    assert CAPITAL_IDX0 == [13, 16]
    assert CAPITAL_POS1 == [14, 17]
    assert [META[i] for i in CAPITAL_IDX0] == ["M", "Z"]
    assert A1 == [7, 22, 15, 14, 25, 19, 6, 8, 5, 12, 21, 3, 18,
                  13, 11, 2, 26]
    assert ASCII == [103, 118, 111, 110, 121, 115, 102, 104, 101,
                     108, 117, 99, 114, 77, 107, 98, 90]
    assert RANK == [5, 15, 11, 10, 16, 13, 4, 6, 3, 8, 14, 2, 12,
                    9, 7, 1, 17]
    assert sorted(RANK) == list(range(1, 18))
    assert DIFF_MOD == [15, 19, 25, 11, 20, 13, 2, 23, 7, 9, 8,
                        15, 21, 24, 17, 24]
    assert ABSDIFF == [15, 7, 1, 11, 6, 13, 2, 3, 7, 9, 18, 15,
                       5, 2, 9, 24]
    assert len(SEQS) == 9
    assert [len(s) for _n, s in SEQS] == [17, 17, 17, 17, 17, 17,
                                          16, 16, 17]
    assert len(TRIPLES) == 12 and len(set(TRIPLES)) == 12
    assert WORDLEN_ACTUAL in TRIPLES and WORDLEN_BRIEF in TRIPLES
    # Proven s -> H pipeline (seat 003) validates transcription read.
    assert HEADER == 39
    assert len(S_BYTES) == 9
    assert all(b % 2 == 1 for b in S_BYTES)
    assert SEL == [11, 41, 43, 91, 137, 161, 171, 177, 217]
    assert all(BY_POS[p][1] == "A" for p in SEL)
    assert len(ARM_A) == 128 and len(ARM_B) == 128
    body = bytes(cp & 0xFF for p in SEL for cp in BY_POS[p][2])
    assert body == H_BODY
    assert on_curve_body(H_BODY)
    # Streams.
    assert len(STREAMS) == 6
    assert [len(s) for _n, s in STREAMS[:3]] == [256, 128, 128]
    assert len(STREAMS[3][1]) > 256
    assert len(TEXT_BYTES) > 500
    assert len(TEXT_ALPHA) > 400
    # Oracle / R / Q anchors.
    assert oracle.mul_jac(1) == oracle.G
    assert not oracle.is_hit(1)
    r_point = oracle.decompress(bytes([2]) + R_REAL.to_bytes(32, "big"))
    assert r_point[0] == R_REAL
    assert oracle.mul_jac(1, r_point) == r_point
    q_point = oracle.decompress(oracle.TARGET_PUBKEY)
    assert oracle.compress(q_point) == oracle.TARGET_PUBKEY
    assert q_point != r_point
    assert EXPECTED_TOTAL == 14214
    assert EXPECTED_TOTAL <= UNIQUE_CAP
    return r_point, q_point


def repeat32(raw):
    assert 1 <= len(raw) <= 32
    return (raw * ((32 // len(raw)) + 1))[:32]


def main():
    t0 = time.time()
    r_point, q_point = anchors()
    print("anchor_ok=True")
    print("meta_words=gvonys/fhelucrM/kbZ lengths_actual=6-8-3 "
          "lengths_brief=6-7-3 letters=17 distinct=17 "
          "capitals_idx0=13,16 capitals_pos1=14,17")
    for name, stream in STREAMS:
        print("stream %s len=%d" % (name, len(stream)))

    candidates = {}
    generated = dict((name, 0) for name in EXPECTED)
    new_unique = dict((name, 0) for name in EXPECTED)
    skipped_zero = [0]

    def add(family, raw32):
        assert len(raw32) == 32
        generated[family] += 1
        scalar = int.from_bytes(raw32, "big") % N
        if scalar == 0:
            skipped_zero[0] += 1
            return
        if scalar not in candidates:
            candidates[scalar] = family
            new_unique[family] += 1

    # F1: sequence values as selector positions into each stream.
    for _sname, stream in STREAMS:
        ln = len(stream)
        for _qname, seq in SEQS:
            for offset in (0, -1):
                for mirror in (False, True):
                    raw = bytearray()
                    for v in seq:
                        pos = (v + offset) % ln
                        if mirror:
                            pos = ln - 1 - pos
                        raw.append(stream[pos])
                    raw = bytes(raw)
                    forms = (repeat32(raw),
                             raw + bytes(32 - len(raw)),
                             bytes(32 - len(raw)) + raw,
                             repeat32(raw[::-1]))
                    for form in forms:
                        add("selector_positions", form)

    # F2: letter value as start, letter value as step/stride.
    for _sname, stream in STREAMS:
        ln = len(stream)
        for qname in CORE_SEQS:
            seq = SEQ_BY_NAME[qname]
            for start in seq:
                for step in seq:
                    raw = bytes(stream[(start + step * t) % ln]
                                for t in range(32))
                    add("start_step_stride", raw)

    # F3: a1z26 start, word-length step, count then repeat-expand.
    for _sname, stream in STREAMS:
        ln = len(stream)
        for start in A1:
            for step in F3_STEPS:
                for count in F3_COUNTS:
                    raw = bytes(stream[(start + step * t) % ln]
                                for t in range(count))
                    add("start_step_count", repeat32(raw))

    # F4: word-length triples (actual 6-8-3 and brief 6-7-3, all
    # permutations) as stride / shift-or-xor / offset adjustment,
    # from capital-derived starts.
    for _sname, stream in STREAMS:
        ln = len(stream)
        for triple in TRIPLES:
            for start in F4_STARTS:
                raw = bytes((stream[(start + triple[2]
                                      + triple[0] * t) % ln]
                             + triple[1]) & 0xFF for t in range(32))
                add("wordlen_triples", raw)
                raw = bytes(stream[(start - triple[2]
                                     + triple[0] * t) % ln]
                            ^ triple[1] for t in range(32))
                add("wordlen_triples", raw)

    # F5: capital positions/values grid: start x step x byte shift.
    for _sname, stream in STREAMS:
        ln = len(stream)
        for start in F5_STARTS:
            for step in F5_STEPS:
                for shift in F5_SHIFTS:
                    raw = bytes((stream[(start + step * t) % ln]
                                 + shift) & 0xFF for t in range(32))
                    add("capital_grid", raw)

    # F6: variable-step walk; successive sequence values (incl.
    # letter differences) advance the read position each byte.
    for _sname, stream in STREAMS:
        ln = len(stream)
        for _qname, seq in SEQS:
            for start in (0, 13, 16, seq[0]):
                for direction in (1, -1):
                    for add_seq in (False, True):
                        pos = start
                        raw = bytearray()
                        for t in range(32):
                            b = stream[pos % ln]
                            if add_seq:
                                b = (b + seq[t % len(seq)]) & 0xFF
                            raw.append(b)
                            pos += direction * seq[t % len(seq)]
                        add("walk_variable_steps", bytes(raw))

    # F7: segment read at a1z26 start / stride 1 or 8, bytewise
    # add/xor/subtract of a cycled parameter sequence.
    for _sname, stream in STREAMS:
        ln = len(stream)
        for start in A1:
            for stride in F7_STRIDES:
                seg = [stream[(start + stride * t) % ln]
                       for t in range(32)]
                for qname in SHIFT_SEQS:
                    seq = SEQ_BY_NAME[qname]
                    for op in (0, 1, 2):
                        if op == 0:
                            raw = bytes((seg[t] + seq[t % len(seq)])
                                        & 0xFF for t in range(32))
                        elif op == 1:
                            raw = bytes(seg[t] ^ (seq[t % len(seq)]
                                                  & 0xFF)
                                        for t in range(32))
                        else:
                            raw = bytes((seg[t] - seq[t % len(seq)])
                                        & 0xFF for t in range(32))
                        add("segment_shift_xor", raw)

    for name in EXPECTED:
        assert generated[name] == EXPECTED[name], name
    total_generated = sum(generated.values())
    assert total_generated == EXPECTED_TOTAL
    assert len(candidates) <= UNIQUE_CAP
    assert len(candidates) + skipped_zero[0] <= total_generated
    for name in EXPECTED:
        print("family %s generated=%d new_unique=%d"
              % (name, generated[name], new_unique[name]))
    print("generated=%d unique=%d duplicates=%d skipped_zero=%d"
          % (total_generated, len(candidates),
             total_generated - len(candidates) - skipped_zero[0],
             skipped_zero[0]))

    hits = {"k": 0, "d": 0, "c": 0}
    for scalar, family in candidates.items():
        point = oracle.mul_jac(scalar)
        if point is not None and point[0] % N == R_REAL:
            hits["k"] += 1
            print("HIT family=%s role=k" % family)
        if point is not None and point == q_point:
            assert oracle.is_hit(scalar)
            hits["d"] += 1
            print("HIT family=%s role=d" % family)
        c_point = oracle.mul_jac(scalar, r_point)
        if c_point is not None and c_point == q_point:
            hits["c"] += 1
            print("HIT family=%s role=c" % family)
    total_hits = hits["k"] + hits["d"] + hits["c"]
    print("hits_k=%d hits_d=%d hits_c=%d hits=%d"
          % (hits["k"], hits["d"], hits["c"], total_hits))
    print("oracle_muls=%d elapsed=%.1fs"
          % (2 * len(candidates), time.time() - t0))
    return 0


if __name__ == "__main__":
    sys.exit(main())
