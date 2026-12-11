#!/usr/bin/env python3
"""Seat 119 -- coin tick alignment census (Batch 12, CI only).

Seat 110 ranked this ninth: the coin interior/colour channels are
dead (064/085), but the claimed 34 coin-rim ticks (community count,
seat 091 record; 17 separators = half of 34) were never measured
in-repo. This is a measurement seat first, not role hunting.

Method, pre-registered here and in FINDINGS.md:
  1. Stdlib PNG decode (seat 064 route, copied), coin located from
     saturated pixels by bounding box (seat 064), never asserted.
  2. Rim angular census: 720 angle bins (0.5 deg, image coords
     atan2(dy, dx)) x 4 radial bands (0.84-0.90, 0.90-0.95,
     0.95-1.00, 1.00-1.05 of coin radius R; the last is an outside
     control band) x 5 signals (mean luminance, mean channel
     spread, dark fraction lum<128, saturated fraction spread>40,
     mean alpha). Each series is detrended (circular 61-bin moving
     average removed) and smoothed (3-bin). Peaks of both signs are
     counted at 3/4/5 robust sigma (MAD) with 4-degree minimum
     separation: 40 detector rows, counts printed for all. No tick
     count is asserted; a count other than 34 is reported, exit 0.
  3. Primary detector, chosen by a rule fixed in advance that does
     not target 34: among inner-band (first three bands) detectors
     at 4 sigma with 20..60 peaks, the highest median peak strength
     in sigma units; ties break by band/signal/sign list order.
     Its tick angles (parabolic-refined), spacings and Fourier
     harmonic census (m=8..64, m=34 singled out) are printed.
  4. Emoji angles measured, not formula-assumed: foreground mask,
     sqrt-spiral fit and nearest-centre assignment by the seat
     016/063/089 route; filled-cell centroid angles about the coin
     centre. Fitted-centre angles and arm/sel9/inner-quartile
     subsets are printed as secondary, exploratory statistics.
  5. Alignment: mean nearest tick-to-emoji angular distance vs a
     rotation control (tick set rotated in 0.5-degree steps,
     offsets within 2 degrees of identity excluded).
  6. Scalars ONLY if the pre-registered gate passes in full:
     primary tick count in 30..38, spacing CV <= 0.20, rotation
     p <= 0.01, and z = (mean_rot - S0)/sd_rot >= 2.5, all on the
     primary detector and all filled measured emoji. Subsets and
     secondary detectors can never trigger scalars. If the gate
     fails, generated=0 and the census is the result.
  7. If the gate passes, bounded tick-derived byte streams
     (nearest-emoji index, reversed index, angle byte, spacing
     byte, nearest-distance byte, nearest first-codepoint low
     byte) are windowed/exact-formed and checked as k, d and c
     (c*R == Q, seat 110 standard oracle). Generated <= 144 by
     construction (asserted). A hit prints HIT + family + role
     only -- never the scalar, never a stream, never the nearest
     index sequence.

Deterministic, pure stdlib, exit 0 on every diagnostic path
(coin not isolated, fit failure, tick count != 34, gate failure).
No local execution was performed (CI-only law).
"""

import bisect
import csv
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
CSV_PATH = ROOT / "experiments" / "002-emoji-transcription" / "transcription.csv"
sys.path.insert(0, str(ROOT / "tools"))
import oracle  # noqa: E402

SAT_LO = 40
BINS = 720                # 0.5 degree per bin
BANDS = ((0.84, 0.90), (0.90, 0.95), (0.95, 1.00), (1.00, 1.05))
SIGNALS = ("lum", "spread", "dark_frac", "sat_frac", "alpha")
THRESHOLDS = (3.0, 4.0, 5.0)
MIN_SEP_BINS = 8          # 4 degrees; claimed spacing is ~10.6 deg
DETREND_BINS = 61         # ~30.5 degrees, about 3 claimed periods
PRIMARY_MIN_PEAKS = 20
PRIMARY_MAX_PEAKS = 60
GATE_COUNT_LO = 30
GATE_COUNT_HI = 38
GATE_CV_MAX = 0.20
GATE_P_MAX = 0.01
GATE_Z_MIN = 2.5
GENERATED_MAX = 144
GA = 2.0 * math.pi / ((1.0 + math.sqrt(5.0)) / 2.0) ** 2
STRIDE = 2                # mask sampling, seats 016/063/089
AREA_MIN = 20             # filled-cell threshold, sampled px (016)
SEL = [11, 41, 43, 91, 137, 161, 171, 177, 217]
H_BODY = bytes.fromhex(
    "1dffd7ff0d400f0afcc3fdcefc0d400"
    "f0da10f3a390f77ff0d400f68fe0d080f")


def elapsed():
    return time.time() - T0


def median(values):
    ordered = sorted(values)
    n = len(ordered)
    if n == 0:
        return 0.0
    mid = n // 2
    if n % 2:
        return ordered[mid]
    return 0.5 * (ordered[mid - 1] + ordered[mid])


def mean(values):
    return sum(values) / len(values) if values else 0.0


def pstdev(values):
    if not values:
        return 0.0
    mu = mean(values)
    return math.sqrt(mean([(v - mu) ** 2 for v in values]))


# ---------------------------------------------------------------- anchors

def anchors():
    header, r_value, s_value = oracle.decode_signature()
    assert header == 39, "signature header"
    s_bytes = list(s_value.to_bytes(9, "big"))
    assert all(b % 2 == 1 for b in s_bytes), "s bytes all odd"
    assert sorted(s_bytes) == SEL, "s significant bytes"
    rows = []
    with open(CSV_PATH, newline="", encoding="utf-8") as fh:
        for rec in csv.DictReader(fh):
            cps = [int(tok, 16) for tok in rec["codepoints_hex"].split()]
            rows.append((int(rec["index"]), rec["arm"].strip(), cps))
    rows.sort(key=lambda row: row[0])
    assert len(rows) == 256
    assert [row[0] for row in rows] == list(range(1, 257))
    assert all(rows[i][1] == "A" for i in range(0, 256, 2))
    assert all(rows[i][1] == "B" for i in range(1, 256, 2))
    by_pos = dict((row[0], row) for row in rows)
    assert all(by_pos[p][1] == "A" for p in SEL), "sel9 all arm A"
    low = bytes(cp & 255 for p in SEL for cp in by_pos[p][2])
    assert low == H_BODY, "sel9 low bytes == H body"
    assert oracle.mul_jac(1) == oracle.G, "mul_jac generator control"
    seat110 = ROOT / "experiments" / "110-synthesis-batch12" / "FINDINGS.md"
    with open(seat110, encoding="utf-8") as fh:
        ranking = fh.read()
    for needle in ("Coin tick alignment census", "34-tick rim"):
        assert needle in ranking, needle
    print("ANCHOR ok=True header=%d s_bytes=%d sel9=%s"
          % (header, len(s_bytes), ",".join(str(p) for p in SEL)))
    return r_value, rows


# ---------------------------------------------------------------- PNG decode
# Seat 064 route, copied: chunk walk with CRC, zlib inflate, SWAR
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
        elif f == 2:
            x = add_bytes(int.from_bytes(line, "little"),
                          int.from_bytes(prev, "little"), rowbytes)
            cur = bytearray(x.to_bytes(rowbytes, "little"))
        elif f == 1:
            x = int.from_bytes(line, "little")
            shift = bpp
            while shift < rowbytes:
                x = add_bytes(x, (x << (8 * shift)) & full, rowbytes)
                shift *= 2
            cur = bytearray(x.to_bytes(rowbytes, "little"))
        elif f == 3:
            cur = bytearray(rowbytes)
            for i in range(bpp):
                cur[i] = (line[i] + (prev[i] >> 1)) & 255
            for i in range(bpp, rowbytes):
                cur[i] = (line[i] + ((cur[i - bpp] + prev[i]) >> 1)) & 255
        elif f == 4:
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
        row = row[0::2]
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


# ---------------------------------------------------------------- coin locate
# Seat 064: saturated-pixel bounding box; centre = bbox centre,
# R = mean half-extent. Failure is a diagnostic, never an assert.

def locate_coin(rows, width, height):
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
    x_lo = max(0, xs[0] - 20)
    x_hi = min(width - 1, xs[-1] + 20)
    y_lo = max(0, ys[0] - 20)
    y_hi = min(height - 1, ys[-1] + 20)
    stride = 1
    if (x_hi - x_lo + 1) * (y_hi - y_lo + 1) > 900 * 900:
        stride = 2
    count = 0
    sumx = sumy = 0
    minx = miny = None
    maxx = maxy = None
    for y in range(y_lo, y_hi + 1, stride):
        row = rows[y]
        for x in range(x_lo, x_hi + 1, stride):
            i = 4 * x
            if row[i + 3] < 128:
                continue
            spread = max(row[i], row[i + 1], row[i + 2]) - \
                min(row[i], row[i + 1], row[i + 2])
            if spread > SAT_LO:
                count += 1
                sumx += x
                sumy += y
                minx = x if minx is None or x < minx else minx
                maxx = x if maxx is None or x > maxx else maxx
                miny = y if miny is None or y < miny else miny
                maxy = y if maxy is None or y > maxy else maxy
    if count < 100 or minx is None:
        print("COIN diagnostic saturated count=%d too small" % count)
        return None
    cx = (minx + maxx) / 2.0
    cy = (miny + maxy) / 2.0
    box_w = maxx - minx + 1
    box_h = maxy - miny + 1
    radius = (box_w + box_h) / 4.0
    area = count * stride * stride
    print("COIN centre=(%.2f,%.2f) radius=%.2f bbox_w=%d bbox_h=%d "
          "aspect=%.4f fill_ratio=%.4f centroid=(%.2f,%.2f) "
          "centroid_offset_frac_R=%.4f scan_stride=%d"
          % (cx, cy, radius, box_w, box_h, box_w / box_h,
             area / (math.pi * radius * radius),
             sumx / count, sumy / count,
             math.hypot(sumx / count - cx, sumy / count - cy) / radius,
             stride))
    if radius < 16.0:
        print("COIN diagnostic radius %.2f too small" % radius)
        return None
    return {"cx": cx, "cy": cy, "radius": radius}


# ---------------------------------------------------------------- rim census

def rim_signals(rows, width, height, coin):
    """Per band/signal angular series over BINS bins, plus counts."""
    cx, cy, radius = coin["cx"], coin["cy"], coin["radius"]
    reach = BANDS[-1][1] * radius
    x_lo = max(0, int(math.floor(cx - reach)))
    x_hi = min(width - 1, int(math.ceil(cx + reach)))
    y_lo = max(0, int(math.floor(cy - reach)))
    y_hi = min(height - 1, int(math.ceil(cy + reach)))
    # acc[band][bin] = [count, lum, spread, dark, sat, alpha]
    acc = [[[0, 0, 0, 0, 0, 0] for _ in range(BINS)] for _ in BANDS]
    for y in range(y_lo, y_hi + 1):
        row = rows[y]
        dy = y - cy
        for x in range(x_lo, x_hi + 1):
            dx = x - cx
            frac = math.hypot(dx, dy) / radius
            band = -1
            for b in range(len(BANDS)):
                if BANDS[b][0] <= frac < BANDS[b][1]:
                    band = b
                    break
            if band < 0:
                continue
            angle = math.degrees(math.atan2(dy, dx)) % 360.0
            bin_idx = int(angle / 360.0 * BINS)
            if bin_idx >= BINS:
                bin_idx = BINS - 1
            i = 4 * x
            red, green, blue, alpha = row[i], row[i + 1], row[i + 2], row[i + 3]
            lum = (2126 * red + 7152 * green + 722 * blue) // 10000
            spread = max(red, green, blue) - min(red, green, blue)
            cell = acc[band][bin_idx]
            cell[0] += 1
            cell[1] += lum
            cell[2] += spread
            cell[3] += 1 if lum < 128 else 0
            cell[4] += 1 if spread > SAT_LO else 0
            cell[5] += alpha
    series = {}
    for b in range(len(BANDS)):
        counts = [acc[b][k][0] for k in range(BINS)]
        print("RIM band=%.2f-%.2fR pixels=%d bin_pixels_min=%d "
              "bin_pixels_max=%d empty_bins=%d"
              % (BANDS[b][0], BANDS[b][1], sum(counts), min(counts),
                 max(counts), sum(1 for c in counts if c == 0)))
        for s, name in enumerate(SIGNALS):
            slot = s + 1
            filled = [acc[b][k][slot] / acc[b][k][0]
                      for k in range(BINS) if acc[b][k][0]]
            fallback = mean(filled)
            values = []
            for k in range(BINS):
                if acc[b][k][0]:
                    values.append(acc[b][k][slot] / acc[b][k][0])
                else:
                    values.append(fallback)
            series[(b, name)] = values
            print("RIM band=%.2f-%.2fR signal=%s mean=%.4f min=%.4f "
                  "max=%.4f" % (BANDS[b][0], BANDS[b][1], name,
                                mean(values), min(values), max(values)))
    return series


def detrend_smooth(values):
    """Remove circular DETREND_BINS moving average, then 3-bin smooth."""
    n = len(values)
    half = DETREND_BINS // 2
    doubled = values + values + values
    prefix = [0.0]
    for v in doubled:
        prefix.append(prefix[-1] + v)
    residual = []
    for k in range(n):
        centre = k + n
        window_sum = prefix[centre + half + 1] - prefix[centre - half]
        residual.append(values[k] - window_sum / DETREND_BINS)
    smoothed = []
    for k in range(n):
        smoothed.append((residual[k - 1] + residual[k]
                         + residual[(k + 1) % n]) / 3.0)
    return smoothed


def robust_sigma(values):
    med = median(values)
    mad = median([abs(v - med) for v in values])
    return 1.4826 * mad, med


def detect_peaks(smoothed, sign, threshold_sigma):
    """Local extrema of sign*smoothed at >= threshold robust sigma,
    non-maximum suppressed to MIN_SEP_BINS. Returns list of
    (bin, strength_sigma) sorted by bin. Empty if sigma is zero."""
    sigma, _med = robust_sigma(smoothed)
    if sigma <= 0.0:
        return [], sigma
    n = len(smoothed)
    candidates = []
    for k in range(n):
        value = sign * smoothed[k]
        prev_v = sign * smoothed[k - 1]
        next_v = sign * smoothed[(k + 1) % n]
        if value >= prev_v and value > next_v \
                and value >= threshold_sigma * sigma:
            candidates.append((k, value / sigma))
    # Strongest first; deterministic tie-break by bin.
    candidates.sort(key=lambda item: (-item[1], item[0]))
    accepted = []
    for bin_idx, strength in candidates:
        ok = True
        for other_bin, _other_strength in accepted:
            dist = abs(bin_idx - other_bin)
            dist = min(dist, n - dist)
            if dist < MIN_SEP_BINS:
                ok = False
                break
        if ok:
            accepted.append((bin_idx, strength))
    accepted.sort()
    return accepted, sigma


def refined_angles(smoothed, sign, peaks):
    """Parabolic peak refinement; angles in degrees, ascending."""
    n = len(smoothed)
    angles = []
    for bin_idx, _strength in peaks:
        a = sign * smoothed[bin_idx - 1]
        b = sign * smoothed[bin_idx]
        c = sign * smoothed[(bin_idx + 1) % n]
        denom = a - 2.0 * b + c
        delta = 0.5 * (a - c) / denom if denom != 0.0 else 0.0
        if delta > 1.0:
            delta = 1.0
        if delta < -1.0:
            delta = -1.0
        angles.append(((bin_idx + 0.5 + delta) * 360.0 / n) % 360.0)
    angles.sort()
    return angles


def fourier_census(smoothed, label):
    n = len(smoothed)
    amps = {}
    for m in range(8, 65):
        re = 0.0
        im = 0.0
        for k in range(n):
            phase = 2.0 * math.pi * m * k / n
            re += smoothed[k] * math.cos(phase)
            im -= smoothed[k] * math.sin(phase)
        amps[m] = 2.0 * math.hypot(re, im) / n
    ranked = sorted(amps.items(), key=lambda kv: (-kv[1], kv[0]))
    neighbours = [amps[m] for m in range(24, 45) if m != 34]
    ratio = amps[34] / median(neighbours) if median(neighbours) > 0 else 0.0
    print("FOURIER %s top5_m=%s amp34=%.5f amp34_over_median_m24_44=%.3f"
          % (label,
             ",".join("%d:%.5f" % (m, a) for m, a in ranked[:5]),
             amps[34], ratio))
    return amps


def detector_census(series):
    """All 40 detector rows; returns (primary, detrended cache).
    Primary rule is fixed in the module docstring and does not
    target the claimed count 34."""
    detrended = {}
    rows_out = []
    exact34 = []
    for b in range(len(BANDS)):
        for name in SIGNALS:
            smoothed = detrend_smooth(series[(b, name)])
            detrended[(b, name)] = smoothed
            for sign in (-1, 1):
                counts = []
                peaks_by_threshold = {}
                sigma = 0.0
                for threshold in THRESHOLDS:
                    peaks, sigma = detect_peaks(smoothed, sign, threshold)
                    counts.append(len(peaks))
                    peaks_by_threshold[threshold] = peaks
                peaks4 = peaks_by_threshold[4.0]
                strengths = [s for _bin, s in peaks4]
                med_strength = median(strengths) if strengths else 0.0
                label = "band%d_%s_sign%+d" % (b, name, sign)
                print("DETECTOR %s band=%.2f-%.2fR sigma=%.5f "
                      "count3=%d count4=%d count5=%d "
                      "median_strength4_sigma=%.2f"
                      % (label, BANDS[b][0], BANDS[b][1], sigma,
                         counts[0], counts[1], counts[2], med_strength))
                if counts[1] == 34:
                    exact34.append(label)
                rows_out.append({
                    "label": label, "band": b, "signal": name,
                    "sign": sign, "counts": counts, "peaks4": peaks4,
                    "median_strength": med_strength, "sigma": sigma,
                })
    count4_values = [row["counts"][1] for row in rows_out]
    print("DETECTOR summary rows=%d count4_min=%d count4_median=%.1f "
          "count4_max=%d rows_count4_exact34=%d labels_exact34=%s "
          "rows_count4_30_38=%d"
          % (len(rows_out), min(count4_values), median(count4_values),
             max(count4_values), len(exact34), ",".join(exact34),
             sum(1 for c in count4_values if 30 <= c <= 38)))
    eligible = [row for row in rows_out
                if row["band"] < 3
                and PRIMARY_MIN_PEAKS <= row["counts"][1] <= PRIMARY_MAX_PEAKS]
    eligible.sort(key=lambda row: (-row["median_strength"], row["band"],
                                   SIGNALS.index(row["signal"]),
                                   row["sign"]))
    print("DETECTOR primary_eligible=%d top5=%s"
          % (len(eligible),
             ",".join("%s:n=%d:med=%.2f" % (row["label"], row["counts"][1],
                                            row["median_strength"])
                      for row in eligible[:5])))
    primary = eligible[0] if eligible else None
    return primary, detrended


# ---------------------------------------------------------------- emoji angles
# Seat 016/063/089 route, adapted to full-resolution rows sampled at
# STRIDE: foreground mask, sqrt-spiral fit (sign +1 stage-1 control),
# nearest-centre assignment, centroid refit, one reassignment.
# Filled-cell count is printed, never asserted.

def build_mask(rows, width, height):
    sample = Counter()
    for y in range(0, height, 4):
        row = rows[y]
        for x in range(0, width, 4):
            i = 4 * x
            sample[(row[i], row[i + 1], row[i + 2], row[i + 3])] += 1
    total = sum(sample.values())
    top = sample.most_common(5)
    transparent = sum(n for c, n in sample.items() if c[3] < 128)
    print("PIXEL sample_stride4=%d distinct=%d top=%s transparent_frac=%.4f"
          % (total, len(sample), [(c, n) for c, n in top],
             transparent / total))
    mw = (width + STRIDE - 1) // STRIDE
    mh = (height + STRIDE - 1) // STRIDE
    alpha_table = bytes(1 if v >= 128 else 0 for v in range(256))
    mask = bytearray()
    if transparent / total > 0.20:
        print("PIXEL foreground rule alpha>=128")
        for sy in range(mh):
            row = rows[sy * STRIDE]
            mask += row[3::4 * STRIDE].translate(alpha_table)[:mw]
    else:
        bg = top[0][0]
        print("PIXEL foreground rule alpha>=128 and channel diff "
              "from bg %s > 24" % (bg,))
        tables = [bytes(1 if abs(v - bg[c]) > 24 else 0 for v in range(256))
                  for c in range(3)]
        for sy in range(mh):
            row = rows[sy * STRIDE]
            acc = 0
            for c in range(3):
                part = row[c::4 * STRIDE].translate(tables[c])[:mw]
                acc |= int.from_bytes(part, "little")
            alpha = row[3::4 * STRIDE].translate(alpha_table)[:mw]
            acc &= int.from_bytes(alpha, "little")
            mask += acc.to_bytes(mw, "little")
    assert len(mask) == mw * mh, "mask size mismatch"
    fg = [i for i, v in enumerate(mask) if v]
    print("MASK stride=%d size=%dx%d fg_sampled=%d fg_frac=%.4f "
          "elapsed=%.2fs" % (STRIDE, mw, mh, len(fg),
                             len(fg) / (mw * mh), elapsed()))
    return mask, mw, mh, fg


def model_points(cfg, rmax):
    pts = []
    for n in range(256):
        r = rmax * cfg["scale"] * math.sqrt((n + cfg["p1"]) / (255.0 + cfg["p1"]))
        th = cfg["sign"] * n * GA
        pts.append((r * math.cos(th), r * math.sin(th)))
    return pts


def centers_of(cfg, rmax):
    pts = model_points(cfg, rmax)
    ct, st = math.cos(cfg["theta0"]), math.sin(cfg["theta0"])
    return [(cfg["cx"] + x * ct - y * st, cfg["cy"] + x * st + y * ct)
            for (x, y) in pts]


class Density:
    """Integral image of the mask at stride 4, for box scoring (016)."""

    def __init__(self, mask, mw, mh):
        self.iw = (mw + 1) // 2
        self.ih = (mh + 1) // 2
        integ = [[0] * (self.iw + 1) for _ in range(self.ih + 1)]
        for sy in range(self.ih):
            rowsum = 0
            mbase = (2 * sy) * mw
            above = integ[sy]
            cur = integ[sy + 1]
            for sx in range(self.iw):
                rowsum += mask[mbase + 2 * sx]
                cur[sx + 1] = above[sx + 1] + rowsum
        self.integ = integ

    def score(self, cfg, rmax, subset, pts=None):
        if pts is None:
            pts = model_points(cfg, rmax)
        if subset:
            pts = pts[::4]
        ct, st = math.cos(cfg["theta0"]), math.sin(cfg["theta0"])
        cx, cy = cfg["cx"], cfg["cy"]
        integ, iw, ih = self.integ, self.iw, self.ih
        half = 3
        total = 0
        for (x, y) in pts:
            px = cx + x * ct - y * st
            py = cy + x * st + y * ct
            ux = int(px // 4)
            uy = int(py // 4)
            x1 = max(0, ux - half)
            x2 = min(iw, ux + half + 1)
            y1 = max(0, uy - half)
            y2 = min(ih, uy + half + 1)
            if x2 <= x1 or y2 <= y1:
                total -= 20
                continue
            total += (integ[y2][x2] - integ[y1][x2]
                      - integ[y2][x1] + integ[y1][x1])
        return total


PARAM_STEPS = {
    "theta0": (0.01, 0.0002),
    "scale": (0.01, 0.0005),
    "cx": (8.0, 0.5),
    "cy": (8.0, 0.5),
    "p1": (0.25, 0.002),
}
PARAM_BOUNDS = {"scale": (0.75, 1.20), "p1": (0.01, 10.0)}


def hill_climb(cfg, objective, width, height):
    cfg = dict(cfg)
    best = objective(cfg)
    steps = dict((k, v[0]) for k, v in PARAM_STEPS.items())
    for _round in range(120):
        improved = False
        for key in ("theta0", "scale", "cx", "cy", "p1"):
            step = steps[key]
            for delta in (step, -step):
                trial = dict(cfg)
                trial[key] = cfg[key] + delta
                if key in PARAM_BOUNDS:
                    lo, hi = PARAM_BOUNDS[key]
                    if trial[key] < lo or trial[key] > hi:
                        continue
                if key == "cx" and not (0.0 <= trial[key] <= width):
                    continue
                if key == "cy" and not (0.0 <= trial[key] <= height):
                    continue
                val = objective(trial)
                if val > best:
                    cfg, best = trial, val
                    improved = True
        if not improved:
            done = True
            for key in steps:
                if steps[key] > PARAM_STEPS[key][1]:
                    steps[key] *= 0.5
                    done = False
            if done:
                break
    cfg["score"] = best
    return cfg


def fit_spiral(mask, mw, mh, cx0, cy0, rmax, width, height):
    density = Density(mask, mw, mh)
    cfgs = []
    for sign in (-1, 1):
        for scale in (0.95, 0.985, 1.02):
            for p1 in (0.5, 1.0, 2.0):
                cfgs.append({"sign": sign, "scale": scale, "p1": p1,
                             "theta0": 0.0, "cx": cx0, "cy": cy0,
                             "score": None})
    evals = 0
    for cfg in cfgs:
        cfg_pts = model_points(cfg, rmax)
        best_theta, best_score = 0.0, None
        for deg in range(360):
            cfg["theta0"] = math.radians(deg)
            s = density.score(cfg, rmax, subset=True, pts=cfg_pts)
            evals += 1
            if best_score is None or s > best_score:
                best_theta, best_score = cfg["theta0"], s
        cfg["theta0"] = best_theta
        cfg["score"] = best_score
    cfgs.sort(key=lambda c: -c["score"])
    print("MODEL stage1 configs=%d theta_evals=%d best_sign=%+d "
          "best_score=%d elapsed=%.2fs"
          % (len(cfgs), evals, cfgs[0]["sign"], cfgs[0]["score"], elapsed()))
    refined = []
    for cfg in cfgs[:3]:
        rc = hill_climb(cfg, lambda t: density.score(t, rmax, subset=False),
                        width, height)
        refined.append(rc)
        print("MODEL refined sign=%+d scale=%.4f theta0_deg=%.3f "
              "center=(%.1f,%.1f) p1=%.4f density_score=%d"
              % (rc["sign"], rc["scale"], math.degrees(rc["theta0"]) % 360.0,
                 rc["cx"], rc["cy"], rc["p1"], rc["score"]))
    refined.sort(key=lambda c: -c["score"])
    return refined[0]


def assign_cells(fg, mw, centers, coin):
    """Nearest-centre assignment (016 rules: coin disc excluded,
    >100 px from every centre unassigned; 128-px buckets make the
    3x3 search exact for the 100-px rule)."""
    cell_px = 128
    grid = {}
    for n in range(256):
        key = (int(centers[n][0] // cell_px), int(centers[n][1] // cell_px))
        grid.setdefault(key, []).append(n)
    grid_get = grid.get
    cells = [{"n": n, "area": 0, "sumx": 0, "sumy": 0} for n in range(256)]
    coin_pixels = unassigned = 0
    coin_r2 = coin["radius"] ** 2
    for idx in fg:
        x = (idx % mw) * STRIDE
        y = (idx // mw) * STRIDE
        if (x - coin["cx"]) ** 2 + (y - coin["cy"]) ** 2 < coin_r2:
            coin_pixels += 1
            continue
        gx, gy = int(x // cell_px), int(y // cell_px)
        best_n, best_d2 = -1, None
        for by in range(gy - 1, gy + 2):
            for bx in range(gx - 1, gx + 2):
                for n in grid_get((bx, by), ()):
                    dx = x - centers[n][0]
                    dy = y - centers[n][1]
                    d2 = dx * dx + dy * dy
                    if best_d2 is None or d2 < best_d2:
                        best_d2, best_n = d2, n
        if best_n < 0 or best_d2 is None or best_d2 > 100.0 * 100.0:
            unassigned += 1
            continue
        cell = cells[best_n]
        cell["area"] += 1
        cell["sumx"] += x
        cell["sumy"] += y
    return cells, coin_pixels, unassigned


def emoji_geometry(rows, width, height, coin):
    """Returns dict with measured/fitted per-cell angles about the
    coin centre, or None on a printed diagnostic."""
    mask, mw, mh, fg = build_mask(rows, width, height)
    if len(fg) < 1000:
        print("DIAGNOSTIC too few foreground pixels=%d" % len(fg))
        return None
    radii = sorted(math.hypot((idx % mw) * STRIDE - coin["cx"],
                               (idx // mw) * STRIDE - coin["cy"])
                   for idx in fg)
    rmax = radii[int(0.995 * (len(radii) - 1))]
    print("GEOMETRY fg_radius_p995=%.1f max=%.1f coin_radius=%.1f"
          % (rmax, radii[-1], coin["radius"]))
    if rmax <= coin["radius"]:
        print("DIAGNOSTIC fg radius does not exceed coin radius")
        return None
    cfg = fit_spiral(mask, mw, mh, coin["cx"], coin["cy"], rmax,
                     width, height)
    centers = centers_of(cfg, rmax)
    cells, coin_px, unassigned = assign_cells(fg, mw, centers, coin)
    fixed = dict((c["n"], (c["area"], c["sumx"] / c["area"],
                           c["sumy"] / c["area"]))
                 for c in cells if c["area"] >= AREA_MIN)
    print("REFIT cells_area_ge_%d=%d coin_pixels=%d unassigned=%d "
          "elapsed=%.2fs" % (AREA_MIN, len(fixed), coin_px, unassigned,
                             elapsed()))

    def refit_objective(trial):
        trial_centers = centers_of(trial, rmax)
        num = den = 0.0
        for n, (area, ccx, ccy) in fixed.items():
            dx = ccx - trial_centers[n][0]
            dy = ccy - trial_centers[n][1]
            num += area * (dx * dx + dy * dy)
            den += area
        return -math.sqrt(num / den) if den else -1e9

    rms_before = -refit_objective(cfg) if fixed else float("nan")
    if fixed:
        cfg = hill_climb(cfg, refit_objective, width, height)
        centers = centers_of(cfg, rmax)
        cells, coin_px, unassigned = assign_cells(fg, mw, centers, coin)
    rms_after = -refit_objective(cfg) if fixed else float("nan")
    offset = math.hypot(cfg["cx"] - coin["cx"], cfg["cy"] - coin["cy"])
    print("MODEL final sign=%+d scale=%.4f theta0_deg=%.3f "
          "center=(%.1f,%.1f) p1=%.4f centroid_rms_before=%.2f "
          "centroid_rms_after=%.2f coin_pixels=%d unassigned=%d "
          "fitted_centre_offset_from_coin=%.2f offset_frac_R=%.4f "
          "elapsed=%.2fs"
          % (cfg["sign"], cfg["scale"], math.degrees(cfg["theta0"]) % 360.0,
             cfg["cx"], cfg["cy"], cfg["p1"], rms_before, rms_after,
             coin_px, unassigned, offset, offset / coin["radius"],
             elapsed()))
    measured = {}   # cell n (0-based) -> (angle_deg, radius_px)
    fitted = {}
    missing = []
    for cell in cells:
        n = cell["n"]
        pred_x, pred_y = centers[n]
        fitted[n] = (math.degrees(math.atan2(pred_y - coin["cy"],
                                             pred_x - coin["cx"])) % 360.0,
                     math.hypot(pred_x - coin["cx"], pred_y - coin["cy"]))
        if cell["area"] >= AREA_MIN:
            cent_x = cell["sumx"] / cell["area"]
            cent_y = cell["sumy"] / cell["area"]
            measured[n] = (
                math.degrees(math.atan2(cent_y - coin["cy"],
                                        cent_x - coin["cx"])) % 360.0,
                math.hypot(cent_x - coin["cx"], cent_y - coin["cy"]))
        else:
            missing.append(n + 1)
    print("CELLS filled=%d/256 missing=%d missing_positions_1based=%s"
          % (len(measured), len(missing), missing))
    if len(measured) < 100:
        print("DIAGNOSTIC filled cells=%d below 100; alignment not run"
              % len(measured))
        return None
    return {"measured": measured, "fitted": fitted, "cfg": cfg}


# ---------------------------------------------------------------- alignment

def nearest_distances(tick_angles, emoji_angles_sorted):
    """Per tick, circular distance to nearest emoji angle (degrees)."""
    ext = ([a - 360.0 for a in emoji_angles_sorted]
           + emoji_angles_sorted
           + [a + 360.0 for a in emoji_angles_sorted])
    dists = []
    for angle in tick_angles:
        pos = bisect.bisect_left(ext, angle)
        best = 360.0
        for cand_idx in (pos - 1, pos):
            if 0 <= cand_idx < len(ext):
                diff = abs(ext[cand_idx] - angle) % 360.0
                diff = min(diff, 360.0 - diff)
                if diff < best:
                    best = diff
        dists.append(best)
    return dists


def alignment_stats(label, tick_angles, emoji_items):
    """emoji_items: list of (cell_n, angle_deg). Prints S0 and the
    rotation control; returns a dict. The gate uses only the
    primary call (all filled measured emoji)."""
    emoji_angles = sorted(angle for _n, angle in emoji_items)
    dists = nearest_distances(tick_angles, emoji_angles)
    s0 = mean(dists)
    frac1 = mean([1.0 if d <= 1.0 else 0.0 for d in dists])
    frac2 = mean([1.0 if d <= 2.0 else 0.0 for d in dists])
    rot_means = []
    offset = 0.0
    while offset < 360.0:
        if offset >= 2.0 and offset <= 358.0:
            rotated = [(a + offset) % 360.0 for a in tick_angles]
            rot_means.append(mean(nearest_distances(rotated, emoji_angles)))
        offset += 0.5
    rot_mean = mean(rot_means)
    rot_sd = pstdev(rot_means)
    rot_sorted = sorted(rot_means)
    p_rot = (1.0 + sum(1 for v in rot_means if v <= s0)) / (1.0 + len(rot_means))
    z_value = (rot_mean - s0) / rot_sd if rot_sd > 0 else 0.0
    print("ALIGN %s emoji=%d ticks=%d mean_nearest_deg=%.4f "
          "median_nearest_deg=%.4f max_nearest_deg=%.4f "
          "frac_within_1deg=%.3f frac_within_2deg=%.3f "
          "rot_n=%d rot_mean=%.4f rot_sd=%.4f rot_p05=%.4f "
          "rot_min=%.4f p_rot=%.4f z=%.3f"
          % (label, len(emoji_items), len(tick_angles), s0,
             median(dists), max(dists), frac1, frac2, len(rot_means),
             rot_mean, rot_sd,
             rot_sorted[int(0.05 * (len(rot_sorted) - 1))],
             rot_sorted[0], p_rot, z_value))
    return {"label": label, "s0": s0, "dists": dists, "p_rot": p_rot,
            "z": z_value, "rot_mean": rot_mean, "rot_sd": rot_sd,
            "frac1": frac1, "frac2": frac2}


def nearest_cells(tick_angles, emoji_items):
    """Per tick, (cell_n, distance_deg) of the nearest emoji angle.
    The index sequence itself is never printed."""
    out = []
    for angle in tick_angles:
        best_n, best_d = None, 360.0
        for n, emoji_angle in emoji_items:
            diff = abs(emoji_angle - angle) % 360.0
            diff = min(diff, 360.0 - diff)
            if diff < best_d:
                best_n, best_d = n, diff
        out.append((best_n, best_d))
    return out


# ---------------------------------------------------------------- candidates
# Only reached if the gate passes. Bounded by construction:
# 6 streams, each at most (38-31) windows x2 endian + 6 exact forms
# = 20 generated, total <= 120 <= GENERATED_MAX (asserted).

def run_candidates(tick_angles, spacings, nearest, transcription, r_value):
    header, _r, _s = oracle.decode_signature()
    recid = header - 39
    assert 0 <= recid <= 3
    y2 = (pow(r_value, 3, oracle.P) + 7) % oracle.P
    y = pow(y2, (oracle.P + 1) // 4, oracle.P)
    if (y & 1) != (recid & 1):
        y = oracle.P - y
    r_point = (r_value, y)
    q_point = oracle.decompress(oracle.TARGET_PUBKEY)
    assert oracle.mul_jac(1, r_point) == r_point, "R control"
    assert oracle.compress(q_point) == oracle.TARGET_PUBKEY, "Q control"
    idx_stream = bytes(n for n, _d in nearest)
    streams = [
        ("tick_idx", idx_stream),
        ("tick_idx_rev", idx_stream[::-1]),
        ("tick_angle", bytes(int(a / 360.0 * 256.0) % 256
                             for a in tick_angles)),
        ("tick_spacing", bytes(min(255, int(round(s * 16.0)))
                               for s in spacings)),
        ("tick_dist", bytes(min(255, int(round(d * 100.0)))
                            for _n, d in nearest)),
        ("tick_cp_low", bytes(transcription[n][2][0] & 255
                              for n, _d in nearest)),
    ]
    seen = set()
    generated = 0
    invalid = 0
    family_stats = {}
    hits = {"k": 0, "d": 0, "c": 0}

    def add(family, scalar):
        nonlocal generated, invalid
        generated += 1
        stats = family_stats.setdefault(family, [0, 0])
        stats[0] += 1
        if not (1 <= scalar < oracle.N):
            invalid += 1
            return
        if scalar in seen:
            return
        seen.add(scalar)
        stats[1] += 1
        point_g = oracle.mul_jac(scalar)
        roles = []
        if point_g is not None and point_g[0] % oracle.N == r_value:
            roles.append("k")
        if point_g is not None \
                and oracle.compress(point_g) == oracle.TARGET_PUBKEY:
            roles.append("d")
        point_r = oracle.mul_jac(scalar, r_point)
        if point_r is not None and point_r == q_point:
            roles.append("c")
        for role in roles:
            hits[role] += 1
            print("HIT family=%s role=%s" % (family, role))

    for family, seq in streams:
        assert len(seq) == len(tick_angles), "stream length"
        if len(seq) >= 32:
            for start in range(len(seq) - 31):
                window = seq[start:start + 32]
                add(family, int.from_bytes(window, "big"))
                add(family, int.from_bytes(window, "little"))
            cores = (seq[:32], seq[-32:])
        else:
            tile = (seq * (32 // max(1, len(seq)) + 1))[:32]
            cores = (tile, tile)
        for core in cores:
            add(family, int.from_bytes(core, "big"))
            add(family, int.from_bytes(core, "little"))
        add(family, int.from_bytes(seq, "big") % oracle.N)
        add(family, int.from_bytes(seq, "little") % oracle.N)
    assert generated <= GENERATED_MAX, "generated bound"
    for family in sorted(family_stats):
        gen, uniq = family_stats[family]
        print("FAMILY %s generated=%d unique_new=%d" % (family, gen, uniq))
    total_hits = hits["k"] + hits["d"] + hits["c"]
    print("CANDIDATES attempts=%d unique=%d invalid=%d hits_k=%d "
          "hits_d=%d hits_c=%d" % (generated, len(seen), invalid,
                                   hits["k"], hits["d"], hits["c"]))
    return generated, len(seen), total_hits


# ---------------------------------------------------------------- main

def summary(generated, unique, hits, note):
    print("SUMMARY attempts=%d unique=%d hits=%d gate_note=%s "
          "elapsed=%.2fs" % (generated, unique, hits, note, elapsed()))
    return 0


def selftest():
    """Synthetic controls, asserted: detector recovers a pure
    34-cycle, nearest-distance wraps the circle correctly."""
    series = [math.cos(2.0 * math.pi * 34 * k / BINS) for k in range(BINS)]
    peaks, sigma = detect_peaks(series, 1, 0.5)
    assert sigma > 0.0 and len(peaks) == 34, "synthetic 34-cycle"
    peaks_neg, _sigma = detect_peaks(series, -1, 0.5)
    assert len(peaks_neg) == 34, "synthetic 34-cycle negative sign"
    dists = nearest_distances([350.0, 10.0], [0.0, 180.0])
    assert abs(dists[0] - 10.0) < 1e-9 and abs(dists[1] - 10.0) < 1e-9
    print("SELFTEST synthetic_34cycle_peaks=%d wrap_nearest_ok=True"
          % len(peaks))


def main():
    selftest()
    r_value, transcription = anchors()
    rows, width, height = decode_png(PNG_PATH)
    coin = locate_coin(rows, width, height)
    if coin is None:
        print("DIAGNOSTIC coin not isolated by saturation")
        return summary(0, 0, 0, "coin_not_isolated")
    series = rim_signals(rows, width, height, coin)
    primary, detrended = detector_census(series)
    # Fourier census for the primary signal and for luminance in
    # every band (the outside band is the control).
    for b in range(len(BANDS)):
        fourier_census(detrended[(b, "lum")], "band%d_lum" % b)
    if primary is None:
        print("DIAGNOSTIC no primary detector eligible "
              "(inner band, 4 sigma, %d..%d peaks)"
              % (PRIMARY_MIN_PEAKS, PRIMARY_MAX_PEAKS))
        return summary(0, 0, 0, "no_primary_detector")
    smoothed = detrended[(primary["band"], primary["signal"])]
    fourier_census(smoothed, "primary_" + primary["label"])
    tick_angles = refined_angles(smoothed, primary["sign"],
                                 primary["peaks4"])
    tick_count = len(tick_angles)
    spacings = []
    for i in range(tick_count):
        nxt = tick_angles[(i + 1) % tick_count]
        gap = (nxt - tick_angles[i]) % 360.0
        spacings.append(gap)
    spacing_mean = mean(spacings)
    spacing_cv = pstdev(spacings) / spacing_mean if spacing_mean else 0.0
    print("TICKS primary=%s claimed=34 ticks_found=%d "
          "count_matches_claim=%s" % (primary["label"], tick_count,
                                      tick_count == 34))
    print("TICKS angles_deg=%s"
          % ",".join("%.2f" % a for a in tick_angles))
    print("TICKS spacing_deg mean=%.3f min=%.3f max=%.3f sd=%.3f "
          "cv=%.4f median=%.3f"
          % (spacing_mean, min(spacings), max(spacings),
             pstdev(spacings), spacing_cv, median(spacings)))
    print("TICKS strengths_sigma median=%.2f min=%.2f max=%.2f"
          % (primary["median_strength"],
             min(s for _b, s in primary["peaks4"]),
             max(s for _b, s in primary["peaks4"])))
    geometry = emoji_geometry(rows, width, height, coin)
    if geometry is None:
        print("DIAGNOSTIC emoji geometry unavailable; "
              "alignment and gate not run")
        return summary(0, 0, 0, "emoji_geometry_unavailable")
    measured = geometry["measured"]
    fitted = geometry["fitted"]
    measured_items = sorted((n, measured[n][0]) for n in measured)
    primary_align = alignment_stats("measured_all", tick_angles,
                                    measured_items)
    # Secondary, exploratory only; none of these can trigger scalars.
    alignment_stats("fitted_all", tick_angles,
                    sorted((n, fitted[n][0]) for n in fitted))
    alignment_stats("measured_armA", tick_angles,
                    [(n, a) for n, a in measured_items if n % 2 == 0])
    alignment_stats("measured_armB", tick_angles,
                    [(n, a) for n, a in measured_items if n % 2 == 1])
    alignment_stats("measured_sel9", tick_angles,
                    [(p - 1, measured[p - 1][0]) for p in SEL
                     if (p - 1) in measured])
    by_radius = sorted(measured_items,
                       key=lambda item: measured[item[0]][1])
    inner = by_radius[:max(1, len(by_radius) // 4)]
    alignment_stats("measured_inner_quartile", tick_angles, inner)
    nearest = nearest_cells(tick_angles, measured_items)
    nearest_ns = [n for n, _d in nearest]
    print("NEAREST distinct_cells=%d armA=%d armB=%d sel9=%d "
          "mean_dist_deg=%.4f"
          % (len(set(nearest_ns)),
             sum(1 for n in nearest_ns if n % 2 == 0),
             sum(1 for n in nearest_ns if n % 2 == 1),
             sum(1 for n in nearest_ns if (n + 1) in SEL),
             mean([d for _n, d in nearest])))
    gate_checks = [
        ("count_%d_%d" % (GATE_COUNT_LO, GATE_COUNT_HI),
         GATE_COUNT_LO <= tick_count <= GATE_COUNT_HI),
        ("spacing_cv_le_%.2f" % GATE_CV_MAX, spacing_cv <= GATE_CV_MAX),
        ("p_rot_le_%.2f" % GATE_P_MAX, primary_align["p_rot"] <= GATE_P_MAX),
        ("z_ge_%.1f" % GATE_Z_MIN, primary_align["z"] >= GATE_Z_MIN),
    ]
    gate_pass = all(ok for _name, ok in gate_checks)
    print("GATE gate_pass=%s checks=%s ticks_found=%d spacing_cv=%.4f "
          "p_rot=%.4f z=%.3f"
          % (gate_pass,
             ",".join("%s:%s" % (name, ok) for name, ok in gate_checks),
             tick_count, spacing_cv, primary_align["p_rot"],
             primary_align["z"]))
    if not gate_pass:
        print("GATE scalars_not_generated=True")
        return summary(0, 0, 0, "gate_failed")
    generated, unique, hits = run_candidates(
        tick_angles, spacings, nearest, transcription, r_value)
    return summary(generated, unique, hits, "gate_passed")


if __name__ == "__main__":
    raise SystemExit(main())
