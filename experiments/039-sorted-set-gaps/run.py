#!/usr/bin/env python3
"""Seat 039 sorted-set gap channel (Batch 04, seat 030 ranking item 9).

Every prior stream seat read glyphs in draw order or arm order. This
seat reads what the author chose to include: the sorted set of distinct
base codepoints (base = first codepoint of the reconstructed sequence,
seat 005 base_only; plus its gender-neutral variant mapping man/woman
bases onto person), full and arm-wise, and derives scalars from

  1. successive gaps between sorted distinct bases (and gaps minus 1,
     intra-block gaps, per-plane gaps, multiplicities): byte streams,
     base-integer folds, fixed-width bit packing;
  2. the sorted bases themselves: low/second byte streams, offset and
     codepoint bit packing, base-integer fold;
  3. presence / exclusion bitsets over the spanned codepoint range,
     read in non-overlapping 32-byte blocks, in windows anchored at
     each present codepoint, and (full set) in half-block-shifted
     blocks, MSB-first and LSB-first bit order;
  4. inclusion / exclusion against standard emoji Unicode block
     ranges: per-block presence and exclusion bitsets, per-block gap
     streams, block-count sequences, the concatenated block-union
     bitset and its run lengths, missing-codepoint byte blocks.

Every unique candidate scalar is checked once with mul_jac as k
(x mod n == r, z-free) and as d (compress == target pubkey). A hit
prints HIT + count only, never the scalar and never its label.
Deterministic, pure stdlib, no network, exit 0 on a clean negative.
Census numbers are printed, never asserted; asserts cover only proven
invariants (256 rows, arm parity, header 39, s bytes odd/distinct,
sel9 low bytes == H body, H on-curve) and mathematical identities
(gap sum == span, bitset popcount == distinct count, block census
partition). Conditional on the community transcription (seat 002).
"""
import csv
import os
import sys
import time
from collections import Counter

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
PERSON_MAP = {0x1F468: 0x1F9D1, 0x1F469: 0x1F9D1}

# Standard Unicode block ranges that carry emoji (inclusive bounds).
# Census and inclusion/exclusion are computed against exactly this list;
# bases outside every listed block are printed, not asserted away.
BLOCKS = [
    (0x2000, 0x206F, "GeneralPunctuation"),
    (0x2100, 0x214F, "LetterlikeSymbols"),
    (0x2190, 0x21FF, "Arrows"),
    (0x2300, 0x23FF, "MiscTechnical"),
    (0x2460, 0x24FF, "EnclosedAlphanumerics"),
    (0x2600, 0x26FF, "MiscSymbols"),
    (0x2700, 0x27BF, "Dingbats"),
    (0x2900, 0x297F, "SupplementalArrowsB"),
    (0x2B00, 0x2BFF, "MiscSymbolsAndArrows"),
    (0x3000, 0x303F, "CJKSymbolsAndPunctuation"),
    (0x3200, 0x32FF, "EnclosedCJKLettersAndMonths"),
    (0x1F000, 0x1F02F, "MahjongDomino"),
    (0x1F0A0, 0x1F0FF, "PlayingCards"),
    (0x1F100, 0x1F1FF, "EnclosedAlphanumericSupplement"),
    (0x1F200, 0x1F2FF, "EnclosedIdeographicSupplement"),
    (0x1F300, 0x1F5FF, "MiscSymbolsAndPictographs"),
    (0x1F600, 0x1F64F, "Emoticons"),
    (0x1F650, 0x1F67F, "OrnamentalDingbats"),
    (0x1F680, 0x1F6FF, "TransportAndMap"),
    (0x1F700, 0x1F77F, "Alchemical"),
    (0x1F780, 0x1F7FF, "GeometricShapesExtended"),
    (0x1F800, 0x1F8FF, "SupplementalArrowsC"),
    (0x1F900, 0x1F9FF, "SupplementalSymbolsAndPictographs"),
    (0x1FA00, 0x1FA6F, "ChessSymbols"),
    (0x1FA70, 0x1FAFF, "SymbolsAndPictographsExtendedA"),
]


def load_rows():
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..",
                        "002-emoji-transcription", "transcription.csv")
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            cps = [int(tok, 16) for tok in row["codepoints_hex"].split()]
            rows.append((int(row["index"]), row["arm"].strip(), cps))
    rows.sort(key=lambda r: r[0])
    assert len(rows) == 256
    assert [r[0] for r in rows] == list(range(1, 257))
    assert all(r[1] == ("A" if r[0] % 2 == 1 else "B") for r in rows)
    return rows


ROWS = load_rows()
BY_POS = dict((r[0], r) for r in ROWS)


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
    assert HEADER == 39
    assert all(b % 2 == 1 for b in S_BYTES), "s bytes all odd"
    assert len(set(S_BYTES)) == 9
    sel_rows = [BY_POS[p] for p in SEL]
    assert low_bytes(sel_rows) == HEADLINE_BODY, "sel9 body anchor"
    assert on_curve_body(HEADLINE_BODY), "H on curve anchor"
    assert oracle.compress(oracle.mul_jac(1)) == bytes.fromhex(
        "0279be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798")
    print("control_ok=True sel_positions=" +
          ",".join(str(p) for p in SEL))


# --- candidate bookkeeping: counted, deduplicated, label kept private ---

CANDIDATES = {}
GENERATED = [0]


def add(family, scalar):
    scalar %= N
    GENERATED[0] += 1
    if scalar == 0:
        return
    if scalar not in CANDIDATES:
        CANDIDATES[scalar] = family


def add_bytes(family, data):
    if not data:
        return
    add(family, int.from_bytes(data, "big"))
    add(family, int.from_bytes(data, "little"))


def add_stream_forms(family, stream):
    """First/last 32 bytes, tiled 32, whole-stream integer; both
    endiannesses via add_bytes. Caller supplies direction variants."""
    if not stream:
        return
    if len(stream) >= 32:
        add_bytes(family, stream[:32])
        add_bytes(family, stream[-32:])
    tiled = (stream * (32 // len(stream) + 1))[:32]
    add_bytes(family, tiled)
    add(family, int.from_bytes(stream, "big") % N)
    add(family, int.from_bytes(stream, "little") % N)


def add_seq_byte_forms(family, seq):
    for vals in (seq, list(reversed(seq))):
        add_stream_forms(family, bytes(v % 256 for v in vals))
    # Saturated byte form, forward only (big inter-block jumps clip).
    add_stream_forms(family, bytes(min(v, 255) for v in seq))


def add_seq_baseint_forms(family, seq, bases):
    for base in bases:
        for vals in (seq, list(reversed(seq))):
            value = 0
            for v in vals:
                value = (value * base + v) % N
            add(family, value)


def pack_bits(values, width, msb_first):
    mask = (1 << width) - 1
    out = bytearray((len(values) * width + 7) // 8)
    pos = 0
    for v in values:
        v &= mask
        for shift in range(width - 1, -1, -1):
            if (v >> shift) & 1:
                if msb_first:
                    out[pos // 8] |= 1 << (7 - pos % 8)
                else:
                    out[pos // 8] |= 1 << (pos % 8)
            pos += 1
    return bytes(out)


def add_seq_packed_forms(family, seq, widths):
    # Light forms (budget): first/last 32 bytes and whole-stream
    # integer, big-endian; forward sequence in both bit orders,
    # reversed sequence MSB-first. Byte/base-integer forms above
    # already cover little-endian and reversed readings.
    variants = [(seq, True), (seq, False),
                (list(reversed(seq)), True)]
    for width in widths:
        for vals, msb_first in variants:
            packed = pack_bits(vals, width, msb_first)
            if len(packed) >= 32:
                add(family, int.from_bytes(packed[:32], "big"))
                add(family, int.from_bytes(packed[-32:], "big"))
            add(family, int.from_bytes(packed, "big") % N)


# --- sorted distinct base sets ---

def base_of(row, gender_neutral):
    cp = row[2][0]
    if gender_neutral:
        return PERSON_MAP.get(cp, cp)
    return cp


def sorted_set(rows, gender_neutral):
    counts = Counter(base_of(r, gender_neutral) for r in rows)
    bases = sorted(counts)
    return bases, [counts[b] for b in bases]


def block_of(cp):
    for i, (lo, hi, _name) in enumerate(BLOCKS):
        if lo <= cp <= hi:
            return i
    return -1


def gap_sequences(bases):
    gaps = [bases[i + 1] - bases[i] for i in range(len(bases) - 1)]
    intra = []
    bmp = []
    astral = []
    for i, g in enumerate(gaps):
        lo, hi = bases[i], bases[i + 1]
        if block_of(lo) >= 0 and block_of(lo) == block_of(hi):
            intra.append(g)
        if hi < 0x10000:
            bmp.append(g)
        if lo >= 0x10000:
            astral.append(g)
    return gaps, intra, bmp, astral


def census(name, bases, mults):
    gaps, intra, bmp, astral = gap_sequences(bases)
    if gaps:
        assert sum(gaps) == bases[-1] - bases[0]
    buckets = [(1, 1), (2, 2), (3, 4), (5, 8), (9, 16), (17, 32),
               (33, 64), (65, 128), (129, 256), (257, 1024),
               (1025, 1 << 62)]
    hist = []
    for lo, hi in buckets:
        label = str(lo) + "-" + (str(hi) if hi < (1 << 62) else "inf")
        hist.append(label + ":" +
                    str(sum(1 for g in gaps if lo <= g <= hi)))
    mult_hist = Counter(mults)
    sorted_gaps = sorted(gaps)
    median = sorted_gaps[len(sorted_gaps) // 2] if sorted_gaps else 0
    mean = (sum(gaps) / len(gaps)) if gaps else 0
    print("census set=" + name +
          " distinct=" + str(len(bases)) +
          " rows=" + str(sum(mults)) +
          " min=" + format(bases[0], "X") +
          " max=" + format(bases[-1], "X") +
          " span=" + str(bases[-1] - bases[0] + 1) +
          " gaps=" + str(len(gaps)) +
          " gap_min=" + str(min(gaps) if gaps else 0) +
          " gap_max=" + str(max(gaps) if gaps else 0) +
          " gap_mean=" + str(round(mean, 2)) +
          " gap_median=" + str(median) +
          " gap_eq1=" + str(sum(1 for g in gaps if g == 1)) +
          " intra_block_gaps=" + str(len(intra)) +
          " bmp_gaps=" + str(len(bmp)) +
          " astral_gaps=" + str(len(astral)) +
          " mult_hist=" + ",".join(
              str(k) + ":" + str(mult_hist[k]) for k in sorted(mult_hist)) +
          " gap_hist=" + ",".join(hist))
    top = sorted(range(len(gaps)), key=lambda i: gaps[i],
                 reverse=True)[:5]
    for i in top:
        print("census_top_gap set=" + name +
              " lo=" + format(bases[i], "X") +
              " hi=" + format(bases[i + 1], "X") +
              " gap=" + str(gaps[i]))


def family_sorted_set(name, bases, mults):
    gaps, intra, bmp, astral = gap_sequences(bases)
    gap_seqs = [gaps, [g - 1 for g in gaps], intra,
                [g - 1 for g in intra], bmp, astral, mults]
    for seq in gap_seqs:
        if not seq:
            continue
        add_seq_byte_forms("gaps_byte", seq)
        add_seq_baseint_forms("gaps_baseint", seq, (64, 256, 257))
        add_seq_packed_forms("gaps_packed", seq, (6, 8, 12, 17))
    # Threshold bitstreams over the full gap sequence.
    if gaps:
        med = sorted(gaps)[len(gaps) // 2]
        for pred in (lambda g: g == 1, lambda g: g % 2 == 1,
                     lambda g: g > med, lambda g: g <= 8):
            bits = [1 if pred(g) else 0 for g in gaps]
            add_seq_packed_forms("gaps_packed", bits, (1,))
            add_seq_packed_forms("gaps_packed",
                                 [1 - b for b in bits], (1,))
    # Sorted bases themselves.
    add_seq_byte_forms("sorted_bases", [b & 0xFF for b in bases])
    add_seq_byte_forms("sorted_bases", [(b >> 8) & 0xFF for b in bases])
    offsets = [b - bases[0] for b in bases]
    add_seq_packed_forms("sorted_bases", offsets, (17,))
    add_seq_packed_forms("sorted_bases", bases, (21,))
    add_seq_baseint_forms("sorted_bases", bases, (1 << 21,))
    add_seq_baseint_forms("sorted_bases", offsets, (1 << 17,))
    # Weighted aggregates of the gap sequence.
    if gaps:
        add("gaps_baseint", sum((i + 1) * g for i, g in enumerate(gaps)))
        add("gaps_baseint", sum(g * g for g in gaps))
        prod = 1
        for g in gaps:
            prod = prod * g % N
        add("gaps_baseint", prod)


# --- presence / exclusion bitsets over a codepoint span ---

def presence_bitset(bases, lo, hi, msb_first):
    span = hi - lo + 1
    out = bytearray((span + 7) // 8)
    for b in bases:
        if lo <= b <= hi:
            pos = b - lo
            if msb_first:
                out[pos // 8] |= 1 << (7 - pos % 8)
            else:
                out[pos // 8] |= 1 << (pos % 8)
    return bytes(out), span


def exclusion_bitset(presence, span):
    out = bytearray(len(presence))
    for i in range(span):
        if not (presence[i // 8] >> (7 - i % 8)) & 1:
            out[i // 8] |= 1 << (7 - i % 8)
    return bytes(out)


def bitset_popcount(data):
    return sum(bin(byte).count("1") for byte in data)


def add_bitset_blocks(family, data, both_endian):
    for off in range(0, len(data), 32):
        block = data[off:off + 32]
        if len(block) < 32:
            block = block + bytes(32 - len(block))
        if both_endian:
            add_bytes(family, block)
        else:
            add(family, int.from_bytes(block, "big"))


def family_span_bitset(name, bases, lo, hi, full_variants):
    for msb_first in ((True, False) if full_variants else (True,)):
        presence, span = presence_bitset(bases, lo, hi, msb_first)
        inside = sum(1 for b in bases if lo <= b <= hi)
        assert bitset_popcount(presence) == inside
        # Exclusion is built in MSB-first layout; for the LSB-first
        # presence variant rebuild exclusion in the same bit order.
        if msb_first:
            exclusion = exclusion_bitset(presence, span)
        else:
            excl = bytearray(len(presence))
            present = set(b for b in bases if lo <= b <= hi)
            for cp in range(lo, hi + 1):
                if cp not in present:
                    pos = cp - lo
                    excl[pos // 8] |= 1 << (pos % 8)
            exclusion = bytes(excl)
        assert bitset_popcount(exclusion) == span - inside
        print("bitset set=" + name +
              " msb_first=" + str(msb_first) +
              " span_lo=" + format(lo, "X") +
              " span_hi=" + format(hi, "X") +
              " span=" + str(span) +
              " bytes=" + str(len(presence)) +
              " present=" + str(inside) +
              " density=" + str(round(inside / span, 5)))
        add_bitset_blocks("bitset_span", presence, full_variants)
        add_bitset_blocks("bitset_span", exclusion, False)
        if full_variants and msb_first:
            # Half-block-shifted windows and windows anchored at each
            # present codepoint (starting / ending at its byte).
            for off in range(16, len(presence), 32):
                window = presence[off:off + 32]
                window = window + bytes(32 - len(window))
                add("bitset_windows", int.from_bytes(window, "big"))
            seen_off = set()
            for b in bases:
                if not (lo <= b <= hi):
                    continue
                byte_off = (b - lo) // 8
                for start in (byte_off, max(0, byte_off - 31)):
                    if start in seen_off:
                        continue
                    seen_off.add(start)
                    window = presence[start:start + 32]
                    window = window + bytes(32 - len(window))
                    add("bitset_windows",
                        int.from_bytes(window, "big"))
                    add("bitset_windows",
                        int.from_bytes(window, "little"))


# --- inclusion / exclusion against emoji block ranges ---

def family_block_ranges(bases, label):
    present_set = set(bases)
    counts = []
    missing_counts = []
    union_cps = []
    for lo, hi, _name in BLOCKS:
        union_cps.extend(range(lo, hi + 1))
    union_presence = []
    outside = [b for b in bases if block_of(b) < 0]
    in_blocks = 0
    for lo, hi, name in BLOCKS:
        inside = [b for b in bases if lo <= b <= hi]
        in_blocks += len(inside)
        counts.append(len(inside))
        missing_counts.append((hi - lo + 1) - len(inside))
        print("block set=" + label + " name=" + name +
              " lo=" + format(lo, "X") + " hi=" + format(hi, "X") +
              " size=" + str(hi - lo + 1) +
              " present=" + str(len(inside)) +
              " missing=" + str((hi - lo + 1) - len(inside)) +
              " density=" + str(round(len(inside) / (hi - lo + 1), 4)))
        if not inside:
            continue
        presence, span = presence_bitset(inside, lo, hi, True)
        exclusion = exclusion_bitset(presence, span)
        assert bitset_popcount(presence) == len(inside)
        add_stream_forms("block_ranges", presence)
        add_stream_forms("block_ranges", exclusion)
        add_bitset_blocks("block_ranges", presence, True)
        add_bitset_blocks("block_ranges", exclusion, False)
        gaps = [inside[i + 1] - inside[i]
                for i in range(len(inside) - 1)]
        if gaps:
            add_seq_byte_forms("block_ranges", gaps)
            add_seq_baseint_forms("block_ranges", gaps, (64, 256))
            add_seq_packed_forms("block_ranges", gaps, (6, 8, 10))
        # End gaps to the block bounds: where the included set sits.
        add_seq_byte_forms("block_ranges",
                           [inside[0] - lo, hi - inside[-1]])
    assert in_blocks + len(outside) == len(bases)
    print("block_census set=" + label + " distinct=" + str(len(bases)) +
          " in_blocks=" + str(in_blocks) +
          " outside=" + str(len(outside)) +
          " outside_cps=" + ",".join(format(b, "X") for b in outside) +
          " union_size=" + str(len(union_cps)))
    # Block-count sequences (inclusion and exclusion counts per block).
    for seq in (counts, missing_counts):
        add_seq_byte_forms("block_counts_runs", seq)
        add_seq_baseint_forms("block_counts_runs", seq, (16, 64, 256))
        add_seq_packed_forms("block_counts_runs", seq, (4, 6, 8, 10))
    # Concatenated block-union presence / exclusion bitset.
    for cp in union_cps:
        union_presence.append(1 if cp in present_set else 0)
    for bits in (union_presence, [1 - b for b in union_presence]):
        for msb_first in (True, False):
            packed = pack_bits(bits, 1, msb_first)
            add_stream_forms("block_ranges", packed)
            add_bitset_blocks("block_ranges", packed, msb_first)
    # Run lengths of the union presence bitstream (absent/present runs
    # are the gap channel read through the block union).
    runs = []
    run = 1
    for i in range(1, len(union_presence)):
        if union_presence[i] == union_presence[i - 1]:
            run += 1
        else:
            runs.append(run)
            run = 1
    runs.append(run)
    print("block_union set=" + label + " runs=" + str(len(runs)) +
          " first_bit=" + str(union_presence[0]) +
          " max_run=" + str(max(runs)))
    add_seq_byte_forms("block_counts_runs", runs)
    add_seq_baseint_forms("block_counts_runs", runs, (64, 256, 257))
    add_seq_packed_forms("block_counts_runs", runs, (6, 8, 10, 12))
    # Missing / present codepoint low-byte blocks over the union.
    missing = [cp for cp in union_cps if cp not in present_set]
    present_in = [cp for cp in union_cps if cp in present_set]
    for seq in (missing, present_in):
        stream = bytes(cp & 0xFF for cp in seq)
        add_stream_forms("block_ranges", stream)
        add_bitset_blocks("block_ranges", stream, False)
        stream_hi = bytes((cp >> 8) & 0xFF for cp in seq)
        add_stream_forms("block_ranges", stream_hi)


def main():
    started = time.time()
    controls()
    arm_a = [r for r in ROWS if r[1] == "A"]
    arm_b = [r for r in ROWS if r[1] == "B"]
    sel_rows = [BY_POS[p] for p in SEL]
    complement = [r for r in ROWS if r[0] not in set(SEL)]
    subsets = [("full", ROWS), ("armA", arm_a), ("armB", arm_b),
               ("sel9", sel_rows), ("complement247", complement)]
    full_bases = None
    arm_sets = {}
    for gender_neutral in (False, True):
        suffix = "_gn" if gender_neutral else ""
        for name, rows in subsets:
            if gender_neutral and name in ("sel9", "complement247"):
                continue  # budget: gender-neutral variant on full/arms
            bases, mults = sorted_set(rows, gender_neutral)
            census(name + suffix, bases, mults)
            family_sorted_set(name + suffix, bases, mults)
            if not gender_neutral and name == "full":
                full_bases = bases
            if not gender_neutral and name in ("armA", "armB"):
                arm_sets[name] = set(bases)
        if gender_neutral:
            continue
        # Arm set algebra: intersection and differences as sorted sets.
        a_set = set(sorted_set(arm_a, gender_neutral)[0])
        b_set = set(sorted_set(arm_b, gender_neutral)[0])
        for name, members in (("arm_intersection", a_set & b_set),
                              ("armA_only", a_set - b_set),
                              ("armB_only", b_set - a_set),
                              ("arm_symdiff", a_set ^ b_set)):
            bases = sorted(members)
            if not bases:
                print("census set=" + name + suffix + " distinct=0")
                continue
            census(name + suffix, bases, [1] * len(bases))
            family_sorted_set(name + suffix, bases, [1] * len(bases))
    print("arm_overlap intersection=" +
          str(len(arm_sets["armA"] & arm_sets["armB"])) +
          " armA_only=" + str(len(arm_sets["armA"] - arm_sets["armB"])) +
          " armB_only=" + str(len(arm_sets["armB"] - arm_sets["armA"])) +
          " union=" + str(len(arm_sets["armA"] | arm_sets["armB"])))
    # Span bitsets: full set gets every variant; arms and the
    # gender-neutral full set get MSB-first presence/exclusion blocks
    # over their own span and over the full span (comparable layout).
    lo, hi = full_bases[0], full_bases[-1]
    family_span_bitset("full", full_bases, lo, hi, True)
    for name, rows in (("armA", arm_a), ("armB", arm_b)):
        bases, _mults = sorted_set(rows, False)
        family_span_bitset(name, bases, bases[0], bases[-1], False)
        family_span_bitset(name + "_fullspan", bases, lo, hi, False)
    gn_bases, _gn_mults = sorted_set(ROWS, True)
    family_span_bitset("full_gn", gn_bases, gn_bases[0], gn_bases[-1],
                       False)
    family_block_ranges(full_bases, "full")
    family_block_ranges(gn_bases, "full_gn")
    per_family = {}
    for fam in CANDIDATES.values():
        per_family[fam] = per_family.get(fam, 0) + 1
    for fam in sorted(per_family):
        print("family " + fam + " unique=" + str(per_family[fam]))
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
