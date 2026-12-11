#!/usr/bin/env python3
"""Seat 064 -- coin-interior pixel channel (Batch 07, CI only).

Seat 060 ranked this fourth in Batch 07: the coin is
UNASSIGNED_STRICT in the role table, and seats 024/029/031/046 all
excluded the coin disc from their pixel work. This seat reads ONLY
the coin disc interior as data. Nothing outside the derived disc
contributes a candidate byte.

Coin location (derived from pixels, never asserted): saturated
pixels (alpha >= 128 and channel spread > 40; glyphs are greyscale,
the coin is gold -- seats 016/024/046) are found on a stride-4 scan,
then re-scanned at full resolution inside the rough bounding box
expanded by 20 px. Primary centre = centre of the full-resolution
saturated bounding box, primary radius R = mean of its half-width
and half-height. Bounding-box geometry is used instead of the
saturated centroid / area radius because interior shading (the
coin symbol, highlights, dark outline) biases centroid and area
but not the saturated extent; centroid, area radius, a stricter
spread > 70 box, fill ratio and a radial saturation profile are
printed as cross-checks. Interior = r <= 0.98 R (rim and
anti-aliasing excluded). If saturation does not isolate a disc,
a diagnostic prints and the run exits 0 with hits=0; no guessed
geometry is ever asserted.

Streams (all from interior pixels, full resolution):
  sector   radial/angular sector means on (rings x sectors) grids
           (8x32, 16x16, 32x8; equal-width rings, equal angle
           sectors from +x counter-clockwise), channels luminance,
           saturation (spread), R, B; ring-major and angle-major
           order. 24 streams of 256 bytes. Empty cells take the
           rounded mean of their ring's non-empty cells (counted).
  colour   Cartesian cell-mean colour over the disc bounding
           square, cells whose centre lies inside the interior,
           scan order: 32x32 grid quantized 3-3-2 and 2-2-2 bits,
           16x16 grid quantized 3-3-2. 3 streams, length set by
           the derived geometry (printed).
  lsb      per-channel LSB (bit 0) planes in scan order: R, G, B, A
           row-major packed MSB-first and LSB-first, plus R, G, B
           column-major MSB-first. 11 streams. Windows are strided
           to a pre-registered cap per stream (256 row / 128
           column) because a full disc packs to thousands of bytes;
           first/last exact cores and the whole-stream integer
           still cover the ends and the whole plane.

Every stream also gets exact 32-byte forms: first-32 and last-32
cores, each as-is, complemented, nibble-swapped, XORed with the 9
significant s bytes cycled, and reversed, big- and little-endian,
plus the whole-stream integer mod n in both endiannesses
(22 generated per stream). Short streams get every contiguous
32-byte window in both endiannesses.

Census (structured vs noise-like, printed before candidates):
geometry cross-checks, interior colour/alpha/saturation census,
16-ring and 16-sector mean profiles, per-stream distinct/entropy/
top-share, sector adjacency smoothness, and LSB ones-fraction /
runs / packed-entropy against bit-1 and bit-2 plane controls.
A structured census is expected for a rendered gold coin and is
not by itself evidence of encoding; only an oracle hit is.

Oracle: every unique scalar checked once with mul_jac as both k
(x mod n == r, z-free) and d (compressed point vs target pubkey).
A hit prints HIT + count only -- never the scalar, never a raw
stream, never its construction label. Deterministic, pure stdlib,
bounded generated count (asserted <= 20922), exit 0 on a clean
negative. No local execution was performed (CI-only law).
"""

import hashlib
import json
import math
import struct
import sys
import time
import zlib
from collections import Counter
from pathlib import Path

T0 = time.time()
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PNG_PATH = ROOT / "assets" / "puzzle.png"
sys.path.insert(0, str(ROOT / "tools"))
import oracle  # noqa: E402

SAT_LO = 40          # saturated: channel spread > 40 (seats 031/046)
SAT_HI = 70          # stricter cross-check threshold (seat 024)
INTERIOR_FRAC = 0.98
LSB_ROW_CAP = 256    # max strided windows per row-major LSB stream
LSB_COL_CAP = 128    # max strided windows per column-major stream
GENERATED_MAX = 20922


def elapsed():
    return time.time() - T0


# ---------------------------------------------------------------- PNG decode
# Seat-016 route, copied: chunk walk with CRC, zlib inflate, SWAR
# unfilter for Sub/Up, per-byte Average/Paeth, colour types
# 0/2/3/4/6, bit depths 8/16 (16 keeps high bytes), Adam7.

_MASKS = {}


def masks(rowbytes):
    if rowbytes not in _MASKS:
        _MASKS[rowbytes] = (
            int.from_bytes(b"\x7f" * rowbytes, "little"),
            int.from_bytes(b"\x80" * rowbytes, "little"),
            (1 << (8 * rowbytes)) - 1,
        )
    return _MASKS[rowbytes]


def add_bytes(x, y, rowbytes):
    """Bytewise (mod 256) addition of two little-endian packed rows."""
    m7, m80, _full = masks(rowbytes)
    return ((x & m7) + (y & m7)) ^ ((x ^ y) & m80)


def unfilter(raw, width, height, bpp):
    rowbytes = width * bpp
    assert len(raw) == height * (1 + rowbytes), "inflated size mismatch"
    _m7, _m80, full = masks(rowbytes)
    rows = []
    prev = bytearray(rowbytes)
    pos = 0
    filter_counts = Counter()
    for _y in range(height):
        f = raw[pos]
        pos += 1
        line = raw[pos:pos + rowbytes]
        pos += rowbytes
        filter_counts[f] += 1
        if f == 0:
            cur = bytearray(line)
        elif f == 2:  # Up
            x = add_bytes(int.from_bytes(line, "little"),
                          int.from_bytes(prev, "little"), rowbytes)
            cur = bytearray(x.to_bytes(rowbytes, "little"))
        elif f == 1:  # Sub: prefix sum with stride bpp, by doubling
            x = int.from_bytes(line, "little")
            shift = bpp
            while shift < rowbytes:
                x = add_bytes(x, (x << (8 * shift)) & full, rowbytes)
                shift *= 2
            cur = bytearray(x.to_bytes(rowbytes, "little"))
        elif f == 3:  # Average
            cur = bytearray(rowbytes)
            for i in range(bpp):
                cur[i] = (line[i] + (prev[i] >> 1)) & 255
            for i in range(bpp, rowbytes):
                cur[i] = (line[i] + ((cur[i - bpp] + prev[i]) >> 1)) & 255
        elif f == 4:  # Paeth; first bpp bytes predict as Up
            cur = bytearray(rowbytes)
            ln, pv, cu = line, prev, cur
            for i in range(bpp):
                cu[i] = (ln[i] + pv[i]) & 255
            for i in range(bpp, rowbytes):
                a = cu[i - bpp]
                b = pv[i]
                c = pv[i - bpp]
                p = a + b - c
                pa = abs(p - a)
                pb = abs(p - b)
                pc = abs(p - c)
                if pa <= pb and pa <= pc:
                    pr = a
                elif pb <= pc:
                    pr = b
                else:
                    pr = c
                cur[i] = (line[i] + pr) & 255
        else:
            assert False, "unknown PNG filter type %d" % f
        rows.append(cur)
        prev = cur
    return rows, filter_counts


def row_to_rgba(row, width, color_type, bit_depth, pal_tables):
    if bit_depth == 16:
        row = row[0::2]  # keep high bytes
    if color_type == 6:
        assert len(row) == 4 * width
        return bytearray(row)
    out = bytearray(4 * width)
    if color_type == 2:
        out[0::4] = row[0::3]
        out[1::4] = row[1::3]
        out[2::4] = row[2::3]
        out[3::4] = b"\xff" * width
    elif color_type == 0:
        out[0::4] = row
        out[1::4] = row
        out[2::4] = row
        out[3::4] = b"\xff" * width
    elif color_type == 4:
        grey = row[0::2]
        out[0::4] = grey
        out[1::4] = grey
        out[2::4] = grey
        out[3::4] = row[1::2]
    elif color_type == 3:
        out[0::4] = row.translate(pal_tables[0])
        out[1::4] = row.translate(pal_tables[1])
        out[2::4] = row.translate(pal_tables[2])
        out[3::4] = b"\xff" * width
    else:
        assert False, "unsupported color type %d" % color_type
    return out


def decode_png(path):
    data = path.read_bytes()
    assert data[:8] == b"\x89PNG\r\n\x1a\n", "bad PNG signature"
    digest = hashlib.sha256(data).hexdigest()
    meta = json.loads((ROOT / "data" / "puzzle.json").read_text())
    assert digest == meta["image"]["sha256"], "PNG sha256 vs puzzle.json"
    print("PNG file bytes=%d sha256_matches_puzzle_json=True" % len(data))
    pos = 8
    ihdr = None
    palette = None
    idat = bytearray()
    chunk_counts = Counter()
    trailing = 0
    while pos + 8 <= len(data):
        length = struct.unpack(">I", data[pos:pos + 4])[0]
        ctype = data[pos + 4:pos + 8]
        payload = data[pos + 8:pos + 8 + length]
        assert len(payload) == length and pos + 12 + length <= len(data), \
            "truncated chunk"
        crc_stored = struct.unpack(
            ">I", data[pos + 8 + length:pos + 12 + length])[0]
        assert (zlib.crc32(ctype + payload) & 0xFFFFFFFF) == crc_stored, \
            "chunk CRC mismatch"
        chunk_counts[ctype.decode("latin1")] += 1
        if ctype == b"IHDR":
            ihdr = struct.unpack(">IIBBBBB", payload)
        elif ctype == b"PLTE":
            palette = payload
        elif ctype == b"IDAT":
            idat += payload
        pos += 12 + length
        if ctype == b"IEND":
            trailing = len(data) - pos
            break
    assert ihdr is not None, "no IHDR"
    width, height, bit_depth, color_type, comp, filt, interlace = ihdr
    assert width == meta["image"]["width"], "width vs puzzle.json"
    assert height == meta["image"]["height"], "height vs puzzle.json"
    print("PNG chunks=%s trailing_bytes=%d"
          % (dict(sorted(chunk_counts.items())), trailing))
    print("PNG IHDR width=%d height=%d bit_depth=%d color_type=%d "
          "interlace=%d" % (width, height, bit_depth, color_type, interlace))
    assert comp == 0 and filt == 0, "bad compression/filter method"
    assert bit_depth in (8, 16), "unsupported bit depth"
    assert color_type in (0, 2, 3, 4, 6), "unsupported color type"
    assert width > 0 and height > 0
    channels = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[color_type]
    bpp = channels * (bit_depth // 8)
    pal_tables = None
    if color_type == 3:
        assert palette is not None, "palette image without PLTE"
        pal_tables = tuple(
            bytes(palette[3 * i + c] if 3 * i + c < len(palette) else 0
                  for i in range(256))
            for c in range(3))
    raw = zlib.decompress(bytes(idat))
    if interlace == 0:
        passes = [(0, 0, 1, 1)]
    else:
        passes = [(0, 0, 8, 8), (4, 0, 8, 8), (0, 4, 4, 8), (2, 0, 4, 4),
                  (0, 2, 2, 4), (1, 0, 2, 2), (0, 1, 1, 2)]
    rows = [bytearray(4 * width) for _ in range(height)]
    offset = 0
    total_filters = Counter()
    for (x0, y0, dx, dy) in passes:
        pw = (width - x0 + dx - 1) // dx if width > x0 else 0
        ph = (height - y0 + dy - 1) // dy if height > y0 else 0
        if pw == 0 or ph == 0:
            continue
        seg = raw[offset:offset + ph * (1 + pw * bpp)]
        offset += ph * (1 + pw * bpp)
        pass_rows, fc = unfilter(seg, pw, ph, bpp)
        total_filters.update(fc)
        for j in range(ph):
            y = y0 + j * dy
            rgba = row_to_rgba(pass_rows[j], pw, color_type, bit_depth,
                               pal_tables)
            if dx == 1 and x0 == 0:
                rows[y] = rgba
            else:
                full = rows[y]
                for c in range(4):
                    full[4 * x0 + c::4 * dx] = rgba[c::4]
    assert offset == len(raw), "inflated stream length mismatch"
    print("PNG inflated_bytes=%d filter_counts=%s decode_elapsed=%.2fs"
          % (len(raw), dict(sorted(total_filters.items())), elapsed()))
    return rows, width, height


# ------------------------------------------------------------------ census

def stream_census(name, seq):
    counts = Counter(seq)
    total = len(seq)
    entropy = 0.0
    for c in counts.values():
        p = c / total
        entropy -= p * math.log2(p)
    top_value, top_count = max(counts.items(), key=lambda kv: kv[1])
    print("CENSUS stream=%s len=%d distinct=%d entropy=%.3f mean=%.2f "
          "min=%d max=%d top_value=%d top_share=%.4f"
          % (name, total, len(counts), entropy, sum(seq) / total,
             min(seq), max(seq), top_value, top_count / total))
    return entropy


def bits_census(name, bits):
    """Ones fraction and runs vs the iid expectation at the same p."""
    n = len(bits)
    ones = sum(bits)
    p = ones / n if n else 0.0
    runs = 0
    prev = -1
    for bit in bits:
        if bit != prev:
            runs += 1
            prev = bit
    expected = 1.0 + 2.0 * (n - 1) * p * (1.0 - p) if n > 1 else 1.0
    print("CENSUS bits=%s n=%d ones_frac=%.4f runs=%d "
          "runs_expected_iid=%.1f runs_ratio=%.3f"
          % (name, n, p, runs, expected, runs / expected if expected else 0.0))
    return p, runs / expected if expected else 0.0


def pack_bits(bits, msb_first):
    out = bytearray()
    for start in range(0, len(bits), 8):
        chunk = bits[start:start + 8]
        value = 0
        if msb_first:
            for bit in chunk:
                value = (value << 1) | bit
            value <<= (8 - len(chunk))
        else:
            for j, bit in enumerate(chunk):
                value |= bit << j
        out.append(value)
    return bytes(out)


# --------------------------------------------------------------- candidates

class Candidates:
    def __init__(self, s_bytes):
        self.s_bytes = s_bytes
        self.seen = set()
        self.generated = 0
        self.invalid = 0
        self.family = {}  # coarse name -> [generated, unique_new]

    def add_scalar(self, scalar, family):
        self.generated += 1
        stats = self.family.setdefault(family, [0, 0])
        stats[0] += 1
        if not (1 <= scalar < oracle.N):
            self.invalid += 1
            return
        if scalar not in self.seen:
            self.seen.add(scalar)
            stats[1] += 1

    def add_window(self, window, family):
        self.add_scalar(int.from_bytes(window, "big"), family)
        self.add_scalar(int.from_bytes(window, "little"), family)

    def add_exact_forms(self, seq, family):
        """22 generated: first/last 32-byte cores x {as-is, complement,
        nibble-swap, xor s9 cycled, reversed} x {BE, LE}, plus the
        whole-stream integer mod n in both endiannesses."""
        if len(seq) >= 32:
            cores = (seq[:32], seq[-32:])
        else:
            tile = (seq * (32 // max(1, len(seq)) + 1))[:32]
            cores = (tile, tile)
        for core in cores:
            forms = (
                core,
                bytes(255 - b for b in core),
                bytes(((b & 15) << 4) | (b >> 4) for b in core),
                bytes(b ^ self.s_bytes[i % len(self.s_bytes)]
                      for i, b in enumerate(core)),
                core[::-1],
            )
            for form in forms:
                self.add_scalar(int.from_bytes(form, "big"), family)
                self.add_scalar(int.from_bytes(form, "little"), family)
        self.add_scalar(int.from_bytes(seq, "big") % oracle.N, family)
        self.add_scalar(int.from_bytes(seq, "little") % oracle.N, family)


def window_offsets(length, cap):
    """Every offset if cap is None; else a deterministic stride that
    keeps the window count at or below cap."""
    total = length - 31
    if total <= 0:
        return []
    if cap is None or total <= cap:
        return list(range(total))
    stride = (total + cap - 1) // cap
    return list(range(0, total, stride))


# --------------------------------------------------------------------- main

def locate_coin(rows, width, height):
    """Saturated-pixel coin location. Returns dict or None."""
    rough = []
    for y in range(0, height, 4):
        row = rows[y]
        for x in range(0, width, 4):
            i = 4 * x
            if row[i + 3] < 128:
                continue
            spread = max(row[i], row[i + 1], row[i + 2]) - \
                min(row[i], row[i + 1], row[i + 2])
            if spread > SAT_LO:
                rough.append((x, y))
    print("COIN rough_stride4 saturated_gt%d=%d" % (SAT_LO, len(rough)))
    if len(rough) < 20:
        return None
    xs = sorted(p[0] for p in rough)
    ys = sorted(p[1] for p in rough)
    print("COIN rough_bbox x=[%d,%d] y=[%d,%d] median=(%d,%d)"
          % (xs[0], xs[-1], ys[0], ys[-1],
             xs[len(xs) // 2], ys[len(ys) // 2]))
    x_lo = max(0, xs[0] - 20)
    x_hi = min(width - 1, xs[-1] + 20)
    y_lo = max(0, ys[0] - 20)
    y_hi = min(height - 1, ys[-1] + 20)
    # Bound the refinement scan even if stray saturated pixels widen
    # the rough box: stride 2 above 900x900, area scaled accordingly.
    stride = 1
    if (x_hi - x_lo + 1) * (y_hi - y_lo + 1) > 900 * 900:
        stride = 2
    stats = {}
    for label, threshold in (("lo", SAT_LO), ("hi", SAT_HI)):
        stats[label] = {"threshold": threshold, "count": 0,
                        "sumx": 0, "sumy": 0,
                        "minx": None, "maxx": None,
                        "miny": None, "maxy": None}
    for y in range(y_lo, y_hi + 1, stride):
        row = rows[y]
        for x in range(x_lo, x_hi + 1, stride):
            i = 4 * x
            if row[i + 3] < 128:
                continue
            spread = max(row[i], row[i + 1], row[i + 2]) - \
                min(row[i], row[i + 1], row[i + 2])
            for label in ("lo", "hi"):
                st = stats[label]
                if spread > st["threshold"]:
                    st["count"] += 1
                    st["sumx"] += x
                    st["sumy"] += y
                    if st["minx"] is None or x < st["minx"]:
                        st["minx"] = x
                    if st["maxx"] is None or x > st["maxx"]:
                        st["maxx"] = x
                    if st["miny"] is None or y < st["miny"]:
                        st["miny"] = y
                    if st["maxy"] is None or y > st["maxy"]:
                        st["maxy"] = y
    lo = stats["lo"]
    if lo["count"] < 100 or lo["minx"] is None:
        print("COIN diagnostic: full-res saturated count=%d too small"
              % lo["count"])
        return None
    for label in ("lo", "hi"):
        st = stats[label]
        if st["count"]:
            area = st["count"] * stride * stride
            print("COIN saturated_gt%d count=%d scan_stride=%d "
                  "bbox x=[%d,%d] y=[%d,%d] centroid=(%.2f,%.2f) "
                  "area_radius=%.2f"
                  % (st["threshold"], st["count"], stride,
                     st["minx"], st["maxx"], st["miny"], st["maxy"],
                     st["sumx"] / st["count"], st["sumy"] / st["count"],
                     math.sqrt(area / math.pi)))
        else:
            print("COIN saturated_gt%d count=0" % st["threshold"])
    cx = (lo["minx"] + lo["maxx"]) / 2.0
    cy = (lo["miny"] + lo["maxy"]) / 2.0
    box_w = lo["maxx"] - lo["minx"] + 1
    box_h = lo["maxy"] - lo["miny"] + 1
    radius = (box_w + box_h) / 4.0
    area = lo["count"] * stride * stride
    centroid_x = lo["sumx"] / lo["count"]
    centroid_y = lo["sumy"] / lo["count"]
    print("COIN primary method=bbox_centre_and_mean_half_extent "
          "centre=(%.2f,%.2f) radius=%.2f bbox_w=%d bbox_h=%d "
          "aspect=%.4f fill_ratio=%.4f centroid_offset=%.2f "
          "centroid_offset_frac_R=%.4f area_radius_frac_R=%.4f"
          % (cx, cy, radius, box_w, box_h, box_w / box_h,
             area / (math.pi * radius * radius),
             math.hypot(centroid_x - cx, centroid_y - cy),
             math.hypot(centroid_x - cx, centroid_y - cy) / radius,
             math.sqrt(area / math.pi) / radius))
    if radius < 16.0:
        print("COIN diagnostic: derived radius %.2f too small" % radius)
        return None
    return {"cx": cx, "cy": cy, "radius": radius}


def radial_saturation_profile(rows, width, height, coin):
    cx, cy, radius = coin["cx"], coin["cy"], coin["radius"]
    reach = 1.2 * radius
    x_lo = max(0, int(math.floor(cx - reach)))
    x_hi = min(width - 1, int(math.ceil(cx + reach)))
    y_lo = max(0, int(math.floor(cy - reach)))
    y_hi = min(height - 1, int(math.ceil(cy + reach)))
    totals = [0] * 12
    saturated = [0] * 12
    for y in range(y_lo, y_hi + 1):
        row = rows[y]
        dy = y - cy
        for x in range(x_lo, x_hi + 1):
            dx = x - cx
            r = math.hypot(dx, dy)
            band = int(r / (0.1 * radius))
            if band >= 12:
                continue
            totals[band] += 1
            i = 4 * x
            if row[i + 3] >= 128:
                spread = max(row[i], row[i + 1], row[i + 2]) - \
                    min(row[i], row[i + 1], row[i + 2])
                if spread > SAT_LO:
                    saturated[band] += 1
    fracs = []
    for band in range(12):
        fracs.append("%.3f" % (saturated[band] / totals[band]
                               if totals[band] else 0.0))
    print("COIN radial_saturated_frac bands_0.0-1.2R_step0.1R=%s "
          "band_pixels=%s" % (",".join(fracs), totals))


def main():
    header, r_value, s_value = oracle.decode_signature()
    s_bytes = s_value.to_bytes((s_value.bit_length() + 7) // 8, "big")
    assert header == 39, "signature header"
    assert len(s_bytes) == 9, "s significant byte count"
    assert oracle.mul_jac(1) == oracle.G, "mul_jac generator control"
    print("SIG header=%d r_bits=%d s_significant_bytes=%d"
          % (header, r_value.bit_length(), len(s_bytes)))

    rows, width, height = decode_png(PNG_PATH)
    coin = locate_coin(rows, width, height)
    if coin is None:
        print("DIAGNOSTIC coin not isolated by saturation; "
              "attempts=0 unique=0 hits=0 elapsed=%.2fs" % elapsed())
        return 0
    cx, cy, radius = coin["cx"], coin["cy"], coin["radius"]
    radial_saturation_profile(rows, width, height, coin)

    r_in = INTERIOR_FRAC * radius
    x_lo = max(0, int(math.floor(cx - radius)))
    x_hi = min(width - 1, int(math.ceil(cx + radius)))
    y_lo = max(0, int(math.floor(cy - radius)))
    y_hi = min(height - 1, int(math.ceil(cy + radius)))

    grids = [(8, 32), (16, 16), (32, 8)]
    # per grid, per cell: [count, sum_lum, sum_sat, sum_r, sum_b]
    sector_acc = [[[0, 0, 0, 0, 0] for _ in range(256)] for _ in grids]
    # Cartesian accumulators: [count, sum_r, sum_g, sum_b]
    cart32 = [[0, 0, 0, 0] for _ in range(32 * 32)]
    cart16 = [[0, 0, 0, 0] for _ in range(16 * 16)]
    # 16-ring / 16-sector profiles: [count, lum, r, g, b, sat, sat_lo]
    ring_profile = [[0] * 7 for _ in range(16)]
    angle_profile = [[0] * 7 for _ in range(16)]

    interior = 0
    inner85 = 0
    chan_sum = [0, 0, 0, 0]
    chan_min = [255, 255, 255, 255]
    chan_max = [0, 0, 0, 0]
    colour_counts = Counter()
    alpha_counts = Counter()
    grey_count = 0
    saturated_count = 0
    plane_ones = [[0, 0, 0] for _ in range(4)]  # channel x bit 0/1/2
    row_bits = [bytearray() for _ in range(4)]

    for y in range(y_lo, y_hi + 1):
        row = rows[y]
        dy = y - cy
        for x in range(x_lo, x_hi + 1):
            dx = x - cx
            r2 = dx * dx + dy * dy
            if r2 > r_in * r_in:
                continue
            i = 4 * x
            red, green, blue, alpha = row[i], row[i + 1], row[i + 2], row[i + 3]
            lum = (2126 * red + 7152 * green + 722 * blue) // 10000
            spread = max(red, green, blue) - min(red, green, blue)
            interior += 1
            if r2 <= (0.85 * radius) ** 2:
                inner85 += 1
            for c, value in enumerate((red, green, blue, alpha)):
                chan_sum[c] += value
                if value < chan_min[c]:
                    chan_min[c] = value
                if value > chan_max[c]:
                    chan_max[c] = value
                row_bits[c].append(value & 1)
                for plane in range(3):
                    plane_ones[c][plane] += (value >> plane) & 1
            colour_counts[(red, green, blue, alpha)] += 1
            alpha_counts[alpha] += 1
            if spread <= 8:
                grey_count += 1
            if spread > SAT_LO:
                saturated_count += 1

            r_frac = math.sqrt(r2) / r_in
            if dx == 0 and dy == 0:
                angle_frac = 0.0
            else:
                angle_frac = (math.atan2(-dy, dx) / (2.0 * math.pi)) % 1.0
            ring16 = min(15, int(r_frac * 16))
            sector16 = min(15, int(angle_frac * 16))
            for profile, index in ((ring_profile, ring16),
                                   (angle_profile, sector16)):
                cell = profile[index]
                cell[0] += 1
                cell[1] += lum
                cell[2] += red
                cell[3] += green
                cell[4] += blue
                cell[5] += spread
                cell[6] += 1 if spread > SAT_LO else 0
            for g, (rings, sectors) in enumerate(grids):
                ring = min(rings - 1, int(r_frac * rings))
                sector = min(sectors - 1, int(angle_frac * sectors))
                cell = sector_acc[g][ring * sectors + sector]
                cell[0] += 1
                cell[1] += lum
                cell[2] += spread
                cell[3] += red
                cell[4] += blue
            ix32 = min(31, max(0, int((x - (cx - radius)) / (2.0 * radius) * 32)))
            iy32 = min(31, max(0, int((y - (cy - radius)) / (2.0 * radius) * 32)))
            cell = cart32[iy32 * 32 + ix32]
            cell[0] += 1
            cell[1] += red
            cell[2] += green
            cell[3] += blue
            ix16 = min(15, max(0, int((x - (cx - radius)) / (2.0 * radius) * 16)))
            iy16 = min(15, max(0, int((y - (cy - radius)) / (2.0 * radius) * 16)))
            cell = cart16[iy16 * 16 + ix16]
            cell[0] += 1
            cell[1] += red
            cell[2] += green
            cell[3] += blue

    # Column-major LSB bits (R, G, B), second bounded pass.
    col_bits = [bytearray() for _ in range(3)]
    for x in range(x_lo, x_hi + 1):
        dx = x - cx
        for y in range(y_lo, y_hi + 1):
            dy = y - cy
            if dx * dx + dy * dy > r_in * r_in:
                continue
            i = 4 * x
            row = rows[y]
            for c in range(3):
                col_bits[c].append(row[i + c] & 1)

    assert interior > 0, "empty interior"
    assert len(row_bits[0]) == interior, "row bit count"
    assert len(col_bits[0]) == interior, "column bit count"
    print("INTERIOR pixels=%d inner_0.85R=%d disc_area_frac=%.4f "
          "distinct_rgba=%d distinct_alpha=%d alpha_min=%d alpha_max=%d "
          "grey_spread_le8_frac=%.4f saturated_gt%d_frac=%.4f"
          % (interior, inner85, interior / (math.pi * r_in * r_in),
             len(colour_counts), len(alpha_counts),
             chan_min[3], chan_max[3], grey_count / interior,
             SAT_LO, saturated_count / interior))
    for c, name in enumerate(("R", "G", "B", "A")):
        print("INTERIOR channel=%s mean=%.2f min=%d max=%d "
              "bit0_ones=%.4f bit1_ones=%.4f bit2_ones=%.4f"
              % (name, chan_sum[c] / interior, chan_min[c], chan_max[c],
                 plane_ones[c][0] / interior,
                 plane_ones[c][1] / interior,
                 plane_ones[c][2] / interior))
    top_colours = sorted(colour_counts.items(),
                         key=lambda kv: (-kv[1], kv[0]))[:5]
    print("INTERIOR top_colours=%s top_share=%.4f"
          % ([(colour, count) for colour, count in top_colours],
             top_colours[0][1] / interior))
    for label, profile in (("ring16", ring_profile),
                           ("sector16", angle_profile)):
        lum_means = []
        sat_fracs = []
        for cell in profile:
            lum_means.append("%.1f" % (cell[1] / cell[0] if cell[0] else 0.0))
            sat_fracs.append("%.3f" % (cell[6] / cell[0] if cell[0] else 0.0))
        print("PROFILE %s lum_means=%s saturated_frac=%s counts=%s"
              % (label, ",".join(lum_means), ",".join(sat_fracs),
                 [cell[0] for cell in profile]))

    streams = []  # (name, family, seq, window_cap or None)

    # Sector-mean streams.
    channel_names = ("lum", "sat", "R", "B")
    for g, (rings, sectors) in enumerate(grids):
        acc = sector_acc[g]
        counts = [cell[0] for cell in acc]
        empty = [idx for idx in range(256) if counts[idx] == 0]
        print("SECTOR grid=%dx%d empty_cells=%d cell_pixels_min=%d "
              "cell_pixels_max=%d"
              % (rings, sectors, len(empty),
                 min(c for c in counts if c) if any(counts) else 0,
                 max(counts)))
        for c, channel in enumerate(channel_names):
            slot = c + 1
            cell_bytes = []
            for ring in range(rings):
                ring_cells = [acc[ring * sectors + s] for s in range(sectors)]
                filled = [cell[slot] / cell[0] for cell in ring_cells
                          if cell[0]]
                global_filled = [cell[slot] / cell[0] for cell in acc
                                 if cell[0]]
                fallback = (sum(filled) / len(filled) if filled
                            else sum(global_filled) / len(global_filled))
                for cell in ring_cells:
                    mean = cell[slot] / cell[0] if cell[0] else fallback
                    cell_bytes.append(min(255, max(0, int(round(mean)))))
            assert len(cell_bytes) == 256, "sector stream length"
            ring_major = bytes(cell_bytes)
            angle_major = bytes(
                cell_bytes[ring * sectors + sector]
                for sector in range(sectors) for ring in range(rings))
            base = "sector_%dx%d_%s" % (rings, sectors, channel)
            streams.append((base + "_ringmajor", "sector", ring_major, None))
            streams.append((base + "_anglemajor", "sector", angle_major, None))

    # Sector adjacency smoothness (16x16 luminance, ring-major):
    # neighbouring sectors should differ far less than opposite ones
    # in a rendered image; a noise-like channel would not.
    for name, _family, seq, _cap in streams:
        if name == "sector_16x16_lum_ringmajor":
            adjacent = []
            opposite = []
            for ring in range(16):
                row_cells = seq[ring * 16:(ring + 1) * 16]
                for s in range(16):
                    adjacent.append(abs(row_cells[s] - row_cells[(s + 1) % 16]))
                    opposite.append(abs(row_cells[s] - row_cells[(s + 8) % 16]))
            print("CENSUS sector_adjacency mean_abs_adjacent=%.3f "
                  "mean_abs_opposite=%.3f ratio=%.3f"
                  % (sum(adjacent) / len(adjacent),
                     sum(opposite) / len(opposite),
                     (sum(adjacent) / len(adjacent)) /
                     (sum(opposite) / len(opposite))
                     if sum(opposite) else 0.0))

    # Colour-quantized Cartesian streams.
    global_mean = [chan_sum[c] / interior for c in range(3)]

    def cartesian_stream(acc, size, quantizer):
        kept = []
        empty_kept = 0
        for iy in range(size):
            for ix in range(size):
                centre_x = cx - radius + (ix + 0.5) * (2.0 * radius / size)
                centre_y = cy - radius + (iy + 0.5) * (2.0 * radius / size)
                if (centre_x - cx) ** 2 + (centre_y - cy) ** 2 > r_in * r_in:
                    continue
                cell = acc[iy * size + ix]
                if cell[0]:
                    means = [cell[c + 1] / cell[0] for c in range(3)]
                else:
                    empty_kept += 1
                    means = list(global_mean)
                kept.append(quantizer(means))
        return bytes(kept), empty_kept

    def quantize_332(means):
        r, g, b = [min(255, max(0, int(round(m)))) for m in means]
        return ((r >> 5) << 5) | ((g >> 5) << 2) | (b >> 6)

    def quantize_222(means):
        r, g, b = [min(255, max(0, int(round(m)))) for m in means]
        return ((r >> 6) << 4) | ((g >> 6) << 2) | (b >> 6)

    for name, acc, size, quantizer in (
            ("colour_cart32_332", cart32, 32, quantize_332),
            ("colour_cart32_222", cart32, 32, quantize_222),
            ("colour_cart16_332", cart16, 16, quantize_332)):
        seq, empty_kept = cartesian_stream(acc, size, quantizer)
        print("COLOUR stream=%s kept_cells=%d empty_kept=%d"
              % (name, len(seq), empty_kept))
        streams.append((name, "colour", seq, None))

    # LSB-plane streams.
    for c, channel in enumerate(("R", "G", "B", "A")):
        bits_census("lsb_row_" + channel, row_bits[c])
        streams.append(("lsb_row_%s_msb" % channel, "lsb",
                        pack_bits(row_bits[c], True), LSB_ROW_CAP))
        streams.append(("lsb_row_%s_lsb" % channel, "lsb",
                        pack_bits(row_bits[c], False), LSB_ROW_CAP))
    for c, channel in enumerate(("R", "G", "B")):
        bits_census("lsb_col_" + channel, col_bits[c])
        streams.append(("lsb_col_%s_msb" % channel, "lsb",
                        pack_bits(col_bits[c], True), LSB_COL_CAP))

    assert len(streams) == 38, "stream count by construction"
    for name, _family, seq, _cap in streams:
        assert len(seq) > 0, "empty stream " + name
        assert all(0 <= value <= 255 for value in seq), "byte range"
        stream_census(name, seq)

    cand = Candidates(s_bytes)
    expected = 0
    for name, family, seq, cap in streams:
        offsets = window_offsets(len(seq), cap)
        expected += len(offsets) * 2 + 22
        for offset in offsets:
            cand.add_window(seq[offset:offset + 32], family + "_window")
        cand.add_exact_forms(seq, family + "_exact")
    assert cand.generated == expected, \
        "generated accounting drift: %d vs %d" % (cand.generated, expected)
    assert cand.generated <= GENERATED_MAX, "generated bound"
    for family in sorted(cand.family):
        gen, uniq = cand.family[family]
        print("FAMILY %s generated=%d unique_new=%d" % (family, gen, uniq))

    hits_k = 0
    hits_d = 0
    for scalar in cand.seen:
        point = oracle.mul_jac(scalar)
        if point is None:
            continue
        if point[0] % oracle.N == r_value:
            hits_k += 1
        if oracle.compress(point) == oracle.TARGET_PUBKEY:
            hits_d += 1
    hits = hits_k + hits_d
    if hits:
        print("HIT count=%d" % hits)
    print("CANDIDATES attempts=%d unique=%d invalid=%d hits_k=%d "
          "hits_d=%d elapsed=%.2fs"
          % (cand.generated, len(cand.seen), cand.invalid, hits_k,
             hits_d, elapsed()))
    print("SUMMARY attempts=%d unique=%d hits=%d elapsed=%.2fs"
          % (cand.generated, len(cand.seen), hits, elapsed()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
