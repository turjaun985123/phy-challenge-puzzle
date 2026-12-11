#!/usr/bin/env python3
"""Seat 097 (Batch 10): concatenated ZWJ segment-length stream.

Hypothesis: k (or d) is assembled from the internal ZWJ segment
structure of the 256 transcribed emoji, flattened across rows --
the sequence of per-segment codepoint lengths, per-segment UTF-8
lengths, per-segment modifier counts and per-row segment counts,
concatenated in draw order and packed as nibbles, BCD digits or
mixed-radix digits. This is a reading rule a solver can apply
from segment structure alone, without glyph identity, and it is
immune to skin-tone value error (only modifier presence inside a
segment is counted, never which tone).

Distinct from seat 037 (length/gap): 037 read one digit per glyph
-- total codepoint length, total UTF-8/16 length, total modifier
count, position gaps -- so segment boundaries inside a glyph were
invisible and two glyphs with equal totals were indistinguishable.
Here the stream length is the total segment count, not the row
count, and the ordered tuple of segment lengths per row (plus
boundary-marker variants) is the data. Distinct from seat 076
(modifier position): 076 read one byte per row -- first-occurrence
position of each modifier class, segment count, and a capped
2-bit-per-segment pattern byte for the first four segments only,
as byte windows. Here every segment contributes its own digit(s),
uncapped, in a flattened concatenated stream, packed at nibble /
BCD / mixed-radix granularity rather than one byte per row.

Construction (exact counts asserted below):
  subsets   full256, armA, armB, sel9, mirror+1, mirror-1,
            complement247                              (7)
  orders    draw asc, draw desc, even/odd row deinterleave,
            halves-swap                                (4)
  sequences 20 flattened segment digit sequences (below)
  packings  12 per sequence: byte tiled BE/LE, nibble hi/lo/+1,
            BCD hi/lo/LE, decimal fold, mixed-radix fold and
            reversed mixed-radix fold
  main      7 x 4 x 20 x 12 = 6720
  s_order   sel9 + both mirrors, s-byte order and reverse,
            3 x 2 x 20 x 12 = 1440
  windows   4 sequences x 4 subsets (full/A/B/complement, asc)
            x 128 even cyclic starts x 64-digit window
            x 2 packings (nibble hi BE, BCD hi BE) = 4096
  histograms 7 subsets x 4 digit histograms x 12 = 336
  total generated = 12592, unique <= generated after global
  dedupe by scalar value; one mul_jac per unique scalar serves
  both roles: k iff point.x mod n == r (z-free), d iff
  compress(point) == target pubkey. A hit prints HIT + family
  only, never the scalar. Deterministic, pure stdlib, no
  hashing, no network, exit 0 on a clean negative and on a hit.
  No local execution was performed; CI is the judge.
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

ZWJ = 0x200D
TONE_LO, TONE_HI = 0x1F3FB, 0x1F3FF
SYMBOL_CPS = (0xFE0F, 0x2640, 0x2642, 0x27A1)


def load_rows():
    path = os.path.join(ROOT, "experiments",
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


def segments(cps):
    # ZWJ-separated segments; the ZWJ itself belongs to no segment.
    # Leading/trailing/double ZWJ would yield an empty segment,
    # kept as a length-0 digit and counted in the census rather
    # than assumed away.
    out = [[]]
    for cp in cps:
        if cp == ZWJ:
            out.append([])
        else:
            out[-1].append(cp)
    return out


def cp_utf8_len(cp):
    if cp < 0x80:
        return 1
    if cp < 0x800:
        return 2
    if cp < 0x10000:
        return 3
    return 4


def seg_utf8(seg):
    return sum(cp_utf8_len(cp) for cp in seg)


def seg_tone_count(seg):
    return sum(1 for cp in seg if TONE_LO <= cp <= TONE_HI)


def seg_symbol_count(seg):
    return sum(1 for cp in seg if cp in SYMBOL_CPS)


def seg_modifier_count(seg):
    # Modifiers inside the segment: skin tones plus VS16 / gender /
    # facing symbols. ZWJ is the separator and is never counted.
    return seg_tone_count(seg) + seg_symbol_count(seg)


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


def hist_text(hist):
    return ",".join("%d:%d" % (k, hist[k]) for k in sorted(hist))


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
    assert low_bytes(SEL_ROWS) == H_BODY, "sel9 body anchor"
    assert on_curve_body(H_BODY), "H on curve anchor"
    assert oracle.mul_jac(1) == oracle.G
    assert not oracle.is_hit(1)
    # Census: printed, never asserted -- segment structure of the
    # transcription is what CI measures, not a proven fact.
    seg_count_hist = {}
    seg_len_hist = {}
    seg_utf8_hist = {}
    patterns = set()
    total_segments = 0
    empty_segments = 0
    multi_segment_rows = 0
    max_seg_len = 0
    for row in ROWS:
        segs = segments(row[2])
        total_segments += len(segs)
        if len(segs) > 1:
            multi_segment_rows += 1
        seg_count_hist[len(segs)] = seg_count_hist.get(len(segs), 0) + 1
        patterns.add(tuple(len(seg) for seg in segs))
        for seg in segs:
            seg_len_hist[len(seg)] = seg_len_hist.get(len(seg), 0) + 1
            u = seg_utf8(seg)
            seg_utf8_hist[u] = seg_utf8_hist.get(u, 0) + 1
            if len(seg) == 0:
                empty_segments += 1
            if len(seg) > max_seg_len:
                max_seg_len = len(seg)
    print("control_ok=True total_segments=%d multi_segment_rows=%d "
          "empty_segments=%d max_seg_len=%d distinct_len_patterns=%d"
          % (total_segments, multi_segment_rows, empty_segments,
             max_seg_len, len(patterns)))
    print("census segment_count_hist=%s seg_len_hist=%s "
          "seg_utf8_hist=%s"
          % (hist_text(seg_count_hist), hist_text(seg_len_hist),
             hist_text(seg_utf8_hist)))


# --- flattened segment digit sequences --------------------------------

def sequences(ordered):
    """20 digit sequences for one ordered subset. Per-segment
    sequences flatten every segment of every row in order, so
    their length is the subset's total segment count; per-row
    sequences keep one segment-count digit per row or mark row
    boundaries explicitly."""
    row_segs = [segments(r[2]) for r in ordered]
    seg_len = []
    seg_utf = []
    seg_mod = []
    seg_tone = []
    seg_sym = []
    for segs in row_segs:
        for seg in segs:
            seg_len.append(len(seg))
            seg_utf.append(seg_utf8(seg))
            seg_mod.append(seg_modifier_count(seg))
            seg_tone.append(seg_tone_count(seg))
            seg_sym.append(seg_symbol_count(seg))
    seg_count = [len(segs) for segs in row_segs]

    def interleave(seqs):
        out = []
        for i in range(len(seqs[0])):
            for seq in seqs:
                out.append(seq[i])
        return out

    prefix_len = []
    suffix_len = []
    prefix_utf = []
    separated_len = []
    reversed_len = []
    for segs in row_segs:
        lens = [len(seg) for seg in segs]
        utfs = [seg_utf8(seg) for seg in segs]
        prefix_len.append(len(segs))
        prefix_len.extend(lens)
        suffix_len.extend(lens)
        suffix_len.append(len(segs))
        prefix_utf.append(len(segs))
        prefix_utf.extend(utfs)
        separated_len.extend(lens)
        separated_len.append(0)
        reversed_len.extend(reversed(lens))

    seqs = [
        seg_len,
        [v + 1 for v in seg_len],
        seg_utf,
        [seg_utf[i] - seg_len[i] for i in range(len(seg_len))],
        seg_mod,
        seg_count,
        seg_tone,
        seg_sym,
        interleave([seg_len, seg_utf]),
        interleave([seg_utf, seg_len]),
        interleave([seg_len, seg_mod]),
        interleave([seg_mod, seg_len]),
        interleave([seg_len, seg_utf, seg_mod]),
        interleave([seg_mod, seg_utf, seg_len]),
        prefix_len,
        suffix_len,
        prefix_utf,
        separated_len,
        reversed_len,
        [seg_len[i] * 16 + seg_utf[i] for i in range(len(seg_len))],
    ]
    assert len(seqs) == 20
    assert all(len(s) >= 1 for s in seqs)
    assert all(v >= 0 for s in seqs for v in s)
    return seqs


def orders_of(subset):
    asc = sorted(subset, key=lambda r: r[0])
    half = len(asc) // 2
    return [
        asc,
        list(reversed(asc)),
        asc[0::2] + asc[1::2],
        asc[half:] + asc[:half],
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


def pack_pairs(digits, modulus, offset, hi_first):
    """64 digits cyclically repeated from the sequence, reduced
    mod `modulus` (16 = nibble, 10 = BCD), optional +offset before
    reduction, packed two digits per byte into 32 bytes."""
    reps = 64 // len(digits) + 1
    stream = (digits * reps)[:64]
    out = bytearray(32)
    for i in range(32):
        a = (stream[2 * i] + offset) % modulus
        b = (stream[2 * i + 1] + offset) % modulus
        if hi_first:
            out[i] = (a << 4) | b
        else:
            out[i] = (b << 4) | a
    return bytes(out)


def pack_sequence(family, seq):
    """Exactly 12 candidates per digit sequence."""
    assert seq
    data = bytes(v % 256 for v in seq)
    tiled = (data * (32 // len(data) + 1))[:32]
    add(family, int.from_bytes(tiled, "big"))
    add(family, int.from_bytes(tiled, "little"))
    nibble_hi = pack_pairs(seq, 16, 0, True)
    add(family, int.from_bytes(nibble_hi, "big"))
    add(family, int.from_bytes(pack_pairs(seq, 16, 0, False), "big"))
    add(family, int.from_bytes(nibble_hi, "little"))
    add(family, int.from_bytes(pack_pairs(seq, 16, 1, True), "big"))
    bcd_hi = pack_pairs(seq, 10, 0, True)
    add(family, int.from_bytes(bcd_hi, "big"))
    add(family, int.from_bytes(bcd_hi, "little"))
    add(family, int.from_bytes(pack_pairs(seq, 10, 0, False), "big"))
    # Decimal fold: the digit stream read as a decimal number,
    # each digit reduced mod 10, whole stream mod n.
    value = 0
    for v in seq:
        value = (value * 10 + (v % 10)) % N
    add(family, value)
    # Mixed-radix folds: radix one past the largest digit, so
    # every digit is a true digit; forward and reversed order.
    radix = max(seq) + 1
    if radix < 2:
        radix = 2
    value = 0
    for v in seq:
        value = (value * radix + v) % N
    add(family, value)
    value = 0
    for v in reversed(seq):
        value = (value * radix + v) % N
    add(family, value)


# --- families -------------------------------------------------------------

def family_main():
    # 7 subsets x 4 orders x 20 sequences x 12 packings = 6720.
    for subset in SUBSETS:
        for ordered in orders_of(subset):
            for seq in sequences(ordered):
                pack_sequence("main", seq)


def family_s_order():
    # sel9 and both mirrors in s-byte order and its reverse:
    # 3 subsets x 2 orders x 20 sequences x 12 packings = 1440.
    triples = [
        (SEL_ROWS, S_BYTES),
        (MIRROR_PLUS, [p + 1 for p in S_BYTES]),
        (MIRROR_MINUS, [p - 1 for p in S_BYTES]),
    ]
    for subset, positions in triples:
        ordered = [BY_POS[p] for p in positions]
        for variant in (ordered, list(reversed(ordered))):
            for seq in sequences(variant):
                pack_sequence("s_order", seq)


def family_windows():
    # 64-digit cyclic windows at even starts, nibble and BCD
    # packing, over seg_len / seg_utf8 / seg_mod / prefix_len
    # (sequence indices 0, 2, 4, 14) for full/A/B/complement in
    # ascending order: 4 x 4 x 128 starts x 2 packings = 4096.
    for subset in (ROWS, ARM_A, ARM_B, COMPLEMENT):
        seqs = sequences(sorted(subset, key=lambda r: r[0]))
        for idx in (0, 2, 4, 14):
            seq = seqs[idx]
            reps = (256 + 64) // len(seq) + 1
            stream = seq * reps
            for start in range(0, 256, 2):
                window = stream[start:start + 64]
                assert len(window) == 64
                add("windows",
                    int.from_bytes(pack_pairs(window, 16, 0, True),
                                   "big"))
                add("windows",
                    int.from_bytes(pack_pairs(window, 10, 0, True),
                                   "big"))


def family_histograms():
    # 7 subsets x 4 histograms x 12 packings = 336. Bins are the
    # observed digit values in ascending order (no assumed range).
    for subset in SUBSETS:
        seqs = sequences(sorted(subset, key=lambda r: r[0]))
        for idx in (0, 2, 4, 5):
            digits = seqs[idx]
            counts = []
            for value in sorted(set(digits)):
                counts.append(digits.count(value))
            pack_sequence("histograms", counts)


def main():
    started = time.time()
    controls()
    family_main()
    family_s_order()
    family_windows()
    family_histograms()
    # Exact by construction: 6720 + 1440 + 4096 + 336.
    assert GENERATED[0] == 12592, GENERATED[0]
    assert len(CANDIDATES) <= GENERATED[0]
    per_family = {}
    for fam in CANDIDATES.values():
        per_family[fam] = per_family.get(fam, 0) + 1
    for fam in sorted(FAMILY_GENERATED):
        print("family=%s generated=%d unique=%d"
              % (fam, FAMILY_GENERATED[fam], per_family.get(fam, 0)))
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
            print("HIT family=%s" % CANDIDATES[scalar])
    print("generated=%d unique=%d oracle_muls=%d hits=%d"
          % (GENERATED[0], len(CANDIDATES), muls, hits))
    if hits:
        print("HIT count=%d" % hits)
    print("elapsed_s=%s" % round(time.time() - started, 2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
