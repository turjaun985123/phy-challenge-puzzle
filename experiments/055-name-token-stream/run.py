#!/usr/bin/env python3
"""Seat 055: emoji name-token dictionary-id stream.

Hypothesis: the author encoded k (or d) as a byte stream of dictionary
ids of the words in the emoji names -- token identity, distinct from
seat 009 (name initials / full-name ASCII) and seat 040 (name lengths),
both dead. Names are tokenized to lowercase alpha tokens under three
variants (raw; skin-tone phrase tokens stripped; tone + gender words
stripped). Two id schemes per variant: alphabetical dictionary id
mod 256, and frequency-rank id mod 256 (ties broken alphabetically).
Three per-variant streams: first-token id per row, whole-name id per
row (dictionary over distinct joined names), and the token-sequence
stream (all tokens concatenated in row order). Each stream is read as
full / armA / armB / reversed-full substreams with 32-byte windows
(strided, cap-bounded; offsets include 0, centre and end for the
256/128-byte row streams), big- and little-endian. Plus sel9 forms:
the 9 s-byte-selected rows' ids (and their token sequences) in s
order, ascending order and reversed s order, tiled / zero-padded to
32 bytes. Every unique scalar is checked once with mul_jac as both
k (x mod n == r, z-free) and d (target pubkey). A hit prints HIT +
family + role only, never the scalar.
"""
import collections
import csv
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "tools"))
import oracle

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
CSV_PATH = os.path.join(ROOT, "experiments", "002-emoji-transcription",
                        "transcription.csv")

TONE_TOKENS = {"light", "medium", "dark", "skin", "tone"}
GENDER_TOKENS = {"man", "woman", "men", "women", "person", "people",
                 "persons", "male", "female", "boy", "girl"}
VARIANTS = ["raw", "notone", "notone_nogender"]
SCHEMES = ["alpha", "freq"]


def tokens_for(name, variant):
    toks = re.findall(r"[a-z]+", name.lower())
    if variant in ("notone", "notone_nogender"):
        toks = [t for t in toks if t not in TONE_TOKENS]
    if variant == "notone_nogender":
        toks = [t for t in toks if t not in GENDER_TOKENS]
    return toks


def id_map(counter, scheme):
    if scheme == "alpha":
        keys = sorted(counter)
    else:
        keys = [k for k, _ in sorted(counter.items(),
                                      key=lambda kv: (-kv[1], kv[0]))]
    return dict((k, i % 256) for i, k in enumerate(keys))


def tile32(b):
    if not b:
        return bytes(32)
    reps = (32 + len(b) - 1) // len(b)
    return (b * reps)[:32]


def pad_right32(b):
    return b[:32] + bytes(32 - min(len(b), 32))


def pad_left32(b):
    return bytes(32 - min(len(b), 32)) + b[:32]


def main():
    with open(CSV_PATH, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    rows.sort(key=lambda r: int(r["index"]))
    print("rows", len(rows))

    header, r, s = oracle.decode_signature()
    s_bytes = s.to_bytes(32, "big").lstrip(b"\x00")
    positions = list(s_bytes)
    print("signature header", header, "s significant bytes", len(positions))
    print("sel9 positions (1-based)", positions)

    # Controls: arms, sel9 arm membership, H body on-curve, mul_jac(1).
    arm_counts = collections.Counter(row["arm"] for row in rows)
    print("arm counts", dict(sorted(arm_counts.items())))
    sel9_arms = [rows[p - 1]["arm"] for p in positions]
    print("sel9 arms in s order", "".join(sel9_arms))
    for order_name, order in (("s-order", positions),
                              ("ascending", sorted(positions))):
        body = bytearray()
        for p in order:
            for cp in rows[p - 1]["codepoints_hex"].split():
                body.append(int(cp, 16) & 0xFF)
        print("H body", order_name, "len", len(body))
        if len(body) == 32:
            for prefix in (2, 3):
                try:
                    oracle.decompress(bytes([prefix]) + bytes(body))
                    print("H body", order_name, "prefix", prefix, "on-curve")
                except Exception:
                    print("H body", order_name, "prefix", prefix,
                          "not on-curve")
    print("control mul_jac(1) == G:", oracle.mul_jac(1) == oracle.G)
    muls = 1

    # Per-variant tokenization and dictionaries (sizes printed, not
    # asserted: they are corpus-internal and unknown a priori).
    variant_data = {}
    for variant in VARIANTS:
        row_tokens = [tokens_for(row["name"], variant) for row in rows]
        whole_names = [" ".join(toks) for toks in row_tokens]
        token_counter = collections.Counter()
        for toks in row_tokens:
            token_counter.update(toks)
        whole_counter = collections.Counter(whole_names)
        empty_rows = sum(1 for toks in row_tokens if not toks)
        print("variant", variant, "tokens total", sum(token_counter.values()),
              "token dict size", len(token_counter),
              "whole-name dict size", len(whole_counter),
              "empty-after-strip rows", empty_rows)
        variant_data[variant] = (row_tokens, whole_names,
                                 token_counter, whole_counter)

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

    def streams_for(variant, scheme):
        row_tokens, whole_names, token_counter, whole_counter = \
            variant_data[variant]
        token_ids = id_map(token_counter, scheme)
        whole_ids = id_map(whole_counter, scheme)
        first = bytes(token_ids[toks[0]] if toks else 0
                      for toks in row_tokens)
        whole = bytes(whole_ids[name] for name in whole_names)
        seq = bytes(token_ids[t] for toks in row_tokens for t in toks)
        out = {}
        for kind, full in (("first", first), ("whole", whole),
                           ("seq", seq)):
            if kind == "seq":
                arm_a = bytes(token_ids[t] for row, toks
                              in zip(rows, row_tokens)
                              if row["arm"] == "A" for t in toks)
                arm_b = bytes(token_ids[t] for row, toks
                              in zip(rows, row_tokens)
                              if row["arm"] == "B" for t in toks)
            else:
                arm_a = bytes(full[i] for i, row in enumerate(rows)
                              if row["arm"] == "A")
                arm_b = bytes(full[i] for i, row in enumerate(rows)
                              if row["arm"] == "B")
            out[kind] = (full, arm_a, arm_b)
        return out, token_ids

    # Sel9 forms first (most author-plausible), then strided windows.
    orders = (("s-order", positions),
              ("ascending", sorted(positions)),
              ("rev-s-order", positions[::-1]))
    for variant in VARIANTS:
        row_tokens = variant_data[variant][0]
        for scheme in SCHEMES:
            streams, token_ids = streams_for(variant, scheme)
            for kind in ("first", "whole"):
                full = streams[kind][0]
                for order_name, order in orders:
                    b9 = bytes(full[p - 1] for p in order)
                    base = variant + "/" + scheme + "/sel9-" + kind
                    base = base + "/" + order_name
                    add_bytes(tile32(b9), base + "/tile")
                    add_bytes(pad_right32(b9), base + "/padR")
                    add_bytes(pad_left32(b9), base + "/padL")
            for order_name, order in orders[:2]:
                bseq = bytes(token_ids[t] for p in order
                             for t in row_tokens[p - 1])
                base = variant + "/" + scheme + "/sel9-seq/" + order_name
                add_bytes(tile32(bseq), base + "/tile")
                add_bytes(pad_right32(bseq), base + "/padR")
                add_bytes(pad_left32(bseq), base + "/padL")
    print("after sel9 forms: generated", generated, "unique", len(seen))

    for variant in VARIANTS:
        for scheme in SCHEMES:
            streams, _token_ids = streams_for(variant, scheme)
            for kind in ("first", "whole", "seq"):
                full, arm_a, arm_b = streams[kind]
                substreams = (("full", full), ("armA", arm_a),
                              ("armB", arm_b), ("rev", full[::-1]))
                base_stride = 16 if kind == "seq" else 8
                cap = 70 if kind == "seq" else 40
                combo_generated = 0
                for sub_name, data in substreams:
                    family = variant + "/" + scheme + "/" + kind
                    family = family + "/" + sub_name
                    if len(data) < 32:
                        add_bytes(tile32(data), family + "/tile")
                        add_bytes(pad_right32(data), family + "/padR")
                        add_bytes(pad_left32(data), family + "/padL")
                        combo_generated += 6
                        continue
                    stride = max(base_stride,
                                 (len(data) - 31 + cap - 1) // cap)
                    offsets = list(range(0, len(data) - 31, stride))
                    if offsets[-1] != len(data) - 32:
                        offsets.append(len(data) - 32)
                    for off in offsets:
                        add_bytes(data[off:off + 32],
                                  family + "/w" + str(off))
                    combo_generated += 2 * len(offsets)
                print("combo", variant, scheme, kind, "stream lens",
                      len(full), len(arm_a), len(arm_b),
                      "generated", combo_generated)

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
          "no hit in name-token dictionary-id stream family")
    return 0


if __name__ == "__main__":
    sys.exit(main())
