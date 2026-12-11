#!/usr/bin/env python3
"""Seat 043 (Batch 05): arm-pair relation bitstream.

Hypothesis (seat 040 Batch 05 ranking item 3): the 128 A/B pairs may
carry k (or d) not in either arm as a stream, but in the RELATIONS
between the two members of each pair -- same base, tone difference,
length difference, gender match, category match -- one bit per pair,
128 bits per relation channel, two channels combined into a 256-bit
scalar. Pair relations were never read by earlier seats: seat 014
riffled/interleaved the complementary glyph stream, seat 032 read
arm-B neighbours of sel9 as a mirror point, seat 037 xored/added/
subtracted arm-A vs arm-B length/tone/gap DIGIT sequences bytewise
(not relation bits), seat 026 took bit planes of glyph streams.

Pairing definition (explicit, from draw order): the transcription
index is the in-out draw order, arm A on odd positions, arm B on
even positions, alternating. Primary pairing P_forward pairs
adjacent draw-order neighbours (A_i, B_i) = positions (2i-1, 2i)
for i = 1..128. Guard pairing P_shifted pairs the other adjacency,
(B_i, A_{i+1}) = positions (2i, 2i+1) for i = 1..127 plus the wrap
pair (256, 1), so an off-by-one in where pairs start is covered.
In both pairings the first-listed member is "a", the second "b";
directional bits (a greater than b) follow that orientation.

22 relation bit channels per pairing (128 bits each), packed in
pair order and in reversed pair order (plus LSB-first and
complement forms for single channels). Two 128-bit halves combine
by concatenation, bit interleaving, XOR, addition and subtraction
(mod 2^128, then tiled / mirror-tiled to 256 bits). A multi-bit
family packs 2-bit relation codes (128 pairs = exactly 256 bits),
4-bit flag nibbles and 8-bit relation bytes with fold reductions.

Every generated candidate is counted, deduplicated globally by
scalar value, and each unique scalar is checked once with
oracle.mul_jac in both roles: k iff point.x mod n == r (z-free),
d iff compress(point) == target pubkey. A hit prints HIT plus
counts only -- never the scalar, family, channel or pairing.
Deterministic, pure stdlib, no network, exit 0 on a clean
negative (and on a hit). No local execution was performed;
CI is the judge.
"""
import csv
import os
import sys
import time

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

TONE_CPS = (0x1F3FB, 0x1F3FC, 0x1F3FD, 0x1F3FE, 0x1F3FF)
ZWJ_CP = 0x200D
VS16_CP = 0xFE0F
FEMALE_CP = 0x2640
MALE_CP = 0x2642
MODIFIER_CPS = TONE_CPS + (ZWJ_CP, VS16_CP, FEMALE_CP, MALE_CP)
MASK128 = (1 << 128) - 1

FEMALE_WORDS = ("woman", "women", "princess", "queen", "girl",
                "mother", "grandmother", "bride", "female", "lady",
                "actress", "heroine", "nun", "pregnant", "mrs",
                "miss", "ballerina", "goddess", "witch", "mermaid",
                "fairy")
MALE_WORDS = ("man", "men", "prince", "king", "boy", "father",
              "grandfather", "groom", "male", "actor", "hero",
              "priest", "mr", "god", "wizard", "merman", "santa",
              "cowboy", "mage")
# Note: token-exact matching, so "woman" never matches "man".


def load_rows():
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..",
                        "002-emoji-transcription", "transcription.csv")
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            cps = [int(tok, 16) for tok in row["codepoints_hex"].split()]
            rows.append({
                "index": int(row["index"]),
                "arm": row["arm"].strip(),
                "cps": cps,
                "name": row["name"].strip().lower(),
                "skin_tone": row["skin_tone"].strip().lower(),
            })
    rows.sort(key=lambda r: r["index"])
    return rows


ROWS = load_rows()
BY_POS = dict((r["index"], r) for r in ROWS)


# --- per-glyph attributes ------------------------------------------------

def tones(row):
    return [cp - 0x1F3FB + 1 for cp in row["cps"] if cp in TONE_CPS]


def first_tone(row):
    found = tones(row)
    return found[0] if found else 0


def stripped(row):
    """Codepoints with skin-tone modifiers removed."""
    return [cp for cp in row["cps"] if cp not in TONE_CPS]


def neutral(row):
    """Tones, gender signs and VS16 removed (ZWJ kept)."""
    drop = TONE_CPS + (FEMALE_CP, MALE_CP, VS16_CP)
    return [cp for cp in row["cps"] if cp not in drop]


def nonmodifier_set(row):
    return set(cp for cp in row["cps"] if cp not in MODIFIER_CPS)


def utf8_len(row):
    total = 0
    for cp in row["cps"]:
        if cp < 0x80:
            total += 1
        elif cp < 0x800:
            total += 2
        elif cp < 0x10000:
            total += 3
        else:
            total += 4
    return total


def explicit_gender(row):
    if FEMALE_CP in row["cps"]:
        return "F"
    if MALE_CP in row["cps"]:
        return "M"
    return "U"


def gender_class(row):
    """Explicit sign first, else exact name-token heuristic, else U."""
    explicit = explicit_gender(row)
    if explicit != "U":
        return explicit
    tokens = row["name"].replace(":", " ").replace(",", " ").split()
    if any(tok in FEMALE_WORDS for tok in tokens):
        return "F"
    if any(tok in MALE_WORDS for tok in tokens):
        return "M"
    return "U"


def category_block(row):
    """Coarse Unicode block id of the first codepoint."""
    cp = row["cps"][0]
    blocks = ((0x2600, 0x27BF), (0x2B00, 0x2BFF), (0x1F000, 0x1F2FF),
              (0x1F300, 0x1F5FF), (0x1F600, 0x1F64F),
              (0x1F650, 0x1F67F), (0x1F680, 0x1F6FF),
              (0x1F900, 0x1F9FF), (0x1FA70, 0x1FAFF))
    for idx, bounds in enumerate(blocks):
        if bounds[0] <= cp <= bounds[1]:
            return idx
    return len(blocks)


# --- relation bit channels ------------------------------------------------

def channel_bits(pairs):
    """22 named 128-bit relation channels for one pairing.

    pairs: list of 128 (a_row, b_row) in pair order.
    Returns list of (name, bits) with bits a list of 128 ints 0/1
    in pair order.
    """
    def bits(fn):
        return [1 if fn(a, b) else 0 for a, b in pairs]

    channels = [
        ("same_first_cp",
         bits(lambda a, b: a["cps"][0] == b["cps"][0])),
        ("same_base_stripped",
         bits(lambda a, b: stripped(a) == stripped(b))),
        ("same_base_neutral",
         bits(lambda a, b: neutral(a) == neutral(b))),
        ("shared_any_cp",
         bits(lambda a, b: bool(set(a["cps"]) & set(b["cps"])))),
        ("shared_nonmodifier_cp",
         bits(lambda a, b: bool(nonmodifier_set(a) &
                                nonmodifier_set(b)))),
        ("tone_eq_first",
         bits(lambda a, b: first_tone(a) == first_tone(b))),
        ("tone_a_gt_b",
         bits(lambda a, b: first_tone(a) > first_tone(b))),
        ("tone_diff_odd",
         bits(lambda a, b: (first_tone(a) - first_tone(b)) % 2 == 1)),
        ("both_toned",
         bits(lambda a, b: bool(tones(a)) and bool(tones(b)))),
        ("tone_count_eq",
         bits(lambda a, b: len(tones(a)) == len(tones(b)))),
        ("len_eq",
         bits(lambda a, b: len(a["cps"]) == len(b["cps"]))),
        ("len_a_gt_b",
         bits(lambda a, b: len(a["cps"]) > len(b["cps"]))),
        ("len_diff_odd",
         bits(lambda a, b: (len(a["cps"]) - len(b["cps"])) % 2 == 1)),
        ("utf8len_eq",
         bits(lambda a, b: utf8_len(a) == utf8_len(b))),
        ("gender_explicit_eq",
         bits(lambda a, b: explicit_gender(a) == explicit_gender(b))),
        ("gender_class_eq",
         bits(lambda a, b: gender_class(a) == gender_class(b))),
        ("gender_class_opposite",
         bits(lambda a, b: set((gender_class(a), gender_class(b))) ==
              set(("F", "M")))),
        ("category_block_eq",
         bits(lambda a, b: category_block(a) == category_block(b))),
        ("category_block_a_gt_b",
         bits(lambda a, b: category_block(a) > category_block(b))),
        ("zwj_presence_eq",
         bits(lambda a, b: (ZWJ_CP in a["cps"]) ==
              (ZWJ_CP in b["cps"]))),
        ("vs16_presence_eq",
         bits(lambda a, b: (VS16_CP in a["cps"]) ==
              (VS16_CP in b["cps"]))),
        ("skin_tone_field_eq",
         bits(lambda a, b: a["skin_tone"] == b["skin_tone"])),
    ]
    assert len(channels) == 22
    assert all(len(b) == 128 for _name, b in channels)
    return channels


def pack_msb(bits):
    """First pair is the most significant bit; 128 bits -> int."""
    value = 0
    for bit in bits:
        value = (value << 1) | bit
    return value


def pack_lsb(bits):
    """First pair is bit 0 of byte 0, bytes big-endian overall:
    bit i goes to position i within a little-endian bit order."""
    value = 0
    for i, bit in enumerate(bits):
        if bit:
            value |= 1 << i
    return value


def bitrev128(value):
    result = 0
    for _ in range(128):
        result = (result << 1) | (value & 1)
        value >>= 1
    return result


def interleave128(x, y):
    """256-bit value: bits of x at even positions from the top,
    bits of y interleaved after each x bit (x bit first)."""
    result = 0
    for i in range(127, -1, -1):
        result = (result << 1) | ((x >> i) & 1)
        result = (result << 1) | ((y >> i) & 1)
    return result


# --- candidate bookkeeping -------------------------------------------------

CANDIDATES = {}
GENERATED = [0]
SKIPPED_ZERO = [0]
FAMILY_GENERATED = {}


def add(family, scalar):
    GENERATED[0] += 1
    FAMILY_GENERATED[family] = FAMILY_GENERATED.get(family, 0) + 1
    scalar %= N
    if scalar == 0:
        SKIPPED_ZERO[0] += 1
        return
    if scalar not in CANDIDATES:
        CANDIDATES[scalar] = family


def forms_of(bits):
    """5 128-bit forms: fwd MSB, reversed-pair-order MSB, fwd LSB,
    complement fwd, complement reversed."""
    fwd = pack_msb(bits)
    rev = pack_msb(list(reversed(bits)))
    return [fwd, rev, pack_lsb(bits),
            fwd ^ MASK128, rev ^ MASK128]


def family_single(channels):
    # 22 channels x 5 forms x 3 expansions (tile, high, low) = 330.
    for _name, bits in channels:
        for value in forms_of(bits):
            add("single", (value << 128) | value)
            add("single", value << 128)
            add("single", value)


def family_concat_interleave(channels):
    # Ordered distinct channel pairs 22*21 = 462, x 4 variants
    # (concat fwd, concat reversed-order, interleave fwd,
    # interleave reversed-order) = 1848.
    fwd = [pack_msb(bits) for _name, bits in channels]
    rev = [pack_msb(list(reversed(bits))) for _name, bits in channels]
    for i in range(22):
        for j in range(22):
            if i == j:
                continue
            add("concat_interleave", (fwd[i] << 128) | fwd[j])
            add("concat_interleave", (rev[i] << 128) | rev[j])
            add("concat_interleave", interleave128(fwd[i], fwd[j]))
            add("concat_interleave", interleave128(rev[i], rev[j]))


def family_xor_add_sub(channels):
    # Ordered distinct pairs 462 x 3 ops (xor, add, sub mod 2^128)
    # x 2 expansions (tile, mirror-tile) = 2772. Ordered pairs
    # cover b-a as the (j, i) instance of sub.
    fwd = [pack_msb(bits) for _name, bits in channels]
    for i in range(22):
        for j in range(22):
            if i == j:
                continue
            combined = (fwd[i] ^ fwd[j],
                        (fwd[i] + fwd[j]) & MASK128,
                        (fwd[i] - fwd[j]) & MASK128)
            for z in combined:
                add("xor_add_sub", (z << 128) | z)
                add("xor_add_sub", (z << 128) | bitrev128(z))


def relation_codes(pairs):
    """6 two-bit relation codes per pair, each a list of 128 codes.
    Code 0 = equal, 1 = a greater / F-then-M, 2 = a smaller /
    M-then-F, 3 = unknown-involved (gender only)."""
    def cmp_code(x, y):
        if x == y:
            return 0
        return 1 if x > y else 2

    def gender_code(a, b):
        ga, gb = gender_class(a), gender_class(b)
        if ga == "U" or gb == "U":
            return 3
        if ga == gb:
            return 0
        return 1 if ga == "F" else 2

    return [
        [cmp_code(first_tone(a), first_tone(b)) for a, b in pairs],
        [cmp_code(len(tones(a)), len(tones(b))) for a, b in pairs],
        [cmp_code(len(a["cps"]), len(b["cps"])) for a, b in pairs],
        [cmp_code(utf8_len(a), utf8_len(b)) for a, b in pairs],
        [cmp_code(category_block(a), category_block(b))
         for a, b in pairs],
        [gender_code(a, b) for a, b in pairs],
    ]


def pack_codes(codes, width, rev_bits):
    value = 0
    for code in codes:
        if rev_bits:
            flipped = 0
            rest = code
            for _ in range(width):
                flipped = (flipped << 1) | (rest & 1)
                rest >>= 1
            code = flipped
        value = (value << width) | code
    return value


def family_multibit(pairs, channels):
    # 2-bit codes: 6 code channels x pair order (fwd/rev) x code
    # bit order (normal/flipped) x halves (normal/swapped) = 48.
    # Each is exactly 256 bits.
    for codes in relation_codes(pairs):
        for ordered in (codes, list(reversed(codes))):
            for rev_bits in (False, True):
                value = pack_codes(ordered, 2, rev_bits)
                add("multibit", value)
                add("multibit", ((value & MASK128) << 128) |
                    (value >> 128))
    # 4-bit flag nibbles: 2 flag sets x flag order (as listed /
    # reversed) x pair order (fwd/rev) = 8 streams of 512 bits,
    # x 4 reductions (mod n, xor halves, first 256, last 256) = 32.
    by_name = dict(channels)
    flag_sets = [
        ["same_base_neutral", "tone_eq_first", "len_eq",
         "gender_class_eq"],
        ["same_first_cp", "both_toned", "zwj_presence_eq",
         "category_block_eq"],
    ]
    for flag_set in flag_sets:
        for names in (flag_set, list(reversed(flag_set))):
            nibbles = []
            for i in range(128):
                nibble = 0
                for name in names:
                    nibble = (nibble << 1) | by_name[name][i]
                nibbles.append(nibble)
            for ordered in (nibbles, list(reversed(nibbles))):
                value = pack_codes(ordered, 4, False)
                add("multibit", value % N)
                add("multibit", (value >> 256) ^ (value & ((1 << 256) - 1)))
                add("multibit", value >> 256)
                add("multibit", value & ((1 << 256) - 1))
    # 8-bit relation bytes: 8 flags x flag order (as listed /
    # reversed) x pair order (fwd/rev) = 4 streams of 1024 bits,
    # x 5 reductions (xor-fold, add-fold, first 32B, last 32B,
    # mod n) = 20.
    byte_flags = ["same_base_neutral", "tone_eq_first", "tone_a_gt_b",
                  "len_eq", "len_a_gt_b", "gender_class_eq",
                  "category_block_eq", "both_toned"]
    mask256 = (1 << 256) - 1
    for names in (byte_flags, list(reversed(byte_flags))):
        octets = []
        for i in range(128):
            octet = 0
            for name in names:
                octet = (octet << 1) | by_name[name][i]
            octets.append(octet)
        for ordered in (octets, list(reversed(octets))):
            value = pack_codes(ordered, 8, False)
            chunks = [(value >> (256 * k)) & mask256 for k in range(4)]
            folded_xor = 0
            folded_add = 0
            for chunk in chunks:
                folded_xor ^= chunk
                folded_add = (folded_add + chunk) & mask256
            add("multibit", folded_xor)
            add("multibit", folded_add)
            add("multibit", value >> 768)
            add("multibit", value & mask256)
            add("multibit", value % N)
    # Per pairing multibit total: 48 + 32 + 20 = 100.


def pairings():
    forward = [(BY_POS[2 * i - 1], BY_POS[2 * i])
               for i in range(1, 129)]
    shifted = [(BY_POS[2 * i], BY_POS[2 * i + 1])
               for i in range(1, 128)]
    shifted.append((BY_POS[256], BY_POS[1]))
    return [("forward", forward), ("shifted", shifted)]


def controls():
    # Proven invariants only (ANALYSIS.md; seats 001/003/020).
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
    for name, pairs in pairings():
        assert len(pairs) == 128
        seen = [r["index"] for pair in pairs for r in pair]
        assert sorted(seen) == list(range(1, 257)), name
    print("control_ok=True pairings=forward,shifted pairs_each=128")


def main():
    started = time.time()
    controls()
    for pairing_name, pairs in pairings():
        channels = channel_bits(pairs)
        popcounts = [sum(bits) for _name, bits in channels]
        print("pairing=" + pairing_name +
              " channels=22 popcount_min=" + str(min(popcounts)) +
              " popcount_max=" + str(max(popcounts)) +
              " same_base_neutral=" +
              str(sum(dict(channels)["same_base_neutral"])) +
              " tone_eq=" + str(sum(dict(channels)["tone_eq_first"])) +
              " gender_eq=" +
              str(sum(dict(channels)["gender_class_eq"])))
        family_single(channels)
        family_concat_interleave(channels)
        family_xor_add_sub(channels)
        family_multibit(pairs, channels)
    # Exact by construction, per pairing:
    # single 330 + concat_interleave 1848 + xor_add_sub 2772
    # + multibit 100 = 5050; two pairings = 10100.
    assert GENERATED[0] == 10100, GENERATED[0]
    assert FAMILY_GENERATED == {"single": 660,
                                "concat_interleave": 3696,
                                "xor_add_sub": 5544,
                                "multibit": 200}, FAMILY_GENERATED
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
        if oracle.compress(point) == oracle.TARGET_PUBKEY:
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
