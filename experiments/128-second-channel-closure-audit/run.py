#!/usr/bin/env python3
"""Seat 128 second-channel inventory closure audit (Batch 13).

HEAD 619409e: key hits 0, exact signed text / z recovered by seat 116,
so P6 second-channel-z necessity is dead and c is retired as a lead
(standard k/d/c oracle role only). This seat audits the remaining
second channels -- PNG container, PNG pixels/grey, PGP packet, coin,
r/hash160/pubkey-x, headline, date, cracking face -- against the
ANALYSIS.md dead list. The closure certificate table below asserts
its seat-reference needles verbatim in ANALYSIS.md text; audit
completeness is therefore conditional on dead-list accuracy, and on
the single community transcription where a family reads rows.

Residual forms genuinely unspent per the named seats' own residual
lists are then tested, each with exact generated counts:
  pgp_pad_reverse_le   seat 058 named pad-minus-base and little-endian
                       pad readings unspent; arm-B base pads also
                       unspent there (arm-A bases only), so the arm-B
                       base gets the full op x endian grid.
  headline_armb_param  seat 065 grid excluded arm B by design and
  headline_armb_digit  named arm-B streams residual; mirrored here.
  output_selector2     seat 054 named selector-of-selector unspent.
  cracking_codepoint   UTF-8 pad dead (040); codepoint bytes and the
                       ascii name as direct/pad/selector unspent.
  idat_length_windows  seat 069 read chunk-length head/tail exact
                       forms only; length/offset byte windows unspent.
Coin rim/tick scalar streams are NOT generated: seat 119's
pre-registered gate failed (attempts=0), so that lane is gate-blocked,
not dead and not authorised here. Exhaustive IDAT/filtered-pixel
windows and DEFLATE internals stay excluded as grinding / hand-crafted
container claims (seat 069 residual), not bounded forms.

Every unique candidate checked as k (x(kG) mod n == r), d (compressed
kG == target) and c (c*R == Q): two Jacobian multiplications per
unique scalar. A hit prints HIT + family + role only, never the
scalar, never a WIF. Deterministic, pure stdlib, exit 0 on a clean
negative. No local execution (CI-only law); counts exact by
construction.
"""
import base64
import binascii
import csv
import hashlib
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
CRACKING_CP = 0x1FAEB

with open(os.path.join(ROOT, "data", "puzzle.json"),
          encoding="utf-8") as fh:
    PUZZLE = json.load(fh)

STATS = {}
SEEN = {}
MULS = 0
HITS = 0
INVALID = 0
R_POINT = None
Q_POINT = None


def load_rows():
    path = os.path.join(ROOT, "experiments",
                        "002-emoji-transcription", "transcription.csv")
    rows = []
    with open(path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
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


def low_bytes(rows):
    return bytes(cp & 0xFF for r in rows for cp in r[2])


def first_low_bytes(rows):
    return bytes(r[2][0] & 0xFF for r in rows)


def read_text(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as fh:
        return fh.read()


def check(family, value):
    global MULS, HITS, INVALID
    if family not in STATS:
        STATS[family] = [0, 0, 0]
    STATS[family][0] += 1
    v = value % N
    if v == 0:
        INVALID += 1
        return
    if v in SEEN:
        return
    SEEN[v] = family
    STATS[family][1] += 1
    point_g = oracle.mul_jac(v)
    MULS += 1
    roles = []
    if point_g[0] % N == R_REAL:
        roles.append("k")
    if oracle.compress(point_g) == oracle.TARGET_PUBKEY:
        roles.append("d")
    point_r = oracle.mul_jac(v, R_POINT)
    MULS += 1
    if point_r == Q_POINT:
        roles.append("c")
    for role in roles:
        HITS += 1
        STATS[family][2] += 1
        print("HIT family=%s role=%s" % (family, role))


def tile32(stream):
    if not stream:
        return bytes(32)
    out = bytearray()
    while len(out) < 32:
        out.extend(stream)
    return bytes(out[:32])


def fold32(stream):
    out = bytearray(32)
    for i in range(len(stream)):
        out[i % 32] ^= stream[i]
    return bytes(out)


def forms10(stream):
    """Seat 054 reduced scalar-form set: 5 byte forms x BE/LE."""
    if not stream:
        return [0] * 10
    blobs = (stream[:32].ljust(32, b"\x00"),
             stream[-32:].rjust(32, b"\x00"),
             tile32(stream),
             fold32(stream))
    values = []
    for blob in blobs:
        values.append(int.from_bytes(blob, "big"))
        values.append(int.from_bytes(blob, "little"))
    values.append(int.from_bytes(stream, "big") % N)
    values.append(int.from_bytes(stream, "little") % N)
    assert len(values) == 10
    return values


def selector_stream(source, map_name, order, row_stream):
    positions = []
    for b in source:
        if map_name == "skip":
            if b == 0:
                continue
            positions.append(b)
        elif map_name == "wrap":
            positions.append(b if b != 0 else 256)
        else:
            assert map_name == "shift"
            positions.append(b % 256 + 1)
    if order == "ascending":
        positions.sort()
    else:
        assert order == "given"
    if row_stream == "all":
        return low_bytes([BY_POS[p] for p in positions])
    assert row_stream == "first"
    return first_low_bytes([BY_POS[p] for p in positions])


def bases():
    arm_a_stream = low_bytes(ARM_A)
    arm_b_stream = low_bytes(ARM_B)
    assert len(arm_a_stream) >= 32 and len(arm_b_stream) >= 32
    out = [("h_body", H_BODY, False),
           ("sel9_s_order", low_bytes([BY_POS[p] for p in S_BYTES]),
            False),
           ("sel9_rev_draw",
            low_bytes([BY_POS[p] for p in reversed(SEL)]), False),
           ("arm_a_first32", arm_a_stream[:32], False),
           ("arm_b_first32", arm_b_stream[:32], True)]
    for name, blob, is_arm_b in out:
        assert len(blob) == 32, name
    print("bases arm_a_stream_len=%d arm_b_stream_len=%d"
          % (len(arm_a_stream), len(arm_b_stream)))
    return out


# Closure certificate: channel, forms spent, seat refs, ANALYSIS.md
# needles asserted verbatim, residual disposition in this seat.
CERTIFICATE = [
    ("png_container",
     "chunk inventory, filter stream, bounded IDAT windows/exact, "
     "ancillary payloads (none exist)",
     "010/036/063/064/069",
     ("IHDR + 412 IDAT + IEND only (no ancillary chunks)",
      "2048 scanlines uses filter type 2 (Up), entropy 0 (063/064/069)",
      "PNG filter/IDAT"),
     "residual idat_length_windows tested; exhaustive windows and "
     "DEFLATE internals excluded as grinding/hand-crafted"),
    ("png_pixels_grey",
     "residual cells, LSB paths, font/grey lookup gate, centroid, "
     "mean/modal/centre/median/min/max grey, colour, ink, distinct/"
     "entropy",
     "016/024/029/031/036/046/063/078/085/098/117",
     ("PNG residual dead as scalar channel (031)",
      "Toolchain/font gate no_signal (036)",
      "mean-grey stream (078:",
      "grey distinct/entropy (117: 16,632/10,436, cells 252/256)"),
     "no bounded unspent form named; stride-1/RGB-level/off-grid "
     "scales are widenings, not a named form"),
    ("pgp_packet",
     "plaintext pointer; packet selectors, XOR/add/sub pads BE, "
     "direct tiled/truncated/whole-integer",
     "007/058/099",
     ("PGP hint DECRYPTED (seat 007, proven)",
      "PGP packet selectors/pads (058: 11,428/6,359)",
      "three-artifact combination (099: 16,324/16,324, z_hits=0)"),
     "residual pgp_pad_reverse_le tested (pad-minus-base, LE "
     "readings, arm-B base grid)"),
    ("coin",
     "interior sector/colour/LSB, colour channels, tick census "
     "gate failed attempts=0",
     "040/064/085/119",
     ("coin interior (064:",
      "colour channels (085:",
      "coin tick census: no primary detector under"),
     "gate-blocked, not dead: tick/rim scalar streams not "
     "authorised after 119 gate failure; G-sector and rim-annulus "
     "forms remain named residuals needing a gated seat"),
    ("r_hash160_pubx",
     "byte/nibble/pair selectors, pads over H/sel9, direct scalars",
     "054",
     ("r/hash160/pubx selectors+pads (054: 5,538 raw/1,888 unique)",),
     "residual output_selector2 tested; 16-bit pair readings "
     "collapse to byte/xor-pair forms already dead"),
    ("headline",
     "pads/constants, extraction parameters on full/arm-A streams, "
     "z-fodder in exact signed text",
     "040/065/116",
     ("headline/date parameters (065:",
      "1,058 new candidates hits=0",
      "EXACT SIGNED TEXT RECOVERED (116, PROVEN in CI)"),
     "residual headline_armb_param/digit tested"),
    ("date",
     "pads/constants, digit parameters/walks on full/arm-A streams, "
     "z-fodder in exact signed text",
     "040/065/116",
     ("headline/date parameters (065:",
      "P6 second-channel-z necessity is dead"),
     "residual headline_armb_param/digit tested (same grid)"),
    ("cracking_face",
     "identified U+1FAEB, absent from transcription, UTF-8 pad, "
     "meta xor, author-post context census",
     "008/019/040/077/091",
     ("cracking face = U+1FAEB (Emoji 18.0)",
      "4/15 unassigned (headline, date, coin, cracking face)"),
     "residual cracking_codepoint tested; referent still "
     "unassigned, no data role claimed"),
]


def anchors():
    analysis = read_text("ANALYSIS.md")
    puzzle_text = read_text("PUZZLE.md")
    assert HEADER == 39
    assert bytes(S_BYTES).hex() == "5b890b292ba1abd9b1"
    assert all(b % 2 == 1 for b in S_BYTES), "s bytes all odd"
    assert len(set(S_BYTES)) == 9
    assert SEL == [11, 41, 43, 91, 137, 161, 171, 177, 217]
    assert low_bytes([BY_POS[p] for p in SEL]) == H_BODY
    h_point = oracle.decompress(bytes([3]) + H_BODY)
    assert oracle.compress(h_point) == bytes([3]) + H_BODY
    assert oracle.compress(oracle.mul_jac(1)) == bytes.fromhex(
        "0279be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16"
        "f81798")
    assert len(ARM_A) == 128 and len(ARM_B) == 128
    assert all(BY_POS[p][1] == "A" for p in SEL), "sel9 all arm A"
    assert all(CRACKING_CP not in r[2] for r in ROWS)
    for needle in ("c RETIRED AS LEAD",
                   "P6 second-channel-z necessity is dead",
                   "EXACT SIGNED TEXT RECOVERED (116, PROVEN in CI)"):
        assert needle in analysis, needle
    for needle in ("2026/06/05", "since 2022", "=" * 17):
        assert needle in puzzle_text, needle
    r_point = oracle.decompress(bytes([2]) + R_REAL.to_bytes(32, "big"))
    assert r_point[0] == R_REAL
    q_point = oracle.decompress(oracle.TARGET_PUBKEY)
    assert oracle.compress(q_point) == oracle.TARGET_PUBKEY
    assert r_point != q_point
    print("anchor_ok=True sel=%s z_recovered_116=True c_role=standard"
          % ",".join(str(p) for p in SEL))
    return r_point, q_point


def certificate():
    analysis = read_text("ANALYSIS.md")
    for channel, forms, refs, needles, disposition in CERTIFICATE:
        for needle in needles:
            assert needle in analysis, needle
        print("certificate channel=%s seats=%s forms_spent=%s | %s"
              % (channel, refs, forms, disposition))
    print("certificate_rows=%d needles_asserted=%d "
          "scope=conditional_on_dead_list_accuracy"
          % (len(CERTIFICATE),
             sum(len(row[3]) for row in CERTIFICATE)))


def pgp_subsets():
    lines = PUZZLE["pgp_message"].splitlines()
    armor_lines = [ln.strip() for ln in lines
                   if ln.strip() and not ln.startswith("-")
                   and not ln.startswith("=")]
    checksum_lines = [ln.strip() for ln in lines
                      if ln.startswith("=")]
    assert len(checksum_lines) == 1
    armor_ascii = "".join(armor_lines).encode("ascii")
    assert len(armor_ascii) == 96
    raw = base64.b64decode(armor_ascii, validate=True)
    assert len(raw) == 72
    assert base64.b64encode(raw) == armor_ascii
    checksum = base64.b64decode(checksum_lines[0][1:], validate=True)
    assert checksum.hex() == "0feb9b"
    # Seat 058 proven packet structure, re-derived not hardcoded
    # offsets beyond the two packet headers it proved.
    assert raw[0] == 0x8C and raw[1] == 13
    skesk_raw = raw[:15]
    skesk_body = raw[2:15]
    assert skesk_body[0] == 4
    salt = skesk_body[4:12]
    assert salt.hex() == "5708258122f19519"
    count_octet = skesk_body[12:13]
    assert count_octet == b"\xff"
    assert raw[15] == 0xD2 and raw[16] == 0x37
    seipd_raw = raw[15:72]
    seipd_body = raw[17:72]
    assert seipd_body[0] == 1
    ciphertext = seipd_body[1:]
    assert len(ciphertext) == 54
    subsets = [
        ("raw_all", raw),
        ("armor_b64_ascii", armor_ascii),
        ("checksum_bytes", checksum),
        ("skesk_raw", skesk_raw),
        ("skesk_header", raw[:2]),
        ("skesk_body", skesk_body),
        ("skesk_fields4", skesk_body[:4]),
        ("salt", salt),
        ("count_octet", count_octet),
        ("salt_count", salt + count_octet),
        ("seipd_raw", seipd_raw),
        ("seipd_header", raw[15:17]),
        ("seipd_body", seipd_body),
        ("seipd_version", seipd_body[:1]),
        ("ciphertext", ciphertext),
        ("ct_prefix16", ciphertext[:16]),
        ("ct_prefix18", ciphertext[:18]),
        ("ct_after_prefix", ciphertext[18:]),
        ("ct_last22", ciphertext[-22:]),
        ("ct_first32", ciphertext[:32]),
        ("ct_last32", ciphertext[-32:]),
        ("headers_concat", raw[:2] + raw[15:17]),
        ("zero_iv16", bytes(16)),
        ("plaintext_2e0a", bytes.fromhex("2e0a")),
        ("password_ascii", b"already mentioned"),
    ]
    assert len(subsets) == 25
    print("pgp_subsets=%d lengths=%s"
          % (len(subsets),
             ",".join(str(len(blob)) for name, blob in subsets)))
    return subsets


def pad32(subset, form):
    if form == "tile":
        return tile32(subset)
    if form == "rev_tile":
        return tile32(subset[::-1])
    assert form == "right"
    tail = subset[-32:]
    return bytes(32 - len(tail)) + tail


def apply_op(op, base, pad):
    if op == "xor":
        return bytes(a ^ b for a, b in zip(base, pad))
    if op == "add":
        return bytes((a + b) % 256 for a, b in zip(base, pad))
    if op == "sub_base":
        return bytes((a - b) % 256 for a, b in zip(base, pad))
    assert op == "sub_pad"
    return bytes((b - a) % 256 for a, b in zip(base, pad))


def family_pgp_pad_reverse_le():
    family = "pgp_pad_reverse_le"
    subsets = pgp_subsets()
    # Seat 058 spent xor/add/sub_base read BE over its bases. Unspent
    # readings: those three ops read LE, plus sub_pad BE/LE. The
    # arm-B base was not a seat 058 base at all, so it also gets the
    # three BE readings, completing its op x endian grid.
    standard = (("xor", "little"), ("add", "little"),
                ("sub_base", "little"), ("sub_pad", "big"),
                ("sub_pad", "little"))
    arm_b_extra = (("xor", "big"), ("add", "big"),
                   ("sub_base", "big"))
    base_list = bases()
    for subset_name, subset in subsets:
        for form in ("tile", "rev_tile", "right"):
            pad = pad32(subset, form)
            assert len(pad) == 32
            for base_name, base, is_arm_b in base_list:
                readings = standard + (arm_b_extra if is_arm_b else ())
                for op, endian in readings:
                    blob = apply_op(op, base, pad)
                    check(family, int.from_bytes(blob, endian))
    # 25 subsets x 3 pad forms x (4 bases x 5 + 1 base x 8) = 2100.
    assert STATS[family][0] == 2100, STATS[family][0]


def rotate_left(value, bits, rot):
    if rot == 0:
        return value
    mask = (1 << bits) - 1
    return ((value << rot) | (value >> (bits - rot))) & mask


def family_headline_armb():
    streams = (("arm_b_first", first_low_bytes(ARM_B)),
               ("arm_b_all", low_bytes(ARM_B)))
    for name, stream in streams:
        print("headline_stream name=%s len=%d" % (name, len(stream)))
    starts = (5, 6, 15, 17, 19, 46, 256, 2022, 2026)
    steps = (2, 5, 6, 15, 17, 19, 46)
    counts = (17, 32, 46)
    rotations = (0, 5, 6, 17, 46)
    family = "headline_armb_param"
    for stream_name, stream in streams:
        size = len(stream)
        for start in starts:
            for step in steps:
                for sign in (1, -1):
                    for count in counts:
                        picked = bytes(
                            stream[(start + sign * step * i) % size]
                            for i in range(count))
                        value = int.from_bytes(picked, "big")
                        for rot in rotations:
                            check(family, rotate_left(
                                value, 8 * count, rot) % N)
    # 2 streams x 9 starts x 7 steps x 2 signs x 3 counts x 5
    # rotations = 3780, the seat 065 grid mirrored to arm B.
    assert STATS[family][0] == 3780, STATS[family][0]
    family = "headline_armb_digit"
    sequences = ((2, 0, 2, 6, 0, 6, 0, 5), (2, 0, 2, 2),
                 (0, 6, 0, 5), (1, 9, 1, 5, 4, 6))
    for stream_name, stream in streams:
        size = len(stream)
        for digits in sequences:
            for offset in (0, 1):
                for start in starts:
                    for sign in (1, -1):
                        pos = start
                        picked = bytearray()
                        for i in range(32):
                            picked.append(stream[pos % size])
                            pos += sign * (digits[i % len(digits)]
                                           + offset)
                        value = int.from_bytes(bytes(picked), "big")
                        for rot in (0, 17):
                            check(family, rotate_left(
                                value, 256, rot) % N)
    # 2 streams x 4 sequences x 2 offsets x 9 starts x 2 signs x 2
    # rotations = 576.
    assert STATS[family][0] == 576, STATS[family][0]


def family_output_selector2():
    family = "output_selector2"
    sources = (("r", R_REAL.to_bytes(32, "big")),
               ("hash160", bytes.fromhex(PUZZLE["hash160"])),
               ("pubx", oracle.TARGET_PUBKEY[1:]))
    for name, source in sources:
        # Seat 054 observation, data-checked: no zero byte, so the
        # skip/wrap distinction at stage one is moot; stage two
        # selector bytes are row low bytes and may be zero.
        assert 0 not in source, name
        for map_name in ("skip", "wrap", "shift"):
            for order in ("given", "ascending"):
                for row_stream in ("all", "first"):
                    stage1 = selector_stream(source, map_name, order,
                                             row_stream)
                    second = stage1[:len(source)]
                    stage2 = selector_stream(second, map_name, order,
                                             row_stream)
                    for value in forms10(stage2):
                        check(family, value)
    # 3 sources x 3 maps x 2 orders x 2 row streams x 10 forms = 360.
    assert STATS[family][0] == 360, STATS[family][0]


def family_cracking_codepoint():
    family = "cracking_codepoint"
    sources = (("cp_be", bytes([0x01, 0xFA, 0xEB])),
               ("cp_le", bytes([0xEB, 0xFA, 0x01])),
               ("ascii_lower", b"cracking face"),
               ("ascii_upper", b"CRACKING FACE"),
               ("ascii_codepoint", b"U+1FAEB"))
    base_list = bases()
    for name, source in sources:
        assert 0 not in source, name
        # Direct: 4 byte forms x BE/LE = 8.
        direct = (tile32(source),
                  source.ljust(32, b"\x00"),
                  source.rjust(32, b"\x00"))
        for blob in direct:
            check(family, int.from_bytes(blob, "big"))
            check(family, int.from_bytes(blob, "little"))
        check(family, int.from_bytes(source, "big") % N)
        check(family, int.from_bytes(source, "little") % N)
        # Pads: 5 bases x 3 ops x BE/LE = 30. Seat 040 spent the
        # UTF-8 bytes as a BE tiled pad; these sources are not the
        # UTF-8 bytes and LE readings are included.
        pad = tile32(source)
        for base_name, base, is_arm_b in base_list:
            for op in ("xor", "add", "sub_base"):
                blob = apply_op(op, base, pad)
                check(family, int.from_bytes(blob, "big"))
                check(family, int.from_bytes(blob, "little"))
        # Selector: 2 maps x 2 orders x 2 row streams x 10 forms
        # = 80. Skip and wrap coincide (no zero byte, asserted).
        for map_name in ("wrap", "shift"):
            for order in ("given", "ascending"):
                for row_stream in ("all", "first"):
                    stream = selector_stream(source, map_name, order,
                                             row_stream)
                    for value in forms10(stream):
                        check(family, value)
    # 5 sources x (8 direct + 30 pads + 80 selector) = 590.
    assert STATS[family][0] == 590, STATS[family][0]


def family_idat_length_windows():
    family = "idat_length_windows"
    with open(os.path.join(ROOT, "assets", "puzzle.png"), "rb") as fh:
        data = fh.read()
    assert hashlib.sha256(data).hexdigest() == PUZZLE["image"]["sha256"]
    assert data[:8] == bytes.fromhex("89504e470d0a1a0a")
    types = []
    idat_lengths = []
    idat_offsets = []
    offset = 8
    while offset < len(data):
        assert offset + 12 <= len(data)
        length = int.from_bytes(data[offset:offset + 4], "big")
        chunk_type = data[offset + 4:offset + 8]
        chunk_data = data[offset + 8:offset + 8 + length]
        assert len(chunk_data) == length
        stored_crc = int.from_bytes(
            data[offset + 8 + length:offset + 12 + length], "big")
        actual_crc = binascii.crc32(chunk_type + chunk_data) & 0xFFFFFFFF
        assert actual_crc == stored_crc
        types.append(chunk_type.decode("ascii"))
        if chunk_type == b"IDAT":
            idat_lengths.append(length)
            idat_offsets.append(offset)
        offset += 12 + length
    assert offset == len(data)
    # Proven in ANALYSIS.md (063/064/069): IHDR + 412 IDAT + IEND.
    assert types == ["IHDR"] + ["IDAT"] * 412 + ["IEND"]
    assert len(idat_lengths) == 412
    print("idat_chunks=%d distinct_lengths=%d min_len=%d max_len=%d"
          % (len(idat_lengths), len(set(idat_lengths)),
             min(idat_lengths), max(idat_lengths)))
    streams = (("len_low", bytes(v & 0xFF for v in idat_lengths)),
               ("len_mid", bytes((v >> 8) & 0xFF
                                 for v in idat_lengths)),
               ("offset_low", bytes(v & 0xFF for v in idat_offsets)))
    for name, stream in streams:
        assert len(stream) == 412
        for start in range(len(stream) - 31):
            window = stream[start:start + 32]
            check(family, int.from_bytes(window, "big"))
            check(family, int.from_bytes(window, "little"))
    # 3 streams x 381 windows x 2 byte orders = 2286.
    assert STATS[family][0] == 2286, STATS[family][0]


EXPECTED = {
    "pgp_pad_reverse_le": 2100,
    "headline_armb_param": 3780,
    "headline_armb_digit": 576,
    "output_selector2": 360,
    "cracking_codepoint": 590,
    "idat_length_windows": 2286,
}


def main():
    global R_POINT, Q_POINT
    started = time.time()
    R_POINT, Q_POINT = anchors()
    certificate()
    family_pgp_pad_reverse_le()
    family_headline_armb()
    family_output_selector2()
    family_cracking_codepoint()
    family_idat_length_windows()
    total_gen = 0
    total_uniq = 0
    for family in sorted(STATS):
        gen, uniq, hits = STATS[family]
        total_gen += gen
        total_uniq += uniq
        print("family=%s generated=%d unique=%d hits=%d"
              % (family, gen, uniq, hits))
    assert set(STATS) == set(EXPECTED)
    for family in EXPECTED:
        assert STATS[family][0] == EXPECTED[family], family
    assert total_gen == 9692, total_gen
    assert total_uniq <= total_gen
    assert MULS == 2 * total_uniq
    print("total_generated=%d total_unique=%d invalid=%d "
          "oracle_muls=%d hits=%d elapsed=%.2fs"
          % (total_gen, total_uniq, INVALID, MULS, HITS,
             time.time() - started))
    if HITS:
        print("HIT")
    else:
        print("hits=0 closure_certificate=conditional_on_dead_list")
    return 0


if __name__ == "__main__":
    sys.exit(main())
