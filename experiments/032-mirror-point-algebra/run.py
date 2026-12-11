#!/usr/bin/env python3
"""Seat 032: mirror-point algebra (arm-B neighbours of sel9).

Proven input (seat 003): the 9 significant s bytes are 1-based
positions 11, 41, 43, 91, 137, 161, 171, 177, 217 into the in-out A,B
draw order, all odd (arm A); read in ascending draw order, one low
byte per codepoint, they give the 32-byte body of H (prefix 03,
on-curve). Seat 015 found no small relation among H, Q, R, G.
Seat 030 tested the arm-B mirror only as scalar exact forms.

This seat assembles the mirror point M from the arm-B neighbours
(pos-1, pos+1) of the selected 9 under the same proven low-byte
rule, in sorted and in s-byte order, plus every subset of the
unique neighbour positions whose low bytes total exactly 32
(nearest subsets ranked first). Only if no length-32 on-curve
mirror body exists in that pool does it expand to exactly-one-
per-selected choices from pos-3, pos-1, pos+1, pos+3.

For each distinct on-curve mirror body (canonical prefix 03, so
-M is the prefix-02 reading; coefficient ranges are symmetric):
  1. Direct equality vs H, Q, R, G and negations; x_M mod n vs r.
  2. Bounded relations: a*H + b*M (a, b in -16..16, deep set),
     a*M + b*Q / b*R / b*G (a, b in -8..8), triples a*H + b*M +
     c*Q and a*H + b*M + c*R (a, b, c in -4..4), each compared
     against infinity, G, Q, R, H, M and negations, plus
     x(result) mod n == r. Identity-forced combos are excluded
     from the notable count (seat 015 format). H+M and H-M are
     the a, b in {1, -1} cases of the first family.
  3. Small-shift lookups: H+M, H-M, M-H, 2M+H, 2M-H, H-2M, M+Q,
     M-Q, M+R, M-R against c*base, c in -512..512, base in
     {G, Q, R, H}, via incremental-multiple tables.
  4. Structured multiples c*M, c*(H+M), c*(H-M) for c built from
     s, r, x_H, x_M and inverses/ratios (deep set only).
  5. x-coordinate algebra: x_M against expressions in r, s, x_H
     (mod n and mod p), and primitive small-coefficient linear
     relations a*x_M + b*x_H + c*r + d*s == 0 (mod n),
     a, b, c, d in -4..4, a nonzero, canonical sign.
  6. Mirror body as scalar: ranked length-32 bodies (on-curve or
     not) read BE/LE, negated, inverted, xor/add/sub against the
     H body integer, byte-interleaved with H, halves swapped;
     primary non-32 bodies in whole/first-32/last-32/tiled form;
     y_M-derived scalars for on-curve M. Each unique scalar gets
     one mul_jac, checked as k (x mod n == r, z-free) and as d
     (compress == target pubkey); c*G landing on H or R (either
     parity) counts as a notable scalar relation.

Caps (deterministic, by assembly rank): deep algebra on the 16
nearest on-curve mirror points, shallow algebra (direct, H+-M
shift lookups, a*H + b*M for a, b in -4..4, x-algebra) on up to
128, scalar forms on the 512 nearest length-32 bodies.

LAW: a hitting scalar is never printed, and neither is any mirror
body (a body is itself a scalar candidate). Only HIT and counts.
Deterministic, pure stdlib, exit 0 on a clean negative.
"""
import csv
import itertools
import math
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "tools"))
import oracle  # noqa: E402

START = time.time()
N = oracle.N
P = oracle.P
HEADER, R_VAL, S_VAL = oracle.decode_signature()
RECID = HEADER - 39
TARGET = oracle.TARGET_PUBKEY
S_BYTES = list(S_VAL.to_bytes(9, "big"))
SEL = sorted(S_BYTES)
HEADLINE_BODY = bytes.fromhex(
    "1dffd7ff0d400f0afcc3fdcefc0d400"
    "f0da10f3a390f77ff0d400f68fe0d080f")
DEEP_CAP = 16
SHALLOW_CAP = 128
SCALAR_BODY_CAP = 512

MUL_COUNT = 0
HITS_K = 0
HITS_D = 0
NOTABLE = 0
REL_ATTEMPTS = 0


def counted_mul(scalar, point=oracle.G):
    global MUL_COUNT
    MUL_COUNT += 1
    return oracle.mul_jac(scalar % N, point)


def neg(pt):
    if pt is None:
        return None
    return (pt[0], (-pt[1]) % P)


def sub(p1, p2):
    return oracle.add(p1, neg(p2))


def on_curve_x(x):
    if not (0 <= x < P):
        return False
    y2 = (pow(x, 3, P) + 7) % P
    return y2 == 0 or pow(y2, (P - 1) // 2, P) == 1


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


# ------------------------------------------------------------ transcription
def load_rows():
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..",
                        "002-emoji-transcription", "transcription.csv")
    rows = {}
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            cps = [int(tok, 16) for tok in row["codepoints_hex"].split()]
            rows[int(row["index"])] = (row["arm"].strip(), cps)
    return rows


ROWS = load_rows()
assert len(ROWS) == 256
assert sorted(ROWS.keys()) == list(range(1, 257))
for pos in range(1, 257):
    assert ROWS[pos][0] == ("A" if pos % 2 == 1 else "B")
    assert len(ROWS[pos][1]) >= 1

# ------------------------------------------------------------------ controls
assert HEADER == 39
assert len(S_BYTES) == 9 and len(set(S_BYTES)) == 9
assert all(b % 2 == 1 for b in S_BYTES)
assert SEL == [11, 41, 43, 91, 137, 161, 171, 177, 217]
assert counted_mul(1) == oracle.G
assert not oracle.is_hit(1)


def low_bytes(pos):
    return bytes(cp & 0xFF for cp in ROWS[pos][1])


def body_of(positions):
    return b"".join(low_bytes(pos) for pos in positions)


H_BODY = body_of(SEL)
assert H_BODY == HEADLINE_BODY
assert len(H_BODY) == 32
H = oracle.decompress(bytes([3]) + H_BODY)
X_H = int.from_bytes(H_BODY, "big")
Q = oracle.decompress(TARGET)
x_r = R_VAL + (RECID // 2) * N
y_r = pow((pow(x_r, 3, P) + 7) % P, (P + 1) // 4, P)
if (y_r & 1) != (RECID & 1):
    y_r = P - y_r
R_PT = (x_r, y_r)
G = oracle.G

print("seat=032-mirror-point-algebra")
print("control_H_reproduced=1 H_on_curve=1 header=" + str(HEADER))
print("sel9=" + ",".join(str(p) for p in SEL))
print("s_order=" + ",".join(str(p) for p in S_BYTES))

# ---------------------------------------------------------- mirror assemblies
# Pool: body -> (rank_key, label, positions). Rank prefers pure-side
# assemblies, then exactly-one-neighbour-per-selected choices, then
# s-order readings, then arbitrary neighbour subsets, then the
# radius-3 expansion; within a tier, 9-glyph assemblies covering
# every selected position with least displacement come first.
POOL = {}
GENERATED = [0, 0, 0, 0, 0]


def add_assembly(positions, tier, label):
    GENERATED[tier] += 1
    body = body_of(positions)
    covered = set()
    displacement = 0
    for pos in positions:
        best = min(abs(pos - sel) for sel in SEL)
        displacement += best
        for sel in SEL:
            if abs(pos - sel) == best and best <= 3:
                covered.add(sel)
    uncovered = len(SEL) - len(covered)
    rank = (tier, abs(len(positions) - 9), uncovered, displacement,
            tuple(positions))
    old = POOL.get(body)
    if old is None or rank < old[0]:
        POOL[body] = (rank, label, tuple(positions))


NEIGHBOURS = sorted(set([p - 1 for p in SEL] + [p + 1 for p in SEL]))
for pos in NEIGHBOURS:
    assert 1 <= pos <= 256 and ROWS[pos][0] == "B"
print("unique_neighbour_positions=" + str(len(NEIGHBOURS))
      + " neighbours=" + ",".join(str(p) for p in NEIGHBOURS))

# Tier 0: pure sides, sorted and s-order.
add_assembly([p - 1 for p in SEL], 0, "pure_minus_sorted")
add_assembly([p + 1 for p in SEL], 0, "pure_plus_sorted")
add_assembly([p - 1 for p in S_BYTES], 0, "pure_minus_sorder")
add_assembly([p + 1 for p in S_BYTES], 0, "pure_plus_sorder")
# Tier 1: exactly one neighbour per selected, sorted reading.
for signs in itertools.product((-1, 1), repeat=9):
    add_assembly([SEL[i] + signs[i] for i in range(9)], 1, "choice_sorted")
# Tier 2: the same choices read in s-byte order, plus both-neighbour
# assemblies (sorted, and paired in s order both ways).
SEL_INDEX = dict((p, i) for i, p in enumerate(SEL))
for signs in itertools.product((-1, 1), repeat=9):
    add_assembly([p + signs[SEL_INDEX[p]] for p in S_BYTES], 2,
                 "choice_sorder")
add_assembly(NEIGHBOURS, 2, "both_sorted")
paired = []
for p in S_BYTES:
    paired.extend([p - 1, p + 1])
add_assembly(paired, 2, "both_paired_sorder")
paired_rev = []
for p in S_BYTES:
    paired_rev.extend([p + 1, p - 1])
add_assembly(paired_rev, 2, "both_paired_sorder_rev")
# Tier 3: every subset of the unique neighbour positions whose low
# bytes total exactly 32 (lengths by subset DP; bodies built only
# for length-32 subsets).
NB_LEN = [len(ROWS[p][1]) for p in NEIGHBOURS]
NB_COUNT = len(NEIGHBOURS)
SUBSET_TOTAL = 1 << NB_COUNT
subset_len = [0] * SUBSET_TOTAL
subsets_len32 = 0
for mask in range(1, SUBSET_TOTAL):
    low = mask & (-mask)
    bit = low.bit_length() - 1
    subset_len[mask] = subset_len[mask ^ low] + NB_LEN[bit]
for mask in range(SUBSET_TOTAL):
    if subset_len[mask] == 32:
        subsets_len32 += 1
        positions = [NEIGHBOURS[i] for i in range(NB_COUNT)
                     if (mask >> i) & 1]
        add_assembly(positions, 3, "subset_len32")
del subset_len
print("generated_tier0=" + str(GENERATED[0])
      + " tier1=" + str(GENERATED[1])
      + " tier2=" + str(GENERATED[2]))
print("subsets_enumerated=" + str(SUBSET_TOTAL)
      + " subsets_len32=" + str(subsets_len32))


def ranked_bodies():
    return sorted(POOL.items(), key=lambda item: item[1][0])


def mirror_points():
    out = []
    for body, meta in ranked_bodies():
        if len(body) == 32 and on_curve_x(int.from_bytes(body, "big")):
            out.append((body, meta))
    return out


MIRRORS = mirror_points()
print("pool_unique_bodies=" + str(len(POOL))
      + " pool_len32=" + str(sum(1 for b in POOL if len(b) == 32))
      + " pool_on_curve=" + str(len(MIRRORS)))

# Tier 4, only if needed: no length-32 on-curve mirror body yet.
# Exactly one glyph per selected from pos-3, pos-1, pos+1, pos+3
# (all arm B), sorted reading; length filter before body building.
radius3_used = 0
radius3_len32 = 0
if not MIRRORS:
    radius3_used = 1
    len_of = dict((p, len(ROWS[p][1])) for p in range(1, 257))
    for offsets in itertools.product((-3, -1, 1, 3), repeat=9):
        positions = [SEL[i] + offsets[i] for i in range(9)]
        if sum(len_of[p] for p in positions) == 32:
            radius3_len32 += 1
            add_assembly(positions, 4, "choice_radius3_sorted")
    MIRRORS = mirror_points()
    print("radius3_expansion=1 radius3_choices_enumerated=262144"
          + " radius3_len32=" + str(radius3_len32))
    print("pool_unique_bodies_after=" + str(len(POOL))
          + " pool_on_curve_after=" + str(len(MIRRORS)))
else:
    print("radius3_expansion=0")

# Assembly census by tier (unique bodies, length-32, on-curve).
for tier in range(5):
    bodies = [b for b, meta in POOL.items() if meta[0][0] == tier]
    if not bodies:
        continue
    len32 = [b for b in bodies if len(b) == 32]
    on_curve = [b for b in len32
                if on_curve_x(int.from_bytes(b, "big"))]
    print("tier=" + str(tier) + " unique_bodies=" + str(len(bodies))
          + " len32=" + str(len(len32))
          + " on_curve=" + str(len(on_curve)))
len_hist = {}
for body in POOL:
    if len(body) != 32:
        len_hist[len(body)] = len_hist.get(len(body), 0) + 1
print("pool_non32_lengths=" + ",".join(
    str(k) + ":" + str(len_hist[k]) for k in sorted(len_hist)))

# Nearest mirror assemblies, by rank (positions only, never bodies).
for idx, (body, meta) in enumerate(ranked_bodies()[:8]):
    print("nearest_assembly rank=" + str(idx) + " label=" + meta[1]
          + " positions=" + ",".join(str(p) for p in meta[2])
          + " body_len=" + str(len(body))
          + " on_curve=" + str(int(len(body) == 32 and on_curve_x(
              int.from_bytes(body, "big")))))

MIRROR_POINTS = []
for body, meta in MIRRORS[:SHALLOW_CAP]:
    pt = oracle.decompress(bytes([3]) + body)
    MIRROR_POINTS.append((body, meta, pt))
print("mirror_points_total=" + str(len(MIRRORS))
      + " mirror_points_tested=" + str(len(MIRROR_POINTS))
      + " deep=" + str(min(DEEP_CAP, len(MIRROR_POINTS))))

# ------------------------------------------------------------- point algebra
MULT_H = multiples(H, -16, 16)
MULT_Q = multiples(Q, -16, 16)
MULT_R = multiples(R_PT, -16, 16)
MULT_G = multiples(G, -16, 16)
MULTS = {"H": MULT_H, "Q": MULT_Q, "R": MULT_R, "G": MULT_G}

# Small-shift tables c*base, c in -512..512.
SHIFT_TABLES = {}
for label, pt in (("G", G), ("Q", Q), ("R", R_PT), ("H", H)):
    table = {}
    for c, cpt in multiples(pt, -512, 512).items():
        table[cpt] = c
    SHIFT_TABLES[label] = table


def check_point(pt, forced, m_idx, family, coeffs):
    """One relation evaluation; returns 1 if notable."""
    global REL_ATTEMPTS
    REL_ATTEMPTS += 1
    if forced:
        return 0
    label = TARGETS.get(pt)
    if label is not None:
        print("notable_relation m=" + str(m_idx) + " family=" + family
              + " coeffs=" + coeffs + " target=" + label)
        return 1
    if pt is not None and pt[0] % N == R_VAL:
        print("notable_relation m=" + str(m_idx) + " family=" + family
              + " coeffs=" + coeffs + " target=x_mod_n_eq_r")
        return 1
    return 0


TARGETS = {}
for m_idx, (body, meta, M) in enumerate(MIRROR_POINTS):
    deep = m_idx < DEEP_CAP
    fam_notable = 0
    TARGETS = {}
    for label, pt in (("inf", None), ("G", G), ("negG", neg(G)),
                      ("Q", Q), ("negQ", neg(Q)), ("R", R_PT),
                      ("negR", neg(R_PT)), ("H", H), ("negH", neg(H)),
                      ("M", M), ("negM", neg(M))):
        if pt not in TARGETS:
            TARGETS[pt] = label
    mult_m = multiples(M, -16, 16)

    # Direct equality / x_M mod n == r.
    for label, pt in (("H", H), ("negH", neg(H)), ("Q", Q),
                      ("negQ", neg(Q)), ("R", R_PT), ("negR", neg(R_PT)),
                      ("G", G), ("negG", neg(G))):
        REL_ATTEMPTS += 1
        if M == pt:
            fam_notable += 1
            print("notable_relation m=" + str(m_idx)
                  + " family=direct target=" + label)
    REL_ATTEMPTS += 1
    if M[0] % N == R_VAL:
        fam_notable += 1
        print("notable_relation m=" + str(m_idx)
              + " family=direct target=x_mod_n_eq_r")

    # a*H + b*M against targets (covers H+M, H-M).
    bound = 16 if deep else 4
    for a in range(-bound, bound + 1):
        for b in range(-bound, bound + 1):
            pt = oracle.add(MULT_H[a], mult_m[b])
            forced = (a, b) in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))
            fam_notable += check_point(
                pt, forced, m_idx, "aH_bM",
                str(a) + "," + str(b))

    if deep:
        # a*M + b*Q / b*R / b*G, a, b in -8..8.
        for other in ("Q", "R", "G"):
            for a in range(-8, 9):
                for b in range(-8, 9):
                    pt = oracle.add(mult_m[a], MULTS[other][b])
                    forced = (a, b) in ((0, 0), (1, 0), (-1, 0),
                                        (0, 1), (0, -1))
                    fam_notable += check_point(
                        pt, forced, m_idx, "aM_b" + other,
                        str(a) + "," + str(b))
        # Triples a*H + b*M + c*Q and a*H + b*M + c*R, -4..4.
        for other in ("Q", "R"):
            for a in range(-4, 5):
                for b in range(-4, 5):
                    base = oracle.add(MULT_H[a], mult_m[b])
                    for c in range(-4, 5):
                        pt = oracle.add(base, MULTS[other][c])
                        forced = (
                            (b == 0 and (a, c) in ((0, 0), (1, 0), (-1, 0),
                                                   (0, 1), (0, -1)))
                            or (a == 0 and c == 0 and b in (0, 1, -1)))
                        fam_notable += check_point(
                            pt, forced, m_idx, "aH_bM_c" + other,
                            str(a) + "," + str(b) + "," + str(c))

    # Small-shift lookups.
    diffs = (("H_plus_M", oracle.add(H, M)),
             ("H_minus_M", sub(H, M)),
             ("M_minus_H", sub(M, H)),
             ("2M_plus_H", oracle.add(mult_m[2], H)),
             ("2M_minus_H", sub(mult_m[2], H)),
             ("H_minus_2M", sub(H, mult_m[2])),
             ("M_plus_Q", oracle.add(M, Q)),
             ("M_minus_Q", sub(M, Q)),
             ("M_plus_R", oracle.add(M, R_PT)),
             ("M_minus_R", sub(M, R_PT)))
    for dname, dpt in diffs:
        for base_label in ("G", "Q", "R", "H"):
            REL_ATTEMPTS += 1
            c = SHIFT_TABLES[base_label].get(dpt)
            if c is not None:
                fam_notable += 1
                print("notable_relation m=" + str(m_idx)
                      + " family=small_shift D=" + dname
                      + " base=" + base_label + " c=" + str(c))
        REL_ATTEMPTS += 1
        if dpt is not None and dpt[0] % N == R_VAL:
            fam_notable += 1
            print("notable_relation m=" + str(m_idx)
                  + " family=small_shift D=" + dname
                  + " target=x_mod_n_eq_r")

    # Structured multiples (deep only).
    if deep:
        x_m = M[0]
        struct = []
        for val in (S_VAL, R_VAL, X_H, x_m, 2, 3, 9, 256,
                    pow(S_VAL, -1, N), pow(R_VAL, -1, N),
                    pow(X_H, -1, N),
                    pow(x_m % N, -1, N) if x_m % N else 1,
                    S_VAL * pow(R_VAL, -1, N) % N,
                    R_VAL * pow(S_VAL, -1, N) % N):
            struct.append(val % N)
            struct.append((-val) % N)
        struct = sorted(set(struct))
        for base_label, base_pt in (("M", M), ("H_plus_M", oracle.add(H, M)),
                                    ("H_minus_M", sub(H, M))):
            for c in struct:
                pt = counted_mul(c, base_pt)
                fam_notable += check_point(
                    pt, False, m_idx, "struct_" + base_label, "c")

    # x-coordinate algebra vs r, s, x_H.
    x_m = M[0]
    exprs = []
    for mod in (N, P):
        vals = {
            "r": R_VAL % mod, "s": S_VAL % mod, "neg_r": (-R_VAL) % mod,
            "neg_s": (-S_VAL) % mod,
            "r_plus_s": (R_VAL + S_VAL) % mod,
            "r_minus_s": (R_VAL - S_VAL) % mod,
            "s_minus_r": (S_VAL - R_VAL) % mod,
            "xH_plus_r": (X_H + R_VAL) % mod,
            "xH_minus_r": (X_H - R_VAL) % mod,
            "xH_plus_s": (X_H + S_VAL) % mod,
            "xH_minus_s": (X_H - S_VAL) % mod,
            "r_times_s": (R_VAL * S_VAL) % mod,
            "xH_times_r": (X_H * R_VAL) % mod,
            "xH_times_s": (X_H * S_VAL) % mod,
            "r_over_s": R_VAL * pow(S_VAL, -1, mod) % mod,
            "s_over_r": S_VAL * pow(R_VAL, -1, mod) % mod,
            "inv_r": pow(R_VAL, -1, mod), "inv_s": pow(S_VAL, -1, mod),
            "inv_xH": pow(X_H, -1, mod),
            "r_sq": R_VAL * R_VAL % mod, "s_sq": S_VAL * S_VAL % mod,
            "xH_sq": X_H * X_H % mod,
            "2r": (2 * R_VAL) % mod, "2s": (2 * S_VAL) % mod,
            "2xH": (2 * X_H) % mod,
            "xH_over_r": X_H * pow(R_VAL, -1, mod) % mod,
            "xH_over_s": X_H * pow(S_VAL, -1, mod) % mod,
        }
        for name in sorted(vals):
            exprs.append((name + "_mod" + ("n" if mod == N else "p"),
                          vals[name], x_m % mod))
    for name, val in (("r_xor_s", R_VAL ^ S_VAL),
                      ("xH_xor_r", X_H ^ R_VAL),
                      ("xH_xor_s", X_H ^ S_VAL)):
        exprs.append((name, val, x_m))
    for name, val, lhs in exprs:
        REL_ATTEMPTS += 1
        if lhs == val:
            fam_notable += 1
            print("notable_relation m=" + str(m_idx)
                  + " family=x_expr expr=" + name)
    # Primitive linear relations a*x_M + b*x_H + c*r + d*s == 0 mod n.
    xm_n = x_m % N
    xh_n = X_H % N
    for a in range(-4, 5):
        if a == 0:
            continue
        for b in range(-4, 5):
            for c in range(-4, 5):
                partial = a * xm_n + b * xh_n + c * R_VAL
                for d in range(-4, 5):
                    coeffs = (a, b, c, d)
                    g = math.gcd(math.gcd(abs(a), abs(b)),
                                 math.gcd(abs(c), abs(d)))
                    if g != 1:
                        continue
                    first = next(v for v in coeffs if v != 0)
                    if first < 0:
                        continue
                    REL_ATTEMPTS += 1
                    if (partial + d * S_VAL) % N == 0:
                        fam_notable += 1
                        print("notable_relation m=" + str(m_idx)
                              + " family=x_linear coeffs="
                              + ",".join(str(v) for v in coeffs))

    NOTABLE += fam_notable
    print("mirror m=" + str(m_idx) + " label=" + meta[1]
          + " positions=" + ",".join(str(p) for p in meta[2])
          + " deep=" + str(int(deep))
          + " notable=" + str(fam_notable))

# ------------------------------------------------------- mirror body as scalar
SCALARS = {}
SCALAR_GENERATED = {}


def add_scalar(family, value):
    SCALAR_GENERATED[family] = SCALAR_GENERATED.get(family, 0) + 1
    value %= N
    if value != 0 and value not in SCALARS:
        SCALARS[value] = family


len32_ranked = [(b, meta) for b, meta in ranked_bodies() if len(b) == 32]
for body, meta in len32_ranked[:SCALAR_BODY_CAP]:
    val = int.from_bytes(body, "big")
    add_scalar("body_be", val)
    add_scalar("body_le", int.from_bytes(body, "little"))
    add_scalar("body_neg", -val)
    if val % N:
        add_scalar("body_inv", pow(val % N, -1, N))
    add_scalar("body_xor_H", val ^ X_H)
    add_scalar("body_plus_H", val + X_H)
    add_scalar("body_minus_H", val - X_H)
    add_scalar("H_minus_body", X_H - val)
    add_scalar("body_plus_s", val + S_VAL)
    add_scalar("body_minus_s", val - S_VAL)
    inter = bytearray()
    for i in range(32):
        inter.append(body[i])
        inter.append(H_BODY[i])
    add_scalar("body_interleave_H", int.from_bytes(bytes(inter), "big"))
    add_scalar("body_halves_swap",
               int.from_bytes(body[16:] + body[:16], "big"))

# Primary (tier 0-2) non-32 bodies, nearest 128: whole / window /
# tiling forms.
primary_non32 = 0
for body, meta in ranked_bodies():
    if meta[0][0] > 2 or len(body) == 32:
        continue
    primary_non32 += 1
    if primary_non32 > 128:
        break
    add_scalar("primary_whole_be", int.from_bytes(body, "big"))
    add_scalar("primary_whole_le", int.from_bytes(body, "little"))
    if len(body) > 32:
        add_scalar("primary_first32", int.from_bytes(body[:32], "big"))
        add_scalar("primary_last32", int.from_bytes(body[-32:], "big"))
    else:
        tiled = (body * (32 // len(body) + 1))[:32]
        add_scalar("primary_tiled32", int.from_bytes(tiled, "big"))

# y_M-derived scalars for tested on-curve mirror points.
for body, meta, M in MIRROR_POINTS:
    x_m, y_m = M
    add_scalar("yM", y_m)
    add_scalar("neg_yM", -y_m)
    add_scalar("xM_plus_yM", x_m + y_m)
    add_scalar("xM_minus_yM", x_m - y_m)
    add_scalar("xM_times_yM", x_m * y_m)

scalar_notable = 0
for value in SCALARS:
    pt = counted_mul(value)
    if pt is not None and pt[0] % N == R_VAL:
        HITS_K += 1
        print("HIT")
    if pt is not None and oracle.compress(pt) == TARGET:
        HITS_D += 1
        print("HIT")
    if pt in (H, neg(H), R_PT, neg(R_PT)):
        scalar_notable += 1
        print("notable_relation family=scalar_to_H_or_R")
NOTABLE += scalar_notable

for family in sorted(SCALAR_GENERATED):
    print("scalar_family=" + family
          + " generated=" + str(SCALAR_GENERATED[family]))
print("scalar_bodies_tested=" + str(min(SCALAR_BODY_CAP, len(len32_ranked)))
      + " scalar_bodies_total_len32=" + str(len(len32_ranked)))
print("unique_scalars=" + str(len(SCALARS)))
print("relation_attempts=" + str(REL_ATTEMPTS))
print("attempts=" + str(REL_ATTEMPTS + len(SCALARS)))
print("unique=" + str(len(SCALARS)))
print("mul_count=" + str(MUL_COUNT))
print("scalar_notable=" + str(scalar_notable))
print("notable_relations=" + str(NOTABLE))
print("hits_k=" + str(HITS_K) + " hits_d=" + str(HITS_D))
print("hits=" + str(HITS_K + HITS_D))
print("elapsed_s=" + str(round(time.time() - START, 3)))
