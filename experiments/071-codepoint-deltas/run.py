#!/usr/bin/env python3
"""Seat 071 consecutive codepoint delta streams (Batch 08).

Ranked first for Batch 08 by seat 070: per-row value variants
(first-codepoint, last-codepoint, codepoint-sum low byte)
differenced consecutively mod 256 over full / arm / reversed
orders, cyclic and non-cyclic; every 32-byte window counted,
checked as k and d. Seat 009 listed codepoint sums/differences
as explicitly not covered; seat 013 read low-byte values, seat
037 byte-length gaps, seat 039 sorted-set gaps -- draw-order
consecutive differences were never read. Differential encoding
is also a natural "modular values" reading.

Families:
  delta_fwd_row   3 per-row values x 6 orders (full, full_rev,
                  armA, armA_rev, armB, armB_rev), forward
                  difference mod 256, cyclic + non-cyclic.
  delta_abs_row   same 3 values x 3 orders (full, armA, armB),
                  absolute difference. Reversed orders omitted
                  by exact equivalence: an abs-delta stream of a
                  reversed sequence is the reversed abs-delta
                  stream, whose BE/LE window scalar set equals
                  the original's under opposite endians.
  delta_fwd_flat  flattened all-codepoint low bytes x 6 orders
                  (full/armA/armB and exact sequence reversals),
                  forward difference mod 256, cyclic +
                  non-cyclic.

Equivalences that bound the space honestly:
  - Full-codepoint delta mod 256 equals low-byte delta mod 256,
    and codepoint-sum delta mod 256 equals sum-low-byte delta,
    so no separate full-width family exists at byte width.
  - Reverse difference (v[i] - v[i+1]) needs no family: the
    forward-delta stream of a reversed sequence is the negated
    forward deltas in reverse order, so its BE/LE window scalar
    set equals the reverse-difference stream's under opposite
    endians. Reversed orders therefore cover reverse difference.
  - Signed two's-complement byte difference is exactly the
    forward difference mod 256. Offset-binary (+128) is NOT
    covered; it is a named residual in FINDINGS.md.
  - Non-cyclic windows are a subset of cyclic wrap windows of
    the same sequence (cyclic starts 0..m-33 reproduce them),
    so they add generated count but no unique scalars.

Per stream: every 32-byte window (wrap-around starts for cyclic
streams) plus whole-stream exact forms, each BE and LE.
Generated counts are exact by construction and asserted:
per (value, order) pair with sequence length m, windows are
(m-32) non-cyclic + m cyclic, x2 endians, + 4 exact forms
(2 streams x BE/LE) = 4m-60.
  delta_fwd_row : 3 values x (4*1024 - 60*6)        = 11208
  delta_abs_row : 3 values x (4*512  - 60*3)        =  5604
  delta_fwd_flat: 1 stream  x (4*3260 - 60*6)       = 12680
  total generated                                   = 29492
Unique scalars are bounded by cyclic windows + exact forms:
  3*1024*2+72 + 3*512*2+36 + 3260*2+24 = 15868 (asserted).
Flattened lengths 815/416/399 are seat 013's CI-proven census,
re-asserted here as anchors.

Every unique candidate: one mul_jac, checked as k (x mod n == r,
z-free) and as d (compress == target). A hit prints HIT +
family only, never the scalar, never a WIF, never stream/offset
metadata. Deterministic, pure stdlib, exit 0 on a clean
negative. No local execution was performed (CI-only law);
counts are exact by construction.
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


def low_bytes(rows):
    return bytes(cp & 0xFF for r in rows for cp in r[2])


def on_curve_body(body):
    if len(body) != 32:
        return False
    x = int.from_bytes(body, "big")
    if x >= P:
        return False
    y2 = (pow(x, 3, P) + 7) % P
    y = pow(y2, (P + 1) // 4, P)
    return (y * y) % P == y2


def anchors():
    with open(os.path.join(ROOT, "ANALYSIS.md"),
              encoding="utf-8") as f:
        analysis = f.read()
    assert HEADER == 39
    assert all(b % 2 == 1 for b in S_BYTES), "s bytes all odd"
    assert len(set(S_BYTES)) == 9
    assert SEL == [11, 41, 43, 91, 137, 161, 171, 177, 217]
    assert low_bytes([BY_POS[p] for p in SEL]) == H_BODY
    assert on_curve_body(H_BODY), "H on curve"
    assert oracle.compress(oracle.mul_jac(1)) == bytes.fromhex(
        "0279be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798")
    assert len(ARM_A) == 128 and len(ARM_B) == 128
    assert all(BY_POS[p][1] == "A" for p in SEL), "sel9 all arm A"
    # Flattened codepoint census, CI-proven in seat 013.
    assert len(low_bytes(ROWS)) == 815
    assert len(low_bytes(ARM_A)) == 416
    assert len(low_bytes(ARM_B)) == 399
    # Batch 07 closure anchors, exact strings from ANALYSIS.md.
    for needle in ("Batch 07 results", "48840305795",
                   "H-selector iteration (070: 4,440/1,218)"):
        assert needle in analysis, needle
    print("anchor_ok=True sel=%s arms=128/128 flat=815/416/399 "
          "batch07_closed=True" % ",".join(str(p) for p in SEL))


STATS = {}
SEEN = set()
HITS_K = 0
HITS_D = 0
MULS = 0


def check(family, value):
    global HITS_K, HITS_D, MULS
    gen, uniq, hits_k, hits_d = STATS.get(family, (0, 0, 0, 0))
    gen += 1
    value %= N
    if value == 0 or value in SEEN:
        STATS[family] = (gen, uniq, hits_k, hits_d)
        return
    SEEN.add(value)
    uniq += 1
    MULS += 1
    point = oracle.mul_jac(value)
    is_k = (point[0] % N) == R_REAL
    is_d = oracle.compress(point) == oracle.TARGET_PUBKEY
    if is_k:
        hits_k += 1
        HITS_K += 1
    if is_d:
        hits_d += 1
        HITS_D += 1
    if is_k or is_d:
        print("HIT family=%s as_k=%s as_d=%s" % (family, is_k, is_d))
    STATS[family] = (gen, uniq, hits_k, hits_d)


def delta_stream(seq, mode, cyclic):
    m = len(seq)
    count = m if cyclic else m - 1
    out = []
    for i in range(count):
        cur = seq[i]
        nxt = seq[(i + 1) % m]
        if mode == "fwd":
            out.append((nxt - cur) & 0xFF)
        else:
            out.append(abs(nxt - cur) & 0xFF)
    return bytes(out)


def emit_stream(family, seq, mode, cyclic):
    stream = delta_stream(seq, mode, cyclic)
    if mode == "fwd" and cyclic:
        # Telescoping: cyclic forward deltas sum to 0 mod 256.
        assert sum(stream) % 256 == 0
    if mode == "fwd" and not cyclic:
        assert sum(stream) % 256 == (seq[-1] - seq[0]) & 0xFF
    length = len(stream)
    if cyclic:
        assert length == len(seq)
        starts = range(length)
    else:
        assert length == len(seq) - 1
        starts = range(length - 31)
    for s in starts:
        if cyclic:
            window = bytes(stream[(s + j) % length]
                           for j in range(32))
        else:
            window = stream[s:s + 32]
        assert len(window) == 32
        check(family, int.from_bytes(window, "big"))
        check(family, int.from_bytes(window, "little"))
    # Whole-stream exact forms.
    check(family, int.from_bytes(stream, "big"))
    check(family, int.from_bytes(stream, "little"))


def row_value_sequences():
    """3 values x 6 orders; returns list of (value_name, seq)."""
    orders = [ROWS, list(reversed(ROWS)),
              ARM_A, list(reversed(ARM_A)),
              ARM_B, list(reversed(ARM_B))]
    out = []
    for value_idx in range(3):
        for rows in orders:
            if value_idx == 0:
                seq = bytes(r[2][0] & 0xFF for r in rows)
            elif value_idx == 1:
                seq = bytes(r[2][-1] & 0xFF for r in rows)
            else:
                seq = bytes(sum(r[2]) & 0xFF for r in rows)
            out.append((value_idx, seq))
    return out


def family_delta_fwd_row():
    for _value_idx, seq in row_value_sequences():
        for cyclic in (False, True):
            emit_stream("delta_fwd_row", seq, "fwd", cyclic)


def family_delta_abs_row():
    # Orders full/armA/armB only: reversed abs streams are exact
    # reversals, same BE/LE scalar set (see module docstring).
    orders = [ROWS, ARM_A, ARM_B]
    for value_idx in range(3):
        for rows in orders:
            if value_idx == 0:
                seq = bytes(r[2][0] & 0xFF for r in rows)
            elif value_idx == 1:
                seq = bytes(r[2][-1] & 0xFF for r in rows)
            else:
                seq = bytes(sum(r[2]) & 0xFF for r in rows)
            for cyclic in (False, True):
                emit_stream("delta_abs_row", seq, "abs", cyclic)


def family_delta_fwd_flat():
    bases = [low_bytes(ROWS), low_bytes(ARM_A), low_bytes(ARM_B)]
    seqs = []
    for base in bases:
        seqs.append(base)
        seqs.append(base[::-1])
    assert [len(s) for s in seqs] == [815, 815, 416, 416, 399, 399]
    for seq in seqs:
        for cyclic in (False, True):
            emit_stream("delta_fwd_flat", seq, "fwd", cyclic)


def main():
    started = time.time()
    anchors()
    family_delta_fwd_row()
    family_delta_abs_row()
    family_delta_fwd_flat()
    total_gen = 0
    total_uniq = 0
    for family in sorted(STATS):
        gen, uniq, hits_k, hits_d = STATS[family]
        total_gen += gen
        total_uniq += uniq
        print("family=%s generated=%d unique=%d hits_k=%d hits_d=%d"
              % (family, gen, uniq, hits_k, hits_d))
    # Exact generated counts by construction (see docstring):
    # per (value, order) of length m: 4m-60.
    assert STATS["delta_fwd_row"][0] == 11208
    assert STATS["delta_abs_row"][0] == 5604
    assert STATS["delta_fwd_flat"][0] == 12680
    assert total_gen == 29492
    # Unique bound: non-cyclic windows subset of cyclic windows,
    # so unique <= cyclic windows x2 endians + exact forms.
    assert total_uniq <= 15868
    assert MULS == total_uniq
    print("total_generated=%d total_unique=%d oracle_muls=%d "
          "hits_k=%d hits_d=%d elapsed=%.2fs"
          % (total_gen, total_uniq, MULS, HITS_K, HITS_D,
             time.time() - started))
    if HITS_K or HITS_D:
        print("HIT")
    else:
        print("hits=0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
