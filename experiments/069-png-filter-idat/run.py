#!/usr/bin/env python3
"""Seat 069 -- PNG scanline filter-type and IDAT byte streams (Batch 07).

Mission (seat 060 ranking, item 9): per-scanline filter-type bytes
(2048 values for a non-interlaced 2048-row image) and the IDAT
compressed bytes as streams; windows and exact forms, counted,
oracle-checked as k (x(k*G) mod n == r, z-free) and as d
(compress(d*G) == target pubkey) with one mul_jac per unique
candidate. Plus a census: filter distribution, runs, transitions,
block distribution, and the chunk / IDAT / zlib inventory.

Why this is not already dead: seat 010 inventoried chunks and
checked structured file-offset and first-20-chunk head windows;
seats 016/031 decoded pixels (016 counted filters internally while
unfiltering but never read the filter stream as a channel); seat
036 gated font/toolchain models with no signal. The encoder's
per-row filter choices and the compressed byte stream itself have
never been read as candidate streams. Weakest prior in Batch 07,
ranked ninth honestly by seat 060; this seat closes it boundedly.

Bounded by construction: exhaustive 32-byte windows over the whole
IDAT stream would cost (len(IDAT)-31) multiplies -- grinding, not
structure -- so IDAT windows are strided (at most 1024), reversed
(at most 256), little-endian on a subset (at most 256), and at
chunk boundaries (at most 128 chunks x 4 windows). Total generated
is at most about 8.1k for 2048 scanlines; the exact generated
count of every family is asserted against its formula in code and
printed. Residual not covered is named in FINDINGS.md.

Asserts fire only on proven / spec facts: PNG signature, chunk
CRCs, sha256 and 2048x2048 dimensions from data/puzzle.json,
IHDR compression/filter methods 0, inflated length exactly the
length implied by IHDR (Adam7 pass geometry included), every
filter byte in 0..4, header 39 and the 9 significant s bytes,
mul_jac(1) == generator. IHDR colour type / bit depth / interlace,
chunk inventory, IDAT sizes and the filter distribution are
printed, never asserted -- they are what CI is to reveal.

A hit prints HIT + family only, never the scalar, never an offset
(an offset into a public stream would reconstruct the scalar).
Deterministic, pure stdlib, exit 0 on a clean negative. No local
execution was performed (CI-only law).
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

N = oracle.N
HEADER, R_REAL, S_REAL = oracle.decode_signature()
S_BYTES = list(S_REAL.to_bytes(9, "big"))
SEL = sorted(S_BYTES)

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
        print("HIT family=%s as_k=%s as_d=%s" % (family, is_k, is_d))
    STATS[family] = (gen, uniq, hits)


def check_blob(family, blob):
    check(family, int.from_bytes(blob, "big"))


def windows(family, stream, stride=1):
    count = 0
    for start in range(0, len(stream) - 31, stride):
        check_blob(family, stream[start:start + 32])
        count += 1
    return count


def expand32(family, blob):
    """Four exact forms of one 32-byte blob."""
    assert len(blob) == 32
    check_blob(family, blob)
    check(family, int.from_bytes(blob, "little"))
    check_blob(family, bytes(b ^ 0xFF for b in blob))
    check_blob(family, bytes(((b & 15) << 4) | (b >> 4) for b in blob))
    return 4


def tile32(blob):
    assert blob
    return (blob * (32 // len(blob) + 1))[:32]


def anchors():
    assert HEADER == 39
    assert len(S_BYTES) == 9 and all(b % 2 == 1 for b in S_BYTES)
    assert SEL == [11, 41, 43, 91, 137, 161, 171, 177, 217]
    assert oracle.compress(oracle.mul_jac(1)) == bytes.fromhex(
        "0279be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798")
    print("anchor_ok=True sel=%s" % ",".join(str(p) for p in SEL))


def parse_png():
    with open(os.path.join(ROOT, "assets", "puzzle.png"), "rb") as fh:
        data = fh.read()
    with open(os.path.join(ROOT, "data", "puzzle.json"),
              encoding="utf-8") as fh:
        meta = json.load(fh)
    digest = hashlib.sha256(data).hexdigest()
    assert digest == meta["image"]["sha256"], "png sha256 mismatch"
    assert data[:8] == b"\x89PNG\r\n\x1a\n", "bad PNG signature"
    chunks = []          # (type_bytes, data_offset, length)
    idat_parts = []      # (start_in_idat_stream, length)
    idat = bytearray()
    ihdr = None
    pos = 8
    trailing = None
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
            idat_parts.append((len(idat), length))
            idat += payload
        pos += 12 + length
        if ctype == b"IEND":
            trailing = len(data) - pos
            break
    assert ihdr is not None, "no IHDR"
    assert chunks and chunks[0][0] == b"IHDR", "IHDR not first"
    assert idat_parts, "no IDAT"
    assert trailing is not None, "no IEND"
    width, height, bit_depth, color_type, comp, filt, interlace = ihdr
    assert (width, height) == (2048, 2048), "dimensions not 2048x2048"
    assert (width, height) == (meta["image"]["width"],
                               meta["image"]["height"])
    assert comp == 0 and filt == 0, "bad compression/filter method"
    assert color_type in (0, 2, 3, 4, 6), "bad colour type"
    assert bit_depth in (1, 2, 4, 8, 16), "bad bit depth"
    assert interlace in (0, 1), "bad interlace method"
    print("png_bytes=%d sha256_ok=True chunks=%d trailing_bytes=%d"
          % (len(data), len(chunks), trailing))
    type_counts = Counter(c[0].decode("latin1") for c in chunks)
    print("chunk_types=%s" % sorted(type_counts.items()))
    for ctype, data_off, length in chunks:
        if ctype != b"IDAT":
            print("non_idat_chunk kind=%s data_offset=%d length=%d"
                  % (ctype.decode("latin1"), data_off, length))
    print("ihdr width=%d height=%d bit_depth=%d color_type=%d "
          "compression=%d filter_method=%d interlace=%d"
          % (width, height, bit_depth, color_type, comp, filt, interlace))
    sizes = sorted(length for _start, length in idat_parts)
    print("idat_chunks=%d idat_total_bytes=%d idat_chunk_min=%d "
          "idat_chunk_median=%d idat_chunk_max=%d"
          % (len(idat_parts), len(idat), sizes[0],
             sizes[len(sizes) // 2], sizes[-1]))
    return ihdr, bytes(idat), idat_parts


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


def extract_filters(ihdr, idat):
    width, height, bit_depth, color_type, _c, _f, interlace = ihdr
    channels = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[color_type]
    bits_per_pixel = channels * bit_depth
    passes = pass_geometry(width, height, interlace)
    expected = 0
    scanlines = 0
    for pw, ph in passes:
        rowbytes = (pw * bits_per_pixel + 7) // 8
        expected += ph * (1 + rowbytes)
        scanlines += ph
    decomp = zlib.decompressobj()
    raw = decomp.decompress(idat)
    raw += decomp.flush()
    assert decomp.eof, "zlib stream in IDAT did not reach end of stream"
    assert len(raw) == expected, "inflated length != IHDR-implied length"
    filters = bytearray()
    offset = 0
    for pw, ph in passes:
        rowbytes = (pw * bits_per_pixel + 7) // 8
        for _row in range(ph):
            filters.append(raw[offset])
            offset += 1 + rowbytes
    assert offset == len(raw)
    assert len(filters) == scanlines
    assert all(f <= 4 for f in filters), "filter byte outside 0..4"
    rowbytes_full = (width * bits_per_pixel + 7) // 8
    print("channels=%d bits_per_pixel=%d rowbytes_full=%d pass_list=%s "
          "scanlines=%d inflated_bytes=%d expected_inflated=%d "
          "zlib_unused_bytes=%d compression_ratio=%.4f"
          % (channels, bits_per_pixel, rowbytes_full, passes,
             scanlines, len(raw), expected, len(decomp.unused_data),
             len(idat) / float(len(raw))))
    if len(idat) >= 6:
        cmf, flg = idat[0], idat[1]
        print("zlib_header cmf=%02x flg=%02x cm=%d cinfo=%d fcheck_ok=%s "
              "fdict=%d flevel=%d adler32_tail=%s adler32_of_inflated=%08x"
              % (cmf, flg, cmf & 15, cmf >> 4,
                 ((cmf << 8) | flg) % 31 == 0, (flg >> 5) & 1, flg >> 6,
                 idat[-4:].hex(), zlib.adler32(raw) & 0xFFFFFFFF))
    return bytes(filters)


def census(filters):
    n = len(filters)
    counts = Counter(filters)
    dist = [(t, counts.get(t, 0)) for t in range(5)]
    entropy = -sum((c / n) * math.log2(c / n)
                   for _t, c in dist if c)
    print("filter_census scanlines=%d distribution=%s "
          "distinct_types=%d entropy_bits_per_row=%.4f"
          % (n, dist, len(counts), entropy))
    print("filter_percent=%s"
          % [(t, round(100.0 * c / n, 2)) for t, c in dist])
    first_seen = []
    for t in range(5):
        idx = filters.find(bytes([t]))
        first_seen.append((t, idx if idx >= 0 else None))
    print("filter_first_row=%s" % first_seen)
    runs = []
    start = 0
    for i in range(1, n + 1):
        if i == n or filters[i] != filters[start]:
            runs.append((filters[start], i - start))
            start = i
    longest = max(runs, key=lambda r: r[1])
    print("filter_runs=%d longest_run_kind=%d longest_run_len=%d "
          "mean_run_len=%.3f" % (len(runs), longest[0], longest[1],
                                 n / float(len(runs))))
    transitions = Counter(zip(filters, filters[1:]))
    print("filter_transitions=%s"
          % [((a, b), transitions.get((a, b), 0))
             for a in range(5) for b in range(5)])
    for lag in (1, 8, 256):
        if n > lag:
            same = sum(1 for i in range(n - lag)
                       if filters[i] == filters[i + lag])
            print("filter_same_lag%d=%d/%d=%.4f"
                  % (lag, same, n - lag, same / float(n - lag)))
    block = 256
    for bstart in range(0, n, block):
        chunk = filters[bstart:bstart + block]
        bc = Counter(chunk)
        print("filter_block rows=%d-%d distribution=%s"
              % (bstart, bstart + len(chunk) - 1,
                 [(t, bc.get(t, 0)) for t in range(5)]))
    dominant = max(dist, key=lambda kv: kv[1])
    print("filter_dominant kind=%d fraction=%.4f absent_kinds=%s"
          % (dominant[0], dominant[1] / float(n),
             [t for t, c in dist if c == 0]))
    print("census_note=skew_is_expected_under_adaptive_encoder_filter_"
          "heuristics; distribution alone is not channel evidence")
    return runs


def pack_bits(values, width_bits, msb_first):
    out = bytearray((len(values) * width_bits + 7) // 8)
    for i, v in enumerate(values):
        for j in range(width_bits):
            if msb_first:
                bit = (v >> (width_bits - 1 - j)) & 1
            else:
                bit = (v >> j) & 1
            pos = i * width_bits + j
            if bit:
                out[pos // 8] |= 1 << (7 - (pos % 8))
    return bytes(out)


def plane(filters, kind, index):
    if kind == "indicator":
        bits = [1 if f == index else 0 for f in filters]
    else:
        bits = [(f >> index) & 1 for f in filters]
    return pack_bits(bits, 1, True)


def strided_offsets(length, cap):
    """At most cap window starts spread over a stream of length."""
    starts_max = length - 32
    if starts_max < 0:
        return []
    if starts_max + 1 <= cap:
        return list(range(starts_max + 1))
    step = starts_max / float(cap - 1)
    offsets = []
    seen = set()
    for i in range(cap):
        off = int(round(i * step))
        if off not in seen:
            seen.add(off)
            offsets.append(off)
    return offsets


def family_filters(filters, runs):
    n = len(filters)
    assert windows("filter_window", filters) == n - 31
    assert windows("filter_window_rev", filters[::-1]) == n - 31
    packed_msb = pack_bits(list(filters), 3, True)
    packed_lsb = pack_bits(list(filters), 3, False)
    assert len(packed_msb) == (3 * n + 7) // 8
    assert windows("filter_packed3_msb_window", packed_msb) \
        == len(packed_msb) - 31
    assert windows("filter_packed3_lsb_window_s4", packed_lsb, 4) \
        == (len(packed_lsb) - 32) // 4 + 1
    planes = ([plane(filters, "indicator", t) for t in range(5)]
              + [plane(filters, "bit", b) for b in range(3)])
    plane_count = 0
    for blob in planes:
        assert len(blob) == (n + 7) // 8
        plane_count += windows("filter_plane_window_s8", blob, 8)
    assert plane_count == 8 * ((len(planes[0]) - 32) // 8 + 1)
    diff = bytes((filters[i + 1] - filters[i]) % 5
                 for i in range(n - 1))
    assert windows("filter_diff_window_s8", diff, 8) \
        == (len(diff) - 32) // 8 + 1
    ascii_stream = bytes(f + 48 for f in filters)
    assert windows("filter_ascii_window_s16", ascii_stream, 16) \
        == (n - 32) // 16 + 1
    rle = bytearray()
    for ftype, run_len in runs:
        remaining = run_len
        while remaining > 0:
            take = min(remaining, 255)
            rle.append(ftype)
            rle.append(take)
            remaining -= take
    rle = bytes(rle)
    if len(rle) >= 32:
        stride = max(1, (len(rle) - 31 + 255) // 256)
        got = windows("filter_rle_window_capped", rle, stride)
        assert got == (len(rle) - 32) // stride + 1 and got <= 256
    print("filter_rle_bytes=%d runs=%d" % (len(rle), len(runs)))
    sel_starts = []
    for s in S_BYTES:
        sel_starts.extend([s - 1, s, 8 * (s - 1)])
    for start in sel_starts:
        assert 0 <= start <= n - 32
        check_blob("filter_sel_window", filters[start:start + 32])
    assert STATS["filter_sel_window"][0] == 27
    counts = Counter(filters)
    blobs = [
        filters[:32], filters[-32:], filters[n // 2 - 16:n // 2 + 16],
        packed_msb[:32], packed_msb[-32:],
        packed_lsb[:32], packed_lsb[-32:],
        tile32(bytes(counts.get(t, 0) % 256 for t in range(5))),
        tile32(bytes(filters[s - 1] for s in SEL)),
        tile32(bytes(filters[s] for s in SEL)),
    ]
    for blob in planes:
        blobs.append(blob[:32])
        blobs.append(blob[-32:])
    exact = 0
    for blob in blobs:
        exact += expand32("filter_exact", blob)
    assert exact == 4 * len(blobs) == STATS["filter_exact"][0]
    whole = [filters, filters[::-1], packed_msb, packed_lsb, diff]
    whole.extend(planes)
    for blob in whole:
        check_blob("filter_whole", blob)
    assert STATS["filter_whole"][0] == len(whole) == 13
    return packed_msb, planes


def family_idat(idat, idat_parts, filters, packed_msb, planes):
    length = len(idat)
    offsets = strided_offsets(length, 1024)
    for off in offsets:
        check_blob("idat_window_strided", idat[off:off + 32])
    assert STATS["idat_window_strided"][0] == len(offsets) <= 1024
    rev_offsets = strided_offsets(length, 256)
    rev = idat[::-1]
    for off in rev_offsets:
        check_blob("idat_window_rev_strided", rev[off:off + 32])
    assert STATS["idat_window_rev_strided"][0] == len(rev_offsets) <= 256
    for off in offsets[:256]:
        check("idat_window_le_subset",
              int.from_bytes(idat[off:off + 32], "little"))
    assert STATS["idat_window_le_subset"][0] == min(256, len(offsets))
    # Chunk boundaries: at most 128 chunks spread evenly, 4 windows
    # each (chunk start, chunk end-32, start-16, end-16 in IDAT
    # stream coordinates). Seat 010 checked head windows of the
    # first 20 chunks in file coordinates; end/offset forms and
    # chunks past the first 20 are new here, overlap is harmless.
    if len(idat_parts) <= 128:
        chosen = list(range(len(idat_parts)))
    else:
        chosen = sorted(set(
            int(round(i * (len(idat_parts) - 1) / 127.0))
            for i in range(128)))
    boundary = 0
    for idx in chosen:
        start, size = idat_parts[idx]
        end = start + size
        for off in (start, end - 32, start - 16, end - 16):
            if 0 <= off <= length - 32:
                check_blob("idat_boundary", idat[off:off + 32])
                boundary += 1
    assert boundary == STATS.get("idat_boundary", (0, 0, 0))[0]
    assert boundary <= 512
    print("idat_boundary_chunks_chosen=%d of %d boundary_windows=%d"
          % (len(chosen), len(idat_parts), boundary))
    length_stream = b"".join(struct.pack(">I", size)
                             for _s, size in idat_parts)
    offset_stream = b"".join(struct.pack(">I", start)
                             for start, _z in idat_parts)
    blobs = [
        idat[:32], idat[-32:],
        idat[length // 2 - 16:length // 2 + 16],
        tile32(idat[:2]), tile32(idat[-4:]),
        tile32(length_stream) if len(length_stream) < 32
        else length_stream[:32],
        tile32(length_stream) if len(length_stream) < 32
        else length_stream[-32:],
        tile32(offset_stream) if len(offset_stream) < 32
        else offset_stream[:32],
        tile32(offset_stream) if len(offset_stream) < 32
        else offset_stream[-32:],
    ]
    exact = 0
    for blob in blobs:
        exact += expand32("idat_exact", blob)
    assert exact == 4 * len(blobs) == 36
    # s-byte-selected IDAT offsets.
    sel_count = 0
    for s in S_BYTES:
        for scale in (1, 8, 64, 512, 4096):
            off = (s * scale) % (length - 31)
            check_blob("idat_sel_offsets", idat[off:off + 32])
            sel_count += 1
    assert sel_count == 45
    # Combined filter/IDAT exact forms (big-endian only).
    combined = [
        bytes(a ^ b for a, b in zip(filters[:32], idat[:32])),
        bytes(a ^ b for a, b in zip(filters[-32:], idat[-32:])),
        bytes(a ^ b for a, b in zip(packed_msb[:32], idat[:32])),
        bytes(a ^ b for a, b in zip(planes[0][:32], idat[:32])),
        filters[:16] + idat[:16],
        idat[:16] + filters[:16],
        filters[-16:] + idat[-16:],
        idat[-16:] + filters[-16:],
    ]
    for blob in combined:
        assert len(blob) == 32
        check_blob("combined_exact", blob)
    assert STATS["combined_exact"][0] == len(combined) == 8


def main():
    started = time.time()
    anchors()
    ihdr, idat, idat_parts = parse_png()
    filters = extract_filters(ihdr, idat)
    runs = census(filters)
    packed_msb, planes = family_filters(filters, runs)
    family_idat(idat, idat_parts, filters, packed_msb, planes)
    total_gen = 0
    total_uniq = 0
    for family in sorted(STATS):
        gen, uniq, hits = STATS[family]
        total_gen += gen
        total_uniq += uniq
        print("family=%s generated=%d unique=%d hits=%d"
              % (family, gen, uniq, hits))
    # 8104 max at 2048 scanlines; an interlaced file (5632
    # scanlines in pass order) scales the filter families but
    # stays under this bound, so the budget assert cannot fire
    # on interlace alone.
    assert total_gen <= 20000, "generated budget exceeded"
    assert MULS == total_uniq
    print("total_generated=%d total_unique=%d oracle_muls=%d hits=%d "
          "elapsed=%.2fs" % (total_gen, total_uniq, MULS, HITS,
                             time.time() - started))
    if HITS:
        print("HIT")
    else:
        print("hits=0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
