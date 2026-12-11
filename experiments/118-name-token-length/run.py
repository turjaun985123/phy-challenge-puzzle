#!/usr/bin/env python3
"""Seat 118: name token-length concatenated stream (Batch 12).

Hypothesis: the author encoded k, d or c as the concatenated
lengths of the words in the emoji names -- one byte per token, in
draw order, with arm-A and arm-B subsequences. This is the lane
ranked eighth for Batch 12 by seat 110. It survives the dead list
because seat 055 read token identity (dictionary ids), seat 040
read whole-name length (one value per row) and seat 095 read
whole-name alphabetical rank; none read the per-token length
sequence concatenated across rows, which is a longer stream whose
row boundaries fall at token offsets, not at fixed 256/128-byte
periods.

Census first, derived: every stream is built and its token census
(total tokens, arm split, empty rows, length histogram, stream
lengths, pairwise stream equality) is printed, and the planned
generated count per family is computed from those derived lengths,
before any candidate is checked. No census number is asserted
with a guessed value; asserts cover proven anchors, synthetic
controls and arithmetic identities only (arm tokens sum to the
total, planned equals generated, muls equals twice unique).

Tokenizations (the token definition is the main fork):
  alpha_raw             lowercase [a-z]+ tokens, seat 055 style
  alpha_notone          alpha tokens minus skin-tone phrase tokens
  alpha_notone_nogender additionally minus gender tokens
  space_raw             whitespace split, punctuation counted in
                        the length (judge: is 6, medium-light 12)
  space_base            whitespace split of the pre-colon part
                        (the base name without its tone suffix)

Encodings, all checked as k (x(kG) mod n == r, z-free), d
(compress(kG) == target pubkey) and c (c*R == Q, seat 091 lead;
standard oracle from seat 110 onward):
  plain    one byte per token length; every 32-byte window at
           stride 1 over full draw order and the arm-A / arm-B
           subsequences, big- and little-endian. Reversed-stream
           windows are not generated separately: the reversed
           window set read big-endian is exactly the original
           window set read little-endian, so both endians already
           cover reversal.
  sel9     token lengths of the 9 rows selected by the
           significant s bytes, concatenated in s order, ascending
           order and reversed s order, tiled / zero-padded right /
           zero-padded left to 32 bytes, both endians.
  fold     xor-fold and add-fold of each plain stream (full, arm
           A, arm B) down to 32 bytes, both endians.
  decimal  alpha_raw lengths joined as a decimal digit string
           (lengths 5,9,2 become the digits 592; a two-digit
           length contributes two digits); 32-digit windows at
           stride 2 plus the end-aligned window, over full, arm
           A, arm B and the reversed digit stream of each, parsed
           as a decimal integer. Reversal is not redundant here
           because decimal parsing has no endian twin.

A hit prints HIT + family + role only, never the scalar, never a
WIF. Deterministic, pure stdlib, exit 0 on a clean negative. No
local execution was performed (CI-only law); counts are exact by
construction from the census lengths CI prints.
"""
import collections
import csv
import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
sys.path.insert(0, os.path.join(ROOT, "tools"))
import oracle  # noqa: E402

N = oracle.N
HEADER, R_REAL, S_REAL = oracle.decode_signature()
S_BYTES = list(S_REAL.to_bytes(9, "big"))
SEL = sorted(S_BYTES)
H_BODY = bytes.fromhex(
    "1dffd7ff0d400f0afcc3fdcefc0d400"
    "f0da10f3a390f77ff0d400f68fe0d080f")
TONE_TOKENS = {"light", "medium", "dark", "skin", "tone"}
GENDER_TOKENS = {"man", "woman", "men", "women", "person", "people",
                 "persons", "male", "female", "boy", "girl"}
VARIANTS = ("alpha_raw", "alpha_notone", "alpha_notone_nogender",
            "space_raw", "space_base")
SUBSTREAMS = ("full", "armA", "armB")


def load_rows():
    path = os.path.join(ROOT, "experiments",
                        "002-emoji-transcription", "transcription.csv")
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            cps = [int(tok, 16) for tok in row["codepoints_hex"].split()]
            rows.append((int(row["index"]), row["arm"].strip(), cps,
                         row["name"]))
    rows.sort(key=lambda r: r[0])
    assert len(rows) == 256
    assert [r[0] for r in rows] == list(range(1, 257))
    return rows


ROWS = load_rows()
BY_POS = dict((r[0], r) for r in ROWS)
ARM_A = [r for r in ROWS if r[1] == "A"]
ARM_B = [r for r in ROWS if r[1] == "B"]


def token_lengths(name, variant):
    if variant.startswith("alpha"):
        toks = re.findall(r"[a-z]+", name.lower())
        if variant in ("alpha_notone", "alpha_notone_nogender"):
            toks = [t for t in toks if t not in TONE_TOKENS]
        if variant == "alpha_notone_nogender":
            toks = [t for t in toks if t not in GENDER_TOKENS]
        return [len(t) for t in toks]
    if variant == "space_raw":
        return [len(t) for t in name.split()]
    if variant == "space_base":
        return [len(t) for t in name.split(":", 1)[0].split()]
    raise ValueError(variant)


def build_streams():
    """Per variant: per-row length lists plus full/arm byte streams."""
    data = {}
    for variant in VARIANTS:
        per_row = dict((r[0], token_lengths(r[3], variant))
                       for r in ROWS)
        streams = {
            "full": bytes(n for r in ROWS for n in per_row[r[0]]),
            "armA": bytes(n for r in ARM_A for n in per_row[r[0]]),
            "armB": bytes(n for r in ARM_B for n in per_row[r[0]]),
        }
        data[variant] = (per_row, streams)
    return data


def window_offsets(length, stride):
    """Start offsets of 32-wide windows; end-aligned always included.

    A stream shorter than 32 yields no offsets; callers fall back
    to tile/pad forms for that substream instead.
    """
    if length < 32:
        return []
    offsets = list(range(0, length - 31, stride))
    if offsets[-1] != length - 32:
        offsets.append(length - 32)
    return offsets


def tile32(b):
    if not b:
        return bytes(32)
    reps = (32 + len(b) - 1) // len(b)
    return (b * reps)[:32]


def pad_right32(b):
    return b[:32] + bytes(32 - min(len(b), 32))


def pad_left32(b):
    return bytes(32 - min(len(b), 32)) + b[:32]


FORMS = (tile32, pad_right32, pad_left32)


def low_bytes(rows):
    return bytes(cp & 0xFF for r in rows for cp in r[2])


def anchors():
    assert HEADER == 39
    assert bytes(S_BYTES).hex() == "5b890b292ba1abd9b1"
    assert all(b % 2 == 1 for b in S_BYTES), "s bytes all odd"
    assert len(set(S_BYTES)) == 9
    assert SEL == [11, 41, 43, 91, 137, 161, 171, 177, 217]
    assert low_bytes([BY_POS[p] for p in SEL]) == H_BODY
    h_point = oracle.decompress(bytes([3]) + H_BODY)
    assert oracle.compress(h_point) == bytes([3]) + H_BODY
    assert len(ARM_A) == 128 and len(ARM_B) == 128
    assert all(BY_POS[p][1] == "A" for p in SEL), "sel9 all arm A"
    assert oracle.compress(oracle.mul_jac(1)) == bytes.fromhex(
        "0279be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798")
    # R and Q points for the c role: header 39 means recid 0,
    # compressed prefix 02, x coordinate exactly r.
    r_point = oracle.decompress(bytes([2]) + R_REAL.to_bytes(32, "big"))
    assert r_point[0] == R_REAL
    q_point = oracle.decompress(oracle.TARGET_PUBKEY)
    assert oracle.compress(q_point) == oracle.TARGET_PUBKEY
    # Synthetic tokenizer controls: known names, known lengths.
    probe = "woman gesturing NO: medium-light skin tone"
    assert token_lengths(probe, "alpha_raw") == [5, 9, 2, 6, 5, 4, 4]
    assert token_lengths(probe, "alpha_notone") == [5, 9, 2]
    assert token_lengths(probe, "alpha_notone_nogender") == [9, 2]
    assert token_lengths(probe, "space_raw") == [5, 9, 3, 12, 4, 4]
    assert token_lengths(probe, "space_base") == [5, 9, 2]
    # Synthetic window/form controls.
    assert window_offsets(31, 1) == []
    assert window_offsets(32, 1) == [0]
    assert window_offsets(40, 2) == [0, 2, 4, 6, 8]
    assert window_offsets(41, 2) == [0, 2, 4, 6, 8, 9]
    assert tile32(bytes([1, 2, 3]))[:7] == bytes([1, 2, 3, 1, 2, 3, 1])
    assert pad_right32(bytes([7])) == bytes([7]) + bytes(31)
    assert pad_left32(bytes([7])) == bytes(31) + bytes([7])
    assert int("".join(str(n) for n in [5, 9, 12])) == 5912
    print("anchor_ok=True sel=%s controls_ok=True"
          % ",".join(str(p) for p in SEL))
    return r_point, q_point


def census(data):
    """Print the derived census and return planned counts per family.

    Runs before any candidate is generated or checked, so every
    stream length below is derived from the transcription, and the
    planned generated counts are arithmetic on those lengths.
    """
    planned = {}
    for variant in VARIANTS:
        per_row, streams = data[variant]
        total = len(streams["full"])
        # Identities, not guessed census: arms partition the rows.
        assert total == sum(len(v) for v in per_row.values())
        assert len(streams["armA"]) + len(streams["armB"]) == total
        hist = collections.Counter(streams["full"])
        empty = sum(1 for v in per_row.values() if not v)
        print("census variant=%s tokens=%d armA=%d armB=%d "
              "empty_rows=%d min_len=%d max_len=%d distinct_lens=%d"
              % (variant, total, len(streams["armA"]),
                 len(streams["armB"]), empty,
                 min(hist) if hist else -1,
                 max(hist) if hist else -1, len(hist)))
        print("census_hist variant=%s hist=%s"
              % (variant, sorted(hist.items())))
        for sub in SUBSTREAMS:
            stream = streams[sub]
            offsets = window_offsets(len(stream), 1)
            # Stride-1 windows, or 3 tile/pad forms if under 32.
            forms = len(offsets) if offsets else len(FORMS)
            planned["plain_%s_%s" % (variant, sub)] = forms * 2
        # sel9: 3 orders x 3 forms x 2 endians.
        planned["sel9_%s" % variant] = 3 * 3 * 2
        sel_counts = [len(per_row[p]) for p in SEL]
        print("census_sel9 variant=%s sel9_tokens_asc=%s total=%d"
              % (variant, sel_counts, sum(sel_counts)))
        # fold: 3 substreams x 2 folds x 2 endians.
        planned["fold_%s" % variant] = 3 * 2 * 2
    # Pairwise stream equality, derived and printed, not asserted:
    # near-identical tokenizations collapse under dedupe, and the
    # census says which ones before any mul is spent.
    for i, va in enumerate(VARIANTS):
        for vb in VARIANTS[i + 1:]:
            same = data[va][1]["full"] == data[vb][1]["full"]
            print("census_stream_equal %s_vs_%s=%s" % (va, vb, same))
    # Decimal digit streams from alpha_raw, forward and reversed.
    _, streams = data["alpha_raw"]
    for sub in SUBSTREAMS:
        digits = "".join(str(n) for n in streams[sub])
        print("census_decimal sub=%s digits=%d" % (sub, len(digits)))
        for tag in ("decimal_%s" % sub, "decimal_rev_%s" % sub):
            # One fallback candidate if the digit stream is short.
            planned[tag] = max(1, len(window_offsets(len(digits), 2)))
    total_planned = sum(planned.values())
    for family in sorted(planned):
        print("planned family=%s generated=%d" % (family,
                                                  planned[family]))
    print("planned_total_generated=%d" % total_planned)
    return planned


STATS = {}
SEEN = set()
HITS = 0
MULS = 0
INVALID = 0
R_POINT = None
Q_POINT = None


def check(family, value):
    global HITS, MULS, INVALID
    gen, uniq, hits = STATS.get(family, (0, 0, 0))
    gen += 1
    value %= N
    if value == 0:
        INVALID += 1
        STATS[family] = (gen, uniq, hits)
        return
    if value in SEEN:
        STATS[family] = (gen, uniq, hits)
        return
    SEEN.add(value)
    uniq += 1
    MULS += 2
    point = oracle.mul_jac(value)
    is_k = point is not None and (point[0] % N) == R_REAL
    is_d = (point is not None
            and oracle.compress(point) == oracle.TARGET_PUBKEY)
    c_point = oracle.mul_jac(value, R_POINT)
    is_c = c_point is not None and c_point == Q_POINT
    for role, flag in (("k", is_k), ("d", is_d), ("c", is_c)):
        if flag:
            hits += 1
            HITS += 1
            print("HIT family=%s role=%s" % (family, role))
    STATS[family] = (gen, uniq, hits)


def check_body(family, body):
    assert len(body) == 32
    check(family, int.from_bytes(body, "big"))
    check(family, int.from_bytes(body, "little"))


def family_plain(data):
    for variant in VARIANTS:
        _, streams = data[variant]
        for sub in SUBSTREAMS:
            family = "plain_%s_%s" % (variant, sub)
            stream = streams[sub]
            offsets = window_offsets(len(stream), 1)
            if not offsets:
                for form in FORMS:
                    check_body(family, form(stream))
            for start in offsets:
                check_body(family, stream[start:start + 32])


def family_sel9(data):
    orders = (("s", S_BYTES), ("asc", SEL),
              ("revs", list(reversed(S_BYTES))))
    for variant in VARIANTS:
        per_row, _ = data[variant]
        family = "sel9_%s" % variant
        for _, positions in orders:
            seq = bytes(n for p in positions for n in per_row[p])
            for form in FORMS:
                check_body(family, form(seq))


def family_fold(data):
    for variant in VARIANTS:
        _, streams = data[variant]
        family = "fold_%s" % variant
        for sub in SUBSTREAMS:
            stream = streams[sub]
            xored = bytearray(32)
            added = bytearray(32)
            for i, b in enumerate(stream):
                xored[i % 32] ^= b
                added[i % 32] = (added[i % 32] + b) % 256
            check_body(family, bytes(xored))
            check_body(family, bytes(added))


def family_decimal(data):
    _, streams = data["alpha_raw"]
    for sub in SUBSTREAMS:
        digits = "".join(str(n) for n in streams[sub])
        for tag, text in (("decimal_%s" % sub, digits),
                          ("decimal_rev_%s" % sub, digits[::-1])):
            offsets = window_offsets(len(text), 2)
            if not offsets:
                check(tag, int(text) if text else 0)
            for start in offsets:
                check(tag, int(text[start:start + 32]))


def main():
    global R_POINT, Q_POINT
    started = time.time()
    R_POINT, Q_POINT = anchors()
    data = build_streams()
    planned = census(data)
    family_plain(data)
    family_sel9(data)
    family_fold(data)
    family_decimal(data)
    total_gen = 0
    total_uniq = 0
    for family in sorted(STATS):
        gen, uniq, hits = STATS[family]
        total_gen += gen
        total_uniq += uniq
        print("family=%s generated=%d unique=%d hits=%d"
              % (family, gen, uniq, hits))
        assert gen == planned[family], family
    assert set(STATS) == set(planned)
    assert total_gen == sum(planned.values())
    assert total_uniq <= total_gen
    assert MULS == 2 * total_uniq
    print("total_generated=%d total_unique=%d invalid=%d "
          "oracle_muls=%d hits=%d elapsed=%.2fs"
          % (total_gen, total_uniq, INVALID, MULS, HITS,
             time.time() - started))
    if HITS:
        print("HIT")
    else:
        print("hits=0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
