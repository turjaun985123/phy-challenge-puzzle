#!/usr/bin/env python3
"""Seat 099 (Batch 10): three-artifact combination stream.

Seat 090 audited twelve referents for the author line "The third
one helps as well." (2026-09-15, msg67146555) and classified the
third-artifact reading (text / signature / image) NO_MECHANISM,
naming this seat as its only falsifiable form: combine all three
artifacts as equal streams. That is the hypothesis executed here:
the scalar k (or d) is a bytewise / interleaved / selected /
chunk-concatenated combination of three artifact streams at once,
not a read of any one artifact and not a two-artifact pad.

Artifact streams:
  TEXT   oracle.SIGNED_TEXT as UTF-8 bytes, tiled.
  EMOJI  first-codepoint low byte per transcription row, draw
         order (256 bytes; arm-A and arm-B subsequences 128).
  SIG    raw 65 signature bytes (header + r + s), plus r alone,
         s alone (32 bytes each), tiled.
  PGP    decoded armor packet bytes from data/puzzle.json and
         the proven plaintext 2e0a (seat 007), tiled.
  H      the proven inside-out point body (32 bytes), tiled;
         H is itself an image+signature product, so TEXT+EMOJI+H
         is still a three-way combination.

Families (every 32-byte window read big- and little-endian;
256-byte streams give 225 windows, 128-byte streams 97):
  triple_sig        TEXT, EMOJI, SIG combined by XOR, add, and
                    the three subtract rotations a-b-c, b-c-a,
                    c-a-b (5 streams).
  triple_pgp        TEXT, EMOJI, PGP packet by XOR and add.
  triple_plain      TEXT, EMOJI, PGP plaintext 2e0a tiled, XOR/add.
  triple_h          TEXT, EMOJI, H body by XOR and add.
  triple_r          TEXT, EMOJI, r bytes by XOR and add.
  triple_s          TEXT, EMOJI, s bytes by XOR and add.
  triple_arm        TEXT, arm-A EMOJI, SIG and TEXT, arm-B
                    EMOJI, SIG, each by XOR and add (128 long).
  interleave_sig    round-robin TEXT/EMOJI/SIG bytes (768 long).
  interleave_pgp    round-robin TEXT/EMOJI/PGP bytes (768 long).
  select_emoji      selector byte (SIG, PGP packet or H, tiled)
                    indexes EMOJI; the picked byte is combined
                    with the TEXT byte at the same offset by XOR
                    and by add. The selector is the third
                    artifact: it chooses, the other two supply
                    values.
  select_text       SIG byte modulo len(TEXT) indexes TEXT; the
                    picked byte combined with EMOJI by XOR/add.
  select_sig        EMOJI byte modulo 65 indexes SIG; the picked
                    byte combined with TEXT by XOR/add.
  chunk_concat      32-byte body = 11+11+10 byte chunks of the
                    three tiled streams at a common sliding
                    offset, three rotations of which artifact
                    contributes the 10-byte chunk.

Plus a bounded z lane: 16 combined text+emoji strings (signed
text concatenated with all-glyph, first-codepoint, sel9, arm-A,
arm-B and name strings, both orders where named, plus the PGP
plaintext inserted before the sel9 glyphs), each checked by
public-key recovery against the target. This is not a layout
census: every string carries emoji material, which no prior z
seat (006/011/012/025/041/067/072/088) concatenated.

Distinct from the dead list: seat 033 crossed a second-channel
scalar pool with k candidates (pair algebra, no three-stream
byte combination); seat 040 tiled single-artifact pads over
four fixed bases (two streams, one fixed); seat 054 used
r/hash160 bytes as selectors/pads over emoji bases without the
text stream; seat 058 used PGP packet bytes as selectors/pads
over H/sel9/arm bases, again without text as an equal stream.
No seat combined text + image + signature/PGP as three equal
streams, and none used one artifact to select from a second
while combining with a third.

Every unique scalar candidate: one mul_jac, checked as k
(x mod n == r, z-free) and as d (compress == target pubkey).
A hit prints HIT + family only, never the scalar, never a WIF.
Deterministic, pure stdlib, exit 0 on a clean negative. No
local execution was performed (CI-only law); generated counts
are exact by construction and asserted, unique counts and hits
are printed by CI. Stream lengths that are not fixed by the
artifacts (text bytes, PGP packet bytes) are printed, never
asserted to a guessed value.
"""
import base64
import csv
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
sys.path.insert(0, os.path.join(ROOT, "tools"))
import oracle  # noqa: E402

P, N = oracle.P, oracle.N
HEADER, R_REAL, S_REAL = oracle.decode_signature()
S_BYTES = list(S_REAL.to_bytes(9, "big"))
SEL = sorted(S_BYTES)
H_BODY = bytes.fromhex(
    "1dffd7ff0d400f0afcc3fdcefc0d400"
    "f0da10f3a390f77ff0d400f68fe0d080f")


def load_rows():
    path = os.path.join(ROOT, "experiments",
                        "002-emoji-transcription", "transcription.csv")
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            cps = [int(tok, 16) for tok in row["codepoints_hex"].split()]
            rows.append((int(row["index"]), row["arm"].strip(), cps,
                         row["name"]))
    rows.sort(key=lambda r: r[0])
    assert len(rows) == 256
    assert [r[0] for r in rows] == list(range(1, 257))
    return rows


ROWS = load_rows()
BY_POS = dict((r[0], r) for r in ROWS)
ARM_A = [r for r in ROWS if r[1] == "A"]
ARM_B = [r for r in ROWS if r[1] == "B"]


def first_low(rows):
    return bytes(r[2][0] & 0xFF for r in rows)


def all_low(rows):
    return bytes(cp & 0xFF for r in rows for cp in r[2])


def on_curve_body(body):
    if len(body) != 32:
        return False
    x = int.from_bytes(body, "big")
    if x >= P:
        return False
    y2 = (pow(x, 3, P) + 7) % P
    y = pow(y2, (P + 1) // 4, P)
    return (y * y) % P == y2


def pgp_packet():
    with open(os.path.join(ROOT, "data", "puzzle.json"),
              encoding="utf-8") as f:
        puzzle = json.load(f)
    lines = puzzle["pgp_message"].splitlines()
    armor = []
    for line in lines:
        stripped = line.strip()
        if not stripped or stripped.startswith("-"):
            continue
        if stripped.startswith("="):
            continue
        armor.append(stripped)
    joined = "".join(armor)
    assert len(joined) % 4 == 0, "armor length not multiple of 4"
    packet = base64.b64decode(joined, validate=True)
    assert base64.b64encode(packet).decode("ascii") == joined, \
        "armor not canonical base64"
    return packet


TEXT = oracle.SIGNED_TEXT.encode("utf-8")
EMOJI = first_low(ROWS)
EMOJI_A = first_low(ARM_A)
EMOJI_B = first_low(ARM_B)
SIG = bytes([HEADER]) + R_REAL.to_bytes(32, "big") \
    + S_REAL.to_bytes(32, "big")
R_BYTES = R_REAL.to_bytes(32, "big")
S_FULL = S_REAL.to_bytes(32, "big")
PGP = pgp_packet()
PLAIN = bytes.fromhex("2e0a")


def anchors():
    assert HEADER == 39
    assert all(b % 2 == 1 for b in S_BYTES), "s bytes all odd"
    assert len(set(S_BYTES)) == 9
    assert SEL == [11, 41, 43, 91, 137, 161, 171, 177, 217]
    assert all_low([BY_POS[p] for p in SEL]) == H_BODY
    assert on_curve_body(H_BODY), "H on curve"
    assert oracle.compress(oracle.mul_jac(1)) == bytes.fromhex(
        "0279be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798")
    assert len(ARM_A) == 128 and len(ARM_B) == 128
    assert all(BY_POS[p][1] == "A" for p in SEL), "sel9 all arm A"
    assert len(EMOJI) == 256 and len(EMOJI_A) == 128
    assert len(EMOJI_B) == 128
    assert len(SIG) == 65 and len(R_BYTES) == 32
    assert len(S_FULL) == 32 and len(H_BODY) == 32
    assert len(PLAIN) == 2
    # Controls from transcription rows 1-2, read directly from
    # the CSV: row 1 first codepoint U+1F443, row 2 U+1F468.
    assert EMOJI[0] == 0x43
    assert EMOJI[1] == 0x68
    # Synthetic arithmetic controls for the combination ops.
    assert combine3(b"\x0f", b"\xf0", b"\x3c", "xor") == b"\xc3"
    assert combine3(b"\x0f", b"\xf0", b"\x3c", "add") == b"\x3b"
    assert combine3(b"\x0f", b"\xf0", b"\x3c", "sub0") == b"\xe3"
    assert combine3(b"\x0f", b"\xf0", b"\x3c", "sub1") == b"\xa5"
    assert combine3(b"\x0f", b"\xf0", b"\x3c", "sub2") == b"\x3d"
    print("anchor_ok=True sel=%s text_len=%d pgp_packet_len=%d "
          "emoji_len=%d sig_len=%d"
          % (",".join(str(p) for p in SEL), len(TEXT), len(PGP),
             len(EMOJI), len(SIG)))


def tile(stream, length):
    assert stream
    reps = length // len(stream) + 1
    return (stream * reps)[:length]


def combine3(a, b, c, op):
    assert len(a) == len(b) == len(c)
    if op == "xor":
        return bytes(x ^ y ^ z for x, y, z in zip(a, b, c))
    if op == "add":
        return bytes((x + y + z) % 256 for x, y, z in zip(a, b, c))
    if op == "sub0":
        return bytes((x - y - z) % 256 for x, y, z in zip(a, b, c))
    if op == "sub1":
        return bytes((y - z - x) % 256 for x, y, z in zip(a, b, c))
    if op == "sub2":
        return bytes((z - x - y) % 256 for x, y, z in zip(a, b, c))
    raise ValueError(op)


STATS = {}
SEEN = set()
HITS = 0
MULS = 0


def check(family, value):
    global HITS, MULS
    gen, uniq, hits = STATS.get(family, (0, 0, 0))
    gen += 1
    value %= N
    if value == 0 or value in SEEN:
        STATS[family] = (gen, uniq, hits)
        return
    SEEN.add(value)
    uniq += 1
    MULS += 1
    point = oracle.mul_jac(value)
    is_k = (point[0] % N) == R_REAL
    is_d = oracle.compress(point) == oracle.TARGET_PUBKEY
    if is_k or is_d:
        hits += 1
        HITS += 1
        print("HIT family=%s k_role=%s d_role=%s"
              % (family, is_k, is_d))
    STATS[family] = (gen, uniq, hits)


def windows(family, stream):
    assert len(stream) >= 32
    for start in range(len(stream) - 31):
        body = stream[start:start + 32]
        assert len(body) == 32
        check(family, int.from_bytes(body, "big"))
        check(family, int.from_bytes(body, "little"))


def triple_family(family, third, ops, emoji):
    length = len(emoji)
    a = tile(TEXT, length)
    c = tile(third, length)
    for op in ops:
        windows(family, combine3(a, emoji, c, op))


def family_bytewise():
    triple_family("triple_sig", SIG,
                  ("xor", "add", "sub0", "sub1", "sub2"), EMOJI)
    triple_family("triple_pgp", PGP, ("xor", "add"), EMOJI)
    triple_family("triple_plain", PLAIN, ("xor", "add"), EMOJI)
    triple_family("triple_h", H_BODY, ("xor", "add"), EMOJI)
    triple_family("triple_r", R_BYTES, ("xor", "add"), EMOJI)
    triple_family("triple_s", S_FULL, ("xor", "add"), EMOJI)
    triple_family("triple_arm", SIG, ("xor", "add"), EMOJI_A)
    triple_family("triple_arm", SIG, ("xor", "add"), EMOJI_B)


def interleave3(a, b, c):
    assert len(a) == len(b) == len(c)
    out = bytearray()
    for x, y, z in zip(a, b, c):
        out.append(x)
        out.append(y)
        out.append(z)
    return bytes(out)


def family_interleave():
    a = tile(TEXT, 256)
    windows("interleave_sig", interleave3(a, EMOJI, tile(SIG, 256)))
    windows("interleave_pgp", interleave3(a, EMOJI, tile(PGP, 256)))


def family_select():
    a = tile(TEXT, 256)
    for selector in (SIG, PGP, H_BODY):
        sel = tile(selector, 256)
        picked = bytes(EMOJI[pos] for pos in sel)
        windows("select_emoji",
                bytes(x ^ y for x, y in zip(picked, a)))
        windows("select_emoji",
                bytes((x + y) % 256 for x, y in zip(picked, a)))
    sel = tile(SIG, 256)
    picked_text = bytes(TEXT[pos % len(TEXT)] for pos in sel)
    windows("select_text",
            bytes(x ^ y for x, y in zip(picked_text, EMOJI)))
    windows("select_text",
            bytes((x + y) % 256 for x, y in zip(picked_text, EMOJI)))
    picked_sig = bytes(SIG[pos % len(SIG)] for pos in EMOJI)
    windows("select_sig",
            bytes(x ^ y for x, y in zip(picked_sig, a)))
    windows("select_sig",
            bytes((x + y) % 256 for x, y in zip(picked_sig, a)))


def family_chunk_concat():
    streams = (tile(TEXT, 267), tile(EMOJI, 267), tile(SIG, 267))
    for short in range(3):
        sizes = [11, 11, 11]
        sizes[short] = 10
        assert sum(sizes) == 32
        for start in range(225):
            body = b"".join(
                streams[i][start:start + sizes[i]] for i in range(3))
            assert len(body) == 32
            check("chunk_concat", int.from_bytes(body, "big"))
            check("chunk_concat", int.from_bytes(body, "little"))


def glyphs(rows):
    return "".join(chr(cp) for r in rows for cp in r[2])


def first_glyphs(rows):
    return "".join(chr(r[2][0]) for r in rows)


def family_z_combined():
    text = oracle.SIGNED_TEXT
    all_glyph = glyphs(ROWS)
    first_all = first_glyphs(ROWS)
    sel9_glyph = glyphs([BY_POS[p] for p in SEL])
    arm_a_first = first_glyphs(ARM_A)
    arm_b_first = first_glyphs(ARM_B)
    names = ",".join(r[3] for r in ROWS)
    variants = [
        text + all_glyph,
        all_glyph + text,
        text + "\n" + all_glyph,
        text + first_all,
        first_all + text,
        text + sel9_glyph,
        sel9_glyph + text,
        text + ".\n" + sel9_glyph,
        text + arm_a_first,
        text + arm_b_first,
        arm_a_first + text,
        text + " " + first_all,
        text + names,
        names + text,
        text + "\n" + first_all,
        first_all + "\n" + text,
    ]
    assert len(variants) == 16
    seen = set()
    uniq = 0
    hits = 0
    for variant in variants:
        if variant in seen:
            continue
        seen.add(variant)
        uniq += 1
        if oracle.recover_pubkey(variant) == oracle.TARGET_PUBKEY:
            hits += 1
            print("HIT family=z_combined")
    print("family=z_combined generated=%d unique=%d hits=%d"
          % (len(variants), uniq, hits))
    return hits


EXPECTED = {
    "triple_sig": 2250,
    "triple_pgp": 900,
    "triple_plain": 900,
    "triple_h": 900,
    "triple_r": 900,
    "triple_s": 900,
    "triple_arm": 776,
    "interleave_sig": 1474,
    "interleave_pgp": 1474,
    "select_emoji": 2700,
    "select_text": 900,
    "select_sig": 900,
    "chunk_concat": 1350,
}


def main():
    started = time.time()
    anchors()
    family_bytewise()
    family_interleave()
    family_select()
    family_chunk_concat()
    z_hits = family_z_combined()
    total_gen = 0
    total_uniq = 0
    for family in sorted(STATS):
        gen, uniq, hits = STATS[family]
        total_gen += gen
        total_uniq += uniq
        print("family=%s generated=%d unique=%d hits=%d"
              % (family, gen, uniq, hits))
    # Exact generated counts by construction: 256-byte streams
    # give 225 windows x 2 byte orders = 450 per stream; 128-byte
    # arm streams 97 x 2 = 194; 768-byte interleaves 737 x 2 =
    # 1,474; chunk_concat 3 rotations x 225 offsets x 2 = 1,350.
    for family, expected in EXPECTED.items():
        assert STATS[family][0] == expected, family
    assert set(STATS) == set(EXPECTED)
    assert total_gen == 16324
    assert MULS == total_uniq
    assert MULS <= total_gen
    print("total_generated=%d total_unique=%d oracle_muls=%d "
          "hits=%d z_hits=%d elapsed=%.2fs"
          % (total_gen, total_uniq, MULS, HITS, z_hits,
             time.time() - started))
    if HITS or z_hits:
        print("HIT")
    else:
        print("hits=0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
