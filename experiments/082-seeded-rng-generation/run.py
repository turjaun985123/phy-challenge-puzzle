#!/usr/bin/env python3
"""Seat 082 seeded RNG generation-script reconstruction (Batch 09).

Question (seat 080 Batch 09 item 2): was the 256-emoji set, or its
draw order, produced by a seeded RNG script -- Python random
shuffle/sample over a candidate emoji universe, or a JS/other PRNG
shuffle -- with a seed an author would plausibly pick (date,
headline/census numbers, s-derived values, or a small integer)?
Seat 066 rejected deterministic ordered/sorted/library orders and
left sample-then-shuffle undecided; seat 020 used seeded shuffles
only as a simulation null and never searched seeds against the
actual order. This seat searches a counted seed set against the
actual transcription order, and checks named-seed RNG outputs as
candidate scalars.

Universes are permutations of the 256 transcribed rows (row id =
0-based draw index), differing only in the initial list order an
author script would shuffle/sample from: sorted codepoint tuple,
name alphabetical, base-first, equivalence-class key, draw order,
reversed sorted tuple. A second, expanded pool models sampling
from a larger emoji pool: each row contributes its exact sequence,
its tone-stripped sequence, and its five skin-tone variants
(replacement if it carries a tone, insertion after the first
codepoint otherwise), deduplicated per row; the pool is sorted by
variant tuple. Sampling 256 from that pool is scored by how many
sampled entries are exact transcription sequences.

Pre-registered signal thresholds (fixed before CI, printed by
code): a permutation trial is a SIGNAL only if |Spearman rho| >=
0.35 (about 5.6 null sd at n=256, Bonferroni-safe over the
43,362 scored trials), or fixed positions >= 12, or forward
adjacent draw pairs
>= 12 (both null means are about 1). SUPPORTED needs |rho| >=
0.90 or fixed >= 128, i.e. near-exact order allowing transcription
noise. Expanded-pool sampling is a signal only if exact-sequence
count reaches max(64, hypergeometric mean + 12 sd). A 2000-draw
permutation control distribution is computed in-run and printed
beside the best trial values; best-of-many exceeding a single-draw
control quantile is expected and is not by itself a signal.

Candidate scalars: small seeds 0..9999 first getrandbits(256);
named int seeds getrandbits(256) both endian readings, randint,
the seed value itself, and JS/other PRNG byte streams; named int
and string seeds getrandbits(256) drawn after a shuffle/sample of
the primary universe or the expanded pool (script generates the
list, then k, from one RNG stream). Each unique valid candidate
gets one mul_jac, checked as k (x mod n == r, z-free) and as d
(compressed point vs target pubkey). A hit prints HIT + family
only, never the scalar. Deterministic, pure stdlib, exit 0 on a
clean negative. No local execution was performed (CI only law).
"""
import calendar
import csv
import math
import os
import random
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
sys.path.insert(0, os.path.join(ROOT, "tools"))
import oracle  # noqa: E402

P, N = oracle.P, oracle.N
HEADER, R_REAL, S_REAL = oracle.decode_signature()
S_BYTES = list(S_REAL.to_bytes(9, "big"))
SEL_POSITIONS = sorted(S_BYTES)
H_BODY = bytes.fromhex(
    "1dffd7ff0d400f0afcc3fdcefc0d400"
    "f0da10f3a390f77ff0d400f68fe0d080f")
TONES = [0x1F3FB, 0x1F3FC, 0x1F3FD, 0x1F3FE, 0x1F3FF]
CLASS_STRIP = set(TONES + [0xFE0F, 0x2640, 0x2642, 0x200D])

SMALL_SEED_MAX = 9999          # bulk bound: seeds 0..9999
EXPANDED_SMALL_MAX = 999       # expanded-pool bulk bound: 0..999
JS_SMALL_MAX = 999             # JS/other PRNG bulk bound: 0..999
CONTROL_DRAWS = 2000
CONTROL_SEED = 987654321       # control only, outside searched sets
RHO_SIGNAL = 0.35
RHO_SUPPORTED = 0.90
FIXED_SIGNAL = 12
ADJ_SIGNAL = 12
FIXED_SUPPORTED = 128
EXACT_SIGNAL_FLOOR = 64
EXACT_SUPPORTED = 200

ROWS = []
UNIVERSES = {}
POOL = []
EXACT_ID = {}
POOL_EXACT_IN_POOL = 0
EXACT_THRESHOLD = 0

STATS = {}
SEEN = set()
HITS = 0
MULS = 0
INVALID = 0
TRIALS = {}
BEST = {"abs_rho": (-1.0, ""), "fixed": (-1, ""), "adj": (-1, "")}
BEST_PLACE = {"abs_rho": (-1.0, ""), "fixed": (-1, "")}
BEST_SAMPLE = {"exact": (-1, "", 0), "subset_r": (-2.0, "", 0)}


def load_rows():
    path = os.path.join(ROOT, "experiments",
                        "002-emoji-transcription", "transcription.csv")
    rows = []
    with open(path, newline="", encoding="utf-8") as handle:
        for rec in csv.DictReader(handle):
            cps = tuple(int(tok, 16)
                        for tok in rec["codepoints_hex"].split())
            rows.append({
                "index": int(rec["index"]),
                "arm": rec["arm"],
                "cps": cps,
                "name": rec["name"],
            })
    return rows


def anchors():
    assert HEADER == 39
    recid = HEADER - 39
    assert recid == 0
    # r + N >= P, so recids 2 and 3 are impossible; only 0/1 exist.
    assert R_REAL + N >= P
    assert len(S_BYTES) == 9
    assert all(b % 2 == 1 for b in S_BYTES)
    assert len(set(S_BYTES)) == 9
    assert SEL_POSITIONS == [11, 41, 43, 91, 137, 161, 171, 177, 217]
    assert len(ROWS) == 256
    assert [r["index"] for r in ROWS] == list(range(1, 257))
    assert all(ROWS[i]["arm"] == ("A" if i % 2 == 0 else "B")
               for i in range(256))
    assert len(set(r["cps"] for r in ROWS)) == 256
    body = b""
    for pos in SEL_POSITIONS:
        row = ROWS[pos - 1]
        assert row["arm"] == "A"
        body += bytes(cp & 0xFF for cp in row["cps"])
    assert body == H_BODY
    assert len(H_BODY) == 32
    oracle.decompress(bytes([3]) + H_BODY)  # asserts H on-curve
    assert oracle.compress(oracle.mul_jac(1)) == oracle.compress(oracle.G)
    print("anchors_ok header=39 recid=0 sel9_arm_a=True h_on_curve=True")


def build_universes():
    ids = list(range(256))

    def class_key(rid):
        stripped = tuple(cp for cp in ROWS[rid]["cps"]
                         if cp not in CLASS_STRIP)
        return (stripped, ROWS[rid]["cps"])

    universes = {
        "sorted_tuple": sorted(ids, key=lambda i: ROWS[i]["cps"]),
        "name_alpha": sorted(ids, key=lambda i: (ROWS[i]["name"],
                                                 ROWS[i]["cps"])),
        "base_first": sorted(ids, key=lambda i: (ROWS[i]["cps"][0],
                                                 ROWS[i]["cps"])),
        "class_key": sorted(ids, key=class_key),
        "draw_order": list(ids),
    }
    universes["reversed_sorted"] = list(
        reversed(universes["sorted_tuple"]))
    for name, universe in universes.items():
        assert sorted(universe) == ids, name
    return universes


def build_pool():
    global POOL_EXACT_IN_POOL, EXACT_THRESHOLD
    entries = []
    for rid, row in enumerate(ROWS):
        cps = row["cps"]
        variants = set()
        variants.add(cps)
        variants.add(tuple(cp for cp in cps if cp not in TONES))
        has_tone = any(cp in TONES for cp in cps)
        for tone in TONES:
            if has_tone:
                variants.add(tuple(tone if cp in TONES else cp
                                   for cp in cps))
            else:
                variants.add((cps[0], tone) + cps[1:])
        # At least original/stripped plus tone forms survive dedupe.
        assert len(variants) >= 6
        for variant in variants:
            entries.append((variant, rid))
    entries.sort(key=lambda e: (e[0], e[1]))
    exact = dict((row["cps"], rid) for rid, row in enumerate(ROWS))
    assert len(exact) == 256
    exact_in_pool = sum(1 for variant, rid in entries if variant in exact)
    assert exact_in_pool >= 256
    pool_size = len(entries)
    mean = 256.0 * exact_in_pool / pool_size
    var = (256.0 * (exact_in_pool / pool_size)
           * (1.0 - exact_in_pool / pool_size)
           * ((pool_size - 256.0) / (pool_size - 1.0)))
    threshold = max(EXACT_SIGNAL_FLOOR,
                    int(math.ceil(mean + 12.0 * math.sqrt(var))))
    print("expanded_pool size=%d exact_in_pool=%d exact_mean=%.2f "
          "exact_sd=%.2f exact_threshold=%d"
          % (pool_size, exact_in_pool, mean, math.sqrt(var), threshold))
    return entries, exact, exact_in_pool, threshold


def named_int_seeds():
    epoch_start = calendar.timegm((2026, 6, 5, 19, 15, 46, 0, 0, 0))
    date_seeds = [
        ("date_yyyymmdd", 20260605),
        ("date_ddmmyyyy", 5062026),
        ("date_mmddyyyy", 6052026),
        ("date_yymmdd", 260605),
        ("date_ddmmyy", 50626),
        ("date_mmddyy", 60526),
        ("year", 2026),
        ("month_day", 605),
        ("day_month", 506),
        ("funded_yyyymmdd", 20260621),
        ("epoch_start_utc", epoch_start),
    ]
    headline_seeds = [
        ("since_2022", 2022), ("separator_17", 17),
        ("count_256", 256), ("arm_128", 128), ("bytes_32", 32),
        ("third_or_days_3", 3), ("ms_4", 4), ("recolor_97", 97),
        ("s_bytes_9", 9), ("prize_8", 8), ("image_2048", 2048),
        ("sats_800000", 800000), ("header_39", 39),
        ("bits_80", 80), ("shift_361", 361), ("width_511", 511),
        ("base_112", 112), ("mock_130", 130), ("bits_40", 40),
        ("hours_20", 20), ("hours_28", 28), ("hours_24", 24),
        ("second_2", 2), ("one_1", 1), ("zero_0", 0),
        ("month_6", 6), ("day_5", 5),
    ]
    emoji_seeds = [
        ("cp_shuffle_1f500", 0x1F500), ("cp_rotate_1f504", 0x1F504),
        ("cp_thinking_1f914", 0x1F914), ("cp_package_1f4e6", 0x1F4E6),
        ("cp_cracking_1faeb", 0x1FAEB),
    ]
    s_byte_seeds = [("s_byte_%d" % i, b) for i, b in enumerate(S_BYTES)]
    product = 1
    for b in S_BYTES:
        product *= b
    aggregate_seeds = [
        ("s_sum", sum(S_BYTES)),
        ("s_product", product),
        ("s_int", int.from_bytes(bytes(S_BYTES), "big")),
        ("h_int", int.from_bytes(H_BODY, "big")),
        ("r_int", R_REAL),
    ]
    assert len(date_seeds) == 11
    assert len(headline_seeds) == 27
    assert len(emoji_seeds) == 5
    assert len(s_byte_seeds) == 9
    assert len(aggregate_seeds) == 5
    seeds = (date_seeds + headline_seeds + emoji_seeds
             + s_byte_seeds + aggregate_seeds)
    assert len(seeds) == 57
    assert len(set(value for label, value in seeds)) == 57
    return seeds


def named_string_seeds():
    seeds = ["kTimesG", "Phy", "phy", "Phy Challenge",
             "2026/06/05", "2026-06-05", "no hashing",
             "no loose ends", "already mentioned", "third",
             "shuffle", ".\n"]
    assert len(seeds) == 12
    return [("str_" + text.replace("\n", "\\n"), text) for text in seeds]


def score_perm(perm):
    ss = 0
    fixed = 0
    adj = 0
    prev = -10
    for pos, rid in enumerate(perm):
        diff = pos - rid
        ss += diff * diff
        if diff == 0:
            fixed += 1
        if rid == prev + 1:
            adj += 1
        prev = rid
    rho = 1.0 - 6.0 * ss / (256.0 * (256.0 * 256.0 - 1.0))
    return rho, fixed, adj


def count_trial(family):
    TRIALS[family] = TRIALS.get(family, 0) + 1


def update_best(family, detail, perm):
    count_trial(family)
    rho, fixed, adj = score_perm(perm)
    desc = "%s %s rho=%.4f fixed=%d adj=%d" % (family, detail, rho,
                                               fixed, adj)
    if abs(rho) > BEST["abs_rho"][0]:
        BEST["abs_rho"] = (abs(rho), desc)
    if fixed > BEST["fixed"][0]:
        BEST["fixed"] = (fixed, desc)
    if adj > BEST["adj"][0]:
        BEST["adj"] = (adj, desc)
    return rho, fixed, adj


def update_place(detail, perm):
    count_trial("named_placement")
    rho, fixed, adj = score_perm(perm)
    desc = "named_placement %s rho=%.4f fixed=%d adj=%d" % (
        detail, rho, fixed, adj)
    if abs(rho) > BEST_PLACE["abs_rho"][0]:
        BEST_PLACE["abs_rho"] = (abs(rho), desc)
    if fixed > BEST_PLACE["fixed"][0]:
        BEST_PLACE["fixed"] = (fixed, desc)


def score_sample(family, detail, sampled):
    count_trial(family)
    matched = []
    rows_seen = set()
    for pos, entry in enumerate(sampled):
        variant, rid = entry
        rows_seen.add(rid)
        if variant in EXACT_ID:
            matched.append((pos, EXACT_ID[variant]))
    exact = len(matched)
    desc = "%s %s exact=%d distinct_rows=%d" % (
        family, detail, exact, len(rows_seen))
    if exact > BEST_SAMPLE["exact"][0]:
        BEST_SAMPLE["exact"] = (exact, desc, len(rows_seen))
    if exact >= 8:
        mean_pos = sum(p for p, d in matched) / float(exact)
        mean_draw = sum(d for p, d in matched) / float(exact)
        cov = sum((p - mean_pos) * (d - mean_draw) for p, d in matched)
        var_pos = sum((p - mean_pos) ** 2 for p, d in matched)
        var_draw = sum((d - mean_draw) ** 2 for p, d in matched)
        if var_pos > 0 and var_draw > 0:
            corr = cov / math.sqrt(var_pos * var_draw)
            if corr > BEST_SAMPLE["subset_r"][0]:
                BEST_SAMPLE["subset_r"] = (corr, desc, exact)
    return exact


class OtherPrng(object):
    """JS/other PRNGs, each with its idiomatic bounded draw.

    mulberry32 / xorshift32: float in [0,1), j = floor(f * bound),
    the JS idiom. lcg_ansi: state mod 2^31 with constants
    1103515245/12345, output (state >> 16) & 0x7fff, j = out %
    bound. java48: java.util.Random 48-bit LCG, nextInt(bound)
    with the standard power-of-two and rejection paths.
    """

    def __init__(self, kind, seed):
        self.kind = kind
        seed32 = seed & 0xFFFFFFFF
        if kind == "xorshift32" and seed32 == 0:
            seed32 = 0x9E3779B9  # zero state is absorbing; guard it
        self.state32 = seed32
        self.state31 = seed & 0x7FFFFFFF
        self.state48 = (seed ^ 0x5DEECE66D) & ((1 << 48) - 1)

    def next_u32(self):
        if self.kind == "mulberry32":
            self.state32 = (self.state32 + 0x6D2B79F5) & 0xFFFFFFFF
            t = self.state32
            t = ((t ^ (t >> 15)) * (t | 1)) & 0xFFFFFFFF
            t ^= (t + (((t ^ (t >> 7)) * (t | 61)) & 0xFFFFFFFF)) \
                & 0xFFFFFFFF
            return (t ^ (t >> 14)) & 0xFFFFFFFF
        # xorshift32
        x = self.state32
        x ^= (x << 13) & 0xFFFFFFFF
        x ^= x >> 17
        x ^= (x << 5) & 0xFFFFFFFF
        self.state32 = x & 0xFFFFFFFF
        return self.state32

    def next15(self):
        self.state31 = (1103515245 * self.state31 + 12345) & 0x7FFFFFFF
        return (self.state31 >> 16) & 0x7FFF

    def java_next(self, bits):
        self.state48 = (self.state48 * 0x5DEECE66D + 0xB) \
            & ((1 << 48) - 1)
        return self.state48 >> (48 - bits)

    def java_next_int(self, bound):
        if bound & (bound - 1) == 0:
            return (bound * self.java_next(31)) >> 31
        while True:
            bits = self.java_next(31)
            value = bits % bound
            # Java rejection test, in signed 32-bit arithmetic.
            check = bits - value + (bound - 1)
            if check < (1 << 31):
                return value

    def randbelow(self, bound):
        if self.kind in ("mulberry32", "xorshift32"):
            return int((self.next_u32() / 4294967296.0) * bound)
        if self.kind == "lcg_ansi":
            return self.next15() % bound
        return self.java_next_int(bound)

    def next_byte(self):
        if self.kind in ("mulberry32", "xorshift32"):
            return int((self.next_u32() / 4294967296.0) * 256)
        if self.kind == "lcg_ansi":
            return self.next15() % 256
        return self.java_next_int(256)


OTHER_KINDS = ["mulberry32", "xorshift32", "lcg_ansi", "java48"]


def other_shuffle(kind, seed, universe, direction):
    perm = list(universe)
    rng = OtherPrng(kind, seed)
    if direction == "desc":
        for i in range(255, 0, -1):
            j = rng.randbelow(i + 1)
            perm[i], perm[j] = perm[j], perm[i]
    else:
        for i in range(255):
            j = i + rng.randbelow(256 - i)
            perm[i], perm[j] = perm[j], perm[i]
    return perm


def check(family, value):
    global HITS, MULS, INVALID
    stats = STATS.setdefault(family, [0, 0, 0])
    stats[0] += 1
    if not (1 <= value < N):
        INVALID += 1
        return
    if value in SEEN:
        return
    SEEN.add(value)
    stats[1] += 1
    MULS += 1
    point = oracle.mul_jac(value)
    is_k = (point[0] % N) == R_REAL
    is_d = oracle.compress(point) == oracle.TARGET_PUBKEY
    if is_k or is_d:
        HITS += 1
        stats[2] += 1
        print("HIT family=%s as_k=%s as_d=%s" % (family, is_k, is_d))


def controls():
    rho, fixed, adj = score_perm(list(range(256)))
    assert rho == 1.0 and fixed == 256 and adj == 255
    rho, fixed, adj = score_perm(list(reversed(range(256))))
    assert rho == -1.0 and fixed == 0 and adj == 0
    for kind in OTHER_KINDS:
        first = OtherPrng(kind, 12345)
        second = OtherPrng(kind, 12345)
        draws_a = [first.randbelow(256) for _ in range(16)]
        draws_b = [second.randbelow(256) for _ in range(16)]
        assert draws_a == draws_b
        assert all(0 <= d < 256 for d in draws_a)
        perm = other_shuffle(kind, 999, list(range(256)), "desc")
        assert sorted(perm) == list(range(256))
        perm = other_shuffle(kind, 999, list(range(256)), "asc")
        assert sorted(perm) == list(range(256))
    rng = random.Random(CONTROL_SEED)
    abs_rhos = []
    fixeds = []
    adjs = []
    for _ in range(CONTROL_DRAWS):
        perm = list(range(256))
        rng.shuffle(perm)
        rho, fixed, adj = score_perm(perm)
        abs_rhos.append(abs(rho))
        fixeds.append(fixed)
        adjs.append(adj)

    def quantile(values, q):
        ordered = sorted(values)
        return ordered[min(len(ordered) - 1, int(q * len(ordered)))]

    print("control draws=%d abs_rho q50=%.4f q90=%.4f q99=%.4f max=%.4f"
          % (CONTROL_DRAWS, quantile(abs_rhos, 0.50),
             quantile(abs_rhos, 0.90), quantile(abs_rhos, 0.99),
             max(abs_rhos)))
    print("control fixed q50=%d q90=%d q99=%d max=%d adj q50=%d q90=%d "
          "q99=%d max=%d"
          % (quantile(fixeds, 0.50), quantile(fixeds, 0.90),
             quantile(fixeds, 0.99), max(fixeds),
             quantile(adjs, 0.50), quantile(adjs, 0.90),
             quantile(adjs, 0.99), max(adjs)))
    print("thresholds rho_signal=%.2f rho_supported=%.2f "
          "fixed_signal=%d adj_signal=%d fixed_supported=%d "
          "exact_threshold=%d exact_supported=%d"
          % (RHO_SIGNAL, RHO_SUPPORTED, FIXED_SIGNAL, ADJ_SIGNAL,
             FIXED_SUPPORTED, EXACT_THRESHOLD, EXACT_SUPPORTED))


def bulk_trials():
    primary = UNIVERSES["sorted_tuple"]
    for seed in range(SMALL_SEED_MAX + 1):
        for uname in ("sorted_tuple", "name_alpha"):
            rng = random.Random(seed)
            perm = list(UNIVERSES[uname])
            rng.shuffle(perm)
            update_best("bulk_shuffle",
                        "universe=%s seed=%d" % (uname, seed), perm)
        rng = random.Random(seed)
        perm = rng.sample(primary, 256)
        update_best("bulk_sample", "universe=sorted_tuple seed=%d"
                    % seed, perm)
        if seed <= EXPANDED_SMALL_MAX:
            rng = random.Random(seed)
            sampled = rng.sample(POOL, 256)
            score_sample("bulk_sample_expanded", "seed=%d" % seed,
                         sampled)


def named_trials(named_all):
    for label, seed in named_all:
        for uname in sorted(UNIVERSES):
            universe = UNIVERSES[uname]
            rng = random.Random(seed)
            perm = list(universe)
            rng.shuffle(perm)
            detail = "universe=%s seed=%s mode=shuffle" % (uname, label)
            update_best("named_python", detail, perm)
            placement_scores(detail, perm)
            rng = random.Random(seed)
            perm = rng.sample(universe, 256)
            detail = "universe=%s seed=%s mode=sample" % (uname, label)
            update_best("named_python", detail, perm)
            placement_scores(detail, perm)


def placement_scores(detail, perm):
    # Placement variants: list reversed onto the spiral, or dealt
    # first-half to arm A / second-half to arm B (and swapped).
    update_place(detail + " place=reversed", list(reversed(perm)))
    dealt = [0] * 256
    dealt[0::2] = perm[:128]
    dealt[1::2] = perm[128:]
    update_place(detail + " place=dealt_ab", dealt)
    dealt_swap = [0] * 256
    dealt_swap[0::2] = perm[128:]
    dealt_swap[1::2] = perm[:128]
    update_place(detail + " place=dealt_ba", dealt_swap)


def named_expanded_and_after(named_all):
    primary = UNIVERSES["sorted_tuple"]
    for label, seed in named_all:
        rng = random.Random(seed)
        perm = list(primary)
        rng.shuffle(perm)
        check("named_after_shuffle", rng.getrandbits(256))
        rng = random.Random(seed)
        rng.sample(primary, 256)
        check("named_after_sample", rng.getrandbits(256))
        rng = random.Random(seed)
        sampled = rng.sample(POOL, 256)
        score_sample("named_sample_expanded", "seed=%s" % label, sampled)
        check("named_after_sample_expanded", rng.getrandbits(256))
        rng = random.Random(seed)
        pool_copy = list(POOL)
        rng.shuffle(pool_copy)
        score_sample("named_shuffle_expanded", "seed=%s" % label,
                     pool_copy[:256])
        check("named_after_shuffle_expanded", rng.getrandbits(256))


def other_trials(named_int):
    primary = UNIVERSES["sorted_tuple"]
    for seed in range(JS_SMALL_MAX + 1):
        for kind in OTHER_KINDS:
            for direction in ("desc", "asc"):
                perm = other_shuffle(kind, seed, primary, direction)
                update_best("other_small",
                            "prng=%s dir=%s universe=sorted_tuple seed=%d"
                            % (kind, direction, seed), perm)
    for label, seed in named_int:
        for kind in OTHER_KINDS:
            for direction in ("desc", "asc"):
                for uname in ("sorted_tuple", "name_alpha"):
                    perm = other_shuffle(kind, seed, UNIVERSES[uname],
                                         direction)
                    update_best("other_named",
                                "prng=%s dir=%s universe=%s seed=%s"
                                % (kind, direction, uname, label), perm)


def candidate_scalars(named_int):
    for seed in range(SMALL_SEED_MAX + 1):
        check("small_getrandbits", random.Random(seed).getrandbits(256))
    for label, seed in named_int:
        value = random.Random(seed).getrandbits(256)
        check("named_getrandbits", value)
        reversed_value = int.from_bytes(value.to_bytes(32, "big"),
                                        "little")
        check("named_getrandbits_rev", reversed_value)
        check("named_randint", random.Random(seed).randint(1, N - 1))
        check("named_seed_itself", seed % N)
        for kind in OTHER_KINDS:
            rng = OtherPrng(kind, seed)
            body = bytes(rng.next_byte() for _ in range(32))
            check("other_bytes_" + kind, int.from_bytes(body, "big"))


def main():
    global ROWS, UNIVERSES, POOL, EXACT_ID
    global POOL_EXACT_IN_POOL, EXACT_THRESHOLD
    started = time.time()
    ROWS = load_rows()
    anchors()
    UNIVERSES = build_universes()
    POOL, EXACT_ID, POOL_EXACT_IN_POOL, EXACT_THRESHOLD = build_pool()
    named_int = named_int_seeds()
    named_all = named_int + named_string_seeds()
    print("universes=%d named_int_seeds=%d named_string_seeds=%d"
          % (len(UNIVERSES), len(named_int), len(named_all)
             - len(named_int)))
    controls()
    bulk_trials()
    named_trials(named_all)
    named_expanded_and_after(named_all)
    other_trials(named_int)
    candidate_scalars(named_int)

    # Exact trial counts by construction.
    assert TRIALS["bulk_shuffle"] == 20000
    assert TRIALS["bulk_sample"] == 10000
    assert TRIALS["bulk_sample_expanded"] == 1000
    assert TRIALS["named_python"] == 69 * 6 * 2
    assert TRIALS["named_placement"] == 69 * 6 * 2 * 3
    assert TRIALS["named_sample_expanded"] == 69
    assert TRIALS["named_shuffle_expanded"] == 69
    assert TRIALS["other_small"] == 1000 * 4 * 2
    assert TRIALS["other_named"] == 57 * 4 * 2 * 2
    total_trials = sum(TRIALS.values())
    for family in sorted(TRIALS):
        print("trials family=%s count=%d" % (family, TRIALS[family]))
    print("total_trials=%d" % total_trials)

    # Exact generated candidate counts by construction:
    # 10000 small + 57*2 endian + 57 randint + 57 seed itself
    # + 69*4 after-generation + 57*4 other-PRNG bytes = 10732.
    assert STATS["small_getrandbits"][0] == 10000
    assert STATS["named_getrandbits"][0] == 57
    assert STATS["named_getrandbits_rev"][0] == 57
    assert STATS["named_randint"][0] == 57
    assert STATS["named_seed_itself"][0] == 57
    for family in ("named_after_shuffle", "named_after_sample",
                   "named_after_sample_expanded",
                   "named_after_shuffle_expanded"):
        assert STATS[family][0] == 69, family
    for kind in OTHER_KINDS:
        assert STATS["other_bytes_" + kind][0] == 57, kind
    total_gen = 0
    total_uniq = 0
    for family in sorted(STATS):
        gen, uniq, hits = STATS[family]
        total_gen += gen
        total_uniq += uniq
        print("family=%s generated=%d unique=%d hits=%d"
              % (family, gen, uniq, hits))
    assert total_gen == 10732
    assert MULS == total_uniq
    assert MULS < 12000
    print("total_generated=%d total_unique=%d oracle_muls=%d "
          "invalid=%d hits=%d elapsed=%.2fs"
          % (total_gen, total_uniq, MULS, INVALID, HITS,
             time.time() - started))

    print("best_abs_rho=%.4f %s" % BEST["abs_rho"])
    print("best_fixed=%d %s" % BEST["fixed"])
    print("best_adj=%d %s" % BEST["adj"])
    print("best_placement_abs_rho=%.4f %s" % BEST_PLACE["abs_rho"])
    print("best_placement_fixed=%d %s" % BEST_PLACE["fixed"])
    print("best_sample_exact=%d %s" % (BEST_SAMPLE["exact"][0],
                                        BEST_SAMPLE["exact"][1]))
    print("best_sample_subset_r=%.4f exact=%d %s"
          % (BEST_SAMPLE["subset_r"][0], BEST_SAMPLE["subset_r"][2],
             BEST_SAMPLE["subset_r"][1]))

    signal = (BEST["abs_rho"][0] >= RHO_SIGNAL
              or BEST["fixed"][0] >= FIXED_SIGNAL
              or BEST["adj"][0] >= ADJ_SIGNAL
              or BEST_PLACE["abs_rho"][0] >= RHO_SIGNAL
              or BEST_PLACE["fixed"][0] >= FIXED_SIGNAL
              or BEST_SAMPLE["exact"][0] >= EXACT_THRESHOLD)
    supported = (BEST["abs_rho"][0] >= RHO_SUPPORTED
                 or BEST["fixed"][0] >= FIXED_SUPPORTED
                 or BEST_PLACE["abs_rho"][0] >= RHO_SUPPORTED
                 or BEST_PLACE["fixed"][0] >= FIXED_SUPPORTED
                 or BEST_SAMPLE["exact"][0] >= EXACT_SUPPORTED)
    if supported:
        verdict = "SEEDED_ORDER_SUPPORTED"
    elif signal:
        verdict = "SEEDED_ORDER_SIGNAL_ONLY"
    else:
        verdict = "SEEDED_ORDER_NO_SIGNAL"
    print("verdict=%s" % verdict)
    if HITS:
        print("HIT")
    else:
        print("hits=0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
