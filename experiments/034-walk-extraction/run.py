#!/usr/bin/env python3
"""Seat 034 (Batch 04): variable-step walk extraction, exhaustive starts.

Hypothesis: the scalar (k most plausibly, per seats 001+010: author
fixed image-encoded k plus tiny s and solved for d; d secondarily)
is read by a stepping-stone walk through the emoji spiral: start
somewhere, repeatedly advance by a cycling variable step sequence
derived from the proven s-selection (seat 003), collect one byte
stream per visited emoji until 32 bytes, read big- or little-endian.
Seat 030 tested this shape at only 4 author-plausible starts with 4
step sequences; seat 026 tested constant strides. This seat is the
exhaustive-start completion ranked #4 in seat 030's Batch 04 list.

Cross product (nominal): all 256 starts x 7 named step sequences
(s bytes, sorted s, cyclic gaps, arm indices, tone counts + 1,
modifier counts + 1, codepoint lengths) x 4 pools (full, arm A,
arm B, complement of sel9) x 3 collect modes (first-codepoint low
byte, all-codepoint low bytes, original position byte) x 2 byte
orders = 43,008. Two exact collapses are applied before generation,
not after: (a) a start is an original position 1..256 projected to
the first pool element at or after it (wrapping), so distinct
(pool, start) pairs number 256 + 128 + 128 + 247 = 759, and every
pool element is itself a start; (b) modifier count + 1 equals
codepoint length by definition (modifier count = len(cps) - 1), so
those two named sequences are one sequence. Generated candidates
therefore number 759 x 6 x 3 x 2 = 27,324 before scalar dedupe;
unique scalars (printed by CI) are at most that, deduplicated in a
set before any multiplication.

Multiplication budget: every check is a fixed-base scalar times G,
so candidates are evaluated with a byte comb instead of a fresh
double-and-add per candidate: tables[j][b] = b * 256^j * G (affine,
built with the oracle's own affine add; 32 base mul_jac calls plus
8,160 affine adds, once), then at most 32 Jacobian/affine mixed
adds per candidate and no final inversion (the k test x mod n == r
and the d test x == target_x are both checked as X == c * Z^2 mod p
in Jacobian coordinates; any x-match is confirmed with oracle
mul_jac / is_hit before counting). That is roughly an order of
magnitude fewer group operations than 27k Jacobian double-and-adds,
keeping this leg well inside the seat time budget. Comb correctness
is control-asserted against oracle.mul_jac on fixed scalars
including edge cases, and the mixed-add H == 0 edge (equal or
inverse points) falls back to the oracle affine add, so a formula
error fails CI loudly instead of producing a false negative.

A hit prints HIT and aggregate counts only: never the scalar, never
the pool/start/step/collect metadata that would reconstruct it.
Recovery is a private re-run by the owner. Exit 0 on a clean
negative. Deterministic, pure stdlib, no network. Results are
conditional on seat 002's transcription (tones included).
"""
import bisect
import csv
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "tools"))
import oracle  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(HERE, "..", "002-emoji-transcription",
                        "transcription.csv")
P = oracle.P
N = oracle.N
HEADER, R_REAL, S_REAL = oracle.decode_signature()
S_BYTES = list(S_REAL.to_bytes(9, "big"))
SEL = sorted(S_BYTES)
HEADLINE_BODY = bytes.fromhex(
    "1dffd7ff0d400f0afcc3fdcefc0d400"
    "f0da10f3a390f77ff0d400f68fe0d080f")
# Proven upper bound on unique scalars: 759 distinct (pool, start)
# pairs x 6 distinct step sequences x 3 collect modes x 2 orders.
UNIQUE_CAP = 759 * 6 * 3 * 2
TONE_LO = 0x1F3FB
TONE_HI = 0x1F3FF


def load_rows():
    with open(CSV_PATH, newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    rows.sort(key=lambda row: int(row["index"]))
    assert len(rows) == 256, "expected 256 transcription rows"
    parsed = []
    for pos, row in enumerate(rows, start=1):
        assert int(row["index"]) == pos, "indices must be contiguous 1..256"
        arm = row["arm"].strip()
        assert arm == ("A" if pos % 2 == 1 else "B"), "arm parity broken"
        cps = [int(tok, 16) for tok in row["codepoints_hex"].split()]
        assert cps, "row without codepoints"
        parsed.append((pos, arm, cps))
    assert sum(1 for item in parsed if item[1] == "A") == 128
    assert sum(1 for item in parsed if item[1] == "B") == 128
    return parsed


def step_sequences(by_pos):
    """Named step sequences, each length 9, cycled during the walk.

    All are derived from the proven s-selection: s bytes in published
    order, sorted s, cyclic gaps between sorted selected positions
    (including the wrap gap, so they sum to 256), arm-A indices of
    the selected positions in s order ((pos + 1) // 2, exact because
    every selected position is odd), skin-tone codepoint counts of
    the selected rows in s order plus 1 (a zero step would stall the
    walk), modifier (non-base codepoint) counts plus 1, and raw
    codepoint lengths. The last two are identical by definition and
    are deduplicated by the caller.
    """
    sel_rows_s_order = [by_pos[pos] for pos in S_BYTES]
    gaps = []
    for i, pos in enumerate(SEL):
        nxt = SEL[(i + 1) % len(SEL)]
        if i == len(SEL) - 1:
            nxt += 256
        gaps.append(nxt - pos)
    named = [
        ("s_bytes", list(S_BYTES)),
        ("sorted_s", list(SEL)),
        ("cyclic_gaps", gaps),
        ("arm_indices", [(pos + 1) // 2 for pos in S_BYTES]),
        ("tone_counts_plus1",
         [1 + sum(1 for cp in row[2] if TONE_LO <= cp <= TONE_HI)
          for row in sel_rows_s_order]),
        ("modifier_counts_plus1",
         [1 + (len(row[2]) - 1) for row in sel_rows_s_order]),
        ("cp_lengths", [len(row[2]) for row in sel_rows_s_order]),
    ]
    for _name, seq in named:
        assert len(seq) == 9
        assert all(step >= 1 for step in seq)
    assert sum(gaps) == 256
    return named


def walk_bytes(pool, start_idx, steps, mode):
    """Collect 32 bytes walking pool from start_idx, collect-then-step."""
    out = bytearray()
    idx = start_idx
    turn = 0
    size = len(pool)
    while len(out) < 32:
        pos, _arm, cps = pool[idx]
        if mode == "first_cp":
            out.append(cps[0] & 0xFF)
        elif mode == "all_cp":
            for cp in cps:
                out.append(cp & 0xFF)
        else:
            out.append(pos & 0xFF)
        idx = (idx + steps[turn % len(steps)]) % size
        turn += 1
    return bytes(out[:32])


def mixed_add(jac, affine):
    """Jacobian point plus affine point; None is the identity.

    Standard add-2007-bl formulas. The H == 0 edge (affine point
    equal to or inverse of the Jacobian point) falls back to the
    oracle affine add so every case is exact.
    """
    if jac is None:
        return (affine[0], affine[1], 1)
    x1, y1, z1 = jac
    x2, y2 = affine
    z1z1 = z1 * z1 % P
    u2 = x2 * z1z1 % P
    s2 = y2 * z1 % P * z1z1 % P
    h = (u2 - x1) % P
    if h == 0:
        zi = oracle.inv(z1, P)
        zi2 = zi * zi % P
        base = (x1 * zi2 % P, y1 * zi2 % P * zi % P)
        total = oracle.add(base, affine)
        if total is None:
            return None
        return (total[0], total[1], 1)
    hh = h * h % P
    i_val = 4 * hh % P
    j_val = h * i_val % P
    r_val = 2 * (s2 - y1) % P
    v_val = x1 * i_val % P
    x3 = (r_val * r_val - j_val - 2 * v_val) % P
    y3 = (r_val * (v_val - x3) - 2 * y1 * j_val) % P
    z3 = 2 * z1 * h % P
    return (x3, y3, z3)


def build_tables():
    """tables[j][b] = b * 256^j * G as affine points, b in 0..255."""
    tables = []
    for j in range(32):
        base = oracle.mul_jac(1 << (8 * j))
        column = [None]
        for _b in range(1, 256):
            column.append(oracle.add(column[-1], base))
        tables.append(column)
    return tables


def comb_point(tables, scalar):
    """scalar * G in Jacobian coordinates via the byte comb."""
    result = None
    value = scalar
    for j in range(32):
        byte = value & 0xFF
        if byte:
            result = mixed_add(result, tables[j][byte])
        value >>= 8
    return result


def jac_to_affine(jac):
    if jac is None:
        return None
    x_val, y_val, z_val = jac
    zi = oracle.inv(z_val, P)
    zi2 = zi * zi % P
    return (x_val * zi2 % P, y_val * zi2 % P * zi % P)


def run_controls(tables):
    # Proven signature facts (ANALYSIS.md, seats 001/003/020).
    assert HEADER == 39
    assert S_BYTES == [0x5B, 0x89, 0x0B, 0x29, 0x2B,
                       0xA1, 0xAB, 0xD9, 0xB1]
    assert all(byte % 2 == 1 for byte in S_BYTES)
    assert len(set(S_BYTES)) == 9
    # Comb agrees with the oracle Jacobian mul, edges included.
    probes = [1, 2, 3, 255, 256, 65535, (1 << 128) + 12345,
              N - 1, R_REAL, S_REAL]
    for probe in probes:
        assert jac_to_affine(comb_point(tables, probe)) == \
            oracle.mul_jac(probe), "comb disagrees with mul_jac"
    assert jac_to_affine(comb_point(tables, 1)) == oracle.G
    # Mixed-add H == 0 edges: doubling and inverse.
    g_jac = (oracle.G[0], oracle.G[1], 1)
    assert jac_to_affine(mixed_add(g_jac, oracle.G)) == oracle.mul_jac(2)
    assert mixed_add(g_jac, (oracle.G[0], P - oracle.G[1])) is None
    print("control_ok=True probes=%d" % len(probes))


def main():
    started = time.time()
    rows = load_rows()
    by_pos = dict((row[0], row) for row in rows)

    # Seat 003 headline, re-derived: sel9 ascending low bytes are the
    # 32-byte inside-out body, and 03 || body is on-curve.
    body = bytes(cp & 0xFF for pos in SEL for cp in by_pos[pos][2])
    assert body == HEADLINE_BODY, "sel9 body does not reproduce seat 003"
    oracle.decompress(bytes([3]) + body)
    print("headline_body_match=True")

    named = step_sequences(by_pos)
    distinct_seqs = []
    seen_seqs = set()
    for name, seq in named:
        key = tuple(seq)
        if key in seen_seqs:
            print("step_seq_duplicate name=%s steps=%s" % (name, seq))
            continue
        seen_seqs.add(key)
        distinct_seqs.append((name, seq))
        print("step_seq name=%s steps=%s" % (name, seq))

    pools = [
        ("full", rows),
        ("armA", [row for row in rows if row[1] == "A"]),
        ("armB", [row for row in rows if row[1] == "B"]),
        ("complement", [row for row in rows if row[0] not in set(SEL)]),
    ]
    modes = ["first_cp", "all_cp", "position"]

    # Generate and dedupe scalars before any multiplication.
    scalars = set()
    generated = 0
    skipped_zero = 0
    gen_by_pool = dict((name, 0) for name, _pool in pools)
    gen_by_seq = dict((name, 0) for name, _seq in distinct_seqs)
    gen_by_mode = dict((mode, 0) for mode in modes)
    new_by_pool = dict((name, 0) for name, _pool in pools)
    new_by_seq = dict((name, 0) for name, _seq in distinct_seqs)
    new_by_mode = dict((mode, 0) for mode in modes)
    for pool_name, pool in pools:
        positions = [row[0] for row in pool]
        # All 256 starts, projected to the first pool element at or
        # after the start position (wrapping); duplicates collapsed.
        start_indices = []
        seen_starts = set()
        for start_pos in range(1, 257):
            idx = bisect.bisect_left(positions, start_pos)
            if idx == len(pool):
                idx = 0
            if idx not in seen_starts:
                seen_starts.add(idx)
                start_indices.append(idx)
        print("pool name=%s size=%d distinct_starts=%d"
              % (pool_name, len(pool), len(start_indices)))
        for seq_name, steps in distinct_seqs:
            for start_idx in start_indices:
                for mode in modes:
                    data = walk_bytes(pool, start_idx, steps, mode)
                    for order in ("big", "little"):
                        generated += 1
                        gen_by_pool[pool_name] += 1
                        gen_by_seq[seq_name] += 1
                        gen_by_mode[mode] += 1
                        scalar = int.from_bytes(data, order) % N
                        if scalar == 0:
                            skipped_zero += 1
                            continue
                        if scalar not in scalars:
                            scalars.add(scalar)
                            new_by_pool[pool_name] += 1
                            new_by_seq[seq_name] += 1
                            new_by_mode[mode] += 1
    unique = len(scalars)
    print("generated=%d unique=%d duplicates=%d skipped_zero=%d"
          % (generated, unique, generated - unique - skipped_zero,
             skipped_zero))
    for label, gen_map, new_map in (
            ("pool", gen_by_pool, new_by_pool),
            ("step_seq", gen_by_seq, new_by_seq),
            ("collect", gen_by_mode, new_by_mode)):
        for key in sorted(gen_map):
            print("aggregate %s=%s generated=%d new_unique_first_seen=%d"
                  % (label, key, gen_map[key], new_map[key]))
    assert unique <= UNIQUE_CAP, "unique count above proven cap"

    tables = build_tables()
    run_controls(tables)

    target_x = int.from_bytes(oracle.TARGET_PUBKEY[1:], "big")
    hits_k = 0
    hits_d = 0
    checked = 0
    for scalar in scalars:
        checked += 1
        jac = comb_point(tables, scalar)
        assert jac is not None
        x_val, _y_val, z_val = jac
        z2 = z_val * z_val % P
        k_x_match = x_val == R_REAL * z2 % P or (
            R_REAL + N < P and x_val == (R_REAL + N) * z2 % P)
        d_x_match = x_val == target_x * z2 % P
        if k_x_match or d_x_match:
            # Rare branch: confirm with the oracle before counting.
            point = oracle.mul_jac(scalar)
            if k_x_match and point[0] % N == R_REAL:
                hits_k += 1
            if d_x_match and oracle.compress(point) == \
                    oracle.TARGET_PUBKEY and oracle.is_hit(scalar):
                hits_d += 1
    hits = hits_k + hits_d
    if hits:
        print("HIT")
    print("checked=%d hits_k=%d hits_d=%d hits=%d elapsed_s=%.2f"
          % (checked, hits_k, hits_d, hits, time.time() - started))
    return 0


if __name__ == "__main__":
    sys.exit(main())
