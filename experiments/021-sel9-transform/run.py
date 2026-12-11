#!/usr/bin/env python3
"""Seat 021 (Batch 03): sel9 transform family, completed.

Hypothesis (seats 003+020): the 9 significant s bytes are 1-based
positions into the in-out A,B draw order; all 9 are odd, so all 9
selected glyphs sit on arm A (positions 11, 41, 43, 91, 137, 161,
171, 177, 217). Read in ascending draw order, one low byte per
codepoint, they give the 32-byte body of the inside-out point H
(03 || body, proven byte-for-byte by seat 003). The exact body as k
is already refuted (seats 001/009/020) conditional on the 9 glyphs
being transcribed exactly, so if the sel9 family is the author's
path, k (or d) is a TRANSFORM of the 9 selected glyphs. Seat 020
ranked this family first and tested 46 exact forms; this seat
enumerates the transform space systematically:

  orders     ascending / descending draw order, s-byte order and its
             reverse, sort-by-key orders (length, base codepoint,
             chunk lex, codepoint sum, skin tone) and their chunk
             rotations, chunk permutations (dihedral rotations and
             reflections, all pairwise swaps, all single-chunk
             relocations, even/odd deinterleaves) of the ascending
             and s orders
  encodings  codepoint low byte, UTF-8, UTF-16BE/LE, codepoint
             16/24/32-bit BE/LE, minimal BE/LE, middle/high bytes,
             nibble-swap, bit-reversed and complemented low bytes,
             per-emoji codepoint reversal, BOM prefixes, hex and
             base64 ASCII of the body
  filters    full sequence, base only, skin stripped, ZWJ/VS16
             stripped, skin+ZWJ+VS16+gender stripped, base+skin
  reductions whole stream as BE/LE integer mod n, first/last 32
             bytes, tiling repeats to 32 bytes, zero/s padding,
             every byte rotation read to 32 bytes (canonical
             streams), 256-bit rotations of the body, shifts
  body ops   bytewise XOR/add/sub of tiled pads (s bytes, positions,
             chunk lengths, index ramps), all 256 XOR and add
             constants, matrix transposes, deinterleaves, sorted
             bytes, half/quarter folds, small scalar multiples,
             inverses and affine offsets of the body integer,
             XOR/add/sub of shifted s/position integers
  folds      XOR/sum/alternating folds to 32/16/8/4/2/1 bytes,
             polynomial rolling folds, per-glyph integer
             sum/product/XOR, position/s-byte/index/length-weighted
             sums, codepoint-weighted sums, decimal/hex string
             readings, tone and chunk-length sequences
  H-derived  Hx, Hy and their sums/differences/products/squares/
             inverses, x/y of small multiples of H and of H +/- G,
             H +/- Q, H +/- R, prefix-byte readings

Every generated candidate is reduced mod n, deduplicated globally
by scalar value, and checked once with oracle.mul_jac. That single
point serves both roles: k-hit iff point.x mod n == r (z-free), and
d-hit iff oracle.compress(point) == target pubkey, which is exactly
oracle.is_hit's predicate (is_hit itself, affine, is run as
confirmation only if a d-hit occurs, plus once on control scalar 1;
calling affine is_hit per candidate would blow the time budget for
zero extra information -- same pattern as seat 013).

Explicitly NOT covered: all 9! = 362880 chunk permutations (only
the structured subset above; the full set needs a native EC check,
not pure Python in 45 s), single-glyph substitution neighbourhoods
at the 9 positions (separate Batch 03 seat), and hash-of-stream
readings (author: "no hashing"; polynomial folds are included as
folds, not as a hash grind).

Laws: pure stdlib, deterministic, no network, no local execution
(CI only). A hit prints HIT and a count only -- never the scalar,
never a WIF, never a k-derived key.
"""
import base64
import csv
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "tools"))
import oracle  # noqa: E402

N = oracle.N
HEADER, R_REAL, S_REAL = oracle.decode_signature()
S_BYTES = S_REAL.to_bytes(9, "big")
CLAIMED_H = bytes.fromhex(oracle.PUZZLE["community_point_claim"])
TARGET = oracle.TARGET_PUBKEY
SKIN = set(range(0x1F3FB, 0x1F400))

# The 9 selected glyphs, seat 003 table (asserted against the CSV).
EXPECTED = {
    11: [0x261D, 0x1F3FF],
    41: [0x1F9D7, 0x1F3FF, 0x200D, 0x2640, 0xFE0F],
    43: [0x270A, 0x1F3FC],
    91: [0x1F3C3, 0x1F3FD],
    137: [0x1F9CE, 0x1F3FC, 0x200D, 0x2640, 0xFE0F, 0x200D, 0x27A1, 0xFE0F],
    161: [0x1F63A],
    171: [0x2639, 0xFE0F],
    177: [0x1F477, 0x1F3FF, 0x200D, 0x2640, 0xFE0F],
    217: [0x1F468, 0x1F3FE, 0x200D, 0x2708, 0xFE0F],
}


def load_selected():
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..",
                        "002-emoji-transcription", "transcription.csv")
    rows = {}
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.reader(f):
            if not row or row[0] == "index":
                continue
            rows[int(row[0])] = (row[1],
                                 [int(tok, 16) for tok in row[3].split()])
    assert len(rows) == 256, len(rows)
    for pos, cps in EXPECTED.items():
        arm, got = rows[pos]
        assert arm == "A" and pos % 2 == 1, (pos, arm)
        assert got == cps, (pos, got, cps)
    return rows


ROWS = load_selected()
POS_ASC = sorted(EXPECTED)                 # 11 41 43 91 137 161 171 177 217
POS_S = list(S_BYTES)                      # 91 137 11 41 43 161 171 217 177
assert POS_ASC == [11, 41, 43, 91, 137, 161, 171, 177, 217]
assert sorted(POS_S) == POS_ASC
GLYPH = {pos: EXPECTED[pos] for pos in POS_ASC}
BODY = bytes(cp & 0xFF for pos in POS_ASC for cp in GLYPH[pos])
assert len(BODY) == 32
assert CLAIMED_H == b"\x03" + BODY         # seat 003, byte-for-byte
LENGTHS = [len(GLYPH[pos]) for pos in POS_ASC]   # 2 5 2 2 8 1 2 5 5
TONES = []
for pos in POS_ASC:
    tone = 0
    for cp in GLYPH[pos]:
        if cp in SKIN:
            tone = cp - 0x1F3FA            # 1..5, 0 = none/default
    TONES.append(tone)

# ---------------------------------------------------------------- candidates
CANDIDATES = []          # (family, scalar mod n), generation order
GENERATED = {}           # family -> generated count


def emit(family, scalar):
    GENERATED[family] = GENERATED.get(family, 0) + 1
    CANDIDATES.append((family, scalar % N))


def emit_bytes(family, data):
    emit(family, int.from_bytes(data, "big"))
    emit(family, int.from_bytes(data, "little"))


def tile32(data):
    reps = (32 + len(data) - 1) // len(data)
    return (data * reps)[:32]


def emit_stream(family, data):
    """Whole-stream, window, tiling and padding reductions."""
    emit_bytes(family, data)
    if len(data) >= 32:
        emit_bytes(family, data[:32])
        emit_bytes(family, data[-32:])
    else:
        emit_bytes(family, tile32(data))
        emit_bytes(family, tile32(data[::-1]))
        emit(family, int.from_bytes(data + bytes(32 - len(data)), "big"))
        emit(family, int.from_bytes(tile32(S_BYTES)[:32 - len(data)] + data,
                                   "big"))


def emit_rotations(family, data, both_endian):
    for off in range(len(data)):
        rot = data[off:] + data[:off]
        window = rot[:32] if len(rot) >= 32 else tile32(rot)
        emit(family, int.from_bytes(window, "big"))
        if both_endian:
            emit(family, int.from_bytes(window, "little"))


# ------------------------------------------------------------------- filters
def f_full(cps):
    return list(cps)


def f_base(cps):
    return cps[:1]


def f_no_skin(cps):
    return [cp for cp in cps if cp not in SKIN]


def f_no_zwj_vs16(cps):
    return [cp for cp in cps if cp not in (0x200D, 0xFE0F)]


def f_stripped(cps):
    return [cp for cp in cps
            if cp not in SKIN and cp not in (0x200D, 0xFE0F, 0x2640, 0x2642)]


def f_base_skin(cps):
    return [cp for i, cp in enumerate(cps) if i == 0 or cp in SKIN]


FILTERS = [("full", f_full), ("base", f_base), ("no_skin", f_no_skin),
           ("no_zwj_vs16", f_no_zwj_vs16), ("stripped", f_stripped),
           ("base_skin", f_base_skin)]

# ----------------------------------------------------------------- encodings
def bitrev8(b):
    return int(format(b, "08b")[::-1], 2)


def enc_low(cps):
    return bytes(cp & 0xFF for cp in cps)


def enc_utf8(cps):
    return "".join(chr(cp) for cp in cps).encode("utf-8")


def enc_utf16be(cps):
    return "".join(chr(cp) for cp in cps).encode("utf-16-be")


def enc_utf16le(cps):
    return "".join(chr(cp) for cp in cps).encode("utf-16-le")


def enc_fixed(width, endian, mask):
    def encode(cps):
        return b"".join((cp & mask).to_bytes(width, endian) for cp in cps)
    return encode


def enc_minimal(endian):
    def encode(cps):
        out = b""
        for cp in cps:
            width = max(1, (cp.bit_length() + 7) // 8)
            out += cp.to_bytes(width, endian)
        return out
    return encode


def enc_byte(shift):
    def encode(cps):
        return bytes((cp >> shift) & 0xFF for cp in cps)
    return encode


def enc_nibswap(cps):
    return bytes(((cp & 0x0F) << 4) | ((cp >> 4) & 0x0F) for cp in cps)


def enc_bitrev(cps):
    return bytes(bitrev8(cp & 0xFF) for cp in cps)


def enc_xorff(cps):
    return bytes((cp & 0xFF) ^ 0xFF for cp in cps)


ENC_MAIN = [("low", enc_low), ("utf8", enc_utf8),
            ("utf16be", enc_utf16be), ("utf16le", enc_utf16le)]
ENC_EXTRA = [  # full filter only
    ("cp16be", enc_fixed(2, "big", 0xFFFF)),
    ("cp16le", enc_fixed(2, "little", 0xFFFF)),
    ("cp24be", enc_fixed(3, "big", 0xFFFFFF)),
    ("cp24le", enc_fixed(3, "little", 0xFFFFFF)),
    ("cp32be", enc_fixed(4, "big", 0xFFFFFFFF)),
    ("cp32le", enc_fixed(4, "little", 0xFFFFFFFF)),
    ("minbe", enc_minimal("big")),
    ("minle", enc_minimal("little")),
    ("byte1", enc_byte(8)),
    ("byte2", enc_byte(16)),
    ("nibswap", enc_nibswap),
    ("bitrev", enc_bitrev),
    ("xorff", enc_xorff),
]

ORDERS = [("asc", POS_ASC), ("desc", POS_ASC[::-1]),
          ("s_order", POS_S), ("s_rev", POS_S[::-1])]


def stream(order, filt, encode, rev_cp=False):
    out = b""
    for pos in order:
        cps = filt(GLYPH[pos])
        if rev_cp:
            cps = cps[::-1]
        out += encode(cps)
    return out


# ------------------------------------------------- family 1: stream readings
CANON = {}   # (order_name, enc_name) -> full-filter stream, for later reuse
for order_name, order in ORDERS:
    for filt_name, filt in FILTERS:
        for enc_name, encode in ENC_MAIN:
            data = stream(order, filt, encode)
            if filt_name == "full":
                CANON[(order_name, enc_name)] = data
            emit_stream("streams", data)
    for enc_name, encode in ENC_EXTRA:
        emit_stream("streams", stream(order, f_full, encode))
    for enc_name, encode in (("low", enc_low), ("utf8", enc_utf8)):
        emit_stream("streams", stream(order, f_full, encode, rev_cp=True))

# BOM prefixes and ASCII readings of the body.
for order_name in ("asc", "s_order"):
    emit_stream("streams", b"\xef\xbb\xbf" + CANON[(order_name, "utf8")])
    emit_stream("streams", b"\xfe\xff" + CANON[(order_name, "utf16be")])
    emit_stream("streams", b"\xff\xfe" + CANON[(order_name, "utf16le")])
emit_stream("streams", BODY.hex().encode("ascii"))
emit_stream("streams", BODY.hex().upper().encode("ascii"))
emit_stream("streams", base64.b64encode(BODY))

# ------------------------------------------- family 2: rotations to 32 bytes
for order_name, _order in ORDERS:
    emit_rotations("rotations", CANON[(order_name, "low")], True)
for order_name in ("asc", "s_order"):
    for enc_name in ("utf8", "utf16be", "utf16le"):
        emit_rotations("rotations", CANON[(order_name, enc_name)], False)
emit_rotations("rotations", stream(POS_ASC, f_base, enc_low), True)
emit_rotations("rotations", stream(POS_S, f_base, enc_low), True)
emit_rotations("rotations", S_BYTES, True)
emit_rotations("rotations", bytes(POS_ASC), True)

# 256-bit rotations and shifts of the body integers (asc and s order).
for data in (BODY, CANON[("s_order", "low")], BODY[::-1]):
    value = int.from_bytes(data, "big")
    for k in range(1, 256):
        emit("rotations", ((value << k) | (value >> (256 - k)))
             & ((1 << 256) - 1))
    for k in list(range(1, 33)) + [64, 96, 128, 192]:
        emit("rotations", value << k)
        emit("rotations", value >> k)

# --------------------------------------------- family 3: chunk permutations
def chunk_bytes(order, rev_chunk):
    chunks = []
    for pos in order:
        chunk = enc_low(GLYPH[pos])
        chunks.append(chunk[::-1] if rev_chunk else chunk)
    return chunks


def perm_set():
    """Structured permutations of 9 chunk indices (not all 9!)."""
    base = list(range(9))
    perms = {tuple(base), tuple(base[::-1]),
             tuple(base[::2] + base[1::2]), tuple(base[1::2] + base[::2])}
    for k in range(9):                       # dihedral: rotations ...
        perms.add(tuple(base[k:] + base[:k]))
        refl = base[::-1]                    # ... and reflections
        perms.add(tuple(refl[k:] + refl[:k]))
    for i in range(9):                       # all pairwise swaps
        for j in range(i + 1, 9):
            swapped = base[:]
            swapped[i], swapped[j] = swapped[j], swapped[i]
            perms.add(tuple(swapped))
    for i in range(9):                       # all single relocations
        rest = base[:i] + base[i + 1:]
        for j in range(9):
            perms.add(tuple(rest[:j] + [i] + rest[j:]))
    return sorted(perms)


PERMS = perm_set()
for order_name in ("asc", "s_order"):
    order = dict(ORDERS)[order_name]
    for rev_chunk in (False, True):
        chunks = chunk_bytes(order, rev_chunk)
        for perm in PERMS:
            emit_bytes("chunk_perms", b"".join(chunks[i] for i in perm))

# Sort-by-key chunk orders and their rotations (low bytes, both endian).
SORT_KEYS = [
    ("length", lambda pos: len(GLYPH[pos])),
    ("base_cp", lambda pos: GLYPH[pos][0]),
    ("chunk_lex", lambda pos: enc_low(GLYPH[pos])),
    ("cp_sum", lambda pos: sum(GLYPH[pos])),
    ("tone", lambda pos: TONES[POS_ASC.index(pos)]),
]
for _key_name, key in SORT_KEYS:
    for reverse in (False, True):
        order = sorted(POS_ASC, key=key, reverse=reverse)
        chunks = chunk_bytes(order, False)
        for k in range(9):
            rotated = chunks[k:] + chunks[:k]
            emit_bytes("chunk_perms", b"".join(rotated))
            emit_bytes("chunk_perms", b"".join(rotated[::-1]))

# ------------------------------------------------ family 4: body bytewise ops
BODIES = [CANON[(name, "low")] for name, _o in ORDERS]
PADS = [tile32(S_BYTES), tile32(S_BYTES[::-1]), tile32(bytes(POS_ASC)),
        tile32(bytes(POS_S)), tile32(bytes(LENGTHS)), bytes(range(32)),
        bytes(range(31, -1, -1)), tile32(bytes(TONES))]
for body in BODIES:
    for pad in PADS:
        emit_bytes("body_ops", bytes(a ^ b for a, b in zip(body, pad)))
        emit_bytes("body_ops", bytes((a + b) & 0xFF
                                     for a, b in zip(body, pad)))
        emit_bytes("body_ops", bytes((a - b) & 0xFF
                                     for a, b in zip(body, pad)))
    emit_bytes("body_ops", body[::-1])
    emit_bytes("body_ops", bytes(sorted(body)))
    emit_bytes("body_ops", bytes(sorted(body, reverse=True)))
    emit_bytes("body_ops", body[::2] + body[1::2])          # deinterleave
    emit_bytes("body_ops", body[1::2] + body[::2])
    half = 16
    inter = bytes(body[i // 2] if i % 2 == 0 else body[half + i // 2]
                  for i in range(32))
    emit_bytes("body_ops", inter)                           # interleave
    for rows, cols in ((4, 8), (8, 4), (2, 16), (16, 2)):  # transposes
        emit_bytes("body_ops", bytes(body[r * cols + c]
                                     for c in range(cols)
                                     for r in range(rows)))
    for width in (16, 8, 4):                               # half folds
        folded_xor = bytearray(width)
        folded_add = bytearray(width)
        for i, b in enumerate(body):
            folded_xor[i % width] ^= b
            folded_add[i % width] = (folded_add[i % width] + b) & 0xFF
        emit_bytes("body_ops", tile32(bytes(folded_xor)))
        emit_bytes("body_ops", tile32(bytes(folded_add)))

# All 256 XOR / add constants on the ascending body (sub = add of 256-c).
for c in range(256):
    emit("body_ops", int.from_bytes(bytes(b ^ c for b in BODY), "big"))
    emit("body_ops", int.from_bytes(bytes((b + c) & 0xFF for b in BODY),
                                    "big"))

# Scalar arithmetic on the body integer.
BODY_INT = int.from_bytes(BODY, "big")
S_INT = int.from_bytes(S_BYTES, "big")
POS_INT = int.from_bytes(bytes(POS_ASC), "big")
for other in (S_INT, POS_INT, R_REAL, int.from_bytes(TARGET[1:], "big")):
    emit("body_ops", BODY_INT + other)
    emit("body_ops", BODY_INT - other)
    emit("body_ops", other - BODY_INT)
    emit("body_ops", BODY_INT ^ other)
for shift in range(0, 185, 8):
    emit("body_ops", BODY_INT ^ (S_INT << shift))
    emit("body_ops", BODY_INT + (S_INT << shift))
    emit("body_ops", BODY_INT - (S_INT << shift))
    emit("body_ops", BODY_INT ^ (POS_INT << shift))
for a in range(2, 33):
    emit("body_ops", a * BODY_INT)
    emit("body_ops", pow(a, -1, N) * BODY_INT % N)
    for b in (1, -1, S_INT, -S_INT):
        emit("body_ops", a * BODY_INT + b)
emit("body_ops", pow(BODY_INT, -1, N))
emit("body_ops", BODY_INT * BODY_INT)
emit("body_ops", N - BODY_INT)

# ------------------------------------------------------ family 5: folds etc.
def fold_to(data, width, mode):
    out = bytearray(width)
    for i, b in enumerate(data):
        if mode == "xor":
            out[i % width] ^= b
        elif mode == "sum":
            out[i % width] = (out[i % width] + b) & 0xFF
        else:  # alternating add/sub
            sign = 1 if (i // width) % 2 == 0 else -1
            out[i % width] = (out[i % width] + sign * b) & 0xFF
    return bytes(out)


for order_name in ("asc", "s_order"):
    for enc_name in ("low", "utf8", "utf16be", "utf16le"):
        data = CANON[(order_name, enc_name)]
        for width in (32, 16, 8, 4, 2, 1):
            for mode in ("xor", "sum", "alt"):
                folded = fold_to(data, width, mode)
                emit_bytes("folds", tile32(folded))
                emit("folds", int.from_bytes(folded, "big"))
        for base in (2, 31, 37, 131, 257):   # polynomial rolling folds
            acc = 0
            for b in data:
                acc = (acc * base + b) % N
            emit("folds", acc)
            acc = 0
            for b in data[::-1]:
                acc = (acc * base + b) % N
            emit("folds", acc)


def glyph_values(order):
    """Per-glyph integer readings, several ways."""
    readings = {"chunk_be": [], "chunk_le": [], "cp_sum": [],
                "base_cp": [], "low_sum": [], "utf8_int": []}
    for pos in order:
        cps = GLYPH[pos]
        chunk = enc_low(cps)
        readings["chunk_be"].append(int.from_bytes(chunk, "big"))
        readings["chunk_le"].append(int.from_bytes(chunk, "little"))
        readings["cp_sum"].append(sum(cps))
        readings["base_cp"].append(cps[0])
        readings["low_sum"].append(sum(cp & 0xFF for cp in cps))
        readings["utf8_int"].append(int.from_bytes(enc_utf8(cps), "big"))
    return readings


for order_name, order in (("asc", POS_ASC), ("s_order", POS_S)):
    weights = {
        "one": [1] * 9,
        "index": list(range(1, 10)),
        "index0": list(range(9)),
        "position": list(order),
        "s_byte": list(S_BYTES) if order_name == "s_order"
                  else [S_BYTES[POS_S.index(pos)] for pos in order],
        "length": [len(GLYPH[pos]) for pos in order],
        "pow256": [pow(256, i, N) for i in range(9)],
        "pow256_rev": [pow(256, 8 - i, N) for i in range(9)],
    }
    for _reading, values in glyph_values(order).items():
        for _wname, w in weights.items():
            emit("weighted", sum(v * wi for v, wi in zip(values, w)))
        product = 1
        xored = 0
        for v in values:
            product = product * v % N
            xored ^= v
        emit("weighted", product)
        emit("weighted", xored)
        emit("weighted", sum(values))
    # Fixed-width padded chunk concatenation (8 bytes = longest chunk).
    for pad_side in ("left", "right"):
        blob = b""
        for pos in order:
            chunk = enc_low(GLYPH[pos])
            pad = bytes(8 - len(chunk))
            blob += pad + chunk if pad_side == "left" else chunk + pad
        emit_stream("weighted", blob)
    # Codepoint-level weighted sums.
    flat = [(pos, cp) for pos in order for cp in GLYPH[pos]]
    emit("weighted", sum(cp for _pos, cp in flat))
    emit("weighted", sum(cp * (i + 1) for i, (_pos, cp) in enumerate(flat)))
    emit("weighted", sum(cp * pos for pos, cp in flat))
    emit("weighted", sum((cp & 0xFF) * pos for pos, cp in flat))
    emit("weighted", sum(cp * S_BYTES[POS_S.index(pos)] for pos, cp in flat))

# Decimal / hex string readings.
for order in (POS_ASC, POS_S):
    cps = [cp for pos in order for cp in GLYPH[pos]]
    for text, base in (("".join(str(cp) for cp in cps), 10),
                       ("".join(format(cp, "x") for cp in cps), 16),
                       ("".join(format(cp, "04x") for cp in cps), 16),
                       ("".join(str(pos) for pos in order), 10),
                       ("".join(str(b) for b in S_BYTES), 10),
                       ("".join(str(t) for t in TONES), 10),
                       ("".join(str(x) for x in LENGTHS), 10)):
        emit("weighted", int(text, base))
        emit_stream("weighted", text.encode("ascii"))

# Tone / length / position / s sequences as byte streams.
for seq in (TONES, LENGTHS, POS_ASC, POS_S, list(S_BYTES),
            [t + 0x30 for t in TONES], [x + 0x30 for x in LENGTHS]):
    emit_stream("weighted", bytes(seq))
    emit_rotations("weighted", bytes(seq), True)

# --------------------------------------------------- family 6: H-derived
H_POINT = oracle.decompress(CLAIMED_H)
H_ALT = oracle.decompress(b"\x02" + BODY)
Q_POINT = oracle.decompress(TARGET)
R_POINT = oracle.decompress(bytes([0x02 | ((HEADER - 39) & 1)])
                            + R_REAL.to_bytes(32, "big"))
HX, HY = H_POINT
for value in (HX, HY, N - HX, N - HY, HX + HY, HX - HY, HY - HX,
              HX * HY, HX * HX, HY * HY, pow(HX, -1, N), pow(HY, -1, N),
              HX + S_INT, HX - S_INT, HX ^ S_INT, HY + S_INT, HY - S_INT,
              HY ^ S_INT, HX + 1, HX - 1, HY + 1, HY - 1,
              int.from_bytes(CLAIMED_H, "big"),
              int.from_bytes(b"\x02" + BODY, "big"),
              int.from_bytes(BODY + b"\x03", "big"),
              int.from_bytes(BODY + b"\x02", "big")):
    emit("h_derived", value)
for mult in sorted(set(list(range(1, 33)) + POS_ASC + list(S_BYTES)
                       + [S_INT % N, R_REAL])):
    for point in (H_POINT, H_ALT):
        got = oracle.mul_jac(mult, point)
        if got is not None:
            emit("h_derived", got[0])
            emit("h_derived", got[1])
            emit("h_derived", N - got[0])
for other in (oracle.G, Q_POINT, R_POINT):
    for sign in (1, -1):
        shifted = (other[0], other[1] if sign == 1 else oracle.P - other[1])
        got = oracle.add(H_POINT, shifted)
        if got is not None:
            emit("h_derived", got[0])
            emit("h_derived", got[1])

# ------------------------------------------------------------------- checking
def main():
    print("seat 021 sel9-transform: positions", POS_ASC)
    print("s_order", POS_S, "lengths", LENGTHS, "tones", TONES)
    print("body reproduced from CSV, H on-curve, arm A asserted")

    # Control: scalar 1 is neither k nor d, and is_hit agrees.
    control = oracle.mul_jac(1)
    assert control[0] % N != R_REAL
    assert oracle.compress(control) != TARGET
    assert oracle.is_hit(1) is False
    print("control scalar=1: k-hit False d-hit False is_hit agrees")

    seen = set()
    unique = []          # (family, scalar) first occurrence
    per_family_unique = {}
    for family, scalar in CANDIDATES:
        if scalar == 0 or scalar in seen:
            continue
        seen.add(scalar)
        unique.append((family, scalar))
        per_family_unique[family] = per_family_unique.get(family, 0) + 1

    total_generated = sum(GENERATED.values())
    for family in sorted(GENERATED):
        print("family", family, "generated", GENERATED[family],
              "unique_first_seen", per_family_unique.get(family, 0))
    print("generated", total_generated, "unique", len(unique),
          "duplicates_or_zero", total_generated - len(unique))
    assert len(unique) < 20000, len(unique)   # pure-Python CI budget guard

    hits_k = 0
    hits_d = 0
    for _family, scalar in unique:
        point = oracle.mul_jac(scalar)
        if point is None:
            continue
        if point[0] % N == R_REAL:
            hits_k += 1
            print("HIT", hits_k + hits_d)
        if oracle.compress(point) == TARGET:
            assert oracle.is_hit(scalar)      # affine confirmation
            hits_d += 1
            print("HIT", hits_k + hits_d)
    print("attempts_unique_checked", len(unique),
          "roles_per_candidate 2 (k r-match, d oracle predicate)")
    print("hits_k", hits_k, "hits_d", hits_d, "hits", hits_k + hits_d)
    return 0


if __name__ == "__main__":
    sys.exit(main())
