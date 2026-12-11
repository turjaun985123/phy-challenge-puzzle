#!/usr/bin/env python3
"""Seat 033 (Batch 04) -- second-channel d/z hunt (pipeline P6).

The z fork (seat 030): exact signed bytes are unrecovered after the
layout/digest/word-level dead space (seats 006/011/012/025), yet a found
k only yields d through d = r^-1 (s*k - z) mod n. Either the exact z is
recoverable from the post in an untried form, or the puzzle carries a
second channel: an assembly that is d directly, or an assembly that is
the exact z scalar (the digest value embedded, so the solver never needs
the text layout), or a split-share pair (k', z') with
r^-1 (s*k' - z') = d even though k' is not the nonce.

This seat tests all three readings over one counted pool:

  * Direct d: every unique second-channel scalar (complement / mirror /
    arm-B / sel9 / arm-A / full assemblies, plus text-derived scalars)
    checked against the target pubkey.
  * z substitute: the same pool as z_cand, crossed with a bounded set of
    leading k candidates (H body / mirror / arm / complement / full
    assemblies in the proven low-byte encoding, plus explicit H/s/r
    transforms). Derived d = r^-1 (s*k_cand - z_cand) is checked
    without materialising it per pair: d*G == Q iff
    s*(k_cand*G) - z_cand*G == r*Q, evaluated with one Jacobian
    addition per pair after precomputing k_cand*G, s*(k_cand*G),
    z_cand*G and r*Q once each.
  * k role: each k candidate also gets the z-free nonce check
    x(k_cand*G) mod n == r from its precomputed point.

A pair hit is a joint hypothesis (both halves right, or a split-share
pair); a negative does not separate which half was wrong. A z-substitute
hit additionally implies z_cand equals the true digest value mod n,
because the published signature only verifies against that digest.

Deterministic, pure stdlib, no network, exit 0. A hit prints HIT plus
role counts only: never a scalar, never a construction label.
"""
import csv
import hashlib
import os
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
    "f0da10f3a390f77ff0d400f68fe0d080f")
H_X = int.from_bytes(HEADLINE_BODY, "big")
TARGET_X = int.from_bytes(oracle.TARGET_PUBKEY[1:], "big")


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
SEL_SET = set(SEL)
COMPLEMENT = [r for r in ROWS if r[0] not in SEL_SET]
COMPLEMENT_A = [r for r in ARM_A if r[0] not in SEL_SET]


def rows_at(positions):
    return [BY_POS[p] for p in positions]


def interleave(a_rows, b_rows):
    out = []
    for i in range(max(len(a_rows), len(b_rows))):
        if i < len(a_rows):
            out.append(a_rows[i])
        if i < len(b_rows):
            out.append(b_rows[i])
    return out


MIRROR_PLUS = rows_at([p + 1 for p in SEL])
MIRROR_MINUS = rows_at([p - 1 for p in SEL])

# 18 subsets: the second-channel candidates (complement, mirror, arm B)
# plus sel9 itself and arm-A/full controls, each in draw order and,
# where the subset is small or arm-sized, reversed / s-order forms.
SUBSETS = [
    ("sel9_sorted", rows_at(SEL)),
    ("sel9_sorder", rows_at(S_BYTES)),
    ("mirror_plus_sorted", MIRROR_PLUS),
    ("mirror_plus_sorder", rows_at([b + 1 for b in S_BYTES])),
    ("mirror_minus_sorted", MIRROR_MINUS),
    ("mirror_minus_sorder", rows_at([b - 1 for b in S_BYTES])),
    ("armB", ARM_B),
    ("armB_rev", list(reversed(ARM_B))),
    ("complement247", COMPLEMENT),
    ("complement247_rev", list(reversed(COMPLEMENT))),
    ("complement_armA", COMPLEMENT_A),
    ("complement_armA_rev", list(reversed(COMPLEMENT_A))),
    ("armA", ARM_A),
    ("armA_rev", list(reversed(ARM_A))),
    ("full256", ROWS),
    ("full256_rev", list(reversed(ROWS))),
    ("sel_mirror_interleave", interleave(rows_at(SEL), MIRROR_PLUS)),
    ("sel_plus_mirror", rows_at(SEL) + MIRROR_PLUS),
]


def tone_index(cps):
    for cp in cps:
        if 0x1F3FB <= cp <= 0x1F3FF:
            return cp - 0x1F3FB + 1
    return 0


# 11 channels: byte extraction per emoji sequence. low_all is the proven
# seat-003 encoding; the rest are the tone-robust / alternate readings a
# second channel could plausibly use.
def channel_bytes(name, rows):
    if name == "low_all":
        return bytes(cp & 0xFF for r in rows for cp in r[2])
    if name == "low_first":
        return bytes(r[2][0] & 0xFF for r in rows)
    if name == "low_last":
        return bytes(r[2][-1] & 0xFF for r in rows)
    if name == "utf8_all":
        return b"".join(chr(cp).encode("utf-8")
                        for r in rows for cp in r[2])
    if name == "utf16le_all":
        return b"".join(chr(cp).encode("utf-16-le")
                        for r in rows for cp in r[2])
    if name == "high8_all":
        return bytes((cp >> 8) & 0xFF for r in rows for cp in r[2])
    if name == "high16_all":
        return bytes((cp >> 16) & 0xFF for r in rows for cp in r[2])
    if name == "cp3be_all":
        return b"".join(cp.to_bytes(3, "big")
                        for r in rows for cp in r[2])
    if name == "cp_len":
        return bytes(len(r[2]) for r in rows)
    if name == "tone_idx":
        return bytes(tone_index(r[2]) for r in rows)
    if name == "pos_byte":
        return bytes(r[0] & 0xFF for r in rows)
    raise AssertionError("unknown channel " + name)


CHANNELS = ["low_all", "low_first", "low_last", "utf8_all", "utf16le_all",
            "high8_all", "high16_all", "cp3be_all", "cp_len", "tone_idx",
            "pos_byte"]


def tile32(data):
    assert len(data) > 0
    reps = (32 + len(data) - 1) // len(data)
    return (data * reps)[:32]


def fold_xor(data):
    acc = 0
    for i in range(0, len(data), 32):
        block = data[i:i + 32]
        acc ^= int.from_bytes(block.ljust(32, b"\x00"), "big")
    return acc


def fold_sum(data):
    acc = 0
    for i in range(0, len(data), 32):
        acc = (acc + int.from_bytes(data[i:i + 32], "big")) % (1 << 256)
    return acc


def bit_reverse_byte(b):
    return int(format(b, "08b")[::-1], 2)


# 12 reductions: byte stream -> scalar mod n. Zero is kept: it is a
# valid z substitute (d = r^-1 * s * k) even though it is never a
# valid d or k.
def reduce_scalar(name, data):
    if name == "whole_be":
        return int.from_bytes(data, "big") % N
    if name == "whole_le":
        return int.from_bytes(data, "little") % N
    if name == "first32_be":
        return int.from_bytes(tile32(data), "big") % N
    if name == "first32_le":
        return int.from_bytes(tile32(data), "little") % N
    if name == "last32_be":
        tiled = data if len(data) >= 32 else tile32(data)
        return int.from_bytes(tiled[-32:], "big") % N
    if name == "fold_xor_be":
        return fold_xor(data) % N
    if name == "fold_sum":
        return fold_sum(data) % N
    if name == "complement_tile_be":
        return int.from_bytes(
            bytes(0xFF - b for b in tile32(data)), "big") % N
    if name == "nibble_tile_be":
        return int.from_bytes(
            bytes(((b & 0x0F) << 4) | (b >> 4) for b in tile32(data)),
            "big") % N
    if name == "bitrev_tile_be":
        return int.from_bytes(
            bytes(bit_reverse_byte(b) for b in tile32(data)), "big") % N
    if name == "neg_whole_be":
        return (-int.from_bytes(data, "big")) % N
    if name == "weighted_byte_sum":
        return sum((i + 1) * b for i, b in enumerate(data)) % N
    raise AssertionError("unknown reduction " + name)


REDUCTIONS = ["whole_be", "whole_le", "first32_be", "first32_le",
              "last32_be", "fold_xor_be", "fold_sum", "complement_tile_be",
              "nibble_tile_be", "bitrev_tile_be", "neg_whole_be",
              "weighted_byte_sum"]

# Leading k candidates: the proven-encoding assemblies of the subsets a
# k-first construction would most plausibly use, plus explicit H/s/r
# transforms below. Bounded by construction (8 x 3 x 4 = 96 generated).
K_SUBSETS = ["sel9_sorted", "sel9_sorder", "mirror_plus_sorted",
             "mirror_minus_sorted", "armA", "armB", "complement247",
             "full256"]
K_CHANNELS = ["low_all", "low_first", "utf8_all"]
K_REDUCTIONS = ["whole_be", "whole_le", "first32_be", "fold_xor_be"]


def low_bytes(rows):
    return bytes(cp & 0xFF for r in rows for cp in r[2])


def jac_add(pt1, pt2):
    """Jacobian point addition; pt2 affine-or-None, pt1 affine-or-None.

    Returns a Jacobian triple or None (point at infinity). Formula is
    the standard one; the synthetic planted-pair control below gates
    every pair verdict on this implementation.
    """
    if pt1 is None:
        if pt2 is None:
            return None
        return (pt2[0], pt2[1], 1)
    if pt2 is None:
        return (pt1[0], pt1[1], 1)
    x1, y1, z1 = pt1[0], pt1[1], 1
    x2, y2, z2 = pt2[0], pt2[1], 1
    z1z1 = z1 * z1 % P
    z2z2 = z2 * z2 % P
    u1 = x1 * z2z2 % P
    u2 = x2 * z1z1 % P
    s1 = y1 * z2 % P * z2z2 % P
    s2 = y2 * z1 % P * z1z1 % P
    if u1 == u2:
        if s1 != s2:
            return None
        # Doubling an affine point.
        yy = y1 * y1 % P
        s_ = 4 * x1 * yy % P
        m = 3 * x1 * x1 % P
        x3 = (m * m - 2 * s_) % P
        return (x3, (m * (s_ - x3) - 8 * yy * yy) % P, 2 * y1 % P)
    h = (u2 - u1) % P
    r_ = (s2 - s1) % P
    hh = h * h % P
    hhh = h * hh % P
    x3 = (r_ * r_ - hhh - 2 * u1 * hh) % P
    return (x3, (r_ * (u1 * hh - x3) - s1 * hhh) % P, h % P)


def jac_equals_affine(jac, affine):
    if jac is None or affine is None:
        return jac is None and affine is None
    x, y, z = jac
    if z % P == 0:
        return False
    z2 = z * z % P
    if x % P != affine[0] * z2 % P:
        return False
    return y % P == affine[1] * z2 % P * z % P


def pair_is_hit(s_k_point, z_point, r_q_point):
    """True iff r^-1 (s*k - z) is the prize key, given s*(k*G), z*G, r*Q."""
    neg_z = None if z_point is None else (z_point[0], (-z_point[1]) % P)
    return jac_equals_affine(jac_add(s_k_point, neg_z), r_q_point)


def controls():
    assert HEADER == 39
    assert all(b % 2 == 1 for b in S_BYTES), "s bytes all odd"
    assert len(set(S_BYTES)) == 9
    assert SEL == [11, 41, 43, 91, 137, 161, 171, 177, 217]
    assert low_bytes(rows_at(SEL)) == HEADLINE_BODY, "sel9 body anchor"
    assert len(ARM_A) == 128 and len(ARM_B) == 128
    assert len(COMPLEMENT) == 247
    assert all(r[1] == "B" for r in MIRROR_PLUS + MIRROR_MINUS)
    assert oracle.compress(oracle.mul_jac(1)) == bytes.fromhex(
        "0279be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798")
    # Synthetic planted pair: the pair checker must accept the exact
    # (k0, z0) that derives a synthetic d0, and reject one-step shifts
    # of either half. This gates the Jacobian pair arithmetic.
    k0 = 0x1234567890ABCDEF12345
    z0 = 0x0FEDCBA0987654321
    d0 = (S_REAL * k0 - z0) * oracle.inv(R_REAL, N) % N
    q0 = oracle.mul_jac(d0)
    r_q0 = oracle.mul_jac(R_REAL, q0)
    s_k0 = oracle.mul_jac(S_REAL, oracle.mul_jac(k0))
    assert pair_is_hit(s_k0, oracle.mul_jac(z0), r_q0), "planted pair"
    assert not pair_is_hit(s_k0, oracle.mul_jac(z0 + 1), r_q0), "z shift"
    s_k0_shift = oracle.mul_jac(S_REAL, oracle.mul_jac(k0 + 1))
    assert not pair_is_hit(s_k0_shift, oracle.mul_jac(z0), r_q0), "k shift"
    # z = 0 edge: d = r^-1 * s * k must also be detected.
    d_zero = S_REAL * k0 * oracle.inv(R_REAL, N) % N
    r_q_zero = oracle.mul_jac(R_REAL, oracle.mul_jac(d_zero))
    assert pair_is_hit(s_k0, None, r_q_zero), "planted z=0 pair"
    print("control_ok=True sel_positions=" +
          ",".join(str(p) for p in SEL) +
          " subsets=" + str(len(SUBSETS)) +
          " channels=" + str(len(CHANNELS)) +
          " reductions=" + str(len(REDUCTIONS)))


def image_pool():
    """All second-channel image scalars, deduplicated, with k subset."""
    pool = {}
    k_pool = {}
    generated = 0
    k_generated = 0
    zero_generated = 0
    per_subset = []
    for subset_name, rows in SUBSETS:
        subset_generated = 0
        subset_new = 0
        for channel in CHANNELS:
            data = channel_bytes(channel, rows)
            assert len(data) > 0
            for reduction in REDUCTIONS:
                value = reduce_scalar(reduction, data)
                generated += 1
                subset_generated += 1
                if value == 0:
                    zero_generated += 1
                if value not in pool:
                    pool[value] = True
                    subset_new += 1
                if (subset_name in K_SUBSETS and channel in K_CHANNELS
                        and reduction in K_REDUCTIONS):
                    k_generated += 1
                    if value != 0:
                        k_pool[value] = True
        per_subset.append((subset_name, subset_generated, subset_new))
    return pool, k_pool, generated, k_generated, zero_generated, per_subset


def explicit_k_extras():
    mirror_plus_tile = int.from_bytes(
        tile32(low_bytes(MIRROR_PLUS)), "big")
    mirror_minus_tile = int.from_bytes(
        tile32(low_bytes(MIRROR_MINUS)), "big")
    s_tile = int.from_bytes(tile32(bytes(S_BYTES)), "big")
    gaps = []
    prev = 0
    for p in SEL:
        gaps.append(p - prev)
        prev = p
    gaps.append(256 - prev)
    gaps_tile = int.from_bytes(tile32(bytes(gaps)), "big")
    extras = [
        S_REAL % N,
        R_REAL % N,
        H_X % N,
        (-H_X) % N,
        (H_X + S_REAL) % N,
        (H_X - S_REAL) % N,
        (H_X ^ s_tile) % N,
        (H_X ^ mirror_plus_tile) % N,
        (H_X ^ mirror_minus_tile) % N,
        mirror_plus_tile % N,
        mirror_minus_tile % N,
        s_tile % N,
        gaps_tile % N,
        int.from_bytes(tile32(bytes(SEL)), "big") % N,
        (mirror_plus_tile ^ mirror_minus_tile) % N,
        (H_X ^ gaps_tile) % N,
    ]
    return [v for v in extras if v != 0]


def text_scalars():
    """z substitutes / direct scalars derived from the signed text."""
    values = []
    # Standard digest of the documented layout variants.
    for _name, text in oracle.text_variants():
        values.append(oracle.message_z(text) % N)
    # Digest of each segment alone, abstract, headline, PGP-hint forms.
    for segment in oracle.SEGMENTS:
        values.append(oracle.message_z(segment) % N)
    abstract = " ".join(oracle.SEGMENTS[:6])
    headline = " ".join(oracle.SEGMENTS[7:])
    values.append(oracle.message_z(abstract) % N)
    values.append(oracle.message_z(headline) % N)
    values.append(oracle.message_z(oracle.SIGNED_TEXT + ".\n") % N)
    values.append(oracle.message_z(".\n" + oracle.SIGNED_TEXT) % N)
    # Raw text as an integer and nonstandard digest constructions.
    for text in (oracle.SIGNED_TEXT, abstract, headline):
        raw = text.encode("utf-8")
        values.append(int.from_bytes(raw, "big") % N)
        values.append(int.from_bytes(raw, "little") % N)
        values.append(int.from_bytes(
            hashlib.sha256(raw).digest(), "big") % N)
        values.append(int.from_bytes(
            hashlib.sha256(hashlib.sha256(raw).digest()).digest(),
            "big") % N)
        if len(raw) < 253:
            varint = bytes([len(raw)])
        else:
            varint = b"\xfd" + len(raw).to_bytes(2, "little")
        payload = b"\x18Bitcoin Signed Message:\n" + varint + raw
        values.append(int.from_bytes(
            hashlib.sha256(payload).digest(), "big") % N)
    # Word-length channel of the full text and the headline.
    for text in (oracle.SIGNED_TEXT, headline):
        lengths = bytes(len(w) & 0xFF for w in text.split())
        values.append(reduce_scalar("whole_be", lengths))
        values.append(reduce_scalar("whole_le", lengths))
        values.append(reduce_scalar("first32_be", lengths))
    # Short published phrases as scalars.
    phrases = ["no hashing", "proof-of-equivalence", "kTimesG",
               oracle.PUZZLE["meta_clue"], "This is a hint.",
               oracle.PUZZLE["address"], "already mentioned", ".\n"]
    for phrase in phrases:
        raw = phrase.encode("utf-8")
        values.append(int.from_bytes(raw, "big") % N)
        values.append(int.from_bytes(raw, "little") % N)
        values.append(int.from_bytes(tile32(raw), "big") % N)
    # Algebraic scalars and image/text combinations.
    prime_z = oracle.message_z(oracle.SIGNED_TEXT) % N
    mirror_plus_tile = int.from_bytes(
        tile32(low_bytes(MIRROR_PLUS)), "big")
    values.extend([
        0, 1, S_REAL % N, R_REAL % N, TARGET_X % N, H_X % N,
        (-S_REAL) % N, (-R_REAL) % N,
        (prime_z ^ H_X) % N, (prime_z + H_X) % N, (prime_z - H_X) % N,
        (prime_z ^ mirror_plus_tile) % N,
        (prime_z + mirror_plus_tile) % N,
        (prime_z - mirror_plus_tile) % N,
    ])
    return values


def main():
    started = time.time()
    controls()
    pool, k_pool, generated, k_generated, zero_generated, per_subset = \
        image_pool()
    for subset_name, subset_generated, subset_new in per_subset:
        print("subset " + subset_name +
              " generated=" + str(subset_generated) +
              " new_unique=" + str(subset_new))
    image_unique = len(pool)
    text_values = text_scalars()
    text_new = 0
    for value in text_values:
        if value not in pool:
            pool[value] = True
            text_new += 1
    k_extras = explicit_k_extras()
    k_new_extras = 0
    for value in k_extras:
        if value not in k_pool:
            k_pool[value] = True
            k_new_extras += 1
    z_values = sorted(pool.keys())
    k_values = sorted(k_pool.keys())
    pairs = len(z_values) * len(k_values)
    print("image_generated=" + str(generated) +
          " image_unique=" + str(image_unique) +
          " zero_generated=" + str(zero_generated) +
          " text_generated=" + str(len(text_values)) +
          " text_new_unique=" + str(text_new) +
          " z_unique=" + str(len(z_values)))
    print("k_generated=" + str(k_generated) +
          " k_extras_generated=" + str(len(k_extras)) +
          " k_extras_new=" + str(k_new_extras) +
          " k_unique=" + str(len(k_values)) +
          " pairs=" + str(pairs))
    assert generated == len(SUBSETS) * len(CHANNELS) * len(REDUCTIONS)
    assert k_generated == len(K_SUBSETS) * len(K_CHANNELS) * len(K_REDUCTIONS)
    assert len(z_values) <= 3000, "z pool cap"
    assert len(k_values) <= 128, "k pool cap"
    assert pairs <= 280000, "pair cap"

    q_point = oracle.decompress(oracle.TARGET_PUBKEY)
    r_q_point = oracle.mul_jac(R_REAL, q_point)

    # One multiplication per unique z scalar serves the direct-d check;
    # the point is then reused for every pair in its column.
    z_points = []
    hits_direct = 0
    for value in z_values:
        point = oracle.mul_jac(value) if value != 0 else None
        z_points.append(point)
        if point is not None and \
                oracle.compress(point) == oracle.TARGET_PUBKEY:
            hits_direct += 1

    # Two multiplications per k candidate: k*G for the nonce check and
    # s*(k*G) for the pair rows.
    hits_k = 0
    s_k_points = []
    for value in k_values:
        point = oracle.mul_jac(value)
        if point is not None and point[0] % N == R_REAL:
            hits_k += 1
        s_k_points.append(oracle.mul_jac(S_REAL, point))

    hits_pair = 0
    pairs_tried = 0
    for s_k_point in s_k_points:
        for z_point in z_points:
            pairs_tried += 1
            if pair_is_hit(s_k_point, z_point, r_q_point):
                hits_pair += 1
    assert pairs_tried == pairs

    hits = hits_direct + hits_k + hits_pair
    muls = len(z_values) + 2 * len(k_values) + 2
    print("direct_tried=" + str(len(z_values)) +
          " k_tried=" + str(len(k_values)) +
          " pairs_tried=" + str(pairs_tried) +
          " oracle_muls=" + str(muls) +
          " elapsed_s=" + str(round(time.time() - started, 2)))
    if hits:
        print("HIT hits_direct=" + str(hits_direct) +
              " hits_k=" + str(hits_k) +
              " hits_pair=" + str(hits_pair) +
              " hits=" + str(hits))
    else:
        print("hits_direct=0 hits_k=0 hits_pair=0 hits=0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
