#!/usr/bin/env python3
"""Seat 037 (Batch 04): length/gap channel, exhaustive.

Hypothesis (seat 030 Batch 04 ranking item 7): k may be assembled
from tone-robust digit channels -- per-glyph codepoint length,
modifier/tone counts, and position gaps -- under mixed-radix digits
and interleavings, rather than from glyph identity bytes. Seat 030
tested only exact forms of codepoint lengths (7 subsets, byte stream
and base-8/9/10 and one 3-bit packing) and sel9 gaps (7 sequences);
seat 023 tested arm-A cp_count only as one folded stream among many.
This seat enumerates the channel systematically:

  subsets   full256, armA, armB, sel9, mirror+1, mirror-1,
            complement247                       (7)
  orders    draw asc, draw desc, even/odd deinterleave, odd/even
            deinterleave, halves-swap, sorted by base codepoint (6)
  sequences 13 single channels + 8 mixed-radix digits + 9
            length/tone/gap interleavings      (30 per subset/order)
  packings  byte-tiled BE, byte-tiled LE, whole-stream base-256 BE,
            3-bit MSB, 3-bit LSB, base-radix integer (radix =
            max digit + 1)                     (6 per sequence)

plus s-order/reverse-s-order for sel9 and both mirrors, a dedicated
sel9 gap-sequence family, every cyclic rotation window of the
length/tone/mixed-radix byte streams, digit histograms, and
digitwise xor/add/sub pairings (armA vs armB, sel9 vs mirror+1).

Every generated candidate is counted, deduplicated globally by
scalar value, and each unique scalar is checked once with
oracle.mul_jac in both roles: k iff point.x mod n == r (z-free),
d iff compress(point) == target pubkey (the oracle.is_hit
predicate; affine is_hit is run once on control scalar 1). A hit
prints HIT + count only -- never the scalar, never its family or
parameters. Deterministic, pure stdlib, no network, exit 0 on a
clean negative (and on a hit). No local execution was performed;
CI is the judge.
"""
import csv
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "tools"))
import oracle  # noqa: E402

P, N = oracle.P, oracle.N
HEADER, R_REAL, S_REAL = oracle.decode_signature()
S_BYTES = list(S_REAL.to_bytes(9, "big"))
SEL = sorted(S_BYTES)
HEADLINE_BODY = bytes.fromhex(
    "1dffd7ff0d400f0afcc3fdcefc0d400"
    "f0da10f3a390f77ff0d400f68fe0d080f")

TONE_CPS = (0x1F3FB, 0x1F3FC, 0x1F3FD, 0x1F3FE, 0x1F3FF)
ZWJ_CP = 0x200D
SYMBOL_CPS = (0xFE0F, 0x2640, 0x2642, 0x27A1)


def load_rows():
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..",
                        "002-emoji-transcription", "transcription.csv")
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            cps = [int(tok, 16) for tok in row["codepoints_hex"].split()]
            rows.append((int(row["index"]), row["arm"].strip(), cps))
    rows.sort(key=lambda r: r[0])
    return rows


ROWS = load_rows()
BY_POS = dict((r[0], r) for r in ROWS)
ARM_A = [r for r in ROWS if r[1] == "A"]
ARM_B = [r for r in ROWS if r[1] == "B"]
SEL_ROWS = [BY_POS[p] for p in SEL]
MIRROR_PLUS = [BY_POS[p + 1] for p in SEL]
MIRROR_MINUS = [BY_POS[p - 1] for p in SEL]
COMPLEMENT = [r for r in ROWS if r[0] not in set(SEL)]
SUBSETS = [ROWS, ARM_A, ARM_B, SEL_ROWS, MIRROR_PLUS, MIRROR_MINUS,
           COMPLEMENT]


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


def controls():
    # Proven invariants only (ANALYSIS.md; seats 001/003/020).
    assert len(ROWS) == 256
    assert [r[0] for r in ROWS] == list(range(1, 257))
    assert all(r[1] == ("A" if r[0] % 2 == 1 else "B") for r in ROWS)
    assert HEADER == 39
    assert S_BYTES == [0x5B, 0x89, 0x0B, 0x29, 0x2B,
                       0xA1, 0xAB, 0xD9, 0xB1]
    assert SEL == [11, 41, 43, 91, 137, 161, 171, 177, 217]
    assert all(p % 2 == 1 for p in SEL)
    assert [len(s) for s in SUBSETS] == [256, 128, 128, 9, 9, 9, 247]
    assert all(r[0] % 2 == 0 for r in MIRROR_PLUS + MIRROR_MINUS)
    assert low_bytes(SEL_ROWS) == HEADLINE_BODY, "sel9 body anchor"
    assert on_curve_body(HEADLINE_BODY), "H on curve anchor"
    assert oracle.mul_jac(1) == oracle.G
    assert not oracle.is_hit(1)
    lengths = [len(r[2]) for r in ROWS]
    tones = [tone_value(r) for r in ROWS]
    print("control_ok=True len_min=" + str(min(lengths)) +
          " len_max=" + str(max(lengths)) +
          " len_total=" + str(sum(lengths)) +
          " tone_nonzero=" + str(sum(1 for t in tones if t)))


# --- per-glyph digit channels -------------------------------------------

def tone_count(row):
    return sum(1 for cp in row[2] if cp in TONE_CPS)


def tone_value(row):
    for cp in row[2]:
        if cp in TONE_CPS:
            return cp - 0x1F3FB + 1
    return 0


def zwj_count(row):
    return sum(1 for cp in row[2] if cp == ZWJ_CP)


def symbol_count(row):
    return sum(1 for cp in row[2] if cp in SYMBOL_CPS)


def modifier_count(row):
    return tone_count(row) + zwj_count(row) + symbol_count(row)


def utf8_len(row):
    total = 0
    for cp in row[2]:
        if cp < 0x80:
            total += 1
        elif cp < 0x800:
            total += 2
        elif cp < 0x10000:
            total += 3
        else:
            total += 4
    return total


def utf16_len(row):
    return sum(2 if cp >= 0x10000 else 1 for cp in row[2])


def attached_gaps(subset):
    """Gap to next/prev subset element in ascending draw order,
    cyclic over the 256 ring, attached to each glyph by position."""
    positions = sorted(r[0] for r in subset)
    gap_next = {}
    gap_prev = {}
    count = len(positions)
    for i, pos in enumerate(positions):
        nxt = positions[(i + 1) % count]
        prv = positions[(i - 1) % count]
        gap_next[pos] = (nxt - pos) % 256 or 256
        gap_prev[pos] = (pos - prv) % 256 or 256
    return gap_next, gap_prev


def channel_sequences(ordered, subset):
    """30 digit sequences for one ordered subset: 13 single
    channels, 8 mixed-radix digits, 9 interleavings."""
    gap_next, gap_prev = attached_gaps(subset)
    length = [len(r[2]) for r in ordered]
    tone_cnt = [tone_count(r) for r in ordered]
    tone = [tone_value(r) for r in ordered]
    mod = [modifier_count(r) for r in ordered]
    zwj = [zwj_count(r) for r in ordered]
    symbol = [symbol_count(r) for r in ordered]
    gap_n = [gap_next[r[0]] for r in ordered]
    gap_p = [gap_prev[r[0]] for r in ordered]
    traversal = []
    count = len(ordered)
    for i, row in enumerate(ordered):
        nxt = ordered[(i + 1) % count]
        traversal.append((nxt[0] - row[0]) % 256)
    singles = [
        length,
        [v - 1 for v in length],
        tone_cnt,
        tone,
        mod,
        zwj,
        symbol,
        [utf8_len(r) for r in ordered],
        [utf16_len(r) for r in ordered],
        gap_n,
        gap_p,
        traversal,
        [length[i] + tone_cnt[i] for i in range(count)],
    ]
    mixed = [
        [(length[i] - 1) * 6 + tone[i] for i in range(count)],
        [tone[i] * 8 + (length[i] - 1) for i in range(count)],
        [length[i] * 4 + tone_cnt[i] for i in range(count)],
        [tone_cnt[i] * 9 + length[i] for i in range(count)],
        [length[i] * 6 + mod[i] for i in range(count)],
        [mod[i] * 9 + length[i] for i in range(count)],
        [(utf8_len(ordered[i]) - 1) * 6 + tone[i]
         for i in range(count)],
        [(length[i] - 1) * 4 + zwj[i] for i in range(count)],
    ]

    def interleave(seqs):
        out = []
        for i in range(count):
            for seq in seqs:
                out.append(seq[i])
        return out

    interleaved = [
        interleave([length, tone]),
        interleave([tone, length]),
        interleave([length, gap_n]),
        interleave([gap_n, length]),
        interleave([tone, gap_n]),
        interleave([gap_n, tone]),
        interleave([length, tone, gap_n]),
        interleave([tone, gap_n, length]),
        interleave([gap_n, length, tone]),
    ]
    seqs = singles + mixed + interleaved
    assert len(seqs) == 30
    assert all(len(s) >= count for s in seqs)
    return seqs


def orders_of(subset):
    asc = sorted(subset, key=lambda r: r[0])
    half = len(asc) // 2
    return [
        asc,
        list(reversed(asc)),
        asc[0::2] + asc[1::2],
        asc[1::2] + asc[0::2],
        asc[half:] + asc[:half],
        sorted(subset, key=lambda r: (r[2][0], r[0])),
    ]


# --- candidate bookkeeping ----------------------------------------------

CANDIDATES = {}
GENERATED = [0]
FAMILY_GENERATED = {}


def add(family, scalar):
    GENERATED[0] += 1
    FAMILY_GENERATED[family] = FAMILY_GENERATED.get(family, 0) + 1
    scalar %= N
    if scalar == 0:
        return
    if scalar not in CANDIDATES:
        CANDIDATES[scalar] = family


def pack_sequence(family, seq):
    """Exactly 6 candidates per digit sequence."""
    assert seq
    data = bytes(v % 256 for v in seq)
    tiled = (data * (32 // len(data) + 1))[:32]
    add(family, int.from_bytes(tiled, "big"))
    add(family, int.from_bytes(tiled, "little"))
    whole = 0
    for v in seq:
        whole = (whole * 256 + (v % 256)) % N
    add(family, whole)
    # 3-bit packings: digits mod 8, cyclically repeated to 256 bits.
    digits = [v % 8 for v in seq]
    reps = 86 // len(digits) + 1
    stream = (digits * reps)[:86]
    packed_msb = bytearray(32)
    packed_lsb = bytearray(32)
    for i in range(256):
        bit = (stream[i // 3] >> (2 - i % 3)) & 1
        if bit:
            packed_msb[i // 8] |= 1 << (7 - i % 8)
            packed_lsb[i // 8] |= 1 << (i % 8)
    add(family, int.from_bytes(bytes(packed_msb), "big"))
    add(family, int.from_bytes(bytes(packed_lsb), "big"))
    # Base-radix integer: radix is one past the largest digit, so
    # every digit is a true mixed-radix digit of the sequence.
    radix = max(seq) + 1
    if radix < 2:
        radix = 2
    value = 0
    for v in seq:
        value = (value * radix + v) % N
    add(family, value)


# --- families -------------------------------------------------------------

def family_main():
    # 7 subsets x 6 orders x 30 sequences x 6 packings = 7560.
    for subset in SUBSETS:
        for ordered in orders_of(subset):
            for seq in channel_sequences(ordered, subset):
                pack_sequence("main", seq)


def family_s_order():
    # sel9 and both mirrors in s-byte order and its reverse:
    # 3 subsets x 2 orders x 30 sequences x 6 packings = 1080.
    triples = [
        (SEL_ROWS, S_BYTES),
        (MIRROR_PLUS, [p + 1 for p in S_BYTES]),
        (MIRROR_MINUS, [p - 1 for p in S_BYTES]),
    ]
    for subset, positions in triples:
        ordered = [BY_POS[p] for p in positions]
        for variant in (ordered, list(reversed(ordered))):
            for seq in channel_sequences(variant, subset):
                pack_sequence("s_order", seq)


def family_sel9_gaps():
    # 12 gap sequences x 4 transforms x 6 packings = 288.
    gaps_ends = []
    prev = 0
    for p in SEL:
        gaps_ends.append(p - prev)
        prev = p
    gaps_ends.append(256 - prev)
    internal = [SEL[i + 1] - SEL[i] for i in range(8)]
    arm_idx = [(p + 1) // 2 for p in SEL]
    arm_gaps = []
    prev = 0
    for v in arm_idx:
        arm_gaps.append(v - prev)
        prev = v
    arm_gaps.append(129 - prev)
    diffs_mod = [(S_BYTES[i + 1] - S_BYTES[i]) % 256 for i in range(8)]
    diffs_abs = [abs(S_BYTES[i + 1] - S_BYTES[i]) for i in range(8)]
    second = [(internal[i + 1] - internal[i]) % 256 for i in range(7)]
    seqs = [
        gaps_ends,
        internal,
        arm_gaps,
        diffs_mod,
        diffs_abs,
        second,
        [256 - g for g in gaps_ends],
        [g - 1 for g in gaps_ends],
        list(SEL),
        list(S_BYTES),
        arm_idx,
        [(gaps_ends[i] * gaps_ends[i + 1]) % 256 for i in range(9)],
    ]
    assert len(seqs) == 12
    for seq in seqs:
        for variant in (seq, list(reversed(seq)), sorted(seq),
                        sorted(seq, reverse=True)):
            pack_sequence("sel9_gaps", variant)


def rotation_channels(subset):
    ordered = sorted(subset, key=lambda r: r[0])
    length = [len(r[2]) for r in ordered]
    tone = [tone_value(r) for r in ordered]
    mixed = [(length[i] - 1) * 6 + tone[i] for i in range(len(ordered))]
    return [length, tone, mixed]


def family_rotations():
    # Every cyclic start, 32-digit byte window, BE only.
    # full/A/B/complement: (256+128+128+247) x 3 = 2277.
    # sel9/mirrors: 3 x 9 x 3 = 81. Total 2358.
    for subset in SUBSETS:
        for seq in rotation_channels(subset):
            data = bytes(v % 256 for v in seq)
            doubled = data + data
            for start in range(len(data)):
                window = (doubled[start:start + 32] +
                          data * (32 // len(data) + 1))[:32]
                add("rotations", int.from_bytes(window, "big"))


def family_histograms():
    # 7 subsets x 4 histograms x 6 packings = 168. Bins are the
    # observed digit values in ascending order (no assumed range).
    for subset in SUBSETS:
        ordered = sorted(subset, key=lambda r: r[0])
        digit_sets = [
            [len(r[2]) for r in ordered],
            [tone_value(r) for r in ordered],
            [modifier_count(r) for r in ordered],
            [(len(r[2]) - 1) * 6 + tone_value(r) for r in ordered],
        ]
        for digits in digit_sets:
            counts = []
            for value in sorted(set(digits)):
                counts.append(digits.count(value))
            pack_sequence("histograms", counts)


def family_pairs():
    # 2 pairs x 4 channels x 3 ops x 6 packings = 144.
    pairings = [(ARM_A, ARM_B), (SEL_ROWS, MIRROR_PLUS)]
    for left, right in pairings:
        left_seqs = rotation_channels(left)
        right_seqs = rotation_channels(right)
        gap_left, _unused = attached_gaps(left)
        gap_right, _unused2 = attached_gaps(right)
        left_seqs.append([gap_left[r[0]] for r in
                          sorted(left, key=lambda r: r[0])])
        right_seqs.append([gap_right[r[0]] for r in
                           sorted(right, key=lambda r: r[0])])
        assert len(left) == len(right)
        for idx in range(4):
            a = left_seqs[idx]
            b = right_seqs[idx]
            pack_sequence("pairs",
                          [(a[i] ^ b[i]) % 256 for i in range(len(a))])
            pack_sequence("pairs",
                          [(a[i] + b[i]) % 256 for i in range(len(a))])
            pack_sequence("pairs",
                          [(a[i] - b[i]) % 256 for i in range(len(a))])


def main():
    started = time.time()
    controls()
    family_main()
    family_s_order()
    family_sel9_gaps()
    family_rotations()
    family_histograms()
    family_pairs()
    # Exact by construction: 7560 + 1080 + 288 + 2358 + 168 + 144.
    assert GENERATED[0] == 11598, GENERATED[0]
    assert len(CANDIDATES) <= GENERATED[0]
    per_family = {}
    for fam in CANDIDATES.values():
        per_family[fam] = per_family.get(fam, 0) + 1
    for fam in sorted(FAMILY_GENERATED):
        print("family " + fam +
              " generated=" + str(FAMILY_GENERATED[fam]) +
              " unique=" + str(per_family.get(fam, 0)))
    hits = 0
    muls = 0
    for scalar in CANDIDATES:
        point = oracle.mul_jac(scalar)
        muls += 1
        if point is None:
            continue
        if point[0] % N == R_REAL or \
                oracle.compress(point) == oracle.TARGET_PUBKEY:
            hits += 1
    print("generated=" + str(GENERATED[0]) +
          " unique=" + str(len(CANDIDATES)) +
          " oracle_muls=" + str(muls) +
          " hits=" + str(hits))
    if hits:
        print("HIT count=" + str(hits))
    print("elapsed_s=" + str(round(time.time() - started, 2)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
