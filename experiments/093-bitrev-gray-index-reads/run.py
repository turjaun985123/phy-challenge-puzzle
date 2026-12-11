#!/usr/bin/env python3
"""Seat 093 (Batch 10): bit-reversed / Gray-code index reads.

Hypothesis: the scalar (k most plausibly, d secondarily) is read
from the 256 emoji rows in an order obtained by permuting the row
INDEX BITS: 8-bit reversal, Gray-code encode/decode order, nibble
swap, bit rotations of the index, adjacent-bit / bit-pair swaps,
Morton bit interleave, and compositions thereof. 256 = 2^8 rows is
exactly the size where an author script could apply such a
permutation with one bitwise expression (the deleted-post shuffle /
rotate hint, ANALYSIS.md leads), and the arm size 128 = 2^7 admits
the 7-bit analogues.

Distinction from dead lanes: seat 026 tested arithmetic-progression
gathers (constant stride / diagonal / golden / prime steps) and
bit-PLANES of the data bytes; seat 034 tested variable-step walks
through the spiral. Neither permuted the row order by a function of
the index bits. A bit-reversal or Gray order is not an arithmetic
progression and not a walk: consecutive output rows jump by
data-independent bit patterns (e.g. bitrev8 order starts
0,128,64,192,32,...), so those negatives do not cover this family.

Orders (each asserted to be a permutation of its index range):
  Full 256, 24 orders. Core 8: bitrev8, gray_enc, gray_dec,
  nibble_swap, rev_bits_in_nibbles, swap_adjacent_bits,
  swap_bit_pairs, morton_interleave (low nibble to even bit
  positions, high nibble to odd). Extra 12: rotl8 by 1..7,
  xor_ff (index complement), bitrev-then-gray_enc,
  gray_enc-then-bitrev, bitrev-then-gray_dec,
  gray_dec-then-bitrev. One-based variants 4: bitrev8, gray_enc,
  gray_dec, nibble_swap applied to the 1-based position modulo
  256, minus 1 (author indexing rows 1..256 in an 8-bit register).
  Arm-local 128, 16 orders per arm: bitrev7, gray_enc, gray_dec,
  rotl7 by 1..6, rev_bits_in_3_4_fields, morton_deinterleave7
  (even bits to low field, odd bits to high field),
  swap_adjacent_bits7 (bit 6 fixed), swap_bit_pairs7 (bit 6
  fixed), xor_7f, bitrev7-then-gray_enc, gray_enc-then-bitrev7.

Streams read in permuted row order: first-codepoint low byte,
all-codepoint low bytes (the seat 003 encoding, modifiers
load-bearing), full UTF-8 of every codepoint, skin-tone value
byte (default/none=0, light=1, medium-light=2, medium=3,
medium-dark=4, dark=5; first component of a pair value), and
tone values 3-bit packed MSB-first.

Candidate families (generated counts exact by construction,
asserted below; total 14,496):
  A_full_core_first: core 8 orders, first-low stream, every
    32-byte window (225 starts), big- and little-endian: 3,600.
  A_full_core_tonepack: core 8, 3-bit packed tone (96 bytes),
    every window (65 starts), BE+LE: 1,040.
  B_full_structured: all 24 orders x 5 streams (first-low,
    all-low, UTF-8, tone byte, tone packed) x 8 structured
    starts (block starts 0..224 step 32 on 256-byte streams;
    0,32,...,192 and last window on long streams; 0,8,...,64
    on the 96-byte packed tone) x BE+LE: 1,920.
  B_full_sel9: all 24 orders, rows selected by the 9 s-bytes
    through the permutation and through its inverse, all-low
    assembly tiled/truncated to 32 bytes, BE+LE: 96.
  C_arm_first: 16 arm orders x 2 arms, arm first-low stream
    (128 bytes), every window (97 starts), BE+LE: 6,208.
  C_arm_tonepack: 16 x 2, arm packed tone (48 bytes), every
    window (17 starts), BE+LE: 1,088.
  C_arm_alllow_structured: 16 x 2, arm all-low stream, 8
    structured starts, BE+LE: 512.
  C_arm_sel9: 16 arm-A orders, sel9 arm-local positions through
    the permutation and its inverse, all-low assembly
    tiled/truncated to 32, BE+LE: 32.

Checks, one oracle.mul_jac per unique candidate serving both
roles: k-hit iff point.x mod n == r (z-free); d-hit iff the
compressed point equals the target pubkey, confirmed with
oracle.is_hit. A hit prints HIT and the family name only: never
the scalar, never the order/start metadata that would reconstruct
it. Exit 0 on a clean negative. Deterministic, pure stdlib, no
network. Results are conditional on seat 002's transcription.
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
WINDOW = 32
MUL_CAP = 15000
HEADLINE_BODY = bytes.fromhex(
    "1dffd7ff0d400f0afcc3fdcefc0d400f0da10f3a390f77ff0d400f68fe0d080f")
TONE_VALUES = {
    "default": 0,
    "none": 0,
    "light": 1,
    "medium-light": 2,
    "medium": 3,
    "medium-dark": 4,
    "dark": 5,
}
EXPECTED_GENERATED = {
    "A_full_core_first": 3600,
    "A_full_core_tonepack": 1040,
    "B_full_structured": 1920,
    "B_full_sel9": 96,
    "C_arm_first": 6208,
    "C_arm_tonepack": 1088,
    "C_arm_alllow_structured": 512,
    "C_arm_sel9": 32,
}


def load_rows():
    with open(CSV_PATH, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    rows.sort(key=lambda row: int(row["index"]))
    assert len(rows) == 256, "expected 256 transcription rows"
    parsed = []
    tone_census = {}
    for pos, row in enumerate(rows, start=1):
        assert int(row["index"]) == pos, "indices must be contiguous 1..256"
        arm = row["arm"].strip()
        assert arm == ("A" if pos % 2 == 1 else "B"), "arm parity broken"
        cps = [int(tok, 16) for tok in row["codepoints_hex"].split()]
        assert cps, "row without codepoints"
        raw_tone = row["skin_tone"].strip()
        tone_census[raw_tone] = tone_census.get(raw_tone, 0) + 1
        primary = raw_tone.split("+")[0].strip()
        tone = TONE_VALUES.get(primary, 6)
        parsed.append((pos, arm, cps, tone))
    assert sum(1 for r in parsed if r[1] == "A") == 128
    assert sum(1 for r in parsed if r[1] == "B") == 128
    return parsed, tone_census


def rev_bits(value, width):
    out = 0
    for i in range(width):
        out |= ((value >> i) & 1) << (width - 1 - i)
    return out


def gray_enc(value):
    return value ^ (value >> 1)


def gray_dec(value):
    out = value
    shift = 1
    while (value >> shift) != 0:
        out ^= value >> shift
        shift += 1
    return out


def rotl(value, amount, width):
    mask = (1 << width) - 1
    return ((value << amount) | (value >> (width - amount))) & mask


def morton_interleave(value):
    out = 0
    for j in range(4):
        out |= ((value >> j) & 1) << (2 * j)
        out |= ((value >> (4 + j)) & 1) << (2 * j + 1)
    return out


def morton_deinterleave7(value):
    out = 0
    for j in range(4):
        out |= ((value >> (2 * j)) & 1) << j
    for j in range(3):
        out |= ((value >> (2 * j + 1)) & 1) << (4 + j)
    return out


def full_orders():
    core = [
        ("bitrev8", lambda i: rev_bits(i, 8)),
        ("gray_enc", gray_enc),
        ("gray_dec", gray_dec),
        ("nibble_swap", lambda i: ((i & 0x0F) << 4) | (i >> 4)),
        ("rev_bits_in_nibbles",
         lambda i: (rev_bits(i >> 4, 4) << 4) | rev_bits(i & 0x0F, 4)),
        ("swap_adjacent_bits",
         lambda i: ((i & 0x55) << 1) | ((i >> 1) & 0x55)),
        ("swap_bit_pairs",
         lambda i: ((i & 0x33) << 2) | ((i >> 2) & 0x33)),
        ("morton_interleave", morton_interleave),
    ]
    extra = []
    for amount in range(1, 8):
        extra.append(("rotl8_" + str(amount),
                      lambda i, a=amount: rotl(i, a, 8)))
    extra.append(("xor_ff", lambda i: i ^ 0xFF))
    extra.append(("bitrev_then_gray_enc",
                  lambda i: gray_enc(rev_bits(i, 8))))
    extra.append(("gray_enc_then_bitrev",
                  lambda i: rev_bits(gray_enc(i), 8)))
    extra.append(("bitrev_then_gray_dec",
                  lambda i: gray_dec(rev_bits(i, 8))))
    extra.append(("gray_dec_then_bitrev",
                  lambda i: rev_bits(gray_dec(i), 8)))
    one_based = []
    for name, fn in core[:4]:
        one_based.append((name + "_one_based",
                          lambda i, g=fn: (g((i + 1) & 0xFF) - 1) & 0xFF))
    named = core + extra + one_based
    assert len(named) == 24
    orders = []
    for name, fn in named:
        order = [fn(i) for i in range(256)]
        assert sorted(order) == list(range(256)), "not a permutation: " + name
        orders.append((name, order))
    return orders


def arm_orders():
    named = [
        ("bitrev7", lambda i: rev_bits(i, 7)),
        ("gray_enc7", gray_enc),
        ("gray_dec7", gray_dec),
    ]
    for amount in range(1, 7):
        named.append(("rotl7_" + str(amount),
                      lambda i, a=amount: rotl(i, a, 7)))
    named.append(("rev_bits_in_3_4_fields",
                  lambda i: rev_bits(i & 0x07, 3)
                  | (rev_bits(i >> 3, 4) << 3)))
    named.append(("morton_deinterleave7", morton_deinterleave7))
    named.append(("swap_adjacent_bits7",
                  lambda i: ((i & 0x15) << 1) | ((i >> 1) & 0x15)
                  | (i & 0x40)))
    named.append(("swap_bit_pairs7",
                  lambda i: ((((i & 0x33) << 2) | ((i >> 2) & 0x33))
                             & 0x3F) | (i & 0x40)))
    named.append(("xor_7f", lambda i: i ^ 0x7F))
    named.append(("bitrev7_then_gray_enc",
                  lambda i: gray_enc(rev_bits(i, 7))))
    named.append(("gray_enc_then_bitrev7",
                  lambda i: rev_bits(gray_enc(i), 7)))
    assert len(named) == 16
    orders = []
    for name, fn in named:
        order = [fn(i) for i in range(128)]
        assert sorted(order) == list(range(128)), "not a permutation: " + name
        orders.append((name, order))
    return orders


def pack_tones(tones):
    assert (len(tones) * 3) % 8 == 0
    out = bytearray()
    acc = 0
    acc_bits = 0
    for tone in tones:
        acc = (acc << 3) | tone
        acc_bits += 3
        if acc_bits >= 8:
            acc_bits -= 8
            out.append((acc >> acc_bits) & 0xFF)
            acc &= (1 << acc_bits) - 1
    assert acc_bits == 0
    return bytes(out)


def streams_for(rows_in_order):
    first_low = bytes(cps[0] & 0xFF for _p, _a, cps, _t in rows_in_order)
    all_low = bytearray()
    utf8 = bytearray()
    for _p, _a, cps, _t in rows_in_order:
        for cp in cps:
            all_low.append(cp & 0xFF)
            utf8.extend(chr(cp).encode("utf-8"))
    tone_byte = bytes(tone for _p, _a, _c, tone in rows_in_order)
    tone_packed = pack_tones([tone for _p, _a, _c, tone in rows_in_order])
    return {
        "first_low": first_low,
        "all_low": bytes(all_low),
        "utf8": bytes(utf8),
        "tone_byte": tone_byte,
        "tone_packed": tone_packed,
    }


def structured_starts(length):
    if length == 256:
        return [0, 32, 64, 96, 128, 160, 192, 224]
    if length >= 128:
        return [0, 32, 64, 96, 128, 160, 192, length - WINDOW]
    return [0, 8, 16, 24, 32, 40, 48, length - WINDOW]


def tile32(data):
    assert data
    out = bytearray()
    while len(out) < WINDOW:
        out.extend(data)
    return bytes(out[:WINDOW])


def main():
    start_time = time.monotonic()
    rows, tone_census = load_rows()
    header, r, s = oracle.decode_signature()
    s_sig = s.to_bytes((s.bit_length() + 7) // 8, "big")
    print("rows=256 armA=128 armB=128 header=" + str(header))
    print("s_significant_bytes=" + str(len(s_sig)) + " s_sig=" + s_sig.hex())
    assert header == 39
    assert sorted(s_sig) == [11, 41, 43, 91, 137, 161, 171, 177, 217]
    for raw_tone in sorted(tone_census):
        print("tone_census " + raw_tone + "=" + str(tone_census[raw_tone]))

    gen = oracle.mul_jac(1)
    assert gen == oracle.G
    assert oracle.mul_jac(2) == oracle.mul(2)
    assert gen[0] % oracle.N != r
    assert not oracle.is_hit(1)
    for value in range(256):
        assert gray_dec(gray_enc(value)) == value
        assert rev_bits(rev_bits(value, 8), 8) == value
    assert rev_bits(1, 8) == 128
    assert gray_enc(2) == 3
    print("control_ok=True")

    by_pos = dict((pos, cps) for pos, _a, cps, _t in rows)
    body = bytearray()
    for pos in sorted(s_sig):
        for cp in by_pos[pos]:
            body.append(cp & 0xFF)
    print("headline_body_match=" + str(bytes(body) == HEADLINE_BODY)
          + " headline_body_len=" + str(len(body)))

    full = full_orders()
    arm = arm_orders()
    print("full_orders=" + str(len(full)) + " arm_orders=" + str(len(arm)))
    print("full_order_names=" + ",".join(name for name, _o in full))
    print("arm_order_names=" + ",".join(name for name, _o in arm))

    candidates = {}
    family_generated = {}
    skipped_zero = 0

    def offer_scalar(scalar, family):
        nonlocal skipped_zero
        family_generated[family] = family_generated.get(family, 0) + 1
        scalar %= oracle.N
        if scalar == 0:
            skipped_zero += 1
        elif scalar not in candidates:
            candidates[scalar] = family

    def offer_bytes(data, family):
        assert len(data) == WINDOW
        offer_scalar(int.from_bytes(data, "big"), family)
        offer_scalar(int.from_bytes(data, "little"), family)

    def offer_windows(data, family):
        for start in range(len(data) - WINDOW + 1):
            offer_bytes(data[start:start + WINDOW], family)

    def offer_structured(data, family):
        starts = structured_starts(len(data))
        assert len(starts) == 8
        for start in starts:
            assert 0 <= start <= len(data) - WINDOW
            offer_bytes(data[start:start + WINDOW], family)

    def sel9_assembly(selected_rows):
        buf = bytearray()
        for _p, _a, cps, _t in selected_rows:
            for cp in cps:
                buf.append(cp & 0xFF)
        return tile32(bytes(buf))

    # Full-256 orders: core all-windows, all structured, sel9.
    for idx, (_name, order) in enumerate(full):
        permuted = [rows[j] for j in order]
        streams = streams_for(permuted)
        if idx < 8:
            assert len(streams["first_low"]) == 256
            assert len(streams["tone_packed"]) == 96
            offer_windows(streams["first_low"], "A_full_core_first")
            offer_windows(streams["tone_packed"], "A_full_core_tonepack")
        for label in ("first_low", "all_low", "utf8", "tone_byte",
                      "tone_packed"):
            offer_structured(streams[label], "B_full_structured")
        inverse = [0] * 256
        for position, row_index in enumerate(order):
            inverse[row_index] = position
        for mapping in (order, inverse):
            selected = [rows[mapping[pos - 1]] for pos in sorted(s_sig)]
            offer_bytes(sel9_assembly(selected), "B_full_sel9")

    # Arm-local orders, applied to each arm separately.
    arm_rows = {
        "A": [row for row in rows if row[1] == "A"],
        "B": [row for row in rows if row[1] == "B"],
    }
    for arm_name in ("A", "B"):
        base = arm_rows[arm_name]
        assert len(base) == 128
        for _name, order in arm:
            permuted = [base[j] for j in order]
            streams = streams_for(permuted)
            assert len(streams["first_low"]) == 128
            assert len(streams["tone_packed"]) == 48
            offer_windows(streams["first_low"], "C_arm_first")
            offer_windows(streams["tone_packed"], "C_arm_tonepack")
            offer_structured(streams["all_low"],
                             "C_arm_alllow_structured")
            if arm_name == "A":
                inverse = [0] * 128
                for position, row_index in enumerate(order):
                    inverse[row_index] = position
                local = [(pos - 1) // 2 for pos in sorted(s_sig)]
                for mapping in (order, inverse):
                    selected = [base[mapping[j]] for j in local]
                    offer_bytes(sel9_assembly(selected), "C_arm_sel9")

    total_generated = 0
    for family in sorted(EXPECTED_GENERATED):
        got = family_generated.get(family, 0)
        assert got == EXPECTED_GENERATED[family], (
            "generated count mismatch in " + family)
        total_generated += got
        print("family " + family + " generated=" + str(got))
    assert total_generated == 14496
    unique = len(candidates)
    muls = unique + 2
    print("generated=" + str(total_generated) + " unique=" + str(unique)
          + " skipped_zero=" + str(skipped_zero))
    print("oracle_muls=" + str(muls) + " mul_cap=" + str(MUL_CAP))
    assert muls <= MUL_CAP, "mul budget exceeded"

    hits_k = 0
    hits_d = 0
    for scalar, family in candidates.items():
        point = oracle.mul_jac(scalar)
        if point is not None and point[0] % oracle.N == r:
            hits_k += 1
            print("HIT family=" + family)
        if point is not None and oracle.compress(point) == oracle.TARGET_PUBKEY:
            if oracle.is_hit(scalar):
                hits_d += 1
                print("HIT family=" + family)
    hits = hits_k + hits_d
    elapsed = time.monotonic() - start_time
    print("attempts=" + str(unique) + " hits_k=" + str(hits_k)
          + " hits_d=" + str(hits_d) + " hits=" + str(hits))
    print("elapsed_s=" + format(elapsed, ".1f"))
    if hits == 0:
        print("verdict=clean_negative: no tested bit-reversed/Gray/"
              "nibble/rotation index-permuted read is k or d")
    else:
        print("verdict=HIT reported privately to owner; value withheld")
    return 0


if __name__ == "__main__":
    sys.exit(main())
