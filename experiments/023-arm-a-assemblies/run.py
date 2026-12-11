#!/usr/bin/env python3
"""Seat 023 (Batch 03): arm-A-only assemblies as k (r-match) and d (oracle).

Hypothesis: seat 020 fingerprint -- all 9 significant s bytes are odd,
so all s-selected emojis sit on arm A (p = 2^-9 if uniform). Arm A
(128 glyphs, odd draw positions) may be the data arm and arm B filler
or a second channel. Seat 013 already killed every contiguous 32-byte
low-byte window/rotation of the arm-A streams, so this seat tests only
NON-contiguous arm-A assemblies: strided picks, folds (128 -> 64 -> 32
and block folds), XOR/add halves, interleavings, rotations of folded
results, reversals, position-weighted and polynomial assemblies,
bit-plane / tone packings, and sel9-anchored blocks and selectors.
No hashing; one assembly + one check, consistent with the 4 ms claim.
Every candidate is tested in both roles: k-hit iff point.x mod n == r
(z-free), d-hit iff the compressed point equals the target pubkey
(oracle.is_hit predicate, run as confirmation on any d-hit).

Source: experiments/002-emoji-transcription/transcription.csv, arm A
rows only (asserted 128, odd positions). Results are conditional on
that transcription, tones included (author: recoloring ~97% close);
fold/bit families are the most error-fragile (seat 020).

Streams derived from the 128 arm-A glyphs, in draw order:
  per-glyph (128 bytes each): base_low (first cp low byte), last_low,
    mid_byte ((first cp >> 8) & 0xFF), high_byte ((first cp >> 16)
    & 0xFF), tone_byte (skin-tone modifier value 1..5, else 0),
    second_low (second cp low byte, else 0), cp_count
  all-codepoint: all_low (416 bytes), all_mid (416)
  codepoint-width: base3be / base3le (384), all3be (1248)
  encoded: utf8 and utf16le of the arm-A glyph strings
14 streams total. Byte assemblies are offered big- and little-endian,
globally deduplicated by scalar value mod n.

Families (generated counts exact by construction; CI prints realised
per-family generated / new-unique):
  fold_permuted      14 streams x 6 perms x 3 fold ops x 2 endian = 504
  stride32           7 streams x 2 dir x 10 strides x 11 starts x 2 = 3080
  stride64_fold      7 x 2 dir x 4 strides x 11 starts x 2 fold x 2 = 2464
  rotations_final    8 folded bases x 32 rotations x 2 = 512
  byte_bit           8 bases x 9 bit transforms x 2 = 144
  sel9_anchored      9 anchors x 3 placements x 6 perms x 4 variants
                     x 2 = 1296
  sel9_selector      3 formulas x 10 steps x 4 variants x 2 = 240
  weighted_fold      7 streams x 2 dir x 4 weightings x 2 fold x 2 = 224
  poly_scalar        14 streams x 2 dir x 4 multipliers x 2 combine = 224
  weighted_sum       7 streams x 2 dir x 3 weightings = 42
  cp_scalar          6 codepoint-sum scalars = 6
  bit_planes         10 features x 2 packings x 4 tilings x 2 = 160
  tone_pack          nibble 36 + 3-bit 8 = 44
  staged_halves      7 streams x 2 dir x 2 ops x 2 endian, stages
                     128->64->32 (x5 streams) and 416->208->104->52->26
                     (x2 streams) = 144
  interleavings      8 pairs x 2 orders x 4 reductions x 2 = 128
  fold_geometry_128  7 streams x 3 geometries x 3 ops x 2 = 126
Total generated = 9338. Unique <= 9338; oracle muls = unique + 3
controls, hard cap 10000 asserted before the loop, keeping this CI
leg well under ~45 s at pure-Python Jacobian speed (seat 013 budget).

A hit prints HIT + counts only: never the scalar, never the family or
parameters that would reconstruct it. Exit 0 on a clean negative (and
on a hit). Deterministic, pure stdlib, no network.
"""
import csv
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "tools"))
import oracle  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(HERE, "..", "002-emoji-transcription",
                        "transcription.csv")
MUL_CAP = 10000
STRIDES32 = [2, 3, 4, 5, 7, 8, 9, 11, 13, 15]
STRIDES64 = [2, 3, 5, 7]
SELECTOR_STEPS = [1, 2, 3, 4, 5, 7, 9, 11, 13, 16]
POLY_MULTS = [33, 37, 131, 257]


def load_arm_a():
    with open(CSV_PATH, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    rows.sort(key=lambda row: int(row["index"]))
    assert len(rows) == 256, "expected 256 transcription rows"
    arm_a = []
    for pos, row in enumerate(rows, start=1):
        assert int(row["index"]) == pos, "indices must be contiguous 1..256"
        arm = row["arm"].strip()
        assert arm == ("A" if pos % 2 == 1 else "B"), "arm parity broken"
        if arm == "A":
            cps = [int(tok, 16) for tok in row["codepoints_hex"].split()]
            assert cps, "row without codepoints"
            arm_a.append((pos, cps))
    assert len(arm_a) == 128, "arm A must hold 128 glyphs"
    return arm_a


def tone_of(cps):
    for cp in cps:
        if 0x1F3FB <= cp <= 0x1F3FF:
            return cp - 0x1F3FA
    return 0


def build_streams(arm_a):
    glyphs = [cps for _pos, cps in arm_a]
    streams = {}
    streams["base_low"] = bytes(cps[0] & 0xFF for cps in glyphs)
    streams["last_low"] = bytes(cps[-1] & 0xFF for cps in glyphs)
    streams["mid_byte"] = bytes((cps[0] >> 8) & 0xFF for cps in glyphs)
    streams["high_byte"] = bytes((cps[0] >> 16) & 0xFF for cps in glyphs)
    streams["tone_byte"] = bytes(tone_of(cps) for cps in glyphs)
    streams["second_low"] = bytes(
        (cps[1] & 0xFF) if len(cps) > 1 else 0 for cps in glyphs)
    streams["cp_count"] = bytes(len(cps) for cps in glyphs)
    streams["all_low"] = bytes(cp & 0xFF for cps in glyphs for cp in cps)
    streams["all_mid"] = bytes(
        (cp >> 8) & 0xFF for cps in glyphs for cp in cps)
    streams["base3be"] = b"".join(
        cps[0].to_bytes(3, "big") for cps in glyphs)
    streams["base3le"] = b"".join(
        cps[0].to_bytes(3, "little") for cps in glyphs)
    streams["all3be"] = b"".join(
        cp.to_bytes(3, "big") for cps in glyphs for cp in cps)
    text = "".join(chr(cp) for cps in glyphs for cp in cps)
    streams["utf8"] = text.encode("utf-8")
    streams["utf16le"] = text.encode("utf-16-le")
    for name in ("base_low", "last_low", "mid_byte", "high_byte",
                 "tone_byte", "second_low", "cp_count"):
        assert len(streams[name]) == 128, name + " must be 128 bytes"
    assert len(streams["all_low"]) == 416, "arm A all-cp stream is 416"
    assert len(streams["all_mid"]) == 416
    assert len(streams["base3be"]) == 384
    assert len(streams["all3be"]) == 1248
    return streams


def permute(stream, perm):
    if perm == "identity":
        return stream
    if perm == "reversed":
        return stream[::-1]
    if perm == "even_odd":
        return stream[0::2] + stream[1::2]
    if perm == "odd_even":
        return stream[1::2] + stream[0::2]
    if perm == "mod4":
        return stream[0::4] + stream[1::4] + stream[2::4] + stream[3::4]
    half = len(stream) // 2
    return stream[half:] + stream[:half]


def fold32(stream, op):
    """Wrap-fold any stream down to 32 bytes."""
    out = bytearray(32)
    for i, b in enumerate(stream):
        j = i % 32
        if op == "xor":
            out[j] ^= b
        elif op == "add":
            out[j] = (out[j] + b) & 0xFF
        else:  # alt_sub: add even 32-blocks, subtract odd ones
            if (i // 32) % 2 == 0:
                out[j] = (out[j] + b) & 0xFF
            else:
                out[j] = (out[j] - b) & 0xFF
    return bytes(out)


def combine(a, b, op):
    if op == "xor":
        return bytes(x ^ y for x, y in zip(a, b))
    if op == "add":
        return bytes((x + y) & 0xFF for x, y in zip(a, b))
    return bytes((x - y) & 0xFF for x, y in zip(a, b))


def rol_byte(b, k):
    return ((b << k) | (b >> (8 - k))) & 0xFF


def bit_reverse_byte(b):
    out = 0
    for _ in range(8):
        out = (out << 1) | (b & 1)
        b >>= 1
    return out


def main():
    start_time = time.monotonic()
    arm_a = load_arm_a()
    glyphs = [cps for _pos, cps in arm_a]
    header, r, s = oracle.decode_signature()
    s_sig = list(s.to_bytes((s.bit_length() + 7) // 8, "big"))
    assert len(s_sig) == 9, "s must have 9 significant bytes"
    assert all(b % 2 == 1 for b in s_sig), "sel9 fingerprint: all odd"
    sel_arm_idx = [(b - 1) // 2 for b in s_sig]
    assert len(set(sel_arm_idx)) == 9
    # Codepoint offsets of the selected glyphs inside the all-cp stream.
    cp_offsets = []
    running = 0
    offset_by_arm_idx = {}
    for idx, cps in enumerate(glyphs):
        offset_by_arm_idx[idx] = running
        running += len(cps)
    for idx in sel_arm_idx:
        cp_offsets.append(offset_by_arm_idx[idx])
    print("rows=256 armA=128 header=" + str(header))
    print("sel9_arm_idx=" + ",".join(str(i) for i in sel_arm_idx))

    gen = oracle.mul_jac(1)
    assert gen == oracle.G
    assert oracle.mul_jac(2) == oracle.mul(2)
    assert oracle.mul_jac(3) == oracle.mul(3)
    assert gen[0] % oracle.N != r
    assert not oracle.is_hit(1)
    print("control_ok=True")

    streams = build_streams(arm_a)
    stream_names = ["base_low", "last_low", "mid_byte", "high_byte",
                    "tone_byte", "second_low", "cp_count", "all_low",
                    "all_mid", "base3be", "base3le", "all3be",
                    "utf8", "utf16le"]
    assert len(stream_names) == 14
    for name in stream_names:
        print("stream " + name + " len=" + str(len(streams[name])))
    names_128 = stream_names[:7]
    stride_names = ["base_low", "last_low", "mid_byte", "tone_byte",
                    "second_low", "all_low", "all_mid"]
    variant_names = ["base_low", "last_low", "mid_byte", "tone_byte"]

    candidates = set()
    family_gen = {}
    family_new = {}
    skipped_zero = [0]

    def offer_scalar(value, family):
        family_gen[family] = family_gen.get(family, 0) + 1
        value %= oracle.N
        if value == 0:
            skipped_zero[0] += 1
        elif value not in candidates:
            candidates.add(value)
            family_new[family] = family_new.get(family, 0) + 1

    def offer_bytes(data, family):
        assert len(data) == 32, family + " assembly must be 32 bytes"
        offer_scalar(int.from_bytes(data, "big"), family)
        offer_scalar(int.from_bytes(data, "little"), family)

    # 1. Permuted block folds of every stream.
    perms = ["identity", "reversed", "even_odd", "odd_even", "mod4",
             "halves_swap"]
    rot_bases = []
    for name in stream_names:
        for perm in perms:
            folded_stream = permute(streams[name], perm)
            for op in ("xor", "add", "alt_sub"):
                data = fold32(folded_stream, op)
                offer_bytes(data, "fold_permuted")
                if (perm == "identity" and op in ("xor", "add")
                        and name in ("base_low", "all_low", "tone_byte",
                                     "utf8")):
                    rot_bases.append(data)
    assert len(rot_bases) == 8

    # 2 + 3. Strided picks (32 bytes, and 64 folded by halves), starts
    # anchored at 0, 1 and the nine sel9 positions.
    for name in stride_names:
        stream = streams[name]
        length = len(stream)
        if length == 128:
            starts = [0, 1] + sel_arm_idx
        else:
            starts = [0, 1] + cp_offsets
        assert len(starts) == 11 and len(set(starts)) == 11
        for directed in (stream, stream[::-1]):
            for stride in STRIDES32:
                for st in starts:
                    data = bytes(directed[(st + t * stride) % length]
                                 for t in range(32))
                    offer_bytes(data, "stride32")
            for stride in STRIDES64:
                for st in starts:
                    picked = bytes(directed[(st + t * stride) % length]
                                   for t in range(64))
                    for op in ("xor", "add"):
                        offer_bytes(combine(picked[:32], picked[32:], op),
                                    "stride64_fold")

    # 4. All rotations of the eight canonical folded bases.
    for base in rot_bases:
        doubled = base + base
        for rot in range(32):
            offer_bytes(doubled[rot:rot + 32], "rotations_final")

    # 5. Per-byte bit transforms of the same bases.
    for base in rot_bases:
        for k in range(1, 8):
            offer_bytes(bytes(rol_byte(b, k) for b in base), "byte_bit")
        offer_bytes(bytes(((b & 0x0F) << 4) | (b >> 4) for b in base),
                    "byte_bit")
        offer_bytes(bytes(bit_reverse_byte(b) for b in base), "byte_bit")

    # 6. Sel9-anchored 32-glyph blocks under non-contiguous perms.
    block_perms = ["even_odd", "odd_even", "halves_swap",
                   "quarters_rot1", "quarters_rot2", "reverse_quarters"]

    def block_perm(block, perm):
        if perm in ("even_odd", "odd_even", "halves_swap"):
            return permute(block, perm)
        quarters = [block[i * 8:(i + 1) * 8] for i in range(4)]
        if perm == "quarters_rot1":
            order = [1, 2, 3, 0]
        elif perm == "quarters_rot2":
            order = [2, 3, 0, 1]
        else:
            order = [3, 2, 1, 0]
        return b"".join(quarters[i] for i in order)

    for anchor in sel_arm_idx:
        for shift in (0, -16, -31):
            indices = [(anchor + shift + t) % 128 for t in range(32)]
            for name in variant_names:
                stream = streams[name]
                block = bytes(stream[i] for i in indices)
                for perm in block_perms:
                    offer_bytes(block_perm(block, perm), "sel9_anchored")

    # 7. Sel9 selector sequences: sel9 indices generate 32 picks.
    for formula in range(3):
        for step in SELECTOR_STEPS:
            indices = []
            for t in range(32):
                anchor = sel_arm_idx[t % 9]
                if formula == 0:
                    idx = anchor + (t // 9) * step
                elif formula == 1:
                    idx = anchor + t * step
                else:
                    idx = anchor * step + t
                indices.append(idx % 128)
            for name in variant_names:
                stream = streams[name]
                offer_bytes(bytes(stream[i] for i in indices),
                            "sel9_selector")

    # 8. Position-weighted bytes, then fold.
    for name in stride_names:
        stream = streams[name]
        for directed in (stream, stream[::-1]):
            weighted = [
                bytes(b ^ (i & 0xFF) for i, b in enumerate(directed)),
                bytes((b + i) & 0xFF for i, b in enumerate(directed)),
                bytes((b * (i + 1)) & 0xFF
                      for i, b in enumerate(directed)),
                bytes(b ^ s_sig[i % 9] for i, b in enumerate(directed)),
            ]
            for wstream in weighted:
                for op in ("xor", "add"):
                    offer_bytes(fold32(wstream, op), "weighted_fold")

    # 9. Polynomial rolling scalars over every stream.
    for name in stream_names:
        stream = streams[name]
        for directed in (stream, stream[::-1]):
            for mult in POLY_MULTS:
                acc_add = 0
                acc_xor = 0
                for b in directed:
                    acc_add = (acc_add * mult + b) % oracle.N
                    acc_xor = ((acc_xor * mult) % oracle.N) ^ b
                offer_scalar(acc_add, "poly_scalar")
                offer_scalar(acc_xor, "poly_scalar")

    # 10. Position-weighted byte sums.
    for name in stride_names:
        stream = streams[name]
        for directed in (stream, stream[::-1]):
            offer_scalar(sum(b * (i + 1)
                             for i, b in enumerate(directed)),
                         "weighted_sum")
            offer_scalar(sum(b * (i + 1) * (i + 1)
                             for i, b in enumerate(directed)),
                         "weighted_sum")
            offer_scalar(sum(b * (2 * i + 1)
                             for i, b in enumerate(directed)),
                         "weighted_sum")

    # 11. Codepoint-sum scalars.
    offer_scalar(sum(cps[0] for cps in glyphs), "cp_scalar")
    offer_scalar(sum(cps[0] * (i + 1)
                     for i, cps in enumerate(glyphs)), "cp_scalar")
    offer_scalar(sum(cps[0] * cps[0] for cps in glyphs), "cp_scalar")
    offer_scalar(sum(cp for cps in glyphs for cp in cps), "cp_scalar")
    offer_scalar(sum(cp * (i + 1)
                     for i, cps in enumerate(glyphs) for cp in cps),
                 "cp_scalar")
    product = 1
    for cps in glyphs:
        product = product * cps[0] % oracle.N
    offer_scalar(product, "cp_scalar")

    # 12. Feature bit-planes: 128 bits packed, tiled to 32 bytes.
    features = [
        [1 if tone_of(cps) > 0 else 0 for cps in glyphs],
        [1 if tone_of(cps) >= 4 else 0 for cps in glyphs],
        [1 if 0x200D in cps else 0 for cps in glyphs],
        [1 if 0xFE0F in cps else 0 for cps in glyphs],
        [1 if 0x2640 in cps else 0 for cps in glyphs],
        [1 if 0x2642 in cps else 0 for cps in glyphs],
        [1 if len(cps) >= 4 else 0 for cps in glyphs],
        [cps[0] & 1 for cps in glyphs],
        [1 if (cps[0] & 0xFF) >= 128 else 0 for cps in glyphs],
        [1 if len(cps) > 1 and 0x1F3FB <= cps[1] <= 0x1F3FF else 0
         for cps in glyphs],
    ]
    assert len(features) == 10
    for bits in features:
        assert len(bits) == 128
        for msb_first in (True, False):
            packed = bytearray(16)
            for i, bit in enumerate(bits):
                if bit:
                    if msb_first:
                        packed[i // 8] |= 1 << (7 - (i % 8))
                    else:
                        packed[i // 8] |= 1 << (i % 8)
            packed = bytes(packed)
            inv = bytes(b ^ 0xFF for b in packed)
            for data in (packed + packed, packed + inv, inv + packed,
                         packed[::-1] + packed[::-1]):
                offer_bytes(data, "bit_planes")

    # 13. Tone packings: nibbles (64 bytes, fold halves) and 3-bit.
    tones = [tone_of(cps) for cps in glyphs]
    for variant in range(3):
        if variant == 0:
            values = tones
        elif variant == 1:
            values = [t + 1 for t in tones]
        else:
            values = [t ^ 5 for t in tones]
        for hi_first in (True, False):
            packed = bytearray()
            for i in range(0, 128, 2):
                if hi_first:
                    packed.append((values[i] << 4) | values[i + 1])
                else:
                    packed.append((values[i + 1] << 4) | values[i])
            for op in ("xor", "add", "sub"):
                offer_bytes(combine(bytes(packed[:32]),
                                    bytes(packed[32:]), op), "tone_pack")
    for msb_first in (True, False):
        acc = 0
        nbits = 0
        packed = bytearray()
        for t in tones:
            if msb_first:
                acc = (acc << 3) | t
                nbits += 3
                while nbits >= 8:
                    nbits -= 8
                    packed.append((acc >> nbits) & 0xFF)
                    acc &= (1 << nbits) - 1
            else:
                acc |= t << nbits
                nbits += 3
                while nbits >= 8:
                    packed.append(acc & 0xFF)
                    acc >>= 8
                    nbits -= 8
        if nbits > 0:
            if msb_first:
                packed.append((acc << (8 - nbits)) & 0xFF)
            else:
                packed.append(acc & 0xFF)
        assert len(packed) == 48, "128 tones at 3 bits pack to 48 bytes"
        for op in ("xor", "add"):
            offer_bytes(fold32(bytes(packed), op), "tone_pack")

    # 14. Staged XOR/add halves: 128 -> 64 -> 32; 416 -> ... -> 26.
    for name in stride_names:
        stream = streams[name]
        for directed in (stream, stream[::-1]):
            for op in ("xor", "add"):
                current = directed
                while len(current) % 2 == 0 and len(current) > 32:
                    half = len(current) // 2
                    current = combine(current[:half], current[half:], op)
                    offer_scalar(int.from_bytes(current, "big"),
                                 "staged_halves")
                    offer_scalar(int.from_bytes(current, "little"),
                                 "staged_halves")

    # 15. Interleavings of arm-A streams (both orders), reduced to 32.
    pairs = [("base_low", "tone_byte"), ("base_low", "mid_byte"),
             ("base_low", "last_low"), ("base_low", "second_low"),
             ("tone_byte", "mid_byte"), ("mid_byte", "last_low")]
    pair_streams = [(streams[a], streams[b]) for a, b in pairs]
    pair_streams.append((streams["base_low"],
                         streams["base_low"][::-1]))
    pair_streams.append((streams["all_low"], streams["all_low"][::-1]))
    assert len(pair_streams) == 8
    for first, second in pair_streams:
        assert len(first) == len(second)
        for left, right in ((first, second), (second, first)):
            mixed = bytearray()
            for x, y in zip(left, right):
                mixed.append(x)
                mixed.append(y)
            mixed = bytes(mixed)
            offer_bytes(fold32(mixed, "xor"), "interleavings")
            offer_bytes(fold32(mixed, "add"), "interleavings")
            offer_bytes(mixed[:32], "interleavings")
            offer_bytes(mixed[-32:], "interleavings")

    # 16. Fold geometries on the 128-byte streams: halves, even/odd,
    # mod-4 classes, each combined down to 32 bytes.
    for name in names_128:
        stream = streams[name]
        for geometry in ("halves", "even_odd", "mod4"):
            for op in ("xor", "add", "sub"):
                if geometry == "halves":
                    stage = combine(stream[:64], stream[64:], op)
                    data = combine(stage[:32], stage[32:], op)
                elif geometry == "even_odd":
                    stage = combine(stream[0::2], stream[1::2], op)
                    data = combine(stage[:32], stage[32:], op)
                else:
                    data = stream[0::4]
                    for residue in (1, 2, 3):
                        data = combine(data, stream[residue::4], op)
                offer_bytes(data, "fold_geometry_128")

    generated = sum(family_gen.values())
    for family in family_gen:
        print("family " + family
              + " generated=" + str(family_gen[family])
              + " new_unique=" + str(family_new.get(family, 0)))
    unique = len(candidates)
    muls = unique + 3
    print("generated=" + str(generated) + " unique=" + str(unique)
          + " skipped_zero=" + str(skipped_zero[0]))
    print("oracle_muls=" + str(muls) + " mul_cap=" + str(MUL_CAP))
    assert generated == 9338, "generated count drifted from design"
    assert muls <= MUL_CAP, "mul budget exceeded"

    hits_k = 0
    hits_d = 0
    for scalar in candidates:
        point = oracle.mul_jac(scalar)
        if point is not None and point[0] % oracle.N == r:
            hits_k += 1
            print("HIT")
        if (point is not None
                and oracle.compress(point) == oracle.TARGET_PUBKEY):
            if oracle.is_hit(scalar):
                hits_d += 1
                print("HIT")
    hits = hits_k + hits_d
    elapsed = time.monotonic() - start_time
    print("attempts=" + str(unique) + " hits_k=" + str(hits_k)
          + " hits_d=" + str(hits_d) + " hits=" + str(hits))
    print("elapsed_s=" + format(elapsed, ".1f"))
    if hits == 0:
        print("verdict=clean_negative: no tested non-contiguous arm-A "
              "assembly is k or d")
    else:
        print("verdict=HIT reported privately to owner; value withheld")
    return 0


if __name__ == "__main__":
    sys.exit(main())
