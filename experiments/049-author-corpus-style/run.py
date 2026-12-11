#!/usr/bin/env python3
"""Seat 049 author-corpus construction style (Batch 05, 040 item 9).

Corpus: kTimesG has exactly two catalogued puzzles (author page):
the 2024 80-bit interval challenge and this Phy Challenge. Web
findings are encoded below as data with source URLs; no author was
contacted and no live browser was used.

Prior construction (80-bit, solved 2024): an 80-bit unknown chunk
embedded at bit shift 361 inside a 511-bit integer with known
flanks on both sides, reduced mod n; solving = one EC subtraction
plus one multiplication by inv(2**361) to normalise the chunk to
the bottom. Announced in advance, range post carried a SHA-256
commitment to the solving steps, generation script posted after
the claim (2024-11-04).

This script: (1) verifies the prior interval arithmetic from the
published min/max; (2) scores falsifiable style predictions
against Phy anchors (1-based sel9, ascending assembly, arm-A
sampling, tiny contiguous s, unsorted s); (3) applies the two
surviving author priors -- bitfield embedding of a contiguous
chunk into a known base at an arbitrary (non-byte-aligned) shift,
and affine normalisation with author constants -- as a counted
candidate set checked as k (x mod n == r) and as d (target).
Seat 021 covered byte-offset XOR/add/sub of s/position integers
and affine a <= 32; bit offsets, bitfield replace, packed 7-bit
arm-A indices, and author constants 37/80/128/256/361/511 are
outside that enumeration. A hit prints HIT + count only.
Deterministic, pure stdlib, exit 0 on a clean negative.
No local execution was performed (CI only law).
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

# --- web findings encoded as data (see FINDINGS.md for citations) ---
CORPUS = [
    ("prior_puzzles_catalogued", 2,
     "https://puzzles.agntn.dev/raw/authors/ktimesg.md"),
    ("prior_prize_btc", "0.005",
     "https://puzzles.agntn.dev/raw/collections/80-bit.md"),
    ("prior_unknown_bits", 80,
     "https://puzzles.agntn.dev/raw/collections/80-bit.md"),
    ("prior_container_bits", 511,
     "https://puzzles.agntn.dev/raw/collections/80-bit.md"),
    ("prior_chunk_shift", 361,
     "https://puzzles.agntn.dev/raw/collections/80-bit.md"),
    ("prior_steps_hash_committed", True,
     "https://writteninbitcoin.com/en/puzzles/ktimesg-80-bit-challenge"),
    ("prior_generation_script_posted", "2024-11-04",
     "https://writteninbitcoin.com/en/puzzles/ktimesg-80-bit-challenge"),
    ("prior_announced_in_advance", "2024-10-16",
     "https://puzzles.agntn.dev/raw/collections/80-bit.md"),
    ("phy_prize_sats", 800000,
     "https://puzzles.agntn.dev/collections/phy"),
]
PRIOR_MIN = int(
    "659756abf6c17ca70e0000000000000000000140be6ddd93e441f8d4b4a85653"
    "b20b4cdcc5c748207a0daa16191d07a425d8080c276f9412472e0429e61bc355", 16)
PRIOR_MAX = int(
    "659756abf6c17ca70fffffffffffffffffffff40be6ddd93e441f8d4b4a85653"
    "b20b4cdcc5c748207a0daa16191d07a425d8080c276f9412472e0429e61bc355", 16)
AUTHOR_CONSTANTS = [37, 80, 128, 256, 361, 511]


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
    # Prior interval arithmetic, from the published min/max alone.
    assert PRIOR_MIN.bit_length() == 511
    assert PRIOR_MAX.bit_length() == 511
    mask = ((1 << 80) - 1) << 361
    assert (PRIOR_MAX ^ PRIOR_MIN) == mask
    assert (PRIOR_MAX - PRIOR_MIN) == mask
    assert (PRIOR_MIN & mask) == 0
    # Known flanks on both sides of the unknown chunk.
    assert PRIOR_MIN >> 441 != 0
    assert PRIOR_MIN & ((1 << 361) - 1) != 0
    assert 361 % 8 != 0  # chunk shift is not byte-aligned

    # Phy anchors.
    assert HEADER == 39
    assert all(b % 2 == 1 for b in S_BYTES)
    assert len(set(S_BYTES)) == 9
    assert S_REAL.bit_length() == 71
    assert all(BY_POS[p][1] == "A" for p in SEL)
    assert len(ARM_A) == 128
    asc_body = low_bytes([BY_POS[p] for p in SEL])
    assert asc_body == H_BODY
    assert on_curve_body(H_BODY)
    sorder_body = low_bytes([BY_POS[p] for p in S_BYTES])
    zero_based_body = low_bytes([BY_POS[p - 1] for p in SEL if p > 1])
    inversions = sum(1 for i in range(9) for j in range(i + 1, 9)
                     if S_BYTES[i] > S_BYTES[j])
    assert inversions > 0
    assert oracle.compress(oracle.mul_jac(1)) == bytes.fromhex(
        "0279be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798")
    print("anchor_ok=True prior_bits=511 chunk=80 shift=361 "
          "sel=%s s_inversions=%d sorder_is_h=%s zero_based_is_h=%s "
          "reversed_h_on_curve=%s"
          % (",".join(str(p) for p in SEL), inversions,
             sorder_body == H_BODY, zero_based_body == H_BODY,
             on_curve_body(H_BODY[::-1])))
    return {
        "one_based": asc_body == H_BODY and zero_based_body != H_BODY,
        "ascending": asc_body == H_BODY and sorder_body != H_BODY,
        "arm_a": all(BY_POS[p][1] == "A" for p in SEL),
        "tiny_contiguous_s": S_REAL.bit_length() <= 72,
        "unsorted_s": inversions > 0,
        "big_endian_h": on_curve_body(H_BODY),
    }


def predictions(a):
    # id, prediction, status, evidence key or note
    rows = [
        ("P1_index_base_1",
         "indices are 1-based (prior: puzzle idx, interval [1, 2^n])",
         "PASS" if a["one_based"] else "FAIL"),
        ("P2_ascending_assembly",
         "assembly order is ascending draw order, not sample order",
         "PASS" if a["ascending"] else "FAIL"),
        ("P3_one_primary_arm",
         "one of two arms/herds is primary (prior tame/wild split)",
         "PASS" if a["arm_a"] else "FAIL"),
        ("P4_tiny_contiguous_chunk",
         "payload is one small contiguous chunk (prior 80 bits; s 71)",
         "PASS" if a["tiny_contiguous_s"] else "FAIL"),
        ("P5_sample_order_preserved",
         "sampled order is kept unsorted in the published artifact",
         "PASS" if a["unsorted_s"] else "FAIL"),
        ("P6_big_endian",
         "byte strings read big-endian (prior int.from_bytes big)",
         "PASS" if a["big_endian_h"] else "FAIL"),
        ("P7_bitfield_embed",
         "k/d is a chunk embedded at an arbitrary bit shift in a "
         "known base (prior shift 361 in 511 bits)",
         "OPEN_TESTED_THIS_SEAT"),
        ("P8_affine_normalisation",
         "k/d is an affine transform with author constants "
         "(prior one sub + one mul by inv(2**shift))",
         "OPEN_TESTED_THIS_SEAT"),
        ("P9_exact_bytes_recoverable",
         "author pre-commits/validates, so exact signed bytes are "
         "recoverable from the first post (z not lost)",
         "OPEN_TENSION_54K_DEAD_VARIANTS"),
        ("P10_hash_not_in_derivation",
         "hash used only as commitment (prior) / excluded (Phy "
         "'no hashing'), never as the derivation",
         "PASS_CONSISTENT"),
        ("P11_hints_pointer_or_bait",
         "later hints are terse pointers or bait, payload in first "
         "post (meta-clue already closed as bait, seat 019)",
         "PASS_CONSISTENT"),
        ("P12_awkward_parameters",
         "round container, awkward payload parameters (511/361/37 "
         "prior; 256/2048 vs 9-byte s, 17 separators in Phy)",
         "PASS_CONSISTENT"),
    ]
    counts = {}
    for pid, text, status in rows:
        counts[status] = counts.get(status, 0) + 1
        print("prediction id=%s status=%s text=%s" % (pid, status, text))
    print("prediction_counts=%s total=%d"
          % (sorted(counts.items()), len(rows)))
    assert len(rows) == 12
    return rows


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


def pack(values, width):
    out = 0
    for v in values:
        assert 0 <= v < (1 << width)
        out = (out << width) | v
    return out, width * len(values)


def bases():
    arm_a32 = low_bytes(ARM_A)[:32]
    assert len(arm_a32) == 32
    return [
        ("h_body", int.from_bytes(H_BODY, "big")),
        ("r", R_REAL),
        ("target_x", int.from_bytes(oracle.TARGET_PUBKEY[1:], "big")),
        ("armA_first32", int.from_bytes(arm_a32, "big")),
    ]


def chunks():
    idx_asc = [(p - 1) // 2 for p in SEL]
    idx_sorder = [(p - 1) // 2 for p in S_BYTES]
    v1, w1 = pack(idx_asc, 7)
    v2, w2 = pack(idx_sorder, 7)
    v3, w3 = pack(SEL, 8)
    assert (w1, w2, w3) == (63, 63, 72)
    return [
        ("arma_idx7_asc", v1, w1),
        ("arma_idx7_sorder", v2, w2),
        ("pos8_asc", v3, w3),
        ("s_int", S_REAL, 72),
    ]


def family_embed():
    # Prior form: known base, unknown chunk OR-ed in at shift 361.
    # Generalised: every bit shift, replace/xor/add, four bases.
    for _, base in bases():
        for _, chunk, width in chunks():
            field_mask = (1 << width) - 1
            for shift in range(0, 256 - width + 1):
                placed = chunk << shift
                cleared = base & ~(field_mask << shift)
                check("embed_replace", cleared | placed)
                check("embed_xor", base ^ placed)
                check("embed_add", base + placed)


def family_affine():
    multipliers = []
    for c in AUTHOR_CONSTANTS:
        multipliers.append(c)
        multipliers.append(pow(c, -1, N))
    offsets = [0, 1, -1, 17, 80, 361, 511, S_REAL, -S_REAL]
    assert len(multipliers) == 12 and len(offsets) == 9
    for _, base in bases():
        for a in multipliers:
            for b in offsets:
                check("affine_author", a * base + b)


def main():
    started = time.time()
    for name, value, url in CORPUS:
        print("corpus fact=%s value=%s source=%s" % (name, value, url))
    a = anchors()
    predictions(a)
    family_embed()
    family_affine()
    total_gen = 0
    total_uniq = 0
    for family in sorted(STATS):
        gen, uniq, hits = STATS[family]
        total_gen += gen
        total_uniq += uniq
        print("family=%s generated=%d unique=%d hits=%d"
              % (family, gen, uniq, hits))
    # Exact generated counts by construction:
    # embed per base per op: shifts (194+194+185+185) = 758
    # embed total: 758 x 4 bases x 3 ops = 9096 (3032 per op)
    # affine: 4 bases x 12 multipliers x 9 offsets = 432
    assert STATS["embed_replace"][0] == 3032
    assert STATS["embed_xor"][0] == 3032
    assert STATS["embed_add"][0] == 3032
    assert STATS["affine_author"][0] == 432
    assert total_gen == 9528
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
