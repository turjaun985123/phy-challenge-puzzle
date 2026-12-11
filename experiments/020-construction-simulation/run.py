#!/usr/bin/env python3
"""Seat 020: simulate the author's construction end-to-end (synthetic).

Model (Batch 01, seats 001+010): author fixes k (image-encoded), chooses
tiny s (9 significant bytes = indices), fixes text (z), solves
d = r^-1 (s k - z) mod n, funds Q = d G. This seat replays that build
with SYNTHETIC emoji data (seeded shuffles of the real glyph multiset,
so byte statistics are realistic but order is destroyed) under many
k-assembly rules, and measures: which parameters are forced vs free,
what fingerprint each rule leaves in the published artifacts (header 39,
s shape, r distribution, point-H on-curve probability, 4 ms, no
hashing), and which rules survive ALL published constraints. Surviving
exact forms not covered by seats 001/005/009 are then tested once
against the real transcription as k (r-match, z-free) and as d.

Laws: pure stdlib, deterministic, no network. Synthetic keys may print
(labelled synthetic). A REAL hit prints HIT + label + count only.
"""
import csv
import hashlib
import math
import os
import random
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "tools"))
import oracle  # noqa: E402

P, N, G = oracle.P, oracle.N, oracle.G
HEADER, R_REAL, S_REAL = oracle.decode_signature()
S_BYTES = S_REAL.to_bytes(9, "big")
CLAIMED_H = bytes.fromhex(oracle.PUZZLE["community_point_claim"])
Z_SYN = oracle.message_z(oracle.SIGNED_TEXT)  # fixed synthetic text digest
MODIFIER_BYTES = {0x0D, 0x0F, 0x40, 0x42, 0xFB, 0xFC, 0xFD, 0xFE, 0xFF}
SKIN_CPS = set(range(0x1F3FB, 0x1F400))
TRIALS = 32


def load_glyphs():
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..",
                        "002-emoji-transcription", "transcription.csv")
    glyphs = []
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.reader(f):
            if not row or row[0] == "index":
                continue
            glyphs.append([int(tok, 16) for tok in row[3].split()])
    assert len(glyphs) == 256, len(glyphs)
    return glyphs


def low_stream(glyphs):
    return bytes(cp & 0xFF for g in glyphs for cp in g)


def base_stream(glyphs):
    return bytes(g[0] & 0xFF for g in glyphs)


def pack_bits(bits):
    out = bytearray(32)
    for i, b in enumerate(bits[:256]):
        if b:
            out[i // 8] |= 1 << (7 - i % 8)
    return bytes(out)


def fold(stream, mode):
    acc = [0] * 32
    for i, b in enumerate(stream):
        j = i % 32
        if mode == "xor":
            acc[j] ^= b
        elif mode == "sum":
            acc[j] = (acc[j] + b) % 256
        elif mode == "altxor":
            acc[j] ^= b if (i // 32) % 2 == 0 else (b ^ 0xFF)
        elif mode == "poly":
            acc[j] = (acc[j] * 31 + b) % 256
    return bytes(acc)


def sel9_chunks(glyphs, idx_sorted):
    return [bytes(cp & 0xFF for cp in glyphs[i]) for i in idx_sorted]


# ---- k-assembly rules: (glyphs, s_idx_sorted, s_idx_order) -> 32 bytes --
def rule_sel9_sorted(g, si, so):
    return b"".join(sel9_chunks(g, si))


def rule_sel9_sorder(g, si, so):
    return b"".join(sel9_chunks(g, so))


def rule_sel9_peremoji_rev(g, si, so):
    return b"".join(c[::-1] for c in sel9_chunks(g, si))


def rule_sel9_chunk_rev(g, si, so):
    return b"".join(sel9_chunks(g, si)[::-1])


def rule_first32_low(g, si, so):
    return low_stream(g)[:32]


def rule_last32_low(g, si, so):
    return low_stream(g)[-32:]


def rule_armA_first32_low(g, si, so):
    return low_stream(g[0::2])[:32]


def rule_armB_first32_low(g, si, so):
    return low_stream(g[1::2])[:32]


def rule_stride8_base(g, si, so):
    return base_stream(g)[0::8]


def rule_xor_fold_base(g, si, so):
    return fold(base_stream(g), "xor")


def rule_sum_fold_base(g, si, so):
    return fold(base_stream(g), "sum")


def rule_bit_skin(g, si, so):
    return pack_bits([1 if SKIN_CPS & set(x) else 0 for x in g])


def rule_bit_base_lsb(g, si, so):
    return pack_bits([x[0] & 1 for x in g])


def rule_utf8_first32(g, si, so):
    return "".join(chr(cp) for x in g for cp in x).encode()[:32]


def rule_base_only_first32(g, si, so):
    return base_stream(g)[:32]


def rule_hash_stream(g, si, so):  # control: violates "no hashing"
    return hashlib.sha256(low_stream(g)).digest()


RULES = [
    ("sel9_sorted_low", rule_sel9_sorted, True),
    ("sel9_sorder_low", rule_sel9_sorder, True),
    ("sel9_peremoji_rev", rule_sel9_peremoji_rev, True),
    ("sel9_chunk_rev", rule_sel9_chunk_rev, True),
    ("first32_low_stream", rule_first32_low, False),
    ("last32_low_stream", rule_last32_low, False),
    ("armA_first32_low", rule_armA_first32_low, False),
    ("armB_first32_low", rule_armB_first32_low, False),
    ("stride8_base", rule_stride8_base, False),
    ("xor_fold_base256", rule_xor_fold_base, False),
    ("sum_fold_base256", rule_sum_fold_base, False),
    ("bit_skin_presence", rule_bit_skin, False),
    ("bit_base_lsb", rule_bit_base_lsb, False),
    ("utf8_first32", rule_utf8_first32, False),
    ("base_only_first32", rule_base_only_first32, False),
    ("hash_sha256_stream_CONTROL", rule_hash_stream, False),
    ("random_k_CONTROL", None, False),
]

# ---- bech32 (BIP173) so the synthetic build ends in a real address ----
CHARSET = "qpzry9x8gf2tvdw0s3jn54khce6mua7l"


def _polymod(values):
    chk = 1
    for v in values:
        top = chk >> 25
        chk = ((chk & 0x1FFFFFF) << 5) ^ v
        for i, gen in enumerate((0x3B6A57B2, 0x26508E6D, 0x1EA119FA,
                                 0x3D4233DD, 0x2A1462B3)):
            if (top >> i) & 1:
                chk ^= gen
    return chk


def bech32_p2wpkh(hash160):
    data = [0]
    acc = bits = 0
    for b in hash160:
        acc = (acc << 8) | b
        bits += 8
        while bits >= 5:
            bits -= 5
            data.append((acc >> bits) & 31)
    if bits:
        data.append((acc << (5 - bits)) & 31)
    hrp = [ord(c) >> 5 for c in "bc"] + [0] + [ord(c) & 31 for c in "bc"]
    pm = _polymod(hrp + data + [0] * 6) ^ 1
    data += [(pm >> 5 * (5 - i)) & 31 for i in range(6)]
    return "bc1" + "".join(CHARSET[d] for d in data)


def hash160_of(pubkey):
    try:
        return hashlib.new("ripemd160", hashlib.sha256(pubkey).digest()).digest(), True
    except Exception:
        return hashlib.sha256(pubkey).digest()[:20], False


def on_curve_x(x):
    y2 = (pow(x, 3, P) + 7) % P
    y = pow(y2, (P + 1) // 4, P)
    return y if y * y % P == y2 else None


def construct(k, s_val):
    """Author build: k, s, fixed text -> r, header, d, Q, address."""
    r_point = oracle.mul_jac(k)
    r = r_point[0] % N
    header = 39 + (r_point[1] & 1) + (2 if r_point[0] >= N else 0)
    d = (s_val * k - Z_SYN) * oracle.inv(r, N) % N
    q = oracle.mul_jac(d)
    pub = oracle.compress(q)
    h160, real_h160 = hash160_of(pub)
    # verify: signature equation + (sampled by caller) recovery
    assert s_val == (oracle.inv(k, N) * (Z_SYN + r * d)) % N
    return {"r": r, "header": header, "d": d, "pub": pub,
            "addr": bech32_p2wpkh(h160), "real_h160": real_h160,
            "r_point": r_point}


def sample_s(rng, glyphs, need_len32):
    """Author chooses s: 9 distinct nonzero bytes (1-based indices).
    If need_len32, rejection-sample until selected glyphs total exactly
    32 codepoints (the H-body length). Returns (s_val, idx_sorted,
    idx_order, attempts)."""
    attempts = 0
    while True:
        attempts += 1
        idx_order = rng.sample(range(1, 256), 9)  # nonzero, distinct
        idx_sorted = sorted(idx_order)
        if need_len32:
            total = sum(len(glyphs[i - 1]) for i in idx_sorted)
            if total != 32:
                continue
        s_val = int.from_bytes(bytes(idx_order), "big")
        return s_val, [i - 1 for i in idx_sorted], [i - 1 for i in idx_order], attempts


def main():
    glyphs = load_glyphs()
    hits = 0

    # ---------- 0. published-artifact facts the sim must match ----------
    print("== published constraints ==")
    print("header=%d r_bits=%d r_lead_byte=%02x s_bits=%d s_bytes=%s"
          % (HEADER, R_REAL.bit_length(), R_REAL >> 248,
             S_REAL.bit_length(), S_BYTES.hex()))
    print("s_all_odd=%s s_distinct=%s s_nonzero=%s s_sum=%d s_xor=%02x"
          % (all(b & 1 for b in S_BYTES), len(set(S_BYTES)) == 9,
             all(S_BYTES), sum(S_BYTES),
             __import__("functools").reduce(int.__xor__, S_BYTES)))
    print("p_all_odd_if_uniform=2^-9=%.5f p_distinct_nonzero_if_uniform=%.4f"
          % (2 ** -9,
             math.prod((255 - i) / 256 for i in range(9))))
    sel_real = sorted(b - 1 for b in S_BYTES)
    body_real = b"".join(sel9_chunks(glyphs, sel_real))
    print("real_sel9_positions=%s arms=%s body_len=%d body_eq_claimed_H=%s"
          % ([i + 1 for i in sel_real],
             "".join("A" if i % 2 == 0 else "B" for i in sel_real),
             len(body_real), body_real == CLAIMED_H[1:]))
    assert body_real == CLAIMED_H[1:]
    y_h = on_curve_x(int.from_bytes(body_real, "big"))
    print("H_on_curve=%s H_y_parity=%s H_prefix=%02x"
          % (y_h is not None, (y_h & 1) if y_h else None, CLAIMED_H[0]))
    ranks = [sorted(S_BYTES).index(b) for b in S_BYTES]
    inversions = sum(1 for i in range(9) for j in range(i + 1, 9)
                     if S_BYTES[i] > S_BYTES[j])
    print("s_order_ranks=%s inversions=%d_of_36 (sorted s would be 0)"
          % (ranks, inversions))
    stream = low_stream(glyphs)
    from collections import Counter
    cnt = Counter(stream)
    entropy = -sum((c / len(stream)) * math.log2(c / len(stream))
                   for c in cnt.values())
    print("real_stream cps=%d mean_cp_per_glyph=%.3f distinct_low_bytes=%d "
          "byte_entropy=%.3f_bits modifier_byte_frac=%.3f"
          % (len(stream), len(stream) / 256, len(cnt), entropy,
             sum(1 for b in stream if b in MODIFIER_BYTES) / len(stream)))
    base_low = base_stream(glyphs)
    print("base_low distinct=%d_of_256 coverage=%.3f "
          "(k-first-then-encode byte match ceiling)"
          % (len(set(base_low)), len(set(base_low)) / 256))
    # bech32 KAT against published hash160 -> address
    kat = bech32_p2wpkh(bytes.fromhex(oracle.PUZZLE["hash160"]))
    print("bech32_kat=%s" % (kat == oracle.TARGET_ADDRESS))
    assert kat == oracle.TARGET_ADDRESS
    _, ripemd_ok = hash160_of(oracle.TARGET_PUBKEY)
    print("ripemd160_available=%s (synthetic addresses %s)"
          % (ripemd_ok, "real P2WPKH" if ripemd_ok else "shape-only fallback"))

    # ---------- 1. H / s-selection search cost (author side) ----------
    print("== s-selection statistics (synthetic, real glyph multiset) ==")
    rng = random.Random(20261211)
    # s byte b (1..255) selects position b: position 256 is unreachable,
    # byte 0 unused. Pools are 0-based positions 0..254 (arm A = even).
    for label, pool in (("any_position_1_to_255", list(range(255))),
                        ("armA_only_odd_bytes", list(range(0, 255, 2)))):
        trials = len32 = oncurve = prefix03 = 0
        for _ in range(20000):
            idx = sorted(rng.sample(pool, 9))
            trials += 1
            if sum(len(glyphs[i]) for i in idx) != 32:
                continue
            len32 += 1
            body = b"".join(sel9_chunks(glyphs, idx))
            y = on_curve_x(int.from_bytes(body, "big"))
            if y is None:
                continue
            oncurve += 1
            if y & 1:
                prefix03 += 1
        print("%s trials=%d p_len32=%.4f p_oncurve_given_len32=%.4f "
              "p_prefix03_given_oncurve=%.4f p_len32_and_oncurve=%.5f "
              "expected_author_tries=%.1f"
              % (label, trials, len32 / trials,
                 oncurve / max(len32, 1), prefix03 / max(oncurve, 1),
                 oncurve / trials, trials / max(oncurve, 1)))

    # ---------- 2. end-to-end construction per assembly rule ----------
    print("== synthetic construction: %d trials/rule ==" % TRIALS)
    examples = {}
    for name, fn, need_len32 in RULES:
        rng = random.Random(1000 + sum(name.encode()))
        hdr39 = r_lt_2_255 = q_odd = 0
        r_bits = d_bits = k_distinct = k_modbytes = 0
        s_attempts = 0
        for t in range(TRIALS):
            g = glyphs[:]
            rng.shuffle(g)
            s_val, si, so, att = sample_s(rng, g, need_len32)
            s_attempts += att
            if fn is None:
                k_bytes = rng.randbytes(32)
            else:
                k_bytes = fn(g, si, so)
            assert len(k_bytes) == 32, (name, len(k_bytes))
            k = int.from_bytes(k_bytes, "big") % N
            if k == 0:
                k = 1
            built = construct(k, s_val)
            hdr39 += built["header"] == 39
            r_lt_2_255 += built["r"] < 2 ** 255
            q_odd += built["pub"][0] == 3
            r_bits += built["r"].bit_length()
            d_bits += built["d"].bit_length()
            k_distinct += len(set(k_bytes))
            k_modbytes += sum(1 for b in k_bytes if b in MODIFIER_BYTES)
            if t == 0:
                # full recovery check once per rule: Q = r^-1(sR - zG)
                rec = oracle.mul_jac(
                    oracle.inv(built["r"], N),
                    oracle.add(oracle.mul_jac(s_val, built["r_point"]),
                               oracle.mul_jac(N - Z_SYN % N)))
                assert oracle.compress(rec) == built["pub"], name
                examples[name] = (k, built)
        print("rule=%s header39=%.2f r_bits_mean=%.1f p_r_lt_2^255=%.2f "
              "d_bits_mean=%.1f Q_prefix03=%.2f k_distinct_bytes=%.1f "
              "k_modifier_bytes=%.1f s_sample_attempts_mean=%.1f"
              % (name, hdr39 / TRIALS, r_bits / TRIALS,
                 r_lt_2_255 / TRIALS, d_bits / TRIALS, q_odd / TRIALS,
                 k_distinct / TRIALS, k_modbytes / TRIALS,
                 s_attempts / TRIALS))
    for name in ("sel9_sorted_low", "xor_fold_base256", "random_k_CONTROL"):
        k, built = examples[name]
        print("synthetic_example rule=%s k=%064x header=%d r=%064x "
              "d_synthetic=%064x pub=%s addr=%s"
              % (name, k, built["header"], built["r"], built["d"],
                 built["pub"].hex(), built["addr"]))

    # ---------- 3. sensitivity / invariance fingerprints ----------
    print("== sensitivity: P(k changes) under one-glyph perturbations ==")
    for name, fn, need_len32 in RULES:
        if fn is None:
            print("rule=%s (control: image-independent)" % name)
            continue
        rng = random.Random(777)
        ch_replace = ch_tone = ch_shuffle = ch_armswap = 0
        reps = 200
        for _ in range(reps):
            g = glyphs[:]
            rng.shuffle(g)
            _, si, so, _ = sample_s(rng, g, need_len32)
            k0 = fn(g, si, so)
            i = rng.randrange(256)
            g2 = g[:]
            g2[i] = glyphs[rng.randrange(256)]
            ch_replace += fn(g2, si, so) != k0
            # tone flip: change/remove a skin modifier on one glyph
            g3 = [list(x) for x in g]
            j = rng.randrange(256)
            g3[j] = [cp for cp in g3[j] if cp not in SKIN_CPS]
            ch_tone += fn(g3, si, so) != k0
            g4 = g[:]
            rng.shuffle(g4)
            ch_shuffle += fn(g4, si, so) != k0
            g5 = g[1::2] + g[0::2]  # arm blocks swapped (si/so stale: intended)
            try:
                ch_armswap += fn(g5, si, so) != k0
            except Exception:
                ch_armswap += 1
        p = ch_replace / reps
        print("rule=%s p_change_1replace=%.3f p_survive_8_errors~%.4f "
              "p_change_tone_strip1=%.3f p_change_shuffle=%.3f "
              "p_change_armswap=%.3f"
              % (name, p, (1 - p) ** 8, ch_tone / reps,
                 ch_shuffle / reps, ch_armswap / reps))

    # ---------- 4. timing: what "4 ms" can and cannot cover ----------
    print("== timing (this CI machine, indicative only) ==")
    rng = random.Random(42)
    s_val, si, so, _ = sample_s(rng, glyphs, True)
    k = int.from_bytes(rule_sel9_sorted(glyphs, si, so), "big") % N
    r = oracle.mul_jac(k)[0] % N
    t0 = time.perf_counter()
    for _ in range(2000):
        d = (s_val * k - Z_SYN) * oracle.inv(r, N) % N
    print("algebra_d_solve_ms=%.4f" % ((time.perf_counter() - t0) / 2))
    t0 = time.perf_counter()
    for _ in range(50):
        oracle.mul_jac(k)
    print("one_mul_jac_pure_python_ms=%.3f"
          % ((time.perf_counter() - t0) * 20))
    t0 = time.perf_counter()
    for _ in range(2000):
        rule_sel9_sorted(glyphs, si, so)
        oracle.message_z(oracle.SIGNED_TEXT)
    print("assembly_plus_z_double_sha256_ms=%.4f"
          % ((time.perf_counter() - t0) / 2))

    # ---------- 5. surviving exact forms vs REAL transcription ----------
    # Not covered by 001 (constants/claim-x algebra), 005 (class/tone/
    # gender streams, full folds, bit streams), 009 (utf8/low windows,
    # tones, dups, s9 tilings, names). Counted, one mul each, both roles.
    print("== real transcription: surviving exact forms as k/d ==")
    cands = []

    def add(label, k_bytes):
        if isinstance(k_bytes, int):
            cands.append((label, k_bytes % N))
        elif len(k_bytes) == 32:
            cands.append((label, int.from_bytes(k_bytes, "big") % N))

    si = sel_real
    so = [b - 1 for b in S_BYTES]
    chunks_sorted = sel9_chunks(glyphs, si)
    add("sel9_sorder_low", b"".join(sel9_chunks(glyphs, so)))
    add("sel9_peremoji_rev_sorted", b"".join(c[::-1] for c in chunks_sorted))
    add("sel9_peremoji_rev_sorder",
        b"".join(c[::-1] for c in sel9_chunks(glyphs, so)))
    add("sel9_chunk_rev_sorted", b"".join(chunks_sorted[::-1]))
    add("sel9_chunk_rev_sorder", b"".join(sel9_chunks(glyphs, so)[::-1]))
    add("sel9_body_sorted_bytes_asc", bytes(sorted(body_real)))
    add("sel9_body_sorted_bytes_desc", bytes(sorted(body_real, reverse=True)))
    add("sel9_body_xor_tiled_s",
        bytes(b ^ S_BYTES[i % 9] for i, b in enumerate(body_real)))
    for rot in (sum(S_BYTES) % 32, S_BYTES[0] % 32, 9):
        add("sel9_body_rotate_bytes_%d" % rot,
            body_real[rot:] + body_real[:rot])
    add("sel9_sum_of_emoji_ints",
        sum(int.from_bytes(c, "big") for c in chunks_sorted))
    prod = 1
    for c in chunks_sorted:
        prod = prod * int.from_bytes(c, "big") % N
    add("sel9_product_of_emoji_ints", prod)
    arm_a, arm_b = glyphs[0::2], glyphs[1::2]
    add("armA_xor_fold", fold(base_stream(arm_a), "xor"))
    add("armB_xor_fold", fold(base_stream(arm_b), "xor"))
    add("armA_sum_fold", fold(base_stream(arm_a), "sum"))
    add("armB_sum_fold", fold(base_stream(arm_b), "sum"))
    for off in range(4):
        add("armA_stride4_base_off%d" % off, base_stream(arm_a)[off::4])
        add("armB_stride4_base_off%d" % off, base_stream(arm_b)[off::4])
    for off in range(8):
        add("full_stride8_base_off%d" % off, base_stream(glyphs)[off::8])
    la, lb = low_stream(arm_a), low_stream(arm_b)
    inter = bytearray()
    for i in range(max(len(la), len(lb))):
        if i < len(la):
            inter.append(la[i])
        if i < len(lb):
            inter.append(lb[i])
    add("arm_low_streams_byte_interleave_first32", bytes(inter[:32]))
    add("low_stream_even_cps_first32", stream[0::2][:32])
    add("low_stream_odd_cps_first32", stream[1::2][:32])
    add("altxor_fold_base256", fold(base_stream(glyphs), "altxor"))
    add("poly31_fold_base256", fold(base_stream(glyphs), "poly"))
    add("altxor_fold_lowstream", fold(stream, "altxor"))
    add("poly31_fold_lowstream", fold(stream, "poly"))
    add("bit_base_msb", pack_bits([(x[0] >> 7) & 1 for x in glyphs]))
    add("bit_cp_count_parity", pack_bits([len(x) & 1 for x in glyphs]))
    add("bit_armA_base_lsb_x2", pack_bits([x[0] & 1 for x in arm_a] * 2))
    add("sum_base_codepoints", sum(x[0] for x in glyphs))
    add("sum_all_codepoints", sum(cp for x in glyphs for cp in x))
    add("sel9_positions_as_bytes_tiled",
        bytes((S_BYTES * 4)[:32]))

    seen = set()
    tried = 0
    for label, cand in cands:
        if cand in seen or cand == 0:
            continue
        seen.add(cand)
        tried += 1
        pt = oracle.mul_jac(cand)
        if pt[0] % N == R_REAL:
            hits += 1
            print("HIT role=k label=%s" % label)
        if oracle.compress(pt) == oracle.TARGET_PUBKEY:
            hits += 1
            print("HIT role=d label=%s" % label)
    print("real_candidates_generated=%d unique_tried=%d" % (len(cands), tried))
    print("attempts=%d" % (len(RULES) * TRIALS + tried))
    print("hits=%d" % hits)
    return 0


if __name__ == "__main__":
    sys.exit(main())
