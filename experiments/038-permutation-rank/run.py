#!/usr/bin/env python3
"""Seat 038: permutation-rank completion (Batch 04).

Seat 009 killed codepoint-sort permutation byte windows at three
offsets; seat 027 exhausted the sel9 s-order permutation p; seat 030
tested the plain Lehmer rank (and negation, digit-stream forms) of
arm/full/complement glyphs sorted by base codepoint. This seat
completes the rank space those seats left open:

  * Lehmer-code windows: every sliding 32-digit window (core orders)
    as bytes and as a factorial-weighted integer, plus first/last
    digits as bytes and as integers for every order;
  * equivalence-class order rank (seat 005 normalizations): glyphs
    ordered by class (sorted-key / first-occurrence / class-size),
    and the distinct-class permutation itself;
  * arm-interleave rank: arms sorted within-arm, then interleaved
    AB / BA or blocked A-then-B / B-then-A;
  * grey-rank order rank via transcription-derived proxies ONLY
    (labelled proxy_grey_*): tone, modifier count, UTF-8 length,
    low-byte sum, name length. No PNG grey is claimed: per-cell grey
    needs seat 016's fitted blob assignment (240/256 cells covered,
    fitted parameters not published as constants), and seat 016/029
    already showed tone-vs-grey is chance-level, so re-deriving grey
    here would duplicate that pipeline for a null channel;
  * sorted-by-base / codepoint-length / tone orders (plus full-cps,
    cps-sum, name orders) over full / arm-A / arm-B / complement /
    sel9 subsets;
  * rank integers with negations, complements (m! - 1 - rank),
    digit-reversed factorial values, inverse-permutation ranks and
    byte-reversed ranks, each checked as k and as d.

Every unique scalar gets one mul_jac, checked as k (x mod n == r,
z-free) and as d (compress == target pubkey). A hit prints HIT plus
family and count only, never the scalar. Deterministic, pure
stdlib, no candidate hashing, exit 0 on a clean negative.
"""
import bisect
import csv
import math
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
GENERATED_CAP = 9000

# ------------------------------------------------------------ transcription
ZWJ = 0x200D
VS = (0xFE0E, 0xFE0F)
TONES = range(0x1F3FB, 0x1F400)
HAIR = (0x1F9B0, 0x1F9B1, 0x1F9B2, 0x1F9B3)
GENDER_SIGNS = (0x2640, 0x2642)
DIRECTION = 0x27A1
PERSON_MAP = {
    0x1F468: 0x1F9D1, 0x1F469: 0x1F9D1,
    0x1F474: 0x1F9D3, 0x1F475: 0x1F9D3,
    0x1F466: 0x1F9D2, 0x1F467: 0x1F9D2,
    0x1F934: 0x1FAC5, 0x1F478: 0x1FAC5,
    0x1F471: 0x1F9D1, 0x1F9D4: 0x1F9D1,
    0x1F483: 0x1F57A,
    0x1F930: 0x1FAC4, 0x1FAC3: 0x1FAC4,
    0x1F385: 0x1F9D1, 0x1F936: 0x1F9D1,
    0x1F470: 0x1F9D1, 0x1F935: 0x1F9D1,
}


def load_rows():
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..",
                        "002-emoji-transcription", "transcription.csv")
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            cps = tuple(int(tok, 16)
                        for tok in row["codepoints_hex"].split())
            tone = 0
            for cp in cps:
                if cp in TONES:
                    tone = cp - 0x1F3FA
                    break
            rows.append({
                "pos": int(row["index"]),
                "arm": row["arm"].strip(),
                "cps": cps,
                "name": row["name"],
                "glyph": row["glyph"],
                "tone": tone,
            })
    rows.sort(key=lambda r: r["pos"])
    assert len(rows) == 256
    assert [r["pos"] for r in rows] == list(range(1, 257))
    assert all(r["arm"] == ("A" if r["pos"] % 2 == 1 else "B")
               for r in rows)
    return rows


ROWS = load_rows()
BY_POS = dict((r["pos"], r) for r in ROWS)
FULL = [r["pos"] for r in ROWS]
ARM_A = [r["pos"] for r in ROWS if r["arm"] == "A"]
ARM_B = [r["pos"] for r in ROWS if r["arm"] == "B"]
COMPLEMENT = [p for p in FULL if p not in set(SEL)]
SUBSETS = [("full", FULL), ("armA", ARM_A), ("armB", ARM_B),
           ("complement", COMPLEMENT)]


# ------------------------------------------------- equivalence (seat 005)
def strip_tone(cps):
    return tuple(c for c in cps if c not in TONES)


def strip_vs(cps):
    return tuple(c for c in cps if c not in VS)


def strip_gender(cps):
    out = []
    for c in cps:
        if c in GENDER_SIGNS:
            if out and out[-1] == ZWJ:
                out.pop()
            continue
        out.append(PERSON_MAP.get(c, c))
    return tuple(out)


def strip_hair(cps):
    out = []
    for c in cps:
        if c in HAIR:
            if out and out[-1] == ZWJ:
                out.pop()
            continue
        out.append(c)
    return tuple(out)


def strip_direction(cps):
    out = []
    for c in cps:
        if c == DIRECTION:
            if out and out[-1] == ZWJ:
                out.pop()
            continue
        out.append(c)
    return tuple(out)


def full_equivalence(cps):
    return strip_direction(strip_hair(strip_gender(
        strip_vs(strip_tone(cps)))))


def zwj_first(cps):
    return tuple(cps[:cps.index(ZWJ)]) if ZWJ in cps else tuple(cps)


def zwj_components(cps):
    comps, cur = [], []
    for c in cps:
        if c == ZWJ:
            comps.append(tuple(cur))
            cur = []
        else:
            cur.append(c)
    comps.append(tuple(cur))
    return tuple(sorted(comps))


NORMALIZATIONS = [
    ("strip_tone_vs", lambda c: strip_vs(strip_tone(c))),
    ("full_equivalence", full_equivalence),
    ("full_first", lambda c: zwj_first(full_equivalence(c))),
    ("base_only", lambda c: (c[0],)),
    ("base_gender_neutral",
     lambda c: (PERSON_MAP.get(c[0], c[0]),)),
    ("zwj_components", zwj_components),
]


# ------------------------------------------------------------- registry
STATE = {"generated": 0, "duplicates": 0, "invalid": 0}
FAMILY_GENERATED = {}
SEEN = {}


def add(family, value):
    STATE["generated"] += 1
    FAMILY_GENERATED[family] = FAMILY_GENERATED.get(family, 0) + 1
    v = value % N
    if v == 0:
        STATE["invalid"] += 1
        return
    if v in SEEN:
        STATE["duplicates"] += 1
        return
    SEEN[v] = family


def add_bytes(family, data):
    add(family, int.from_bytes(data, "big"))


# ---------------------------------------------------------- permutation
def lehmer_digits(seq):
    """Digits of a permutation seq of 0..m-1: d[i] = number of
    smaller values still unused at step i (0 <= d[i] < m - i)."""
    remaining = sorted(seq)
    digits = []
    for v in seq:
        d = bisect.bisect_left(remaining, v)
        assert remaining[d] == v
        digits.append(d)
        remaining.pop(d)
    return digits


def factorial_value(digits):
    """Exact rank: sum d[i] * (m-1-i)! via Horner."""
    m = len(digits)
    value = 0
    for i, d in enumerate(digits):
        value = value * (m - i) + d
    return value


def digit_reversed_value(digits):
    """Digits read least-significant first as a factorial number:
    sum d[m-1-i] * i! via Horner over the reversed digits."""
    value = 0
    for i, d in enumerate(reversed(digits)):
        value = value * (i + 1) + d
    return value


def window_factorial_value(window):
    """32 digits weighted by descending factorials (31! .. 0!)."""
    value = 0
    for i, d in enumerate(window):
        value = value * (len(window) - i) + d
    return value


def xor_fold(stream):
    acc = bytearray(32)
    for i, b in enumerate(stream):
        acc[i % 32] ^= b
    return bytes(acc)


ORDERS = [0]


def add_order(draw_items, sorted_items, core):
    """One permutation: draw order vs sorted order over the same
    distinct items. Generates rank integers, first/last digit
    forms, and (core only) every sliding 32-digit window."""
    m = len(draw_items)
    assert m == len(sorted_items) and m >= 2
    assert len(set(draw_items)) == m
    assert set(draw_items) == set(sorted_items)
    ORDERS[0] += 1
    rank_of = dict((item, i) for i, item in enumerate(sorted_items))
    seq = [rank_of[item] for item in draw_items]
    draw_index = dict((item, i) for i, item in enumerate(draw_items))
    seq_inv = [draw_index[item] for item in sorted_items]
    digit_seqs = [lehmer_digits(seq), lehmer_digits(seq_inv)]
    fact_m = math.factorial(m)

    # Rank integers, negations, complements, reversals.
    for digits in digit_seqs:
        rank = factorial_value(digits)
        rev = digit_reversed_value(digits)
        byte_rev = int.from_bytes(
            (rank % (1 << 256)).to_bytes(32, "big")[::-1], "big")
        for value in (rank, -rank, fact_m - 1 - rank,
                      -(fact_m - 1 - rank), rev, -rev,
                      byte_rev, -byte_rev):
            add("rank_int", value)

    # First/last digits as bytes and as integers.
    for digits in digit_seqs:
        assert all(0 <= d <= 255 for d in digits)
        stream = bytes(digits)
        if m >= 32:
            add_bytes("digit_forms", stream[:32])
            add_bytes("digit_forms", stream[:32][::-1])
            add_bytes("digit_forms", stream[-32:])
            add_bytes("digit_forms", stream[-32:][::-1])
        else:
            tiled = (stream * (32 // m + 1))[:32]
            add_bytes("digit_forms", tiled)
            add_bytes("digit_forms", tiled[::-1])
        add_bytes("digit_forms", xor_fold(stream))
        add_bytes("digit_forms", xor_fold(stream)[::-1])
        add("digit_forms", int.from_bytes(stream, "big"))
        add("digit_forms", int.from_bytes(stream, "little"))
        add("digit_forms", window_factorial_value(digits[:9]))
        add("digit_forms", window_factorial_value(digits[-9:]))
        if m >= 32:
            add("digit_forms", window_factorial_value(digits[:32]))
            add("digit_forms", window_factorial_value(digits[-32:]))

    # Sliding Lehmer windows, core orders only (bounded).
    if core:
        digits = digit_seqs[0]
        stream = bytes(digits)
        for off in range(m - 31):
            add_bytes("lehmer_sliding", stream[off:off + 32])
            add("lehmer_sliding",
                window_factorial_value(digits[off:off + 32]))


# ------------------------------------------------------------ order keys
def key_base(p):
    return (BY_POS[p]["cps"][0],)


def key_base_desc(p):
    return (-BY_POS[p]["cps"][0],)


def key_full_cps(p):
    return BY_POS[p]["cps"]


def key_cps_sum(p):
    return (sum(BY_POS[p]["cps"]),)


def key_cplen_base(p):
    return (len(BY_POS[p]["cps"]), BY_POS[p]["cps"][0])


def key_cplen_desc_base(p):
    return (-len(BY_POS[p]["cps"]), BY_POS[p]["cps"][0])


def key_tone_base(p):
    return (BY_POS[p]["tone"], BY_POS[p]["cps"][0])


def key_tone_desc_base(p):
    return (-BY_POS[p]["tone"], BY_POS[p]["cps"][0])


def key_name(p):
    return (BY_POS[p]["name"],)


def key_namelen_name(p):
    return (len(BY_POS[p]["name"]), BY_POS[p]["name"])


SORT_KEYS = [
    ("base", key_base), ("base_desc", key_base_desc),
    ("full_cps", key_full_cps), ("cps_sum", key_cps_sum),
    ("cplen_base", key_cplen_base),
    ("cplen_desc_base", key_cplen_desc_base),
    ("tone_base", key_tone_base),
    ("tone_desc_base", key_tone_desc_base),
    ("name", key_name), ("namelen_name", key_namelen_name),
]
CORE_KEYS = ("base", "cplen_base", "tone_base")


def sorted_by(subset, keyfn):
    return sorted(subset, key=lambda p: (keyfn(p), p))


def build_orders():
    # Sorted-by-base / cp-length / tone / name orders.
    for _subset_name, subset in SUBSETS:
        for key_name_, keyfn in SORT_KEYS:
            add_order(subset, sorted_by(subset, keyfn),
                      core=key_name_ in CORE_KEYS)
    for key_name_, keyfn in (("base", key_base),
                             ("cplen_base", key_cplen_base),
                             ("tone_base", key_tone_base),
                             ("name", key_name)):
        add_order(SEL, sorted_by(SEL, keyfn), core=False)

    # Equivalence-class order rank.
    for norm_name, norm in NORMALIZATIONS:
        keys = dict((p, norm(BY_POS[p]["cps"])) for p in FULL)
        classes_sorted = sorted(set(keys.values()))
        classes_first = []
        seen_keys = set()
        for p in FULL:
            if keys[p] not in seen_keys:
                seen_keys.add(keys[p])
                classes_first.append(keys[p])
        sizes = dict((k, 0) for k in classes_sorted)
        for p in FULL:
            sizes[keys[p]] += 1
        classes_by_size = sorted(classes_sorted,
                                 key=lambda k: (sizes[k], k))
        print("norm=%s classes=%d" % (norm_name, len(classes_sorted)))
        if norm_name == "full_equivalence":
            assert len(classes_sorted) == 153
        if norm_name == "base_gender_neutral":
            assert len(classes_sorted) == 129
        # Distinct-class permutation: first-occurrence vs sorted.
        add_order(classes_first, classes_sorted, core=False)
        variants = [classes_sorted, classes_first, classes_by_size]
        for subset_name, subset in SUBSETS:
            if subset_name == "full":
                use = variants
            elif norm_name in ("full_equivalence",
                               "base_gender_neutral"):
                use = variants[:2]
            else:
                continue
            for class_order in use:
                class_rank = dict((k, i)
                                  for i, k in enumerate(class_order))
                add_order(subset,
                          sorted(subset,
                                 key=lambda p: (class_rank[keys[p]], p)),
                          core=False)

    # Arm-interleave rank.
    for key_name_, keyfn in (("base", key_base),
                             ("cplen_base", key_cplen_base),
                             ("tone_base", key_tone_base),
                             ("name", key_name)):
        a_sorted = sorted_by(ARM_A, keyfn)
        b_sorted = sorted_by(ARM_B, keyfn)
        inter_ab = []
        inter_ba = []
        for a, b in zip(a_sorted, b_sorted):
            inter_ab += [a, b]
            inter_ba += [b, a]
        for order in (inter_ab, inter_ba,
                      a_sorted + b_sorted, b_sorted + a_sorted):
            add_order(FULL, order, core=False)

    # Grey-rank proxies (transcription-derived, NOT PNG grey).
    proxies = [
        ("proxy_grey_tone", lambda p: BY_POS[p]["tone"]),
        ("proxy_grey_modifier_count",
         lambda p: sum(1 for c in BY_POS[p]["cps"] if c in TONES)),
        ("proxy_grey_utf8_len",
         lambda p: len("".join(chr(c) for c in BY_POS[p]["cps"])
                       .encode("utf-8"))),
        ("proxy_grey_lowbyte_sum",
         lambda p: sum(c & 0xFF for c in BY_POS[p]["cps"])),
        ("proxy_grey_name_len", lambda p: len(BY_POS[p]["name"])),
    ]
    for _subset_name, subset in SUBSETS[:3]:
        for _proxy_name, proxy in proxies:
            add_order(subset,
                      sorted(subset, key=lambda p: (proxy(p), p)),
                      core=False)


# ----------------------------------------------------------------- main
def controls():
    assert HEADER == 39
    assert all(b % 2 == 1 for b in S_BYTES)
    assert len(set(S_BYTES)) == 9
    body = bytes(cp & 0xFF for p in SEL for cp in BY_POS[p]["cps"])
    assert body == HEADLINE_BODY, "sel9 body anchor"
    x = int.from_bytes(body, "big")
    assert x < P
    y2 = (pow(x, 3, P) + 7) % P
    y = pow(y2, (P + 1) // 4, P)
    assert (y * y) % P == y2, "H on curve anchor"
    assert oracle.compress(oracle.mul_jac(1)) == bytes.fromhex(
        "0279be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815"
        "b16f81798")
    # Lehmer machinery, synthetic: perm [2,0,1] has digits [2,0,0],
    # rank 4; identity rank 0, reverse of 4 rank 23.
    assert lehmer_digits([2, 0, 1]) == [2, 0, 0]
    assert factorial_value([2, 0, 0]) == 4
    assert factorial_value(lehmer_digits([0, 1, 2, 3])) == 0
    assert factorial_value(lehmer_digits([3, 2, 1, 0])) == 23
    print("control_ok=True sel_positions=%s" %
          ",".join(str(p) for p in SEL))


def main():
    started = time.time()
    print("seat=038 permutation-rank")
    controls()
    build_orders()
    print("orders=%d" % ORDERS[0])
    for family in sorted(FAMILY_GENERATED):
        print("family_generated %s %d" % (family,
                                          FAMILY_GENERATED[family]))
    assert STATE["generated"] <= GENERATED_CAP, STATE["generated"]
    hits = 0
    checked = 0
    for value, family in SEEN.items():
        checked += 1
        point = oracle.mul_jac(value)
        if point[0] % N == R_REAL:
            hits += 1
            print("HIT family=%s role=k hits_so_far=%d" % (family, hits))
        if oracle.compress(point) == oracle.TARGET_PUBKEY:
            hits += 1
            print("HIT family=%s role=d hits_so_far=%d" % (family, hits))
    print("attempts_generated=%d" % STATE["generated"])
    print("attempts_unique_checked=%d" % checked)
    print("duplicates_skipped=%d" % STATE["duplicates"])
    print("invalid_skipped=%d" % STATE["invalid"])
    print("hits=%d" % hits)
    print("elapsed_seconds=%.2f" % (time.time() - started))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
