#!/usr/bin/env python3
"""Seat 053 (Batch 06): novelty / first-occurrence bitstreams.

Hypothesis: the 256-emoji spiral (in-out draw order, arm A odd
positions, arm B even) may carry k (or d) in WHERE glyphs are new
rather than in what they are. One bit per position -- first
occurrence of its class, last occurrence, singleton, occurrence
parity, repeat-of-previous, first-in-arm, and kin -- gives exactly
256 bits = 32 bytes, an exact-form scalar with no hashing and no
padding choices. Earlier seats read class-id streams, tone/gender
bit planes and pair-relation bits; none packed the novelty pattern
itself. The 129-class base+gender-neutral structure (mean class
size ~1.984, near-pairing) makes its first-occurrence stream
~half ones; the 153-class full equivalence is the control level.

Equivalence levels (keys per position; class counts are PRINTED,
not asserted -- only 256 rows / alternating arms are asserted):
  exact_raw            full codepoint tuple as transcribed
  tone_vs_stripped     skin-tone modifiers and VS15/VS16 removed
  neutral_zwj_gender   tones + VS removed; gender signs (U+2640,
                       U+2642) removed together with a directly
                       preceding ZWJ (U+200D), so no dangling joiner
  full_equivalence     seat 005/018 definition: tone+VS stripped,
                       gender sign + preceding ZWJ removed, person
                       map applied (man/woman->person etc.), hair
                       components + preceding ZWJ removed, facing-
                       right U+27A1 + preceding ZWJ removed
                       (expected 153 classes, printed actual)
  base_raw             first codepoint only
  base_gender_neutral  first codepoint through the person map
                       (expected 129 classes, printed actual)

18 bit channels per level (108 total), all in draw order:
first, last, singleton, in_repeat_class, occ_parity (0-based
occurrence index odd), size_parity (class size odd), second_occ,
occ_ge2, penultimate, prev_same_adjacent (repeat-of-previous),
prev_same_arm (same key two positions back), next_same_adjacent,
first_in_arm, seen_other_arm_before, distinct_parity_sofar
(parity of distinct classes seen up to and including here),
repeat_parity_sofar, first_or_last, middle_occurrence.
Complements (repeat = not first, seen_same_arm_before = not
first_in_arm) are covered by the inverted packing forms.

Families (generated counts exact by construction):
  exact_forms   108 channels x 6: MSB pack (bit i -> 2^(255-i)),
                LSB pack (bit i -> 2^i; identical to reversed
                order packed MSB), inverted MSB, inverted LSB,
                byte-order-reversed MSB, per-byte bit-reversed MSB
  rotations     108 x 17 constants x {MSB, inverted MSB}, rotated
                left within 256 bits. Constants: the 9 sel9/s-byte
                values {11,41,43,91,137,161,171,177,217}, date
                constants {5, 6, 26, 2026 mod 256, (2026+6+5)
                mod 256, 20260605 mod 256}, and {1, 128}
  arm_halves    108 x 9: A||B, B||A, inv(A||B), inv(B||A),
                (A xor B) tiled, (A and B) tiled, (A or B) tiled,
                A tiled, B tiled -- A/B are the 128-bit MSB packs
                of the odd/even position bits. (Interleaving A/B
                reproduces the full MSB pack, so it is not a
                separate form.)
  cross_logic   primary channels (first/last/occ_parity per level,
                18) unordered pairs x {xor, and, or} on the full
                256-bit MSB packs
  cross_halves  ordered primary pairs: A-half of X || B-half of Y
Total generated = 648 + 3672 + 972 + 459 + 306 = 6057.

Candidates are deduplicated globally by scalar value mod n (zero
skipped and counted); each unique scalar gets one oracle.mul_jac,
checked as k (x mod n == r, which also covers -k) and as d
(compressed point == target pubkey, or prefix-flipped == target,
which covers -d at no extra mul). A hit prints HIT plus counts
only -- never the scalar, channel or family. Deterministic, pure
stdlib, no network, exit 0 on a clean negative (and on a hit).
No local execution was performed; CI is the judge.
"""
import csv
import os
import sys
import time
from collections import Counter

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "tools"))
import oracle  # noqa: E402

N = oracle.N
HEADER, R_REAL, S_REAL = oracle.decode_signature()
S_BYTES = list(S_REAL.to_bytes(9, "big"))
SEL = sorted(S_BYTES)
HEADLINE_BODY = bytes.fromhex(
    "1dffd7ff0d400f0afcc3fdcefc0d400"
    "f0da10f3a390f77ff0d400f68fe0d080f")

ZWJ = 0x200D
VS = (0xFE0E, 0xFE0F)
TONES = tuple(range(0x1F3FB, 0x1F400))
HAIR = (0x1F9B0, 0x1F9B1, 0x1F9B2, 0x1F9B3)
GENDER_SIGNS = (0x2640, 0x2642)
DIRECTION = 0x27A1
# Person-equivalence map, identical to seats 005/018.
PERSON_MAP = {
    0x1F468: 0x1F9D1, 0x1F469: 0x1F9D1,
    0x1F474: 0x1F9D3, 0x1F475: 0x1F9D3,
    0x1F466: 0x1F9D2, 0x1F467: 0x1F9D2,
    0x1F934: 0x1FAC5, 0x1F478: 0x1FAC5,
    0x1F471: 0x1F9D1,
    0x1F9D4: 0x1F9D1,
    0x1F483: 0x1F57A,
    0x1F930: 0x1FAC4, 0x1FAC3: 0x1FAC4,
    0x1F385: 0x1F9D1, 0x1F936: 0x1F9D1,
    0x1F470: 0x1F9D1, 0x1F935: 0x1F9D1,
}
MASK256 = (1 << 256) - 1
ROTATIONS = sorted(set(SEL) | {5, 6, 26, 2026 % 256,
                               (2026 + 6 + 5) % 256, 20260605 % 256,
                               1, 128})


def load_rows():
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..",
                        "002-emoji-transcription", "transcription.csv")
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            rows.append({
                "index": int(row["index"]),
                "arm": row["arm"].strip(),
                "cps": tuple(int(tok, 16)
                             for tok in row["codepoints_hex"].split()),
            })
    rows.sort(key=lambda r: r["index"])
    return rows


ROWS = load_rows()
BY_POS = dict((r["index"], r) for r in ROWS)


# --- equivalence levels ---------------------------------------------------

def strip_tone_vs(cps):
    return tuple(c for c in cps if c not in TONES and c not in VS)


def drop_with_zwj(cps, drop, person_map):
    """Remove codepoints in drop, plus a directly preceding ZWJ."""
    out = []
    for c in cps:
        if c in drop:
            if out and out[-1] == ZWJ:
                out.pop()
            continue
        out.append(person_map.get(c, c) if person_map else c)
    return tuple(out)


def neutral_zwj_gender(cps):
    return drop_with_zwj(strip_tone_vs(cps), GENDER_SIGNS, None)


def full_equivalence(cps):
    step = drop_with_zwj(strip_tone_vs(cps), GENDER_SIGNS, PERSON_MAP)
    step = drop_with_zwj(step, HAIR, None)
    return drop_with_zwj(step, (DIRECTION,), None)


LEVELS = [
    ("exact_raw", lambda cps: cps),
    ("tone_vs_stripped", strip_tone_vs),
    ("neutral_zwj_gender", neutral_zwj_gender),
    ("full_equivalence", full_equivalence),
    ("base_raw", lambda cps: (cps[0],)),
    ("base_gender_neutral",
     lambda cps: (PERSON_MAP.get(cps[0], cps[0]),)),
]


# --- novelty channels -----------------------------------------------------

def level_channels(keys):
    """18 named 256-bit channels for one level's per-position keys."""
    sizes = Counter(keys)
    occ = []
    seen_count = Counter()
    for k in keys:
        occ.append(seen_count[k])
        seen_count[k] += 1
    distinct_sofar = []
    seen_keys = set()
    for k in keys:
        seen_keys.add(k)
        distinct_sofar.append(len(seen_keys))
    first_in_arm = []
    seen_arm = {"A": set(), "B": set()}
    seen_other_before = []
    seen_by_arm = {"A": set(), "B": set()}
    for i, k in enumerate(keys):
        arm = ROWS[i]["arm"]
        other = "B" if arm == "A" else "A"
        first_in_arm.append(1 if k not in seen_arm[arm] else 0)
        seen_other_before.append(1 if k in seen_by_arm[other] else 0)
        seen_arm[arm].add(k)
        seen_by_arm[arm].add(k)

    def bits(fn):
        return [1 if fn(i) else 0 for i in range(256)]

    channels = [
        ("first", bits(lambda i: occ[i] == 0)),
        ("last", bits(lambda i: occ[i] == sizes[keys[i]] - 1)),
        ("singleton", bits(lambda i: sizes[keys[i]] == 1)),
        ("in_repeat_class", bits(lambda i: sizes[keys[i]] > 1)),
        ("occ_parity", bits(lambda i: occ[i] % 2 == 1)),
        ("size_parity", bits(lambda i: sizes[keys[i]] % 2 == 1)),
        ("second_occ", bits(lambda i: occ[i] == 1)),
        ("occ_ge2", bits(lambda i: occ[i] >= 2)),
        ("penultimate",
         bits(lambda i: occ[i] == sizes[keys[i]] - 2)),
        ("prev_same_adjacent",
         bits(lambda i: i > 0 and keys[i] == keys[i - 1])),
        ("prev_same_arm",
         bits(lambda i: i > 1 and keys[i] == keys[i - 2])),
        ("next_same_adjacent",
         bits(lambda i: i < 255 and keys[i] == keys[i + 1])),
        ("first_in_arm", first_in_arm),
        ("seen_other_arm_before", seen_other_before),
        ("distinct_parity_sofar",
         bits(lambda i: distinct_sofar[i] % 2 == 1)),
        ("repeat_parity_sofar",
         bits(lambda i: (i + 1 - distinct_sofar[i]) % 2 == 1)),
        ("first_or_last",
         bits(lambda i: occ[i] == 0
              or occ[i] == sizes[keys[i]] - 1)),
        ("middle_occurrence",
         bits(lambda i: 0 < occ[i] < sizes[keys[i]] - 1)),
    ]
    for _name, channel_bits in channels:
        assert len(channel_bits) == 256
    # Construction tautologies, safe to assert: exactly one first
    # and one last per class.
    assert sum(dict(channels)["first"]) == len(sizes)
    assert sum(dict(channels)["last"]) == len(sizes)
    return channels, len(sizes)


# --- packing --------------------------------------------------------------

def pack_msb(channel_bits):
    value = 0
    for b in channel_bits:
        value = (value << 1) | b
    return value


def pack_lsb(channel_bits):
    value = 0
    for i, b in enumerate(channel_bits):
        value |= b << i
    return value


def byte_reversed(value):
    return int.from_bytes(value.to_bytes(32, "big")[::-1], "big")


def byte_bit_reversed(value):
    out = 0
    for byte in value.to_bytes(32, "big"):
        rev = int(format(byte, "08b")[::-1], 2)
        out = (out << 8) | rev
    return out


def rotl256(value, shift):
    shift %= 256
    return ((value << shift) | (value >> (256 - shift))) & MASK256 \
        if shift else value & MASK256


# --- candidate collection -------------------------------------------------

CANDIDATES = {}
GENERATED = [0]
SKIPPED_ZERO = [0]
FAMILY_GENERATED = {}


def add(family, value):
    GENERATED[0] += 1
    FAMILY_GENERATED[family] = FAMILY_GENERATED.get(family, 0) + 1
    scalar = value % N
    if scalar == 0:
        SKIPPED_ZERO[0] += 1
        return
    if scalar not in CANDIDATES:
        CANDIDATES[scalar] = family


def build(all_channels):
    primary = []  # (name, msb pack, a-half, b-half)
    for level_name, channels in all_channels:
        for chan_name, channel_bits in channels:
            msb = pack_msb(channel_bits)
            lsb = pack_lsb(channel_bits)
            for value in (msb, lsb, msb ^ MASK256, lsb ^ MASK256,
                          byte_reversed(msb), byte_bit_reversed(msb)):
                add("exact_forms", value)
            for shift in ROTATIONS:
                add("rotations", rotl256(msb, shift))
                add("rotations", rotl256(msb ^ MASK256, shift))
            a_half = pack_msb(channel_bits[0::2])
            b_half = pack_msb(channel_bits[1::2])
            assert len(channel_bits[0::2]) == 128
            assert len(channel_bits[1::2]) == 128
            for value in ((a_half << 128) | b_half,
                          (b_half << 128) | a_half,
                          ((a_half << 128) | b_half) ^ MASK256,
                          ((b_half << 128) | a_half) ^ MASK256,
                          ((a_half ^ b_half) << 128) | (a_half ^ b_half),
                          ((a_half & b_half) << 128) | (a_half & b_half),
                          ((a_half | b_half) << 128) | (a_half | b_half),
                          (a_half << 128) | a_half,
                          (b_half << 128) | b_half):
                add("arm_halves", value)
            if chan_name in ("first", "last", "occ_parity"):
                primary.append((level_name + ":" + chan_name,
                                msb, a_half, b_half))
    assert len(primary) == 18, len(primary)
    for i in range(len(primary)):
        for j in range(len(primary)):
            if i < j:
                add("cross_logic", primary[i][1] ^ primary[j][1])
                add("cross_logic", primary[i][1] & primary[j][1])
                add("cross_logic", primary[i][1] | primary[j][1])
            if i != j:
                add("cross_halves",
                    (primary[i][2] << 128) | primary[j][3])


# --- controls (proven invariants only) ------------------------------------

def controls():
    assert len(ROWS) == 256
    assert [r["index"] for r in ROWS] == list(range(1, 257))
    assert all(r["arm"] == ("A" if r["index"] % 2 == 1 else "B")
               for r in ROWS)
    assert HEADER == 39
    assert S_BYTES == [0x5B, 0x89, 0x0B, 0x29, 0x2B,
                       0xA1, 0xAB, 0xD9, 0xB1]
    assert SEL == [11, 41, 43, 91, 137, 161, 171, 177, 217]
    assert all(p % 2 == 1 for p in SEL)
    body = bytes(cp & 0xFF for p in SEL for cp in BY_POS[p]["cps"])
    assert body == HEADLINE_BODY, "sel9 body anchor"
    assert oracle.mul_jac(1) == oracle.G
    assert not oracle.is_hit(1)
    print("control_ok=True rows=256 arms_alternating=True "
          "rotations=" + str(len(ROTATIONS)))


def main():
    started = time.time()
    controls()
    all_channels = []
    for level_name, fn in LEVELS:
        keys = [fn(r["cps"]) for r in ROWS]
        channels, n_classes = level_channels(keys)
        all_channels.append((level_name, channels))
        popcounts = [sum(b) for _n, b in channels]
        print("level=" + level_name +
              " classes=" + str(n_classes) +
              " channels=" + str(len(channels)) +
              " popcount_min=" + str(min(popcounts)) +
              " popcount_max=" + str(max(popcounts)) +
              " first_popcount=" +
              str(sum(dict(channels)["first"])))
    build(all_channels)
    # Exact by construction: 108 channels; primary set 18.
    assert FAMILY_GENERATED == {"exact_forms": 648,
                                "rotations": 3672,
                                "arm_halves": 972,
                                "cross_logic": 459,
                                "cross_halves": 306}, FAMILY_GENERATED
    assert GENERATED[0] == 6057, GENERATED[0]
    per_family = {}
    for fam in CANDIDATES.values():
        per_family[fam] = per_family.get(fam, 0) + 1
    for fam in sorted(FAMILY_GENERATED):
        print("family " + fam +
              " generated=" + str(FAMILY_GENERATED[fam]) +
              " unique=" + str(per_family.get(fam, 0)))
    hits_k = 0
    hits_d = 0
    muls = 0
    for scalar in CANDIDATES:
        point = oracle.mul_jac(scalar)
        muls += 1
        if point is None:
            continue
        if point[0] % N == R_REAL:
            hits_k += 1
        comp = oracle.compress(point)
        flipped = bytes([comp[0] ^ 1]) + comp[1:]
        if comp == oracle.TARGET_PUBKEY or \
                flipped == oracle.TARGET_PUBKEY:
            hits_d += 1
    hits = hits_k + hits_d
    print("generated=" + str(GENERATED[0]) +
          " unique=" + str(len(CANDIDATES)) +
          " skipped_zero=" + str(SKIPPED_ZERO[0]) +
          " oracle_muls=" + str(muls) +
          " hits_k=" + str(hits_k) +
          " hits_d=" + str(hits_d) +
          " hits=" + str(hits))
    if hits:
        print("HIT count=" + str(hits))
    print("elapsed_s=" + str(round(time.time() - started, 2)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
