#!/usr/bin/env python3
"""Seat 030 synthesis: fresh-angle audit under Batch 02 constraints.

Proven constraints fed in (ANALYSIS.md, seats 001-020): k-first backward
construction (solve for d); all 9 s bytes odd, so s-selected emojis are
all arm A; sel9 low bytes are exactly 32 and on-curve (H), costing the
author roughly 33 rejection tries; spiral geometry is an exact sqrt
phyllotaxis (draw order confirmed, geometry itself carries no extra
data); tone-vs-grey correlation is chance-level, so transcription tones
are doubtful and/or normalization is not grey-mean based; exact signed
bytes z unrecovered after >36k variants; contiguous low-byte / RGI /
equivalence stream windows, complementary-247 shuffle-rotate readings,
H small relations, and the meta-clue are dead.

This seat does three things:
  1. Re-simulates the rejection step: sampling 9 distinct positions
     with and without the arm-A restriction, measuring P(exactly 32
     codepoints), P(on-curve), expected author tries, and how often a
     successful unrestricted sample is all-odd by chance.
  2. Enumerates a construction-parameter grid (subset x channel x
     extraction x s-role), hard-filters combos killed by the dead list
     or by proven facts, and ranks survivors with an explicit,
     labelled heuristic score.
  3. Oracle-tests the NEW concrete scalar families the audit produces
     (none repeats a dead family): arm-B mirror of sel9, s-step walk
     extraction, codepoint-length channel, sel9 gap channel,
     permutation-rank (Lehmer) scalars, weighted-sum aggregation,
     codepoint high-byte exact forms, signed-text word-length channel,
     second-stage s selection into arm/complement lists.

Every unique candidate: one mul_jac, checked as k (x mod n == r,
z-free) and as d (compress == target). A hit prints HIT + count only,
never the scalar and never its construction label. Deterministic,
pure stdlib, no network, exit 0 on a clean negative.
"""
import csv
import itertools
import os
import random
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "tools"))
import oracle  # noqa: E402

P, N = oracle.P, oracle.N
HEADER, R_REAL, S_REAL = oracle.decode_signature()
S_BYTES = list(S_REAL.to_bytes(9, "big"))
SEL = sorted(S_BYTES)
HEADLINE_BODY = bytes.fromhex(
    "1dffd7ff0d400f0afcc3fdcefc0d400"
    "f0da10f3a390f77ff0d400f68fe0d080") + bytes([0x66])
SEED = 20261211
SAMPLES = 30000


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
ARM_A = [r for r in ROWS if r[1] == "A"]
ARM_B = [r for r in ROWS if r[1] == "B"]
SEL_ROWS = [BY_POS[p] for p in SEL]
COMPLEMENT = [r for r in ROWS if r[0] not in set(SEL)]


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
    assert low_bytes(SEL_ROWS) == HEADLINE_BODY, "sel9 body anchor"
    assert on_curve_body(HEADLINE_BODY), "H on curve anchor"
    assert oracle.compress(oracle.mul_jac(1)) == bytes.fromhex(
        "0279be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798")
    inv = 0
    for i in range(9):
        for j in range(i + 1, 9):
            if S_BYTES[i] > S_BYTES[j]:
                inv += 1
    print("control_ok=True s_inversions=" + str(inv) +
          " sel_positions=" + ",".join(str(p) for p in SEL))


def rejection_simulation():
    rng = random.Random(SEED)
    arm_a_pos = list(range(1, 256, 2))
    all_pos = list(range(1, 257))
    for name, pool in (("armA_pool", arm_a_pos), ("all256_pool", all_pos)):
        len32 = 0
        success = 0
        success_all_odd = 0
        success_prefix03 = 0
        for _ in range(SAMPLES):
            sample = rng.sample(pool, 9)
            rows = [BY_POS[p] for p in sorted(sample)]
            if sum(len(r[2]) for r in rows) != 32:
                continue
            len32 += 1
            body = low_bytes(rows)
            if not on_curve_body(body):
                continue
            success += 1
            if all(p % 2 == 1 for p in sample):
                success_all_odd += 1
            x = int.from_bytes(body, "big")
            y = pow((pow(x, 3, P) + 7) % P, (P + 1) // 4, P)
            if y % 2 == 1:
                success_prefix03 += 1
        tries = (SAMPLES / success) if success else -1
        print("reject " + name + " samples=" + str(SAMPLES) +
              " len32=" + str(len32) + " success=" + str(success) +
              " expected_tries=" + str(round(tries, 1)) +
              " success_all_odd=" + str(success_all_odd) +
              " success_prefix03=" + str(success_prefix03))


def parameter_grid():
    subsets = ["sel9", "armA", "armB", "all256", "complement247",
               "sel9_plus_mirror"]
    channels = ["low_cp", "base_low", "cp_lengths", "positions_gaps",
                "tones", "equiv_class", "high_bytes"]
    extractions = ["concat_exact", "fold_xor", "fold_sum",
                   "weighted_sum", "walk_s_steps", "perm_rank",
                   "mirror_xor"]
    s_roles = ["pointer", "checkpoint", "instruction", "pad"]
    survivors = []
    total = 0
    for subset, channel, extraction, role in itertools.product(
            subsets, channels, extractions, s_roles):
        total += 1
        # Hard filters: dead families and proven facts.
        if extraction == "mirror_xor" and subset != "sel9_plus_mirror":
            continue
        if subset == "sel9_plus_mirror" and extraction not in (
                "mirror_xor", "weighted_sum", "concat_exact"):
            continue
        if extraction == "walk_s_steps" and role != "instruction":
            continue
        if role == "instruction" and extraction not in (
                "walk_s_steps", "perm_rank", "weighted_sum"):
            continue
        if extraction == "perm_rank" and channel not in (
                "positions_gaps", "base_low"):
            continue
        if role == "pad":
            continue  # tiled-s xor/add pads dead (seat 020 exact forms)
        if channel == "equiv_class" and extraction in (
                "concat_exact", "fold_xor", "fold_sum"):
            continue  # equivalence streams dead (seat 018)
        if extraction in ("fold_xor", "fold_sum") and channel in (
                "low_cp", "base_low") and subset in (
                "all256", "armA", "armB", "complement247"):
            continue  # stream folds dead (seats 005/020)
        if extraction == "concat_exact" and channel in (
                "low_cp", "base_low") and subset in (
                "all256", "armA", "armB", "complement247"):
            continue  # contiguous windows dead (seats 013/014/017)
        if extraction == "concat_exact" and subset == "sel9" and \
                channel == "low_cp":
            continue  # H body as k/d already refuted (seats 001/009)
        if channel == "tones" and extraction == "concat_exact":
            continue  # tone streams dead (seats 009/018)
        score = 0
        if subset in ("sel9", "armA", "sel9_plus_mirror"):
            score += 2  # explains all-odd s
        if subset in ("sel9", "sel9_plus_mirror"):
            score += 2  # explains H length/on-curve assembly
        if channel in ("cp_lengths", "positions_gaps", "base_low",
                       "high_bytes"):
            score += 1  # robust to tone transcription error
        if channel == "tones":
            score -= 2  # tone-grey null, tones doubtful
        if subset in ("all256", "complement247", "armA"):
            score += 1  # closer to no-useless-information
        if role in ("pointer", "checkpoint", "instruction"):
            score += 1
        survivors.append((score, subset, channel, extraction, role))
    survivors.sort(reverse=True)
    print("grid total=" + str(total) + " survivors=" + str(len(survivors)))
    for score, subset, channel, extraction, role in survivors[:15]:
        print("grid_top score=" + str(score) + " subset=" + subset +
              " channel=" + channel + " extraction=" + extraction +
              " s_role=" + role)
    return survivors


CANDIDATES = {}


def add(family, scalar):
    scalar %= N
    if scalar == 0:
        return
    if scalar not in CANDIDATES:
        CANDIDATES[scalar] = family
    GENERATED[0] += 1


GENERATED = [0]


def add_bytes(family, data):
    if not data:
        return
    add(family, int.from_bytes(data, "big"))
    add(family, int.from_bytes(data, "little"))


def add_stream_forms(family, stream):
    if len(stream) >= 32:
        add_bytes(family, stream[:32])
        add_bytes(family, stream[-32:])
    if stream:
        tiled = (stream * (32 // len(stream) + 1))[:32]
        add_bytes(family, tiled)
        add(family, int.from_bytes(stream, "big") % N)


def xor_bytes(a, b):
    n = min(len(a), len(b))
    return bytes(a[i] ^ b[i] for i in range(n))


def family_mirror():
    fam = "mirror_armB"
    for delta in (1, -1):
        for order in ("sorted", "s_order"):
            positions = SEL if order == "sorted" else S_BYTES
            rows = [BY_POS[p + delta] for p in positions
                    if 1 <= p + delta <= 256]
            stream = low_bytes(rows)
            add_stream_forms(fam, stream)
            if len(stream) >= 32:
                add_bytes(fam, xor_bytes(HEADLINE_BODY, stream[:32]))
                add_bytes(fam, bytes(
                    (HEADLINE_BODY[i] + stream[i]) % 256
                    for i in range(32)))
                add_bytes(fam, bytes(
                    (HEADLINE_BODY[i] - stream[i]) % 256
                    for i in range(32)))
            inter = bytearray()
            for i in range(16):
                inter.append(HEADLINE_BODY[i])
                if i < len(stream):
                    inter.append(stream[i])
            add_bytes(fam, bytes(inter[:32]))


def family_walk():
    fam = "walk_s_steps"
    gap_seq = []
    prev = 0
    for p in SEL:
        gap_seq.append(p - prev)
        prev = p
    step_seqs = [S_BYTES, SEL, gap_seq,
                 [(b // 2) + 1 for b in S_BYTES]]
    pools = [ROWS, ARM_A, ARM_B, COMPLEMENT]
    starts = [0, 1, SEL[0] - 1, S_BYTES[0] - 1]
    for pool in pools:
        for steps in step_seqs:
            for start in starts:
                for mode in ("first_cp", "all_cp", "position"):
                    out = bytearray()
                    idx = start % len(pool)
                    turn = 0
                    while len(out) < 32 and turn < 512:
                        row = pool[idx]
                        if mode == "first_cp":
                            out.append(row[2][0] & 0xFF)
                        elif mode == "all_cp":
                            out.extend(cp & 0xFF for cp in row[2])
                        else:
                            out.append(row[0] & 0xFF)
                        idx = (idx + steps[turn % len(steps)]) % len(pool)
                        turn += 1
                    add_bytes(fam, bytes(out[:32]))


def family_lengths():
    fam = "cp_lengths"
    subsets = [ROWS, list(reversed(ROWS)), ARM_A, ARM_B, COMPLEMENT,
               SEL_ROWS, [BY_POS[p + 1] for p in SEL]]
    for rows in subsets:
        counts = [len(r[2]) for r in rows]
        add_stream_forms(fam, bytes(counts))
        for base in (8, 9, 10):
            value = 0
            for c in counts:
                value = (value * base + c) % N
            add(fam, value)
            value = 0
            for c in reversed(counts):
                value = (value * base + c) % N
            add(fam, value)
        for msb in (True, False):
            packed = bytearray(32)
            bits = []
            for c in counts:
                for shift in (2, 1, 0):
                    bits.append((c >> shift) & 1)
            for i, bit in enumerate(bits[:256]):
                if bit:
                    if msb:
                        packed[i // 8] |= 1 << (7 - i % 8)
                    else:
                        packed[i // 8] |= 1 << (i % 8)
            add_bytes(fam, bytes(packed))


def family_gaps():
    fam = "sel9_gaps"
    gaps = []
    prev = 0
    for p in SEL:
        gaps.append(p - prev)
        prev = p
    gaps.append(256 - prev)
    diffs = [(S_BYTES[i + 1] - S_BYTES[i]) % 256 for i in range(8)]
    second = [(diffs[i + 1] - diffs[i]) % 256 for i in range(7)]
    arm_idx = [(p + 1) // 2 for p in SEL]
    arm_gaps = []
    prev = 0
    for v in arm_idx:
        arm_gaps.append(v - prev)
        prev = v
    for seq in (gaps, diffs, second, arm_idx, arm_gaps, SEL, S_BYTES):
        add_stream_forms(fam, bytes(seq))
        value = 1
        for v in seq:
            value = value * (v + 1) % N
        add(fam, value)
        add(fam, sum(v * v for v in seq))
        add(fam, sum((i + 1) * v for i, v in enumerate(seq)))


def lehmer_rank(order):
    # order: permutation of distinct sortable keys; rank in factorial
    # number system, returned mod N. O(n^2), n <= 256.
    remaining = sorted(order)
    rank = 0
    for i, key in enumerate(order):
        digit = remaining.index(key)
        rank = rank * (len(order) - i) + digit
        remaining.pop(digit)
    return rank % N


def lehmer_digits(order):
    remaining = sorted(order)
    digits = []
    for key in order:
        digit = remaining.index(key)
        digits.append(digit)
        remaining.pop(digit)
    return digits


def family_perm_rank():
    fam = "perm_rank"
    orders = []  # sel9 Lehmer rank is seat 027's lane; not repeated
    for rows in (ARM_A, ARM_B, ROWS, COMPLEMENT):
        keys = [(r[2][0], r[0]) for r in rows]
        orders.append(keys)
        orders.append(list(reversed(keys)))
        by_base = sorted(rows, key=lambda r: (r[2][0], r[0]))
        orders.append([r[0] for r in by_base])
    for order in orders:
        add(fam, lehmer_rank(order))
        add(fam, N - lehmer_rank(order))
        digits = lehmer_digits(order)
        add_stream_forms(fam, bytes(d % 256 for d in digits))


def family_weighted():
    fam = "weighted_sum"
    # arm-A/full weighted sums are seat 023's lane; complementary subsets
    subsets = [SEL_ROWS, [BY_POS[p + 1] for p in SEL], ARM_B, COMPLEMENT]
    for rows in subsets:
        values = [
            [r[2][0] for r in rows],
            [int.from_bytes(low_bytes([r]), "big") for r in rows],
            [sum(r[2]) for r in rows],
            [r[0] for r in rows],
        ]
        for vals in values:
            add(fam, sum(vals))
            add(fam, sum((i + 1) * v for i, v in enumerate(vals)))
            add(fam, sum((i + 1) * (i + 1) * v
                         for i, v in enumerate(vals)))
            add(fam, sum(v if i % 2 == 0 else -v
                         for i, v in enumerate(vals)))
            add(fam, sum(v * v for v in vals))
            acc = 0
            for v in vals:
                acc ^= v
            add(fam, acc)
        prod = 1
        for r in rows:
            prod = prod * r[2][0] % N
        add(fam, prod)


def family_high_bytes():
    fam = "high_bytes"
    # arm-A high-byte stream is seat 023's lane; complementary subsets
    subsets = [ROWS, ARM_B, SEL_ROWS, COMPLEMENT]
    for rows in subsets:
        for shift in (8, 16):
            stream = bytes((cp >> shift) & 0xFF
                           for r in rows for cp in r[2])
            add_stream_forms(fam, stream)
            if len(stream) >= 32 and rows is SEL_ROWS:
                add_bytes(fam, xor_bytes(HEADLINE_BODY, stream[:32]))


def family_text_lengths():
    fam = "text_word_lengths"
    text = oracle.SIGNED_TEXT
    words = text.replace("=", " ").split()
    lengths = [len(w) for w in words]
    add_stream_forms(fam, bytes(lengths))
    for base in (10, 16, 12):
        value = 0
        for v in lengths:
            value = (value * base + v) % N
        add(fam, value)
    headline = text.split("The kTimesG", 1)[-1]
    h_lengths = [len(w) for w in headline.split()]
    add_stream_forms(fam, bytes(h_lengths))


def family_second_stage():
    fam = "second_stage"
    pools = [ARM_A, ARM_B, COMPLEMENT, ROWS]
    for pool in pools:
        for mode in ("index_mod", "index_wrap128"):
            rows = []
            for b in S_BYTES:
                if mode == "index_mod":
                    rows.append(pool[(b - 1) % len(pool)])
                else:
                    rows.append(pool[((b - 1) % 128) % len(pool)])
            stream = low_bytes(rows)
            add_stream_forms(fam, stream)
            if len(stream) >= 32:
                add_bytes(fam, xor_bytes(HEADLINE_BODY, stream[:32]))


def main():
    started = time.time()
    controls()
    rejection_simulation()
    parameter_grid()
    family_mirror()
    family_walk()
    family_lengths()
    family_gaps()
    family_perm_rank()
    family_weighted()
    family_high_bytes()
    family_text_lengths()
    family_second_stage()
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
