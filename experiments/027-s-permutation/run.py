#!/usr/bin/env python3
"""Seat 027: the ORDER of the 9 significant s bytes as data.

Seat 003 proved the s bytes as a SET: 1-based positions, read in
ascending draw order, codepoint low bytes give the 32-byte body of
point H. Seat 020 flagged the residue: s itself is NOT sorted, so
either the order is payload (a permutation instruction, fitting the
reported shuffle/rotate hint) or the bytes were generated first and
positions derived. This seat exhausts the author-plausible readings
of that order:

  * permutation descriptors: rank order p, inverse, Lehmer code,
    factorial rank, inversion vectors, parity, cycles, displacement;
  * p and its derived permutations (powers, reverse compositions,
    argsort variants, factorial unrankings of derived numbers) as a
    shuffle key over sel9 chunks, and over arm-A / arm-B / full
    low-byte and base-byte streams (groups of 9, 9 contiguous
    blocks, residue classes mod 9, glyph groups of 9);
  * rank-derived scalars and offsets combined with base assemblies;
  * s bytes (and rank/Lehmer numbers) as rotation amounts: whole
    256-bit scalar rotations, body byte rotations, per-byte bit
    rotations tiled by the s / rank / Lehmer sequences, per-chunk
    rotations of the 9 sel9 chunks.

Every unique scalar is checked once as k (x(kG) mod n == r, z-free)
and as d (compress(kG) == target pubkey). A hit prints HIT plus its
label and count only; the scalar itself is never printed.

Laws: pure stdlib, deterministic, no network, no hashing of
candidates. Exit 0 on a clean negative.
"""
import csv
import math
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "tools"))
import oracle  # noqa: E402

N = oracle.N
HEADER, R_REAL, S_REAL = oracle.decode_signature()
S_BYTES = list(S_REAL.to_bytes(9, "big"))
CLAIMED_H = bytes.fromhex(oracle.PUZZLE["community_point_claim"])
TARGET = oracle.TARGET_PUBKEY

# ---------------------------------------------------------------- registry
STATE = {"family": "init", "generated": 0, "duplicates": 0, "invalid": 0}
FAMILY_GENERATED = {}
SEEN = {}


def set_family(name):
    STATE["family"] = name
    if name not in FAMILY_GENERATED:
        FAMILY_GENERATED[name] = 0


def add(label, value):
    STATE["generated"] += 1
    FAMILY_GENERATED[STATE["family"]] += 1
    v = value % N
    if v == 0:
        STATE["invalid"] += 1
        return
    if v in SEEN:
        STATE["duplicates"] += 1
        return
    SEEN[v] = label


def add_bytes(label, data):
    assert len(data) == 32, (label, len(data))
    add(label, int.from_bytes(data, "big"))


def xor_fold(stream):
    acc = bytearray(32)
    for i, b in enumerate(stream):
        acc[i % 32] ^= b
    return bytes(acc)


def add_extracts(label, stream):
    assert len(stream) >= 32, (label, len(stream))
    add_bytes(label + "|first32", stream[:32])
    add_bytes(label + "|last32", stream[-32:])
    add_bytes(label + "|xorfold", xor_fold(stream))


# ------------------------------------------------------------- permutation
def lehmer_of(perm):
    out = []
    for i in range(len(perm)):
        out.append(sum(1 for j in range(i + 1, len(perm))
                       if perm[j] < perm[i]))
    return out


def perm_from_lehmer(digits):
    pool = list(range(len(digits)))
    out = []
    for d in digits:
        assert 0 <= d < len(pool), digits
        out.append(pool.pop(d))
    return tuple(out)


def rank_of(perm):
    digits = lehmer_of(perm)
    total = 0
    for i, d in enumerate(digits):
        total += d * math.factorial(len(perm) - 1 - i)
    return total


def unrank(value, size):
    assert 0 <= value < math.factorial(size), value
    digits = []
    rest = value
    for i in range(size):
        weight = math.factorial(size - 1 - i)
        digits.append(rest // weight)
        rest %= weight
    return perm_from_lehmer(digits)


def inverse_of(perm):
    out = [0] * len(perm)
    for i, v in enumerate(perm):
        out[v] = i
    return tuple(out)


def compose(a, b):
    # apply b first, then a
    return tuple(a[b[i]] for i in range(len(a)))


def cycles_of(perm):
    seen = [False] * len(perm)
    cycles = []
    for i in range(len(perm)):
        if seen[i]:
            continue
        cycle = []
        j = i
        while not seen[j]:
            seen[j] = True
            cycle.append(j)
            j = perm[j]
        cycles.append(cycle)
    return cycles


def argsort(values):
    return tuple(sorted(range(len(values)), key=lambda i: (values[i], i)))


def base_number(digits, base):
    total = 0
    for d in digits:
        total = total * base + d
    return total


# ------------------------------------------------------------------ streams
def load_glyphs():
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..",
                        "002-emoji-transcription", "transcription.csv")
    glyphs = []
    with open(path, newline="", encoding="utf-8") as handle:
        for row in csv.reader(handle):
            if not row or row[0] == "index":
                continue
            glyphs.append([int(tok, 16) for tok in row[3].split()])
    assert len(glyphs) == 256, len(glyphs)
    return glyphs


def low_stream(glyphs):
    return bytes(cp & 0xFF for glyph in glyphs for cp in glyph)


def base_stream(glyphs):
    return bytes(glyph[0] & 0xFF for glyph in glyphs)


def shuffle_groups9(stream, perm):
    out = bytearray()
    for i in range(0, len(stream), 9):
        group = stream[i:i + 9]
        if len(group) < 9:
            out += group
        else:
            out += bytes(group[perm[j]] for j in range(9))
    return bytes(out)


def shuffle_blocks9(stream, perm):
    size = len(stream) // 9
    extra = len(stream) % 9
    blocks = []
    pos = 0
    for i in range(9):
        width = size + (1 if i < extra else 0)
        blocks.append(stream[pos:pos + width])
        pos += width
    return b"".join(blocks[perm[j]] for j in range(9))


def shuffle_residue9(stream, perm):
    classes = [stream[c::9] for c in range(9)]
    return b"".join(classes[perm[j]] for j in range(9))


def shuffle_glyph_groups9(glyphs, perm):
    out = []
    for i in range(0, len(glyphs), 9):
        group = glyphs[i:i + 9]
        if len(group) < 9:
            out.extend(group)
        else:
            out.extend(group[perm[j]] for j in range(9))
    return out


def rotate_bytes_left(data, amount):
    if not data:
        return data
    k = amount % len(data)
    return data[k:] + data[:k]


def rotate_scalar_left(value, amount):
    k = amount % 256
    mask = (1 << 256) - 1
    value &= mask
    return ((value << k) | (value >> (256 - k))) & mask if k else value


def rotate_byte_bits(byte, amount, direction):
    k = amount % 8
    if k == 0:
        return byte
    if direction > 0:
        return ((byte << k) | (byte >> (8 - k))) & 0xFF
    return ((byte >> k) | (byte << (8 - k))) & 0xFF


def tile_to_32(values):
    assert values
    return bytes(values[i % len(values)] & 0xFF for i in range(32))


# --------------------------------------------------------------------- main
def main():
    started = time.time()
    assert S_BYTES == [0x5B, 0x89, 0x0B, 0x29, 0x2B, 0xA1, 0xAB, 0xD9, 0xB1]
    sorted_s = sorted(S_BYTES)
    # p[i] = rank of S_BYTES[i] among the sorted s bytes: the sorted-order
    # mapping. Reading sorted positions in s order is governed by p;
    # recovering s order out of sorted order is governed by its inverse.
    p = tuple(sorted_s.index(b) for b in S_BYTES)
    p_inv = inverse_of(p)
    lehmer = lehmer_of(p)
    rank = rank_of(p)
    rank_inv = rank_of(p_inv)
    inversions = sum(lehmer)
    # left-greater inversion vector: e[i] = earlier bytes greater than s[i]
    inv_left = [sum(1 for j in range(i) if S_BYTES[j] > S_BYTES[i])
                for i in range(9)]
    displacement = [S_BYTES[i] - sorted_s[i] for i in range(9)]
    cycles = cycles_of(p)

    assert perm_from_lehmer(lehmer) == p
    assert unrank(rank, 9) == p
    assert compose(p, p_inv) == tuple(range(9))
    assert sum(inv_left) == inversions
    assert rank == 136081, rank
    assert inversions == 7, inversions
    assert sorted(len(c) for c in cycles) == [1, 1, 2, 5], cycles
    power = tuple(range(9))
    for _ in range(10):
        power = compose(p, power)
    assert power == tuple(range(9))  # order of p divides 10

    print("s_bytes", S_BYTES)
    print("sorted_s", sorted_s)
    print("rank_order_p", list(p))
    print("p_inverse", list(p_inv))
    print("lehmer_code", lehmer)
    print("factorial_rank", rank, "of", math.factorial(9))
    print("factorial_rank_inverse", rank_inv)
    print("inversions", inversions, "parity", "odd" if inversions % 2 else "even")
    print("inv_left_greater", inv_left)
    print("displacement", displacement)
    print("cycles", cycles)

    # derived permutation key set, deduplicated by value
    rev = tuple(range(8, -1, -1))
    labelled = []
    current = tuple(range(9))
    for k in range(1, 10):
        current = compose(p, current)
        labelled.append(("p_pow" + str(k), current))
    labelled.append(("identity", tuple(range(9))))
    labelled.append(("p_inverse", p_inv))
    labelled.append(("reverse", rev))
    labelled.append(("p_after_reverse", compose(p, rev)))
    labelled.append(("reverse_after_p", compose(rev, p)))
    labelled.append(("argsort_s_desc",
                     tuple(reversed(argsort(S_BYTES)))))
    labelled.append(("argsort_displacement", argsort(displacement)))
    labelled.append(("argsort_lehmer", argsort(lehmer)))
    labelled.append(("unrank_rank", unrank(rank, 9)))
    labelled.append(("unrank_complement",
                     unrank(math.factorial(9) - 1 - rank, 9)))
    lehmer_low_weight = sum(lehmer[i] * math.factorial(i) for i in range(9))
    labelled.append(("unrank_lehmer_low_weight",
                     unrank(lehmer_low_weight % math.factorial(9), 9)))
    inv_fact_value = sum(inv_left[i] * math.factorial(8 - i)
                         for i in range(9))
    labelled.append(("unrank_inv_left_fact",
                     unrank(inv_fact_value % math.factorial(9), 9)))
    perms = {}
    for name, perm in labelled:
        assert sorted(perm) == list(range(9)), (name, perm)
        if perm not in perms:
            perms[perm] = name
    perm_items = [(name, perm) for perm, name in perms.items()]
    print("perm_labels", len(labelled), "unique_perms", len(perm_items))
    for name, perm in perm_items:
        print("perm", name, list(perm))

    # streams
    glyphs = load_glyphs()
    arm_a = glyphs[0::2]
    arm_b = glyphs[1::2]
    chunks_sorted = []
    for pos in sorted_s:
        chunks_sorted.append(low_stream([glyphs[pos - 1]]))
    chunks_s_order = []
    for pos in S_BYTES:
        chunks_s_order.append(low_stream([glyphs[pos - 1]]))
    body = b"".join(chunks_sorted)
    assert len(body) == 32, len(body)
    assert body == CLAIMED_H[1:], "sel9 body must equal claimed H body"
    print("sel9_chunk_lengths", [len(c) for c in chunks_sorted])

    streams = [
        ("sel9_body", body),
        ("armA_low", low_stream(arm_a)),
        ("armB_low", low_stream(arm_b)),
        ("full_low", low_stream(glyphs)),
        ("armA_base", base_stream(arm_a)),
        ("full_base", base_stream(glyphs)),
    ]
    for name, stream in streams:
        print("stream", name, "length", len(stream))

    # family 1: sel9 chunk permutation (the 9 emoji chunks as units)
    set_family("sel9_chunk_permute")
    for name, perm in perm_items:
        for tag, chunks in (("sorted_chunks", chunks_sorted),
                            ("sorder_chunks", chunks_s_order)):
            joined = b"".join(chunks[perm[j]] for j in range(9))
            add_bytes("chunkperm|" + name + "|" + tag, joined)
            add_bytes("chunkperm_rev|" + name + "|" + tag, joined[::-1])

    # family 2: shuffle key over byte streams, three shuffle geometries
    geometries = [
        ("groups9", shuffle_groups9),
        ("blocks9", shuffle_blocks9),
        ("residue9", shuffle_residue9),
    ]
    for geo_name, geo_fn in geometries:
        set_family("stream_shuffle_" + geo_name)
        for stream_name, stream in streams:
            for perm_name, perm in perm_items:
                shuffled = geo_fn(stream, perm)
                assert len(shuffled) == len(stream)
                add_extracts(geo_name + "|" + stream_name + "|" + perm_name,
                             shuffled)

    # family 3: shuffle key over glyph order, then low-byte stream
    set_family("glyph_shuffle_groups9")
    for tag, glyph_list in (("armA", arm_a), ("full", glyphs)):
        for perm_name, perm in perm_items:
            shuffled = shuffle_glyph_groups9(glyph_list, perm)
            add_extracts("glyphgroups9|" + tag + "|" + perm_name,
                         low_stream(shuffled))

    # derived scalar values from the permutation descriptors
    s_int = int.from_bytes(bytes(S_BYTES), "big")
    sorted_s_int = int.from_bytes(bytes(sorted_s), "big")
    prod_s = 1
    xor_s = 0
    for b in S_BYTES:
        prod_s *= b
        xor_s ^= b
    derived = [
        ("rank", rank),
        ("rank_inverse", rank_inv),
        ("fact9_minus_rank", math.factorial(9) - rank),
        ("lehmer_base9", base_number(lehmer, 9)),
        ("p_base9", base_number(list(p), 9)),
        ("p_inv_base9", base_number(list(p_inv), 9)),
        ("inv_left_base9", base_number(inv_left, 9)),
        ("sum_s", sum(S_BYTES)),
        ("xor_s", xor_s),
        ("prod_s", prod_s),
        ("s_int", s_int),
        ("sorted_s_int", sorted_s_int),
    ]
    for name, value in derived:
        print("derived", name, value)

    # family 4: derived scalars directly, negated, inverted
    set_family("derived_scalars")
    for name, value in derived:
        add("derived|" + name, value)
        add("derived_neg|" + name, N - value)
        add("derived_inv|" + name, pow(value % N, -1, N))

    # family 5: derived values as offsets / factors on base assemblies
    bases = [
        ("body_be", int.from_bytes(body, "big")),
        ("body_le", int.from_bytes(body, "little")),
        ("s_int", s_int),
        ("sorted_s_int", sorted_s_int),
        ("armA_xorfold", int.from_bytes(xor_fold(low_stream(arm_a)), "big")),
        ("full_xorfold", int.from_bytes(xor_fold(low_stream(glyphs)), "big")),
    ]
    set_family("derived_offsets")
    for base_name, base_value in bases:
        for name, value in derived:
            add("offset_add|" + base_name + "|" + name, base_value + value)
            add("offset_sub|" + base_name + "|" + name, base_value - value)
            add("offset_xor|" + base_name + "|" + name, base_value ^ value)
            add("offset_mul|" + base_name + "|" + name, base_value * value)

    # family 6: rank-derived window offsets into shuffled streams
    set_family("shuffled_window_offsets")
    offset_values = [rank, rank_inv, base_number(lehmer, 9),
                     base_number(list(p), 9), sum(S_BYTES)]
    for stream_name, stream in (("armA_low", low_stream(arm_a)),
                                ("full_low", low_stream(glyphs))):
        for perm_name, perm in (("p", p), ("p_inverse", p_inv)):
            for geo_name, geo_fn in (("groups9", shuffle_groups9),
                                     ("blocks9", shuffle_blocks9)):
                shuffled = geo_fn(stream, perm)
                span = len(shuffled) - 31
                for idx, value in enumerate(offset_values):
                    start = value % span
                    add_bytes("window|" + geo_name + "|" + stream_name + "|"
                              + perm_name + "|off" + str(idx),
                              shuffled[start:start + 32])

    # family 7: s bytes / derived numbers as rotation amounts
    amounts = []
    for value in (S_BYTES + [rank % 256, rank % 32, sum(S_BYTES) % 256,
                             base_number(lehmer, 9) % 256,
                             base_number(list(p), 9) % 256,
                             inversions, 10]):
        if value not in amounts:
            amounts.append(value)
    print("rotation_amounts", amounts)
    body_int = int.from_bytes(body, "big")
    set_family("rotations_body")
    for amount in amounts:
        tag = "amt" + str(amount)
        add_bytes("body_byterot_l|" + tag, rotate_bytes_left(body, amount))
        add_bytes("body_byterot_r|" + tag, rotate_bytes_left(body, -amount))
        add("body_bitrot_l|" + tag, rotate_scalar_left(body_int, amount))
        add("body_bitrot_r|" + tag, rotate_scalar_left(body_int, -amount))

    # per-chunk byte rotation, amount taken per chunk position
    set_family("rotations_chunks")
    chunk_amount_seqs = [
        ("sorted_s", sorted_s),
        ("s_order", S_BYTES),
        ("p", list(p)),
        ("lehmer", lehmer),
    ]
    for seq_name, seq in chunk_amount_seqs:
        for direction in (1, -1):
            joined = b"".join(
                rotate_bytes_left(chunks_sorted[j], direction * seq[j])
                for j in range(9))
            add_bytes("chunkrot|" + seq_name + "|dir" + str(direction),
                      joined)

    # per-byte bit rotation, amount sequence tiled over the stream
    set_family("rotations_per_byte")
    amount_seqs = [
        ("s_order", S_BYTES),
        ("sorted_s", sorted_s),
        ("p", list(p)),
        ("p_inverse", list(p_inv)),
        ("lehmer", lehmer),
        ("inv_left", inv_left),
    ]
    rot_streams = [
        ("sel9_body", body),
        ("armA_low", low_stream(arm_a)),
        ("full_low", low_stream(glyphs)),
    ]
    for seq_name, seq in amount_seqs:
        variants = [
            ("mod8_left", lambda a: a % 8, 1),
            ("mod8_right", lambda a: a % 8, -1),
            ("mod7plus1_left", lambda a: a % 7 + 1, 1),
        ]
        for var_name, amount_fn, direction in variants:
            for stream_name, stream in rot_streams:
                rotated = bytes(
                    rotate_byte_bits(b, amount_fn(seq[i % 9]), direction)
                    for i, b in enumerate(stream))
                label = ("byterot|" + seq_name + "|" + var_name + "|"
                         + stream_name)
                if stream_name == "sel9_body":
                    add_bytes(label, rotated)
                else:
                    add_extracts(label, rotated)

    # family 8: descriptor vectors tiled to 32 bytes
    set_family("vector_tiles")
    vectors = [
        ("p", list(p)),
        ("p_inverse", list(p_inv)),
        ("lehmer", lehmer),
        ("inv_left", inv_left),
        ("displacement_mod256", [d % 256 for d in displacement]),
    ]
    for name, vec in vectors:
        add_bytes("tile|" + name, tile_to_32(vec))
        add_bytes("tile_rev|" + name, tile_to_32(list(reversed(vec))))
    for name, vec in (("p", list(p)), ("lehmer", lehmer)):
        add_bytes("tile_ascii|" + name, tile_to_32([d + 48 for d in vec]))

    # ------------------------------------------------------------- checking
    hits = 0
    checked = 0
    for scalar, label in SEEN.items():
        checked += 1
        point = oracle.mul_jac(scalar)
        if point is not None and point[0] % N == R_REAL:
            hits += 1
            print("HIT", label, "as_k", "hits_so_far", hits)
        if point is not None and oracle.compress(point) == TARGET:
            hits += 1
            print("HIT", label, "as_d", "hits_so_far", hits)

    for name in FAMILY_GENERATED:
        print("family_generated", name, FAMILY_GENERATED[name])
    print("attempts_generated", STATE["generated"])
    print("attempts_unique_checked", checked)
    print("duplicates_skipped", STATE["duplicates"])
    print("invalid_skipped", STATE["invalid"])
    print("hits", hits)
    print("elapsed_seconds", round(time.time() - started, 2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
