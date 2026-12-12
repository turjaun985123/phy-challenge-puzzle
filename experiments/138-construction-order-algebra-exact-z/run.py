#!/usr/bin/env python3
"""Seat 138 (Batch 14): construction-order algebra, exact z.

Seat 130 ranked this lane eighth: structured k/d relation
families implied by the s equation with z known -- small-ratio
and affine k-d relations beyond c, bounded and pre-registered.
Seat 116 recovered the exact signed text (joins=1222 trail=0,
recid 0), seat 124 certified its uniqueness inside its axes,
and seat 122 spent exact z on derived cross-role values,
z-affine transforms of 1,122 bases, pair/triple residuals and
small-ratio c = p/q for p, q in 1..32.  None of those grids is
re-run here, and pure-ratio c is excluded by construction:
every affine/linear family below has a NONZERO intercept, so
no generated pair is a small-ratio c pair in disguise.

Idea.  With (r, s, z) all known, the signature equation
s*k = z + r*d (mod n) plus one extra structured relation
between k and d determines the pair (k, d) exactly: linear
relations give a 2x2 linear system, quadratic/inverse/product
relations give a quadratic in one variable.  Each solved pair
is oracle-checked as k (k*G == R) and as d (d*G == Q), with
x-only matches reported as negated roles.  Any (k, d) pair
trivially satisfies SOME affine relation, so the test is
entirely in the pre-registered smallness/structure bounds:
small coprime coefficients, intercepts from a named structured
set, known-scalar coefficients, small quadratic coefficients.

Structured intercept set T (23 slots): 0, +/-1, +/-2, +/-3,
+/-9 (s-byte count), 17 (separator), 23 (zero bytes), 32,
39 (header), 128 (arm size), 256 (emoji count), 2022, 2026
(headline years), +/-s, +/-r, +/-z.  Affine/linear families
use the 22 nonzero slots only.

Families (equations exact by construction):
  linear_small_coeff  alpha*k + beta*d = gamma, |alpha| <= 12,
                      1 <= beta <= 12, gcd(|alpha|, beta) = 1,
                      alpha != 0, gamma in T nonzero: 182
                      coefficient pairs x 22 = 4,004.
  affine_d_of_k       d = (p/q)*k + t, p in +/-1..12,
                      q in 1..8, gcd(|p|, q) = 1, t in T
                      nonzero: 126 slopes x 22 = 2,772.
  affine_k_of_d       k = (p/q)*d + t, p in +/-1..8,
                      q in 1..8, gcd(|p|, q) = 1, t in T
                      nonzero: 86 slopes x 22 = 1,892.
  linear_known_coeff  alpha*k + beta*d = gamma with alpha,
                      beta in {1, -1, s, -s, r, -r, z, -z},
                      gamma in T nonzero, minus the two
                      tautology triples proportional to the
                      signature equation itself
                      (s, -r, z) and (-s, r, -z):
                      8 x 8 x 22 - 2 = 1,406.
  quadratic_d_of_k    d = a*k^2 + b*k + t, a in +/-1..4,
                      b in -4..4, t in -2..2: 360.
  quadratic_k_of_d    k = a*d^2 + b*d + t, same bounds: 360.
  inverse_d_of_k      d = a/k + t, a in +/-1..16,
                      t in T nonzero: 704.
  inverse_k_of_d      k = a/d + t, same bounds: 704.
  product_structured  k*d = t, t in T nonzero: 22.
  quadform_structured d^2-k^2, d^2+k^2, (d-k)^2, (d+k)^2
                      each = t, t in T nonzero: 88.
Total equations 12,312.  Linear equations yield at most one
candidate pair each; quadratic equations at most two roots,
so generated candidate pairs <= 10,074 + 4,476 = 14,550
before dedup by k (d is then fixed by the signature
equation).  Root counts depend on Legendre symbols and are
printed, never guessed; every root is asserted to satisfy
both the signature equation and its defining relation, and
every non-root discriminant is asserted a quadratic
non-residue, so no root can be silently dropped.

Excluded by design: slope-0 relations (d or k equal to a
structured constant -- seats 001/122 territory), intercept-0
relations (pure ratio c -- retired, seat 122 grid), the
signature equation itself as a "relation", cubic and higher
relations (no closed form used here), xor/bitwise relations
(not algebraic), and every seat-122 base/derived/pair grid.

A HIT prints family + role only, never a scalar value, never
a WIF.  Deterministic, pure stdlib, exit 0.  No local
execution was performed while writing this seat (CI-only
law); equation counts exact by construction.
"""
import math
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

# --- exact signed text, seat 116 joins=1222 trail=0 ---
BASE = oracle.SIGNED_TEXT
assert BASE.count("would allow online ") == 1
_i = BASE.index("would allow online ")
P0 = BASE[:_i + len("would allow online")]
_rest = BASE[_i + len("would allow online "):]
assert _rest.count("minimal structure. ") == 1
_j = _rest.index("minimal structure. ")
P1 = _rest[:_j + len("minimal structure.")]
_rest2 = _rest[_j + len("minimal structure. "):]
SEP = "=" * 17
assert _rest2.startswith(SEP + " ")
_rest3 = _rest2[len(SEP) + 1:]
assert _rest3.count("since 2022 ") == 1
_k = _rest3.index("since 2022 ")
HEAD = _rest3[:_k + len("since 2022")]
TAIL = _rest3[_k + len("since 2022 "):]
EXACT_TEXT = P0 + "\n" + P1 + "\n\n" + SEP + "\n\n" + HEAD + "\n\n" + TAIL
assert " ".join(EXACT_TEXT.split()) == BASE
assert EXACT_TEXT.count("\n\n") == 3
assert EXACT_TEXT.count("\n") == 7
assert not EXACT_TEXT.endswith("\n")

Z = oracle.message_z(EXACT_TEXT) % N
R_INV = oracle.inv(R_REAL, N)
S_INV = oracle.inv(S_REAL, N)

# Structured intercept slots; see docstring for the naming of
# each value.  Distinctness of the z slots against s/r is not
# asserted (it is not needed: dedup by k absorbs any collision
# and equation counts count parameter slots).
T_VALUES = [0, 1, -1, 2, -2, 3, -3, 9, -9, 17, 23, 32, 39,
            128, 256, 2022, 2026,
            S_REAL, -S_REAL, R_REAL, -R_REAL, Z, -Z]
T_NONZERO = [t % N for t in T_VALUES if t % N != 0]
KNOWN_COEFFS = [1, -1, S_REAL, -S_REAL, R_REAL, -R_REAL, Z, -Z]

R_POINT = None
Q_POINT = None


def anchors():
    global R_POINT, Q_POINT
    assert HEADER == 39
    assert bytes(S_BYTES).hex() == "5b890b292ba1abd9b1"
    assert all(byte % 2 == 1 for byte in S_BYTES)
    assert S_REAL.bit_length() == 71
    assert Z != 0
    assert len(T_VALUES) == 23
    assert len(T_NONZERO) == 22
    assert len(KNOWN_COEFFS) == 8
    R_POINT = oracle.decompress(bytes([2]) + R_REAL.to_bytes(32, "big"))
    assert R_POINT[0] == R_REAL and R_POINT[1] % 2 == 0
    Q_POINT = oracle.decompress(oracle.TARGET_PUBKEY)
    assert oracle.compress(Q_POINT) == oracle.TARGET_PUBKEY
    # Exact-z anchors (116/124): recovery plus the identity
    # s*R - z*G = r*Q, which is what makes an exact k hit and
    # an exact d hit equivalent for pairs on the signature
    # equation.  Both points are still checked per pair,
    # because a NEGATED k or d is not implied by the other.
    assert oracle.recover_pubkey(EXACT_TEXT) == oracle.TARGET_PUBKEY
    lhs = oracle.add(oracle.mul_jac(S_REAL, R_POINT),
                     oracle.mul_jac(N - Z))
    rhs = oracle.mul_jac(R_REAL, Q_POINT)
    assert lhs == rhs
    # Excluded boundary values (seat 122): c = s/r forces
    # z = 0, k = z/s forces d = 0, d = -z/r forces k = 0.
    c_boundary = S_REAL * R_INV % N
    k_boundary = Z * S_INV % N
    d_boundary = (-Z) * R_INV % N
    assert (S_REAL - R_REAL * c_boundary) % N == 0
    assert (S_REAL * k_boundary - Z) % N == 0
    assert (Z + R_REAL * d_boundary) % N == 0
    assert len(set([c_boundary, k_boundary, d_boundary])) == 3
    print("anchor_ok=True z_recovery_ok=True identity_ok=True "
          "s_bitlen=%d r_bitlen=%d z_bitlen=%d t_slots=%d "
          "t_nonzero=%d"
          % (S_REAL.bit_length(), R_REAL.bit_length(),
             Z.bit_length(), len(T_VALUES), len(T_NONZERO)))


def d_from_k(v):
    return (S_REAL * v - Z) * R_INV % N


def k_from_d(v):
    return (Z + R_REAL * v) * S_INV % N


# --- modular square root (Tonelli-Shanks, N prime) ---

NONSQUARE = None


def mod_sqrt(a):
    global NONSQUARE
    a %= N
    if a == 0:
        return 0
    legendre = pow(a, (N - 1) // 2, N)
    if legendre != 1:
        # Euler criterion: a genuine non-residue, so the
        # quadratic really has no root; anything else would
        # mean the arithmetic above is broken.
        assert legendre == N - 1
        return None
    q = N - 1
    ss = 0
    while q % 2 == 0:
        q //= 2
        ss += 1
    if ss == 1:
        root = pow(a, (N + 1) // 4, N)
        assert root * root % N == a
        return root
    if NONSQUARE is None:
        cand = 2
        while pow(cand, (N - 1) // 2, N) != N - 1:
            cand += 1
        NONSQUARE = cand
    c = pow(NONSQUARE, q, N)
    x = pow(a, (q + 1) // 2, N)
    t = pow(a, q, N)
    m = ss
    while t != 1:
        i = 1
        t2 = t * t % N
        while t2 != 1:
            t2 = t2 * t2 % N
            i += 1
            assert i < m
        b = pow(c, 1 << (m - i - 1), N)
        x = x * b % N
        c = b * b % N
        t = t * c % N
        m = i
    assert x * x % N == a
    return x


def quad_roots(a_coeff, b_coeff, c_coeff):
    """Roots of a*x^2 + b*x + c = 0 mod N.

    The degenerate a = 0 case (only conceivable for a
    quadform coefficient such as s^2 - r^2) falls back to the
    linear root instead of asserting an unproven inequality."""
    a_coeff %= N
    b_coeff %= N
    c_coeff %= N
    if a_coeff == 0:
        if b_coeff == 0:
            return []
        return [(-c_coeff) * oracle.inv(b_coeff, N) % N]
    disc = (b_coeff * b_coeff - 4 * a_coeff * c_coeff) % N
    root_disc = mod_sqrt(disc)
    if root_disc is None:
        return []
    denom_inv = oracle.inv(2 * a_coeff % N, N)
    if root_disc == 0:
        return [(-b_coeff) * denom_inv % N]
    return [(-b_coeff + root_disc) * denom_inv % N,
            (-b_coeff - root_disc) * denom_inv % N]


# --- fixed-base window multiplication, Jacobian compares ---

WINDOW = 5
NWINDOWS = 52
TABLE_G = []


def build_table(point):
    table = []
    base = (point[0], point[1], 1)
    for _w in range(NWINDOWS):
        row = [None] * (1 << WINDOW)
        cur = None
        for d in range(1, 1 << WINDOW):
            cur = oracle._jac_add(cur, base)
            row[d] = cur
        table.append(row)
        for _i2 in range(WINDOW):
            base = oracle._jac_double(base)
    return table


def window_mul(table, t):
    t %= N
    result = None
    mask = (1 << WINDOW) - 1
    for w in range(NWINDOWS):
        d = (t >> (WINDOW * w)) & mask
        if d:
            result = oracle._jac_add(result, table[w][d])
    return result


def jac_eq_affine(jac, affine):
    if jac is None:
        return False
    x, y, z = jac
    z2 = z * z % P
    return (x % P == affine[0] * z2 % P
            and y % P == affine[1] * z2 % P * z % P)


def jac_x_eq(jac, affine_x):
    if jac is None:
        return False
    x, _y, z = jac
    return x % P == affine_x * (z * z % P) % P


def kats():
    # Window multiplier against the oracle reference.
    for scalar in (1, 2, 12345, N - 1):
        jac = window_mul(TABLE_G, scalar)
        assert jac_eq_affine(jac, oracle.mul_jac(scalar, oracle.G))
    assert jac_eq_affine(window_mul(TABLE_G, 1), oracle.G)
    assert not jac_eq_affine(window_mul(TABLE_G, 2), oracle.G)
    # Square roots of known squares, including 0 and values
    # whose roots exercise the Tonelli-Shanks loop.
    for v in (0, 1, 2, 12345, 987654321, N - 1, S_REAL, Z):
        root = mod_sqrt(v * v % N)
        assert root is not None
        assert root * root % N == v * v % N
    # Quadratic solver: (x - 7)(x + 11) = x^2 + 4x - 77 has
    # roots 7 and N - 11; a double root collapses to one.
    roots = quad_roots(1, 4, -77)
    assert sorted(roots) == sorted([7, N - 11])
    assert quad_roots(1, -14, 49) == [7]
    # Linear relation solver round-trip on a synthetic pair
    # placed on the signature equation: alpha*k + beta*d with
    # alpha = 3, beta = -5 must return the same pair.
    k0 = 1234567
    d0 = d_from_k(k0)
    assert k_from_d(d0) == k0
    gamma0 = (3 * k0 - 5 * d0) % N
    pair = solve_linear(3, -5, gamma0)
    assert pair == (k0, d0)
    # The signature equation as its own relation is singular.
    assert solve_linear(S_REAL, -R_REAL, Z) is None
    print("kat_ok=True window_kat_ok=True sqrt_kat_ok=True "
          "solver_kat_ok=True")


# --- candidate accounting and oracle check ---

# family -> [equations, generated, unique, singular, invalid, hits]
STATS = {}
SEEN_K = set()
HITS = 0
EC_MULS = 0


def stat(family):
    if family not in STATS:
        STATS[family] = [0, 0, 0, 0, 0, 0]
    return STATS[family]


def check_pair(family, k_val, d_val):
    """Oracle-check one solved pair; never prints a scalar."""
    global HITS, EC_MULS
    row = stat(family)
    row[1] += 1
    k_val %= N
    d_val %= N
    assert (S_REAL * k_val - Z - R_REAL * d_val) % N == 0
    if k_val == 0 or d_val == 0:
        row[4] += 1
        return
    if k_val in SEEN_K:
        return
    SEEN_K.add(k_val)
    row[2] += 1
    EC_MULS += 2
    pt_k = window_mul(TABLE_G, k_val)
    if jac_eq_affine(pt_k, R_POINT):
        row[5] += 1
        HITS += 1
        print("HIT family=%s role=k" % family)
    elif jac_x_eq(pt_k, R_POINT[0]):
        row[5] += 1
        HITS += 1
        print("HIT family=%s role=k_negated" % family)
    pt_d = window_mul(TABLE_G, d_val)
    if jac_eq_affine(pt_d, Q_POINT):
        row[5] += 1
        HITS += 1
        print("HIT family=%s role=d" % family)
    elif jac_x_eq(pt_d, Q_POINT[0]):
        row[5] += 1
        HITS += 1
        print("HIT family=%s role=d_negated" % family)


def solve_linear(alpha, beta, gamma):
    """Solve s*k - r*d = z with alpha*k + beta*d = gamma.

    Returns (k, d), or None when the determinant vanishes
    (relation proportional to the signature equation)."""
    alpha %= N
    beta %= N
    gamma %= N
    det = (S_REAL * beta + R_REAL * alpha) % N
    if det == 0:
        return None
    det_inv = oracle.inv(det, N)
    k_val = (Z * beta + R_REAL * gamma) * det_inv % N
    d_val = (S_REAL * gamma - alpha * Z) * det_inv % N
    assert (alpha * k_val + beta * d_val - gamma) % N == 0
    return (k_val, d_val)


def run_linear(family, alpha, beta, gamma):
    row = stat(family)
    row[0] += 1
    pair = solve_linear(alpha, beta, gamma)
    if pair is None:
        row[3] += 1
        return
    check_pair(family, pair[0], pair[1])


# --- families ---

def family_linear_small_coeff():
    pairs = []
    for beta in range(1, 13):
        for alpha_mag in range(1, 13):
            if math.gcd(alpha_mag, beta) == 1:
                pairs.append((alpha_mag, beta))
                pairs.append((-alpha_mag, beta))
    assert len(pairs) == 182
    for alpha, beta in pairs:
        for gamma in T_NONZERO:
            run_linear("linear_small_coeff", alpha, beta, gamma)


def family_affine_d_of_k():
    slopes = []
    for q in range(1, 9):
        for p_mag in range(1, 13):
            if math.gcd(p_mag, q) == 1:
                slopes.append((p_mag, q))
                slopes.append((-p_mag, q))
    assert len(slopes) == 126
    for p, q in slopes:
        for t in T_NONZERO:
            # d = (p/q)*k + t  <=>  -p*k + q*d = q*t
            run_linear("affine_d_of_k", -p, q, q * t % N)


def family_affine_k_of_d():
    slopes = []
    for q in range(1, 9):
        for p_mag in range(1, 9):
            if math.gcd(p_mag, q) == 1:
                slopes.append((p_mag, q))
                slopes.append((-p_mag, q))
    assert len(slopes) == 86
    for p, q in slopes:
        for t in T_NONZERO:
            # k = (p/q)*d + t  <=>  q*k - p*d = q*t
            run_linear("affine_k_of_d", q, -p, q * t % N)


def family_linear_known_coeff():
    excluded = 0
    for alpha in KNOWN_COEFFS:
        for beta in KNOWN_COEFFS:
            for gamma in T_NONZERO:
                # Tautologies: the signature equation itself
                # and its negation, in relation clothing.
                if (alpha % N == S_REAL and beta % N == N - R_REAL
                        and gamma == Z):
                    excluded += 1
                    continue
                if (alpha % N == N - S_REAL and beta % N == R_REAL
                        and gamma == N - Z):
                    excluded += 1
                    continue
                run_linear("linear_known_coeff", alpha, beta, gamma)
    assert excluded == 2
    print("linear_known_coeff tautology_excluded=%d" % excluded)


def family_quadratic_d_of_k():
    # d = a*k^2 + b*k + t with d = (s*k - z)/r gives
    # a*r*k^2 + (b*r - s)*k + (t*r + z) = 0.
    for a in (-4, -3, -2, -1, 1, 2, 3, 4):
        for b in range(-4, 5):
            for t in range(-2, 3):
                row = stat("quadratic_d_of_k")
                row[0] += 1
                roots = quad_roots(a * R_REAL,
                                   b * R_REAL - S_REAL,
                                   t * R_REAL + Z)
                for k_val in roots:
                    d_val = d_from_k(k_val)
                    assert d_val == (a * k_val * k_val
                                     + b * k_val + t) % N
                    check_pair("quadratic_d_of_k", k_val, d_val)


def family_quadratic_k_of_d():
    # k = a*d^2 + b*d + t with k = (z + r*d)/s gives
    # a*s*d^2 + (b*s - r)*d + (t*s - z) = 0.
    for a in (-4, -3, -2, -1, 1, 2, 3, 4):
        for b in range(-4, 5):
            for t in range(-2, 3):
                row = stat("quadratic_k_of_d")
                row[0] += 1
                roots = quad_roots(a * S_REAL,
                                   b * S_REAL - R_REAL,
                                   t * S_REAL - Z)
                for d_val in roots:
                    k_val = k_from_d(d_val)
                    assert k_val == (a * d_val * d_val
                                     + b * d_val + t) % N
                    check_pair("quadratic_k_of_d", k_val, d_val)


def family_inverse_d_of_k():
    # d = a/k + t with d = (s*k - z)/r gives
    # s*k^2 - (z + r*t)*k - r*a = 0.
    for a_mag in range(1, 17):
        for a in (a_mag, -a_mag):
            for t in T_NONZERO:
                row = stat("inverse_d_of_k")
                row[0] += 1
                roots = quad_roots(S_REAL, -(Z + R_REAL * t),
                                   -R_REAL * a)
                for k_val in roots:
                    d_val = d_from_k(k_val)
                    assert k_val * (d_val - t) % N == a % N
                    check_pair("inverse_d_of_k", k_val, d_val)


def family_inverse_k_of_d():
    # k = a/d + t with k = (z + r*d)/s gives
    # r*d^2 + (z - s*t)*d - s*a = 0.
    for a_mag in range(1, 17):
        for a in (a_mag, -a_mag):
            for t in T_NONZERO:
                row = stat("inverse_k_of_d")
                row[0] += 1
                roots = quad_roots(R_REAL, Z - S_REAL * t,
                                   -S_REAL * a)
                for d_val in roots:
                    k_val = k_from_d(d_val)
                    assert d_val * (k_val - t) % N == a % N
                    check_pair("inverse_k_of_d", k_val, d_val)


def family_product_structured():
    # k*d = t with d = (s*k - z)/r gives
    # s*k^2 - z*k - r*t = 0.
    for t in T_NONZERO:
        row = stat("product_structured")
        row[0] += 1
        roots = quad_roots(S_REAL, -Z, -R_REAL * t)
        for k_val in roots:
            d_val = d_from_k(k_val)
            assert k_val * d_val % N == t
            check_pair("product_structured", k_val, d_val)


def family_quadform_structured():
    # Forms in (k, d) with d = (s*k - z)/r, multiplied by r^2:
    #   d^2 - k^2 = t: (s*k-z)^2 - r^2*k^2 - t*r^2 = 0
    #   d^2 + k^2 = t: (s*k-z)^2 + r^2*k^2 - t*r^2 = 0
    #   (d-k)^2   = t: ((s-r)*k-z)^2 - t*r^2 = 0
    #   (d+k)^2   = t: ((s+r)*k-z)^2 - t*r^2 = 0
    r2 = R_REAL * R_REAL % N
    forms = [
        ((S_REAL * S_REAL - r2) % N, -2 * S_REAL * Z % N),
        ((S_REAL * S_REAL + r2) % N, -2 * S_REAL * Z % N),
        ((S_REAL - R_REAL) * (S_REAL - R_REAL) % N,
         -2 * (S_REAL - R_REAL) * Z % N),
        ((S_REAL + R_REAL) * (S_REAL + R_REAL) % N,
         -2 * (S_REAL + R_REAL) * Z % N),
    ]
    assert len(forms) == 4
    for form_idx in range(4):
        a_coeff, b_coeff = forms[form_idx]
        for t in T_NONZERO:
            row = stat("quadform_structured")
            row[0] += 1
            c_coeff = (Z * Z - t * r2) % N
            roots = quad_roots(a_coeff, b_coeff, c_coeff)
            for k_val in roots:
                d_val = d_from_k(k_val)
                if form_idx == 0:
                    value = (d_val * d_val - k_val * k_val) % N
                elif form_idx == 1:
                    value = (d_val * d_val + k_val * k_val) % N
                elif form_idx == 2:
                    value = (d_val - k_val) * (d_val - k_val) % N
                else:
                    value = (d_val + k_val) * (d_val + k_val) % N
                assert value == t
                check_pair("quadform_structured", k_val, d_val)


EXPECTED_EQ = {
    "linear_small_coeff": 4004,
    "affine_d_of_k": 2772,
    "affine_k_of_d": 1892,
    "linear_known_coeff": 1406,
    "quadratic_d_of_k": 360,
    "quadratic_k_of_d": 360,
    "inverse_d_of_k": 704,
    "inverse_k_of_d": 704,
    "product_structured": 22,
    "quadform_structured": 88,
}


def main():
    started = time.time()
    anchors()
    TABLE_G.extend(build_table(oracle.G))
    kats()
    family_linear_small_coeff()
    family_affine_d_of_k()
    family_affine_k_of_d()
    family_linear_known_coeff()
    family_quadratic_d_of_k()
    family_quadratic_k_of_d()
    family_inverse_d_of_k()
    family_inverse_k_of_d()
    family_product_structured()
    family_quadform_structured()
    total_eq = 0
    total_gen = 0
    total_uniq = 0
    total_singular = 0
    total_invalid = 0
    for family in sorted(STATS):
        eq, gen, uniq, singular, invalid, hits = STATS[family]
        print("family=%s equations=%d generated=%d unique=%d "
              "singular=%d invalid_zero=%d hits=%d"
              % (family, eq, gen, uniq, singular, invalid, hits))
        assert eq == EXPECTED_EQ[family], family
        assert uniq <= gen
        assert gen <= 2 * eq
        total_eq += eq
        total_gen += gen
        total_uniq += uniq
        total_singular += singular
        total_invalid += invalid
    assert total_eq == 12312, total_eq
    assert total_gen <= 14550, total_gen
    assert total_uniq == len(SEEN_K)
    assert total_uniq <= total_gen
    assert EC_MULS == 2 * total_uniq
    print("total_equations=%d total_generated=%d total_unique=%d "
          "singular=%d invalid_zero=%d ec_muls=%d hits=%d "
          "elapsed=%.2fs"
          % (total_eq, total_gen, total_uniq, total_singular,
             total_invalid, EC_MULS, HITS, time.time() - started))
    if HITS:
        print("HIT")
    else:
        print("hits=0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
