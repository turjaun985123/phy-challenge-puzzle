#!/usr/bin/env python3
"""Seat 126: cross-arm equivalence class-key residual (Batch 13).

Seat 120 tested cross-arm nearest-equivalent offset streams under
tone-stripped and gender-neutral keys only: for each row of one arm,
the arm-step offset to the nearest equivalent row in the other arm
(ties to lower index), both directions, signed and absolute
encodings, every 32-byte window big- and little-endian, k/d/c.
Batch 12 CI closed it dead at 1,552 generated / 777 unique, hits=0
(ANALYSIS.md, CI run 48884705933).

This seat is the residual seat 120 ranked for Batch 13: the same
construction with the two proven equivalence-class keys of seats
005/018 in place of the tone/gender keys -- full equivalence
(153 classes: tone/VS stripped, gender sign plus preceding ZWJ
removed with the person map applied, hair and facing-right
components plus preceding ZWJ removed) and base+gender-neutral
(129 classes: first codepoint only, person-mapped). Rows are keyed
by class id (first appearance in draw order); matching by class id
is matching by normalized key, since the id map is a bijection on
classes. Class counts 153/129 are asserted against the CSV, as in
seat 018.

Match-density gate, pre-registered here before any CI census is
seen: a (class key, direction) combination is tested only if at
least 32 of its 128 source rows (25 percent) have an equivalent in
the other arm. Below that density the stream is over 75 percent
sentinel, a 32-byte window carries under 8 informative bytes in
expectation, and the offset reading cannot plausibly be the
author's spacestamp between equivalents; grinding it anyway is
exactly what seat 120's gate was meant to prevent. A combination
that fails the gate prints a no-signal certificate with zero
attempts and no density claim, following the seat 119 precedent
(gate fail, attempts=0). The seat 120 tone/gender census is
recomputed and printed for comparison only; those families are
dead and are not re-checked.

Counts exact by construction: each passing combination contributes
2 encodings x 97 windows x 2 byte orders = 388 generated (194 per
family); 4 combinations pass at most, so generated is
388 x passing_combinations, at most 1,552. Unique is printed by CI
and is at most generated; oracle multiplications are exactly
2 x unique (G for k/d, R for c), asserted.

Every unique candidate checked as k (x(kG) mod n == r), d
(compress(kG) == target) and c (c*R == Q). A hit prints HIT +
family + role only, never the scalar, never a WIF. Deterministic,
pure stdlib, exit 0 on clean negative or gate failure. No local
execution (CI-only law).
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
TONES = (0x1F3FB, 0x1F3FC, 0x1F3FD, 0x1F3FE, 0x1F3FF)
VS = (0xFE0E, 0xFE0F)
HAIR = (0x1F9B0, 0x1F9B1, 0x1F9B2, 0x1F9B3)
GENDER_SIGNS = (0x2640, 0x2642)
ZWJ = 0x200D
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
# Pre-registered match-density gate: at least 32 of 128 source rows
# matched (25 percent) per class key and direction, else no-signal
# certificate and zero attempts for that combination.
GATE_MIN_MATCHED = 32
ARM_ROWS = 128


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


def low_bytes(rows):
    return bytes(cp & 0xFF for r in rows for cp in r[2])


def read_text(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return f.read()


def anchors():
    analysis = read_text("ANALYSIS.md")
    assert HEADER == 39
    assert bytes(S_BYTES).hex() == "5b890b292ba1abd9b1"
    assert all(b % 2 == 1 for b in S_BYTES), "s bytes all odd"
    assert len(set(S_BYTES)) == 9
    assert SEL == [11, 41, 43, 91, 137, 161, 171, 177, 217]
    assert low_bytes([BY_POS[p] for p in SEL]) == H_BODY
    h_point = oracle.decompress(bytes([3]) + H_BODY)
    assert oracle.compress(h_point) == bytes([3]) + H_BODY
    assert 0 not in H_BODY, "H has no zero byte"
    assert oracle.compress(oracle.mul_jac(1)) == bytes.fromhex(
        "0279be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798")
    assert len(ARM_A) == 128 and len(ARM_B) == 128
    assert all(BY_POS[p][1] == "A" for p in SEL), "sel9 all arm A"
    r_point = oracle.decompress(bytes([2]) + R_REAL.to_bytes(32, "big"))
    assert r_point[0] == R_REAL
    q_point = oracle.decompress(oracle.TARGET_PUBKEY)
    assert oracle.compress(q_point) == oracle.TARGET_PUBKEY
    # Batch 12 closure anchors, exact strings from ANALYSIS.md.
    for needle in ("Batch 12 results (CI run 48884705933, green first "
                   "push, head abf7bca",
                   "Key hits: 0. Still UNSOLVED",
                   "cross-arm equivalence",
                   "offset (120: 1,552/777)",
                   "coin tick census: no primary detector under",
                   "pre-registered rule, gate fail, attempts=0 (119)",
                   "Batch 13 ranking",
                   "in experiments/120 FINDINGS"):
        assert needle in analysis, needle
    print("anchor_ok=True sel=%s batch12_closed=True seat120_dead=1552/777"
          % ",".join(str(p) for p in SEL))
    return r_point, q_point


# --- normalizations (seat 005/018 definitions, verbatim) -------------------
def strip_tone(cps):
    return tuple(c for c in cps if c not in TONES)


def strip_vs(cps):
    return tuple(c for c in cps if c not in VS)


def strip_gender(cps):
    out = []
    for c in cps:
        if c in GENDER_SIGNS:
            if out and out[-1] == ZWJ:
                out.pop()
            continue
        out.append(PERSON_MAP.get(c, c))
    return tuple(out)


def strip_hair(cps):
    out = []
    for c in cps:
        if c in HAIR:
            if out and out[-1] == ZWJ:
                out.pop()
            continue
        out.append(c)
    return tuple(out)


def strip_direction(cps):
    out = []
    for c in cps:
        if c == DIRECTION:
            if out and out[-1] == ZWJ:
                out.pop()
            continue
        out.append(c)
    return tuple(out)


def full_equivalence(cps):
    return strip_direction(strip_hair(strip_gender(
        strip_vs(strip_tone(cps)))))


def base_gender_neutral(cps):
    return (PERSON_MAP.get(cps[0], cps[0]),)


def class_ids(norm_fn, expected):
    # Class id by first appearance in draw order over all 256 rows.
    ids = {}
    per_pos = {}
    for row in ROWS:
        norm_key = norm_fn(row[2])
        if norm_key not in ids:
            ids[norm_key] = len(ids)
        per_pos[row[0]] = ids[norm_key]
    assert len(ids) == expected, (len(ids), expected)
    assert sorted(ids.values()) == list(range(expected))
    return per_pos


# --- seat 120 keys, census comparison only ---------------------------------
def key_tone_stripped(row):
    return tuple(cp for cp in row[2]
                 if cp not in TONES and cp != 0xFE0F)


def key_gender_neutral(row):
    drop = TONES + (0xFE0F, 0x200D, 0x2640, 0x2642)
    return tuple(cp for cp in row[2] if cp not in drop)


STATS = {}
SEEN = set()
HITS = 0
MULS = 0
R_POINT = None
Q_POINT = None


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
    MULS += 2
    point = oracle.mul_jac(value)
    is_k = point is not None and (point[0] % N) == R_REAL
    is_d = point is not None and oracle.compress(point) == oracle.TARGET_PUBKEY
    c_point = oracle.mul_jac(value, R_POINT)
    is_c = c_point is not None and c_point == Q_POINT
    for role, flag in (("k", is_k), ("d", is_d), ("c", is_c)):
        if flag:
            hits += 1
            HITS += 1
            print("HIT family=%s role=%s" % (family, role))
    STATS[family] = (gen, uniq, hits)


def nearest_offsets(src_keys, dst_keys):
    # For each source index, offset to the nearest destination index
    # with an equal key (ties to the lower destination index), or
    # None if the key has no destination row.
    dst_by_key = {}
    for j, dst_key in enumerate(dst_keys):
        dst_by_key.setdefault(dst_key, []).append(j)
    offsets = []
    matched = 0
    for i, src_key in enumerate(src_keys):
        cands = dst_by_key.get(src_key, [])
        if cands:
            matched += 1
            j = min(cands, key=lambda t: (abs(t - i), t))
            offset = j - i
            assert -127 <= offset <= 127
            offsets.append(offset)
        else:
            offsets.append(None)
    return offsets, matched


def encode_offsets(offsets, encoding):
    # Signed: offset+128, sentinel 0. Absolute: abs(offset),
    # sentinel 255 (unreachable as a real absolute value when both
    # arms have 128 rows; asserted by the offset range above).
    out = []
    for offset in offsets:
        if offset is None:
            out.append(0 if encoding == "signed" else 255)
        elif encoding == "signed":
            out.append(offset + 128)
        else:
            out.append(abs(offset))
    return bytes(out)


def gate_passes(matched):
    return matched >= GATE_MIN_MATCHED


def controls():
    # Synthetic controls: known nearest offsets, tie-break, sentinel
    # behaviour in both encodings, class-id keying, gate boundary.
    offsets, matched = nearest_offsets([10, 20, 30, 40],
                                       [99, 20, 10, 10])
    # 10 -> nearest j=2 offset +2; 20 -> j=1 offset 0; 30, 40 none.
    assert offsets == [2, 0, None, None]
    assert matched == 2
    assert list(encode_offsets(offsets, "signed")) == [130, 128, 0, 0]
    assert list(encode_offsets(offsets, "abs")) == [2, 0, 255, 255]
    # Tie between j=0 and j=2 for i=1 resolves to the lower index.
    tie_offsets, tie_matched = nearest_offsets([7, 7], [7, 9, 7])
    assert tie_offsets == [0, -1]
    assert tie_matched == 2
    assert not gate_passes(GATE_MIN_MATCHED - 1)
    assert gate_passes(GATE_MIN_MATCHED)
    assert gate_passes(ARM_ROWS)
    print("cross_arm_class_controls_ok=True gate_min_matched=%d"
          % GATE_MIN_MATCHED)


def seat120_census():
    # Recompute the seat 120 census for comparison; print only.
    # Those families are dead (1,552/777) and are not re-checked.
    directions = (("AtoB", ARM_A, ARM_B), ("BtoA", ARM_B, ARM_A))
    for key_name, key_fn in (("tone_stripped", key_tone_stripped),
                             ("gender_neutral", key_gender_neutral)):
        for dir_name, src_rows, dst_rows in directions:
            src_keys = [key_fn(r) for r in src_rows]
            dst_keys = [key_fn(r) for r in dst_rows]
            offsets, matched = nearest_offsets(src_keys, dst_keys)
            assert len(offsets) == ARM_ROWS
            print("seat120_census key=%s direction=%s matched=%d "
                  "unmatched=%d density=%.4f"
                  % (key_name, dir_name, matched, ARM_ROWS - matched,
                     matched / ARM_ROWS))


def family_cross_arm_class_keys():
    assert len(ARM_A) == ARM_ROWS and len(ARM_B) == ARM_ROWS
    controls()
    seat120_census()
    cid_forms = (("full153", class_ids(full_equivalence, 153)),
                 ("base129", class_ids(base_gender_neutral, 129)))
    for key_name, per_pos in cid_forms:
        print("class_census key=%s classes=%d"
              % (key_name, len(set(per_pos.values()))))
    directions = (("AtoB", ARM_A, ARM_B), ("BtoA", ARM_B, ARM_A))
    passing = 0
    for key_name, per_pos in cid_forms:
        for dir_name, src_rows, dst_rows in directions:
            src_keys = [per_pos[r[0]] for r in src_rows]
            dst_keys = [per_pos[r[0]] for r in dst_rows]
            offsets, matched = nearest_offsets(src_keys, dst_keys)
            assert len(offsets) == ARM_ROWS
            print("xarm_class_census key=%s direction=%s matched=%d "
                  "unmatched=%d density=%.4f gate_min=%d"
                  % (key_name, dir_name, matched, ARM_ROWS - matched,
                     matched / ARM_ROWS, GATE_MIN_MATCHED))
            if not gate_passes(matched):
                print("no_signal_certificate key=%s direction=%s "
                      "matched=%d gate_min=%d attempts=0 claim=none "
                      "reason=match_density_below_gate"
                      % (key_name, dir_name, matched, GATE_MIN_MATCHED))
                continue
            passing += 1
            print("gate_pass key=%s direction=%s matched=%d"
                  % (key_name, dir_name, matched))
            for encoding in ("signed", "abs"):
                family = "xarm_%s_%s_%s" % (key_name, dir_name,
                                            encoding)
                stream = encode_offsets(offsets, encoding)
                assert len(stream) == ARM_ROWS
                for start in range(len(stream) - 31):
                    body = stream[start:start + 32]
                    assert len(body) == 32
                    check(family, int.from_bytes(body, "big"))
                    check(family, int.from_bytes(body, "little"))
    return passing


def main():
    global R_POINT, Q_POINT
    started = time.time()
    R_POINT, Q_POINT = anchors()
    passing = family_cross_arm_class_keys()
    total_gen = 0
    total_uniq = 0
    for family in sorted(STATS):
        gen, uniq, hits = STATS[family]
        total_gen += gen
        total_uniq += uniq
        print("family=%s generated=%d unique=%d hits=%d"
              % (family, gen, uniq, hits))
    # Exact: 2 families per passing combination, 194 generated
    # each (97 windows x 2 byte orders), 388 per combination,
    # at most 4 combinations and 1,552 generated.
    assert 0 <= passing <= 4
    assert len(STATS) == 2 * passing
    for family in STATS:
        assert STATS[family][0] == 194, family
    assert total_gen == 388 * passing
    assert total_gen <= 1552
    assert total_uniq <= total_gen
    assert total_uniq < 15000
    assert MULS == 2 * total_uniq
    print("gate_passing_combinations=%d gate_failed_combinations=%d"
          % (passing, 4 - passing))
    if passing == 0:
        print("no_signal_certificate scope=all_class_keys "
              "attempts=0 claim=none")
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
