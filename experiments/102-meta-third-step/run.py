#!/usr/bin/env python3
"""Seat 102 (Batch 11) - meta-clue third-step hunt.

Seat 091 recovered the quoted context of "The third one helps as
well.": it answers KarTonP's "This phrase provides two clues right
away" about the meta-clue phrase, so the phrase provides THREE
clues about steps to take. unaimous guessed the two as reversal and
rot-13; KarTonP then appended "UPD ROT-13 = No" (community claim,
not author). This seat enumerates plausible third steps beyond
reversal/rotation and composes them into pre-registered 3-step
pipelines:

  step 1 (order):     identity / reverse / inside-out (centre-out)
                      / outside-in / even-odd shuffle / riffle
                      shuffle / rotate-half (repeat-rotate)
  step 2 (value):     identity / rot13 (letters; +13 other bytes)
                      / atbash (letters; 255-b other bytes)
                      / xor-mask with the capital bytes M,Z cycling
  step 3 (assembly):  first-32 / last-32 / centre-32 / fractional
                      sampling (measuring evenly across the stream)
                      / equivalence dedupe-then-tile (repeat)

applied to 9 base streams: transcription full low-byte, first
codepoint low-byte, skin-tone-stripped (masking removed),
equivalence-normalized (tones/VS/ZWJ/gender/hair/direction
stripped, person bases collapsed), tone-value stream, and signed
text raw bytes / word lengths (measuring) / space gaps
(spacestamp) / word initials.

Two further pre-registered families encode parameter readings:
parameter triples (word lengths 6-8-3 in all assignments, the
legacy miscount 6-7-3 as control, third word kbZ a1z26 11-2-26,
capital values M=13/Z=26 with 3) used as (offset, stride, shift),
and measure-index readings (word lengths, cumulative word
lengths, space positions, meta a1z26, s bytes) used as positions
into transcription streams, cycling with a +17 repeat step (17 =
phrase letters).

Correction recorded: the phrase is 6-8-3, 17 letters, all
distinct. Seats 008/019 wrote 6-7-3 / 16 letters; that miscount
is not used except as the labelled legacy control triple.

Every unique candidate is checked in three roles via
oracle.mul_jac: k (x(kG) mod n == r), d (compressed kG == target
pubkey, sharing the same point), c (c*R == Q, R from header 39 /
recid 0). Counts and hits are printed per role. A hit prints HIT
+ family/role only, never the scalar, never a WIF. No hashing of
candidates. No local execution was performed (CI-only law);
counts are exact by construction and asserted.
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
PHRASE = "gvonys fhelucrM kbZ"
WORDS = PHRASE.split(" ")
META = "".join(WORDS)

EXPECTED_CORE = 9 * 7 * 4 * 5
EXPECTED_PARAM = 22 * 6 * 2 * 2
EXPECTED_MEASURE = 5 * 4 * 2 * 2
EXPECTED_TOTAL = EXPECTED_CORE + EXPECTED_PARAM + EXPECTED_MEASURE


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

TONE_LO, TONE_HI = 0x1F3FB, 0x1F3FF
STRIP_CPS = frozenset((0xFE0E, 0xFE0F, 0x200D, 0x2640, 0x2642, 0x27A1))
PERSON_BASES = frozenset((0x1F468, 0x1F469, 0x1F9D1))


def is_tone(cp):
    return TONE_LO <= cp <= TONE_HI


def is_hair(cp):
    return 0x1F9B0 <= cp <= 0x1F9B3


def build_streams():
    full = bytes(cp & 0xFF for _i, _a, cps in ROWS for cp in cps)
    first = bytes(cps[0] & 0xFF for _i, _a, cps in ROWS)
    no_tone = bytes(cp & 0xFF for _i, _a, cps in ROWS for cp in cps
                    if not is_tone(cp))
    equiv = []
    for _i, _a, cps in ROWS:
        for cp in cps:
            if is_tone(cp) or is_hair(cp) or cp in STRIP_CPS:
                continue
            equiv.append(0xD1 if cp in PERSON_BASES else cp & 0xFF)
    tones = []
    for _i, _a, cps in ROWS:
        tone = 0
        for cp in cps:
            if is_tone(cp):
                tone = cp - 0x1F3FA
                break
        tones.append(tone)
    text = oracle.SIGNED_TEXT
    words = text.split(" ")
    space_pos = [i for i, ch in enumerate(text) if ch == " "]
    gaps = []
    prev = -1
    for pos in space_pos:
        gaps.append(pos - prev)
        prev = pos
    streams = (
        ("tx_full_low", full),
        ("tx_first_low", first),
        ("tx_no_tone_low", no_tone),
        ("tx_equiv_low", bytes(equiv)),
        ("tx_tone_values", bytes(tones)),
        ("signed_raw", text.encode("ascii")),
        ("signed_word_lengths", bytes(len(w) for w in words)),
        ("signed_space_gaps", bytes(gaps)),
        ("signed_initials", bytes(ord(w[0]) for w in words)),
    )
    return streams, words, space_pos


STREAMS, SIGNED_WORDS, SPACE_POS = build_streams()
STREAM_BY_NAME = dict(STREAMS)


# --- step 1: orderings (each a permutation of the stream) ---

def order_identity(stream):
    return stream


def order_reverse(stream):
    return stream[::-1]


def order_inside_out(stream):
    ln = len(stream)
    centre = ln // 2
    idx = [centre]
    for dist in range(1, ln):
        if centre + dist < ln:
            idx.append(centre + dist)
        if centre - dist >= 0:
            idx.append(centre - dist)
    return bytes(stream[i] for i in idx)


def order_outside_in(stream):
    idx = []
    lo, hi = 0, len(stream) - 1
    while lo <= hi:
        idx.append(lo)
        if hi != lo:
            idx.append(hi)
        lo += 1
        hi -= 1
    return bytes(stream[i] for i in idx)


def order_even_odd_shuffle(stream):
    return stream[0::2] + stream[1::2]


def order_riffle_shuffle(stream):
    half = len(stream) // 2
    left, right = stream[:half], stream[half:]
    out = bytearray()
    for i in range(len(right)):
        if i < len(left):
            out.append(left[i])
        out.append(right[i])
    return bytes(out)


def order_rotate_half(stream):
    half = len(stream) // 2
    return stream[half:] + stream[:half]


ORDERS = (
    ("identity", order_identity),
    ("reverse", order_reverse),
    ("inside_out", order_inside_out),
    ("outside_in", order_outside_in),
    ("even_odd_shuffle", order_even_odd_shuffle),
    ("riffle_shuffle", order_riffle_shuffle),
    ("rotate_half", order_rotate_half),
)


# --- step 2: value transforms ---

def value_identity(stream):
    return stream


def value_rot13(stream):
    out = bytearray()
    for b in stream:
        if 97 <= b <= 122:
            out.append((b - 97 + 13) % 26 + 97)
        elif 65 <= b <= 90:
            out.append((b - 65 + 13) % 26 + 65)
        else:
            out.append((b + 13) & 0xFF)
    return bytes(out)


def value_atbash(stream):
    out = bytearray()
    for b in stream:
        if 97 <= b <= 122:
            out.append(122 - (b - 97))
        elif 65 <= b <= 90:
            out.append(90 - (b - 65))
        else:
            out.append(255 - b)
    return bytes(out)


def value_xor_mz_mask(stream):
    mask = (ord("M"), ord("Z"))
    return bytes(b ^ mask[i % 2] for i, b in enumerate(stream))


VALUES = (
    ("identity", value_identity),
    ("rot13", value_rot13),
    ("atbash", value_atbash),
    ("xor_mz_mask", value_xor_mz_mask),
)


# --- step 3: assemblies to exactly 32 bytes ---

def tile32(stream):
    assert len(stream) >= 1
    return bytes(stream[i % len(stream)] for i in range(32))


def assemble_first(stream):
    return tile32(stream)


def assemble_last(stream):
    if len(stream) >= 32:
        return stream[-32:]
    return tile32(stream)


def assemble_centre(stream):
    if len(stream) >= 32:
        start = (len(stream) - 32) // 2
        return stream[start:start + 32]
    return tile32(stream)


def assemble_fractional(stream):
    ln = len(stream)
    if ln == 1:
        return tile32(stream)
    return bytes(stream[(i * (ln - 1)) // 31] for i in range(32))


def assemble_dedupe(stream):
    seen = set()
    uniq = bytearray()
    for b in stream:
        if b not in seen:
            seen.add(b)
            uniq.append(b)
    return tile32(bytes(uniq))


ASSEMBLIES = (
    ("first32", assemble_first),
    ("last32", assemble_last),
    ("centre32", assemble_centre),
    ("fractional_sample", assemble_fractional),
    ("equivalence_dedupe_tile", assemble_dedupe),
)


def param_triples():
    triples = []
    triples += list(itertools.permutations((6, 8, 3)))
    triples += list(itertools.permutations((6, 7, 3)))
    triples += list(itertools.permutations((11, 2, 26)))
    triples += [(13, 26, 3), (26, 13, 3), (13, 3, 26), (26, 3, 13)]
    return triples


PARAM_STREAM_NAMES = ("tx_full_low", "tx_first_low", "tx_equiv_low",
                      "tx_tone_values", "signed_raw",
                      "signed_word_lengths")
MEASURE_STREAM_NAMES = ("tx_full_low", "tx_first_low", "tx_equiv_low",
                        "tx_tone_values")


def measure_sequences():
    word_lengths = [len(w) for w in SIGNED_WORDS]
    cumulative = []
    total = 0
    for ln in word_lengths:
        total += ln
        cumulative.append(total % 256)
    meta_values = [ord(ch.lower()) - 96 for ch in META]
    return (
        ("word_lengths", word_lengths),
        ("cumulative_word_lengths", cumulative),
        ("space_positions_mod256", [p % 256 for p in SPACE_POS]),
        ("meta_a1z26", meta_values),
        ("s_bytes", list(S_BYTES)),
    )


def on_curve_body(body):
    x = int.from_bytes(body, "big")
    if x >= P:
        return False
    y2 = (pow(x, 3, P) + 7) % P
    y = pow(y2, (P + 1) // 4, P)
    return (y * y) % P == y2


def anchors():
    assert HEADER == 39
    assert len(S_BYTES) == 9
    assert all(b % 2 == 1 for b in S_BYTES)
    assert len(set(S_BYTES)) == 9
    assert SEL == [11, 41, 43, 91, 137, 161, 171, 177, 217]
    assert all(BY_POS[p][1] == "A" for p in SEL)
    assert len(ARM_A) == 128 and len(ARM_B) == 128
    body = bytes(cp & 0xFF for p in SEL for cp in BY_POS[p][2])
    assert body == H_BODY
    assert on_curve_body(H_BODY)
    assert oracle.mul_jac(1) == oracle.G
    r_point = oracle.decompress(bytes([2]) + R_REAL.to_bytes(32, "big"))
    assert r_point[0] == R_REAL
    q_point = oracle.decompress(oracle.TARGET_PUBKEY)
    assert oracle.compress(q_point) == oracle.TARGET_PUBKEY
    # Phrase shape, exact: 6-8-3, 17 distinct letters, capitals
    # are the last letters of words 2 and 3.
    assert [len(w) for w in WORDS] == [6, 8, 3]
    assert len(META) == 17 and len(set(META.lower())) == 17
    assert WORDS[0].islower()
    assert WORDS[1][-1] == "M" and WORDS[2][-1] == "Z"
    assert WORDS[1][:-1].islower() and WORDS[2][:-1].islower()
    assert [ord(ch.lower()) - 96 for ch in WORDS[2]] == [11, 2, 26]
    assert ord("M") - 64 == 13 and ord("Z") - 64 == 26
    # Stream shape by construction.
    assert len(STREAMS) == 9
    assert len(STREAM_BY_NAME["tx_first_low"]) == 256
    assert len(STREAM_BY_NAME["tx_tone_values"]) == 256
    assert max(STREAM_BY_NAME["tx_tone_values"]) <= 5
    assert len(STREAM_BY_NAME["tx_full_low"]) > 256
    assert (len(STREAM_BY_NAME["tx_equiv_low"])
            < len(STREAM_BY_NAME["tx_full_low"]))
    assert (len(STREAM_BY_NAME["tx_no_tone_low"])
            < len(STREAM_BY_NAME["tx_full_low"]))
    assert (len(STREAM_BY_NAME["signed_word_lengths"])
            == len(SIGNED_WORDS))
    assert (len(STREAM_BY_NAME["signed_space_gaps"])
            == len(SPACE_POS))
    # Synthetic machinery checks (not puzzle data).
    probe = bytes(range(10))
    for _name, fn in ORDERS:
        assert sorted(fn(probe)) == list(range(10))
    letters = META.encode("ascii")
    assert value_rot13(value_rot13(letters)) == letters
    assert value_atbash(value_atbash(letters)) == letters
    assert value_xor_mz_mask(value_xor_mz_mask(probe)) == probe
    frac = assemble_fractional(bytes((0, 100)))
    assert len(frac) == 32 and frac[0] == 0 and frac[-1] == 100
    assert assemble_dedupe(b"\x05\x05\x07")[:4] == b"\x05\x07\x05\x07"
    assert len(param_triples()) == 22
    assert len(measure_sequences()) == 5
    assert EXPECTED_TOTAL == 1868
    return r_point, q_point


def main():
    t0 = time.time()
    r_point, q_point = anchors()
    print("anchor_ok=True")
    print("phrase=gvonys fhelucrM kbZ word_lengths=6-8-3 letters=17 "
          "capitals=M(13)@word2-end Z(26)@word3-end "
          "third_word_a1z26=11,2,26")
    for name, stream in STREAMS:
        print("stream %s len=%d" % (name, len(stream)))
    print("grid core=9streams x 7orders x 4values x 5assemblies "
          "param=22triples x 6streams x 2orders x 2values "
          "measure=5measures x 4streams x 2orders x 2values")

    candidates = {}
    generated_by_family = {}
    unique_by_family = {}

    def add(family, raw32):
        assert len(raw32) == 32
        generated_by_family[family] = generated_by_family.get(family, 0) + 1
        scalar = int.from_bytes(raw32, "big") % N
        if scalar == 0:
            return
        if scalar not in candidates:
            candidates[scalar] = family
            unique_by_family[family] = unique_by_family.get(family, 0) + 1

    # Core 3-step pipelines.
    for _sname, stream in STREAMS:
        for _oname, order_fn in ORDERS:
            ordered = order_fn(stream)
            assert len(ordered) == len(stream)
            for _vname, value_fn in VALUES:
                valued = value_fn(ordered)
                assert len(valued) == len(stream)
                for _aname, assemble_fn in ASSEMBLIES:
                    add("core_3step", assemble_fn(valued))
    assert generated_by_family["core_3step"] == EXPECTED_CORE

    # Parameter-triple readings: (offset, stride, shift).
    triples = param_triples()
    assert len(triples) == 22
    for offset, stride, shift in triples:
        for sname in PARAM_STREAM_NAMES:
            stream = STREAM_BY_NAME[sname]
            for _oname, order_fn in (ORDERS[0], ORDERS[1]):
                ordered = order_fn(stream)
                for _vname, value_fn in (VALUES[0], VALUES[1]):
                    valued = value_fn(ordered)
                    raw = bytes(
                        (valued[(offset + stride * i) % len(valued)]
                         + shift) & 0xFF
                        for i in range(32))
                    add("param_triple", raw)
    assert generated_by_family["param_triple"] == EXPECTED_PARAM

    # Measure-index readings: measure values as positions, repeat
    # cycles stepped by 17 (phrase letters).
    for _mname, measure in measure_sequences():
        assert len(measure) >= 1
        for sname in MEASURE_STREAM_NAMES:
            stream = STREAM_BY_NAME[sname]
            for _oname, order_fn in (ORDERS[0], ORDERS[1]):
                ordered = order_fn(stream)
                for _vname, value_fn in (VALUES[0], VALUES[1]):
                    valued = value_fn(ordered)
                    ln = len(valued)
                    raw = bytes(
                        valued[(measure[i % len(measure)]
                                + 17 * (i // len(measure))) % ln]
                        for i in range(32))
                    add("measure_index", raw)
    assert generated_by_family["measure_index"] == EXPECTED_MEASURE

    total_generated = sum(generated_by_family.values())
    assert total_generated == EXPECTED_TOTAL
    assert len(candidates) <= EXPECTED_TOTAL
    for family in ("core_3step", "param_triple", "measure_index"):
        print("family %s generated=%d unique_attributed=%d" % (
            family, generated_by_family[family],
            unique_by_family.get(family, 0)))

    hits_by_role = {"k": 0, "d": 0, "c": 0}
    for scalar, family in candidates.items():
        point = oracle.mul_jac(scalar)
        if point is not None and point[0] % N == R_REAL:
            hits_by_role["k"] += 1
            print("HIT family=%s role=k" % family)
        if point is not None and oracle.compress(point) == oracle.TARGET_PUBKEY:
            hits_by_role["d"] += 1
            print("HIT family=%s role=d" % family)
        c_point = oracle.mul_jac(scalar, r_point)
        if c_point is not None and c_point == q_point:
            hits_by_role["c"] += 1
            print("HIT family=%s role=c" % family)
    tested = len(candidates)
    print("generated=%d unique=%d" % (total_generated, tested))
    print("role k tested=%d hits=%d" % (tested, hits_by_role["k"]))
    print("role d tested=%d hits=%d" % (tested, hits_by_role["d"]))
    print("role c tested=%d hits=%d" % (tested, hits_by_role["c"]))
    print("hits=%d" % sum(hits_by_role.values()))
    print("elapsed=%.1fs" % (time.time() - t0))
    return 0


if __name__ == "__main__":
    sys.exit(main())
