#!/usr/bin/env python3
"""Seat 051: H y-coordinate scalars (Phy Challenge, Batch 06).

Proven input (seat 003): the sel9 low-byte reading reproduces
H = 031dffd7...0d080f byte-for-byte; the s bytes
5b 89 0b 29 2b a1 ab d9 b1, read as 1-based positions and sorted
ascending (11, 41, 43, 91, 137, 161, 171, 177, 217, all arm A),
select the emojis whose codepoint low bytes form H's body. H is
on-curve. Batches 01-05 closed with hits = 0.

Hypothesis: the author derived the nonce k (or d directly) from
the y-coordinate of H or of a point built from H by a cheap
operation -- a doubling, a small multiple, or a sum/difference
with Q (target pubkey point) or R (signature point, both y
parities) -- possibly after a byte-level transform (reversal,
XOR with x, halves) or a field transform (x +- y, x*y, ratios,
inverses, squares), in mod-n or mod-p arithmetic. That fits the
author's "smart approach, ~4 ms, no hashing" shape: decompress
H, do a handful of point ops, read a coordinate.

Overlap honesty: seat 045 already tested plain x/y of t*H for
t in 2..24 and powers of two, and x/y of a*H+b*Q+c*R for
a, b, c in -8..8. Plain x/y registrations here therefore partly
re-cover 045 ground; they are kept because the transform closure
below is applied uniformly and dedup is within-seat only. The
new ground is: (a) the 31 non-plain transforms per point
(reversals, XOR, ratios, inverses, squares, halves, swapped
halves, mod-p variants), (b) x/y of i*H for i in 25..64
non-powers of two, (c) combos with a in {16, 32, 64} and
b, c in -2..2 under all transforms, (d) R with odd y.

Point instances by construction (182):
  base            H                                            1
  doubling        2^i * H, i = 1..16                         16
  small_multiple  i * H, i = 2..64                           63
  sumdiff         H +- Q, H +- R_even, H +- R_odd             6
  combo           a*H + b*Q + c*R_even, a in {1,16,32,64},
                  b, c in -2..2, minus (1,0,0) and the three
                  (a,0,0) pure multiples                      96

Each point instance yields 33 scalar transforms (see transforms
below), so 182 * 33 = 6006 registrations assuming no combo
lands on infinity (counted and printed if one does). Scalars
are deduplicated on the canonical representative
min(v mod n, n - v mod n): one mul_jac then serves both signs,
because x(v*G) mod n == r is sign-invariant (the z-free k test)
and the d test checks both v*G and -v*G against the target
pubkey. Known duplicate registrations (neg_y vs y, doublings
inside small multiples, R_odd sums duplicating R_even
differences, combo corners duplicating sumdiff) are absorbed
by that dedup; unique count is printed, not asserted.

LAW: a hit prints HIT + family only -- never the scalar, never
the coefficient/index that produced it, never a WIF.
Deterministic, pure stdlib, exit 0 on a clean negative.
No local execution was performed (CI-only law).
"""
import csv
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
sys.path.insert(0, os.path.join(ROOT, "tools"))
import oracle  # noqa: E402

START = time.time()
P, N = oracle.P, oracle.N
HEADER, R_VAL, S_VAL = oracle.decode_signature()
TARGET = oracle.TARGET_PUBKEY
S_BYTES = list(S_VAL.to_bytes(9, "big"))
SEL = sorted(S_BYTES)
H_BYTES = bytes.fromhex(
    "031dffd7ff0d400f0afcc3fdcefc0d400"
    "f0da10f3a390f77ff0d400f68fe0d080f")
H_BODY = H_BYTES[1:]
MASK128 = (1 << 128) - 1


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


def low_bytes(rows):
    return bytes(cp & 0xFF for r in rows for cp in r[2])


H_PT = oracle.decompress(H_BYTES)
Q_PT = oracle.decompress(TARGET)
R_EVEN = oracle.decompress(bytes([2]) + R_VAL.to_bytes(32, "big"))
R_ODD = oracle.decompress(bytes([3]) + R_VAL.to_bytes(32, "big"))


def controls():
    assert HEADER == 39
    assert S_BYTES == [0x5B, 0x89, 0x0B, 0x29, 0x2B,
                       0xA1, 0xAB, 0xD9, 0xB1]
    assert SEL == [11, 41, 43, 91, 137, 161, 171, 177, 217]
    assert all(b % 2 == 1 for b in S_BYTES)
    assert all(BY_POS[p][1] == "A" for p in SEL)
    assert len(H_BYTES) == 33 and len(H_BODY) == 32
    # sel9 body == H body, byte-for-byte (seat 003 anchor).
    assert low_bytes([BY_POS[p] for p in SEL]) == H_BODY
    # H on-curve and round-trips through compress/decompress.
    hx, hy = H_PT
    assert (hy * hy - (pow(hx, 3, P) + 7)) % P == 0
    assert oracle.compress(H_PT) == H_BYTES
    assert oracle.compress(Q_PT) == TARGET
    assert R_EVEN[0] == R_VAL and R_EVEN[1] % 2 == 0
    assert R_ODD[0] == R_VAL and R_ODD[1] == P - R_EVEN[1]
    assert oracle.mul_jac(1) == oracle.G
    assert oracle.mul_jac(2, point=H_PT) == oracle.add(H_PT, H_PT)
    # Synthetic positive control of the detection logic: scalar 1
    # must hit its own r-value (G.x mod n) and its own pubkey.
    g_pt = oracle.mul_jac(1)
    assert g_pt[0] % N == oracle.G[0] % N
    assert oracle.compress(g_pt) == oracle.compress(oracle.G)
    assert oracle.compress(g_pt) != TARGET


# --- candidate registration and checking -----------------------------

SEEN = set()
STATS = {
    "generated": 0,
    "unique": 0,
    "duplicates": 0,
    "zero_skipped": 0,
    "infinity_points": 0,
    "hits_k": 0,
    "hits_d": 0,
    "hits": 0,
}
BY_POINT_FAMILY = {}
BY_TRANSFORM = {}


def bump(table, key):
    table[key] = table.get(key, 0) + 1


def register(value, point_family, transform_name):
    STATS["generated"] += 1
    bump(BY_POINT_FAMILY, point_family)
    bump(BY_TRANSFORM, transform_name)
    v = value % N
    if v == 0:
        STATS["zero_skipped"] += 1
        return
    canon = v if v <= N - v else N - v
    if canon in SEEN:
        STATS["duplicates"] += 1
        return
    SEEN.add(canon)
    STATS["unique"] += 1
    pt = oracle.mul_jac(canon)
    if pt is None:
        return
    k_hit = (pt[0] % N == R_VAL)
    neg_pt = (pt[0], (P - pt[1]) % P)
    d_hit = (oracle.compress(pt) == TARGET
             or oracle.compress(neg_pt) == TARGET)
    if k_hit:
        STATS["hits_k"] += 1
    if d_hit:
        STATS["hits_d"] += 1
    if k_hit or d_hit:
        STATS["hits"] += 1
        print("HIT family=%s:%s k=%s d=%s"
              % (point_family, transform_name, k_hit, d_hit))


def rev32(v):
    return int.from_bytes((v % (1 << 256)).to_bytes(32, "big"),
                          "little")


def inv_or_zero(v, mod):
    v %= mod
    if v == 0:
        return 0
    return pow(v, -1, mod)


def transforms(pt):
    """33 scalar transforms of a point's coordinates."""
    x, y = pt
    xor = x ^ y
    xpy_p = (x + y) % P
    xmy_p = (x - y) % P
    xy_p = (x * y) % P
    return [
        ("x", x),
        ("y", y),
        ("neg_y", (-y) % N),
        ("x_plus_y_mod_n", (x + y) % N),
        ("x_minus_y_mod_n", (x - y) % N),
        ("x_plus_y_mod_p", xpy_p),
        ("x_minus_y_mod_p", xmy_p),
        ("x_xor_y", xor),
        ("x_times_y_mod_n", (x * y) % N),
        ("x_times_y_mod_p", xy_p),
        ("y_over_x_mod_n", y * inv_or_zero(x, N) % N),
        ("x_over_y_mod_n", x * inv_or_zero(y, N) % N),
        ("y_over_x_mod_p", y * inv_or_zero(x, P) % P),
        ("x_over_y_mod_p", x * inv_or_zero(y, P) % P),
        ("inv_y_mod_n", inv_or_zero(y, N)),
        ("inv_y_mod_p", inv_or_zero(y, P)),
        ("inv_x_mod_n", inv_or_zero(x, N)),
        ("inv_x_mod_p", inv_or_zero(x, P)),
        ("rev_x", rev32(x)),
        ("rev_y", rev32(y)),
        ("rev_x_xor_y", rev32(xor)),
        ("rev_x_plus_y_mod_p", rev32(xpy_p)),
        ("rev_x_minus_y_mod_p", rev32(xmy_p)),
        ("rev_x_times_y_mod_p", rev32(xy_p)),
        ("y_squared_mod_p", (y * y) % P),
        ("y_squared_mod_n", (y * y) % N),
        ("x_squared_mod_p", (x * x) % P),
        ("y_high128", y >> 128),
        ("y_low128", y & MASK128),
        ("x_high128", x >> 128),
        ("x_low128", x & MASK128),
        ("y_swap_halves", ((y & MASK128) << 128) | (y >> 128)),
        ("x_swap_halves", ((x & MASK128) << 128) | (x >> 128)),
    ]


def register_point(pt, point_family):
    if pt is None:
        STATS["infinity_points"] += 1
        return
    for transform_name, value in transforms(pt):
        register(value, point_family, transform_name)


def neg(pt):
    return (pt[0], (P - pt[1]) % P)


def main():
    controls()

    # base: H itself.
    register_point(H_PT, "base")

    # doublings: 2^i * H for i = 1..16, iterated.
    pt = H_PT
    for _i in range(1, 17):
        pt = oracle.add(pt, pt)
        register_point(pt, "doubling")

    # small multiples: i * H for i = 2..64, iterated addition.
    pt = H_PT
    for _i in range(2, 65):
        pt = oracle.add(pt, H_PT)
        register_point(pt, "small_multiple")

    # sums/differences with Q and with R at both y parities.
    for other in (Q_PT, R_EVEN, R_ODD):
        register_point(oracle.add(H_PT, other), "sumdiff")
        register_point(oracle.add(H_PT, neg(other)), "sumdiff")

    # bounded combos a*H + b*Q + c*R_even. Precompute the three
    # summand tables once; coefficient 0 contributes infinity,
    # which oracle.add treats as identity.
    a_vals = [1, 16, 32, 64]
    bc_vals = [-2, -1, 0, 1, 2]
    a_pts = dict((a, oracle.mul_jac(a, point=H_PT)) for a in a_vals)
    b_pts = dict((b, oracle.mul_jac(b % N, point=Q_PT))
                 for b in bc_vals)
    c_pts = dict((c, oracle.mul_jac(c % N, point=R_EVEN))
                 for c in bc_vals)
    for a in a_vals:
        for b in bc_vals:
            for c in bc_vals:
                if b == 0 and c == 0:
                    # (1,0,0) is base H; (16/32/64,0,0) are small
                    # multiples / doublings already registered.
                    continue
                combo = oracle.add(oracle.add(a_pts[a], b_pts[b]),
                                   c_pts[c])
                register_point(combo, "combo")

    for name in sorted(BY_POINT_FAMILY):
        print("point_family %s generated=%d"
              % (name, BY_POINT_FAMILY[name]))
    for name in sorted(BY_TRANSFORM):
        print("transform %s generated=%d" % (name, BY_TRANSFORM[name]))
    print("generated=%d unique=%d duplicates=%d zero_skipped=%d "
          "infinity_points=%d"
          % (STATS["generated"], STATS["unique"],
             STATS["duplicates"], STATS["zero_skipped"],
             STATS["infinity_points"]))
    print("hits_k=%d hits_d=%d hits=%d"
          % (STATS["hits_k"], STATS["hits_d"], STATS["hits"]))
    print("elapsed=%.2fs" % (time.time() - START))
    if STATS["hits"] == 0:
        print("verdict: negative -- no H y-coordinate scalar in "
              "this closure is k or d")
    return 0


if __name__ == "__main__":
    sys.exit(main())
