#!/usr/bin/env python3
"""Seat 001: backward-construction signature algebra.

Equation: s = k^-1 (z + r d) mod n, with r = x(k G) mod n.
Rearranged: d = (s k - z) r^-1 mod n;  k = (z + r d) s^-1 mod n;
            z = s k - r d mod n.

This script tests structured candidate scalars (from published constants
only) three ways, reusing points so the scalar-multiplication count stays
bounded:
  1. candidate as d directly:  candidate*G == target pubkey?
  2. candidate as k (nonce):   x(candidate*G) mod n == r?  (z-independent)
     plus candidate*G == R point / == community-claim point comparisons.
  3. candidate as k, derive d for each of the 5 documented z variants:
     d_z*G = (s*k*r^-1)*G - (z*r^-1)*G, compared to the target.
     One extra multiplication per candidate plus one affine add per z.

LAW: a hitting scalar is never printed. Only HIT / hits=0 and counts.
Deterministic, pure stdlib, bounded. Designed counts (see FINDINGS.md):
923 candidates, 8307 candidate comparisons, 1854 scalar multiplications
(1853 if the community-claim point is not on the curve).
"""
import os
import sys
from decimal import Decimal, getcontext

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "tools"))
import oracle  # noqa: E402

N = oracle.N
P = oracle.P
HEADER, R_VAL, S_VAL = oracle.decode_signature()
RECID = HEADER - 39
TARGET = oracle.TARGET_PUBKEY
TARGET_X = int.from_bytes(TARGET[1:], "big")
CLAIM_BYTES = bytes.fromhex(oracle.PUZZLE["community_point_claim"])
CLAIM_X = int.from_bytes(CLAIM_BYTES[1:], "big")

getcontext().prec = 90
PHI = (Decimal(1) + Decimal(5).sqrt()) / Decimal(2)
ALPHAS = [("phi", PHI), ("2-phi", Decimal(2) - PHI)]

MUL_COUNT = 0
HITS = 0
NOTABLE_CLAIM = 0


def counted_mul(scalar, point=oracle.G):
    global MUL_COUNT
    MUL_COUNT += 1
    return oracle.mul_jac(scalar % N, point)


def note_hit():
    global HITS
    HITS += 1


# ---------------------------------------------------------------- structure

def probable_prime(value):
    """Miller-Rabin, first 12 prime bases. Probable-prime label only."""
    if value < 2:
        return False
    small = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37]
    for prime in small:
        if value % prime == 0:
            return value == prime
    d_odd = value - 1
    rounds = 0
    while d_odd % 2 == 0:
        d_odd //= 2
        rounds += 1
    for base in small:
        x = pow(base, d_odd, value)
        if x in (1, value - 1):
            continue
        for _ in range(rounds - 1):
            x = x * x % value
            if x == value - 1:
                break
        else:
            return False
    return True


def cf_terms(num, den, count):
    terms = []
    while den and len(terms) < count:
        q, rem = divmod(num, den)
        terms.append(q)
        num, den = den, rem
    return terms


def convergents(num, den, count):
    """First `count` convergents (p, q); pad with the last if it ends."""
    out = []
    p_prev, p_cur = 0, 1
    q_prev, q_cur = 1, 0
    a, b = num, den
    while b and len(out) < count:
        term, rem = divmod(a, b)
        p_prev, p_cur = p_cur, term * p_cur + p_prev
        q_prev, q_cur = q_cur, term * q_cur + q_prev
        out.append((p_cur, q_cur))
        a, b = b, rem
    while len(out) < count:
        out.append(out[-1])
    return out


def r_point():
    """R from r/recid: x = r + (recid//2)*n, y parity = recid bit."""
    x = R_VAL + (RECID // 2) * N
    y2 = (pow(x, 3, P) + 7) % P
    y = pow(y2, (P + 1) // 4, P)
    on_curve = (y * y) % P == y2
    if (y & 1) != (RECID & 1):
        y = P - y
    return (x, y), on_curve


def structural_checks(z_points, r_pt):
    s_bytes = S_VAL.to_bytes(9, "big")
    r_bytes = R_VAL.to_bytes(32, "big")
    print(f"header={HEADER} recid={RECID}")
    print(f"r_bit_length={R_VAL.bit_length()} s_bit_length={S_VAL.bit_length()}")
    print(f"s_leading_zero_bytes={len(S_VAL.to_bytes(32, 'big')) - 9} "
          f"s_significant_bytes=9 s_below_half_n={S_VAL < N // 2}")
    s_xor = 0
    for byte in s_bytes:
        s_xor ^= byte
    print(f"s_byte_sum={sum(s_bytes)} s_byte_xor={s_xor} "
          f"s_distinct_bytes={len(set(s_bytes))}")
    print(f"r_byte_sum={sum(r_bytes)} r_distinct_bytes={len(set(r_bytes))}")
    print(f"s_probable_prime_12base={probable_prime(S_VAL)} "
          f"r_probable_prime_12base={probable_prime(R_VAL)}")
    print(f"s_over_2pow72_float={S_VAL / (1 << 72)!r}")
    print(f"cf_s_over_2pow72_first16={cf_terms(S_VAL, 1 << 72, 16)}")
    print(f"cf_r_over_n_first16={cf_terms(R_VAL, N, 16)}")

    _, r_on_curve = r_point()
    print(f"R_on_curve={r_on_curve} R_x_equals_r={r_pt[0] == R_VAL} "
          f"R_y_even={r_pt[1] % 2 == 0}")

    # Recovery per documented z variant: Q = r^-1 (s R - z G).
    # (s*r^-1)*R is one multiplication; z-points are (z*r^-1)*G.
    a_point = counted_mul(S_VAL * oracle.inv(R_VAL, N) % N, r_pt)
    recovery_matches = 0
    for z_point in z_points:
        neg = None if z_point is None else (z_point[0], P - z_point[1])
        q_point = oracle.add(a_point, neg)
        if q_point is not None and oracle.compress(q_point) == TARGET:
            recovery_matches += 1  # z layout found; not a key hit by itself
    print(f"z_variants={len(z_points)} recovery_target_matches={recovery_matches}")

    # Community point claim (UNCONFIRMED): on curve? equals R / target?
    # Substituting it for R in recovery, per z variant.
    try:
        claim_point = oracle.decompress(CLAIM_BYTES)
        claim_on_curve = True
    except AssertionError:
        claim_point = None
        claim_on_curve = False
    print(f"claim_point_on_curve={claim_on_curve} "
          f"claim_x_mod_n_equals_r={CLAIM_X % N == R_VAL} "
          f"claim_equals_target={CLAIM_BYTES == TARGET}")
    claim_recovery_matches = 0
    claim_recovery_tried = 0
    if claim_on_curve:
        print(f"claim_equals_R={claim_point == r_pt}")
        claim_scaled = counted_mul(S_VAL * oracle.inv(R_VAL, N) % N, claim_point)
        for z_point in z_points:
            claim_recovery_tried += 1
            neg = None if z_point is None else (z_point[0], P - z_point[1])
            q_point = oracle.add(claim_scaled, neg)
            if q_point is not None and oracle.compress(q_point) == TARGET:
                claim_recovery_matches += 1  # notable relation, not a key hit
    print(f"claim_as_R_recovery_tried={claim_recovery_tried} "
          f"claim_as_R_recovery_matches={claim_recovery_matches}")

    # Synthetic roundtrip: the three rearrangements are implemented right.
    d_syn, k_syn, z_syn = 1234567, 7654321, 987654321
    r_syn = counted_mul(k_syn)[0] % N
    s_syn = (z_syn + r_syn * d_syn) * oracle.inv(k_syn, N) % N
    d_rec = (s_syn * k_syn - z_syn) * oracle.inv(r_syn, N) % N
    k_rec = (z_syn + r_syn * d_syn) * oracle.inv(s_syn, N) % N
    z_rec = (s_syn * k_syn - r_syn * d_syn) % N
    print(f"synthetic_d_recovered={d_rec == d_syn} "
          f"synthetic_k_recovered={k_rec == k_syn} "
          f"synthetic_z_recovered={z_rec == z_syn}")

    # Is s (or r, or target x) a phi-fractional floor with small index?
    # floor(frac(n*alpha) * 2^m) for m in {71, 72} vs s; full 256-bit
    # scaled fraction vs r and vs target x. n = 1..100000, 2 alphas.
    # Alpha is scaled at 2^256 with 90-digit Decimal; boundary error is
    # far below one unit at these n, so an exact match would be real.
    mask = (1 << 256) - 1
    phi_search_iterations = 0
    phi_search_comparisons = 0
    phi_search_matches = 0
    for _name, alpha in ALPHAS:
        alpha_scaled = int((alpha % 1) * Decimal(1 << 256))
        cur = 0
        for _n in range(1, 100001):
            cur = (cur + alpha_scaled) & mask
            phi_search_iterations += 1
            phi_search_comparisons += 4
            if (cur >> 185) == S_VAL:
                phi_search_matches += 1
            if (cur >> 184) == S_VAL:
                phi_search_matches += 1
            if cur == R_VAL:
                phi_search_matches += 1
            if cur == TARGET_X:
                phi_search_matches += 1
    print(f"phi_floor_search_iterations={phi_search_iterations} "
          f"phi_floor_search_comparisons={phi_search_comparisons} "
          f"phi_floor_search_matches={phi_search_matches}")

    # Closest phi-fraction to s/2^72 among n = 1..256 (both alphas).
    target_scaled = S_VAL << 184
    best = None
    best_comparisons = 0
    for name, alpha in ALPHAS:
        alpha_scaled = int((alpha % 1) * Decimal(1 << 256))
        cur = 0
        for n_idx in range(1, 257):
            cur = (cur + alpha_scaled) & mask
            best_comparisons += 1
            diff = abs(cur - target_scaled)
            diff = min(diff, (1 << 256) - diff)
            if best is None or diff < best[0]:
                best = (diff, name, n_idx)
    print(f"phi_closest_to_s_comparisons={best_comparisons} "
          f"phi_closest_alpha={best[1]} phi_closest_n={best[2]} "
          f"phi_closest_diff_bit_length={best[0].bit_length()} "
          f"(256 = no closeness, smaller = closer)")


# ---------------------------------------------------------------- candidates

def nibble_swap(data):
    return bytes(((b & 0x0F) << 4) | (b >> 4) for b in data)


def bit_reverse(data):
    return bytes(int(f"{b:08b}"[::-1], 2) for b in data)


def rotate(data, shift):
    shift %= len(data)
    return data[shift:] + data[:shift]


def tile32(data):
    reps = (32 + len(data) - 1) // len(data)
    return (data * reps)[:32]


def candidate_categories():
    s_bytes = S_VAL.to_bytes(9, "big")
    r_bytes = R_VAL.to_bytes(32, "big")
    inv_s = oracle.inv(S_VAL, N)
    inv_r = oracle.inv(R_VAL, N)
    cats = []

    cats.append(("constants_algebra", [
        S_VAL, R_VAL, inv_s, inv_r,
        R_VAL * inv_s % N, S_VAL * inv_r % N,
        N - S_VAL, N - R_VAL,
        (R_VAL + S_VAL) % N, (R_VAL - S_VAL) % N, (S_VAL - R_VAL) % N,
        R_VAL * S_VAL % N, S_VAL * S_VAL % N, R_VAL * R_VAL % N,
    ]))  # 14

    cats.append(("small_dates_prize", [
        1, 2, 3, 8, 9, 17, 23, 32, 39, 64, 128, 256, 512, 1024, 2048,
        8000, 800000, 2022, 2026, 60605,
        20260605, 20260621, 20260729, 20260813, 20260915, 20261118,
    ]))  # 26

    s_orders = []
    for shift in range(9):
        s_orders.append(int.from_bytes(rotate(s_bytes, shift), "big"))
    for shift in range(9):
        s_orders.append(int.from_bytes(rotate(s_bytes[::-1], shift), "big"))
    s_orders.append(int.from_bytes(nibble_swap(s_bytes), "big"))
    s_orders.append(int.from_bytes(bit_reverse(s_bytes), "big"))
    s_orders.append(int.from_bytes(tile32(s_bytes), "big"))
    s_orders.append(int.from_bytes(tile32(s_bytes), "little"))
    for shift in (8, 16, 32, 64, 96, 128, 160, 184):
        s_orders.append((S_VAL << shift) % N)
    cats.append(("s_bytes_orders", s_orders))  # 9+9+1+1+1+1+8 = 30

    r_orders = [
        R_VAL,
        int.from_bytes(r_bytes, "little"),
        int.from_bytes(nibble_swap(r_bytes), "big"),
        int.from_bytes(bit_reverse(r_bytes), "big"),
    ]
    for shift in (1, 8, 9, 16, 23, 31):
        r_orders.append(int.from_bytes(rotate(r_bytes, shift), "big"))
    for shift in (1, 8, 9, 16, 23, 31):
        r_orders.append(int.from_bytes(rotate(r_bytes[::-1], shift), "big"))
    hi = int.from_bytes(r_bytes[:16], "big")
    lo = int.from_bytes(r_bytes[16:], "big")
    r_orders.extend([hi, lo, hi ^ lo, (hi + lo) % N, hi * lo % N])
    cats.append(("r_bytes_orders", r_orders))  # 4+6+6+5 = 21

    phi_candidates = []
    for _name, alpha in ALPHAS:
        for n_idx in range(1, 65):
            frac = (Decimal(n_idx) * alpha) % 1
            for m_bits in (32, 64, 72, 128, 256):
                phi_candidates.append(int(frac * Decimal(1 << m_bits)) % N)
    cats.append(("phi_fractional", phi_candidates))  # 2*64*5 = 640

    phrases = [
        "kTimesG", "Phy Challenge", "phy", "phyllotaxis", "fractional",
        "modular values", "spacestamps", "phylo-based proof-of-equivalence",
        "proof-of-equivalence", "minimal structure", "no hashing",
        "no loose ends", "inside-out", "inside out",
        "prevent private key recovery", "carefully measuring",
        "gvonys fhelucrM kbZ", "This is a hint.", "2026/06/05", "Bitcoin",
    ]
    ascii_candidates = []
    for phrase in phrases:
        raw = phrase.encode()
        ascii_candidates.append(int.from_bytes(raw, "big") % N)
        ascii_candidates.append(int.from_bytes(raw, "little") % N)
        ascii_candidates.append(int.from_bytes(tile32(raw), "big") % N)
    cats.append(("ascii_phrases", ascii_candidates))  # 20*3 = 60

    cats.append(("published_points", [
        CLAIM_X, N - CLAIM_X, oracle.inv(CLAIM_X, N),
        CLAIM_X ^ R_VAL, CLAIM_X ^ S_VAL,
        (CLAIM_X + R_VAL) % N, (CLAIM_X - R_VAL) % N, (R_VAL - CLAIM_X) % N,
        TARGET_X, N - TARGET_X, oracle.inv(TARGET_X, N),
    ]))  # 8 + 3 = 11

    convergent_candidates = []
    for num, den in ((S_VAL, 1 << 72), (R_VAL, N)):
        for p_val, q_val in convergents(num, den, 10):
            convergent_candidates.append(p_val % N)
            convergent_candidates.append(q_val % N)
            convergent_candidates.append(((p_val << 128) // q_val) % N)
            convergent_candidates.append(((p_val << 256) // q_val) % N)
    cats.append(("continued_fraction_convergents",
                 convergent_candidates))  # 2*10*4 = 80

    fib = [0, 1]
    while len(fib) <= 257:
        fib.append(fib[-1] + fib[-2])
    fib_candidates = []
    for m_idx in (8, 9, 16, 23, 32, 39, 64, 128, 256):
        fib_candidates.append(fib[m_idx] % N)
        fib_candidates.append((fib[m_idx - 1] + fib[m_idx + 1]) % N)  # Lucas
    cats.append(("fibonacci_lucas", fib_candidates))  # 9*2 = 18

    chunk_candidates = []
    for i in range(3):
        chunk = s_bytes[3 * i:3 * i + 3]
        chunk_candidates.append(int.from_bytes(chunk, "big"))
        chunk_candidates.append(int.from_bytes(chunk, "little"))
    chunk_candidates.extend(s_bytes)  # 9 single bytes
    for i in range(4):
        chunk = r_bytes[8 * i:8 * i + 8]
        chunk_candidates.append(int.from_bytes(chunk, "big"))
        chunk_candidates.append(int.from_bytes(chunk, "little"))
    cats.append(("byte_chunks", chunk_candidates))  # 6+9+8 = 23

    return cats


# ---------------------------------------------------------------- main

def main():
    global NOTABLE_CLAIM
    z_values = [oracle.message_z(text) for _name, text in oracle.text_variants()]
    assert len(z_values) == 5
    inv_r = oracle.inv(R_VAL, N)
    # (z * r^-1) * G per variant: 5 multiplications, reused everywhere.
    z_points = [counted_mul(z * inv_r % N) for z in z_values]
    r_pt, _on_curve = r_point()

    structural_checks(z_points, r_pt)

    cats = candidate_categories()
    total_candidates = 0
    direct_tried = 0
    nonce_tried = 0
    claim_point_tried = 0
    r_point_tried = 0
    derived_tried = 0
    s_over_r = S_VAL * inv_r % N

    for cat_name, values in cats:
        print(f"category {cat_name} candidates={len(values)}")
        for candidate in values:
            total_candidates += 1
            cand = candidate % N
            point = counted_mul(cand)
            direct_tried += 1
            nonce_tried += 1
            claim_point_tried += 1
            r_point_tried += 1
            if point is not None:
                if oracle.compress(point) == TARGET:
                    note_hit()
                if point[0] % N == R_VAL:
                    note_hit()  # nonce hit: k found, value never printed
                if oracle.compress(point) == CLAIM_BYTES:
                    NOTABLE_CLAIM += 1
                if point == r_pt:
                    note_hit()
            # Derived d per z variant via point arithmetic:
            # d_z*G = (s*k*r^-1)*G - (z*r^-1)*G
            base_point = counted_mul(s_over_r * cand % N)
            for z_point in z_points:
                derived_tried += 1
                neg = None if z_point is None else (z_point[0], P - z_point[1])
                d_point = oracle.add(base_point, neg)
                if d_point is not None and oracle.compress(d_point) == TARGET:
                    note_hit()

    comparisons = (direct_tried + nonce_tried + claim_point_tried
                   + r_point_tried + derived_tried)
    print(f"total_candidates={total_candidates}")
    print(f"direct_d_tried={direct_tried} nonce_k_tried={nonce_tried} "
          f"claim_point_tried={claim_point_tried} r_point_tried={r_point_tried} "
          f"derived_d_tried={derived_tried}")
    print(f"candidate_comparisons={comparisons}")
    print(f"scalar_multiplications={MUL_COUNT}")
    print(f"notable_claim_point_matches={NOTABLE_CLAIM}")
    if HITS:
        print("HIT")
    else:
        print("hits=0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
