#!/usr/bin/env python3
"""Seat 028: is the complementary 247 a checksum/parity carrier?

Proven (seat 003): the 9 significant s bytes are 1-based positions
(11, 41, 43, 91, 137, 161, 171, 177, 217, all arm A) whose emojis,
codepoint low bytes in ascending draw order, give the 32-byte body of
point H. Seat 014 closed the complement as a plain windowed payload;
seat 015 showed H itself carries zero redundancy; seat 020 ranked a
redundancy/checksum hunt in the filler: if sel9/arm-A is the payload,
do the other 247 glyphs (or arm B alone) encode a checksum of it that
would let a solver detect transcription errors?

Battery: 14 carrier streams (complement / complement-arm-A / arm-B /
full, low-byte, first/last-byte, tone, codepoint-count and per-emoji
xor/sum readings) x 8 payload readings (sel9 low bytes = H body,
sel9 in s order, arm-A low/first, s bytes, r bytes, target x, sel9
tones) x 15 checksum functions (sum mod 256/255/65536, xor8, byte
parity, popcount mod 256, weighted sum mod 256/255, CRC-8, CRC-16
CCITT, CRC-32, FNV-1a-32, poly-31 mod 2^16, first byte, last byte),
plus constant relations F(carrier) in {0, all-ones} and tone-histogram
relations mod 9/16/32. A match is scored in bits, log2(output space).

Chance controls (seeded, deterministic): the identical battery on
(a) 100 random arm-A 9-subsets with exactly 32 codepoints, (b) 100
random any-arm 9-subsets with exactly 32 codepoints, (c) 100 shuffles
of the 256 emojis with the sel9 positions held fixed. A real relation
is notable only if it is strong (output space >= 2^16) or the real
score beats every control score; byte-level matches are expected by
chance in a battery this size and prove nothing alone.

Exploitation, run regardless so a verified relation is used at once:
xor/sum folds of carrier streams into 32 bytes; H body xor carrier
pads (head/tail/fold/tiled checksum bytes); arm-A xor arm-B heads and
tails; checksum-delta correction -- for sum/xor mismatches between
carrier and sel9 (and vs 0), apply the delta (add/xor) at each of the
32 body positions, the position being the one thing a checksum cannot
name; single-byte parity flips; tone-byte +-1 steps; tiled CRC-32 /
FNV-1a checksum scalars. Every unique candidate is oracle-tested as
k (x(k*G) mod n == r, z-free) and as d (compress == target pubkey).
A hit prints HIT + role counts only, never the value. Exit 0.
"""
import binascii
import csv
import math
import operator
import os
import random
import sys
from functools import reduce

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
import oracle  # noqa: E402

KNOWN_BODY = bytes.fromhex(
    "1dffd7ff0d400f0afcc3fdcefc0d400f0da10f3a390f77ff0d400f68fe0d080f")
SEED = 20261211
N_CONTROLS = 100

# --- load transcription -----------------------------------------------------
CSV_PATH = os.path.join(HERE, "..", "002-emoji-transcription",
                        "transcription.csv")
rows = {}
arm_field = {}
with open(CSV_PATH, newline="", encoding="utf-8") as fh:
    for rec in csv.DictReader(fh):
        pos = int(rec["index"])
        rows[pos] = [int(tok, 16) for tok in rec["codepoints_hex"].split()]
        arm_field[pos] = rec["arm"]
ORDER = [rows[p] for p in range(1, 257)]
arm_parity_ok = sum(
    1 for p in range(1, 257)
    if arm_field[p] == ("A" if p % 2 == 1 else "B"))

header, r_val, s_val = oracle.decode_signature()
S_BYTES = list(s_val.to_bytes(9, "big"))
SEL_ORDER = list(S_BYTES)
R_BYTES = r_val.to_bytes(32, "big")
TARGET_X = oracle.TARGET_PUBKEY[1:]


# --- per-emoji readings ------------------------------------------------------
def tone_values(cps):
    return [cp - 0x1F3FA for cp in cps if 0x1F3FB <= cp <= 0x1F3FF]


def low_stream(order, positions):
    out = bytearray()
    for p in positions:
        for cp in order[p - 1]:
            out.append(cp & 0xFF)
    return bytes(out)


def byte_stream(order, positions, kind):
    out = bytearray()
    for p in positions:
        cps = order[p - 1]
        if kind == "first":
            out.append(cps[0] & 0xFF)
        elif kind == "last":
            out.append(cps[-1] & 0xFF)
        elif kind == "tonesum":
            out.append(sum(tone_values(cps)) & 0xFF)
        elif kind == "cpcount":
            out.append(len(cps) & 0xFF)
        elif kind == "emojixor":
            out.append(reduce(operator.xor, [cp & 0xFF for cp in cps], 0))
        elif kind == "emojisum":
            out.append(sum(cp & 0xFF for cp in cps) & 0xFF)
    return bytes(out)


def tone_hist(order, positions):
    hist = [0] * 6
    for p in positions:
        tones = tone_values(order[p - 1])
        if not tones:
            hist[0] += 1
        for t in tones:
            hist[t] += 1
    return hist


def build_context(order, sel_order):
    """Carrier streams, payload readings and tone histograms."""
    sel = sorted(sel_order)
    sel_set = set(sel)
    comp = [p for p in range(1, 257) if p not in sel_set]
    arm_a = [p for p in range(1, 257) if p % 2 == 1]
    arm_b = [p for p in range(1, 257) if p % 2 == 0]
    comp_a = [p for p in arm_a if p not in sel_set]
    carriers = {
        "comp_low": low_stream(order, comp),
        "compA_low": low_stream(order, comp_a),
        "armB_low": low_stream(order, arm_b),
        "full_low": low_stream(order, list(range(1, 257))),
        "comp_first": byte_stream(order, comp, "first"),
        "comp_last": byte_stream(order, comp, "last"),
        "compA_first": byte_stream(order, comp_a, "first"),
        "armB_first": byte_stream(order, arm_b, "first"),
        "comp_tones": byte_stream(order, comp, "tonesum"),
        "armB_tones": byte_stream(order, arm_b, "tonesum"),
        "comp_cpcount": byte_stream(order, comp, "cpcount"),
        "comp_emojixor": byte_stream(order, comp, "emojixor"),
        "comp_emojisum": byte_stream(order, comp, "emojisum"),
        "armB_emojixor": byte_stream(order, arm_b, "emojixor"),
    }
    payloads = {
        "sel_low": low_stream(order, sel),
        "sel_sorder_low": low_stream(order, sel_order),
        "armA_low": low_stream(order, arm_a),
        "armA_first": byte_stream(order, arm_a, "first"),
        "s_bytes": bytes(S_BYTES),
        "r_bytes": R_BYTES,
        "target_x": TARGET_X,
        "sel_tones": byte_stream(order, sel, "tonesum"),
    }
    hists = {
        "comp": tone_hist(order, comp),
        "compA": tone_hist(order, comp_a),
        "armB": tone_hist(order, arm_b),
        "sel": tone_hist(order, sel),
        "armA": tone_hist(order, arm_a),
    }
    return carriers, payloads, hists


# --- checksum functions -------------------------------------------------------
CRC16_TABLE = []
for _b in range(256):
    _crc = _b << 8
    for _ in range(8):
        _crc = ((_crc << 1) ^ 0x1021) & 0xFFFF if _crc & 0x8000 \
            else (_crc << 1) & 0xFFFF
    CRC16_TABLE.append(_crc)


CRC8_TABLE = []
for _b in range(256):
    _crc = _b
    for _ in range(8):
        _crc = ((_crc << 1) ^ 0x07) & 0xFF if _crc & 0x80 \
            else (_crc << 1) & 0xFF
    CRC8_TABLE.append(_crc)


def fn_crc8(data):
    crc = 0
    for b in data:
        crc = CRC8_TABLE[crc ^ b]
    return crc


def fn_crc16(data):
    crc = 0xFFFF
    for b in data:
        crc = ((crc << 8) ^ CRC16_TABLE[((crc >> 8) ^ b) & 0xFF]) & 0xFFFF
    return crc


def fn_fnv32(data):
    h = 2166136261
    for b in data:
        h = ((h ^ b) * 16777619) & 0xFFFFFFFF
    return h


def fn_poly31(data):
    h = 0
    for b in data:
        h = (h * 31 + b) & 0xFFFF
    return h


def fn_wsum(data, mod):
    return sum((i + 1) * b for i, b in enumerate(data)) % mod


FUNCTIONS = [
    ("sum256", lambda d: sum(d) % 256, 256),
    ("sum255", lambda d: sum(d) % 255, 255),
    ("sum65536", lambda d: sum(d) % 65536, 65536),
    ("xor8", lambda d: reduce(operator.xor, d, 0), 256),
    ("parity", lambda d: int.from_bytes(d, "big").bit_count() & 1, 2),
    ("popcount256",
     lambda d: int.from_bytes(d, "big").bit_count() % 256, 256),
    ("wsum256", lambda d: fn_wsum(d, 256), 256),
    ("wsum255", lambda d: fn_wsum(d, 255), 255),
    ("crc8", fn_crc8, 256),
    ("crc16", fn_crc16, 65536),
    ("crc32", lambda d: binascii.crc32(d) & 0xFFFFFFFF, 4294967296),
    ("fnv32", fn_fnv32, 4294967296),
    ("poly31_16", fn_poly31, 65536),
    ("first_byte", lambda d: d[0] if d else 0, 256),
    ("last_byte", lambda d: d[-1] if d else 0, 256),
]


def battery(carriers, payloads, hists):
    """All checksum relations; returns counts, score and match names."""
    cvals = {}
    for name, data in carriers.items():
        cvals[name] = {}
        for fname, fn, space in FUNCTIONS:
            cvals[name][fname] = fn(data)
    pvals = {}
    for name, data in payloads.items():
        pvals[name] = {}
        for fname, fn, space in FUNCTIONS:
            pvals[name][fname] = fn(data)
    total = 0
    expected = 0.0
    expected_big = 0.0
    matches = 0
    matches_big = 0
    score = 0.0
    strong = []
    big_names = []

    def record(label, space, hit):
        nonlocal total, expected, matches, matches_big, score
        nonlocal expected_big
        total += 1
        expected += 1.0 / space
        if space >= 255:
            expected_big += 1.0 / space
        if hit:
            matches += 1
            score += math.log2(space)
            if space >= 255:
                matches_big += 1
                big_names.append(label + " space=" + str(space))
            if space >= 65536:
                strong.append(label + " space=" + str(space))

    for cname in carriers:
        for pname in payloads:
            for fname, fn, space in FUNCTIONS:
                record(cname + " " + fname + " == " + pname, space,
                       cvals[cname][fname] == pvals[pname][fname])
    for cname in carriers:
        for fname, fn, space in FUNCTIONS:
            record(cname + " " + fname + " == 0", space,
                   cvals[cname][fname] == 0)
            record(cname + " " + fname + " == all-ones", space,
                   cvals[cname][fname] == space - 1)
    for cname in ("comp", "compA", "armB"):
        for pname in ("sel", "armA"):
            for tone in range(6):
                for mod in (9, 16, 32):
                    record("hist " + cname + " tone" + str(tone)
                           + " mod" + str(mod) + " == hist " + pname,
                           mod,
                           hists[cname][tone] % mod
                           == hists[pname][tone] % mod)
    for cname in ("comp", "compA", "armB"):
        for tone in range(6):
            for mod in (9, 16, 32):
                record("hist " + cname + " tone" + str(tone)
                       + " mod" + str(mod) + " == 0", mod,
                       hists[cname][tone] % mod == 0)
    return {
        "total": total, "expected": expected,
        "expected_big": expected_big, "matches": matches,
        "matches_big": matches_big, "score": score,
        "strong": strong, "big_names": big_names,
        "cvals": cvals, "pvals": pvals,
    }


# --- real battery --------------------------------------------------------------
carriers, payloads, hists = build_context(ORDER, SEL_ORDER)
print("seat028 filler-checksum")
print("rows=256 arm_parity_matches=" + str(arm_parity_ok) + "/256")
print("sel_positions=" + ",".join(str(p) for p in sorted(SEL_ORDER)))
print("sel_body_matches_known=" + str(payloads["sel_low"] == KNOWN_BODY))
print("sel_body_len=" + str(len(payloads["sel_low"]))
      + " comp_low_len=" + str(len(carriers["comp_low"]))
      + " compA_low_len=" + str(len(carriers["compA_low"]))
      + " armB_low_len=" + str(len(carriers["armB_low"]))
      + " full_low_len=" + str(len(carriers["full_low"])))
print("tone_hist_comp=" + ",".join(str(x) for x in hists["comp"])
      + " tone_hist_sel=" + ",".join(str(x) for x in hists["sel"])
      + " tone_hist_armA=" + ",".join(str(x) for x in hists["armA"])
      + " tone_hist_armB=" + ",".join(str(x) for x in hists["armB"]))

real = battery(carriers, payloads, hists)
print("relations_total=" + str(real["total"])
      + " expected_matches=" + format(real["expected"], ".2f")
      + " expected_big=" + format(real["expected_big"], ".2f"))
print("real_matches=" + str(real["matches"])
      + " real_matches_big=" + str(real["matches_big"])
      + " real_score_bits=" + format(real["score"], ".2f")
      + " real_strong=" + str(len(real["strong"])))
for name in real["big_names"]:
    print("match_big " + name)
for name in real["strong"]:
    print("STRONG " + name)

# --- chance controls ------------------------------------------------------------
rng = random.Random(SEED)
arm_a_pos = [p for p in range(1, 257) if p % 2 == 1]
all_pos = list(range(1, 257))


def random_subset(pool):
    while True:
        pick = rng.sample(pool, 9)
        if sum(len(ORDER[p - 1]) for p in pick) == 32:
            return pick


def run_controls(label, make_context):
    scores = []
    bigs = []
    strong_total = 0
    for _ in range(N_CONTROLS):
        c, p, h = make_context()
        res = battery(c, p, h)
        scores.append(res["score"])
        bigs.append(res["matches_big"])
        strong_total += len(res["strong"])
    mean_score = sum(scores) / len(scores)
    mean_big = sum(bigs) / len(bigs)
    ge_score = sum(1 for s in scores if s >= real["score"])
    ge_big = sum(1 for b in bigs if b >= real["matches_big"])
    print("control " + label + " n=" + str(N_CONTROLS)
          + " mean_score_bits=" + format(mean_score, ".2f")
          + " max_score_bits=" + format(max(scores), ".2f")
          + " mean_matches_big=" + format(mean_big, ".2f")
          + " max_matches_big=" + str(max(bigs))
          + " controls_ge_real_score=" + str(ge_score)
          + " controls_ge_real_big=" + str(ge_big)
          + " strong_in_controls=" + str(strong_total))
    return max(scores)


max_ctrl = 0.0
max_ctrl = max(max_ctrl, run_controls(
    "random_armA9_cp32",
    lambda: build_context(ORDER, random_subset(arm_a_pos))))
max_ctrl = max(max_ctrl, run_controls(
    "random_any9_cp32",
    lambda: build_context(ORDER, random_subset(all_pos))))


def shuffled_context():
    order = list(ORDER)
    rng.shuffle(order)
    return build_context(order, SEL_ORDER)


max_ctrl = max(max_ctrl, run_controls("shuffled256_sel_fixed",
                                      shuffled_context))
notable = bool(real["strong"]) or real["score"] > max_ctrl
print("notable_relation=" + str(notable)
      + " real_score_bits=" + format(real["score"], ".2f")
      + " max_control_score_bits=" + format(max_ctrl, ".2f"))

# --- exploitation candidates -----------------------------------------------------
body = payloads["sel_low"]
candidates = []


def fold32(data, mode, reverse):
    src = data[::-1] if reverse else data
    out = bytearray(32)
    for i, b in enumerate(src):
        if mode == "xor":
            out[i % 32] ^= b
        else:
            out[i % 32] = (out[i % 32] + b) & 0xFF
    return bytes(out)


def xor_bytes(a, b):
    return bytes(x ^ y for x, y in zip(a, b))


fold_sources = {
    "comp": carriers["comp_low"],
    "compA": carriers["compA_low"],
    "armB": carriers["armB_low"],
    "full": carriers["full_low"],
    "armA": payloads["armA_low"],
}
for name, data in fold_sources.items():
    for mode in ("xor", "sum"):
        for reverse in (False, True):
            candidates.append(fold32(data, mode, reverse))

comp_low = carriers["comp_low"]
armb_low = carriers["armB_low"]
compa_low = carriers["compA_low"]
arma_low = payloads["armA_low"]
pads = [
    comp_low[:32], comp_low[-32:], armb_low[:32], compa_low[:32],
    fold32(comp_low, "xor", False),
    bytes([real["cvals"]["comp_low"]["xor8"]]) * 32,
    bytes([real["cvals"]["comp_low"]["sum256"]]) * 32,
    real["cvals"]["comp_low"]["crc32"].to_bytes(4, "big") * 8,
]
for pad in pads:
    candidates.append(xor_bytes(body, pad))
candidates.append(xor_bytes(arma_low[:32], armb_low[:32]))
candidates.append(xor_bytes(arma_low[-32:], armb_low[-32:]))
candidates.append(xor_bytes(arma_low[:32], armb_low[:32][::-1]))
candidates.append(xor_bytes(arma_low[-32:], armb_low[-32:][::-1]))

# Checksum-delta correction at every body position.
deltas = set()
for cname in ("comp_low", "armB_low"):
    for fname in ("sum256", "xor8"):
        cval = real["cvals"][cname][fname]
        for target in (real["pvals"]["sel_low"][fname], 0):
            deltas.add(("add", (target - cval) % 256))
            deltas.add(("xor", target ^ cval))
deltas = sorted(d for d in deltas if d[1] != 0)
print("delta_corrections=" + str(len(deltas)))
for op, delta in deltas:
    for i in range(32):
        cand = bytearray(body)
        if op == "add":
            cand[i] = (cand[i] + delta) & 0xFF
        else:
            cand[i] = cand[i] ^ delta
        candidates.append(bytes(cand))

# Single-byte parity flips and tone-byte steps.
for i in range(32):
    cand = bytearray(body)
    cand[i] ^= 1
    candidates.append(bytes(cand))
tone_sites = [i for i, b in enumerate(body) if 0xFB <= b <= 0xFF]
print("tone_sites_in_body=" + str(len(tone_sites)))
for i in tone_sites:
    for step in (1, -1):
        cand = bytearray(body)
        cand[i] = (cand[i] + step) & 0xFF
        candidates.append(bytes(cand))

# Tiled checksum scalars from every carrier.
for cname in carriers:
    candidates.append(
        real["cvals"][cname]["crc32"].to_bytes(4, "big") * 8)
    candidates.append(
        real["cvals"][cname]["fnv32"].to_bytes(4, "big") * 8)

unique = sorted(set(candidates))
print("candidates_generated=" + str(len(candidates))
      + " candidates_unique=" + str(len(unique)))

hits_k = 0
hits_d = 0
muls = 0
skipped_zero = 0
for cand in unique:
    scalar = int.from_bytes(cand, "big") % oracle.N
    if scalar == 0:
        skipped_zero += 1
        continue
    muls += 1
    point = oracle.mul_jac(scalar)
    if point is not None and point[0] % oracle.N == r_val:
        hits_k += 1
        print("HIT role=k count=" + str(hits_k))
    if point is not None and oracle.compress(point) == oracle.TARGET_PUBKEY:
        hits_d += 1
        print("HIT role=d count=" + str(hits_d))

print("attempts=" + str(real["total"] * (1 + 3 * N_CONTROLS)
                         + len(candidates)))
print("oracle_muls=" + str(muls) + " skipped_zero=" + str(skipped_zero))
print("hits_k=" + str(hits_k) + " hits_d=" + str(hits_d)
      + " hits=" + str(hits_k + hits_d))
print("verdict notable_relation=" + str(notable)
      + " strong=" + str(len(real["strong"])))
