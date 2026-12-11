#!/usr/bin/env python3
"""Seat 052 structural bitmask byte stream (Batch 06).

Hypothesis: one byte per emoji row built from sequence-syntax bits
(has skin-tone modifier U+1F3FB..U+1F3FF, has ZWJ U+200D, has VS16
U+FE0F, has gender sign U+2640/U+2642, multi-codepoint, has
facing-right U+27A1, has a person base, is arm A) forms a 256-byte
stream whose 32-byte windows / folds / sel9 tilings contain k or d.
Seat 050 proposed this lane: metadata (044) and codepoint streams
were read before, sequence syntax as data was not.

Coverage, bounded to keep unique oracle muls under ~6000:
- canonical assignment: full / arm A / arm B and each reversed,
  every 32-byte window, big- and little-endian scalars;
- inverted canonical: full and reversed, windows, BE+LE;
- 10 bounded bit-position permutations of canonical (byte
  rotations 1..7, bit reversal = MSB-first reading, swaps of bit
  pairs (0,7) and (3,4)): full stream, BE windows;
- 4 tone-value variants (tone value 0=none,1..5 in low 3 bits /
  high 3 bits / Gray-coded low 3 bits, and tone split into
  present/parity/high bits): full stream, BE windows;
- XOR-fold and add-fold of every stream above to 32 bytes, BE+LE;
- sel9 bytes (ascending and s-order) tiled to 32 under every
  assignment above, BE+LE.

Every unique candidate: one mul_jac, checked as k (x mod n == r,
z-free) and as d (compress == target). A hit prints HIT + family
only, never the scalar, never a WIF. Deterministic, pure stdlib,
exit 0 on a clean negative. No local execution was performed
(CI-only law); generated counts are exact by construction, unique
and hits are printed by CI.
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

TONE_LO, TONE_HI = 0x1F3FB, 0x1F3FF
ZWJ, VS16, FACING = 0x200D, 0xFE0F, 0x27A1
GENDER = (0x2640, 0x2642)
# Person-base heuristic: person/profession base ranges and singles.
# Documented as a heuristic, not asserted as ground truth.
PERSON_RANGES = ((0x1F466, 0x1F487), (0x1F9D1, 0x1F9DD))
PERSON_SINGLES = frozenset([
    0x1F3C3, 0x1F3CA, 0x1F3CB, 0x1F3CC, 0x1F574, 0x1F575,
    0x1F64B, 0x1F64C, 0x1F64D, 0x1F64E, 0x1F64F,
    0x1F6A3, 0x1F6B4, 0x1F6B5, 0x1F6B6,
    0x1F930, 0x1F931, 0x1F932, 0x1F933, 0x1F935, 0x1F936, 0x1F937,
    0x1F926, 0x1F9AF, 0x1F9BC, 0x1F9BD, 0x1F9CD, 0x1F9CE, 0x1F9CF,
])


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
SEL_ROWS = [BY_POS[p] for p in SEL]
SEL_SORDER_ROWS = [BY_POS[p] for p in S_BYTES]


def tone_value(cps):
    for cp in cps:
        if TONE_LO <= cp <= TONE_HI:
            return cp - TONE_LO + 1
    return 0


def has_person(cps):
    for cp in cps:
        if cp in PERSON_SINGLES:
            return True
        for lo, hi in PERSON_RANGES:
            if lo <= cp <= hi:
                return True
    return False


def features(row):
    # index, arm, cps -> 8 syntax bits in canonical order
    cps = row[2]
    return [
        tone_value(cps) > 0,
        ZWJ in cps,
        VS16 in cps,
        any(g in cps for g in GENDER),
        len(cps) > 1,
        FACING in cps,
        has_person(cps),
        row[1] == "A",
    ]


FEATURE_NAMES = ["tone", "zwj", "vs16", "gender", "multi",
                 "facing27A1", "person", "armA"]


def canonical_byte(row):
    byte = 0
    for i, bit in enumerate(features(row)):
        if bit:
            byte |= 1 << i
    return byte


def stream(rows, byte_fn):
    return bytes(byte_fn(r) for r in rows)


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
    assert HEADER == 39
    assert SEL == [11, 41, 43, 91, 137, 161, 171, 177, 217]
    assert all(b % 2 == 1 for b in S_BYTES)
    assert len(set(S_BYTES)) == 9
    assert low_bytes(SEL_ROWS) == H_BODY, "sel9 body anchor"
    assert on_curve_body(H_BODY), "H on curve anchor"
    assert oracle.compress(oracle.mul_jac(1)) == bytes.fromhex(
        "0279be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798")
    assert len(ARM_A) == 128 and len(ARM_B) == 128
    assert all(BY_POS[p][1] == "A" for p in SEL)
    counts = [0] * 8
    for row in ROWS:
        for i, bit in enumerate(features(row)):
            if bit:
                counts[i] += 1
    # Facing-right must actually occur or the bit is dead weight;
    # census itself is printed, not asserted to exact values.
    assert counts[5] > 0
    assert all(0 < c < 256 for c in counts)
    print("anchor_ok=True sel=%s" % ",".join(str(p) for p in SEL))
    for name, count in zip(FEATURE_NAMES, counts):
        print("census feature=%s rows=%d" % (name, count))


# --- assignments: name -> byte function over a row ---

def inverted_byte(row):
    return (~canonical_byte(row)) & 0xFF


def make_rotation(k):
    def fn(row):
        b = canonical_byte(row)
        return ((b << k) | (b >> (8 - k))) & 0xFF
    return fn


def bit_reversed_byte(row):
    b = canonical_byte(row)
    out = 0
    for i in range(8):
        if (b >> i) & 1:
            out |= 1 << (7 - i)
    return out


def make_swap(i, j):
    def fn(row):
        b = canonical_byte(row)
        bi = (b >> i) & 1
        bj = (b >> j) & 1
        b = (b & ~(1 << i)) | (bj << i)
        b = (b & ~(1 << j)) | (bi << j)
        return b & 0xFF
    return fn


PERM_ASSIGNMENTS = (
    [("rot%d" % k, make_rotation(k)) for k in range(1, 8)]
    + [("bitrev", bit_reversed_byte),
       ("swap07", make_swap(0, 7)),
       ("swap34", make_swap(3, 4))])


def five_bits(row):
    # zwj, vs16, gender, multi, facing in bits 0..4
    feats = features(row)
    byte = 0
    for i, idx in enumerate([1, 2, 3, 4, 5]):
        if feats[idx]:
            byte |= 1 << i
    return byte


def tone_low_byte(row):
    return (five_bits(row) << 3) | tone_value(row[2])


def tone_high_byte(row):
    return (tone_value(row[2]) << 5) | five_bits(row)


def tone_gray_byte(row):
    v = tone_value(row[2])
    return (five_bits(row) << 3) | (v ^ (v >> 1))


def tone_split_byte(row):
    v = tone_value(row[2])
    byte = five_bits(row) << 3
    if v > 0:
        byte |= 1
    if v % 2 == 1:
        byte |= 2
    if v >= 3:
        byte |= 4
    return byte


TONE_ASSIGNMENTS = [("tone_low", tone_low_byte),
                    ("tone_high", tone_high_byte),
                    ("tone_gray", tone_gray_byte),
                    ("tone_split", tone_split_byte)]

ALL_ASSIGNMENTS = ([("canonical", canonical_byte),
                    ("inverted", inverted_byte)]
                   + PERM_ASSIGNMENTS + TONE_ASSIGNMENTS)


# --- candidate checking ---

STATS = {}
SEEN = set()
HITS = 0
MULS = 0


def check(family, value):
    global HITS, MULS
    gen, uniq, hits = STATS.get(family, (0, 0, 0))
    gen += 1
    value %= N
    if value == 0 or value in SEEN:
        STATS[family] = (gen, uniq, hits)
        return
    SEEN.add(value)
    uniq += 1
    MULS += 1
    point = oracle.mul_jac(value)
    is_k = (point[0] % N) == R_REAL
    is_d = oracle.compress(point) == oracle.TARGET_PUBKEY
    if is_k or is_d:
        hits += 1
        HITS += 1
        print("HIT family=%s as_k=%s as_d=%s" % (family, is_k, is_d))
    STATS[family] = (gen, uniq, hits)


def check_windows(family, data, both_endian):
    assert len(data) >= 32
    for start in range(len(data) - 31):
        window = data[start:start + 32]
        check(family, int.from_bytes(window, "big"))
        if both_endian:
            check(family, int.from_bytes(window, "little"))


def fold(data, add):
    acc = bytearray(32)
    for i, b in enumerate(data):
        if add:
            acc[i % 32] = (acc[i % 32] + b) & 0xFF
        else:
            acc[i % 32] ^= b
    return bytes(acc)


def tile(data, length=32):
    return bytes(data[i % len(data)] for i in range(length))


def run_families():
    fold_streams = []

    # Canonical: full / arm A / arm B, each forward and reversed.
    for rows in (ROWS, ARM_A, ARM_B):
        data = stream(rows, canonical_byte)
        assert len(data) == len(rows)
        for variant in (data, data[::-1]):
            check_windows("canonical_window", variant, True)
            fold_streams.append(variant)

    # Inverted canonical: full and reversed.
    data = stream(ROWS, inverted_byte)
    for variant in (data, data[::-1]):
        check_windows("inverted_window", variant, True)
        fold_streams.append(variant)

    # Bounded bit-position permutations: full stream, BE windows.
    for name, fn in PERM_ASSIGNMENTS:
        data = stream(ROWS, fn)
        check_windows("perm_window", data, False)
        fold_streams.append(data)

    # Tone-value variants: full stream, BE windows.
    for name, fn in TONE_ASSIGNMENTS:
        data = stream(ROWS, fn)
        check_windows("tone_window", data, False)
        fold_streams.append(data)

    # XOR / add folds of every stream above to 32 bytes, BE+LE.
    assert len(fold_streams) == 22
    for data in fold_streams:
        for add in (False, True):
            folded = fold(data, add)
            check("fold", int.from_bytes(folded, "big"))
            check("fold", int.from_bytes(folded, "little"))

    # sel9 bytes tiled to 32 under every assignment, both orders.
    assert len(ALL_ASSIGNMENTS) == 16
    for name, fn in ALL_ASSIGNMENTS:
        for rows in (SEL_ROWS, SEL_SORDER_ROWS):
            data = tile(stream(rows, fn))
            check("sel9_tiled", int.from_bytes(data, "big"))
            check("sel9_tiled", int.from_bytes(data, "little"))


def main():
    started = time.time()
    anchors()
    run_families()
    total_gen = 0
    total_uniq = 0
    for family in sorted(STATS):
        gen, uniq, hits = STATS[family]
        total_gen += gen
        total_uniq += uniq
        print("family=%s generated=%d unique=%d hits=%d"
              % (family, gen, uniq, hits))
    # Exact generated counts by construction:
    # canonical_window 2 endian x 2 directions x (225+97+97) = 1676
    # inverted_window  2 endian x 2 directions x 225         =  900
    # perm_window      10 assignments x 225 BE windows       = 2250
    # tone_window       4 assignments x 225 BE windows       =  900
    # fold             22 streams x 2 folds x 2 endian       =   88
    # sel9_tiled       16 assignments x 2 orders x 2 endian  =   64
    assert STATS["canonical_window"][0] == 1676
    assert STATS["inverted_window"][0] == 900
    assert STATS["perm_window"][0] == 2250
    assert STATS["tone_window"][0] == 900
    assert STATS["fold"][0] == 88
    assert STATS["sel9_tiled"][0] == 64
    assert total_gen == 5878
    assert MULS == total_uniq <= total_gen
    print("total_generated=%d total_unique=%d oracle_muls=%d hits=%d "
          "elapsed=%.2fs" % (total_gen, total_uniq, MULS, HITS,
                             time.time() - started))
    if HITS:
        print("HIT")
    else:
        print("hits=0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
