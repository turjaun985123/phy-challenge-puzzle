#!/usr/bin/env python3
"""Seat 095: emoji name alphabetical rank stream.

Hypothesis: k (or d) is assembled from the alphabetical rank of each
row's emoji name -- a no-hashing, solver-reconstructible byte per row.
Seat 066 measured name_alpha order correlation (rho=0.2074, weak
signal) and tested rank transforms delta/xor/plus-draw/minus-draw as
windows; it did NOT test the plain rank bytes themselves, ranks
within arm, base-name ranks, dense (tie-sharing) ranks, or the
inverse permutation (draw positions read in name-sorted order).
Seat 055 tested dictionary ids of name TOKENS (word identity), a
different alphabet: a token id depends on one word, a name rank
depends on the whole name's position among all 256 names. This seat
tests the rank stream proper.

Name keys (4 variants): full name; base name (tone suffix after ':'
stripped); base name with gender tokens removed; last-token-first
(last alpha token, then full name). Per variant, core 256-byte
streams in draw order: global rank among 256 (ties broken by draw
index, so a true permutation), rank within own arm (0..127),
arm rank scaled x2 plus arm bit, and the inverse permutation
(draw index of the row holding each rank, read in sorted order).
Extra cores once: dense rank of full name, dense rank of base name,
dense base rank scaled to 0..255, and position within the row's
base-name group. Transforms: plain, plus1 mod 256, adjacent delta
mod 256 (wrap), adjacent xor (wrap), complement 255-x. Readings:
strided 32-byte windows BE/LE over full streams, arm substreams
(global and arm rank, plain/delta), reversed plain global/inverse,
codepoint low bytes read in name-sorted order, xor/add folds to
32 bytes, and sel9 assemblies (tile/padR/padL, s/ascending/reverse
order). Every unique scalar is checked once with mul_jac as both
k (x mod n == r, z-free) and d (target pubkey). A hit prints HIT
plus family and role only, never the scalar.
"""
import collections
import csv
import math
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "tools"))
import oracle

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
CSV_PATH = os.path.join(ROOT, "experiments", "002-emoji-transcription",
                        "transcription.csv")

GENDER_TOKENS = {"man", "woman", "men", "women", "person", "people",
                 "persons", "male", "female", "boy", "girl"}
VARIANTS = ["full", "base", "base_nogender", "lastword"]
TRANSFORMS = ["plain", "plus1", "delta", "xoradj", "complement"]


def name_key(name, variant):
    lowered = name.lower()
    if variant == "full":
        return lowered
    base = lowered.split(":")[0].strip()
    if variant == "base":
        return base
    toks = re.findall(r"[a-z]+", base)
    if variant == "base_nogender":
        kept = [t for t in toks if t not in GENDER_TOKENS]
        return " ".join(kept)
    # lastword: sort by final alpha token, then the full name.
    last = toks[-1] if toks else ""
    return last + " " + lowered


def ranks_for(keys, indices):
    """Permutation ranks of rows `indices` by (key, draw index)."""
    order = sorted(indices, key=lambda i: (keys[i], i))
    rank = {}
    for pos, i in enumerate(order):
        rank[i] = pos
    return rank, order


def dense_ranks(keys):
    distinct = sorted(set(keys))
    pos = dict((k, i) for i, k in enumerate(distinct))
    return [pos[k] for k in keys], len(distinct)


def transform(data, name):
    n = len(data)
    if name == "plain":
        return bytes(data)
    if name == "plus1":
        return bytes((b + 1) % 256 for b in data)
    if name == "delta":
        return bytes((data[(i + 1) % n] - data[i]) % 256
                     for i in range(n))
    if name == "xoradj":
        return bytes(data[(i + 1) % n] ^ data[i] for i in range(n))
    return bytes(255 - b for b in data)


def tile32(b):
    if not b:
        return bytes(32)
    reps = (32 + len(b) - 1) // len(b)
    return (b * reps)[:32]


def pad_right32(b):
    return b[:32] + bytes(32 - min(len(b), 32))


def pad_left32(b):
    return bytes(32 - min(len(b), 32)) + b[:32]


def fold32(data, mode):
    out = bytearray(32)
    for i, b in enumerate(data):
        if mode == "xorfold":
            out[i % 32] ^= b
        else:
            out[i % 32] = (out[i % 32] + b) % 256
    return bytes(out)


def pearson(xs, ys):
    n = len(xs)
    mx = sum(xs) / n
    my = sum(ys) / n
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den = math.sqrt(sum((x - mx) ** 2 for x in xs)
                    * sum((y - my) ** 2 for y in ys))
    return num / den if den else 0.0


def main():
    with open(CSV_PATH, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    rows.sort(key=lambda row: int(row["index"]))
    assert len(rows) == 256
    arm_counts = collections.Counter(row["arm"] for row in rows)
    assert arm_counts["A"] == 128 and arm_counts["B"] == 128
    print("rows", len(rows), "arm counts",
          dict(sorted(arm_counts.items())))

    header, r, s = oracle.decode_signature()
    positions = list(s.to_bytes(32, "big").lstrip(b"\x00"))
    print("signature header", header, "sel9 positions", positions)
    # Proven anchors (ANALYSIS.md Batch 01/02): sel9 set and H body.
    assert sorted(positions) == [11, 41, 43, 91, 137, 161, 171, 177, 217]
    body = bytearray()
    for p in sorted(positions):
        for cp in rows[p - 1]["codepoints_hex"].split():
            body.append(int(cp, 16) & 0xFF)
    assert len(body) == 32
    oracle.decompress(bytes([3]) + bytes(body))
    print("control H body len 32 on-curve prefix 3")
    assert oracle.mul_jac(1) == oracle.G
    print("control mul_jac(1) == G")
    muls = 1

    names = [row["name"] for row in rows]
    arms = [row["arm"] for row in rows]
    low_bytes = [int(row["codepoints_hex"].split()[0], 16) & 0xFF
                 for row in rows]
    print("distinct full names", len(set(names)))

    # Build core streams. full_streams: (label, bytes256) windowed at
    # stride 8; arm_streams: (label, bytes128) windowed at stride 4;
    # sel9_sources: (label, bytes256) read at sel9 positions.
    full_streams = []
    arm_streams = []
    sel9_sources = []

    for variant in VARIANTS:
        keys = [name_key(name, variant) for name in names]
        rank, order = ranks_for(keys, list(range(256)))
        global_rank = bytes(rank[i] for i in range(256))
        inverse = bytes(order[pos] for pos in range(256))
        arm_rank = [0] * 256
        for arm in ("A", "B"):
            idx = [i for i in range(256) if arms[i] == arm]
            sub_rank, _sub_order = ranks_for(keys, idx)
            for i in idx:
                arm_rank[i] = sub_rank[i]
        arm_rank_bytes = bytes(arm_rank)
        arm_scaled = bytes(arm_rank[i] * 2 + (0 if arms[i] == "A" else 1)
                           for i in range(256))
        _dense, distinct = dense_ranks(keys)
        print("variant", variant, "distinct keys", distinct,
              "rho draw-vs-rank",
              round(pearson(list(range(256)),
                            [rank[i] for i in range(256)]), 4))
        cores = (("global", global_rank), ("armrank", arm_rank_bytes),
                 ("armscaled", arm_scaled), ("inverse", inverse))
        for core_name, core in cores:
            sel9_sources.append((variant + "/" + core_name, core))
            for tr in TRANSFORMS:
                full_streams.append(
                    (variant + "/" + core_name + "/" + tr,
                     transform(core, tr)))
        for core_name, core in (("global", global_rank),
                                ("armrank", arm_rank_bytes)):
            for arm in ("A", "B"):
                sub = bytes(core[i] for i in range(256)
                            if arms[i] == arm)
                for tr in ("plain", "delta"):
                    arm_streams.append(
                        (variant + "/" + core_name + "/arm" + arm
                         + "/" + tr, transform(sub, tr)))
        full_streams.append((variant + "/global/reversed",
                             global_rank[::-1]))
        full_streams.append((variant + "/inverse/reversed",
                             inverse[::-1]))
        sorted_low = bytes(low_bytes[order[pos]] for pos in range(256))
        full_streams.append((variant + "/sorted-lowbyte", sorted_low))

    # Extra cores: dense ranks and within-base-group position.
    full_keys = [name_key(name, "full") for name in names]
    base_keys = [name_key(name, "base") for name in names]
    dense_full, distinct_full = dense_ranks(full_keys)
    dense_base, distinct_base = dense_ranks(base_keys)
    print("distinct base names", distinct_base)
    if distinct_base > 1:
        scaled_base = [d * 255 // (distinct_base - 1) for d in dense_base]
    else:
        scaled_base = [0] * 256
    groups = collections.defaultdict(list)
    for i in range(256):
        groups[base_keys[i]].append(i)
    within_base = [0] * 256
    for members in groups.values():
        ordered = sorted(members, key=lambda i: (full_keys[i], i))
        for pos, i in enumerate(ordered):
            within_base[i] = pos
    print("base groups", len(groups), "largest group",
          max(len(m) for m in groups.values()))
    extras = (("dense-full", bytes(d % 256 for d in dense_full)),
              ("dense-base", bytes(d % 256 for d in dense_base)),
              ("dense-base-scaled", bytes(scaled_base)),
              ("within-base-pos", bytes(within_base)))
    for core_name, core in extras:
        sel9_sources.append((core_name, core))
        for tr in TRANSFORMS:
            full_streams.append((core_name + "/" + tr,
                                 transform(core, tr)))

    print("full streams", len(full_streams),
          "arm streams", len(arm_streams),
          "sel9 sources", len(sel9_sources))

    seen = {}
    generated = 0
    duplicates = 0
    invalid = 0

    def add_bytes(b32, family):
        nonlocal generated, duplicates, invalid
        for endian, label in (("big", "BE"), ("little", "LE")):
            generated += 1
            value = int.from_bytes(b32, endian)
            if not 1 <= value < oracle.N:
                invalid += 1
                continue
            if value in seen:
                duplicates += 1
            else:
                seen[value] = family + "/" + label

    # Sel9 assemblies first (most author-plausible pointed forms).
    orders = (("s-order", positions),
              ("ascending", sorted(positions)),
              ("rev-s-order", positions[::-1]))
    for label, core in sel9_sources:
        for order_name, order in orders:
            b9 = bytes(core[p - 1] for p in order)
            base = label + "/sel9/" + order_name
            add_bytes(tile32(b9), base + "/tile")
            add_bytes(pad_right32(b9), base + "/padR")
            add_bytes(pad_left32(b9), base + "/padL")
    print("after sel9: generated", generated, "unique", len(seen))

    for label, data in full_streams:
        for off in range(0, len(data) - 31, 8):
            add_bytes(data[off:off + 32], label + "/w" + str(off))
        add_bytes(fold32(data, "xorfold"), label + "/xorfold")
        add_bytes(fold32(data, "addfold"), label + "/addfold")
    for label, data in arm_streams:
        for off in range(0, len(data) - 31, 4):
            add_bytes(data[off:off + 32], label + "/w" + str(off))

    print("generated", generated, "unique", len(seen),
          "duplicates", duplicates, "invalid", invalid)

    hits = 0
    for value, family in seen.items():
        point = oracle.mul_jac(value)
        muls += 1
        if point is None:
            continue
        if point[0] % oracle.N == r:
            hits += 1
            print("HIT", family, "role k")
        if oracle.compress(point) == oracle.TARGET_PUBKEY:
            hits += 1
            print("HIT", family, "role d")
    print("checked unique", len(seen), "muls", muls, "hits", hits)
    print("verdict:", "HIT FOUND" if hits else
          "no hit in name alphabetical rank stream family")
    return 0


if __name__ == "__main__":
    sys.exit(main())
