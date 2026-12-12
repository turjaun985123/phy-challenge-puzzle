#!/usr/bin/env python3
"""Seat 158 -- PNG encoder fingerprint re-encode test (Batch 16).

Mission (seat 150 ranking, item 8; the re-encode route seat 069
named as its residual): decode assets/puzzle.png with the stdlib
only, re-encode the decoded scanlines under named filter policies
and named zlib parameterizations, and census chunking, filter
choices and the zlib header against the actual file.  This is a
fingerprint / measurement seat, transcription-independent.

Entering proven facts (ANALYSIS.md, seats 063/064/069, CI):
IHDR 2048x2048 RGBA8 non-interlaced; chunks = IHDR + 412 IDAT +
IEND only; every scanline filter type 2 (Up).  This seat VERIFIES
those facts and prints match/mismatch; it does not assert them
brittly and does not assume them in the decode (colour type, bit
depth, interlace, chunk inventory and filter distribution are all
read from the file and printed; the scanline machinery is general
over colour types, bit depths and Adam7 passes).  Asserts fire
only on spec / recorded-artifact facts: sha256 vs data/puzzle.json,
PNG signature, chunk CRCs, IHDR first, dimensions vs puzzle.json,
compression/filter methods 0, spec-valid IHDR fields, inflated
length implied by IHDR, filter bytes in 0..4, Adler-32 tail,
decode/re-filter roundtrip identity, synthetic controls, and the
proven oracle anchors.

Filter policies (all at zlib level 6, default strategy, memLevel 8,
wbits 15): fixed0..fixed4 (forced filter type per row) and three
adaptive per-row heuristics over all five filter types, ties to the
lowest type: adaptive_msad (minimum sum of absolute signed filtered
bytes, the libpng-style heuristic), adaptive_minsum (minimum sum of
unsigned filtered bytes), adaptive_entropy (minimum order-0 entropy
bits/byte of the filtered row).  DEFLATE grid on the actual-filter
stream (the inflated stream itself, reconstructed from decoded
pixels and asserted byte-identical): zlib levels 0..9, strategies
FILTERED/HUFFMAN_ONLY/RLE/FIXED at level 6, memLevel 9 at level 6,
and streaming flush models (Z_SYNC_FLUSH every 1/8/32 rows,
Z_FULL_FLUSH every 32 rows, level 6).  Chunking models: fixed-size
IDAT splits of the actual compressed stream at 1024..65536 bytes
and the flush models' output-piece size sequences, each compared
to the actual IDAT size sequence.  At most 27 compressions of the
~16.8 MB inflated stream; elapsed is printed per phase (45 s seat
budget, printed never asserted).

Scalar gate, pre-registered here and in FINDINGS.md:
``residual_channel_gate`` fires iff (a) bytes exist that no encoder
model explains -- trailing bytes after IEND, unused bytes after the
zlib stream, or an ancillary chunk -- or (b) a model whose filter
stream is exactly the actual inflated stream reproduces the actual
compressed length with 1..64 differing bytes (a bounded DEFLATE
residual).  An exact compressed match (0 differing bytes) does NOT
fire: the encoder is reproduced and there is no residual channel.
A large divergence does NOT fire: that is encoder-implementation
noise (different zlib/miniz/libdeflate version or parameters
outside the grid), not a bounded channel.  Chunk-boundary mismatch
alone does NOT fire (seat 069 already window-checked chunk-length
forms; writer buffering explains boundaries).  If the gate fires,
exactly 6 candidate forms of the residual blob are oracle-checked
as k/d/c; otherwise generated=0.  Expected: gate does not fire.

A hit prints HIT + family + role only, never the scalar, never a
WIF.  Deterministic, pure stdlib, exit 0 on a clean negative.
No local execution was performed (CI-only law).
"""
import hashlib
import json
import math
import os
import struct
import sys
import time
import zlib
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
sys.path.insert(0, os.path.join(ROOT, "tools"))
import oracle  # noqa: E402

T0 = time.time()
N = oracle.N
HEADER, R_REAL, S_REAL = oracle.decode_signature()
S_BYTES = list(S_REAL.to_bytes(9, "big"))
SEL = sorted(S_BYTES)
R_POINT = None
Q_POINT = None
SEEN = set()
HITS = 0
MULS = 0
GENERATED = 0

ABS_TABLE = bytes(min(i, 256 - i) for i in range(256))
CHANNELS = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}
GATE_MAX_DIFF = 64


def elapsed():
    return time.time() - T0


# ---------------------------------------------------------- SWAR helpers
# Bytewise (mod 256) row arithmetic on little-endian packed ints,
# after seat 016.  Avg/Paeth predictors use 16-bit lanes so lane
# sums/differences cannot carry or borrow across lanes; every SWAR
# path is asserted against a naive loop on synthetic rows and on
# sampled actual rows before its output is trusted.

_MASKS = {}


def masks(rowbytes):
    if rowbytes not in _MASKS:
        _MASKS[rowbytes] = (
            int.from_bytes(b"\x7f" * rowbytes, "little"),
            int.from_bytes(b"\x80" * rowbytes, "little"),
            (1 << (8 * rowbytes)) - 1,
            int.from_bytes(b"\x01" * rowbytes, "little"),
            int.from_bytes(b"\xff\xff" * rowbytes, "little"),
            int.from_bytes(b"\x00\x40" * rowbytes, "little"),
            int.from_bytes(b"\x00\x80" * rowbytes, "little"),
            int.from_bytes(b"\x00\xc0" * rowbytes, "little"),
            int.from_bytes(b"\xff\x00" * rowbytes, "little"),
        )
    return _MASKS[rowbytes]


def add_bytes(x, y, rowbytes):
    m7, m80, _full, _ones, _f16, _b14, _b15, _c0, _low = masks(rowbytes)
    return ((x & m7) + (y & m7)) ^ ((x ^ y) & m80)


def sub_bytes(x, y, rowbytes):
    _m7, _m80, full, ones, _f16, _b14, _b15, _c0, _low = masks(rowbytes)
    neg_y = add_bytes(full ^ y, ones, rowbytes)
    return add_bytes(x, neg_y, rowbytes)


def expand_lanes(row):
    buf = bytearray(2 * len(row))
    buf[0::2] = row
    return int.from_bytes(buf, "little")


def sign_mask(signbits):
    """Expand per-lane 0x4000 sign bits to 0xFFFF lane masks."""
    m = signbits >> 14
    m |= m << 1
    m |= m << 2
    m |= m << 4
    m |= m << 8
    return m


def lane_abs(biased, rowbytes):
    """|value| lanes from lanes holding value + 0x4000, |value|<=510.

    Branch expressions carry a +0x8000 guard so no lane borrows or
    carries into its neighbour before masking.
    """
    _m7, _m80, _full, _ones, full16, b14, b15, c0, _low = masks(rowbytes)
    ge = sign_mask(biased & b14)
    picked = ((biased + b14) & ge) | ((c0 - biased) & (full16 ^ ge))
    return picked - b15


def lane_le(x, y, rowbytes):
    """0xFFFF lane mask where lane x <= lane y (lanes <= 510)."""
    _m7, _m80, _full, _ones, full16, b14, _b15, _c0, _low = masks(rowbytes)
    diff = x + b14 - y
    gt = sign_mask((diff - (b14 >> 14)) & b14)
    return full16 ^ gt


def avg_predictor(cur, prev, bpp):
    rowbytes = len(cur)
    _m7, _m80, _full, _ones, _f16, _b14, _b15, _c0, low = masks(rowbytes)
    left = b"\x00" * bpp + cur[:rowbytes - bpp]
    lanes = (expand_lanes(left) + expand_lanes(prev)) >> 1
    return (lanes & low).to_bytes(2 * rowbytes, "little")[0::2]


def paeth_predictor(cur, prev, bpp):
    rowbytes = len(cur)
    _m7, _m80, _full, _ones, full16, b14, _b15, _c0, _low = masks(rowbytes)
    a_row = b"\x00" * bpp + cur[:rowbytes - bpp]
    c_row = b"\x00" * bpp + prev[:rowbytes - bpp]
    a = expand_lanes(a_row)
    b = expand_lanes(prev)
    c = expand_lanes(c_row)
    pa = lane_abs(b + b14 - c, rowbytes)
    pb = lane_abs(a + b14 - c, rowbytes)
    pc = lane_abs(a + b + b14 - 2 * c, rowbytes)
    ma = lane_le(pa, pb, rowbytes) & lane_le(pa, pc, rowbytes)
    mb = (full16 ^ ma) & lane_le(pb, pc, rowbytes)
    mc = full16 ^ ma ^ mb
    lanes = (a & ma) | (b & mb) | (c & mc)
    return lanes.to_bytes(2 * rowbytes, "little")[0::2]


def paeth_predictor_naive(cur, prev, bpp):
    out = bytearray(len(cur))
    for i in range(len(cur)):
        a = cur[i - bpp] if i >= bpp else 0
        b = prev[i]
        c = prev[i - bpp] if i >= bpp else 0
        p = a + b - c
        pa = abs(p - a)
        pb = abs(p - b)
        pc = abs(p - c)
        if pa <= pb and pa <= pc:
            out[i] = a
        elif pb <= pc:
            out[i] = b
        else:
            out[i] = c
    return bytes(out)


def avg_predictor_naive(cur, prev, bpp):
    out = bytearray(len(cur))
    for i in range(len(cur)):
        a = cur[i - bpp] if i >= bpp else 0
        out[i] = (a + prev[i]) >> 1
    return bytes(out)


def filter_row(ftype, cur, prev, bpp):
    rowbytes = len(cur)
    if ftype == 0:
        return bytes(cur)
    x = int.from_bytes(cur, "little")
    if ftype == 1:
        _m7, _m80, full, _o, _f, _b, _b5, _c, _l = masks(rowbytes)
        left = (x << (8 * bpp)) & full
        return sub_bytes(x, left, rowbytes).to_bytes(rowbytes, "little")
    if ftype == 2:
        y = int.from_bytes(prev, "little")
        return sub_bytes(x, y, rowbytes).to_bytes(rowbytes, "little")
    if ftype == 3:
        pred = avg_predictor(cur, prev, bpp)
    else:
        pred = paeth_predictor(cur, prev, bpp)
    y = int.from_bytes(pred, "little")
    return sub_bytes(x, y, rowbytes).to_bytes(rowbytes, "little")


def unfilter_row(ftype, line, prev, bpp):
    rowbytes = len(line)
    if ftype == 0:
        return bytearray(line)
    if ftype == 2:
        x = add_bytes(int.from_bytes(line, "little"),
                      int.from_bytes(prev, "little"), rowbytes)
        return bytearray(x.to_bytes(rowbytes, "little"))
    if ftype == 1:
        _m7, _m80, full, _o, _f, _b, _b5, _c, _l = masks(rowbytes)
        x = int.from_bytes(line, "little")
        shift = bpp
        while shift < rowbytes:
            x = add_bytes(x, (x << (8 * shift)) & full, rowbytes)
            shift *= 2
        return bytearray(x.to_bytes(rowbytes, "little"))
    cur = bytearray(rowbytes)
    if ftype == 3:
        for i in range(rowbytes):
            a = cur[i - bpp] if i >= bpp else 0
            cur[i] = (line[i] + ((a + prev[i]) >> 1)) & 255
        return cur
    assert ftype == 4, "filter byte outside 0..4"
    for i in range(rowbytes):
        a = cur[i - bpp] if i >= bpp else 0
        b = prev[i]
        c = prev[i - bpp] if i >= bpp else 0
        p = a + b - c
        pa = abs(p - a)
        pb = abs(p - b)
        pc = abs(p - c)
        if pa <= pb and pa <= pc:
            pred = a
        elif pb <= pc:
            pred = b
        else:
            pred = c
        cur[i] = (line[i] + pred) & 255
    return cur


# ------------------------------------------------------------- scoring

def row_scores(filtered):
    """(msad, unsigned sum, order-0 entropy bits/byte) of one row."""
    msad = sum(filtered.translate(ABS_TABLE))
    unsigned = sum(filtered)
    n = len(filtered)
    entropy = math.log2(n) - sum(
        count * math.log2(count) for count in Counter(filtered).values()
    ) / n
    return msad, unsigned, entropy


def stream_diff(model, actual):
    """(diff bytes in overlap, common prefix, common suffix, xor)."""
    n = min(len(model), len(actual))
    if n == 0:
        return 0, 0, 0, b""
    xor = (int.from_bytes(model[:n], "little")
           ^ int.from_bytes(actual[:n], "little")).to_bytes(n, "little")
    diff = n - xor.count(0)
    if diff == 0:
        return 0, n, n, xor
    prefix = n - len(xor.lstrip(b"\x00"))
    suffix = n - len(xor.rstrip(b"\x00"))
    return diff, prefix, suffix, xor


def zlib_header_fields(stream):
    assert len(stream) >= 2
    cmf, flg = stream[0], stream[1]
    return {
        "cmf": cmf, "flg": flg, "cm": cmf & 15, "cinfo": cmf >> 4,
        "fcheck_ok": (cmf * 256 + flg) % 31 == 0,
        "fdict": (flg >> 5) & 1, "flevel": flg >> 6,
    }


def gate_fires(trailing_len, unused_len, ancillary_count,
               filter_exact_len_equal, filter_exact_diff):
    if trailing_len > 0 or unused_len > 0 or ancillary_count > 0:
        return True
    return bool(filter_exact_len_equal
                and filter_exact_diff is not None
                and 1 <= filter_exact_diff <= GATE_MAX_DIFF)


def split_sizes(total, size):
    sizes = []
    remaining = total
    while remaining > size:
        sizes.append(size)
        remaining -= size
    if remaining > 0:
        sizes.append(remaining)
    return sizes


def tile32(blob):
    assert blob
    return (blob * (32 // len(blob) + 1))[:32]


def check_candidate(family, value):
    global HITS, MULS, GENERATED
    GENERATED += 1
    value %= N
    if value == 0 or value in SEEN:
        return
    SEEN.add(value)
    MULS += 2
    point = oracle.mul_jac(value)
    is_k = point is not None and (point[0] % N) == R_REAL
    is_d = point is not None and oracle.compress(point) == \
        oracle.TARGET_PUBKEY
    c_point = oracle.mul_jac(value, R_POINT)
    is_c = c_point is not None and c_point == Q_POINT
    for role, flag in (("k", is_k), ("d", is_d), ("c", is_c)):
        if flag:
            HITS += 1
            print("HIT family=%s role=%s" % (family, role))


# ---------------------------------------------------- anchors / controls

def anchors_and_controls():
    global R_POINT, Q_POINT
    assert HEADER == 39
    assert bytes(S_BYTES).hex() == "5b890b292ba1abd9b1"
    assert all(b % 2 == 1 for b in S_BYTES)
    assert SEL == [11, 41, 43, 91, 137, 161, 171, 177, 217]
    assert oracle.compress(oracle.mul_jac(1)) == bytes.fromhex(
        "0279be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798")
    R_POINT = oracle.decompress(bytes([2]) + R_REAL.to_bytes(32, "big"))
    assert R_POINT[0] == R_REAL
    Q_POINT = oracle.decompress(oracle.TARGET_PUBKEY)
    assert oracle.compress(Q_POINT) == oracle.TARGET_PUBKEY

    # SWAR / filter controls on deterministic synthetic rows,
    # including 0/255 edges, at several bytes-per-pixel values.
    for bpp in (1, 3, 4):
        for seed in (0, 1, 7):
            width = 61
            cur = bytes((i * 37 + seed * 91 + (255 if i % 17 == 0 else 0))
                        % 256 for i in range(width * bpp))
            prev = bytes((i * 53 + seed * 29 + (255 if i % 13 == 0 else 0))
                         % 256 for i in range(width * bpp))
            assert paeth_predictor(cur, prev, bpp) == \
                paeth_predictor_naive(cur, prev, bpp)
            assert avg_predictor(cur, prev, bpp) == \
                avg_predictor_naive(cur, prev, bpp)
            for ftype in range(5):
                filtered = filter_row(ftype, cur, prev, bpp)
                assert bytes(unfilter_row(ftype, filtered, prev, bpp)) == cur
    # First-row predictors: prev all zero, Paeth predicts Sub's left
    # only where that wins; roundtrip already covers it via prev=0.
    cur = bytes((i * 41 + 3) % 256 for i in range(64))
    zero = bytes(64)
    for ftype in range(5):
        filtered = filter_row(ftype, cur, zero, 4)
        assert bytes(unfilter_row(ftype, filtered, zero, 4)) == cur
    assert paeth_predictor(cur, zero, 4) == \
        paeth_predictor_naive(cur, zero, 4)

    assert row_scores(bytes([0, 1, 127, 128, 255]))[0] == 257
    assert row_scores(bytes([0, 1, 127, 128, 255]))[1] == 511
    assert abs(row_scores(b"\x07" * 64)[2]) < 1e-12
    diff, prefix, suffix, _xor = stream_diff(b"abcXef", b"abcYef")
    assert (diff, prefix, suffix) == (1, 3, 2)
    assert stream_diff(b"same", b"same")[:3] == (0, 4, 4)
    assert split_sizes(10, 4) == [4, 4, 2]
    assert split_sizes(8, 4) == [4, 4]
    fields = zlib_header_fields(zlib.compress(b"hello" * 100, 6))
    assert fields["cm"] == 8 and fields["fcheck_ok"] and \
        fields["fdict"] == 0
    assert gate_fires(1, 0, 0, False, None)
    assert gate_fires(0, 0, 1, False, None)
    assert gate_fires(0, 0, 0, True, 64)
    assert not gate_fires(0, 0, 0, True, 0)
    assert not gate_fires(0, 0, 0, True, 65)
    assert not gate_fires(0, 0, 0, False, 3)
    print("anchor_ok=True controls_ok=True sel=%s zlib_version=%s "
          "zlib_runtime=%s python=%s"
          % (",".join(str(p) for p in SEL), zlib.ZLIB_VERSION,
             zlib.ZLIB_RUNTIME_VERSION, sys.version.split()[0]))


# ------------------------------------------------------------------ PNG

def parse_png():
    with open(os.path.join(ROOT, "assets", "puzzle.png"), "rb") as fh:
        data = fh.read()
    with open(os.path.join(ROOT, "data", "puzzle.json"),
              encoding="utf-8") as fh:
        meta = json.load(fh)
    assert hashlib.sha256(data).hexdigest() == meta["image"]["sha256"], \
        "png sha256 mismatch"
    assert data[:8] == b"\x89PNG\r\n\x1a\n", "bad PNG signature"
    chunks = []
    idat = bytearray()
    idat_sizes = []
    ancillary = []
    ihdr = None
    trailing = None
    pos = 8
    while pos + 8 <= len(data):
        length = struct.unpack(">I", data[pos:pos + 4])[0]
        ctype = data[pos + 4:pos + 8]
        payload = data[pos + 8:pos + 8 + length]
        assert len(payload) == length, "truncated chunk"
        assert pos + 12 + length <= len(data), "truncated chunk crc"
        crc_stored = struct.unpack(
            ">I", data[pos + 8 + length:pos + 12 + length])[0]
        assert (zlib.crc32(ctype + payload) & 0xFFFFFFFF) == crc_stored, \
            "chunk CRC mismatch"
        chunks.append((ctype, pos + 8, length))
        if ctype == b"IHDR":
            assert ihdr is None and length == 13
            ihdr = struct.unpack(">IIBBBBB", payload)
        elif ctype == b"IDAT":
            idat_sizes.append(length)
            idat += payload
        elif ctype != b"IEND":
            ancillary.append((ctype, payload))
        pos += 12 + length
        if ctype == b"IEND":
            trailing = len(data) - pos
            break
    assert ihdr is not None and chunks and chunks[0][0] == b"IHDR"
    assert idat_sizes, "no IDAT"
    assert trailing is not None, "no IEND"
    width, height, bit_depth, color_type, comp, filt, interlace = ihdr
    assert (width, height) == (meta["image"]["width"],
                               meta["image"]["height"])
    assert comp == 0 and filt == 0, "bad compression/filter method"
    assert color_type in CHANNELS, "bad colour type"
    assert bit_depth in (1, 2, 4, 8, 16), "bad bit depth"
    assert interlace in (0, 1), "bad interlace method"

    type_names = [c[0].decode("latin1") for c in chunks]
    structure_069 = type_names == ["IHDR"] + ["IDAT"] * 412 + ["IEND"]
    print("png_bytes=%d sha256_ok=True chunks=%d trailing_bytes=%d "
          "structure_matches_069=%s"
          % (len(data), len(chunks), trailing, structure_069))
    print("chunk_types=%s" % sorted(Counter(type_names).items()))
    for ctype, data_off, length in chunks:
        if ctype not in (b"IDAT",):
            print("non_idat_chunk kind=%s data_offset=%d length=%d"
                  % (ctype.decode("latin1"), data_off, length))
    print("ihdr width=%d height=%d bit_depth=%d color_type=%d "
          "compression=%d filter_method=%d interlace=%d"
          % (width, height, bit_depth, color_type, comp, filt, interlace))
    sizes_sorted = sorted(idat_sizes)
    size_counts = Counter(idat_sizes)
    gcd = 0
    for size in idat_sizes:
        gcd = math.gcd(gcd, size)
    print("idat_chunks=%d idat_total_bytes=%d idat_chunk_min=%d "
          "idat_chunk_median=%d idat_chunk_max=%d distinct_sizes=%d "
          "size_gcd=%d all_but_last_equal=%s last_size=%d"
          % (len(idat_sizes), len(idat), sizes_sorted[0],
             sizes_sorted[len(sizes_sorted) // 2], sizes_sorted[-1],
             len(size_counts), gcd,
             len(set(idat_sizes[:-1])) == 1, idat_sizes[-1]))
    print("idat_size_top=%s first_sizes=%s last_sizes=%s "
          "size_sequence_sha256=%s"
          % (size_counts.most_common(8), idat_sizes[:8], idat_sizes[-8:],
             hashlib.sha256(
                 b"".join(struct.pack(">I", s) for s in idat_sizes)
             ).hexdigest()))
    trailing_bytes = data[len(data) - trailing:] if trailing else b""
    return ihdr, bytes(idat), idat_sizes, ancillary, trailing_bytes


def pass_geometry(width, height, interlace):
    if interlace == 0:
        return [(width, height)]
    passes = []
    for x0, y0, dx, dy in ((0, 0, 8, 8), (4, 0, 8, 8), (0, 4, 4, 8),
                           (2, 0, 4, 4), (0, 2, 2, 4), (1, 0, 2, 2),
                           (0, 1, 1, 2)):
        pw = (width - x0 + dx - 1) // dx if width > x0 else 0
        ph = (height - y0 + dy - 1) // dy if height > y0 else 0
        if pw and ph:
            passes.append((pw, ph))
    return passes


def decode(ihdr, idat):
    """Return (raw inflated, rows, prevs, actual filters, bpp, unused).

    rows/prevs are decoded scanline bytes in pass order; prev is the
    previous decoded row of the same pass or zeros.  Returns None
    for raw if a preset dictionary blocks stdlib inflation.
    """
    width, height, bit_depth, color_type, _c, _f, interlace = ihdr
    channels = CHANNELS[color_type]
    bpp = max(1, (channels * bit_depth + 7) // 8)
    passes = pass_geometry(width, height, interlace)
    expected = 0
    geometry = []
    for pw, ph in passes:
        rowbytes = (pw * channels * bit_depth + 7) // 8
        geometry.append((pw, ph, rowbytes))
        expected += ph * (1 + rowbytes)
    fields = zlib_header_fields(idat)
    print("zlib_header cmf=%02x flg=%02x cm=%d cinfo=%d fcheck_ok=%s "
          "fdict=%d flevel=%d first16=%s"
          % (fields["cmf"], fields["flg"], fields["cm"], fields["cinfo"],
             fields["fcheck_ok"], fields["fdict"], fields["flevel"],
             idat[:16].hex()))
    assert fields["cm"] == 8 and fields["fcheck_ok"], "bad zlib header"
    if fields["fdict"]:
        print("decode_blocked_fdict=True dictid=%s" % idat[2:6].hex())
        return None, [], [], [], bpp, b""
    decomp = zlib.decompressobj()
    raw = decomp.decompress(idat)
    raw += decomp.flush()
    assert decomp.eof, "zlib stream did not reach end-of-stream"
    assert len(raw) == expected, "inflated length != IHDR-implied length"
    consumed = len(idat) - len(decomp.unused_data)
    adler_tail = struct.unpack(">I", idat[consumed - 4:consumed])[0]
    assert adler_tail == zlib.adler32(raw) & 0xFFFFFFFF, "Adler mismatch"
    print("inflated_bytes=%d expected_bytes=%d unused_bytes=%d "
          "adler_ok=True compression_ratio=%.4f passes=%s bpp=%d"
          % (len(raw), expected, len(decomp.unused_data),
             len(raw) / float(len(idat)), geometry, bpp))
    rows = []
    prevs = []
    filters = []
    pos = 0
    for _pw, ph, rowbytes in geometry:
        prev = bytes(rowbytes)
        for _y in range(ph):
            ftype = raw[pos]
            assert 0 <= ftype <= 4, "filter byte outside 0..4"
            line = raw[pos + 1:pos + 1 + rowbytes]
            pos += 1 + rowbytes
            cur = bytes(unfilter_row(ftype, line, prev, bpp))
            rows.append(cur)
            prevs.append(prev)
            filters.append(ftype)
            prev = cur
    assert pos == len(raw)
    dist = Counter(filters)
    print("filter_census scanlines=%d distribution=%s distinct=%d "
          "first_filter=%d constant_filter=%s matches_069_all_up=%s"
          % (len(filters), sorted(dist.items()), len(dist), filters[0],
             filters[0] if len(dist) == 1 else None,
             len(dist) == 1 and filters[0] == 2))
    return raw, rows, prevs, filters, bpp, decomp.unused_data


# ------------------------------------------------------- policy streams

def build_policy_streams(rows, prevs, filters, bpp, raw):
    """Fixed + adaptive filtered streams; per-policy census printed."""
    fixed = [bytearray() for _ in range(5)]
    scores = []  # per row: [(msad, unsigned, entropy) x 5]
    for idx in range(len(rows)):
        cur, prev = rows[idx], prevs[idx]
        row_score = []
        for ftype in range(5):
            filtered = filter_row(ftype, cur, prev, bpp)
            if idx < 8 or idx % 256 == 0:
                if ftype == 3:
                    assert filtered == sub_bytes(
                        int.from_bytes(cur, "little"),
                        int.from_bytes(avg_predictor_naive(cur, prev, bpp),
                                       "little"),
                        len(cur)).to_bytes(len(cur), "little")
                if ftype == 4:
                    assert filtered == sub_bytes(
                        int.from_bytes(cur, "little"),
                        int.from_bytes(paeth_predictor_naive(cur, prev, bpp),
                                       "little"),
                        len(cur)).to_bytes(len(cur), "little")
            fixed[ftype].append(ftype)
            fixed[ftype] += filtered
            row_score.append(row_scores(filtered))
        scores.append(row_score)
    fixed = [bytes(stream) for stream in fixed]
    for stream in fixed:
        assert len(stream) == len(raw)

    # Actual-filter stream reconstructed from decoded pixels must
    # reproduce the inflated stream byte for byte (roundtrip proof).
    stride = [len(rows[i]) + 1 for i in range(len(rows))]
    offsets = []
    pos = 0
    for step in stride:
        offsets.append(pos)
        pos += step
    rebuilt = bytearray()
    for idx in range(len(rows)):
        start = offsets[idx]
        rebuilt += fixed[filters[idx]][start:start + stride[idx]]
    assert bytes(rebuilt) == raw, "re-filter roundtrip mismatch"
    print("actual_stream_reconstructed_equal=True elapsed=%.2fs" % elapsed())

    policies = {}
    for ftype in range(5):
        policies["fixed%d" % ftype] = (fixed[ftype], [ftype] * len(rows))
    for name, score_idx in (("adaptive_msad", 0),
                            ("adaptive_minsum", 1),
                            ("adaptive_entropy", 2)):
        chosen = []
        stream = bytearray()
        for idx in range(len(rows)):
            best = min(range(5),
                       key=lambda f: (scores[idx][f][score_idx], f))
            chosen.append(best)
            start = offsets[idx]
            stream += fixed[best][start:start + stride[idx]]
        policies[name] = (bytes(stream), chosen)

    actual_totals = [0, 0, 0.0]
    excess_rows = [0, 0, 0]
    excess_total = [0, 0, 0.0]
    for idx in range(len(rows)):
        for score_idx in range(3):
            actual = scores[idx][filters[idx]][score_idx]
            best = min(scores[idx][f][score_idx] for f in range(5))
            actual_totals[score_idx] += actual
            if actual > best:
                excess_rows[score_idx] += 1
                excess_total[score_idx] += actual - best
    print("actual_filter_scores msad_total=%d unsigned_total=%d "
          "entropy_total=%.2f rows_worse_than_best_msad=%d "
          "msad_excess=%d rows_worse_than_best_minsum=%d "
          "minsum_excess=%d rows_worse_than_best_entropy=%d "
          "entropy_excess=%.2f"
          % (actual_totals[0], actual_totals[1], actual_totals[2],
             excess_rows[0], excess_total[0], excess_rows[1],
             excess_total[1], excess_rows[2], excess_total[2]))
    for name in sorted(policies):
        _stream, chosen = policies[name]
        agree = sum(1 for i in range(len(rows)) if chosen[i] == filters[i])
        totals = [0, 0, 0.0]
        for idx in range(len(rows)):
            for score_idx in range(3):
                totals[score_idx] += scores[idx][chosen[idx]][score_idx]
        print("policy=%s filter_distribution=%s agree_with_actual=%d/%d "
              "msad_total=%d unsigned_total=%d entropy_total=%.2f"
              % (name, sorted(Counter(chosen).items()), agree, len(rows),
                 totals[0], totals[1], totals[2]))
    return policies


# ----------------------------------------------------- compression grid

class Grid(object):
    def __init__(self, actual_idat, actual_sizes):
        self.actual = actual_idat
        self.actual_sizes = actual_sizes
        self.done = {}
        self.models = []
        self.exact = []
        self.nearest = None
        self.filter_exact_best = None
        self.gate_residual = None

    def run(self, name, stream, level=6, strategy=zlib.Z_DEFAULT_STRATEGY,
            mem_level=8, flush_rows=0, flush_mode=None,
            filter_exact=False, row_bounds=None):
        key = (hashlib.sha256(stream).hexdigest(), level, strategy,
               mem_level, flush_rows, flush_mode)
        if key in self.done:
            print("model=%s reused=%s" % (name, self.done[key]))
            return self.done[key]
        comp = zlib.compressobj(level, zlib.DEFLATED, 15, mem_level,
                                strategy)
        pieces = []
        if flush_rows:
            assert row_bounds is not None
            start = 0
            for idx, end in enumerate(row_bounds):
                pieces.append(comp.compress(stream[start:end]))
                start = end
                if (idx + 1) % flush_rows == 0 and idx + 1 < len(row_bounds):
                    pieces.append(comp.flush(flush_mode))
            pieces.append(comp.flush(zlib.Z_FINISH))
        else:
            pieces.append(comp.compress(stream))
            pieces.append(comp.flush(zlib.Z_FINISH))
        model = b"".join(pieces)
        piece_sizes = [len(p) for p in pieces if len(p) > 0]
        diff, prefix, suffix, xor = stream_diff(model, self.actual)
        fields = zlib_header_fields(model)
        exact = model == self.actual
        record = {
            "name": name, "len": len(model), "diff": diff,
            "prefix": prefix, "suffix": suffix, "exact": exact,
            "filter_exact": filter_exact,
            "piece_sizes": piece_sizes if flush_rows else None,
        }
        self.models.append(record)
        self.done[key] = name
        if exact:
            self.exact.append(name)
        score = diff + abs(len(model) - len(self.actual))
        if self.nearest is None or score < self.nearest[0]:
            self.nearest = (score, name, diff, prefix, len(model))
        if filter_exact:
            cand = (diff, len(model) == len(self.actual), name)
            if self.filter_exact_best is None or \
                    cand[0] < self.filter_exact_best[0]:
                self.filter_exact_best = cand
            if len(model) == len(self.actual) and \
                    1 <= diff <= GATE_MAX_DIFF:
                self.gate_residual = bytes(
                    model[i] ^ self.actual[i]
                    for i in range(len(model)) if xor[i] != 0)
        print("model=%s level=%d strategy=%d mem_level=%d flush_rows=%d "
              "len=%d len_diff=%+d header=%02x%02x flevel=%d exact=%s "
              "diff_bytes=%d common_prefix=%d common_suffix=%d "
              "adler_tail_equal=%s first8=%s"
              % (name, level, strategy, mem_level, flush_rows, len(model),
                 len(model) - len(self.actual), fields["cmf"],
                 fields["flg"], fields["flevel"], exact, diff, prefix,
                 suffix, model[-4:] == self.actual[-4:],
                 model[:8].hex()))
        return name


def chunking_census(grid, idat_sizes):
    total = sum(idat_sizes)
    for size in (1024, 2048, 4096, 4088, 8192, 16384, 32768, 65536):
        model_sizes = split_sizes(total, size)
        print("chunk_model=split_%d chunks=%d exact_sequence=%s "
              "actual_chunks=%d"
              % (size, len(model_sizes), model_sizes == idat_sizes,
                 len(idat_sizes)))
    for record in grid.models:
        if record["piece_sizes"] is not None:
            sizes = record["piece_sizes"]
            print("chunk_model=flush_pieces:%s chunks=%d "
                  "exact_sequence=%s max_piece=%d actual_chunks=%d"
                  % (record["name"], len(sizes), sizes == idat_sizes,
                     max(sizes) if sizes else 0, len(idat_sizes)))


# ------------------------------------------------------------------ main

def main():
    anchors_and_controls()
    ihdr, idat, idat_sizes, ancillary, trailing = parse_png()
    raw, rows, prevs, filters, bpp, unused = decode(ihdr, idat)
    if raw is None:
        print("fingerprint_verdict=DECODE_BLOCKED_FDICT generated=0 "
              "hits=0 elapsed=%.2fs" % elapsed())
        return
    print("phase=decoded elapsed=%.2fs" % elapsed())
    policies = build_policy_streams(rows, prevs, filters, bpp, raw)
    print("phase=policies elapsed=%.2fs" % elapsed())

    grid = Grid(idat, idat_sizes)
    for name in ("fixed0", "fixed1", "fixed2", "fixed3", "fixed4",
                 "adaptive_msad", "adaptive_minsum", "adaptive_entropy"):
        stream, chosen = policies[name]
        grid.run("policy_" + name + "_z6", stream,
                 filter_exact=(chosen == filters))
    print("phase=policy_compression elapsed=%.2fs" % elapsed())

    row_bounds = []
    pos = 0
    for row in rows:
        pos += len(row) + 1
        row_bounds.append(pos)
    for level in range(10):
        grid.run("actual_filter_z%d" % level, raw, level=level,
                 filter_exact=True)
    for strat_name, strategy in (("filtered", zlib.Z_FILTERED),
                                 ("huffman_only", zlib.Z_HUFFMAN_ONLY),
                                 ("rle", zlib.Z_RLE),
                                 ("fixed", zlib.Z_FIXED)):
        grid.run("actual_filter_z6_" + strat_name, raw, strategy=strategy,
                 filter_exact=True)
    grid.run("actual_filter_z6_memlevel9", raw, mem_level=9,
             filter_exact=True)
    for flush_rows in (1, 8, 32):
        grid.run("actual_filter_z6_syncflush%d" % flush_rows, raw,
                 flush_rows=flush_rows, flush_mode=zlib.Z_SYNC_FLUSH,
                 filter_exact=True, row_bounds=row_bounds)
    grid.run("actual_filter_z6_fullflush32", raw, flush_rows=32,
             flush_mode=zlib.Z_FULL_FLUSH, filter_exact=True,
             row_bounds=row_bounds)
    print("phase=deflate_grid models=%d elapsed=%.2fs"
          % (len(grid.models), elapsed()))
    chunking_census(grid, idat_sizes)

    best_diff, best_len_equal, best_name = grid.filter_exact_best
    print("exact_models=%s nearest_model=%s nearest_diff_bytes=%d "
          "nearest_common_prefix=%d nearest_len=%d "
          "filter_exact_best=%s filter_exact_best_diff=%d "
          "filter_exact_best_len_equal=%s actual_len=%d"
          % (grid.exact, grid.nearest[1], grid.nearest[2],
             grid.nearest[3], grid.nearest[4], best_name, best_diff,
             best_len_equal, len(idat)))

    fired = gate_fires(len(trailing), len(unused), len(ancillary),
                       best_len_equal, best_diff) \
        or grid.gate_residual is not None
    print("gate=residual_channel_gate fired=%s trailing_bytes=%d "
          "unused_bytes=%d ancillary_chunks=%d gate_max_diff=%d"
          % (fired, len(trailing), len(unused), len(ancillary),
             GATE_MAX_DIFF))
    if fired:
        residual = bytearray()
        residual += trailing
        residual += unused
        for _ctype, payload in ancillary:
            residual += payload
        if grid.gate_residual:
            residual += grid.gate_residual
        residual = bytes(residual)
        assert residual
        print("gate_residual_bytes=%d" % len(residual))
        forms = (
            ("residual_tile32", tile32(residual)),
            ("residual_sha256", hashlib.sha256(residual).digest()),
            ("residual_head32", (residual + bytes(32))[:32]),
        )
        for family, blob in forms:
            check_candidate(family + "_big", int.from_bytes(blob, "big"))
            check_candidate(family + "_little",
                            int.from_bytes(blob, "little"))
    print("generated=%d unique=%d hits=%d muls=%d"
          % (GENERATED, len(SEEN), HITS, MULS))

    constant = len(set(filters)) == 1
    adaptive_agree = {}
    for name in ("adaptive_msad", "adaptive_minsum", "adaptive_entropy"):
        chosen = policies[name][1]
        adaptive_agree[name] = sum(
            1 for i in range(len(rows)) if chosen[i] == filters[i])
    if grid.exact:
        verdict = "EXACT_ZLIB_REPRODUCED_BY_" + "+".join(grid.exact)
    elif constant and all(v < len(rows) for v in adaptive_agree.values()):
        verdict = ("FORCED_FILTER_%d_DEFLATE_NOT_REPRODUCED_IN_GRID"
                   % filters[0])
    elif any(v == len(rows) for v in adaptive_agree.values()):
        verdict = "ADAPTIVE_FILTER_MATCH_DEFLATE_NOT_REPRODUCED_IN_GRID"
    else:
        verdict = "NO_MODEL_MATCHES_FILTER_OR_DEFLATE"
    print("adaptive_agreement=%s" % sorted(adaptive_agree.items()))
    print("fingerprint_verdict=%s" % verdict)
    print("next_step=%s" % (
        "encoder parameter class identified; chunking census above "
        "decides whether writer buffering is also reproduced; no "
        "residual channel unless gate fired"
        if grid.exact else
        "stdlib zlib grid does not reproduce DEFLATE stream; "
        "author encoder is another implementation/version/parameter "
        "set or forced-filter writer outside grid; no bounded "
        "residual, do not grind IDAT windows (069 dead)"))
    print("elapsed=%.2fs" % elapsed())


if __name__ == "__main__":
    main()
