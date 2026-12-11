#!/usr/bin/env python3
"""Seat 103 (Batch 11): c = d/k role, core families.

Seat 091 recovered the context of the author's 2026-09-23 post
"This is a hint.": it immediately follows detechs' c-ratio
reformulation c = d/k with candidate test c*R == Q (R = nonce point
from header 39 / recid 0, i.e. x = r, even y; Q = target pubkey).
Every dead family in ANALYSIS.md is dead as k and as d, not as c.
This seat re-runs a bounded representative core of the strongest
dead k families in the c role, plus the two cheap sign/inverse
variants:

  c role:      cand * R == Q          (one mul_jac vs R)
  -c role:     cand * R == -Q         (same mul, free comparison)
  c^-1 role:   cand * Q == R          (one mul_jac vs Q; cand = k/d)
  -c^-1 role:  cand * Q == -R         (same mul, free comparison)

No k/d spot mul vs G: those roles are exactly the dead lanes being
re-run, so a third mul per candidate buys nothing here.

Families (representative core, NOT exhaustive beyond this grid;
dead-lane citations in FINDINGS.md):
  contig_lowbyte   seat 013: contiguous 32-byte low-byte sliding
                   windows, first_cp full/reversed/armA/armB and
                   all_cp full/armA, both endians, + whole-stream
                   forms. (Wrapping/rotation windows and all_cp
                   reversed/armB omitted: budget, named residual.)
  comp247          seat 014 summary: complementary-247 (sel9 removed)
                   all_cp boundary windows in draw asc/desc and
                   arm-block orders (BE; LE for draw asc), plus
                   first_cp draw-asc wrapping windows both endians.
  strided          seat 026: F1 codepoint-strided gathers (strides
                   2,3,5,7,9; arm-A emoji-boundary starts on all_cp
                   full) and F2 emoji-strided first_cp full
                   (strides 2..9, residue + s-byte starts), both
                   endians.
  delta            seat 071: cyclic forward-delta streams, first_cp
                   full/armA windows both endians, all_cp armA
                   windows BE.
  pair_bits        seat 043 basics: 8 pair-relation bit channels x
                   2 pairings, ordered channel pairs packed
                   128+128 bits, plus single-channel tiled forms.
  metadata         seat 044 basics: name_len / name_words /
                   name_first_letter byte streams, full-order
                   32-byte windows BE.
  tone_grey_basic  skin-tone field value stream (grey/tone proxy
                   basics only; image mean-grey of seat 078 is not
                   re-extracted here), full windows both endians.

Generated = 9,316 by construction (asserted per family and total).
Unique <= generated; oracle muls = 2 per unique + controls, hard
cap asserted. A hit prints HIT + family + role only -- never the
scalar (a c hit is as private as d: d = c*k, and k follows from
the signature algebra), never window/offset metadata.
CI only; no local execution was performed.
"""
import csv
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
sys.path.insert(0, os.path.join(ROOT, "tools"))
import oracle  # noqa: E402

CSV_PATH = os.path.join(HERE, "..", "002-emoji-transcription",
                        "transcription.csv")
WINDOW = 32
EXPECTED_GENERATED = 9316
MUL_CAP = 20000
# Seat 003 headline body (public): sel9 low bytes, prefix excluded.
HEADLINE_BODY = bytes.fromhex(
    "1dffd7ff0d400f0afcc3fdcefc0d400f0da10f3a390f77ff0d400f68fe0d080f")
SEL9 = [11, 41, 43, 91, 137, 161, 171, 177, 217]
TONE_VALUES = {"default": 0, "light": 1, "medium-light": 2,
               "medium": 3, "medium-dark": 4, "dark": 5}


def load_rows():
    with open(CSV_PATH, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    rows.sort(key=lambda row: int(row["index"]))
    assert len(rows) == 256, "expected 256 transcription rows"
    parsed = []
    for pos, row in enumerate(rows, start=1):
        assert int(row["index"]) == pos, "indices must be contiguous 1..256"
        arm = row["arm"].strip()
        assert arm == ("A" if pos % 2 == 1 else "B"), "arm parity broken"
        cps = [int(tok, 16) for tok in row["codepoints_hex"].split()]
        assert cps, "row without codepoints"
        parsed.append({
            "pos": pos, "arm": arm, "cps": cps,
            "name": row["name"], "skin_tone": row["skin_tone"].strip(),
        })
    assert sum(1 for r in parsed if r["arm"] == "A") == 128
    assert sum(1 for r in parsed if r["arm"] == "B") == 128
    return parsed


def stream_bytes(rows, variant):
    out = bytearray()
    for row in rows:
        if variant == "all_cp":
            for cp in row["cps"]:
                out.append(cp & 0xFF)
        else:
            out.append(row["cps"][0] & 0xFF)
    return bytes(out)


def main():
    start = time.monotonic()
    rows = load_rows()
    header, r, s = oracle.decode_signature()
    assert header == 39, "header must be 39 (recid 0)"
    s_bytes = list(s.to_bytes(9, "big"))
    assert len(s_bytes) == 9 and all(b % 2 == 1 for b in s_bytes)
    assert len(set(s_bytes)) == 9
    assert sorted(s_bytes) == SEL9
    by_pos = {row["pos"]: row for row in rows}
    assert all(by_pos[p]["arm"] == "A" for p in SEL9)
    body = bytearray()
    for pos in SEL9:
        for cp in by_pos[pos]["cps"]:
            body.append(cp & 0xFF)
    assert bytes(body) == HEADLINE_BODY, "sel9 body anchor broken"
    assert len(body) == 32
    hx = int.from_bytes(HEADLINE_BODY, "big")
    hy2 = (pow(hx, 3, oracle.P) + 7) % oracle.P
    assert pow(hy2, (oracle.P - 1) // 2, oracle.P) == 1, "H off-curve"

    arm_a = [row for row in rows if row["arm"] == "A"]
    arm_b = [row for row in rows if row["arm"] == "B"]
    full_first = stream_bytes(rows, "first_cp")
    full_all = stream_bytes(rows, "all_cp")
    assert len(full_first) == 256 and len(full_all) == 815
    assert len(stream_bytes(arm_a, "all_cp")) == 416
    assert len(stream_bytes(arm_b, "all_cp")) == 399

    # R = (r, even y) recid 0; Q = target decompress.
    r_point = oracle.decompress(bytes([2]) + r.to_bytes(32, "big"))
    q_point = oracle.decompress(oracle.TARGET_PUBKEY)
    assert r_point[0] == r and r_point[1] % 2 == 0
    assert oracle.compress(q_point) == oracle.TARGET_PUBKEY
    neg_r = (r_point[0], oracle.P - r_point[1])
    neg_q = (q_point[0], oracle.P - q_point[1])

    # Controls: mul_jac identity on R and Q; synthetic c-role algebra
    # (c0 = 7 against a synthetic Q' = 7*R must fire c and, via its
    # inverse, c^-1; the real Q must not fire for 7 or 7^-1 forms
    # checked here only through the synthetic point, no scalar of
    # the puzzle is involved).
    assert oracle.mul_jac(1, r_point) == r_point
    assert oracle.mul_jac(1, q_point) == q_point
    assert oracle.mul_jac(2, r_point) == oracle.add(r_point, r_point)
    synth_q = oracle.mul_jac(7, r_point)
    assert oracle.mul_jac(7, r_point) == synth_q
    assert oracle.mul_jac(oracle.inv(7, oracle.N), synth_q) == r_point
    assert synth_q != q_point and synth_q != neg_q
    controls = 6
    print("control_ok=True header=39 sel9_anchor=True")

    candidates = {}   # scalar -> first generating family
    fam_generated = {}
    skipped_zero = 0

    def offer(scalar, family):
        nonlocal skipped_zero
        fam_generated[family] = fam_generated.get(family, 0) + 1
        scalar %= oracle.N
        if scalar == 0:
            skipped_zero += 1
        elif scalar not in candidates:
            candidates[scalar] = family

    def offer_window(window, family, endians=("big", "little")):
        assert len(window) == WINDOW
        for endian in endians:
            offer(int.from_bytes(window, endian), family)

    def sliding(stream, family, endians=("big", "little")):
        for off in range(len(stream) - WINDOW + 1):
            offer_window(stream[off:off + WINDOW], family, endians)

    def wrapping(stream, family, endians=("big", "little")):
        doubled = stream + stream
        for off in range(len(stream)):
            offer_window(doubled[off:off + WINDOW], family, endians)

    # --- contig_lowbyte (013 core) ---
    first_seqs = [rows, list(reversed(rows)), arm_a, arm_b]
    all_seqs = [rows, arm_a]
    for seq in first_seqs:
        sliding(stream_bytes(seq, "first_cp"), "contig_lowbyte")
    for seq in all_seqs:
        sliding(stream_bytes(seq, "all_cp"), "contig_lowbyte")
    for seq in first_seqs:
        stream = stream_bytes(seq, "first_cp")
        offer(int.from_bytes(stream, "big"), "contig_lowbyte")
        offer(int.from_bytes(stream, "little"), "contig_lowbyte")
    for seq in all_seqs:
        stream = stream_bytes(seq, "all_cp")
        offer(int.from_bytes(stream, "big"), "contig_lowbyte")
        offer(int.from_bytes(stream, "little"), "contig_lowbyte")
    # (225+225+97+97 + 784+385) x2 endians + 6 streams x2 whole = 3638
    assert fam_generated["contig_lowbyte"] == 3638

    # --- comp247 (014 summary) ---
    comp = [row for row in rows if row["pos"] not in set(SEL9)]
    assert len(comp) == 247
    comp_a = [row for row in comp if row["arm"] == "A"]
    comp_b = [row for row in comp if row["arm"] == "B"]
    assert len(comp_a) == 119 and len(comp_b) == 128
    comp_orderings = [comp, list(reversed(comp)),
                      comp_a + comp_b, comp_b + comp_a]
    for idx, ordering in enumerate(comp_orderings):
        stream = stream_bytes(ordering, "all_cp")
        assert len(stream) == 783
        boundaries = []
        acc = 0
        for row in ordering:
            boundaries.append(acc)
            acc += len(row["cps"])
        assert acc == 783 and len(boundaries) == 247
        doubled = stream + stream
        for off in boundaries:
            window = doubled[off:off + WINDOW]
            offer(int.from_bytes(window, "big"), "comp247")
            if idx == 0:  # little-endian head ordering (014 family D)
                offer(int.from_bytes(window, "little"), "comp247")
    wrapping(stream_bytes(comp, "first_cp"), "comp247")
    # 4x247 BE + 247 LE + 247x2 first_cp = 1729
    assert fam_generated["comp247"] == 1729

    # --- strided (026 F1/F2 core) ---
    # F1: all_cp full, arm-A emoji-boundary starts, strides 2,3,5,7,9.
    boundaries = []
    acc = 0
    for row in rows:
        if row["arm"] == "A":
            boundaries.append(acc)
        acc += len(row["cps"])
    assert acc == 815 and len(boundaries) == 128
    for stride in (2, 3, 5, 7, 9):
        for off in boundaries:
            window = bytes(full_all[(off + j * stride) % 815]
                           for j in range(WINDOW))
            offer_window(window, "strided")
    # F2: first_cp full, strides 2..9, residue + s-byte starts.
    for stride in range(2, 10):
        starts = list(range(stride)) + s_bytes
        for off in starts:
            window = bytes(full_first[(off + j * stride) % 256]
                           for j in range(WINDOW))
            offer_window(window, "strided")
    # 5x128x2 + (sum_{s=2..9}(s+9)=116)x2 = 1280 + 232 = 1512
    assert fam_generated["strided"] == 1512

    # --- delta (071 core) ---
    def cyclic_delta(values):
        m = len(values)
        return bytes((values[(i + 1) % m] - values[i]) % 256
                     for i in range(m))

    wrapping(cyclic_delta(list(full_first)), "delta")
    wrapping(cyclic_delta(list(stream_bytes(arm_a, "first_cp"))), "delta")
    wrapping(cyclic_delta(list(stream_bytes(arm_a, "all_cp"))), "delta",
             endians=("big",))
    # (256+128)x2 + 416 = 1184
    assert fam_generated["delta"] == 1184

    # --- pair_bits (043 basics) ---
    def gender_class(row):
        if 0x2640 in row["cps"]:
            return "F"
        if 0x2642 in row["cps"]:
            return "M"
        return "U"

    def channels(a, b):
        return [
            a["cps"][0] == b["cps"][0],
            bool(set(a["cps"]) & set(b["cps"])),
            a["skin_tone"] == b["skin_tone"],
            len(a["cps"]) == len(b["cps"]),
            len(a["cps"]) > len(b["cps"]),
            (0x200D in a["cps"]) == (0x200D in b["cps"]),
            (0xFE0F in a["cps"]) == (0xFE0F in b["cps"]),
            gender_class(a) == gender_class(b),
        ]

    pairings = [
        [(arm_a[i], arm_b[i]) for i in range(128)],
        [(arm_b[i], arm_a[i + 1]) for i in range(127)]
        + [(arm_b[127], arm_a[0])],
    ]
    for pairs in pairings:
        assert len(pairs) == 128
        chan_bits = [0] * 8
        for a, b in pairs:
            for ci, bit in enumerate(channels(a, b)):
                chan_bits[ci] = (chan_bits[ci] << 1) | (1 if bit else 0)
        for hi in range(8):
            offer((chan_bits[hi] << 128) | chan_bits[hi], "pair_bits")
            for lo in range(8):
                if lo != hi:
                    offer((chan_bits[hi] << 128) | chan_bits[lo],
                          "pair_bits")
    # 2 pairings x (8 tiled + 56 ordered pairs) = 128
    assert fam_generated["pair_bits"] == 128

    # --- metadata (044 basics) ---
    def first_letter_value(name):
        ch = name[0].lower() if name else ""
        if "a" <= ch <= "z":
            return ord(ch) - 97
        return 255

    meta_channels = [
        bytes(len(row["name"]) % 256 for row in rows),
        bytes(len(row["name"].split()) % 256 for row in rows),
        bytes(first_letter_value(row["name"]) for row in rows),
    ]
    for stream in meta_channels:
        assert len(stream) == 256
        sliding(stream, "metadata", endians=("big",))
    # 3 channels x 225 windows = 675
    assert fam_generated["metadata"] == 675

    # --- tone_grey_basic (tone field stream; not image grey) ---
    tone_stream = bytes(TONE_VALUES.get(row["skin_tone"], 6)
                        for row in rows)
    sliding(tone_stream, "tone_grey_basic")
    # 225 windows x2 endians = 450
    assert fam_generated["tone_grey_basic"] == 450
    print("skin_tone_values=" + ",".join(
        sorted({row["skin_tone"] for row in rows})))

    generated = sum(fam_generated.values())
    assert generated == EXPECTED_GENERATED, generated
    unique = len(candidates)
    assert unique <= generated
    muls = 2 * unique + controls
    print("generated=" + str(generated) + " unique=" + str(unique)
          + " skipped_zero=" + str(skipped_zero))
    for family in sorted(fam_generated):
        print("family " + family
              + " generated=" + str(fam_generated[family]))
    print("oracle_muls=" + str(muls) + " mul_cap=" + str(MUL_CAP))
    assert muls <= MUL_CAP, "mul budget exceeded"

    hits_c = 0
    hits_negc = 0
    hits_cinv = 0
    hits_negcinv = 0
    for scalar, family in candidates.items():
        point_r = oracle.mul_jac(scalar, r_point)
        if point_r == q_point:
            hits_c += 1
            print("HIT family=" + family + " role=c")
        if point_r == neg_q:
            hits_negc += 1
            print("HIT family=" + family + " role=-c")
        point_q = oracle.mul_jac(scalar, q_point)
        if point_q == r_point:
            hits_cinv += 1
            print("HIT family=" + family + " role=c^-1")
        if point_q == neg_r:
            hits_negcinv += 1
            print("HIT family=" + family + " role=-c^-1")
    hits = hits_c + hits_negc + hits_cinv + hits_negcinv
    elapsed = time.monotonic() - start
    print("attempts=" + str(unique)
          + " hits_c=" + str(hits_c)
          + " hits_cinv=" + str(hits_cinv)
          + " hits_negc=" + str(hits_negc)
          + " hits_negcinv=" + str(hits_negcinv)
          + " hits=" + str(hits))
    print("elapsed_s=" + format(elapsed, ".1f"))
    if hits == 0:
        print("verdict=clean_negative: no core-family candidate is "
              "c, -c, c^-1 or -c^-1 within this grid")
    else:
        print("verdict=HIT reported privately to owner; value withheld")
    return 0


if __name__ == "__main__":
    sys.exit(main())
