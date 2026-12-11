#!/usr/bin/env python3
"""Seat 065 (Batch 07) - headline/date numbers as extraction parameters.

Pre-registered grid (fixed in FINDINGS.md before any CI run; seat 060
ranked this lane fifth in Batch 07 and required pre-registration, or
it is grinding). Seat 040 killed headline/date bytes as pads and
constants; this seat tests the different role seat 060 named: the
numbers themselves as start / step / count / rotation parameters of
low-byte extraction from the transcription.

Number provenance, all as actually printed in PUZZLE.md:
  signed headline/date: 2026/06/05, "since 2022", separator of 17
    equals signs, P2P (the 2);
  image section: 256 grey emojis (256 bits = 32 bytes is the count
    level derived from it);
  first-post timestamp in the PUZZLE.md heading: 19:15:46 (secondary
    provenance - it is post metadata, not signed text, and is
    labelled as such wherever used).
Leading zeros of 06/05 are lost in integer parameters and preserved
only in the digit-walk family, where 0 is a literal zero step.

Streams (draw order, codepoint low bytes, modifiers included - the
seat 003 encoding): full_first (256), armA_first (128),
full_all (815), armA_all (416). Lengths are the seat 026 census.

Family param_grid, full cross product, no pruning:
  4 streams x 9 starts x 7 steps x 2 signs x 3 counts x 5 rotations
  = 7560 generated.
  starts (raw, taken mod stream length):
    5, 6, 15, 17, 19, 46, 256, 2022, 2026
  steps (raw, signed, taken mod stream length):
    2, 5, 6, 15, 17, 19, 46
  counts (bytes picked, wrapping): 17, 32, 46
  rotations: bit-rotate-left of the picked integer within
    8*count bits by 0 (labelled no-rotation control level),
    5, 6, 17, 46; scalar is the rotated value mod n.
  Picks are collect-then-step: byte i is at
  (start + sign*step*i) mod stream_length, read big-endian.

Family digit_walk:
  4 streams x 9 starts x 2 signs x 4 digit sequences x 2 offsets
  x 2 rotations = 1152 generated.
  Digit sequences cycle as variable steps, collect-then-step,
  32 bytes picked: 20260605, 2022, 0605, 191546. Offset is +0
  (literal digits, zero step repeats a byte) or +1 (no stall).
  Rotations 0 and 17 bits within 256 bits.

Total generated 8712, asserted before the loops run. Every unique
scalar gets one oracle.mul_jac, checked as k (x mod n == r, z-free)
and as d (compressed point == target pubkey). A hit prints HIT plus
family only - never the scalar, never the parameters that would
reconstruct it. Deterministic, pure stdlib, exit 0. No local
execution was performed (CI-only law); counts are exact by
construction and the verdict is whatever CI prints.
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

STARTS = (5, 6, 15, 17, 19, 46, 256, 2022, 2026)
STEPS = (2, 5, 6, 15, 17, 19, 46)
SIGNS = (1, -1)
COUNTS = (17, 32, 46)
ROTATIONS = (0, 5, 6, 17, 46)
DIGIT_SEQS = ((2, 0, 2, 6, 0, 6, 0, 5),
              (2, 0, 2, 2),
              (0, 6, 0, 5),
              (1, 9, 1, 5, 4, 6))
DIGIT_OFFSETS = (0, 1)
DIGIT_ROTATIONS = (0, 17)
EXPECTED_PARAM = 4 * 9 * 7 * 2 * 3 * 5
EXPECTED_DIGIT = 4 * 9 * 2 * 4 * 2 * 2
EXPECTED_TOTAL = EXPECTED_PARAM + EXPECTED_DIGIT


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
           ("full_all", all_bytes(ROWS)),
           ("armA_all", all_bytes(ARM_A)))
EXPECTED_LENGTHS = {"full_first": 256, "armA_first": 128,
                    "full_all": 815, "armA_all": 416}


def on_curve_body(body):
    x = int.from_bytes(body, "big")
    if x >= P:
        return False
    y2 = (pow(x, 3, P) + 7) % P
    y = pow(y2, (P + 1) // 4, P)
    return (y * y) % P == y2


def read_text(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return f.read()


def anchors():
    puzzle = read_text("PUZZLE.md")
    seat060 = read_text(os.path.join(
        "experiments", "060-synthesis-batch07", "FINDINGS.md"))
    assert HEADER == 39
    assert all(b % 2 == 1 for b in S_BYTES), "s bytes all odd"
    assert len(set(S_BYTES)) == 9
    assert SEL == [11, 41, 43, 91, 137, 161, 171, 177, 217]
    assert all_bytes([BY_POS[p] for p in SEL]) == H_BODY
    assert on_curve_body(H_BODY), "H on curve"
    assert oracle.compress(oracle.mul_jac(1)) == bytes.fromhex(
        "0279be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798")
    assert len(ARM_A) == 128 and len(ARM_B) == 128
    assert all(BY_POS[p][1] == "A" for p in SEL), "sel9 all arm A"
    for name, stream in STREAMS:
        assert len(stream) == EXPECTED_LENGTHS[name], name
        starts = [raw % len(stream) for raw in STARTS]
        assert len(set(starts)) == len(STARTS), name
    # Number provenance: every parameter source string is in PUZZLE.md.
    for needle in ("2026/06/05", "since 2022", "256 grey emojis",
                   "19:15:46", "P2P", "================="):
        assert needle in puzzle, needle
    assert "065" in seat060 and "Headline/date parameter grid" in seat060
    assert EXPECTED_PARAM == 7560
    assert EXPECTED_DIGIT == 1152
    assert EXPECTED_TOTAL == 8712
    assert EXPECTED_TOTAL <= 9000, "oracle mul cap"
    print("anchor_ok=True sel=%s grid_total=%d mul_cap=9000"
          % (",".join(str(p) for p in SEL), EXPECTED_TOTAL))
    for name, stream in STREAMS:
        print("stream=%s length=%d" % (name, len(stream)))


STATS = {}
SEEN = set()
HITS = 0
MULS = 0
SKIPPED_ZERO = 0


def check(family, value):
    global HITS, MULS, SKIPPED_ZERO
    entry = STATS.setdefault(family, [0, 0, 0])
    entry[0] += 1
    value %= N
    if value == 0:
        SKIPPED_ZERO += 1
        return
    if value in SEEN:
        return
    SEEN.add(value)
    entry[1] += 1
    MULS += 1
    point = oracle.mul_jac(value)
    is_k = (point[0] % N) == R_REAL
    is_d = oracle.compress(point) == oracle.TARGET_PUBKEY
    if is_k or is_d:
        entry[2] += 1
        HITS += 1
        print("HIT family=%s as_k=%s as_d=%s" % (family, is_k, is_d))


def rol(value, bits, rot):
    rot %= bits
    if rot == 0:
        return value
    mask = (1 << bits) - 1
    return ((value << rot) | (value >> (bits - rot))) & mask


def family_param_grid():
    for _name, stream in STREAMS:
        length = len(stream)
        for start_raw in STARTS:
            start = start_raw % length
            for step_raw in STEPS:
                for sign in SIGNS:
                    step = sign * step_raw
                    for count in COUNTS:
                        picks = bytes(
                            stream[(start + step * i) % length]
                            for i in range(count))
                        value = int.from_bytes(picks, "big")
                        for rot in ROTATIONS:
                            check("param_grid",
                                  rol(value, 8 * count, rot))


def family_digit_walk():
    for _name, stream in STREAMS:
        length = len(stream)
        for start_raw in STARTS:
            start = start_raw % length
            for sign in SIGNS:
                for seq in DIGIT_SEQS:
                    for offset in DIGIT_OFFSETS:
                        pos = start
                        picks = bytearray()
                        for i in range(32):
                            picks.append(stream[pos])
                            step = seq[i % len(seq)] + offset
                            pos = (pos + sign * step) % length
                        value = int.from_bytes(bytes(picks), "big")
                        for rot in DIGIT_ROTATIONS:
                            check("digit_walk", rol(value, 256, rot))


def main():
    started = time.time()
    anchors()
    family_param_grid()
    family_digit_walk()
    total_gen = 0
    total_uniq = 0
    for family in sorted(STATS):
        gen, uniq, hits = STATS[family]
        total_gen += gen
        total_uniq += uniq
        print("family=%s generated=%d unique=%d hits=%d"
              % (family, gen, uniq, hits))
    assert STATS["param_grid"][0] == EXPECTED_PARAM
    assert STATS["digit_walk"][0] == EXPECTED_DIGIT
    assert total_gen == EXPECTED_TOTAL
    assert MULS == total_uniq
    assert MULS <= 9000
    print("total_generated=%d total_unique=%d oracle_muls=%d "
          "skipped_zero=%d hits=%d elapsed=%.2fs"
          % (total_gen, total_uniq, MULS, SKIPPED_ZERO, HITS,
             time.time() - started))
    if HITS:
        print("HIT")
    else:
        print("hits=0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
