#!/usr/bin/env python3
"""Seat 010: adversarial synthesis -- quantitative audit + bounded candidates.

Verifies every number quoted in FINDINGS.md:
  * probability of 23 leading zero bytes in a random ECDSA s
  * claimed community point: on-curve?, bit-lengths, byte-pattern stats,
    entropy, transforms, algebraic relations (R / Q / s*G / r*G)
  * Kangaroo interval arithmetic vs the 4 ms constraint
  * author-statement timeline spans, 97% recoloring arithmetic
  * PNG chunk inventory (headers only, defensive) + structured-offset windows
  * bounded alternative-hypothesis candidates checked as d (d*G == target)
    AND as k (x(k*G) mod n == r, which needs no message digest z)

Deterministic, pure stdlib, no network. Never prints a candidate value that
hits: HIT + count only. Exit 0 on a negative result.
"""
import base64
import collections
import datetime
import hashlib
import math
import os
import struct
import sys

sys.path.insert(
    0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools")
)
import oracle  # noqa: E402

N = oracle.N
P = oracle.P
MULS = 0
HITS = 0


def mul_counted(k, point=oracle.G):
    global MULS
    MULS += 1
    return oracle.mul_jac(k, point)


def shannon_entropy_bits_per_byte(data):
    counts = collections.Counter(data)
    total = len(data)
    return -sum((c / total) * math.log2(c / total) for c in counts.values())


def repeated_substrings(data, length):
    counts = collections.Counter(
        data[i:i + length] for i in range(len(data) - length + 1)
    )
    return sorted(
        ((c, sub.hex()) for sub, c in counts.items() if c > 1), reverse=True
    )


def main():
    global HITS
    header, r, s = oracle.decode_signature()
    puzzle = oracle.PUZZLE
    claimed = bytes.fromhex(puzzle["community_point_claim"])
    s9 = bytes.fromhex(puzzle["signature_s_significant_hex"])
    r_bytes = r.to_bytes(32, "big")
    s_bytes = s.to_bytes(32, "big")

    print("=== 1. Tiny-s probability (dead end: 'random signature') ===")
    leading_zeros = len(s_bytes) - len(s_bytes.lstrip(b"\x00"))
    print(f"header={header} s_leading_zero_bytes={leading_zeros} "
          f"s_bit_length={s.bit_length()} s_significant_bytes={len(s9)}")
    assert leading_zeros == 23
    assert s.bit_length() == 71
    # Uniform s in [0, n): P(top 23 bytes zero) ~= 2^-184.
    print(f"P(23 leading zero bytes) ~= 2^-184 = 10^{{-184 * math.log10(2):.2f}}")
    print(f"P(s in [2^70, 2^71), i.e. exactly 71-bit) ~= 2^-186 "
          f"= 10^{{-186 * math.log10(2):.2f}}")
    print(f"expected random signatures to see one: ~10^{184 * math.log10(2):.1f}")
    # Grinding a message/key until s is this small is a 184-bit preimage task.
    print(f"grinding work to force tiny s by trial: ~2^184 trials; "
          f"at 10^12 trials/s that is 10^{184 * math.log10(2) - 12:.1f} s")

    print()
    print("=== 2. Claimed community point audit ===")
    print(f"claimed_point_bytes={len(claimed)} prefix={claimed[0]:02x}")
    assert len(claimed) == 33 and claimed[0] in (2, 3)
    x = int.from_bytes(claimed[1:], "big")
    print(f"x_bit_length={x.bit_length()} x_below_p={x < P} "
          f"x_mod_n_equals_r={x % N == r}")
    assert x.bit_length() == 253
    on_curve = True
    claimed_point = None
    try:
        claimed_point = oracle.decompress(claimed)
    except AssertionError:
        on_curve = False
    print(f"on_curve={on_curve}")
    print(f"equals_target_pubkey={claimed == oracle.TARGET_PUBKEY}")
    counts = collections.Counter(claimed)
    print(f"distinct_bytes={len(counts)} of {len(claimed)} "
          f"(random 33 bytes expect ~{256 * (1 - (255 / 256) ** 33):.1f} distinct)")
    print(f"byte_entropy_bits_per_byte={shannon_entropy_bits_per_byte(claimed):.3f} "
          f"(uniform random -> ~8, finite-sample biased low)")
    nibbles = []
    for b in claimed:
        nibbles.extend((b >> 4, b & 15))
    ncounts = collections.Counter(nibbles)
    nent = -sum((c / len(nibbles)) * math.log2(c / len(nibbles))
                for c in ncounts.values())
    print(f"distinct_nibbles={len(ncounts)} of 16 nibble_entropy={nent:.3f} bits")
    print(f"most_common_bytes={[(hex(b), c) for b, c in counts.most_common(6)]}")
    for length in (2, 3):
        reps = repeated_substrings(claimed, length)
        print(f"repeated_{length}_byte_substrings={reps}")
    frag = bytes.fromhex("0d400f")
    frag_count = sum(
        1 for i in range(len(claimed) - 2) if claimed[i:i + 3] == frag
    )
    print(f"fragment_0d400f_occurrences={frag_count} "
          f"byte_0f_count={counts[0x0F]} byte_0d_count={counts[0x0D]} "
          f"byte_ff_count={counts[0xFF]}")
    assert frag_count == 3 and counts[0x0F] == 6 and counts[0x0D] == 5
    # A random 33-byte string containing a given 3-byte fragment 3+ times:
    lam = 31 / 256 ** 3
    print(f"P(given 3-byte fragment >=3 times in random 33B) ~= "
          f"{lam ** 3 / 6:.2e} (Poisson approx, fragment chosen post hoc)")
    # Transforms: does any simple inside-out transform yield valid UTF-8?
    transforms = {
        "identity": claimed,
        "reversed": claimed[::-1],
        "nibble_swapped": bytes(((b & 15) << 4) | (b >> 4) for b in claimed),
        "reversed_nibble_swapped": bytes(
            ((b & 15) << 4) | (b >> 4) for b in claimed[::-1]
        ),
        "xor_ff": bytes(b ^ 0xFF for b in claimed),
        "x_only": claimed[1:],
        "x_reversed": claimed[1:][::-1],
    }
    for name, blob in transforms.items():
        try:
            blob.decode("utf-8")
            valid = True
        except UnicodeDecodeError:
            valid = False
        printable = sum(1 for b in blob if 32 <= b < 127)
        print(f"transform {name}: valid_utf8={valid} "
              f"printable_ascii={printable}/{len(blob)}")
    # Algebraic relations (bounded muls). c*G == claimed would mean c is the
    # discrete log of the claimed point; x(c*G) mod n == r would mean c = k.
    relations = {}
    for label, scalar in (("s", s), ("r", r)):
        pt = mul_counted(scalar)
        relations[label] = (
            oracle.compress(pt) == claimed,
            oracle.compress(pt) == oracle.TARGET_PUBKEY,
            pt[0] % N == r,
        )
    print(f"relations scalar: (scalar*G==claimed, scalar*G==target, "
          f"x(scalar*G)%n==r) -> {relations}")

    print()
    print("=== 3. Kangaroo interval audit vs 4 ms ===")
    print("The point itself encodes no interval: x is 253-bit, full width.")
    print("Any interval is an imported assumption (author's prior 80-bit "
          "challenge / 9-byte s), not data in the point.")
    for bits in (71, 72, 80):
        steps = math.sqrt(math.pi / 2 * 2 ** bits)
        print(f"interval 2^{bits}: kangaroo steps ~2^{math.log2(steps):.1f} "
              f"({steps:.3e}); at 10^9 steps/s = {steps / 1e9:.3e} s; "
              f"at 10^7 steps/s = {steps / 1e7:.3e} s")
    for rate in (10 ** 6, 10 ** 8, 10 ** 9, 10 ** 10):
        steps_in_4ms = rate * 0.004
        width_bits = 2 * math.log2(steps_in_4ms) - math.log2(math.pi / 2)
        print(f"rate {rate:.0e} steps/s: 4 ms buys {steps_in_4ms:.1e} steps, "
              f"interval width searchable ~2^{width_bits:.1f}")
    for rate in (10 ** 6, 10 ** 9, 10 ** 12):
        print(f"hash rate {rate:.0e}/s: 4 ms buys {rate * 0.004:.1e} hashes "
              f"(~{math.log2(rate * 0.004):.1f}-bit preimage)")
    print("One modular inverse / a few scalar muls in a native lib: "
          "microseconds-to-sub-ms each; fits 4 ms easily. Image decode of "
          "2048x2048, OCR/transcription, and any >~50-bit search do not.")

    print()
    print("=== 4. Timeline / statement arithmetic ===")
    start = datetime.date(2026, 6, 5)
    for label, day in (
        ("funded+PGP hint", datetime.date(2026, 6, 21)),
        ("J recovered, no-Kangaroo", datetime.date(2026, 7, 29)),
        ("transcription, 97% recoloring", datetime.date(2026, 8, 22)),
        ("'easier than anticipated'", datetime.date(2026, 8, 28)),
        ("meta-clue", datetime.date(2026, 9, 5)),
        ("4 ms claim", datetime.date(2026, 9, 15)),
        ("'not worried difficulty extreme'", datetime.date(2026, 11, 18)),
    ):
        print(f"{label}: {(day - start).days} days after first post")
    print(f"97% of 256 emojis = {0.97 * 256:.2f} (~248 right, ~8 wrong)")
    # P(at least one of 9 selected is among 8 wrong), hypergeometric.
    p_clean = math.comb(248, 9) / math.comb(256, 9)
    print(f"P(>=1 of 9 s-selected emojis wrong | 8 of 256 wrong) "
          f"= {1 - p_clean:.3f}")

    print()
    print("=== 5. PNG chunk inventory (headers only, defensive) ===")
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
    png_path = os.path.join(root, "assets", "puzzle.png")
    with open(png_path, "rb") as fh:
        png = fh.read()
    print(f"png_bytes={len(png)} sha256_matches_json="
          f"{hashlib.sha256(png).hexdigest() == puzzle['image']['sha256']}")
    assert png[:8] == b"\x89PNG\r\n\x1a\n"
    chunks = []  # (type, data_offset, data_length)
    offset = 8
    while offset + 8 <= len(png) and len(chunks) < 100000:
        length = int.from_bytes(png[offset:offset + 4], "big")
        ctype = png[offset + 4:offset + 8]
        if length > len(png) or offset + 12 + length > len(png):
            print(f"chunk parse stop: implausible length at offset {offset}")
            break
        chunks.append((ctype, offset + 8, length))
        offset += 12 + length
        if ctype == b"IEND":
            break
    type_counts = collections.Counter(c[0].decode("latin1") for c in chunks)
    print(f"chunk_count={len(chunks)} chunk_types={dict(type_counts)}")
    print(f"parse_end_offset={offset} trailing_bytes={len(png) - offset}")
    for ctype, data_off, length in chunks:
        if ctype != b"IDAT":
            print(f"non-IDAT chunk {ctype.decode('latin1')} "
                  f"data_offset={data_off} length={length}")
    idat_total = sum(length for ctype, _, length in chunks if ctype == b"IDAT")
    print(f"idat_chunks={type_counts.get('IDAT', 0)} idat_total_bytes={idat_total}")
    if chunks and chunks[0][0] == b"IHDR" and chunks[0][2] >= 13:
        ihdr = png[chunks[0][1]:chunks[0][1] + 13]
        width, height = struct.unpack(">II", ihdr[:8])
        print(f"IHDR width={width} height={height} bit_depth={ihdr[8]} "
              f"color_type={ihdr[9]} compression={ihdr[10]} "
              f"filter={ihdr[11]} interlace={ihdr[12]}")

    print()
    print("=== 6. Bounded alternative-hypothesis candidates ===")
    print("Each unique candidate c is checked as d (c*G == target pubkey), "
          "as k (x(c*G) mod n == r; z-independent), and as discrete log of "
          "the claimed point (c*G == claimed). One mul per candidate.")
    candidates = {}

    def add(label, value):
        if isinstance(value, int) and 1 <= value < N and value not in candidates:
            candidates[value] = label

    def add_bytes(label, blob):
        if not blob:
            return
        add(label + ":big", int.from_bytes(blob, "big"))
        add(label + ":little", int.from_bytes(blob, "little"))
        if len(blob) > 32:
            add_bytes(label + ":first32", blob[:32])
            add_bytes(label + ":last32", blob[-32:])
        if len(blob) > 9:
            add(label + ":first9", int.from_bytes(blob[:9], "big"))
            add(label + ":last9", int.from_bytes(blob[-9:], "big"))

    raw_sig = base64.b64decode(puzzle["signature_b64_corrected"])
    sources = {
        "s9": s9,
        "s9_reversed": s9[::-1],
        "s32": s_bytes,
        "r32": r_bytes,
        "r32_reversed": r_bytes[::-1],
        "sig_raw65": raw_sig,
        "r_plus_s": r_bytes + s_bytes,
        "s_plus_r": s_bytes + r_bytes,
        "pubkey": oracle.TARGET_PUBKEY,
        "pubkey_x": oracle.TARGET_PUBKEY[1:],
        "hash160": bytes.fromhex(puzzle["hash160"]),
        "address_ascii": puzzle["address"].encode(),
        "sig_b64_ascii": puzzle["signature_b64_corrected"].encode(),
        "sig_b64_as_posted_ascii": puzzle["signature_b64_as_first_posted"].encode(),
        "meta_clue_ascii": puzzle["meta_clue"].encode(),
        "meta_clue_reversed": puzzle["meta_clue"].encode()[::-1],
        "pgp_armor_ascii": puzzle["pgp_message"].encode(),
        "signed_text_ascii": oracle.SIGNED_TEXT.encode(),
        "claimed_point": claimed,
        "claimed_x": claimed[1:],
        "author_ascii": puzzle["author"].encode(),
        "date_ascii": b"2026/06/05",
        "png_sha256": hashlib.sha256(png).digest(),
        "png_md5": hashlib.md5(png).digest(),
        "sig_b64_sha256": hashlib.sha256(
            puzzle["signature_b64_corrected"].encode()).digest(),
    }
    for label, blob in sources.items():
        add_bytes(label, blob)
    # s as data directly: repetitions, shifts, small multiples, algebra.
    add_bytes("s9_repeat4_trunc32", (s9 * 4)[:32])
    add_bytes("s9_rev_repeat4_trunc32", (s9[::-1] * 4)[:32])
    add_bytes("s9_repeat3", s9 * 3)
    for shift in (8, 16, 32, 64, 128, 184, 185):
        add(f"s_shift_{shift}", s << shift)
    for mult in range(2, 17):
        add(f"s_times_{mult}", s * mult)
    add("s_squared_mod_n", s * s % N)
    add("r_squared_mod_n", r * r % N)
    add("s_inverse_mod_n", pow(s, -1, N))
    add("r_inverse_mod_n", pow(r, -1, N))
    add("r_plus_s_int", (r + s) % N)
    add("r_minus_s_int", (r - s) % N)
    add("r_times_s_mod_n", r * s % N)
    add("r_div_s_mod_n", r * pow(s, -1, N) % N)
    add("s_div_r_mod_n", s * pow(r, -1, N) % N)
    add("neg_s_mod_n", N - s)
    add("neg_r_mod_n", N - r)
    # r / s byte windows.
    for i in range(len(r_bytes) - 8):
        add(f"r_window9_{i}", int.from_bytes(r_bytes[i:i + 9], "big"))
    for i in range(0, len(raw_sig) - 31, 4):
        add(f"sig_window32_{i}", int.from_bytes(raw_sig[i:i + 32], "big"))
    # s / r bytes as floats: value, scaled value, mantissa-ish integers.
    for label, blob in (("s9_head8", s9[:8]), ("s9_tail8", s9[1:9]),
                        ("r_head8", r_bytes[:8]), ("r_tail8", r_bytes[-8:])):
        for fmt in (">d", "<d"):
            val = struct.unpack(fmt, blob)[0]
            if math.isfinite(val) and val != 0:
                add(f"{label}_float{fmt}_int", int(abs(val)))
                add(f"{label}_float{fmt}_scaled1e6", int(abs(val) * 10 ** 6))
                add(f"{label}_float{fmt}_scaled1e12", int(abs(val) * 10 ** 12))
        for fmt in (">f", "<f"):
            val = struct.unpack(fmt, blob[:4])[0]
            if math.isfinite(val) and val != 0:
                add(f"{label}_float32{fmt}_int", int(abs(val)))
    # Small structured integers.
    for label, value in (
        ("prize_sats", 800000), ("emoji_count", 256), ("image_side", 2048),
        ("date_20260605", 20260605), ("date_20260621", 20260621),
        ("png_file_size", len(png)), ("header_39", header),
    ):
        add(label, value)
    # PNG structured-offset windows (bounded).
    offsets = [0, 8, 16, 24, 33, len(png) // 2,
               len(png) - 33, len(png) - 32, len(png) - 9]
    for off in offsets:
        for width in (9, 16, 32):
            if 0 <= off and off + width <= len(png):
                add_bytes(f"png_off{off}_w{width}", png[off:off + width])
    # Chunk-boundary windows: first 20 chunks + last chunk; text-chunk data.
    window_chunks = chunks[:20] + (chunks[-1:] if len(chunks) > 20 else [])
    for idx, (ctype, data_off, length) in enumerate(window_chunks):
        add_bytes(f"png_chunk{idx}_{ctype.decode('latin1')}_head",
                  png[data_off:data_off + min(length, 32)])
        if ctype in (b"tEXt", b"iTXt", b"zTXt"):
            add_bytes(f"png_text_chunk{idx}", png[data_off:data_off + length])
            print(f"text chunk {ctype.decode('latin1')} length={length} "
                  f"preview={png[data_off:data_off + 120]!r}")

    generated = len(candidates)
    print(f"unique_candidates={generated}")
    d_hits = k_hits = claimed_hits = 0
    for value in candidates:
        pt = mul_counted(value)
        if oracle.compress(pt) == oracle.TARGET_PUBKEY:
            d_hits += 1
        if pt[0] % N == r:
            k_hits += 1
        if oracle.compress(pt) == claimed:
            claimed_hits += 1
    HITS = d_hits + k_hits + claimed_hits
    print(f"candidates_checked={generated} d_hits={d_hits} k_hits={k_hits} "
          f"claimed_point_log_hits={claimed_hits}")
    print(f"total_mul_jac={MULS} (budget <1000)")
    assert MULS < 1000
    if HITS:
        print(f"HIT count={HITS}")
    else:
        print("hits=0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
