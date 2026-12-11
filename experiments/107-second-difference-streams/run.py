#!/usr/bin/env python3
"""Seat 107 second-difference streams (Batch 11).

First differences are dead (seat 071) and inclusive prefix
integrals are dead (seat 080). This seat reads the second
difference d2[i] = v[i+2] - 2*v[i+1] + v[i] of per-row value
sequences from experiments/002-emoji-transcription/
transcription.csv. Second differencing kills any affine trend
in the value sequence, so it is a genuinely different stream
from both the derivative (071) and the integral (080): no
window here is a window of either dead stream.

Per-row values (5):
  first   first codepoint, full integer
  sum     sum of all codepoints in the row, full integer
  low     first codepoint low byte (first & 0xFF)
  length  codepoint count of the row
  tone    first skin-tone modifier ordinal 1..5
          (U+1F3FB..U+1F3FF), else 0 (default/none conflated)

Orders (6): full (256), full reversed, arm A (128), arm A
reversed, arm B (128), arm B reversed.

Byte forms of each raw second difference (4):
  mod256        d2 & 0xFF
  clamp_tc      clamp d2 to [-128, 127], two's-complement byte
  clamp_offset  clamp d2 to [-128, 127], then + 128
  offset_mod    (d2 + 128) & 0xFF (offset-binary of mod256)

Each stream is built cyclic (length m, indices mod m) and
non-cyclic (length m-2). Per stream: every 32-byte window
(wrap-around starts for cyclic streams) plus whole-stream
exact forms, each big- and little-endian.

Equivalences that bound the unique count honestly:
  - Second difference is reversal-symmetric: for a reversed
    sequence, d2_rev[i] = d2[-3-i] (indices mod m cyclic), so
    every reversed-order window is the byte reversal of a
    base-order cyclic window and its BE/LE scalar set is
    already covered by the base order under opposite endians.
    Reversed orders are still emitted and counted as
    generated; deduplication absorbs them. Only reversed
    cyclic whole-stream exact forms escape this argument
    (the reversed cyclic stream is a rotation of the byte
    reversal, not the reversal itself), so they are counted
    in the bound below.
  - Non-cyclic windows are a subset of cyclic windows of the
    same sequence (cyclic starts 0..m-34 reproduce them).
  - first/mod256 and first/offset_mod streams are identical
    to low/mod256 and low/offset_mod (mod-256 arithmetic sees
    only low bytes).
  - length values lie in [1, 63] (asserted) and tone in
    [0, 5], so their raw d2 lies in [-128, 127] and clamping
    never bites: length/tone clamp_tc == mod256 and
    clamp_offset == offset_mod, stream for stream.
  Distinct (value, form) representatives therefore number
  20 - 6 = 14: first x4, sum x4, low clamp_tc/clamp_offset,
  length mod256/offset_mod, tone mod256/offset_mod.

Counts exact by construction. Per (value, form) pair, over
the 6 orders (m-sum 1024): windows per order are m cyclic +
(m-33) non-cyclic, x2 endians, + 4 exact forms, i.e. 4m-62
per order, totalling 4*1024 - 62*6 = 3724 generated.
20 pairs give 74480 generated. Unique scalars per distinct
representative are bounded by base-order cyclic windows
(256+128+128 starts x2 endians = 1024) plus exact forms
(3 base orders x (cyclic + non-cyclic + reversed-cyclic)
x2 endians = 18), i.e. 1042; total unique <= 14*1042 =
14588, inside the ~20k cap (asserted).

Every unique candidate is checked in three roles via
tools/oracle.py: as k (x(k*G) mod n == r, z-free), as d
(compress(k*G) == target pubkey), and as c in the c-ratio
role c*R == Q, where R is the signature point at recid 0
(header 39, compressed prefix 02, x == r) and Q is the
target pubkey point (seat 091). Two mul_jac per unique.
A hit prints HIT + family + role only, never the scalar,
never a WIF, never stream/offset metadata. Deterministic,
pure stdlib, exit 0 on a clean negative. No local execution
was performed (CI-only law); counts are exact by
construction.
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

VALUE_NAMES = ("first", "sum", "low", "length", "tone")
FORM_NAMES = ("mod256", "clamp_tc", "clamp_offset", "offset_mod")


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
ORDERS = (ROWS, list(reversed(ROWS)),
          ARM_A, list(reversed(ARM_A)),
          ARM_B, list(reversed(ARM_B)))


def row_values(row):
    cps = row[2]
    tone = 0
    for cp in cps:
        if 0x1F3FB <= cp <= 0x1F3FF:
            tone = cp - 0x1F3FA
            break
    return (cps[0], sum(cps), cps[0] & 0xFF, len(cps), tone)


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
    body = bytes(cp & 0xFF for p in SEL for cp in BY_POS[p][2])
    assert body == H_BODY
    assert on_curve_body(H_BODY), "H on curve"
    assert oracle.mul_jac(1) == oracle.G
    assert len(ARM_A) == 128 and len(ARM_B) == 128
    assert all(BY_POS[p][1] == "A" for p in SEL), "sel9 all arm A"
    assert [len(o) for o in ORDERS] == [256, 256, 128, 128, 128, 128]
    # Value ranges the equivalence bound rests on.
    assert all(1 <= len(r[2]) <= 63 for r in ROWS)
    assert all(0 <= row_values(r)[4] <= 5 for r in ROWS)
    # R point for the c-ratio role: header 39 means recid 0,
    # compressed prefix 02, x coordinate exactly r. Q is the
    # target pubkey point.
    r_point = oracle.decompress(bytes([2]) + R_REAL.to_bytes(32, "big"))
    assert r_point[0] == R_REAL
    q_point = oracle.decompress(oracle.TARGET_PUBKEY)
    assert oracle.compress(q_point) == oracle.TARGET_PUBKEY
    assert r_point != q_point
    assert "Batch 10 results" in analysis
    print("anchor_ok=True sel=%s arms=128/128 batch10_closed=True"
          % ",".join(str(p) for p in SEL))
    return r_point, q_point


def raw_d2(seq, cyclic):
    m = len(seq)
    if cyclic:
        return [seq[(i + 2) % m] - 2 * seq[(i + 1) % m] + seq[i]
                for i in range(m)]
    return [seq[i + 2] - 2 * seq[i + 1] + seq[i]
            for i in range(m - 2)]


def encode_byte(d2, form_idx):
    if form_idx == 0:
        return d2 & 0xFF
    if form_idx == 1:
        return max(-128, min(127, d2)) & 0xFF
    if form_idx == 2:
        return max(-128, min(127, d2)) + 128
    return (d2 + 128) & 0xFF


def encode_stream(seq, form_idx, cyclic):
    return bytes(encode_byte(d2, form_idx)
                 for d2 in raw_d2(seq, cyclic))


def controls():
    seqs = [[row_values(r)[idx] for r in ROWS]
            for idx in range(len(VALUE_NAMES))]
    for seq in seqs:
        # Cyclic second differences telescope to exactly 0;
        # non-cyclic sum is the boundary term.
        assert sum(raw_d2(seq, True)) == 0
        assert sum(raw_d2(seq, False)) == (
            seq[-1] - seq[-2] - seq[1] + seq[0])
    # Reversal symmetry d2_rev[i] = d2[-3-i], cyclic, checked
    # on the first-codepoint sequence.
    seq = seqs[0]
    m = len(seq)
    base = raw_d2(seq, True)
    rev = raw_d2(list(reversed(seq)), True)
    assert rev == [base[(-3 - i) % m] for i in range(m)]
    # first vs low identity under mod-256 forms.
    for form_idx in (0, 3):
        assert encode_stream(seqs[0], form_idx, True) == \
            encode_stream(seqs[2], form_idx, True)
    # length/tone: clamping never bites.
    for value_idx in (3, 4):
        assert encode_stream(seqs[value_idx], 1, True) == \
            encode_stream(seqs[value_idx], 0, True)
        assert encode_stream(seqs[value_idx], 2, True) == \
            encode_stream(seqs[value_idx], 3, True)
    print("d2_controls_ok=True")


STATS = {}
SEEN = set()
HITS_K = 0
HITS_D = 0
HITS_C = 0
MULS = 0
R_POINT = None
Q_POINT = None


def check(family, value):
    global HITS_K, HITS_D, HITS_C, MULS
    gen, uniq, hits_k, hits_d, hits_c = STATS.get(
        family, (0, 0, 0, 0, 0))
    gen += 1
    value %= N
    if value == 0 or value in SEEN:
        STATS[family] = (gen, uniq, hits_k, hits_d, hits_c)
        return
    SEEN.add(value)
    uniq += 1
    MULS += 2
    point = oracle.mul_jac(value)
    is_k = (point[0] % N) == R_REAL
    is_d = oracle.compress(point) == oracle.TARGET_PUBKEY
    is_c = oracle.mul_jac(value, R_POINT) == Q_POINT
    if is_k:
        hits_k += 1
        HITS_K += 1
        print("HIT family=%s role=k" % family)
    if is_d:
        hits_d += 1
        HITS_D += 1
        print("HIT family=%s role=d" % family)
    if is_c:
        hits_c += 1
        HITS_C += 1
        print("HIT family=%s role=c" % family)
    STATS[family] = (gen, uniq, hits_k, hits_d, hits_c)


def emit_stream(family, seq, form_idx, cyclic):
    stream = encode_stream(seq, form_idx, cyclic)
    m = len(seq)
    if cyclic:
        assert len(stream) == m
        doubled = stream + stream[:31]
        starts = range(m)
        for s in starts:
            window = doubled[s:s + 32]
            assert len(window) == 32
            check(family, int.from_bytes(window, "big"))
            check(family, int.from_bytes(window, "little"))
    else:
        assert len(stream) == m - 2
        for s in range(len(stream) - 31):
            window = stream[s:s + 32]
            assert len(window) == 32
            check(family, int.from_bytes(window, "big"))
            check(family, int.from_bytes(window, "little"))
    # Whole-stream exact forms.
    check(family, int.from_bytes(stream, "big"))
    check(family, int.from_bytes(stream, "little"))


def main():
    global R_POINT, Q_POINT
    started = time.time()
    R_POINT, Q_POINT = anchors()
    controls()
    for value_idx, value_name in enumerate(VALUE_NAMES):
        for form_idx, form_name in enumerate(FORM_NAMES):
            family = "d2_%s_%s" % (value_name, form_name)
            for rows in ORDERS:
                seq = [row_values(r)[value_idx] for r in rows]
                for cyclic in (True, False):
                    emit_stream(family, seq, form_idx, cyclic)
    total_gen = 0
    total_uniq = 0
    for family in sorted(STATS):
        gen, uniq, hits_k, hits_d, hits_c = STATS[family]
        total_gen += gen
        total_uniq += uniq
        print("family=%s generated=%d unique=%d hits_k=%d "
              "hits_d=%d hits_c=%d"
              % (family, gen, uniq, hits_k, hits_d, hits_c))
    # Exact generated counts by construction (see docstring):
    # per (value, form) pair 4*1024 - 62*6 = 3724.
    assert len(STATS) == 20
    assert all(STATS[f][0] == 3724 for f in STATS)
    assert total_gen == 74480
    # Unique bound: 14 distinct representatives x (1024 cyclic
    # base windows + 18 exact forms) = 14588.
    assert total_uniq <= 14588
    assert MULS == 2 * total_uniq
    print("total_generated=%d total_unique=%d oracle_muls=%d "
          "hits_k=%d hits_d=%d hits_c=%d elapsed=%.2fs"
          % (total_gen, total_uniq, MULS, HITS_K, HITS_D, HITS_C,
             time.time() - started))
    if HITS_K or HITS_D or HITS_C:
        print("HIT")
    else:
        print("hits=0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
