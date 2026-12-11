#!/usr/bin/env python3
"""Seat 045: point-algebra k derivation (Batch 05, seat 040 ranking #5).

Proven input (seat 003): H = 031dffd7...0d080f is reproduced
byte-for-byte from the sel9 low-byte reading; H is on-curve, H is
not R and not Q. Seat 015 tested relations AMONG points: pairs
a*H+b*Q/R/G for a, b in -16..16, triples a*H+b*Q+c*R for
a, b, c in -4..4, 22 structured scalars times {H, Q, R} compared
against a target set, and 56 x_H/y_H-derived scalars as k/d.
Seat 032 ran the analogous relation algebra for mirror points M.
Neither seat ever used the x- or y-coordinate of a combo point
itself as the candidate nonce scalar k. That is the untested
direction this seat takes, with grids that strictly exceed the
015 bounds:

  F1 triple_cube:    P = a*H + b*Q + c*R, a, b, c in -8..8
                     (015 triple cube was -4..4), canonical half
                     (first nonzero coefficient positive; the
                     negated combo has the same x and negated y,
                     so both are covered). Candidates x(P) mod n
                     and y(P) mod n.
  F2 quadruple_g:    P = a*H + b*Q + c*R + d*G, a, b, c in -3..3,
                     d in +-{1,2,3,4,8,9,16,17,32,64,128,256}
                     (015 had no d*G term in any triple; its
                     small-shift tables c in -512..512 compared
                     difference points against c*base, a relation
                     test, never x(P) as k). Canonical half,
                     candidate x(P) mod n.
  F3 structured_mul: P = t*base for base in {H, Q, R} and t from
                     a structured scalar list (small ints, powers,
                     s/r/x_H/y_H-derived values and inverses,
                     artifact/date constants, Fibonacci numbers,
                     phi and golden-angle decimal truncations).
                     015 multiplied 22 such scalars into {H, Q, R}
                     only to compare the resulting point against
                     targets; here x(P) and y(P) mod n are the
                     candidate scalars. t and -t give the same x
                     and negated y, so t is canonicalised to the
                     {t, -t} pair representative.
  F4 coord_algebra:  for 24 named structured points (H, Q, R, G,
                     pairwise sums/differences, H+-Q+-R forms,
                     doubles), candidate scalars x^-1, y^-1, x+y,
                     x-y, x*y, x/y, y/x, (x+y)^-1 (mod n).

Every candidate scalar v is tested as a pair {v, -v} with one
Jacobian multiplication: x(v*G) mod n == r is identical for v and
-v (z-free k test), and the d oracle checks both v*G and -v*G
against the target pubkey. So negations are covered without a
second multiplication, and candidates are deduplicated on the
canonical representative min(v mod n, n - v mod n). Note x(P) as
a scalar is x(P) mod n by definition of scalar reduction; the
raw x in [0, p) and x mod n are the same candidate.

LAW: a hitting scalar is never printed, and neither are the
coefficients / structured scalar that produced it (they would
reveal k). Only HIT, the family name, and counts. Deterministic,
pure stdlib, exit 0 on a clean negative.
"""
import math
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "tools"))
import oracle  # noqa: E402

START = time.time()
N = oracle.N
P_FIELD = oracle.P
HEADER, R_VAL, S_VAL = oracle.decode_signature()
TARGET = oracle.TARGET_PUBKEY
S_BYTES = list(S_VAL.to_bytes(9, "big"))
SEL = sorted(S_BYTES)

H_PT = oracle.decompress(bytes.fromhex(oracle.PUZZLE["community_point_claim"]))
Q_PT = oracle.decompress(TARGET)
# Header 39 => recid 0 => R has x = r and even y.
R_PT = oracle.decompress(bytes([2]) + R_VAL.to_bytes(32, "big"))
G_PT = oracle.G

MUL_COUNT = 0
CANDIDATES = {}
FAMILY_GENERATED = {}
FAMILY_NEW = {}
SKIPPED_ZERO = 0
INFINITY_COMBOS = 0


def counted_mul(scalar, point):
    global MUL_COUNT
    MUL_COUNT += 1
    return oracle.mul_jac(scalar % N, point)


def neg(pt):
    if pt is None:
        return None
    return (pt[0], (-pt[1]) % P_FIELD)


def canonical_key(v):
    v %= N
    if v == 0:
        return 0
    return min(v, N - v)


def register(v, family):
    global SKIPPED_ZERO
    FAMILY_GENERATED[family] = FAMILY_GENERATED.get(family, 0) + 1
    key = canonical_key(v)
    if key == 0:
        SKIPPED_ZERO += 1
        return
    if key not in CANDIDATES:
        CANDIDATES[key] = family
        FAMILY_NEW[family] = FAMILY_NEW.get(family, 0) + 1


def evaluate_pair(v, r_target, target_bytes):
    """One mul tests the pair {v, -v} as k (r-match) and as d."""
    key = canonical_key(v)
    assert key != 0
    pt = counted_mul(key, G_PT)
    assert pt is not None
    k_match = (pt[0] % N) == r_target
    d_match = (oracle.compress(pt) == target_bytes or
               oracle.compress(neg(pt)) == target_bytes)
    return k_match, d_match


def multiples(pt, lo, hi):
    out = {0: None}
    cur = None
    for i in range(1, hi + 1):
        cur = oracle.add(cur, pt)
        out[i] = cur
    cur = None
    for i in range(-1, lo - 1, -1):
        cur = oracle.add(cur, neg(pt))
        out[i] = cur
    return out


def combo_point(tables, coeffs):
    pt = None
    for table, coeff in zip(tables, coeffs):
        if coeff != 0:
            pt = oracle.add(pt, table[coeff])
    return pt


def first_nonzero_positive(coeffs):
    for coeff in coeffs:
        if coeff != 0:
            return coeff > 0
    return False


# ---------------------------------------------------------------- controls
def run_controls():
    assert HEADER == 39
    assert len(S_BYTES) == 9
    assert all(b % 2 == 1 for b in S_BYTES)
    assert len(set(S_BYTES)) == 9
    assert SEL == [11, 41, 43, 91, 137, 161, 171, 177, 217]
    assert oracle.compress(H_PT).hex() == oracle.PUZZLE["community_point_claim"]
    assert oracle.compress(Q_PT) == TARGET
    assert R_PT[0] == R_VAL
    assert R_PT[1] % 2 == 0
    assert H_PT != Q_PT and H_PT != R_PT and neg(H_PT) != R_PT
    assert counted_mul(1, G_PT) == G_PT
    assert counted_mul(2, G_PT) == oracle.add(G_PT, G_PT)
    assert counted_mul(2, H_PT) == oracle.add(H_PT, H_PT)
    # Combo builder agrees with direct affine addition.
    tables = [multiples(H_PT, -2, 2), multiples(Q_PT, -2, 2),
              multiples(R_PT, -2, 2)]
    assert combo_point(tables, (1, 1, 0)) == oracle.add(H_PT, Q_PT)
    assert combo_point(tables, (1, -1, 1)) == oracle.add(
        oracle.add(H_PT, neg(Q_PT)), R_PT)
    assert combo_point(tables, (0, 0, 0)) is None
    # Canonicalisation: v and -v share a key; x(-P) == x(P).
    assert canonical_key(12345) == canonical_key(N - 12345)
    assert canonical_key(0) == 0
    assert neg(H_PT)[0] == H_PT[0]
    # Synthetic positive control for the detection logic itself:
    # scalar 7 against its own r-value and pubkey must match both
    # ways, for 7 and for -7, and scalar 1 must match neither
    # against the real puzzle targets.
    pt7 = counted_mul(7, G_PT)
    assert evaluate_pair(7, pt7[0] % N, oracle.compress(pt7)) == (True, True)
    assert evaluate_pair(N - 7, pt7[0] % N,
                         oracle.compress(pt7)) == (True, True)
    assert evaluate_pair(1, R_VAL, TARGET) == (False, False)
    print("controls_ok=True")


# ---------------------------------------------------------------- families
def family_triple_cube():
    global INFINITY_COMBOS
    tables = [multiples(H_PT, -8, 8), multiples(Q_PT, -8, 8),
              multiples(R_PT, -8, 8)]
    combos = 0
    for a in range(-8, 9):
        for b in range(-8, 9):
            for c in range(-8, 9):
                if not first_nonzero_positive((a, b, c)):
                    continue
                combos += 1
                pt = combo_point(tables, (a, b, c))
                if pt is None:
                    INFINITY_COMBOS += 1
                    continue
                register(pt[0] % N, "triple_cube_x")
                register(pt[1] % N, "triple_cube_y")
    # Canonical half of 17^3 - 1 (zero combo excluded).
    assert combos == (17 ** 3 - 1) // 2
    print("triple_cube_combos=%d" % combos)


def family_quadruple_g():
    global INFINITY_COMBOS
    d_values = []
    for d in (1, 2, 3, 4, 8, 9, 16, 17, 32, 64, 128, 256):
        d_values.append(d)
        d_values.append(-d)
    tables = [multiples(H_PT, -3, 3), multiples(Q_PT, -3, 3),
              multiples(R_PT, -3, 3), multiples(G_PT, -256, 256)]
    combos = 0
    for a in range(-3, 4):
        for b in range(-3, 4):
            for c in range(-3, 4):
                for d in d_values:
                    if not first_nonzero_positive((a, b, c, d)):
                        continue
                    combos += 1
                    pt = combo_point(tables, (a, b, c, d))
                    if pt is None:
                        INFINITY_COMBOS += 1
                        continue
                    register(pt[0] % N, "quadruple_g_x")
    # d is never 0, so no combo is self-negating: exactly half of
    # 7^3 * 24 combos are canonical.
    assert combos == (7 ** 3 * 24) // 2
    print("quadruple_g_combos=%d" % combos)


def structured_scalars():
    x_h, y_h = H_PT
    x_q, y_q = Q_PT
    y_r = R_PT[1]
    inv = oracle.inv
    raw = []
    # Small integers.
    raw.extend(range(2, 25))
    # Powers of two beyond the small range, up to 2^255.
    for e in (5, 6, 7, 8, 9, 16, 17, 32, 64, 128, 255):
        raw.append(2 ** e)
    # Powers of artifact-flavoured bases.
    for base, top in ((3, 8), (5, 4), (9, 4), (17, 4), (256, 4)):
        for e in range(1, top + 1):
            raw.append(base ** e)
    # s / r / coordinate-derived values, ratios and inverses.
    sel_sum = sum(SEL)
    sel_prod = 1
    for pos in SEL:
        sel_prod *= pos
    raw.extend([
        S_VAL, R_VAL, inv(S_VAL, N), inv(R_VAL, N),
        S_VAL * inv(R_VAL, N) % N, R_VAL * inv(S_VAL, N) % N,
        S_VAL * S_VAL % N, R_VAL * R_VAL % N,
        (R_VAL + S_VAL) % N, (R_VAL - S_VAL) % N,
        x_h % N, y_h % N, inv(x_h % N, N), inv(y_h % N, N),
        x_q % N, y_q % N, y_r % N, inv(y_r % N, N),
        S_VAL * (x_h % N) % N, R_VAL * (x_h % N) % N,
        S_VAL * inv(x_h % N, N) % N, R_VAL * inv(x_h % N, N) % N,
        (x_h + y_h) % N, (x_h - y_h) % N, (x_h % N) * (y_h % N) % N,
        sel_sum, sel_prod, math.factorial(9), math.factorial(17),
    ])
    # Artifact / date constants.
    raw.extend([
        9, 17, 32, 128, 256, 512, 1024, 2048, 800000, 2026, 605,
        20260605, 202606052026, 39, 257, 65535,
        20260605 ** 2, 800000 ** 2, 17 * 256, 9 * 256, 2048 ** 2,
    ])
    # Fibonacci numbers F_2 .. F_31 (phi-spiral reading).
    fibs = []
    fa, fb = 1, 1
    for _i in range(30):
        fibs.append(fb)
        fa, fb = fb, fa + fb
    assert 55 in fibs and fibs[-1] == 1346269
    raw.extend(fibs)
    # Decimal truncations of phi: floor(phi * 10^18) digits, then
    # floor(phi * 10^k) for k = 1..18 by integer division.
    phi_scaled = 1618033988749894848
    assert phi_scaled // 10 ** 17 == 16
    for k in range(1, 19):
        raw.append(phi_scaled // 10 ** (18 - k))
    # Decimal truncations of the golden angle 137.5077640500378...
    ga_scaled = 1375077640500378
    for k in range(0, 10):
        raw.append(ga_scaled // 10 ** (13 - k) if k <= 13 else ga_scaled)
    # Canonicalise to {t, -t} representatives and deduplicate.
    seen = {}
    for t in raw:
        key = canonical_key(t)
        if key != 0 and key not in seen:
            seen[key] = True
    print("structured_scalars_raw=%d structured_scalars_unique=%d"
          % (len(raw), len(seen)))
    return sorted(seen.keys())


def family_structured_mul():
    global INFINITY_COMBOS
    scalars = structured_scalars()
    for base_pt in (H_PT, Q_PT, R_PT):
        for t in scalars:
            pt = counted_mul(t, base_pt)
            if pt is None:
                INFINITY_COMBOS += 1
                continue
            register(pt[0] % N, "structured_mul_x")
            register(pt[1] % N, "structured_mul_y")


def family_coord_algebra():
    global INFINITY_COMBOS
    tables = [multiples(H_PT, -2, 2), multiples(Q_PT, -2, 2),
              multiples(R_PT, -2, 2), multiples(G_PT, -2, 2)]
    named = [
        (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1),
        (1, 1, 0, 0), (1, -1, 0, 0), (-1, 1, 0, 0),
        (1, 0, 1, 0), (1, 0, -1, 0), (-1, 0, 1, 0),
        (0, 1, 1, 0), (0, 1, -1, 0), (0, -1, 1, 0),
        (1, 1, 1, 0), (1, 1, -1, 0), (1, -1, 1, 0), (-1, 1, 1, 0),
        (2, 0, 0, 0), (0, 2, 0, 0), (0, 0, 2, 0), (0, 0, 0, 2),
        (1, 1, 0, 1), (1, 0, 1, 1), (0, 1, 1, 1),
    ]
    assert len(named) == 24
    for coeffs in named:
        pt = combo_point(tables, coeffs)
        if pt is None:
            INFINITY_COMBOS += 1
            continue
        x = pt[0] % N
        y = pt[1] % N

        def safe_inv(v):
            # 0 registers as a skipped zero candidate, never a crash.
            if v % N == 0:
                return 0
            return oracle.inv(v, N)

        variants = [
            safe_inv(x), safe_inv(y),
            (x + y) % N, (x - y) % N, x * y % N,
            x * safe_inv(y) % N, y * safe_inv(x) % N,
            safe_inv((x + y) % N),
        ]
        for v in variants:
            register(v, "coord_algebra")


def main():
    run_controls()
    family_triple_cube()
    family_quadruple_g()
    family_structured_mul()
    family_coord_algebra()

    generated = 0
    for family in sorted(FAMILY_GENERATED.keys()):
        generated += FAMILY_GENERATED[family]
        print("family=%s generated=%d new_unique=%d"
              % (family, FAMILY_GENERATED[family],
                 FAMILY_NEW.get(family, 0)))
    print("generated=%d unique=%d skipped_zero=%d infinity_combos=%d"
          % (generated, len(CANDIDATES), SKIPPED_ZERO, INFINITY_COMBOS))

    hits_k = 0
    hits_d = 0
    hits = 0
    for key in sorted(CANDIDATES.keys()):
        k_match, d_match = evaluate_pair(key, R_VAL, TARGET)
        if k_match:
            hits_k += 1
        if d_match:
            hits_d += 1
        if k_match or d_match:
            hits += 1
            print("HIT family=%s hits=%d" % (CANDIDATES[key], hits))
    print("mul_count=%d" % MUL_COUNT)
    print("hits_k=%d hits_d=%d hits=%d" % (hits_k, hits_d, hits))
    print("elapsed_s=%.2f" % (time.time() - START))
    if hits == 0:
        print("result=negative")
    else:
        print("result=HIT")
    return 0


if __name__ == "__main__":
    sys.exit(main())
