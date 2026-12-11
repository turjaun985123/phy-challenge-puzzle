#!/usr/bin/env python3
"""Seat 046 -- Modal/centre grey stream (CI only).

Seat 040 ranking #6. Seat 016 killed mean grey vs skin tone, seat 029
killed grey-histogram shape vs tone, seat 031 killed the PNG residual
channel (its only centre-pixel test was the draw-ascending centre
luminance sequence under exact byte forms). None read a per-cell grey
VALUE sequence as the data channel itself. This seat does:

  * stdlib PNG decode + seat 016 geometry (sqrt phyllotaxis refit,
    stride-2 foreground, coin disc excluded, nearest-centre assignment
    within 100 px), copied from the proven seat 031 extraction;
  * per-cell exact 256-bin luminance histogram over assigned
    foreground pixels, giving modal grey (tie-low and tie-high),
    median, min and max grey per cell;
  * centre-pixel grey at the predicted centre and at the measured
    centroid (full-resolution pixels);
  * byte streams for modal/centre (primary) and median/min/max
    (controls) in draw, arm and sel9 orders, every contiguous 32-byte
    window (both endianesses) plus exact byte forms, each unique
    scalar checked as k (x(k*G) mod n == r, z-free) and as d
    (compressed d*G == target pubkey) with one Jacobian multiply;
  * a grey census (distinct values, entropy, top values, modal tie
    and share statistics) so a negative also measures how much
    information these streams could carry at all.

A hit prints HIT + count only -- never the scalar, never a raw stream,
never its construction label. Pure stdlib, deterministic, exit 0 on a
clean negative. No local execution: CI is the judge.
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
sys.path.insert(0, str((HERE / ".." / ".." / "tools").resolve()))
import oracle  # noqa: E402

PNG_PATH = ROOT / "assets" / "puzzle.png"
GA = 2.0 * math.pi / ((1.0 + math.sqrt(5.0)) / 2.0) ** 2  # golden angle
STRIDE = 2  # mask/pixel stats sampled every 2nd pixel both axes (as 016)
AREA_MIN = 20  # seat 016 covered/filled threshold, sampled px
SEL9_S_ORDER = (90, 136, 10, 40, 42, 160, 170, 216, 176)  # s bytes - 1
SEL9_ASC = tuple(sorted(SEL9_S_ORDER))


def elapsed():
    return time.time() - T0


# ---------------------------------------------------------------- PNG decode
# Copied from seats 016/031 (proven in CI): chunk walk + CRC, zlib
# inflate, unfilter with SWAR bytewise addition for Sub/Up.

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
    """Undo PNG row filters. raw = height * (1 + width*bpp) bytes."""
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
    print("PNG file bytes=%d sha256=%s" % (len(data), digest))
    try:
        meta = json.loads((ROOT / "data" / "puzzle.json").read_text())
        print("PNG sha256 matches puzzle.json: %s"
              % (digest == meta["image"]["sha256"]))
    except Exception as exc:  # diagnostic only, never fatal
        print("PNG sha256 cross-check skipped: %r" % (exc,))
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


# ------------------------------------------------------------- mask and coin

def build_mask(rows, width, height):
    """Foreground mask at STRIDE sampling; same rule as seat 016."""
    sample = Counter()
    for y in range(0, height, 4):
        row = rows[y]
        for x in range(0, width, 4):
            i = 4 * x
            sample[(row[i], row[i + 1], row[i + 2], row[i + 3])] += 1
    total = sum(sample.values())
    top = sample.most_common(5)
    print("PIXEL sample_stride4=%d distinct_colors=%d top=%s"
          % (total, len(sample), [(c, n) for c, n in top]))
    transparent = sum(n for c, n in sample.items() if c[3] < 128)
    print("PIXEL transparent_frac=%.4f" % (transparent / total))
    mw = (width + STRIDE - 1) // STRIDE
    mh = (height + STRIDE - 1) // STRIDE
    alpha_table = bytes(1 if v >= 128 else 0 for v in range(256))
    mask = bytearray()
    if transparent / total > 0.20:
        print("PIXEL foreground rule: alpha>=128 (transparent background)")
        for sy in range(mh):
            row = rows[sy * STRIDE]
            mask += row[3::4 * STRIDE].translate(alpha_table)[:mw]
    else:
        bg = top[0][0]
        print("PIXEL foreground rule: alpha>=128 and max channel diff "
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


def coin_and_rmax(rows, fg, mw, width, height):
    """Coin = saturated (gold) foreground; glyphs are grey (seat 016)."""
    sat_count = 0
    sumx = sumy = 0
    for idx in fg:
        x = (idx % mw) * STRIDE
        y = (idx // mw) * STRIDE
        row = rows[y]
        i = 4 * x
        r, g, b = row[i], row[i + 1], row[i + 2]
        if max(r, g, b) - min(r, g, b) > 40:
            sat_count += 1
            sumx += x
            sumy += y
    if sat_count >= 100:
        cx0, cy0 = sumx / sat_count, sumy / sat_count
        coin_r = math.sqrt(sat_count * STRIDE * STRIDE / math.pi)
        coin_ok = True
    else:
        cx0, cy0 = width / 2.0, height / 2.0
        coin_r = 0.0
        coin_ok = False
    print("COIN ok=%s saturated_sampled=%d centroid=(%.1f,%.1f) "
          "radius_est=%.1f" % (coin_ok, sat_count, cx0, cy0, coin_r))
    radii = sorted(math.hypot((idx % mw) * STRIDE - cx0,
                               (idx // mw) * STRIDE - cy0) for idx in fg)
    rmax = radii[int(0.995 * (len(radii) - 1))] if radii else 1.0
    print("GEOMETRY fg_radius p995=%.1f max=%.1f"
          % (rmax, radii[-1] if radii else float("nan")))
    return coin_ok, cx0, cy0, coin_r, rmax


# --------------------------------------------------------------- spiral fit
# Only the proven family: phyllo_sqrt (seat 016), sign -1 expected;
# sign +1 kept as a printed control.

def model_points(cfg, rmax):
    pts = []
    for n in range(256):
        r = rmax * cfg["scale"] * math.sqrt((n + cfg["p1"]) / (255.0 + cfg["p1"]))
        th = cfg["sign"] * n * GA
        pts.append((r * math.cos(th), r * math.sin(th), r, th))
    return pts


def centers_of(cfg, rmax):
    pts = model_points(cfg, rmax)
    ct, st = math.cos(cfg["theta0"]), math.sin(cfg["theta0"])
    return [(cfg["cx"] + x * ct - y * st, cfg["cy"] + x * st + y * ct)
            for (x, y, _r, _th) in pts]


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
        half = 3  # box half-width in stride-4 units (~28px box)
        total = 0
        for (x, y, _r, _th) in pts:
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
    """Coordinate descent maximizing objective(cfg). Deterministic."""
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
          "elapsed=%.2fs" % (len(cfgs), evals, cfgs[0]["sign"], elapsed()))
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


# ------------------------------------------------------------ per-cell stats

def assign_cells(rows, fg, mw, centers, coin_ok, cx0, cy0, coin_r):
    """Assign sampled fg pixels to nearest predicted center (016 rules:
    coin disc excluded, >100 px from every center unassigned). Exact
    256-bin luminance histogram per cell (this seat's addition)."""
    cell_px = 96
    grid = {}
    for n in range(256):
        key = (int(centers[n][0] // cell_px), int(centers[n][1] // cell_px))
        grid.setdefault(key, []).append(n)
    grid_get = grid.get

    def nearest_center(px, py):
        gx, gy = int(px // cell_px), int(py // cell_px)
        best_n, best_d2 = -1, None
        ring = 0
        while ring <= 24:
            for by in range(gy - ring, gy + ring + 1):
                for bx in range(gx - ring, gx + ring + 1):
                    if ring and bx not in (gx - ring, gx + ring) \
                            and by not in (gy - ring, gy + ring):
                        continue
                    for n in grid_get((bx, by), ()):
                        dx = px - centers[n][0]
                        dy = py - centers[n][1]
                        d2 = dx * dx + dy * dy
                        if best_d2 is None or d2 < best_d2:
                            best_d2, best_n = d2, n
            if best_d2 is not None:
                bound = min(px - (gx - ring) * cell_px,
                            (gx + ring + 1) * cell_px - px,
                            py - (gy - ring) * cell_px,
                            (gy + ring + 1) * cell_px - py)
                if best_d2 < bound * bound:
                    break
            ring += 1
        return best_n, best_d2

    cells = [{"n": n, "area": 0, "sumx": 0, "sumy": 0, "sumlum": 0,
              "hist": [0] * 256} for n in range(256)]
    coin_pixels = unassigned = 0
    coin_r2 = coin_r * coin_r
    for idx in fg:
        x = (idx % mw) * STRIDE
        y = (idx // mw) * STRIDE
        if coin_ok and (x - cx0) ** 2 + (y - cy0) ** 2 < coin_r2:
            coin_pixels += 1
            continue
        n, d2 = nearest_center(x, y)
        if n < 0 or d2 is None or d2 > 100.0 * 100.0:
            unassigned += 1
            continue
        row = rows[y]
        i = 4 * x
        lum = (2126 * row[i] + 7152 * row[i + 1] + 722 * row[i + 2]) // 10000
        cell = cells[n]
        cell["area"] += 1
        cell["sumx"] += x
        cell["sumy"] += y
        cell["sumlum"] += lum
        cell["hist"][lum] += 1
    return cells, coin_pixels, unassigned


def pixel_at(rows, width, height, x, y):
    x = min(max(int(round(x)), 0), width - 1)
    y = min(max(int(round(y)), 0), height - 1)
    row = rows[y]
    i = 4 * x
    return row[i], row[i + 1], row[i + 2], row[i + 3]


def lum_of(px):
    return (2126 * px[0] + 7152 * px[1] + 722 * px[2]) // 10000


def derive_streams(cells, centers, rows, width, height):
    """Per-cell grey byte values. Empty cells (area 0) get sentinel 0
    for histogram statistics; centre pixels are always defined."""
    streams = {"modal_lo": [], "modal_hi": [], "centre_pred": [],
               "centre_centroid": [], "median": [], "min_grey": [],
               "max_grey": []}
    diag = {"empty": [], "low_area": [], "modal_tie_cells": 0,
            "modal_share_sum": 0.0, "modal_share_min": 1.0,
            "centre_alpha_low": 0, "centre_saturated": 0,
            "centre_eq_modal": 0, "centre_eq_median": 0,
            "modal_eq_median": 0, "global_hist": [0] * 256}
    for cell in cells:
        n = cell["n"]
        area = cell["area"]
        hist = cell["hist"]
        for v in range(256):
            diag["global_hist"][v] += hist[v]
        if area == 0:
            diag["empty"].append(n)
            modal_lo = modal_hi = median = min_grey = max_grey = 0
            cx, cy = centers[n]
        else:
            if area < AREA_MIN:
                diag["low_area"].append(n)
            top = max(hist)
            modal_lo = hist.index(top)
            modal_hi = 255 - hist[::-1].index(top)
            if modal_hi != modal_lo:
                diag["modal_tie_cells"] += 1
            share = top / area
            diag["modal_share_sum"] += share
            if share < diag["modal_share_min"]:
                diag["modal_share_min"] = share
            target = (area + 1) // 2  # lower median
            acc = 0
            median = 255
            for v in range(256):
                acc += hist[v]
                if acc >= target:
                    median = v
                    break
            min_grey = next(v for v in range(256) if hist[v])
            max_grey = 255 - next(v for v in range(256) if hist[255 - v])
            cx = cell["sumx"] / area
            cy = cell["sumy"] / area
        centre_px = pixel_at(rows, width, height,
                             centers[n][0], centers[n][1])
        centroid_px = pixel_at(rows, width, height, cx, cy)
        centre = lum_of(centre_px)
        if centre_px[3] < 128:
            diag["centre_alpha_low"] += 1
        if max(centre_px[:3]) - min(centre_px[:3]) > 40:
            diag["centre_saturated"] += 1
        if centre == modal_lo:
            diag["centre_eq_modal"] += 1
        if centre == median:
            diag["centre_eq_median"] += 1
        if modal_lo == median:
            diag["modal_eq_median"] += 1
        streams["modal_lo"].append(modal_lo)
        streams["modal_hi"].append(modal_hi)
        streams["centre_pred"].append(centre)
        streams["centre_centroid"].append(lum_of(centroid_px))
        streams["median"].append(median)
        streams["min_grey"].append(min_grey)
        streams["max_grey"].append(max_grey)
    return streams, diag


def census(name, values):
    counts = Counter(values)
    total = len(values)
    entropy = 0.0
    for c in counts.values():
        p = c / total
        entropy -= p * math.log2(p)
    top = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[:8]
    print("CENSUS source=%s distinct=%d entropy_bits_per_byte=%.3f "
          "mean=%.2f min=%d max=%d zeros=%d full255=%d top=%s"
          % (name, len(counts), entropy, sum(values) / total,
             min(values), max(values), counts.get(0, 0),
             counts.get(255, 0), top))
    return len(counts), entropy


# ------------------------------------------------------------- candidates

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
        """Exact byte-sequence forms: as-is, tiled to 32, right-padded
        to 32, complement, nibble-swap, xor with the 9 significant
        s bytes; each big- and little-endian (12 scalars)."""
        tile = (seq * (32 // len(seq) + 1))[:32]
        rightpad = seq[:32].ljust(32, b"\x00")
        comp = bytes(255 - b for b in seq)
        nib = bytes(((b & 15) << 4) | (b >> 4) for b in seq)
        xors = bytes(b ^ self.s_bytes[i % len(self.s_bytes)]
                     for i, b in enumerate(seq))
        for form in (seq, tile, rightpad, comp, nib, xors):
            self.add_scalar(int.from_bytes(form, "big"), family)
            self.add_scalar(int.from_bytes(form, "little"), family)

    def add_whole(self, seq, family):
        self.add_scalar(int.from_bytes(seq, "big") % oracle.N, family)
        self.add_scalar(int.from_bytes(seq, "little") % oracle.N, family)


def orders_of(values):
    """Draw/arm orders (length 256 or 128) + sel9 orders (length 9)."""
    arm_a = [values[n] for n in range(0, 256, 2)]
    arm_b = [values[n] for n in range(1, 256, 2)]
    long_orders = [
        list(values),                       # draw asc (in-out)
        list(reversed(values)),             # draw desc (out-in)
        arm_a + arm_b,                      # arm A then B
        arm_b + arm_a,                      # arm B then A
        arm_a,                              # arm A asc
        list(reversed(arm_a)),              # arm A desc
        arm_b,                              # arm B asc
        list(reversed(arm_b)),              # arm B desc
    ]
    sel9_orders = [
        [values[n] for n in SEL9_S_ORDER],
        [values[n] for n in SEL9_ASC],
        [values[n] for n in reversed(SEL9_ASC)],
    ]
    return long_orders, sel9_orders


# --------------------------------------------------------------------- main

def main():
    header, r_value, s_value = oracle.decode_signature()
    s_bytes = s_value.to_bytes((s_value.bit_length() + 7) // 8, "big")
    assert header == 39, "signature header"
    assert len(s_bytes) == 9, "s significant byte count"
    assert tuple(b - 1 for b in s_bytes) == SEL9_S_ORDER, "sel9 s order"
    assert oracle.mul_jac(1) == oracle.G, "mul_jac generator control"
    print("SIG header=%d r_bits=%d s_significant_bytes=%d sel9_all_arm_A=%s"
          % (header, r_value.bit_length(), len(s_bytes),
             all(n % 2 == 0 for n in SEL9_ASC)))

    rows, width, height = decode_png(PNG_PATH)
    mask, mw, mh, fg = build_mask(rows, width, height)
    if len(fg) < 1000:
        print("DIAGNOSTIC too few foreground pixels (%d). attempts=0 "
              "unique=0 hits=0" % len(fg))
        return 0
    coin_ok, cx0, cy0, coin_r, rmax = coin_and_rmax(rows, fg, mw,
                                                    width, height)
    cfg = fit_spiral(mask, mw, mh, cx0, cy0, rmax, width, height)

    # Refit to per-cell centroids (seat 016), then final assignment.
    centers = centers_of(cfg, rmax)
    cells, coin_px, unassigned = assign_cells(rows, fg, mw, centers,
                                              coin_ok, cx0, cy0, coin_r)
    fixed = {c["n"]: (c["area"], c["sumx"] / c["area"],
                      c["sumy"] / c["area"])
             for c in cells if c["area"] >= AREA_MIN}
    print("REFIT cells_with_area>=%d=%d coin_pixels=%d unassigned=%d "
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

    if fixed:
        cfg = hill_climb(cfg, refit_objective, width, height)
        centers = centers_of(cfg, rmax)
        cells, coin_px, unassigned = assign_cells(rows, fg, mw, centers,
                                                  coin_ok, cx0, cy0, coin_r)
    covered = sum(1 for c in cells if c["area"] >= AREA_MIN)
    print("MODEL final sign=%+d scale=%.4f theta0_deg=%.3f "
          "center=(%.1f,%.1f) p1=%.4f covered_area>=%d=%d/256 "
          "coin_pixels=%d unassigned=%d elapsed=%.2fs"
          % (cfg["sign"], cfg["scale"], math.degrees(cfg["theta0"]) % 360.0,
             cfg["cx"], cfg["cy"], cfg["p1"], AREA_MIN, covered,
             coin_px, unassigned, elapsed()))
    if cfg["sign"] != -1 or covered < 200:
        print("DIAGNOSTIC geometry diverged from seat 016 "
              "(sign -1, ~240-252 covered expected); downstream "
              "numbers are extraction-suspect")

    streams, diag = derive_streams(cells, centers, rows, width, height)
    nonempty = 256 - len(diag["empty"])
    print("CELLS empty_area0=%d positions=%s low_area<%d=%d positions=%s"
          % (len(diag["empty"]), diag["empty"], AREA_MIN,
             len(diag["low_area"]), diag["low_area"]))
    print("MODAL tie_cells=%d mean_share=%.4f min_share=%.4f "
          "nonempty_cells=%d"
          % (diag["modal_tie_cells"],
             diag["modal_share_sum"] / nonempty if nonempty else 0.0,
             diag["modal_share_min"] if nonempty else 0.0, nonempty))
    print("CENTRE alpha<128=%d saturated=%d eq_modal_lo=%d eq_median=%d "
          "modal_lo_eq_median=%d (of 256)"
          % (diag["centre_alpha_low"], diag["centre_saturated"],
             diag["centre_eq_modal"], diag["centre_eq_median"],
             diag["modal_eq_median"]))
    global_hist = diag["global_hist"]
    global_total = sum(global_hist)
    global_top = sorted(((v, c) for v, c in enumerate(global_hist) if c),
                        key=lambda kv: (-kv[1], kv[0]))[:10]
    print("CENSUS global_assigned_fg sampled_px=%d distinct_grey=%d "
          "top=%s" % (global_total,
                      sum(1 for c in global_hist if c), global_top))

    primary = ("modal_lo", "modal_hi", "centre_pred", "centre_centroid")
    controls = ("median", "min_grey", "max_grey")
    for name in primary + controls:
        assert len(streams[name]) == 256, "stream length"
        assert all(0 <= v <= 255 for v in streams[name]), "byte range"
        census(name, streams[name])

    cand = Candidates(s_bytes)
    for name in primary + controls:
        family = "primary" if name in primary else "control"
        long_orders, sel9_orders = orders_of(streams[name])
        for order in long_orders:
            seq = bytes(order)
            for i in range(len(seq) - 31):
                cand.add_window(seq[i:i + 32], family + "_window")
            cand.add_exact_forms(seq, family + "_exact")
            cand.add_whole(seq, family + "_exact")
        for order in sel9_orders:
            seq = bytes(order)
            cand.add_exact_forms(seq, family + "_sel9")
            cand.add_whole(seq, family + "_sel9")

    # Exact by construction: 7 sources x [windows (4x225 + 4x97) x 2
    # endian + 11 sequences x (12 exact forms + 2 whole)] = 7 x 2730.
    assert cand.generated == 19110, "generated count drift: %d" % cand.generated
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
          % (cand.generated, len(cand.seen), cand.invalid, hits_k, hits_d,
             elapsed()))
    print("SUMMARY attempts=%d unique=%d hits=%d elapsed=%.2fs"
          % (cand.generated, len(cand.seen), hits, elapsed()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
