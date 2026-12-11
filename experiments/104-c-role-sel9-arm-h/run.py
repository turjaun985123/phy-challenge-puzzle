#!/usr/bin/env python3
"""Seat 104 (Batch 11) - c-role retest of sel9 / arm-A / H assemblies.

Seat 091 recovered the context of the author's 2026-09-23 post
"This is a hint.": it immediately follows detechs' c-ratio
reformulation c = d/k, with candidate test c*R == Q (R = r-point,
header 39 / recid 0, even y; Q = target pubkey point). Every prior
dead family is dead as k and as d, not as c. This seat re-runs the
strongest bounded forms of the sel9 transforms (seat 021), arm-A
assemblies (seat 023) and H point/coordinate scalars (seat 051),
plus s/r/hash160-derived scalars and sel9 gaps/lengths, checking
each candidate ONLY in the c role: c*R == Q via oracle.mul_jac
against R. Each unique base candidate is also tested as c^-1 and
-c (the two sign/reciprocal neighbours of the ratio reading), so
the expanded set is {v, v^-1 mod n, -v} deduplicated globally.

A hit prints HIT + family only: never the scalar, never which of
c / c^-1 / -c fired, never a WIF. No local execution (CI-only law);
generated counts are exact by construction and asserted, unique
counts are printed by CI. Exit 0 on a clean negative.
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
HASH160_HEX = "1866a383a757092447cd64051779c1dc6c16e7a5"

EXPECTED = {
    "sel9_streams": 120,        # 4 orders x 6 encodings x 5 reductions
    "sel9_body_ops": 773,       # 64 byte-rot + 255 bit-rot + 256 xor-const
                                # + 62 small-mult + 124 affine + 12 special
    "sel9_chunk_perms": 512,    # 2 orders x 128 perms x 2 readings
    "sel9_weighted": 136,       # 96 weighted + 40 polynomial
    "arm_fold": 324,            # 9 streams x 6 perms x 3 folds x 2 endian
    "arm_stride": 880,          # 4 x 2 dir x 5 strides x 11 starts x 2
    "arm_sel9_anchored": 648,   # 9 anchors x 3 place x 6 perms x 2 var x 2
    "arm_weighted_poly": 268,   # 160 weighted-fold + 108 polynomial
    "arm_bit_tone": 84,         # 48 bit-planes + 36 tone-nibble
    "h_point": 1228,            # 102 points x 12 transforms + 4 prefix
    "sig_derived": 380,         # 344 seed ops + 36 selectors
    "sel9_gaps_lengths": 606,   # 156 sequence readings + 288 gap picks
                                # + 162 length picks
}
EXPECTED_TOTAL = 5959


def load_rows():
    path = os.path.join(ROOT, "experiments",
                        "002-emoji-transcription", "transcription.csv")
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            cps = tuple(int(tok, 16)
                        for tok in row["codepoints_hex"].split())
            rows.append((int(row["index"]), row["arm"].strip(), cps))
    rows.sort()
    assert len(rows) == 256
    assert [r[0] for r in rows] == list(range(1, 257))
    return rows


ROWS = load_rows()
BY_POS = dict((r[0], r) for r in ROWS)
ARM_A = [r for r in ROWS if r[1] == "A"]


def tone_of(cps):
    for cp in cps:
        if 0x1F3FB <= cp <= 0x1F3FF:
            return cp - 0x1F3FA
    return 0


def low_chunk(cps):
    return bytes(cp & 0xFF for cp in cps)


def tile32(data):
    assert len(data) > 0
    reps = (32 + len(data) - 1) // len(data)
    return (data * reps)[:32]


def be(data):
    return int.from_bytes(data, "big") % N


def le(data):
    return int.from_bytes(data, "little") % N


def safe_inv(v):
    v %= N
    if v == 0:
        return 0
    return pow(v, -1, N)


def anchors():
    assert HEADER == 39
    assert S_BYTES == [0x5B, 0x89, 0x0B, 0x29, 0x2B,
                       0xA1, 0xAB, 0xD9, 0xB1]
    assert all(b % 2 == 1 for b in S_BYTES)
    assert SEL == [11, 41, 43, 91, 137, 161, 171, 177, 217]
    assert all(BY_POS[p][1] == "A" for p in SEL)
    assert [r[0] for r in ARM_A] == list(range(1, 257, 2))
    assert [(p - 1) // 2 for p in SEL] == [5, 20, 21, 45, 68,
                                           80, 85, 88, 108]
    body = b"".join(low_chunk(BY_POS[p][2]) for p in SEL)
    assert body == H_BODY
    assert sum(len(BY_POS[p][2]) for p in SEL) == 32
    assert [tone_of(BY_POS[p][2]) for p in SEL] == [5, 5, 2, 3, 2,
                                                    0, 0, 5, 4]
    h_pt = oracle.decompress(bytes([3]) + H_BODY)
    assert oracle.compress(h_pt) == bytes([3]) + H_BODY
    assert h_pt[1] % 2 == 1
    # R: header 39 = recid 0, compressed prefix 02, x exactly r, even y.
    r_pt = oracle.decompress(bytes([2]) + R_REAL.to_bytes(32, "big"))
    assert r_pt[0] == R_REAL
    assert r_pt[1] % 2 == 0
    q_pt = oracle.decompress(oracle.TARGET_PUBKEY)
    assert oracle.compress(q_pt) == oracle.TARGET_PUBKEY
    assert oracle.PUZZLE["hash160"] == HASH160_HEX
    assert len(bytes.fromhex(HASH160_HEX)) == 20
    # Controls: mul_jac against R, and the c / c^-1 / -c algebra on a
    # synthetic ratio c0 = 7 (its Q is synthetic, not the target).
    assert oracle.mul_jac(1) == oracle.G
    assert oracle.mul_jac(1, r_pt) == r_pt
    assert oracle.mul_jac(N - 1, r_pt) == (r_pt[0], P - r_pt[1])
    assert r_pt != q_pt
    assert (r_pt[0], P - r_pt[1]) != q_pt
    q_syn = oracle.mul_jac(7, r_pt)
    assert oracle.mul_jac(7, r_pt) == q_syn
    assert oracle.mul_jac(pow(7, -1, N), q_syn) == r_pt
    assert oracle.mul_jac(N - 7, r_pt) == (q_syn[0], P - q_syn[1])
    assert sum(EXPECTED.values()) == EXPECTED_TOTAL
    return h_pt, r_pt, q_pt


def main():
    t0 = time.time()
    h_pt, r_pt, q_pt = anchors()
    print("anchor_ok=True")
    hx, hy = h_pt
    qx = q_pt[0]
    body_int = be(H_BODY)
    hash_bytes = bytes.fromhex(HASH160_HEX)
    hash_int = be(hash_bytes)
    s_tiled = be(tile32(bytes(S_BYTES)))
    hash_tiled = be(tile32(hash_bytes))

    base = {}
    generated = dict((fam, 0) for fam in EXPECTED)
    zero_skipped = [0]

    def add(family, scalar):
        generated[family] += 1
        v = scalar % N
        if v == 0:
            zero_skipped[0] += 1
            return
        if v not in base:
            base[v] = family

    sel_rows = dict((p, BY_POS[p]) for p in SEL)
    orders = (SEL, SEL[::-1], S_BYTES, S_BYTES[::-1])

    # ---- 1. sel9 streams (seat 021 family 1, core grid) ----
    def encodings(positions):
        rows = [sel_rows[p] for p in positions]
        yield b"".join(low_chunk(r[2]) for r in rows)
        yield bytes(r[2][0] & 0xFF for r in rows)
        yield "".join(chr(cp) for r in rows
                      for cp in r[2]).encode("utf-8")
        yield "".join(chr(cp) for r in rows
                      for cp in r[2]).encode("utf-16-be")
        yield "".join(chr(cp) for r in rows
                      for cp in r[2]).encode("utf-16-le")
        yield b"".join(cp.to_bytes(3, "big") for r in rows
                       for cp in r[2])

    for positions in orders:
        for stream in encodings(positions):
            add("sel9_streams", be(stream))
            add("sel9_streams", le(stream))
            add("sel9_streams", be(tile32(stream)))
            add("sel9_streams", le(tile32(stream)))
            add("sel9_streams", be(tile32(stream[::-1])))

    # ---- 2. sel9 body ops (seat 021 families 2 and 4, core) ----
    for i in range(32):
        rot = H_BODY[i:] + H_BODY[:i]
        add("sel9_body_ops", be(rot))
        add("sel9_body_ops", le(rot))
    mask = (1 << 256) - 1
    for i in range(1, 256):
        add("sel9_body_ops",
            ((body_int << i) | (body_int >> (256 - i))) & mask)
    for c in range(256):
        add("sel9_body_ops",
            be(bytes(b ^ c for b in H_BODY)))
    for a in range(2, 33):
        add("sel9_body_ops", a * body_int)
        add("sel9_body_ops", safe_inv(a) * body_int)
        for b in (1, N - 1, S_REAL, N - S_REAL):
            add("sel9_body_ops", a * body_int + b)
    specials = (safe_inv(body_int), body_int * body_int, N - body_int,
                body_int + S_REAL, body_int - S_REAL,
                body_int ^ S_REAL, body_int + R_REAL,
                body_int - R_REAL, body_int ^ R_REAL,
                body_int + qx, body_int - qx, body_int ^ qx)
    assert len(specials) == 12
    for v in specials:
        add("sel9_body_ops", v)

    # ---- 3. sel9 chunk permutations (seat 021 family 3, structured) ----
    perms = []
    for i in range(9):
        perms.append([(i + j) % 9 for j in range(9)])
    for i in range(9):
        perms.append([(i - j) % 9 for j in range(9)])
    for i in range(9):
        for j in range(i + 1, 9):
            perm = list(range(9))
            perm[i], perm[j] = perm[j], perm[i]
            perms.append(perm)
    for i in range(9):
        for j in range(9):
            if i == j:
                continue
            perm = list(range(9))
            moved = perm.pop(i)
            perm.insert(j, moved)
            perms.append(perm)
    perms.append([0, 2, 4, 6, 8, 1, 3, 5, 7])
    perms.append([1, 3, 5, 7, 0, 2, 4, 6, 8])
    assert len(perms) == 128
    for positions in (SEL, S_BYTES):
        chunks = [low_chunk(sel_rows[p][2]) for p in positions]
        assert sum(len(c) for c in chunks) == 32
        for perm in perms:
            add("sel9_chunk_perms",
                be(b"".join(chunks[k] for k in perm)))
            add("sel9_chunk_perms",
                be(b"".join(chunks[k][::-1] for k in perm)))

    # ---- 4. sel9 weighted sums and polynomial folds (021 family 5) ----
    for positions in (SEL, S_BYTES):
        rows = [sel_rows[p] for p in positions]
        value_sets = (
            [be(low_chunk(r[2])) for r in rows],
            [sum(r[2]) for r in rows],
            [r[2][0] for r in rows],
            [sum(cp & 0xFF for cp in r[2]) for r in rows],
        )
        assert len(value_sets) == 4
        for values in value_sets:
            weight_sets = (
                [1] * 9,
                list(range(9)),
                list(range(1, 10)),
                list(positions),
                [p * p for p in positions],
                [len(r[2]) for r in rows],
            )
            assert len(weight_sets) == 6
            for weights in weight_sets:
                add("sel9_weighted",
                    sum(v * w for v, w in zip(values, weights)))
                xored = 0
                for v, w in zip(values, weights):
                    xored ^= (v * w) % N
                add("sel9_weighted", xored)
    for positions in (SEL, S_BYTES):
        rows = [sel_rows[p] for p in positions]
        streams = (
            b"".join(low_chunk(r[2]) for r in rows),
            "".join(chr(cp) for r in rows
                    for cp in r[2]).encode("utf-8"),
        )
        for stream in streams:
            for mult in (2, 31, 37, 131, 257):
                for data in (stream, stream[::-1]):
                    acc = 0
                    for byte in data:
                        acc = (acc * mult + byte) % N
                    add("sel9_weighted", acc)

    # ---- arm-A streams (seat 023) ----
    arm_base = bytes(r[2][0] & 0xFF for r in ARM_A)
    arm_last = bytes(r[2][-1] & 0xFF for r in ARM_A)
    arm_mid = bytes((r[2][0] >> 8) & 0xFF for r in ARM_A)
    arm_high = bytes((r[2][0] >> 16) & 0xFF for r in ARM_A)
    arm_tone = bytes(tone_of(r[2]) for r in ARM_A)
    arm_second = bytes((r[2][1] & 0xFF) if len(r[2]) > 1 else 0
                       for r in ARM_A)
    arm_count = bytes(len(r[2]) for r in ARM_A)
    arm_all_low = b"".join(low_chunk(r[2]) for r in ARM_A)
    arm_all_mid = bytes((cp >> 8) & 0xFF for r in ARM_A for cp in r[2])
    arm_streams = (arm_base, arm_last, arm_mid, arm_high, arm_tone,
                   arm_second, arm_count, arm_all_low, arm_all_mid)
    assert [len(s) for s in arm_streams] == [128] * 7 + \
        [len(arm_all_low), len(arm_all_low)]

    def fold32(data, op):
        out = [0] * 32
        for i, byte in enumerate(data):
            if op == 0:
                out[i % 32] ^= byte
            elif op == 1:
                out[i % 32] = (out[i % 32] + byte) & 0xFF
            elif i % 2 == 0:
                out[i % 32] = (out[i % 32] + byte) & 0xFF
            else:
                out[i % 32] = (out[i % 32] - byte) & 0xFF
        return bytes(out)

    def permute_stream(data):
        half = len(data) // 2
        yield data
        yield data[::-1]
        yield data[0::2] + data[1::2]
        yield data[1::2] + data[0::2]
        yield (data[0::4] + data[1::4] + data[2::4] + data[3::4])
        yield data[half:] + data[:half]

    # ---- 5. arm-A fold-permuted (023 fold_permuted) ----
    for stream in arm_streams:
        for permuted in permute_stream(stream):
            for op in (0, 1, 2):
                folded = fold32(permuted, op)
                add("arm_fold", be(folded))
                add("arm_fold", le(folded))

    # ---- 6. arm-A strided reads (023 stride32, reduced grid) ----
    starts = [0, 1] + [(p - 1) // 2 for p in SEL]
    assert len(starts) == 11
    for stream in (arm_base, arm_last, arm_tone, arm_all_low):
        for data in (stream, stream[::-1]):
            for stride in (2, 3, 4, 7, 9):
                for start in starts:
                    picked = bytes(
                        data[(start + stride * i) % len(data)]
                        for i in range(32))
                    add("arm_stride", be(picked))
                    add("arm_stride", le(picked))

    # ---- 7. arm-A sel9-anchored blocks (023 sel9_anchored) ----
    block_perms = (
        list(range(0, 32, 2)) + list(range(1, 32, 2)),
        list(range(1, 32, 2)) + list(range(0, 32, 2)),
        list(range(16, 32)) + list(range(0, 16)),
        list(range(8, 32)) + list(range(0, 8)),
        list(range(24, 32)) + list(range(0, 24)),
        list(range(24, 32)) + list(range(16, 24)) +
        list(range(8, 16)) + list(range(0, 8)),
    )
    assert len(block_perms) == 6
    for perm in block_perms:
        assert sorted(perm) == list(range(32))
    for anchor in [(p - 1) // 2 for p in SEL]:
        for offset in (0, -16, -31):
            for perm in block_perms:
                for stream in (arm_base, arm_tone):
                    block = bytes(
                        stream[(anchor + offset + i) % 128]
                        for i in range(32))
                    shuffled = bytes(block[k] for k in perm)
                    add("arm_sel9_anchored", be(shuffled))
                    add("arm_sel9_anchored", le(shuffled))

    # ---- 8. arm-A weighted folds + polynomial scalars (023) ----
    for stream in (arm_base, arm_last, arm_mid, arm_tone, arm_count):
        for data in (stream, stream[::-1]):
            weighted = (
                bytes(b ^ (i & 0xFF) for i, b in enumerate(data)),
                bytes((b + i) & 0xFF for i, b in enumerate(data)),
                bytes((b * (i + 1)) & 0xFF
                      for i, b in enumerate(data)),
                bytes(b ^ S_BYTES[i % 9]
                      for i, b in enumerate(data)),
            )
            assert len(weighted) == 4
            for wdata in weighted:
                for op in (0, 1):
                    folded = fold32(wdata, op)
                    add("arm_weighted_poly", be(folded))
                    add("arm_weighted_poly", le(folded))
    for stream in arm_streams:
        for data in (stream, stream[::-1]):
            for mult in (33, 131, 257):
                acc_add = 0
                acc_xor = 0
                for byte in data:
                    acc_add = (acc_add * mult + byte) % N
                    acc_xor = ((acc_xor * mult) % N) ^ byte
                add("arm_weighted_poly", acc_add)
                add("arm_weighted_poly", acc_xor)

    # ---- 9. arm-A bit planes + tone nibbles (023) ----
    def has_cp(cps, target):
        return 1 if target in cps else 0

    features = (
        [1 if tone_of(r[2]) > 0 else 0 for r in ARM_A],
        [1 if tone_of(r[2]) >= 4 else 0 for r in ARM_A],
        [has_cp(r[2], 0x200D) for r in ARM_A],
        [has_cp(r[2], 0xFE0F) for r in ARM_A],
        [has_cp(r[2], 0x2640) for r in ARM_A],
        [has_cp(r[2], 0x2642) for r in ARM_A],
        [1 if len(r[2]) >= 4 else 0 for r in ARM_A],
        [r[2][0] & 1 for r in ARM_A],
    )
    assert len(features) == 8
    for bits in features:
        assert len(bits) == 128
        for lsb_first in (False, True):
            packed = bytearray(16)
            for i, bit in enumerate(bits):
                if lsb_first:
                    packed[i // 8] |= bit << (i % 8)
                else:
                    packed[i // 8] |= bit << (7 - (i % 8))
            packed = bytes(packed)
            add("arm_bit_tone", be(tile32(packed)))
            add("arm_bit_tone", le(tile32(packed)))
            add("arm_bit_tone", be(tile32(packed[::-1])))
    for mode in (0, 1, 2):
        if mode == 0:
            tones = list(arm_tone)
        elif mode == 1:
            tones = [t + 1 for t in arm_tone]
        else:
            tones = [t ^ 5 for t in arm_tone]
        for seq in (tones, tones[::-1]):
            nibbled = bytes((seq[i] << 4) | seq[i + 1]
                            for i in range(0, 128, 2))
            assert len(nibbled) == 64
            for op in (0, 1, 2):
                if op == 0:
                    combined = bytes(a ^ b for a, b in
                                     zip(nibbled[:32], nibbled[32:]))
                elif op == 1:
                    combined = bytes((a + b) & 0xFF for a, b in
                                     zip(nibbled[:32], nibbled[32:]))
                else:
                    combined = bytes((a - b) & 0xFF for a, b in
                                     zip(nibbled[:32], nibbled[32:]))
                add("arm_bit_tone", be(combined))
                add("arm_bit_tone", le(combined))

    # ---- 10. H point scalars (seat 051, core transforms) ----
    r_odd = (r_pt[0], P - r_pt[1])
    points = [h_pt]
    for i in range(2, 49):
        points.append(oracle.mul_jac(i, h_pt))
    for other in (q_pt, r_pt, r_odd):
        points.append(oracle.add(h_pt, other))
        points.append(oracle.add(h_pt, (other[0], P - other[1])))
    for a in (16, 64):
        a_pt = oracle.mul_jac(a, h_pt)
        for b in (-2, -1, 0, 1, 2):
            for c in (-2, -1, 0, 1, 2):
                if b == 0 and c == 0:
                    continue
                pt = a_pt
                if b != 0:
                    pt = oracle.add(pt, oracle.mul_jac(b % N, q_pt))
                if c != 0:
                    pt = oracle.add(pt, oracle.mul_jac(c % N, r_pt))
                points.append(pt)
    assert len(points) == 102
    for pt in points:
        if pt is None:
            for _ in range(12):
                add("h_point", 0)
            continue
        x, y = pt
        values = (x, y, x + y, x - y, x * y,
                  y * safe_inv(x), x * safe_inv(y),
                  safe_inv(x), safe_inv(y), x ^ y,
                  le(x.to_bytes(32, "big")),
                  le(y.to_bytes(32, "big")))
        assert len(values) == 12
        for v in values:
            add("h_point", v)
    for data in (bytes([3]) + H_BODY, bytes([2]) + H_BODY,
                 H_BODY + bytes([3]), H_BODY + bytes([2])):
        add("h_point", be(data))

    # ---- 11. s / r / hash160-derived scalars + selectors ----
    r_rev = le(R_REAL.to_bytes(32, "big"))
    seeds = (S_REAL, R_REAL, hash_int, qx, hy, body_int,
             s_tiled, r_rev)
    assert len(seeds) == 8
    for v in seeds:
        for a in range(1, 17):
            add("sig_derived", a * v)
        for a in range(2, 17):
            add("sig_derived", safe_inv(a) * v)
        for b in (1, N - 1, S_REAL, N - S_REAL, R_REAL, N - R_REAL,
                  hash_int, N - hash_int):
            add("sig_derived", v + b)
        for pad in (s_tiled, R_REAL, hash_tiled, qx):
            add("sig_derived", v ^ pad)
    for source in (bytes(S_BYTES), R_REAL.to_bytes(32, "big"),
                   hash_bytes):
        for mode in (0, 1, 2):
            positions = []
            for byte in source:
                if mode == 0:
                    positions.append(byte + 1)
                elif mode == 1:
                    positions.append(256 - byte)
                else:
                    positions.append(((byte + 128) % 256) + 1)
            assert all(1 <= p <= 256 for p in positions)
            for which in (0, 1):
                if which == 0:
                    stream = bytes(BY_POS[p][2][0] & 0xFF
                                   for p in positions)
                else:
                    stream = bytes(BY_POS[p][2][-1] & 0xFF
                                   for p in positions)
                add("sig_derived", be(tile32(stream)))
                add("sig_derived", be(tile32(stream[::-1])))

    # ---- 12. sel9 gaps and lengths ----
    gaps = [SEL[i + 1] - SEL[i] for i in range(8)]
    sequences = (
        list(SEL),
        SEL[::-1],
        list(S_BYTES),
        gaps,
        gaps + [(SEL[0] + 256) - SEL[-1]],
        [SEL[0]] + gaps + [256 - SEL[-1]],
        [(p - 1) // 2 for p in SEL],
        [len(sel_rows[p][2]) for p in SEL],
        [len(sel_rows[p][2]) for p in S_BYTES],
        [tone_of(sel_rows[p][2]) for p in SEL],
        [tone_of(sel_rows[p][2]) for p in S_BYTES],
        [(SEL[i + 1] - SEL[i]) // 2 for i in range(8)],
        [(S_BYTES[i + 1] - S_BYTES[i]) % 256 for i in range(8)],
    )
    assert len(sequences) == 13
    for seq in sequences:
        assert all(0 <= v <= 255 for v in seq)
        data = bytes(seq)
        product = 1
        for v in seq:
            product = product * (v + 1) % N
        poly31 = 0
        for v in seq:
            poly31 = (poly31 * 31 + v) % N
        poly257 = 0
        for v in seq[::-1]:
            poly257 = (poly257 * 257 + v) % N
        readings = (
            be(tile32(data)),
            le(tile32(data)),
            be(tile32(data[::-1])),
            sum(seq),
            sum(v * (i + 1) for i, v in enumerate(seq)),
            sum(v * (i + 1) * (i + 1) for i, v in enumerate(seq)),
            poly31,
            poly257,
            int("".join(str(v) for v in seq)),
            product,
            be(fold32(data, 0)),
            be(data + bytes(32 - len(data))),
        )
        assert len(readings) == 12
        for v in readings:
            add("sel9_gaps_lengths", v)
    for anchor in [(p - 1) // 2 for p in SEL]:
        for step in gaps:
            for data in (arm_base, arm_base[::-1]):
                picked = bytes(data[(anchor + step * i) % 128]
                               for i in range(32))
                add("sel9_gaps_lengths", be(picked))
                add("sel9_gaps_lengths", le(picked))
    for anchor in [(p - 1) // 2 for p in SEL]:
        for step in [len(sel_rows[p][2]) for p in SEL]:
            for data in (arm_base, arm_base[::-1]):
                picked = bytes(data[(anchor + step * i) % 128]
                               for i in range(32))
                add("sel9_gaps_lengths", be(picked))

    # ---- exact generated counts, expansion, c-role check ----
    for fam in EXPECTED:
        assert generated[fam] == EXPECTED[fam], fam
    total_generated = sum(generated.values())
    assert total_generated == EXPECTED_TOTAL
    for fam in EXPECTED:
        print("family=%s generated=%d" % (fam, generated[fam]))
    print("generated=%d unique_base=%d zero_skipped=%d" % (
        total_generated, len(base), zero_skipped[0]))

    expanded = {}
    for v, fam in base.items():
        for form in (v, pow(v, -1, N), N - v):
            if form not in expanded:
                expanded[form] = fam
    print("expanded_generated=%d unique_expanded=%d" % (
        3 * len(base), len(expanded)))
    assert len(expanded) <= 20000

    hits = 0
    muls = 0
    for scalar, fam in expanded.items():
        muls += 1
        if oracle.mul_jac(scalar, r_pt) == q_pt:
            hits += 1
            print("HIT family=%s" % fam)
    print("oracle_muls_vs_R=%d hits=%d" % (muls, hits))
    print("elapsed=%.1fs" % (time.time() - t0))
    return 0


if __name__ == "__main__":
    sys.exit(main())
