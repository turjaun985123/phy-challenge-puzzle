#!/usr/bin/env python3
"""Seat 062 second transcription source cross-check (Batch 07).

Web search 2026-12-11 found NO independent second transcription.
The only transcription text obtainable is the original
SecretAdmirere post (Bitcointalk topic 5584952 page 2), which is
the seat-002 CSV's own source; it carries 4 draw orders in text
(1 in-out A,B; 2 in-out B,A; 3 arms in-out A then B; 4 arms
in-out B then A) and claims 8 orders plus a coloured version on
Imgur (same author, images, not a text source). The agntn record
and writteninbitcoin carry hints/status, no transcription.

So this seat does the honest fallback: (a) align embedded
source-anchor rows read directly off that post (sel9 plus the
seat-059 suspect rows) against the CSV position by position, and
(b) reconstruct the 8 alternate-order readings deterministically
from the CSV (the 4 posted orders plus their 4 reversals /
out-in forms), census position-by-position disagreement by arm
and at sel9, and re-run exact forms only on disagreement
neighbourhoods (sel9 assemblies under each alternate order,
32-byte windows at disagreeing sel9 rows, head/tail windows of
each alternate stream). This tests order ambiguity, NOT glyph
identity: every alternate order is built from the same CSV rows,
so a coherent identity/tone error is invisible here by
construction. That limit is stated, not hidden.

Every unique candidate: one mul_jac, checked as k (x mod n == r,
z-free) and as d (compress == target). A hit prints HIT + family
only, never the scalar, never a WIF. Deterministic, pure stdlib,
exit 0 on a clean negative. No local execution was performed
(CI-only law); counts are exact by construction or printed.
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

# Source-anchor rows read off the SecretAdmirere post, order 1
# (position, side, glyph), for sel9 and the seat-059 suspects
# (9, 30, 52, 129, 196, 232, 244). Same author as the CSV source:
# this checks CSV extraction fidelity, not image truth.
SOURCE_ANCHORS = [
    (9, "A", "u1F9D1.u1F430.2.L+u1F9D1.u1F430.5.R"),
    (11, "A", "u261D.5"),
    (30, "B", "u26F9.1.W"),
    (41, "A", "u1F9D7.5.W"),
    (43, "A", "u270A.2"),
    (52, "B", "u1F468.u1F430.5.L+u1F468.u1F430.4.R"),
    (91, "A", "u1F3C3.3"),
    (129, "A", "u1F3CB.0.M"),
    (137, "A", "u1F9CE.2.W.u27A1"),
    (161, "A", "u1F63A"),
    (171, "A", "u2639"),
    (177, "A", "u1F477.5.W"),
    (196, "B", "u1F9D1_u1FA70.1"),
    (217, "A", "u1F468_u2708.4"),
    (232, "B", "u1FAEA"),
    (244, "B", "u1F469.u1F430.2.L+u1F469.u1F430.3.R"),
]


def load_rows():
    path = os.path.join(ROOT, "experiments",
                        "002-emoji-transcription", "transcription.csv")
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            cps = [int(tok, 16) for tok in row["codepoints_hex"].split()]
            rows.append((int(row["index"]), row["arm"].strip(),
                         row["glyph"].strip(), cps))
    rows.sort(key=lambda r: r[0])
    assert len(rows) == 256
    assert [r[0] for r in rows] == list(range(1, 257))
    return rows


ROWS = load_rows()
BY_POS = dict((r[0], r) for r in ROWS)


def low_bytes(rows):
    return bytes(cp & 0xFF for r in rows for cp in r[3])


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
    assert all(b % 2 == 1 for b in S_BYTES), "s bytes all odd"
    assert len(set(S_BYTES)) == 9
    assert SEL == [11, 41, 43, 91, 137, 161, 171, 177, 217]
    assert low_bytes([BY_POS[p] for p in SEL]) == H_BODY
    assert on_curve_body(H_BODY), "H on curve"
    assert oracle.compress(oracle.mul_jac(1)) == bytes.fromhex(
        "0279be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798")
    assert all(BY_POS[p][1] == "A" for p in SEL), "sel9 all arm A"
    print("anchor_ok=True sel=%s" % ",".join(str(p) for p in SEL))


def source_anchor_census():
    agree = 0
    disagree = []
    sel9_agree = 0
    sel9_total = 0
    for pos, side, glyph in SOURCE_ANCHORS:
        row = BY_POS[pos]
        ok = (row[1] == side and row[2] == glyph)
        if pos in SEL:
            sel9_total += 1
            if ok:
                sel9_agree += 1
        if ok:
            agree += 1
        else:
            disagree.append(pos)
            print("anchor_disagree pos=%d csv_arm=%s src_arm=%s "
                  "csv_glyph=%s src_glyph=%s"
                  % (pos, row[1], side, row[2], glyph))
    print("source_anchors total=%d agree=%d disagree=%d "
          "sel9_agree=%d sel9_total=%d disagree_positions=%s"
          % (len(SOURCE_ANCHORS), agree, len(disagree),
             sel9_agree, sel9_total,
             ",".join(str(p) for p in disagree) or "none"))
    return disagree


def build_orders():
    base = list(range(1, 257))
    odds = [p for p in base if p % 2 == 1]
    evens = [p for p in base if p % 2 == 0]
    pairswap = []
    for i in range(0, 256, 2):
        pairswap.append(base[i + 1])
        pairswap.append(base[i])
    orders = [
        ("order1_inout_AB_baseline", base),
        ("order2_inout_BA_pairswap", pairswap),
        ("order3_arms_A_then_B", odds + evens),
        ("order4_arms_B_then_A", evens + odds),
        ("order5_outin_reverse_AB", list(reversed(base))),
        ("order6_outin_reverse_BA", list(reversed(pairswap))),
        ("order7_arms_outin_A_then_B",
         list(reversed(odds)) + list(reversed(evens))),
        ("order8_arms_outin_B_then_A",
         list(reversed(evens)) + list(reversed(odds))),
    ]
    for name, perm in orders:
        assert sorted(perm) == base, name
    assert orders[0][1] == base
    assert all(orders[1][1][i] != base[i] for i in range(256))
    return orders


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


def submit_body(family, body):
    variants = [body, body[::-1]]
    if len(body) > 32:
        variants.append(body[:32])
        variants.append(body[-32:])
    for variant in variants:
        check(family, int.from_bytes(variant, "big"))


def census_and_forms(orders):
    # Baseline control assembly (known dead; dedup anchor).
    submit_body("baseline_sel9_control", H_BODY)
    for name, perm in orders:
        same_index = 0
        same_arm = 0
        disagree_a = 0
        disagree_b = 0
        for pos in range(1, 257):
            idx = perm[pos - 1]
            if idx == pos:
                same_index += 1
            if BY_POS[idx][1] == BY_POS[pos][1]:
                same_arm += 1
            if idx != pos and BY_POS[pos][1] == "A":
                disagree_a += 1
            if idx != pos and BY_POS[pos][1] == "B":
                disagree_b += 1
        # What sits at the s-byte positions under this order.
        at_sel = [perm[p - 1] for p in SEL]
        at_sel_sorder = [perm[p - 1] for p in S_BYTES]
        sel_same = sum(1 for a, b in zip(at_sel, SEL) if a == b)
        sel_arm_a = sum(1 for idx in at_sel if BY_POS[idx][1] == "A")
        body = low_bytes([BY_POS[idx] for idx in at_sel])
        # Where the baseline sel9 glyphs land in this order.
        landing = [perm.index(p) + 1 for p in SEL]
        print("order=%s same_index=%d same_arm=%d disagree=%d "
              "disagree_at_A=%d disagree_at_B=%d sel9_same=%d "
              "sel9_armA=%d sel9_body_len=%d sel9_on_curve=%s "
              "sel9_exact_H=%s at_sel=%s sel9_landing=%s"
              % (name, same_index, same_arm, 256 - same_index,
                 disagree_a, disagree_b, sel_same, sel_arm_a,
                 len(body), on_curve_body(body), body == H_BODY,
                 ",".join(str(i) for i in at_sel),
                 ",".join(str(i) for i in landing)))
        if name == "order1_inout_AB_baseline":
            assert same_index == 256 and sel_same == 9
            assert body == H_BODY
            continue
        # Exact forms only on disagreement neighbourhoods.
        submit_body("alt_sel9_assembly", body)
        submit_body("alt_sel9_assembly",
                    low_bytes([BY_POS[idx] for idx in at_sel_sorder]))
        stream = low_bytes([BY_POS[idx] for idx in perm])
        offsets = []
        offset = 0
        for idx in perm:
            offsets.append(offset)
            offset += len(BY_POS[idx][3])
        for p in SEL:
            if perm[p - 1] == p:
                continue
            start = offsets[p - 1]
            for cand_start in (start, start + len(BY_POS[perm[p - 1]][3]) - 32):
                clamped = max(0, min(cand_start, len(stream) - 32))
                check("alt_sel9_window",
                      int.from_bytes(stream[clamped:clamped + 32], "big"))
        for arm in ("A", "B"):
            arm_stream = low_bytes([BY_POS[idx] for idx in perm
                                    if BY_POS[idx][1] == arm])
            check("alt_head_tail",
                  int.from_bytes(arm_stream[:32], "big"))
            check("alt_head_tail",
                  int.from_bytes(arm_stream[-32:], "big"))
        check("alt_head_tail", int.from_bytes(stream[:32], "big"))
        check("alt_head_tail", int.from_bytes(stream[-32:], "big"))


def main():
    started = time.time()
    anchors()
    source_anchor_census()
    orders = build_orders()
    print("orders=%d positions_compared=%d independent_source=none_found"
          % (len(orders), len(orders) * 256))
    census_and_forms(orders)
    total_gen = 0
    total_uniq = 0
    for family in sorted(STATS):
        gen, uniq, hits = STATS[family]
        total_gen += gen
        total_uniq += uniq
        print("family=%s generated=%d unique=%d hits=%d"
              % (family, gen, uniq, hits))
    # Construction bound: baseline 2 + 7 alt orders, each at most
    # 2 sel9 assemblies x 4 variants + 9 sel9 x 2 windows + 6
    # head/tail = 32, so total <= 226.
    assert total_gen <= 226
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
