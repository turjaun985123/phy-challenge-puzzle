#!/usr/bin/env python3
"""Seat 024 -- per-cell glyph re-identification from assets/puzzle.png.

CI only, pure stdlib, deterministic. No key candidates: hits=0 by
construction; attempts = theta evaluations + pairwise cell comparisons.

Method: hand PNG decode (zlib + unfilter, seat-016 approach rewritten),
stride-2 foreground mask, gold-coin centre from saturated pixels,
phyllotaxis sqrt-spiral refit (seat 016 proved family + sign=-1,
240/256 covered; sign=+1 kept as control), Voronoi assignment of
foreground pixels to the 256 predicted centres, then per-cell shape
descriptors (ink area/density, bbox/aspect, centroid, moments,
radial/angular profiles, row/column projections, fragment count,
grey stats, 12x12 bbox-normalised ink/dark bitmaps).

Cells are compared pairwise with a pre-registered distance
D = 0.55*ink-bitmap Hamming + 0.15*dark-bitmap Hamming
  + 0.30*min(shape-scalar distance/1.5, 1)
(grey level excluded from D: tone must not drive shape identity).
Transcription identity tiers: T1 = codepoints stripped of skin tone,
gender sign, facing-right and VS16; T2 = T1 with man/woman/person
bases unified. If the transcription is right, same-T2 pairs must be
far closer than all-pairs baseline and leave-one-out nearest
neighbours must usually share the tier. Contradictions, close pairs
with different T2, and the suspect rows (129/141/243, low-confidence
9/52/244, medium 30/196/232) are flagged with pre-registered rules.
"""

import csv
import hashlib
import math
import struct
import time
import zlib
from collections import Counter
from pathlib import Path

T0 = time.time()
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PNG_PATH = ROOT / "assets" / "puzzle.png"
CSV_PATH = ROOT / "experiments" / "002-emoji-transcription" / "transcription.csv"
GA = 2.0 * math.pi / ((1.0 + math.sqrt(5.0)) / 2.0) ** 2
STRIDE = 2
SUSPECTS = (9, 30, 52, 129, 141, 196, 232, 243, 244)
KEYWORDS = {141: ("hand", "finger", "fist", "palm"),
            243: ("eye",),
            196: ("dancer", "person", "man", "woman"),
            232: ("face",)}


def elapsed():
    return time.time() - T0


# ---------------------------------------------------------------- PNG decode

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
    counts = Counter()
    for _y in range(height):
        f = raw[pos]
        pos += 1
        line = raw[pos:pos + rowbytes]
        pos += rowbytes
        counts[f] += 1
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
            for i in range(bpp):
                cur[i] = (line[i] + prev[i]) & 255
            for i in range(bpp, rowbytes):
                a = cur[i - bpp]
                b = prev[i]
                c = prev[i - bpp]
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
    return rows, counts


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
    print("PNG bytes=%d sha256=%s" % (len(data), hashlib.sha256(data).hexdigest()))
    pos = 8
    ihdr = None
    palette = None
    idat = bytearray()
    while pos + 8 <= len(data):
        length = struct.unpack(">I", data[pos:pos + 4])[0]
        ctype = data[pos + 4:pos + 8]
        payload = data[pos + 8:pos + 8 + length]
        assert len(payload) == length and pos + 12 + length <= len(data)
        crc_stored = struct.unpack(">I", data[pos + 8 + length:pos + 12 + length])[0]
        assert (zlib.crc32(ctype + payload) & 0xFFFFFFFF) == crc_stored, "CRC mismatch"
        if ctype == b"IHDR":
            ihdr = struct.unpack(">IIBBBBB", payload)
        elif ctype == b"PLTE":
            palette = payload
        elif ctype == b"IDAT":
            idat += payload
        pos += 12 + length
        if ctype == b"IEND":
            break
    assert ihdr is not None, "no IHDR"
    width, height, bit_depth, color_type, comp, filt, interlace = ihdr
    print("PNG width=%d height=%d bit_depth=%d color_type=%d interlace=%d"
          % (width, height, bit_depth, color_type, interlace))
    assert comp == 0 and filt == 0
    assert bit_depth in (8, 16)
    assert color_type in (0, 2, 3, 4, 6)
    channels = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[color_type]
    bpp = channels * (bit_depth // 8)
    pal_tables = None
    if color_type == 3:
        assert palette is not None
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
            rgba = row_to_rgba(pass_rows[j], pw, color_type, bit_depth, pal_tables)
            if dx == 1 and x0 == 0:
                rows[y] = rgba
            else:
                full = rows[y]
                for c in range(4):
                    full[4 * x0 + c::4 * dx] = rgba[c::4]
    assert offset == len(raw), "inflated stream length mismatch"
    print("PNG inflated=%d filters=%s elapsed=%.2fs"
          % (len(raw), dict(sorted(total_filters.items())), elapsed()))
    return rows, width, height


# ------------------------------------------------------------------ statistics

def mean(vals):
    return sum(vals) / len(vals) if vals else float("nan")


def median(vals):
    if not vals:
        return float("nan")
    s = sorted(vals)
    n = len(s)
    return s[n // 2] if n % 2 else 0.5 * (s[n // 2 - 1] + s[n // 2])


def percentile(vals, q):
    if not vals:
        return float("nan")
    s = sorted(vals)
    return s[min(len(s) - 1, max(0, int(q * len(s))))]


def pct_rank(vals, v):
    if not vals:
        return float("nan")
    return 100.0 * sum(1 for x in vals if x < v) / len(vals)


# ------------------------------------------------------------- mask and coin

def build_mask(rows, width, height):
    sample = Counter()
    for y in range(0, height, 4):
        row = rows[y]
        for x in range(0, width, 4):
            i = 4 * x
            sample[(row[i], row[i + 1], row[i + 2], row[i + 3])] += 1
    total = sum(sample.values())
    transparent = sum(n for c, n in sample.items() if c[3] < 128)
    bg = sample.most_common(1)[0][0]
    print("PIXEL transparent_frac=%.4f modal_bg=%s" % (transparent / total, bg))
    mw = (width + STRIDE - 1) // STRIDE
    mh = (height + STRIDE - 1) // STRIDE
    mask = bytearray(mw * mh)
    fg = []
    sat_n = 0
    sat_sx = 0
    sat_sy = 0
    use_alpha = transparent / total > 0.20
    for sy in range(mh):
        y = sy * STRIDE
        row = rows[y]
        base = sy * mw
        for sx in range(mw):
            x = sx * STRIDE
            i = 4 * x
            r, g, b, a = row[i], row[i + 1], row[i + 2], row[i + 3]
            if a >= 128 and max(r, g, b) - min(r, g, b) > 70:
                sat_n += 1
                sat_sx += x
                sat_sy += y
            if a < 128:
                continue
            if not use_alpha:
                if (abs(r - bg[0]) <= 24 and abs(g - bg[1]) <= 24
                        and abs(b - bg[2]) <= 24):
                    continue
            mask[base + sx] = 1
            fg.append(base + sx)
    print("MASK stride=%d size=%dx%d fg_sampled=%d alpha_rule=%s elapsed=%.2fs"
          % (STRIDE, mw, mh, len(fg), use_alpha, elapsed()))
    if 100 <= sat_n <= 0.05 * mw * mh:
        cx0 = sat_sx / sat_n
        cy0 = sat_sy / sat_n
        coin_r = math.sqrt(sat_n * STRIDE * STRIDE / math.pi)
        print("COIN saturated_sampled=%d centroid=(%.1f,%.1f) radius_est=%.1f"
              % (sat_n, cx0, cy0, coin_r))
    else:
        cx0, cy0, coin_r = width / 2.0, height / 2.0, 0.0
        print("COIN not isolated (saturated_sampled=%d); image centre used" % sat_n)
    return mask, mw, mh, fg, cx0, cy0, coin_r


# --------------------------------------------------------------- spiral refit

def model_points(cfg, rmax):
    pts = []
    for n in range(256):
        r = rmax * cfg["scale"] * math.sqrt((n + cfg["p1"]) / (255.0 + cfg["p1"]))
        th = cfg["sign"] * n * GA
        pts.append((r * math.cos(th), r * math.sin(th)))
    return pts


def centers_of(cfg, rmax):
    ct, st = math.cos(cfg["theta0"]), math.sin(cfg["theta0"])
    return [(cfg["cx"] + x * ct - y * st, cfg["cy"] + x * st + y * ct)
            for (x, y) in model_points(cfg, rmax)]


class Density:
    """Integral image of mask at stride 4 for box-density scoring."""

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

    def score(self, cfg, rmax, subset):
        pts = model_points(cfg, rmax)
        if subset:
            pts = pts[::4]
        ct, st = math.cos(cfg["theta0"]), math.sin(cfg["theta0"])
        integ, iw, ih = self.integ, self.iw, self.ih
        half = 3
        total = 0
        for (x, y) in pts:
            px = cfg["cx"] + x * ct - y * st
            py = cfg["cy"] + x * st + y * ct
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


PARAM_STEPS = {"theta0": (0.01, 0.0002), "scale": (0.01, 0.0005),
               "cx": (8.0, 0.5), "cy": (8.0, 0.5), "p1": (0.25, 0.01)}
PARAM_BOUNDS = {"scale": (0.75, 1.20), "p1": (0.0, 12.0)}


def hill_climb(cfg, objective, width, height):
    cfg = dict(cfg)
    best = objective(cfg)
    steps = dict((k, v[0]) for k, v in PARAM_STEPS.items())
    for _round in range(200):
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


def assign_pixels(rows, fg, mw, centers, cx0, cy0, coin_r):
    """Voronoi-assign sampled fg pixels to nearest centre.

    Exact: candidates from the 3x3 block neighbourhood (block=96px)
    settle the nearest centre whenever the best distance is < 96px;
    otherwise fall back to a full 256-centre scan.
    Returns per-cell lists of (sx, sy, lum) in sampled coordinates.
    """
    block = 96
    grid = {}
    for n in range(256):
        key = (int(centers[n][0] // block), int(centers[n][1] // block))
        grid.setdefault(key, []).append(n)
    cells = [[] for _ in range(256)]
    coin_px = 0
    far_px = 0
    for idx in fg:
        sx = idx % mw
        sy = idx // mw
        x = sx * STRIDE
        y = sy * STRIDE
        if coin_r > 0 and (x - cx0) ** 2 + (y - cy0) ** 2 < coin_r * coin_r:
            coin_px += 1
            continue
        gx = int(x // block)
        gy = int(y // block)
        best_n = -1
        best_d2 = None
        for by in (gy - 1, gy, gy + 1):
            for bx in (gx - 1, gx, gx + 1):
                for n in grid.get((bx, by), ()):
                    dx = x - centers[n][0]
                    dy = y - centers[n][1]
                    d2 = dx * dx + dy * dy
                    if best_d2 is None or d2 < best_d2:
                        best_d2 = d2
                        best_n = n
        if best_d2 is None or best_d2 >= block * block:
            for n in range(256):
                dx = x - centers[n][0]
                dy = y - centers[n][1]
                d2 = dx * dx + dy * dy
                if best_d2 is None or d2 < best_d2:
                    best_d2 = d2
                    best_n = n
        if best_n < 0 or best_d2 > 110.0 * 110.0:
            far_px += 1
            continue
        row = rows[y]
        i = 4 * x
        lum = (2126 * row[i] + 7152 * row[i + 1] + 722 * row[i + 2]) // 10000
        cells[best_n].append((sx, sy, lum))
    return cells, coin_px, far_px


# ---------------------------------------------------------------- descriptors

def describe(pixels):
    """Shape/grey descriptors for one cell's sampled pixels, or None."""
    area = len(pixels)
    if area < 20:
        return None
    xs = [p[0] for p in pixels]
    ys = [p[1] for p in pixels]
    lums = [p[2] for p in pixels]
    minx, maxx = min(xs), max(xs)
    miny, maxy = min(ys), max(ys)
    bw = maxx - minx + 1
    bh = maxy - miny + 1
    cx = mean(xs)
    cy = mean(ys)
    varx = mean([(x - cx) ** 2 for x in xs])
    vary = mean([(y - cy) ** 2 for y in ys])
    cov = mean([(x - cx) * (y - cy) for x, y in zip(xs, ys)])
    # radial / angular ink profiles about the centroid
    dists = [math.hypot(x - cx, y - cy) for x, y in zip(xs, ys)]
    rmax = max(dists) or 1.0
    radial = [0] * 6
    angular = [0] * 8
    for (x, y, _lum), d in zip(pixels, dists):
        radial[min(5, int(6.0 * d / rmax))] += 1
        ang = math.atan2(y - cy, x - cx)
        angular[int((ang + math.pi) / (2.0 * math.pi) * 8.0) % 8] += 1
    rowproj = [0] * 8
    colproj = [0] * 8
    for x, y, _lum in pixels:
        rowproj[min(7, (y - miny) * 8 // bh)] += 1
        colproj[min(7, (x - minx) * 8 // bw)] += 1
    # fragments: 8-connected components in sampled coordinates
    remaining = set((x, y) for x, y, _lum in pixels)
    frag_sizes = []
    while remaining:
        seed = remaining.pop()
        stack = [seed]
        size = 0
        while stack:
            px, py = stack.pop()
            size += 1
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    nb = (px + dx, py + dy)
                    if nb in remaining:
                        remaining.discard(nb)
                        stack.append(nb)
        frag_sizes.append(size)
    frags = sum(1 for s in frag_sizes if s >= 3)
    largest = max(frag_sizes) / area if frag_sizes else 0.0
    # 12x12 bbox-normalised bitmaps (ink occupancy, dark ink)
    bin_n = [0] * 144
    bin_lum = [0] * 144
    for x, y, lum in pixels:
        bx = min(11, (x - minx) * 12 // bw)
        by = min(11, (y - miny) * 12 // bh)
        bin_n[by * 12 + bx] += 1
        bin_lum[by * 12 + bx] += lum
    capacity = max(1.0, (bw / 12.0) * (bh / 12.0))
    ink_bits = 0
    dark_bits = 0
    for k in range(144):
        if bin_n[k] / capacity > 0.12:
            ink_bits |= (1 << k)
            if bin_lum[k] / bin_n[k] < 140.0:
                dark_bits |= (1 << k)
    shape = [
        math.log(area), math.log(bw * STRIDE), math.log(bh * STRIDE),
        math.log(bw / bh), area / float(bw * bh),
        (cx - minx) / bw, (cy - miny) / bh,
        varx / (bw * bw), vary / (bh * bh), cov / (bw * bh),
        min(frags, 10) / 5.0, largest,
    ]
    shape += [v / area for v in radial]
    shape += [v / area for v in angular]
    shape += [v / area for v in rowproj]
    shape += [v / area for v in colproj]
    return {
        "area": area, "bw_px": bw * STRIDE, "bh_px": bh * STRIDE,
        "aspect": bw / bh, "density": area / float(bw * bh),
        "frags": frags, "largest_frag": largest,
        "mean_grey": mean(lums), "median_grey": median(lums),
        "p25_grey": percentile(lums, 0.25),
        "dark_frac": sum(1 for v in lums if v < 100) / area,
        "light_frac": sum(1 for v in lums if v > 200) / area,
        "shape": shape, "ink_bits": ink_bits, "dark_bits": dark_bits,
    }


STRIP = {"1F3FB", "1F3FC", "1F3FD", "1F3FE", "1F3FF",
         "2640", "2642", "27A1", "FE0F"}
PERSON = {"1F468": "PERSON", "1F469": "PERSON", "1F9D1": "PERSON"}
TONE_ORD = {"light": 1, "medium-light": 2, "medium": 3,
            "medium-dark": 4, "dark": 5}


def tiers(codepoints_hex):
    toks = [t for t in codepoints_hex.split() if t not in STRIP]
    clean = []
    for t in toks:
        if t == "200D" and (not clean or clean[-1] == "200D"):
            continue
        clean.append(t)
    while clean and clean[-1] == "200D":
        clean.pop()
    t1 = " ".join(clean)
    t2 = " ".join(PERSON.get(t, t) for t in clean)
    first = codepoints_hex.split()[0] if codepoints_hex.split() else ""
    return t1, t2, first


# ------------------------------------------------------------------------ main

def main():
    attempts = 0
    rows, width, height = decode_png(PNG_PATH)
    mask, mw, mh, fg, cx0, cy0, coin_r = build_mask(rows, width, height)
    if len(fg) < 1000:
        print("DIAGNOSTIC too little foreground; hits=0 attempts=0")
        return 0
    radii = sorted(math.hypot((idx % mw) * STRIDE - cx0,
                              (idx // mw) * STRIDE - cy0) for idx in fg)
    rmax = radii[int(0.995 * (len(radii) - 1))]
    print("GEOMETRY fg_radius median=%.1f p995=%.1f max=%.1f"
          % (median(radii), rmax, radii[-1]))

    # Stage 1: theta scan, phyllo-sqrt only (seat 016 settled family).
    density = Density(mask, mw, mh)
    cfgs = []
    for sign in (-1, 1):
        for scale in (0.92, 0.96, 1.0):
            for p1 in (0.5, 1.0, 2.0, 4.0):
                cfgs.append({"sign": sign, "scale": scale, "p1": p1,
                             "theta0": 0.0, "cx": cx0, "cy": cy0,
                             "score": None})
    for cfg in cfgs:
        best_theta = 0.0
        best_score = None
        for deg in range(360):
            cfg["theta0"] = math.radians(deg)
            s = density.score(cfg, rmax, subset=True)
            attempts += 1
            if best_score is None or s > best_score:
                best_theta, best_score = cfg["theta0"], s
        cfg["theta0"] = best_theta
        cfg["score"] = best_score
    print("MODEL stage1 configs=%d theta_evals=%d elapsed=%.2fs"
          % (len(cfgs), attempts, elapsed()))

    # Stage 2: hill-climb best config per sign on full density.
    refined = []
    for sign in (-1, 1):
        cand = max([c for c in cfgs if c["sign"] == sign],
                   key=lambda c: c["score"])

        def objective(trial, _d=density):
            return _d.score(trial, rmax, subset=False)

        rc = hill_climb(cand, objective, width, height)
        refined.append(rc)
        print("MODEL sign=%+d scale=%.4f theta0_deg=%.3f centre=(%.1f,%.1f) "
              "p1=%.4f density_score=%d"
              % (rc["sign"], rc["scale"],
                 math.degrees(rc["theta0"]) % 360.0, rc["cx"], rc["cy"],
                 rc["p1"], rc["score"]))
    best = max(refined, key=lambda c: c["score"])
    print("MODEL chosen sign=%+d (seat 016: -1) elapsed=%.2fs"
          % (best["sign"], elapsed()))

    # Refit to per-cell ink centroids (fixed assignment, as seat 016).
    centers = centers_of(best, rmax)
    cells_px, coin_px, far_px = assign_pixels(rows, fg, mw, centers,
                                              cx0, cy0, coin_r)
    fixed = {}
    for n in range(256):
        px = cells_px[n]
        if len(px) >= 20:
            fixed[n] = (len(px),
                        mean([p[0] for p in px]) * STRIDE,
                        mean([p[1] for p in px]) * STRIDE)
    print("REFIT cells_area>=20=%d coin_px=%d far_px=%d"
          % (len(fixed), coin_px, far_px))

    def refit_objective(trial):
        ctr = centers_of(trial, rmax)
        num = 0.0
        den = 0.0
        for n, (area, ccx, ccy) in fixed.items():
            dx = ccx - ctr[n][0]
            dy = ccy - ctr[n][1]
            num += area * (dx * dx + dy * dy)
            den += area
        return -math.sqrt(num / den) if den else -1e9

    rms_before = -refit_objective(best)
    best = hill_climb(best, refit_objective, width, height)
    print("REFIT centroid_rms before=%.2f after=%.2f sign=%+d scale=%.4f "
          "theta0_deg=%.3f centre=(%.1f,%.1f) p1=%.4f"
          % (rms_before, -refit_objective(best), best["sign"], best["scale"],
             math.degrees(best["theta0"]) % 360.0, best["cx"], best["cy"],
             best["p1"]))

    centers = centers_of(best, rmax)
    cells_px, coin_px, far_px = assign_pixels(rows, fg, mw, centers,
                                              cx0, cy0, coin_r)
    desc = [describe(cells_px[n]) for n in range(256)]
    filled = [n for n in range(256) if desc[n] is not None]
    empty = [n + 1 for n in range(256) if desc[n] is None]
    print("CELLS filled=%d/256 empty_indices=%s coin_px=%d far_px=%d "
          "elapsed=%.2fs" % (len(filled), empty, coin_px, far_px, elapsed()))
    if len(filled) < 100:
        print("DIAGNOSTIC too few filled cells for shape comparison; "
              "hits=0 attempts=%d" % attempts)
        return 0

    transcription = []
    with open(CSV_PATH, newline="", encoding="utf-8") as fh:
        for rec in csv.DictReader(fh):
            transcription.append(rec)
    transcription.sort(key=lambda rec: int(rec["index"]))
    assert len(transcription) == 256, "transcription rows != 256"
    tier = [tiers(rec["codepoints_hex"]) for rec in transcription]
    for label, k in (("T1", 0), ("T2", 1), ("first_cp", 2)):
        groups = Counter(tier[n][k] for n in range(256))
        print("TIER %s distinct=%d groups>=2=%d rows_in_groups=%d max_group=%d"
              % (label, len(groups),
                 sum(1 for v in groups.values() if v >= 2),
                 sum(v for v in groups.values() if v >= 2),
                 max(groups.values())))

    # Standardise shape scalars by median/IQR across filled cells.
    dims = len(desc[filled[0]]["shape"])
    med = []
    iqr = []
    for d in range(dims):
        vals = [desc[n]["shape"][d] for n in filled]
        med.append(median(vals))
        spread = percentile(vals, 0.75) - percentile(vals, 0.25)
        iqr.append(spread if spread > 1e-9 else 1.0)
    zvec = {}
    for n in filled:
        zvec[n] = [(desc[n]["shape"][d] - med[d]) / iqr[d]
                   for d in range(dims)]

    def pair_distance(i, j):
        ham_ink = bin(desc[i]["ink_bits"] ^ desc[j]["ink_bits"]).count("1") / 144.0
        ham_dark = bin(desc[i]["dark_bits"] ^ desc[j]["dark_bits"]).count("1") / 144.0
        acc = 0.0
        zi, zj = zvec[i], zvec[j]
        for d in range(dims):
            diff = zi[d] - zj[d]
            acc += diff * diff
        scalar = math.sqrt(acc / dims)
        dist = 0.55 * ham_ink + 0.15 * ham_dark + 0.30 * min(scalar / 1.5, 1.0)
        return dist, ham_ink, ham_dark, scalar

    pairs = []
    for a in range(len(filled)):
        for b in range(a + 1, len(filled)):
            i, j = filled[a], filled[b]
            dist, ham_ink, ham_dark, scalar = pair_distance(i, j)
            pairs.append((dist, i, j, ham_ink, ham_dark, scalar))
            attempts += 1
    pairs.sort()
    all_d = [p[0] for p in pairs]
    med_all = median(all_d)
    print("PAIRS compared=%d D median=%.4f p10=%.4f p90=%.4f elapsed=%.2fs"
          % (len(pairs), med_all, percentile(all_d, 0.10),
             percentile(all_d, 0.90), elapsed()))

    # Tier-conditioned distance distributions.
    for label, k in (("T1", 0), ("T2", 1), ("first_cp", 2)):
        same = [p for p in pairs if tier[p[1]][k] == tier[p[2]][k]]
        if not same:
            print("TIERDIST %s same_pairs=0" % label)
            continue
        print("TIERDIST %s same_pairs=%d D median=%.4f p90=%.4f max=%.4f "
              "ratio_to_all_median=%.3f ham_ink_median=%.4f "
              "ham_dark_median=%.4f scalar_median=%.3f"
              % (label, len(same), median([p[0] for p in same]),
                 percentile([p[0] for p in same], 0.90),
                 max(p[0] for p in same),
                 median([p[0] for p in same]) / med_all if med_all else 0.0,
                 median([p[3] for p in same]), median([p[4] for p in same]),
                 median([p[5] for p in same])))

    # Permutation control: shuffle T2 labels (fixed-seed LCG), 20 reps.
    labels = [tier[n][1] for n in filled]
    pos = dict((n, a) for a, n in enumerate(filled))
    pair_pos = [(p[0], pos[p[1]], pos[p[2]]) for p in pairs]
    state = 123456789
    perm_medians = []
    for _rep in range(20):
        shuffled = list(labels)
        for a in range(len(shuffled) - 1, 0, -1):
            state = (1103515245 * state + 12345) % 2147483648
            b = state % (a + 1)
            shuffled[a], shuffled[b] = shuffled[b], shuffled[a]
        same_d = [d for (d, a, b) in pair_pos if shuffled[a] == shuffled[b]]
        if same_d:
            perm_medians.append(median(same_d))
    print("CONTROL permuted_T2 same_median_of_medians=%.4f reps=%d "
          "(real T2 median must sit far below this)"
          % (median(perm_medians), len(perm_medians)))

    # Per-cell neighbours, mate ranks, leave-one-out tier accuracy.
    neighbours = dict((n, []) for n in filled)
    for (dist, i, j, _hi, _hd, _sc) in pairs:
        neighbours[i].append((dist, j))
        neighbours[j].append((dist, i))
    for n in filled:
        neighbours[n].sort()
    mate_rank = {}
    mate_dist = {}
    for n in filled:
        mate_rank[n] = None
        mate_dist[n] = None
        for rank, (dist, m) in enumerate(neighbours[n], start=1):
            if tier[m][1] == tier[n][1]:
                mate_rank[n] = rank
                mate_dist[n] = dist
                break
    for label, k in (("T1", 0), ("T2", 1), ("first_cp", 2)):
        group_sizes = Counter(tier[n][k] for n in filled)
        eligible = [n for n in filled if group_sizes[tier[n][k]] >= 2]
        correct = sum(1 for n in eligible
                      if tier[neighbours[n][0][1]][k] == tier[n][k])
        print("LOO %s eligible=%d nn_shares_tier=%d accuracy=%.3f"
              % (label, len(eligible), correct,
                 correct / len(eligible) if eligible else float("nan")))

    # Contradiction flags (pre-registered): same-T2 mate far away.
    contra = []
    for n in filled:
        if mate_rank[n] is not None and (mate_rank[n] > 30
                                         or mate_dist[n] > med_all):
            contra.append(n)
    print("FLAG contradiction_rows=%d (mate_rank>30 or mate_D>all_median)"
          % len(contra))
    for n in contra[:40]:
        rec = transcription[n]
        nn_dist, nn = neighbours[n][0]
        print("FLAG row=%d conf=%s glyph=%s name=%s mate_rank=%s mate_D=%s "
              "nn_row=%d nn_D=%.4f nn_name=%s"
              % (n + 1, rec["confidence"], rec["glyph"], rec["name"],
                 mate_rank[n],
                 ("%.4f" % mate_dist[n]) if mate_dist[n] is not None else "none",
                 nn + 1, nn_dist, transcription[nn]["name"]))

    # Close pairs whose T2 differs: possible duplicate/mislabelled glyphs.
    same_t2 = [p[0] for p in pairs if tier[p[1]][1] == tier[p[2]][1]]
    close_thresh = 0.5 * median(same_t2) if same_t2 else 0.0
    close_diff = [p for p in pairs
                  if p[0] < close_thresh and tier[p[1]][1] != tier[p[2]][1]]
    print("FLAG close_diff_T2_pairs=%d threshold_D=%.4f "
          "(half the same-T2 median)" % (len(close_diff), close_thresh))
    for p in close_diff[:30]:
        print("FLAG close_pair rows=%d,%d D=%.4f names=%s | %s"
              % (p[1] + 1, p[2] + 1, p[0],
                 transcription[p[1]]["name"], transcription[p[2]]["name"]))
    print("CLOSEST pairs overall (first 15):")
    for p in pairs[:15]:
        print("CLOSEST rows=%d,%d D=%.4f same_T2=%s names=%s | %s"
              % (p[1] + 1, p[2] + 1, p[0],
                 tier[p[1]][1] == tier[p[2]][1],
                 transcription[p[1]]["name"], transcription[p[2]]["name"]))

    # Tone concordance inside same-T2 pairs (secondary, seat 016 line).
    conc = disc = tied = 0
    for p in pairs:
        if tier[p[1]][1] != tier[p[2]][1]:
            continue
        t_i = TONE_ORD.get(transcription[p[1]]["skin_tone"].split("+")[0])
        t_j = TONE_ORD.get(transcription[p[2]]["skin_tone"].split("+")[0])
        if t_i is None or t_j is None or t_i == t_j:
            continue
        darker, lighter = (p[1], p[2]) if t_i > t_j else (p[2], p[1])
        if desc[darker]["mean_grey"] < desc[lighter]["mean_grey"] - 0.5:
            conc += 1
        elif desc[darker]["mean_grey"] > desc[lighter]["mean_grey"] + 0.5:
            disc += 1
        else:
            tied += 1
    tone_pairs = conc + disc + tied
    print("TONE same_T2_pairs=%d concordant=%d discordant=%d tied=%d "
          "concordance=%.3f (0.5 = chance)"
          % (tone_pairs, conc, disc, tied,
             conc / tone_pairs if tone_pairs else float("nan")))

    # Suspect rows in detail.
    areas = [desc[n]["area"] for n in filled]
    aspects = [desc[n]["aspect"] for n in filled]
    heights = [desc[n]["bh_px"] for n in filled]
    densities = [desc[n]["density"] for n in filled]
    greys = [desc[n]["mean_grey"] for n in filled]
    print("POPULATION area median=%.0f aspect median=%.3f height_px "
          "median=%.0f density median=%.3f mean_grey median=%.1f"
          % (median(areas), median(aspects), median(heights),
             median(densities), median(greys)))
    for idx in SUSPECTS:
        n = idx - 1
        rec = transcription[n]
        if desc[n] is None:
            print("SUSPECT row=%d conf=%s glyph=%s name=%s CELL_EMPTY"
                  % (idx, rec["confidence"], rec["glyph"], rec["name"]))
            continue
        d = desc[n]
        print("SUSPECT row=%d conf=%s glyph=%s name=%s tone=%s area=%d "
              "(pct %.0f) bbox=%dx%d aspect=%.3f (pct %.0f) density=%.3f "
              "(pct %.0f) frags=%d largest_frag=%.2f mean_grey=%.1f "
              "(pct %.0f) dark_frac=%.3f mate_rank=%s mate_D=%s"
              % (idx, rec["confidence"], rec["glyph"], rec["name"],
                 rec["skin_tone"], d["area"], pct_rank(areas, d["area"]),
                 d["bw_px"], d["bh_px"], d["aspect"],
                 pct_rank(aspects, d["aspect"]), d["density"],
                 pct_rank(densities, d["density"]), d["frags"],
                 d["largest_frag"], d["mean_grey"],
                 pct_rank(greys, d["mean_grey"]), d["dark_frac"],
                 mate_rank[n],
                 ("%.4f" % mate_dist[n]) if mate_dist[n] is not None else "none"))
        mates = [m for m in filled if m != n and tier[m][1] == tier[n][1]]
        for m in mates:
            rank = [x[1] for x in neighbours[n]].index(m) + 1
            print("SUSPECT row=%d mate row=%d rank=%d D=%.4f name=%s tone=%s "
                  "mean_grey=%.1f"
                  % (idx, m + 1, rank,
                     dict((x[1], x[0]) for x in neighbours[n])[m],
                     transcription[m]["name"], transcription[m]["skin_tone"],
                     desc[m]["mean_grey"]))
        top5 = neighbours[n][:5]
        for rank, (dist, m) in enumerate(top5, start=1):
            print("SUSPECT row=%d nn%d row=%d D=%.4f same_T2=%s name=%s"
                  % (idx, rank, m + 1, dist,
                     tier[m][1] == tier[n][1], transcription[m]["name"]))
        words = KEYWORDS.get(idx)
        if words:
            hits_kw = sum(1 for (_dist, m) in top5
                          if any(w in transcription[m]["name"].lower()
                                 for w in words))
            print("SUSPECT row=%d keyword_family_in_top5_nn=%d/5 words=%s"
                  % (idx, hits_kw, ",".join(words)))
        if idx == 243:
            print("SUSPECT row=243 eye_shape_check aspect=%.3f (>1.25?) "
                  "height_px=%d vs 0.7*median=%.0f"
                  % (d["aspect"], d["bh_px"], 0.7 * median(heights)))

    # Bunny-pair trio cross-check (rows 9/52/244 share T2 once the
    # person/man/woman bases are unified; shape can settle the pair
    # glyph, not which person base or which tones).
    trio = [8, 51, 243]
    trio_filled = [n for n in trio if desc[n] is not None]
    for a in range(len(trio_filled)):
        for b in range(a + 1, len(trio_filled)):
            i, j = trio_filled[a], trio_filled[b]
            dist = dict((x[1], x[0]) for x in neighbours[i])[j]
            rank_i = [x[1] for x in neighbours[i]].index(j) + 1
            rank_j = [x[1] for x in neighbours[j]].index(i) + 1
            print("TRIO rows=%d,%d D=%.4f rank_in_%d=%d rank_in_%d=%d "
                  "all_median_D=%.4f"
                  % (i + 1, j + 1, dist, i + 1, rank_i, j + 1, rank_j,
                     med_all))

    # Ship per-cell descriptors (generated in CI).
    out_path = HERE / "cells.csv"
    with open(out_path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(["index", "arm", "glyph", "name", "confidence",
                         "skin_tone", "area_sampled", "bbox_w_px",
                         "bbox_h_px", "aspect", "density", "fragments",
                         "largest_frag", "mean_grey", "median_grey",
                         "p25_grey", "dark_frac", "light_frac",
                         "nn_index", "nn_D", "mate_rank", "mate_D",
                         "contradiction_flag"])
        for n in range(256):
            rec = transcription[n]
            if desc[n] is None:
                writer.writerow([n + 1, rec["arm"], rec["glyph"], rec["name"],
                                 rec["confidence"], rec["skin_tone"],
                                 0, "", "", "", "", "", "", "", "", "", "",
                                 "", "", "", "", "", "empty"])
                continue
            d = desc[n]
            nn_dist, nn = neighbours[n][0]
            writer.writerow([
                n + 1, rec["arm"], rec["glyph"], rec["name"],
                rec["confidence"], rec["skin_tone"], d["area"],
                d["bw_px"], d["bh_px"], "%.4f" % d["aspect"],
                "%.4f" % d["density"], d["frags"],
                "%.4f" % d["largest_frag"], "%.2f" % d["mean_grey"],
                "%.2f" % d["median_grey"], "%.2f" % d["p25_grey"],
                "%.4f" % d["dark_frac"], "%.4f" % d["light_frac"],
                nn + 1, "%.4f" % nn_dist,
                mate_rank[n] if mate_rank[n] is not None else "",
                ("%.4f" % mate_dist[n]) if mate_dist[n] is not None else "",
                "contradiction" if n in contra else ""])
    print("OUTPUT wrote %s" % out_path.name)
    print("SUMMARY filled=%d/256 pairs=%d contradiction_rows=%d "
          "close_diff_T2_pairs=%d attempts=%d hits=0 elapsed=%.2fs"
          % (len(filled), len(pairs), len(contra), len(close_diff),
             attempts, elapsed()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
