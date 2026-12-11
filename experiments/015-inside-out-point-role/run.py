#!/usr/bin/env python3
"""Seat 015: algebraic role of H, the inside-out point.

H = 031dffd7...0d080f is now proven reproduced byte-for-byte (seat 003):
the 9 significant s bytes are 1-based positions into the 256-emoji
in-out A,B draw order, selected emojis read in ascending draw order,
each codepoint contributes its low byte, prefix 03. H is on-curve,
is not R (x != r) and is not Q (target pubkey).

This seat asks what H is algebraically:
  1. Bounded point combinations a*H + b*Q, a*H + b*R, a*H + b*G
     (a, b in -16..16) and a*H + b*Q + c*R (a, b, c in -4..4),
     compared against infinity, G, Q, R, -R, H, -H and x mod n == r.
     This covers H = Q + R, H = k*G + Q (i.e. H - Q = R), H = d*H2
     for small-ratio H2 (a*H = b*Q / b*R / b*G), checksum shifts
     H = Q + c*G with small c, and small-coefficient relations
     among H, Q, R generally. Identity-forced combos are excluded
     from the notable count.
  2. Structured scalar multiples c*H, c*Q, c*R for c built from
     s, r, x_H, y_H and their inverses/ratios, plus the ECDSA
     verification / recovery equations with H substituted for R
     or for Q over the 5 documented z variants. This covers
     h = k, h = d, h = s*k, h = r*d, h = z, H as R, H as Q.
  3. Scalar relations: candidates derived from x_H / y_H vs r, s
     and the z variants, each tested as d (c*G == Q), as k
     (x(c*G) mod n == r, z-free), as h (c*G == H) and as log of R,
     plus d derived from c-as-k for each z variant. Direct scalar
     equalities among x_H, r, s, z are checked separately.
  4. Small-shift commitment check: D in {H-Q, H+Q, H-R, H+R,
     2H-Q, 2H-R, H-2Q, H-2R} against c*G / c*Q / c*R / c*H for
     c in -512..512 (incremental multiples, no scalar muls).
  5. Perturbation sensitivity of the 9 selected emojis: single
     low-byte substitutions, skin-tone changes, modifier removal,
     emoji-block swaps / reversal / replacement. On-curve rate,
     length fragility and byte locality decide checksum-like vs
     fragile-container. Perturbed x values are also oracle-tested
     as d / k candidates.

LAW: a hitting scalar is never printed. Only HIT and counts.
Deterministic, pure stdlib, mul_jac counted, exit 0 on negative.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "tools"))
import oracle  # noqa: E402

N = oracle.N
P = oracle.P
HEADER, R_VAL, S_VAL = oracle.decode_signature()
RECID = HEADER - 39
TARGET = oracle.TARGET_PUBKEY
H_BYTES = bytes.fromhex(oracle.PUZZLE["community_point_claim"])
X_H = int.from_bytes(H_BYTES[1:], "big")

MUL_COUNT = 0
HITS = 0
NOTABLE = 0


def counted_mul(scalar, point=oracle.G):
    global MUL_COUNT
    MUL_COUNT += 1
    return oracle.mul_jac(scalar % N, point)


def note_hit():
    global HITS
    HITS += 1
    print("HIT")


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


# ------------------------------------------------------------- base points
H = oracle.decompress(H_BYTES)
Q = oracle.decompress(TARGET)
R_PT = None
x_r = R_VAL + (RECID // 2) * N
y_r = pow((pow(x_r, 3, P) + 7) % P, (P + 1) // 4, P)
if (y_r & 1) != (RECID & 1):
    y_r = P - y_r
R_PT = (x_r, y_r)
G = oracle.G

print("seat=015-inside-out-point-role")
print("header=" + str(HEADER) + " recid=" + str(RECID))
print("H_on_curve=1 H_prefix=" + str(H_BYTES[0]))
print("x_H_bits=" + str(X_H.bit_length()) + " x_H_below_n=" + str(int(X_H < N)))
print("x_H_mod_n_eq_r=" + str(int(X_H % N == R_VAL)))
print("H_eq_Q=" + str(int(H == Q)) + " H_eq_R=" + str(int(H == R_PT)))
print("H_eq_negR=" + str(int(H == neg(R_PT))) + " H_eq_G=" + str(int(H == G)))
print("R_x_eq_r=" + str(int(R_PT[0] == R_VAL)) + " R_y_even=" + str(int(R_PT[1] % 2 == 0)))

Z_LIST = []
for zname, ztext in oracle.text_variants():
    Z_LIST.append((zname, oracle.message_z(ztext)))
print("z_variants=" + str(len(Z_LIST)))

# ------------------------------------------- 1. bounded point combinations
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


MULT = {}
for label, pt in (("H", H), ("Q", Q), ("R", R_PT), ("G", G)):
    MULT[label] = multiples(pt, -16, 16)

TARGETS = {}
for label, pt in (("inf", None), ("G", G), ("Q", Q), ("R", R_PT),
                  ("negR", neg(R_PT)), ("H", H), ("negH", neg(H)),
                  ("negQ", neg(Q))):
    TARGETS[pt] = label

# Identity-forced (a, b) per pair family: result is a target by algebra
# alone, so it carries no information about H.
FORCED = {
    ("H", "Q"): {(0, 0): "inf", (1, 0): "H", (-1, 0): "negH",
                 (0, 1): "Q", (0, -1): "negQ"},
    ("H", "R"): {(0, 0): "inf", (1, 0): "H", (-1, 0): "negH",
                 (0, 1): "R", (0, -1): "negR"},
    ("H", "G"): {(0, 0): "inf", (1, 0): "H", (-1, 0): "negH",
                 (0, 1): "G", (0, -1): "negG"},
}

combo_checked = 0
combo_notable = 0
for fam in (("H", "Q"), ("H", "R"), ("H", "G")):
    fam_checked = 0
    fam_notable = 0
    for a in range(-16, 17):
        for b in range(-16, 17):
            pt = oracle.add(MULT[fam[0]][a], MULT[fam[1]][b])
            fam_checked += 1
            forced = FORCED[fam].get((a, b))
            label = TARGETS.get(pt)
            x_is_r = pt is not None and pt[0] % N == R_VAL
            if label is not None and label != forced:
                fam_notable += 1
                print("notable_combo family=" + fam[0] + fam[1]
                      + " a=" + str(a) + " b=" + str(b) + " eq=" + label)
            elif x_is_r and forced not in ("R", "negR"):
                fam_notable += 1
                print("notable_combo family=" + fam[0] + fam[1]
                      + " a=" + str(a) + " b=" + str(b) + " x_mod_n_eq_r=1")
    print("combos_" + fam[0] + fam[1] + "_checked=" + str(fam_checked)
          + " notable=" + str(fam_notable))
    combo_checked += fam_checked
    combo_notable += fam_notable

triple_checked = 0
triple_notable = 0
for a in range(-4, 5):
    for b in range(-4, 5):
        hq = oracle.add(MULT["H"][a], MULT["Q"][b])
        for c in range(-4, 5):
            pt = oracle.add(hq, MULT["R"][c])
            triple_checked += 1
            # Forced only when at most one coefficient is nonzero.
            forced = None
            if a == 0 and b == 0 and c == 0:
                forced = "inf"
            elif b == 0 and c == 0 and a == 1:
                forced = "H"
            elif b == 0 and c == 0 and a == -1:
                forced = "negH"
            elif a == 0 and c == 0 and b == 1:
                forced = "Q"
            elif a == 0 and c == 0 and b == -1:
                forced = "negQ"
            elif a == 0 and b == 0 and c == 1:
                forced = "R"
            elif a == 0 and b == 0 and c == -1:
                forced = "negR"
            label = TARGETS.get(pt)
            x_is_r = pt is not None and pt[0] % N == R_VAL
            if label is not None and label != forced:
                triple_notable += 1
                print("notable_triple a=" + str(a) + " b=" + str(b)
                      + " c=" + str(c) + " eq=" + label)
            elif x_is_r and forced not in ("R", "negR"):
                triple_notable += 1
                print("notable_triple a=" + str(a) + " b=" + str(b)
                      + " c=" + str(c) + " x_mod_n_eq_r=1")
print("combos_HQR_triple_checked=" + str(triple_checked)
      + " notable=" + str(triple_notable))
combo_checked += triple_checked
combo_notable += triple_notable
print("combos_total_checked=" + str(combo_checked)
      + " combos_notable=" + str(combo_notable))
NOTABLE += combo_notable

# Named readings, all subsumed above but reported explicitly.
named = (
    ("H_minus_Q_eq_R", sub(H, Q) == R_PT),
    ("H_plus_Q_eq_R", oracle.add(H, Q) == R_PT),
    ("H_minus_R_eq_Q", sub(H, R_PT) == Q),
    ("H_plus_R_eq_Q", oracle.add(H, R_PT) == Q),
    ("H_eq_Q_plus_R", H == oracle.add(Q, R_PT)),
    ("H_eq_Q_minus_R", H == sub(Q, R_PT)),
    ("H_eq_R_minus_Q", H == sub(R_PT, Q)),
    ("two_H_eq_Q_plus_R", MULT["H"][2] == oracle.add(Q, R_PT)),
    ("H_minus_Q_x_mod_n_eq_r", sub(H, Q)[0] % N == R_VAL),
    ("H_minus_R_x_eq_target_x", sub(H, R_PT)[0] == Q[0]),
)
for nm, val in named:
    print(nm + "=" + str(int(val)))

# ------------------------------ 2. structured multiples + ECDSA equations
Y_H = H[1]
STRUCT = []
seen_struct = set()


def add_struct(name, val):
    v = val % N
    if v != 0 and v not in seen_struct:
        seen_struct.add(v)
        STRUCT.append((name, v))


add_struct("s", S_VAL)
add_struct("r", R_VAL)
add_struct("s_inv", oracle.inv(S_VAL, N))
add_struct("r_inv", oracle.inv(R_VAL, N))
add_struct("s_over_r", S_VAL * oracle.inv(R_VAL, N))
add_struct("r_over_s", R_VAL * oracle.inv(S_VAL, N))
add_struct("x_H", X_H)
add_struct("x_H_inv", oracle.inv(X_H % N, N))
add_struct("y_H", Y_H % N)
add_struct("neg_s", -S_VAL)
add_struct("neg_r", -R_VAL)
add_struct("s_sq", S_VAL * S_VAL)
add_struct("r_sq", R_VAL * R_VAL)
add_struct("two", 2)
add_struct("three", 3)
add_struct("nine", 9)
add_struct("n256", 256)
for zname, zval in Z_LIST:
    add_struct("z_" + zname, zval)
print("structured_scalars=" + str(len(STRUCT)))

scaled_checked = 0
scaled_notable = 0
for cname, cval in STRUCT:
    for base_label, base_pt in (("H", H), ("Q", Q), ("R", R_PT)):
        pt = counted_mul(cval, base_pt)
        scaled_checked += 1
        label = TARGETS.get(pt)
        # c*H == H etc. would need c == 1; no struct scalar is 1,
        # so every target equality here is informative.
        if label is not None:
            scaled_notable += 1
            print("notable_scaled c=" + cname + " base=" + base_label
                  + " eq=" + label)
        elif pt is not None and pt[0] % N == R_VAL and base_label != "R":
            scaled_notable += 1
            print("notable_scaled c=" + cname + " base=" + base_label
                  + " x_mod_n_eq_r=1")
print("scaled_checked=" + str(scaled_checked)
      + " scaled_notable=" + str(scaled_notable))
NOTABLE += scaled_notable

# ECDSA equations with H substituted. Baseline (true Q, R) is expected
# false for all 5 z variants: exact signed bytes are still open.
sR = counted_mul(S_VAL, R_PT)
sH = counted_mul(S_VAL, H)
rQ = counted_mul(R_VAL, Q)
rH = counted_mul(R_VAL, H)
r_inv = oracle.inv(R_VAL, N)
eq_checked = 0
eq_true = 0
for zname, zval in Z_LIST:
    zG = counted_mul(zval % N)
    checks = (
        ("baseline_sR_eq_zG_plus_rQ", sR == oracle.add(zG, rQ)),
        ("H_as_R_sH_eq_zG_plus_rQ", sH == oracle.add(zG, rQ)),
        ("H_as_Q_sR_eq_zG_plus_rH", sR == oracle.add(zG, rH)),
        ("H_as_both_sH_eq_zG_plus_rH", sH == oracle.add(zG, rH)),
    )
    # Recovery form: r^-1 (s*H - z*G) == Q  iff  H_as_R equation holds,
    # but compute the point directly as an independent path.
    rec = counted_mul(r_inv, sub(sH, zG))
    checks = checks + (("recovery_with_H_as_R_eq_Q", rec == Q),)
    for cname, val in checks:
        eq_checked += 1
        if val:
            eq_true += 1
            print("equation_true z=" + zname + " check=" + cname)
print("ecdsa_equations_checked=" + str(eq_checked)
      + " ecdsa_equations_true=" + str(eq_true))
NOTABLE += eq_true

# ------------------------------------------------- 3. scalar candidates
# The 9 selected emojis (seat 003 table, ascending draw order).
SELECTED = (
    (11, (0x261D, 0x1F3FF)),
    (41, (0x1F9D7, 0x1F3FF, 0x200D, 0x2640, 0xFE0F)),
    (43, (0x270A, 0x1F3FC)),
    (91, (0x1F3C3, 0x1F3FD)),
    (137, (0x1F9CE, 0x1F3FC, 0x200D, 0x2640, 0xFE0F, 0x200D, 0x27A1, 0xFE0F)),
    (161, (0x1F63A,)),
    (171, (0x2639, 0xFE0F)),
    (177, (0x1F477, 0x1F3FF, 0x200D, 0x2640, 0xFE0F)),
    (217, (0x1F468, 0x1F3FE, 0x200D, 0x2708, 0xFE0F)),
)
BODY = bytes(cp & 0xFF for _pos, cps in SELECTED for cp in cps)
print("selected_emojis=" + str(len(SELECTED))
      + " body_bytes=" + str(len(BODY))
      + " body_eq_x_H=" + str(int(BODY == H_BYTES[1:])))

x_bytes = H_BYTES[1:]
hi = int.from_bytes(x_bytes[:16], "big")
lo = int.from_bytes(x_bytes[16:], "big")
nibble_swapped = bytes(((b & 0x0F) << 4) | (b >> 4) for b in x_bytes)
bit_reversed = int(format(X_H, "0256b")[::-1], 2)
chunk_xor = 0
for i in range(0, 32, 8):
    chunk_xor ^= int.from_bytes(x_bytes[i:i + 8], "big")
positions = [pos for pos, _cps in SELECTED]
pos_be = int.from_bytes(bytes(positions), "big")
pos_le = int.from_bytes(bytes(positions), "little")
cp_concat = b"".join(cp.to_bytes(3, "big") for _p, cps in SELECTED for cp in cps)
utf8_concat = "".join(chr(cp) for _p, cps in SELECTED for cp in cps).encode("utf-8")

CANDS = []
seen_cand = set()


def add_cand(name, val):
    v = val % N
    if v != 0 and v not in seen_cand:
        seen_cand.add(v)
        CANDS.append((name, v))


add_cand("x_H", X_H)
add_cand("neg_x_H", -X_H)
add_cand("x_H_inv", oracle.inv(X_H % N, N))
add_cand("y_H", Y_H)
add_cand("neg_y_H", -Y_H)
add_cand("y_H_inv", oracle.inv(Y_H % N, N))
add_cand("x_H_xor_r", X_H ^ R_VAL)
add_cand("x_H_plus_r", X_H + R_VAL)
add_cand("x_H_minus_r", X_H - R_VAL)
add_cand("r_minus_x_H", R_VAL - X_H)
add_cand("x_H_plus_s", X_H + S_VAL)
add_cand("x_H_minus_s", X_H - S_VAL)
add_cand("x_H_xor_s", X_H ^ S_VAL)
add_cand("x_H_times_s", X_H * S_VAL)
add_cand("x_H_over_s", X_H * oracle.inv(S_VAL, N))
add_cand("x_H_times_r", X_H * R_VAL)
add_cand("x_H_over_r", X_H * oracle.inv(R_VAL, N))
add_cand("s_over_x_H", S_VAL * oracle.inv(X_H % N, N))
add_cand("r_over_x_H", R_VAL * oracle.inv(X_H % N, N))
add_cand("x_H_sq", X_H * X_H)
add_cand("x_H_byte_reversed", int.from_bytes(x_bytes[::-1], "big"))
add_cand("x_H_nibble_swapped", int.from_bytes(nibble_swapped, "big"))
add_cand("x_H_bit_reversed", bit_reversed)
add_cand("x_H_hi", hi)
add_cand("x_H_lo", lo)
add_cand("hi_xor_lo", hi ^ lo)
add_cand("hi_plus_lo", hi + lo)
add_cand("hi_minus_lo", hi - lo)
add_cand("hi_times_lo", hi * lo)
add_cand("chunk8_xor_fold", chunk_xor)
add_cand("body_byte_sum", sum(x_bytes))
add_cand("positions_be", pos_be)
add_cand("positions_le", pos_le)
add_cand("codepoints_3byte_be", int.from_bytes(cp_concat, "big"))
add_cand("codepoints_utf8_be", int.from_bytes(utf8_concat, "big"))
add_cand("codepoints_utf8_le", int.from_bytes(utf8_concat, "little"))
for zname, zval in Z_LIST:
    add_cand("z_" + zname, zval)
    add_cand("x_H_xor_z_" + zname, X_H ^ zval)
    add_cand("x_H_plus_z_" + zname, X_H + zval)
    add_cand("x_H_minus_z_" + zname, X_H - zval)
print("scalar_candidates=" + str(len(CANDS)))

# Direct scalar equalities x_H vs structured expressions in r, s, z.
eq_scalar_checked = 0
eq_scalar_true = 0
exprs = (
    ("r", R_VAL), ("s", S_VAL), ("r_plus_s", (R_VAL + S_VAL) % N),
    ("r_minus_s", (R_VAL - S_VAL) % N), ("r_times_s", R_VAL * S_VAL % N),
    ("r_over_s", R_VAL * oracle.inv(S_VAL, N) % N),
    ("s_over_r", S_VAL * oracle.inv(R_VAL, N) % N),
    ("r_sq", R_VAL * R_VAL % N), ("s_sq", S_VAL * S_VAL % N),
    ("r_inv", oracle.inv(R_VAL, N)), ("s_inv", oracle.inv(S_VAL, N)),
    ("neg_r", (-R_VAL) % N), ("neg_s", (-S_VAL) % N),
)
for ename, eval_ in exprs:
    eq_scalar_checked += 1
    if X_H % N == eval_:
        eq_scalar_true += 1
        print("scalar_equality_true x_H_eq=" + ename)
for zname, zval in Z_LIST:
    for ename, eval_ in (("z", zval % N),
                         ("z_plus_r", (zval + R_VAL) % N),
                         ("z_minus_r", (zval - R_VAL) % N),
                         ("z_plus_s", (zval + S_VAL) % N)):
        eq_scalar_checked += 1
        if X_H % N == eval_:
            eq_scalar_true += 1
            print("scalar_equality_true x_H_eq=" + ename + " z=" + zname)
# Small-coefficient linear relation a*x_H + b*r + c*s == 0 (mod n).
lin_checked = 0
lin_true = 0
for a in range(-8, 9):
    for b in range(-8, 9):
        for c in range(-8, 9):
            if a == 0 and b == 0 and c == 0:
                continue
            lin_checked += 1
            if (a * X_H + b * R_VAL + c * S_VAL) % N == 0:
                lin_true += 1
                print("linear_relation_true a=" + str(a) + " b=" + str(b)
                      + " c=" + str(c))
print("scalar_equalities_checked=" + str(eq_scalar_checked)
      + " true=" + str(eq_scalar_true))
print("linear_xH_r_s_checked=" + str(lin_checked) + " true=" + str(lin_true))
NOTABLE += eq_scalar_true + lin_true

# Oracle-test every candidate as d / k / h / log(R); derive d from
# candidate-as-k for each z variant via point arithmetic.
z_points = []
for zname, zval in Z_LIST:
    z_points.append(counted_mul(zval * r_inv % N))
s_over_r = S_VAL * r_inv % N
cand_checked = 0
derived_checked = 0
for cname, cval in CANDS:
    pt = counted_mul(cval)
    cand_checked += 1
    if pt == Q:
        note_hit()
    if pt is not None and pt[0] % N == R_VAL:
        note_hit()
    if pt == H:
        NOTABLE += 1
        print("candidate_generates_H name=" + cname)
    if pt == R_PT or pt == neg(R_PT):
        note_hit()
    base = counted_mul(s_over_r, pt)
    for zp in z_points:
        derived_checked += 1
        if sub(base, zp) == Q:
            note_hit()
print("candidates_oracle_checked=" + str(cand_checked)
      + " derived_d_checked=" + str(derived_checked))

# --------------------------------------- 4. small-shift commitment check
D_LIST = (
    ("H_minus_Q", sub(H, Q)),
    ("H_plus_Q", oracle.add(H, Q)),
    ("H_minus_R", sub(H, R_PT)),
    ("H_plus_R", oracle.add(H, R_PT)),
    ("twoH_minus_Q", sub(MULT["H"][2], Q)),
    ("twoH_minus_R", sub(MULT["H"][2], R_PT)),
    ("H_minus_twoQ", sub(H, MULT["Q"][2])),
    ("H_minus_twoR", sub(H, MULT["R"][2])),
)
shift_checked = 0
shift_notable = 0
for base_label, base_pt in (("G", G), ("Q", Q), ("R", R_PT), ("H", H)):
    table = {}
    cur = None
    table[None] = 0
    for i in range(1, 513):
        cur = oracle.add(cur, base_pt)
        table[cur] = i
    cur = None
    for i in range(-1, -513, -1):
        cur = oracle.add(cur, neg(base_pt))
        table[cur] = i
    for dname, dpt in D_LIST:
        shift_checked += 1
        if dpt in table:
            shift_notable += 1
            print("notable_shift D=" + dname + " base=" + base_label
                  + " c=" + str(table[dpt]))
print("small_shift_checked=" + str(shift_checked)
      + " small_shift_range=-512..512 notable=" + str(shift_notable))
NOTABLE += shift_notable

# ------------------------------------------ 5. perturbation sensitivity
# 5a. Single low-byte substitutions: +1, -1, xor 1, set 00, set FF.
byte_variants = []
for i in range(32):
    orig = BODY[i]
    for newb in ((orig + 1) & 0xFF, (orig - 1) & 0xFF, orig ^ 1, 0, 0xFF):
        if newb == orig:
            continue
        mut = bytearray(BODY)
        mut[i] = newb
        byte_variants.append(bytes(mut))
byte_on_curve = 0
byte_x_is_r = 0
byte_x_is_target = 0
bit_flips_total = 0
for mut in byte_variants:
    xv = int.from_bytes(mut, "big")
    if on_curve_x(xv):
        byte_on_curve += 1
    if xv % N == R_VAL:
        byte_x_is_r += 1
    if xv == Q[0]:
        byte_x_is_target += 1
    bit_flips_total += bin(int.from_bytes(mut, "big") ^ X_H).count("1")
print("perturb_byte_variants=" + str(len(byte_variants))
      + " on_curve=" + str(byte_on_curve)
      + " x_eq_r=" + str(byte_x_is_r)
      + " x_eq_target=" + str(byte_x_is_target))
print("perturb_byte_bit_flips_total=" + str(bit_flips_total)
      + " bytes_changed_per_variant=1")

# 5b. Skin-tone changes: tone codepoints 1F3FB..1F3FF, low bytes FB..FF.
tone_variants = []
tone_sites = 0
flat_cps = [cp for _p, cps in SELECTED for cp in cps]
for i, cp in enumerate(flat_cps):
    if 0x1F3FB <= cp <= 0x1F3FF:
        tone_sites += 1
        for alt in range(0x1F3FB, 0x1F400):
            if alt == cp:
                continue
            mut = bytearray(BODY)
            mut[i] = alt & 0xFF
            tone_variants.append(bytes(mut))
tone_on_curve = 0
for mut in tone_variants:
    if on_curve_x(int.from_bytes(mut, "big")):
        tone_on_curve += 1
print("perturb_tone_sites=" + str(tone_sites)
      + " tone_variants=" + str(len(tone_variants))
      + " on_curve=" + str(tone_on_curve))

# 5c. Modifier removal / insertion: length fragility.
MODIFIERS = {0x200D, 0xFE0F, 0x2640, 0x2642, 0x27A1}
removal_variants = 0
removal_padleft_on_curve = 0
removal_padright_on_curve = 0
removal_suffix_shift_bytes = 0
for i, cp in enumerate(flat_cps):
    if cp in MODIFIERS or 0x1F3FB <= cp <= 0x1F3FF:
        removal_variants += 1
        short = BODY[:i] + BODY[i + 1:]
        if on_curve_x(int.from_bytes(b"\x00" + short, "big")):
            removal_padleft_on_curve += 1
        if on_curve_x(int.from_bytes(short + b"\x00", "big")):
            removal_padright_on_curve += 1
        padded = b"\x00" + short
        removal_suffix_shift_bytes += sum(
            1 for j in range(32) if padded[j] != BODY[j])
print("perturb_modifier_removals=" + str(removal_variants)
      + " resulting_body_bytes=31"
      + " padleft_on_curve=" + str(removal_padleft_on_curve)
      + " padright_on_curve=" + str(removal_padright_on_curve)
      + " padleft_bytes_differing_total=" + str(removal_suffix_shift_bytes))

insertion_variants = 0
insertion_first32_on_curve = 0
offset = 0
for _pos, cps in SELECTED:
    offset += len(cps)
    long_body = BODY[:offset] + b"\x0f" + BODY[offset:]
    insertion_variants += 1
    if on_curve_x(int.from_bytes(long_body[:32], "big")):
        insertion_first32_on_curve += 1
print("perturb_vs16_insertions=" + str(insertion_variants)
      + " resulting_body_bytes=33"
      + " first32_on_curve=" + str(insertion_first32_on_curve))

# 5d. Emoji-block reorder / replacement.
blocks = [bytes(cp & 0xFF for cp in cps) for _p, cps in SELECTED]
reorder_variants = []
for i in range(8):
    swapped = list(blocks)
    swapped[i], swapped[i + 1] = swapped[i + 1], swapped[i]
    reorder_variants.append(b"".join(swapped))
reorder_variants.append(b"".join(reversed(blocks)))
reorder_len32 = 0
reorder_on_curve = 0
reorder_bytes_differing = []
for mut in reorder_variants:
    if len(mut) == 32:
        reorder_len32 += 1
        if on_curve_x(int.from_bytes(mut, "big")):
            reorder_on_curve += 1
        reorder_bytes_differing.append(
            sum(1 for j in range(32) if mut[j] != BODY[j]))
print("perturb_block_reorders=" + str(len(reorder_variants))
      + " len32=" + str(reorder_len32)
      + " on_curve=" + str(reorder_on_curve)
      + " bytes_differing_min=" + str(min(reorder_bytes_differing))
      + " bytes_differing_max=" + str(max(reorder_bytes_differing)))

replace_variants = 0
replace_len32 = 0
replace_on_curve = 0
for i in range(9):
    for j in range(9):
        if i == j:
            continue
        replaced = list(blocks)
        replaced[i] = blocks[j]
        mut = b"".join(replaced)
        replace_variants += 1
        if len(mut) == 32:
            replace_len32 += 1
            if on_curve_x(int.from_bytes(mut, "big")):
                replace_on_curve += 1
print("perturb_block_replacements=" + str(replace_variants)
      + " len32=" + str(replace_len32)
      + " on_curve=" + str(replace_on_curve))

# 5e. Oracle-test perturbed x values (byte + tone variants) as d / k.
perturbed_scalars = set()
for mut in byte_variants + tone_variants:
    perturbed_scalars.add(int.from_bytes(mut, "big") % N)
perturbed_checked = 0
for cval in sorted(perturbed_scalars):
    if cval == 0:
        continue
    pt = counted_mul(cval)
    perturbed_checked += 1
    if pt == Q:
        note_hit()
    if pt is not None and pt[0] % N == R_VAL:
        note_hit()
print("perturb_scalars_oracle_checked=" + str(perturbed_checked))

# Byte-pattern census of the body (structure vs randomness).
distinct = len(set(BODY))
modifier_bytes = sum(1 for b in BODY if b in (0x0D, 0x0F, 0x40, 0x08))
tone_bytes = sum(1 for b in BODY if 0xFB <= b <= 0xFF)
print("body_distinct_bytes=" + str(distinct)
      + " modifier_low_bytes=" + str(modifier_bytes)
      + " tone_low_bytes=" + str(tone_bytes)
      + " body_byte_sum=" + str(sum(BODY))
      + " positions_sum=" + str(sum(positions)))

print("scalar_multiplications=" + str(MUL_COUNT))
print("notable_relations=" + str(NOTABLE))
print("hits=" + str(HITS))
