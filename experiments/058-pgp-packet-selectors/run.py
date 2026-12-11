#!/usr/bin/env python3
"""Seat 058 (Batch 06): PGP packet bytes as selectors and pads.

Hypothesis: the PGP message is not only a container for the proven
plaintext 2e0a (password 'already mentioned', seat 007). Its packet
bytes themselves -- SKESK header/fields/salt/S2K count octet, SEIPD
header/version/ciphertext, the armor base64 text and CRC24 checksum --
may be a second channel: used as 1-based position selectors into the
256-emoji draw order (the proven s-byte mechanism, seat 003), or as
XOR/add/sub pads over known base streams (headline H body, sel9
streams, bounded arm-A windows), or tiled/truncated directly to a
32-byte scalar. Every candidate is checked in both roles: k iff
point.x mod n == r (z-free), d iff compress(point) == target pubkey.
A hit prints HIT plus the family name and counts only -- never the
scalar.

Base64 trap (the signature's missing-J / padding incident is the
standing warning): armor decoding validates padding explicitly --
length % 4 == 0 guard, '=' only as 0-2 trailing pad characters,
strict alphabet via validate=True, and a canonical re-encode
roundtrip that rejects non-canonical trailing bits. The validator
itself is control-tested on synthetic bad strings.

Packets are parsed generically (old/new format headers, definite and
partial lengths, RFC 4880); subsets are then sliced from the parsed
fields, not from hardcoded offsets. SEIPD carries no IV (zero IV,
seat 007): zero_iv16 is included as an explicit subset and the first
ciphertext block is named ct_prefix16, not an IV.

Deterministic, pure stdlib, no network, exit 0 on a clean negative
(and on a hit). No local execution was performed; CI is the judge.
"""
import base64
import binascii
import csv
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
import oracle  # noqa: E402

with open(os.path.join(HERE, "..", "..", "data", "puzzle.json"),
          encoding="utf-8") as fh:
    PUZZLE = json.load(fh)

N = oracle.N
P_FIELD = oracle.P
HEADER, R_REAL, S_REAL = oracle.decode_signature()
S_BYTES = list(S_REAL.to_bytes(9, "big"))
SEL = sorted(S_BYTES)
HEADLINE_BODY = bytes.fromhex(
    "1dffd7ff0d400f0afcc3fdcefc0d400"
    "f0da10f3a390f77ff0d400f68fe0d080f")

# ------------------------------------------------------------------ rows

def load_rows():
    path = os.path.join(HERE, "..", "002-emoji-transcription",
                        "transcription.csv")
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            cps = [int(tok, 16) for tok in row["codepoints_hex"].split()]
            rows.append({"index": int(row["index"]),
                         "arm": row["arm"].strip(), "cps": cps})
    rows.sort(key=lambda r: r["index"])
    return rows


ROWS = load_rows()
BY_POS = dict((r["index"], r) for r in ROWS)


def low_stream(positions, encoding):
    """Low byte per codepoint (headline encoding, seat 003), or the
    first codepoint's low byte only."""
    out = bytearray()
    for pos in positions:
        cps = BY_POS[pos]["cps"]
        if encoding == "full":
            out.extend(cp & 0xFF for cp in cps)
        elif encoding == "first":
            out.append(cps[0] & 0xFF)
        else:
            raise ValueError("bad encoding " + encoding)
    return bytes(out)

# ------------------------------------------------------- armor / base64

_B64_ALPHABET = frozenset(
    "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/")


def b64_decode_strict(text):
    """Decode base64 with explicit padding validation.

    Rejects: length % 4 != 0 (the guard), '=' anywhere except 1-2
    trailing pad characters, characters outside the alphabet, and
    non-canonical encodings (re-encode must reproduce the input
    exactly, which catches non-zero trailing bits and excess pad).
    Raises ValueError on any violation."""
    if len(text) % 4 != 0:
        raise ValueError("base64 length %d not a multiple of 4"
                         % len(text))
    pad = len(text) - len(text.rstrip("="))
    if pad > 2:
        raise ValueError("base64 excess padding %d" % pad)
    core = text[:len(text) - pad] if pad else text
    if "=" in core:
        raise ValueError("base64 '=' inside body")
    for ch in core:
        if ch not in _B64_ALPHABET:
            raise ValueError("base64 bad character %r" % ch)
    try:
        raw = base64.b64decode(text, validate=True)
    except (binascii.Error, ValueError) as exc:
        raise ValueError("base64 decode failed: %s" % exc)
    if base64.b64encode(raw).decode("ascii") != text:
        raise ValueError("base64 non-canonical encoding")
    return raw


def crc24(data):
    crc = 0xB704CE
    for byte in data:
        crc ^= byte << 16
        for _ in range(8):
            crc <<= 1
            if crc & 0x1000000:
                crc ^= 0x1864CFB
    return crc & 0xFFFFFF


def armor_decode(text):
    """Return (raw, body_b64_text, checksum_bytes, crc_ok)."""
    body_lines = []
    checksum = None
    in_body = False
    for ln in text.strip().splitlines():
        ln = ln.strip()
        if ln.startswith("-----BEGIN"):
            continue
        if ln.startswith("-----END"):
            break
        if not in_body:
            if ln == "":
                in_body = True
            continue  # armor headers
        if ln.startswith("="):
            checksum = b64_decode_strict(ln[1:])
        elif ln:
            body_lines.append(ln)
    body_b64 = "".join(body_lines)
    raw = b64_decode_strict(body_b64)
    crc_ok = (checksum is not None and len(checksum) == 3
              and crc24(raw) == int.from_bytes(checksum, "big"))
    return raw, body_b64, checksum, crc_ok

# ------------------------------------------------------------ packets

def parse_packets(raw):
    """Generic OpenPGP packet walk (RFC 4880 section 4.2): old- and
    new-format headers, definite and partial body lengths. Returns a
    list of dicts with tag, header bytes, body and the raw slice."""
    packets = []
    pos = 0
    while pos < len(raw):
        start = pos
        first = raw[pos]
        pos += 1
        if not first & 0x80:
            raise ValueError("packet header bit 7 clear at %d" % start)
        if first & 0x40:  # new format
            tag = first & 0x3F
            body = b""
            while True:
                if pos >= len(raw):
                    raise ValueError("truncated length octet")
                length_octet = raw[pos]
                pos += 1
                if length_octet < 192:
                    length, partial = length_octet, False
                elif length_octet < 224:
                    length = ((length_octet - 192) << 8) + raw[pos] + 192
                    pos += 1
                    partial = False
                elif length_octet == 255:
                    length = int.from_bytes(raw[pos:pos + 4], "big")
                    pos += 4
                    partial = False
                else:
                    length = 1 << (length_octet & 0x1F)
                    partial = True
                body += raw[pos:pos + length]
                pos += length
                if not partial:
                    break
        else:  # old format
            tag = (first >> 2) & 0x0F
            length_type = first & 0x03
            if length_type == 0:
                length = raw[pos]
                pos += 1
            elif length_type == 1:
                length = int.from_bytes(raw[pos:pos + 2], "big")
                pos += 2
            elif length_type == 2:
                length = int.from_bytes(raw[pos:pos + 4], "big")
                pos += 4
            else:
                length = len(raw) - pos
            body = raw[pos:pos + length]
            pos += length
        if pos > len(raw):
            raise ValueError("packet overruns armor payload")
        packets.append({"tag": tag, "header": raw[start:pos - len(body)],
                        "body": body, "raw": raw[start:pos]})
    if pos != len(raw):
        raise ValueError("trailing bytes after last packet")
    return packets


def build_subsets(raw, body_b64, checksum, packets):
    """Named byte subsets sliced from the parsed packet fields."""
    skesk = packets[0]
    seipd = packets[1]
    sb = skesk["body"]
    # SKESK (tag 3): version, cipher algo, S2K type, hash algo, then
    # salt (types 1/3), count octet (type 3), encrypted session key.
    version, cipher_algo, s2k_type, hash_algo = sb[0], sb[1], sb[2], sb[3]
    pos = 4
    salt = b""
    count_octet = b""
    if s2k_type in (1, 3):
        salt = sb[pos:pos + 8]
        pos += 8
    if s2k_type == 3:
        count_octet = sb[pos:pos + 1]
        pos += 1
    esk = sb[pos:]
    count_value = None
    if count_octet:
        coded = count_octet[0]
        count_value = (16 + (coded & 15)) << ((coded >> 4) + 6)
    # SEIPD (tag 18): version octet, then ciphertext. No IV octet:
    # OpenPGP CFB here uses a zero IV (seat 007).
    seipd_version = seipd["body"][:1]
    ciphertext = seipd["body"][1:]
    fields = {
        "skesk_version": version, "cipher_algo": cipher_algo,
        "s2k_type": s2k_type, "hash_algo": hash_algo,
        "salt": salt, "count_octet": count_octet,
        "count_value": count_value, "esk_len": len(esk),
        "seipd_version": seipd_version[0] if seipd_version else None,
        "ciphertext_len": len(ciphertext),
    }
    subsets = [
        ("raw_all", raw),
        ("armor_b64_ascii", body_b64.encode("ascii")),
        ("checksum_bytes", checksum),
        ("skesk_raw", skesk["raw"]),
        ("skesk_header", skesk["header"]),
        ("skesk_body", sb),
        ("skesk_fields4", sb[:4]),
        ("salt", salt),
        ("count_octet", count_octet),
        ("salt_count", salt + count_octet),
        ("seipd_raw", seipd["raw"]),
        ("seipd_header", seipd["header"]),
        ("seipd_body", seipd["body"]),
        ("seipd_version", seipd_version),
        ("ciphertext", ciphertext),
        ("ct_prefix16", ciphertext[:16]),
        ("ct_prefix18", ciphertext[:18]),
        ("ct_after_prefix", ciphertext[18:]),
        ("ct_last22", ciphertext[-22:]),
        ("ct_first32", ciphertext[:32]),
        ("ct_last32", ciphertext[-32:]),
        ("headers_concat", skesk["header"] + seipd["header"]),
        ("zero_iv16", bytes(16)),
        ("plaintext_2e0a", bytes.fromhex("2e0a")),
        ("password_ascii", b"already mentioned"),
    ]
    return subsets, fields

# ------------------------------------------------------- scalar forms

def tile32(data):
    assert data
    return (data * (32 // len(data) + 1))[:32]


def left32(data):
    """First 32 bytes, or zero-padded on the right."""
    return data[:32] if len(data) >= 32 else data + bytes(32 - len(data))


def right32(data):
    """Last 32 bytes, or zero-padded on the left (right-aligned)."""
    return data[-32:] if len(data) >= 32 else bytes(32 - len(data)) + data


CANDIDATES = {}          # scalar -> family (first family wins)
GENERATED = {}           # family -> generated count (incl. duplicates)
SKIPPED_RANGE = [0]      # zero or >= n scalars not checked
SKIPPED_EMPTY = [0]      # selector streams that came out empty


def add_scalar(value, family):
    GENERATED[family] = GENERATED.get(family, 0) + 1
    if not (1 <= value < N):
        SKIPPED_RANGE[0] += 1
        return
    if value not in CANDIDATES:
        CANDIDATES[value] = family


def add_bytes32(data32, family):
    assert len(data32) == 32
    add_scalar(int.from_bytes(data32, "big"), family)
    add_scalar(int.from_bytes(data32, "little"), family)

# ------------------------------------------------------------ families

SELECTOR_MODES = ("skip_zero", "wrap_zero", "plus1",
                  "arma_skip", "arma_wrap")


def selector_positions(data, mode):
    positions = []
    for b in data:
        if mode == "skip_zero":
            if b:
                positions.append(b)
        elif mode == "wrap_zero":
            positions.append(b if b else 256)
        elif mode == "plus1":
            positions.append(b + 1)
        elif mode == "arma_skip":
            if b:
                positions.append(2 * ((b - 1) % 128) + 1)
        elif mode == "arma_wrap":
            eff = b if b else 256
            positions.append(2 * ((eff - 1) % 128) + 1)
        else:
            raise ValueError("bad mode " + mode)
    return positions


def family_selector(subsets):
    """Subset bytes as 1-based position selectors into the draw
    order; stream -> tile/first/last 32, big/little endian."""
    for _name, data in subsets:
        for mode in SELECTOR_MODES:
            base_positions = selector_positions(data, mode)
            orders = (base_positions,
                      sorted(base_positions),
                      list(reversed(base_positions)))
            for positions in orders:
                for encoding in ("full", "first"):
                    stream = low_stream(positions, encoding)
                    if not stream:
                        SKIPPED_EMPTY[0] += 1
                        continue
                    for form in (tile32(stream), left32(stream),
                                 right32(stream)):
                        add_bytes32(form, "selector")


def build_bases():
    """32-byte base streams for the pad family."""
    bases = [("H_body", HEADLINE_BODY),
             ("sel9_s_order", low_stream(S_BYTES, "full")),
             ("sel9_rev_draw", low_stream(list(reversed(SEL)), "full")),
             ("sel9_sorted_first_tiled",
              tile32(low_stream(SEL, "first"))),
             ("sel9_sorder_first_tiled",
              tile32(low_stream(S_BYTES, "first")))]
    arm_a = [p for p in range(1, 257) if p % 2 == 1]
    full = low_stream(arm_a, "full")
    chunks = [full[i:i + 32] for i in range(0, len(full) - 31, 32)][:8]
    for i, chunk in enumerate(chunks):
        bases.append(("arma_full_chunk%d" % i, chunk))
    bases.append(("arma_full_last32", full[-32:]))
    first = low_stream(arm_a, "first")
    assert len(first) == 128
    for i in range(4):
        bases.append(("arma_first_chunk%d" % i, first[32 * i:32 * i + 32]))
    for _name, base in bases:
        assert len(base) == 32
    return bases, len(full)


def family_pad(subsets, bases):
    """Subset bytes as pads over base streams: XOR, bytewise add/sub
    (base - pad), integer add/sub mod n (base - pad). Pad material
    forms: tiled, reversed-then-tiled, right-aligned. Byte results
    are read big-endian (the headline reading)."""
    pads = []
    for _name, data in subsets:
        pads.append(tile32(data))
        pads.append(tile32(data[::-1]))
        pads.append(right32(data))
    for _bname, base in bases:
        base_int = int.from_bytes(base, "big")
        for pad in pads:
            add_scalar(int.from_bytes(
                bytes(b ^ p for b, p in zip(base, pad)), "big"), "pad")
            add_scalar(int.from_bytes(
                bytes((b + p) & 0xFF for b, p in zip(base, pad)),
                "big"), "pad")
            add_scalar(int.from_bytes(
                bytes((b - p) & 0xFF for b, p in zip(base, pad)),
                "big"), "pad")
            pad_int = int.from_bytes(pad, "big")
            add_scalar((base_int + pad_int) % N, "pad")
            add_scalar((base_int - pad_int) % N, "pad")


def family_direct(subsets):
    """Subset bytes tiled/truncated/aligned to 32 bytes (BE/LE), and
    the subset read as a whole integer mod n (BE/LE)."""
    for _name, data in subsets:
        for form in (tile32(data), tile32(data[::-1]),
                     left32(data), right32(data)):
            add_bytes32(form, "direct")
        add_scalar(int.from_bytes(data, "big") % N, "direct")
        add_scalar(int.from_bytes(data, "little") % N, "direct")

# ------------------------------------------------------------- fast mul
# Window-4 Jacobian multiplication with precomputed affine multiples
# of G (mixed addition). Control-checked against oracle.mul_jac; a
# control failure invalidates the verdict.

_TABLE = [None]
for _i in range(1, 16):
    _TABLE.append(oracle.add(_TABLE[-1], oracle.G))


def _jac_double(pt):
    if pt is None:
        return None
    x, y, z = pt
    if y == 0:
        return None
    yy = y * y % P_FIELD
    s_ = 4 * x * yy % P_FIELD
    m = 3 * x * x % P_FIELD
    x3 = (m * m - 2 * s_) % P_FIELD
    return (x3, (m * (s_ - x3) - 8 * yy * yy) % P_FIELD,
            2 * y * z % P_FIELD)


def _jac_add_affine(pt, q):
    """Jacobian pt + affine q (madd-2007-bl)."""
    if pt is None:
        return (q[0], q[1], 1)
    x1, y1, z1 = pt
    z1z1 = z1 * z1 % P_FIELD
    u2 = q[0] * z1z1 % P_FIELD
    s2 = q[1] * z1 % P_FIELD * z1z1 % P_FIELD
    h = (u2 - x1) % P_FIELD
    if h == 0:
        if (s2 - y1) % P_FIELD == 0:
            return _jac_double(pt)
        return None
    hh = h * h % P_FIELD
    i_ = 4 * hh % P_FIELD
    j_ = h * i_ % P_FIELD
    r_ = 2 * (s2 - y1) % P_FIELD
    v_ = x1 * i_ % P_FIELD
    x3 = (r_ * r_ - j_ - 2 * v_) % P_FIELD
    y3 = (r_ * (v_ - x3) - 2 * y1 * j_) % P_FIELD
    z3 = 2 * z1 * h % P_FIELD
    return (x3, y3, z3)


def fast_mul(k):
    k %= N
    if k == 0:
        return None
    result = None
    for shift in range(252, -1, -4):
        if result is not None:
            for _ in range(4):
                result = _jac_double(result)
        nibble = (k >> shift) & 0xF
        if nibble:
            result = _jac_add_affine(result, _TABLE[nibble])
    if result is None:
        return None
    x, y, z = result
    zi = pow(z, -1, P_FIELD)
    zi2 = zi * zi % P_FIELD
    return (x * zi2 % P_FIELD, y * zi2 % P_FIELD * zi % P_FIELD)

# -------------------------------------------------------------- controls

def controls(raw, body_b64, checksum, crc_ok, packets, subsets, fields):
    # Transcription / headline anchors (seats 002/003).
    assert [r["index"] for r in ROWS] == list(range(1, 257))
    assert all(r["arm"] == ("A" if r["index"] % 2 == 1 else "B")
               for r in ROWS)
    assert HEADER == 39
    assert S_BYTES == [0x5B, 0x89, 0x0B, 0x29, 0x2B,
                       0xA1, 0xAB, 0xD9, 0xB1]
    assert SEL == [11, 41, 43, 91, 137, 161, 171, 177, 217]
    assert low_stream(SEL, "full") == HEADLINE_BODY
    # H is on-curve with prefix 03 (community point, seat 003).
    oracle.decompress(bytes([3]) + HEADLINE_BODY)
    # Selector pipeline control: s bytes through the selector path in
    # skip-zero mode, sorted order, full encoding reproduce H exactly.
    pos = selector_positions(bytes(S_BYTES), "skip_zero")
    assert sorted(pos) == SEL
    assert low_stream(sorted(pos), "full") == HEADLINE_BODY
    # Base64 validator: accepts canonical, rejects the trap shapes.
    assert b64_decode_strict("QQ==") == b"A"
    assert b64_decode_strict("QUI=") == b"AB"
    for bad in ("QQ", "QQQ", "Q===", "Q=Q=", "QQ==QQ==", "QR==",
                "QUJ$", "QUI", ""):
        if bad == "":
            assert b64_decode_strict(bad) == b""
            continue
        try:
            b64_decode_strict(bad)
        except ValueError:
            pass
        else:
            raise AssertionError("validator accepted %r" % bad)
    # Armor: decodes, CRC24 checksum verifies, sizes as seat 007.
    assert len(body_b64) % 4 == 0 and "=" not in body_b64
    assert len(raw) == 72, len(raw)
    assert crc_ok, "armor CRC24 mismatch"
    assert checksum == bytes.fromhex("0feb9b")
    # Packet structure (seat 007, hand-decoded; re-derived here).
    assert [p["tag"] for p in packets] == [3, 18]
    assert [len(p["body"]) for p in packets] == [13, 55]
    assert packets[0]["header"] == bytes.fromhex("8c0d")
    assert packets[1]["header"] == bytes.fromhex("d237")
    assert fields["skesk_version"] == 4
    assert fields["cipher_algo"] == 9      # AES-256
    assert fields["s2k_type"] == 3         # iterated + salted
    assert fields["hash_algo"] == 10       # SHA-512
    assert fields["salt"] == bytes.fromhex("5708258122f19519")
    assert fields["count_octet"] == b"\xff"
    assert fields["count_value"] == 65011712
    assert fields["esk_len"] == 0
    assert fields["seipd_version"] == 1
    assert fields["ciphertext_len"] == 54
    assert len(subsets) == 25
    assert all(len(data) > 0 for _name, data in subsets)
    # Pad identity control: zero IV pad leaves H unchanged.
    zero = dict(subsets)["zero_iv16"]
    assert bytes(b ^ p for b, p in zip(HEADLINE_BODY, tile32(zero))) \
        == HEADLINE_BODY
    # Fast mul agrees with the oracle reference.
    for k in (1, 2, 3, 15, 16, 255, 256, S_REAL, R_REAL, N - 1):
        assert fast_mul(k) == oracle.mul_jac(k), k
    assert fast_mul(1) == oracle.G
    assert not oracle.is_hit(1)
    print("control_ok=True armor_raw_len=%d crc24_ok=%s packets=%s "
          "salt=%s count_octets=%d ct_len=%d subsets=%d"
          % (len(raw), crc_ok,
             [(p["tag"], len(p["body"])) for p in packets],
             fields["salt"].hex(), fields["count_value"],
             fields["ciphertext_len"], len(subsets)))

# ------------------------------------------------------------------ main

def main():
    started = time.time()
    raw, body_b64, checksum, crc_ok = armor_decode(PUZZLE["pgp_message"])
    packets = parse_packets(raw)
    subsets, fields = build_subsets(raw, body_b64, checksum, packets)
    controls(raw, body_b64, checksum, crc_ok, packets, subsets, fields)
    print("subsets " + " ".join("%s=%d" % (name, len(data))
                                for name, data in subsets))
    bases, arma_full_len = build_bases()
    print("bases=%d arma_full_stream_len=%d" % (len(bases), arma_full_len))

    family_selector(subsets)
    family_pad(subsets, bases)
    family_direct(subsets)

    per_family_unique = {}
    for fam in CANDIDATES.values():
        per_family_unique[fam] = per_family_unique.get(fam, 0) + 1
    for fam in sorted(GENERATED):
        print("family " + fam
              + " generated=" + str(GENERATED[fam])
              + " unique=" + str(per_family_unique.get(fam, 0)))

    hits_k = 0
    hits_d = 0
    hit_families = []
    muls = 0
    for scalar, fam in CANDIDATES.items():
        point = fast_mul(scalar)
        muls += 1
        if point is None:
            continue
        if point[0] % N == R_REAL:
            hits_k += 1
            hit_families.append(fam)
        if oracle.compress(point) == oracle.TARGET_PUBKEY:
            hits_d += 1
            hit_families.append(fam)
    hits = hits_k + hits_d
    print("generated=" + str(sum(GENERATED.values()))
          + " unique=" + str(len(CANDIDATES))
          + " skipped_range=" + str(SKIPPED_RANGE[0])
          + " skipped_empty_streams=" + str(SKIPPED_EMPTY[0])
          + " oracle_muls=" + str(muls)
          + " hits_k=" + str(hits_k)
          + " hits_d=" + str(hits_d)
          + " hits=" + str(hits))
    if hits:
        print("HIT count=" + str(hits)
              + " families=" + ",".join(sorted(set(hit_families))))
    print("elapsed_s=" + str(round(time.time() - started, 2)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
