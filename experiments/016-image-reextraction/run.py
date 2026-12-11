#!/usr/bin/env python3
"""Seat 016 -- image re-extraction from assets/puzzle.png (CI only).

Pure stdlib: PNG chunk parse + zlib inflate + unfilter (no PIL), then
stride-2 foreground blob segmentation, spiral model search/fit
(phyllotaxis vs two-arm Archimedean vs single Archimedean), per-cell
mean/median grey in draw order, and a diff against the seat-002
transcription tone sequence under several order mappings.

Defensive by design: asserts only on PNG decode integrity. Any blob
count != 256+coin is printed as diagnostics and the run still exits 0.
No key candidates are generated; hits=0 by construction.
"""

import csv
import hashlib
import json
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
GA = 2.0 * math.pi / ((1.0 + math.sqrt(5.0)) / 2.0) ** 2  # golden angle
STRIDE = 2  # mask/blob/pixel stats sampled every 2nd pixel both axes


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
        elif f == 2:  # Up: bytewise add of previous row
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
                pa = p - a
                if pa < 0:
                    pa = -pa
                pb = p - b
                if pb < 0:
                    pb = -pb
                pc = p - c
                if pc < 0:
                    pc = -pc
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
    print("PNG file bytes=%d sha256=%s" % (len(data), hashlib.sha256(data).hexdigest()))
    try:
        meta = json.loads((ROOT / "data" / "puzzle.json").read_text())
        want = meta["image"]["sha256"]
        print("PNG sha256 matches puzzle.json: %s" % (hashlib.sha256(data).hexdigest() == want))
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
        assert len(payload) == length and pos + 12 + length <= len(data), "truncated chunk"
        crc_stored = struct.unpack(">I", data[pos + 8 + length:pos + 12 + length])[0]
        assert (zlib.crc32(ctype + payload) & 0xFFFFFFFF) == crc_stored, "chunk CRC mismatch"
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
    print("PNG chunks=%s trailing_bytes=%d" % (dict(sorted(chunk_counts.items())), trailing))
    print("PNG IHDR width=%d height=%d bit_depth=%d color_type=%d interlace=%d"
          % (width, height, bit_depth, color_type, interlace))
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
            rgba = row_to_rgba(pass_rows[j], pw, color_type, bit_depth, pal_tables)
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


def ranks(vals):
    order = sorted(range(len(vals)), key=lambda i: vals[i])
    out = [0.0] * len(vals)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and vals[order[j + 1]] == vals[order[i]]:
            j += 1
        avg = 0.5 * (i + j) + 1.0
        for k in range(i, j + 1):
            out[order[k]] = avg
        i = j + 1
    return out


def pearson(xs, ys):
    if len(xs) < 3:
        return float("nan")
    mx, my = mean(xs), mean(ys)
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den = math.sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys))
    return num / den if den > 0 else float("nan")


def spearman(xs, ys):
    if len(xs) < 3:
        return float("nan")
    return pearson(ranks(xs), ranks(ys))


# ------------------------------------------------------------- mask and blobs

def build_mask(rows, width, height):
    """Foreground mask at STRIDE sampling. Returns mask, mw, mh, fg indices."""
    sample = Counter()
    alpha_bins = Counter()
    for y in range(0, height, 4):
        row = rows[y]
        for x in range(0, width, 4):
            i = 4 * x
            sample[(row[i], row[i + 1], row[i + 2], row[i + 3])] += 1
            alpha_bins[row[i + 3] // 32] += 1
    total = sum(sample.values())
    top = sample.most_common(5)
    print("PIXEL sample_stride4=%d distinct_colors=%d top=%s"
          % (total, len(sample), [(c, n) for c, n in top]))
    print("PIXEL alpha_bins32=%s" % dict(sorted(alpha_bins.items())))
    transparent = sum(n for c, n in sample.items() if c[3] < 128)
    print("PIXEL transparent_frac=%.4f" % (transparent / total))
    mw = (width + STRIDE - 1) // STRIDE
    mh = (height + STRIDE - 1) // STRIDE
    mask = bytearray(mw * mh)
    fg = []
    if transparent / total > 0.20:
        print("PIXEL foreground rule: alpha>=128 (transparent background)")
        for sy in range(mh):
            row = rows[sy * STRIDE]
            base = sy * mw
            for sx in range(mw):
                if row[4 * STRIDE * sx + 3] >= 128:
                    mask[base + sx] = 1
                    fg.append(base + sx)
    else:
        bg = top[0][0]
        print("PIXEL foreground rule: alpha>=128 and max channel diff from bg %s > 24"
              % (bg,))
        br, bgc, bb = bg[0], bg[1], bg[2]
        for sy in range(mh):
            row = rows[sy * STRIDE]
            base = sy * mw
            for sx in range(mw):
                i = 4 * STRIDE * sx
                if row[i + 3] < 128:
                    continue
                if (abs(row[i] - br) > 24 or abs(row[i + 1] - bgc) > 24
                        or abs(row[i + 2] - bb) > 24):
                    mask[base + sx] = 1
                    fg.append(base + sx)
    print("MASK stride=%d size=%dx%d fg_sampled=%d fg_frac=%.4f elapsed=%.2fs"
          % (STRIDE, mw, mh, len(fg), len(fg) / (mw * mh), elapsed()))
    return mask, mw, mh, fg


def find_blobs(mask, mw, mh, rows):
    """8-connected components on the sampled mask, with pixel statistics."""
    work = bytearray(mask)
    blobs = []
    for seed in range(mw * mh):
        if not work[seed]:
            continue
        stack = [seed]
        work[seed] = 0
        area = 0
        sumx = sumy = 0
        sumr = sumg = sumb = sumlum = sumsat = 0
        hist = [0] * 32
        minx = maxx = seed % mw
        miny = maxy = seed // mw
        while stack:
            idx = stack.pop()
            sx = idx % mw
            sy = idx // mw
            area += 1
            x = sx * STRIDE
            y = sy * STRIDE
            sumx += x
            sumy += y
            if sx < minx:
                minx = sx
            if sx > maxx:
                maxx = sx
            if sy < miny:
                miny = sy
            if sy > maxy:
                maxy = sy
            row = rows[y]
            i = 4 * x
            r, g, b = row[i], row[i + 1], row[i + 2]
            sumr += r
            sumg += g
            sumb += b
            lum = (2126 * r + 7152 * g + 722 * b) // 10000
            sumlum += lum
            hist[min(31, lum // 8)] += 1
            sumsat += max(r, g, b) - min(r, g, b)
            left = sx > 0
            right = sx + 1 < mw
            if sy > 0:
                nbase = idx - mw
                if left and work[nbase - 1]:
                    work[nbase - 1] = 0
                    stack.append(nbase - 1)
                if work[nbase]:
                    work[nbase] = 0
                    stack.append(nbase)
                if right and work[nbase + 1]:
                    work[nbase + 1] = 0
                    stack.append(nbase + 1)
            if left and work[idx - 1]:
                work[idx - 1] = 0
                stack.append(idx - 1)
            if right and work[idx + 1]:
                work[idx + 1] = 0
                stack.append(idx + 1)
            if sy + 1 < mh:
                nbase = idx + mw
                if left and work[nbase - 1]:
                    work[nbase - 1] = 0
                    stack.append(nbase - 1)
                if work[nbase]:
                    work[nbase] = 0
                    stack.append(nbase)
                if right and work[nbase + 1]:
                    work[nbase + 1] = 0
                    stack.append(nbase + 1)
        blobs.append({
            "area": area, "cx": sumx / area, "cy": sumy / area,
            "sumx": sumx, "sumy": sumy, "sumr": sumr, "sumg": sumg,
            "sumb": sumb, "sumlum": sumlum, "sumsat": sumsat, "hist": hist,
            "bbox": (minx * STRIDE, miny * STRIDE, maxx * STRIDE, maxy * STRIDE),
        })
    blobs.sort(key=lambda bl: -bl["area"])
    for k, bl in enumerate(blobs):
        bl["id"] = k
        bl["mean_grey"] = bl["sumlum"] / bl["area"]
        bl["mean_sat"] = bl["sumsat"] / bl["area"]
    return blobs


def hist_quantile(hist, q):
    total = sum(hist)
    if total == 0:
        return float("nan")
    target = q * total
    acc = 0
    for b in range(32):
        acc += hist[b]
        if acc >= target:
            return b * 8 + 4.0
    return 252.0


# --------------------------------------------------------------- spiral models

def model_points(cfg, rmax):
    """256 predicted centers relative to spiral center, theta0 not applied."""
    fam = cfg["family"]
    sign = cfg["sign"]
    scale = cfg["scale"]
    p1 = cfg["p1"]
    p2 = cfg["p2"]
    pts = []
    for n in range(256):
        if fam == "phyllo_sqrt":
            r = rmax * scale * math.sqrt((n + p1) / (255.0 + p1))
            th = sign * n * GA
        elif fam == "phyllo_linear":
            r = rmax * scale * (n + p1) / (255.0 + p1)
            th = sign * n * GA
        elif fam == "twoarm_linear":
            m, arm = n // 2, n % 2
            r = rmax * scale * (p2 + (1.0 - p2) * m / 127.0)
            th = sign * m * p1 * 2.0 * math.pi / 127.0 + arm * math.pi
        elif fam == "twoarm_sqrt":
            m, arm = n // 2, n % 2
            r = rmax * scale * math.sqrt((m + p2) / (127.0 + p2))
            th = sign * m * p1 * 2.0 * math.pi / 127.0 + arm * math.pi
        elif fam == "single_linear":
            r = rmax * scale * (p2 + (1.0 - p2) * n / 255.0)
            th = sign * n * p1 * 2.0 * math.pi / 255.0
        else:
            r, th = 0.0, 0.0
        pts.append((r * math.cos(th), r * math.sin(th), r, th))
    return pts


def centers_of(cfg, rmax):
    pts = model_points(cfg, rmax)
    ct, st = math.cos(cfg["theta0"]), math.sin(cfg["theta0"])
    return [(cfg["cx"] + x * ct - y * st, cfg["cy"] + x * st + y * ct)
            for (x, y, _r, _th) in pts]


class Density:
    """Integral image of the mask at full-res stride 4, for box scoring."""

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
            x1 = ux - half
            x2 = ux + half + 1
            y1 = uy - half
            y2 = uy + half + 1
            if x1 < 0:
                x1 = 0
            if y1 < 0:
                y1 = 0
            if x2 > iw:
                x2 = iw
            if y2 > ih:
                y2 = ih
            if x2 <= x1 or y2 <= y1:
                total -= 20
                continue
            total += (integ[y2][x2] - integ[y1][x2]
                      - integ[y2][x1] + integ[y1][x1])
        return total


def config_grid(cx, cy):
    cfgs = []
    for sign in (1, -1):
        for scale in (0.95, 0.985, 1.02):
            base = {"sign": sign, "scale": scale, "theta0": 0.0,
                    "cx": cx, "cy": cy, "score": None}
            cfgs.append(dict(base, family="phyllo_sqrt", p1=1.0, p2=0.0))
            cfgs.append(dict(base, family="phyllo_linear", p1=1.0, p2=0.0))
            for turns in (1.5, 2.0, 2.5, 3.0, 3.5):
                for rin in (0.08, 0.18):
                    cfgs.append(dict(base, family="twoarm_linear",
                                     p1=turns, p2=rin))
                cfgs.append(dict(base, family="twoarm_sqrt",
                                 p1=turns, p2=1.0))
            for turns in (3.0, 4.0, 5.0, 6.0):
                for rin in (0.05, 0.12):
                    cfgs.append(dict(base, family="single_linear",
                                     p1=turns, p2=rin))
    return cfgs


PARAM_STEPS = {  # theta0, scale, cx, cy, p1, p2 : (initial step, min step)
    "theta0": (0.01, 0.0002),
    "scale": (0.01, 0.0005),
    "cx": (8.0, 0.5),
    "cy": (8.0, 0.5),
    "p1": (0.05, 0.002),
    "p2": (0.02, 0.001),
}
PARAM_BOUNDS = {
    "scale": (0.75, 1.20), "p1": (0.0, 10.0), "p2": (0.0, 4.0),
}


def hill_climb(cfg, objective, width, height):
    """Coordinate descent maximizing objective(cfg). Deterministic."""
    cfg = dict(cfg)
    best = objective(cfg)
    steps = dict((k, v[0]) for k, v in PARAM_STEPS.items())
    if cfg["family"].startswith("phyllo"):
        steps["p1"] = 0.25  # offset parameter
        steps["p2"] = 0.0
    for _round in range(200):
        improved = False
        for key in ("theta0", "scale", "cx", "cy", "p1", "p2"):
            step = steps[key]
            if step == 0.0:
                continue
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


def assign_blobs(blobs, centers):
    """Nearest-center assignment of blob centroids. Returns stats + mapping."""
    mapping = []
    dists = []
    weights = []
    cell_area = [0] * 256
    for bl in blobs:
        best_n, best_d2 = -1, None
        for n in range(256):
            dx = bl["cx"] - centers[n][0]
            dy = bl["cy"] - centers[n][1]
            d2 = dx * dx + dy * dy
            if best_d2 is None or d2 < best_d2:
                best_d2, best_n = d2, n
        d = math.sqrt(best_d2)
        mapping.append(best_n)
        dists.append(d)
        weights.append(bl["area"])
        if d <= 90.0:
            cell_area[best_n] += bl["area"]
    total_area = sum(weights) or 1
    within = sum(w for w, d in zip(weights, dists) if d <= 60.0)
    rms = math.sqrt(sum(w * d * d for w, d in zip(weights, dists)) / total_area)
    covered = sum(1 for a in cell_area if a >= 20)
    return {"mapping": mapping, "dists": dists, "rms": rms,
            "within60_frac": within / total_area, "covered_cells": covered,
            "cell_area": cell_area, "median_dist": median(dists)}


# ------------------------------------------------------------------------ main

TONE_ORD = {"light": 1, "medium-light": 2, "medium": 3,
            "medium-dark": 4, "dark": 5}


def tone_ordinal(raw):
    primary = raw.split("+")[0].strip()
    return TONE_ORD.get(primary)


def main():
    attempts = 0
    rows, width, height = decode_png(PNG_PATH)
    mask, mw, mh, fg = build_mask(rows, width, height)
    blobs = find_blobs(mask, mw, mh, rows)
    areas = [bl["area"] for bl in blobs]
    print("BLOBS total=%d area_sampled: max=%d median=%.1f p90=%.1f "
          "count_area>=6=%d count_area>=20=%d count_area>=100=%d elapsed=%.2fs"
          % (len(blobs), max(areas) if areas else 0, median(areas),
             percentile(areas, 0.9),
             sum(1 for a in areas if a >= 6),
             sum(1 for a in areas if a >= 20),
             sum(1 for a in areas if a >= 100), elapsed()))
    for bl in blobs[:8]:
        print("BLOB id=%d area=%d centroid=(%.1f,%.1f) mean_grey=%.1f "
              "mean_sat=%.1f bbox=%s"
              % (bl["id"], bl["area"], bl["cx"], bl["cy"], bl["mean_grey"],
                 bl["mean_sat"], bl["bbox"]))
    if len(blobs) < 20:
        print("DIAGNOSTIC too few blobs (%d); cannot fit spiral. hits=0" % len(blobs))
        return 0

    # Coin: most saturated large blob (gold), expected near image center.
    big = [bl for bl in blobs if bl["area"] >= 100]
    coin = max(big, key=lambda bl: bl["mean_sat"]) if big else None
    coin_ok = coin is not None and coin["mean_sat"] > 40.0
    if coin_ok:
        coin_r = math.sqrt(coin["area"] * STRIDE * STRIDE / math.pi)
        cx0, cy0 = coin["cx"], coin["cy"]
        print("COIN blob_id=%d area=%d centroid=(%.1f,%.1f) radius_est=%.1f "
              "mean_grey=%.1f mean_sat=%.1f bbox=%s"
              % (coin["id"], coin["area"], cx0, cy0, coin_r,
                 coin["mean_grey"], coin["mean_sat"], coin["bbox"]))
    else:
        coin_r = 0.0
        cx0, cy0 = width / 2.0, height / 2.0
        print("COIN not identified by saturation (best mean_sat=%.1f); "
              "using image center (%.1f,%.1f)"
              % (coin["mean_sat"] if coin else -1.0, cx0, cy0))

    emoji_blobs = []
    coin_fragments = 0
    for bl in blobs:
        if bl["area"] < 6:
            continue
        if coin_ok:
            d = math.hypot(bl["cx"] - cx0, bl["cy"] - cy0)
            if bl is coin or d < coin_r * 1.05:
                coin_fragments += 1
                bl["is_coin"] = True
                continue
        bl["is_coin"] = False
        emoji_blobs.append(bl)
    print("BLOBS emoji_fragments_area>=6=%d coin_fragments=%d "
          "(expect ~256 emoji cells + 1 coin; fragments exceed cells when "
          "glyphs have disconnected parts, fall short when glyphs touch)"
          % (len(emoji_blobs), coin_fragments))
    if len(emoji_blobs) < 50:
        print("DIAGNOSTIC too few emoji fragments; aborting fit. hits=0")
        return 0
    med_area = median([bl["area"] for bl in emoji_blobs])
    merged = [bl for bl in emoji_blobs if bl["area"] > 3.0 * med_area]
    print("BLOBS fragment_area median=%.1f merged_suspects_area>3x_median=%d"
          % (med_area, len(merged)))

    radii = sorted(math.hypot(bl["cx"] - cx0, bl["cy"] - cy0)
                   for bl in emoji_blobs)
    rmax = radii[int(0.995 * (len(radii) - 1))]
    print("GEOMETRY fragment_radius min=%.1f median=%.1f p995=%.1f max=%.1f"
          % (radii[0], median(radii), rmax, radii[-1]))

    # Stage 1: coarse theta0 scan per config on every 4th center.
    density = Density(mask, mw, mh)
    cfgs = config_grid(cx0, cy0)
    for cfg in cfgs:
        best_theta, best_score = 0.0, None
        cfg_pts = model_points(cfg, rmax)
        for deg in range(360):
            cfg["theta0"] = math.radians(deg)
            s = density.score(cfg, rmax, subset=True, pts=cfg_pts)
            attempts += 1
            if best_score is None or s > best_score:
                best_theta, best_score = cfg["theta0"], s
        cfg["theta0"] = best_theta
        cfg["score"] = best_score
    print("MODEL stage1 configs=%d theta_evals=%d elapsed=%.2fs"
          % (len(cfgs), attempts, elapsed()))

    # Stage 2: hill-climb the best config per family plus overall top 6.
    ranked = sorted(cfgs, key=lambda c: -c["score"])
    chosen = []
    seen_families = set()
    for cfg in ranked:
        if cfg["family"] not in seen_families:
            chosen.append(cfg)
            seen_families.add(cfg["family"])
    for cfg in ranked[:6]:
        if cfg not in chosen:
            chosen.append(cfg)
    refined = []
    for cfg in chosen:
        def objective(trial, _d=density):
            return _d.score(trial, rmax, subset=False)
        rc = hill_climb(cfg, objective, width, height)
        centers = centers_of(rc, rmax)
        stats = assign_blobs(emoji_blobs, centers)
        rc["assign"] = stats
        refined.append(rc)
        print("MODEL family=%s sign=%+d scale=%.4f theta0_deg=%.3f "
              "center=(%.1f,%.1f) p1=%.4f p2=%.4f density_score=%d "
              "covered_cells=%d/256 within60_frac=%.3f blob_rms=%.1f "
              "median_blob_dist=%.1f"
              % (rc["family"], rc["sign"], rc["scale"],
                 math.degrees(rc["theta0"]) % 360.0, rc["cx"], rc["cy"],
                 rc["p1"], rc["p2"], rc["score"], stats["covered_cells"],
                 stats["within60_frac"], stats["rms"], stats["median_dist"]))
    refined.sort(key=lambda c: (-c["assign"]["covered_cells"],
                                -c["assign"]["within60_frac"],
                                c["assign"]["rms"]))
    best = refined[0]
    print("MODEL best family=%s sign=%+d covered=%d within60=%.3f rms=%.1f "
          "elapsed=%.2fs"
          % (best["family"], best["sign"], best["assign"]["covered_cells"],
             best["assign"]["within60_frac"], best["assign"]["rms"], elapsed()))

    # Arm-swap / start-shift variants of the best model: does geometry
    # distinguish which arm is n=0 (arm A in in-out order)?
    for label, dtheta in (("arm_swap_theta+pi", math.pi),
                          ("shift_theta+GA", GA), ("shift_theta-GA", -GA)):
        variant = dict(best)
        variant["theta0"] = best["theta0"] + dtheta
        vstats = assign_blobs(emoji_blobs, centers_of(variant, rmax))
        print("VARIANT %s covered=%d within60=%.3f rms=%.1f"
              % (label, vstats["covered_cells"], vstats["within60_frac"],
                 vstats["rms"]))

    # Refit parameters to per-cell blob centroids (area-weighted).
    def cell_centroids(cfg):
        centers = centers_of(cfg, rmax)
        stats = assign_blobs(emoji_blobs, centers)
        agg = {}
        for bl, n, d in zip(emoji_blobs, stats["mapping"], stats["dists"]):
            if d > 90.0:
                continue
            a = agg.setdefault(n, [0, 0.0, 0.0])
            a[0] += bl["area"]
            a[1] += bl["area"] * bl["cx"]
            a[2] += bl["area"] * bl["cy"]
        cells = dict((n, (a[0], a[1] / a[0], a[2] / a[0]))
                     for n, a in agg.items() if a[0] >= 20)
        return cells

    fixed_cells = cell_centroids(best)
    print("REFIT cells_with_area>=20=%d" % len(fixed_cells))

    def refit_objective(trial):
        centers = centers_of(trial, rmax)
        num = den = 0.0
        for n, (area, ccx, ccy) in fixed_cells.items():
            dx = ccx - centers[n][0]
            dy = ccy - centers[n][1]
            num += area * (dx * dx + dy * dy)
            den += area
        return -math.sqrt(num / den) if den else -1e9

    rms_before = -refit_objective(best)
    fitted = hill_climb(best, refit_objective, width, height)
    rms_after = -refit_objective(fitted)
    print("REFIT centroid_rms before=%.2f after=%.2f family=%s sign=%+d "
          "scale=%.4f theta0_deg=%.3f center=(%.1f,%.1f) p1=%.4f p2=%.4f"
          % (rms_before, rms_after, fitted["family"], fitted["sign"],
             fitted["scale"], math.degrees(fitted["theta0"]) % 360.0,
             fitted["cx"], fitted["cy"], fitted["p1"], fitted["p2"]))
    best = fitted
    centers = centers_of(best, rmax)
    pts = model_points(best, rmax)
    blob_stats = assign_blobs(emoji_blobs, centers)
    print("MODEL final covered=%d/256 within60_frac=%.3f blob_rms=%.1f"
          % (blob_stats["covered_cells"], blob_stats["within60_frac"],
             blob_stats["rms"]))

    # Per-cell pixel statistics: assign sampled fg pixels to nearest
    # predicted center via a spatial grid (robust to split/merged glyphs).
    cell_px = 96
    grid = {}
    for n in range(256):
        key = (int(centers[n][0] // cell_px), int(centers[n][1] // cell_px))
        grid.setdefault(key, []).append(n)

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
                    for n in grid.get((bx, by), ()):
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
        return best_n, math.sqrt(best_d2) if best_d2 is not None else 1e9

    cells = []
    for n in range(256):
        cells.append({"n": n, "area": 0, "sumx": 0, "sumy": 0, "sumr": 0,
                      "sumg": 0, "sumb": 0, "sumlum": 0, "sumsat": 0,
                      "hist": [0] * 32, "fragments": 0})
    for bl, n in zip(emoji_blobs, blob_stats["mapping"]):
        cells[n]["fragments"] += 1
        bl["cell"] = n
    coin_pixels = unassigned_pixels = 0
    for idx in fg:
        sx, sy = idx % mw, idx // mw
        x, y = sx * STRIDE, sy * STRIDE
        if coin_ok and (x - cx0) ** 2 + (y - cy0) ** 2 < coin_r * coin_r:
            coin_pixels += 1
            continue
        n, d = nearest_center(x, y)
        if n < 0 or d > 100.0:
            unassigned_pixels += 1
            continue
        row = rows[y]
        i = 4 * x
        r, g, b = row[i], row[i + 1], row[i + 2]
        cell = cells[n]
        cell["area"] += 1
        cell["sumx"] += x
        cell["sumy"] += y
        cell["sumr"] += r
        cell["sumg"] += g
        cell["sumb"] += b
        lum = (2126 * r + 7152 * g + 722 * b) // 10000
        cell["sumlum"] += lum
        cell["hist"][min(31, lum // 8)] += 1
        cell["sumsat"] += max(r, g, b) - min(r, g, b)
    print("CELLS coin_pixels_sampled=%d unassigned_pixels_sampled=%d "
          "assigned=%d elapsed=%.2fs"
          % (coin_pixels, unassigned_pixels,
             sum(c["area"] for c in cells), elapsed()))

    for cell in cells:
        n = cell["n"]
        cell["pred_x"], cell["pred_y"] = centers[n]
        cell["pred_r"] = pts[n][2] * 1.0
        cell["pred_theta_deg"] = (math.degrees(best["theta0"] + pts[n][3])
                                  % 360.0)
        if cell["area"]:
            cell["cx"] = cell["sumx"] / cell["area"]
            cell["cy"] = cell["sumy"] / cell["area"]
            cell["mean_grey"] = cell["sumlum"] / cell["area"]
            cell["median_grey"] = hist_quantile(cell["hist"], 0.5)
            cell["p25_grey"] = hist_quantile(cell["hist"], 0.25)
            cell["mean_sat"] = cell["sumsat"] / cell["area"]
            cell["radius"] = math.hypot(cell["cx"] - best["cx"],
                                        cell["cy"] - best["cy"])
            cell["angle_deg"] = math.degrees(
                math.atan2(cell["cy"] - best["cy"],
                           cell["cx"] - best["cx"])) % 360.0
            cell["residual"] = math.hypot(cell["cx"] - cell["pred_x"],
                                          cell["cy"] - cell["pred_y"])
        else:
            cell["cx"] = cell["cy"] = cell["mean_grey"] = float("nan")
            cell["median_grey"] = cell["p25_grey"] = float("nan")
            cell["mean_sat"] = cell["radius"] = cell["angle_deg"] = float("nan")
            cell["residual"] = float("nan")
    filled = [c for c in cells if c["area"] >= 20]
    residuals = [c["residual"] for c in filled]
    print("CELLS filled_area>=20=%d/256 empty=%d residual_px mean=%.1f "
          "median=%.1f p90=%.1f max=%.1f"
          % (len(filled), 256 - len(filled), mean(residuals),
             median(residuals), percentile(residuals, 0.9),
             max(residuals) if residuals else float("nan")))
    print("CELLS mean_sat_of_assigned=%.2f (near 0 confirms greyscale glyphs)"
          % mean([c["mean_sat"] for c in filled]))
    radii_seq = [cells[n]["radius"] for n in range(256)
                 if cells[n]["area"] >= 20]
    inversions = sum(1 for a, b in zip(radii_seq, radii_seq[1:]) if b < a)
    print("ORDER radius_inversions_in_n=%d of %d adjacent pairs; "
          "spearman(n, radius)=%.4f"
          % (inversions, len(radii_seq) - 1,
             spearman([c["n"] for c in filled], [c["radius"] for c in filled])))

    # Transcription diff.
    transcription = []
    with open(CSV_PATH, newline="", encoding="utf-8") as fh:
        for rec in csv.DictReader(fh):
            transcription.append(rec)
    transcription.sort(key=lambda rec: int(rec["index"]))
    print("TRANSCRIPTION rows=%d" % len(transcription))

    def mapping_cell(name, index):
        k = index - 1  # 0..255 in transcription draw order
        if name == "in_out_AB":
            return k
        if name == "in_out_BA_pairswap":
            return k ^ 1
        if name == "out_in_AB":
            return 255 - k
        if name == "out_in_BA_pairswap":
            return (255 - k) ^ 1
        if name == "arms_A_then_B":
            return 2 * k if k < 128 else 2 * (k - 128) + 1
        if name == "arms_B_then_A":
            return 2 * k + 1 if k < 128 else 2 * (k - 128)
        return k

    for name in ("in_out_AB", "in_out_BA_pairswap", "out_in_AB",
                 "out_in_BA_pairswap", "arms_A_then_B", "arms_B_then_A"):
        ords, greys, meds, p25s = [], [], [], []
        for rec in transcription:
            tone = tone_ordinal(rec["skin_tone"])
            if tone is None:
                continue
            cell = cells[mapping_cell(name, int(rec["index"]))]
            if cell["area"] < 20:
                continue
            ords.append(tone)
            greys.append(cell["mean_grey"])
            meds.append(cell["median_grey"])
            p25s.append(cell["p25_grey"])
        print("TONE mapping=%s n=%d spearman(tone,mean_grey)=%.3f "
              "spearman(tone,median_grey)=%.3f spearman(tone,p25_grey)=%.3f "
              "(negative expected: darker tone -> darker grey)"
              % (name, len(ords), spearman(ords, greys),
                 spearman(ords, meds), spearman(ords, p25s)))

    # Group stats + same-base concordance under the primary mapping.
    groups = {}
    for rec in transcription:
        cell = cells[mapping_cell("in_out_AB", int(rec["index"]))]
        if cell["area"] < 20:
            continue
        groups.setdefault(rec["skin_tone"].split("+")[0], []).append(cell)
    for tone in sorted(groups):
        vals = [c["mean_grey"] for c in groups[tone]]
        meds = [c["median_grey"] for c in groups[tone]]
        print("TONE group=%s n=%d mean_grey=%.1f median_of_mean=%.1f "
              "median_grey=%.1f"
              % (tone, len(vals), mean(vals), median(vals), median(meds)))

    by_base = {}
    for rec in transcription:
        tone = tone_ordinal(rec["skin_tone"])
        if tone is None:
            continue
        cell = cells[mapping_cell("in_out_AB", int(rec["index"]))]
        if cell["area"] < 20:
            continue
        base = rec["codepoints_hex"].split()[0]
        by_base.setdefault(base, []).append((tone, cell["mean_grey"],
                                             cell["median_grey"]))
    concordant = discordant = tied = 0
    for items in by_base.values():
        for i in range(len(items)):
            for j in range(i + 1, len(items)):
                if items[i][0] == items[j][0]:
                    continue
                darker, lighter = (items[i], items[j]) \
                    if items[i][0] > items[j][0] else (items[j], items[i])
                if darker[1] < lighter[1] - 0.5:
                    concordant += 1
                elif darker[1] > lighter[1] + 0.5:
                    discordant += 1
                else:
                    tied += 1
    pairs = concordant + discordant + tied
    print("TONE same_base_pairs=%d concordant=%d discordant=%d tied=%d "
          "concordance=%.3f (0.5 = chance)"
          % (pairs, concordant, discordant, tied,
             concordant / pairs if pairs else float("nan")))

    # Quantile classification agreement (grey rank -> tone class).
    toned = []
    for rec in transcription:
        tone = tone_ordinal(rec["skin_tone"])
        if tone is None:
            continue
        cell = cells[mapping_cell("in_out_AB", int(rec["index"]))]
        if cell["area"] >= 20:
            toned.append((cell["mean_grey"], tone))
    toned.sort()
    counts = Counter(t for _g, t in toned)
    agree = 0
    pos = 0
    for tone in (5, 4, 3, 2, 1):  # darkest grey first
        for _ in range(counts.get(tone, 0)):
            if pos < len(toned) and toned[pos][1] == tone:
                agree += 1
            pos += 1
    print("TONE quantile_classify n=%d agreement=%.3f (chance ~0.20)"
          % (len(toned), agree / len(toned) if toned else float("nan")))

    # Innermost / outermost cells vs transcription rows.
    for label, ns in (("innermost", range(8)), ("outermost", range(248, 256))):
        for n in ns:
            cell = cells[n]
            rec = transcription[n] if n < len(transcription) else {}
            print("CELL %s n=%d radius=%.1f angle_deg=%.1f area=%d "
                  "fragments=%d mean_grey=%.1f residual=%.1f | "
                  "transcription index=%s arm=%s tone=%s name=%s"
                  % (label, n, cell["radius"], cell["angle_deg"],
                     cell["area"], cell["fragments"], cell["mean_grey"],
                     cell["residual"], rec.get("index"), rec.get("arm"),
                     rec.get("skin_tone"), rec.get("name")))

    # Ship extracted geometry (generated in CI; see FINDINGS.md).
    geo_path = HERE / "geometry.csv"
    with open(geo_path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(["n", "transcription_index", "arm", "skin_tone",
                         "glyph", "name", "pred_x", "pred_y", "centroid_x",
                         "centroid_y", "radius", "angle_deg", "residual_px",
                         "area_sampled", "fragments", "mean_grey",
                         "median_grey", "p25_grey", "mean_r", "mean_g",
                         "mean_b", "mean_sat"])
        for n in range(256):
            cell = cells[n]
            rec = transcription[n] if n < len(transcription) else {}
            area = cell["area"] or 1
            writer.writerow([
                n, rec.get("index", ""), rec.get("arm", ""),
                rec.get("skin_tone", ""), rec.get("glyph", ""),
                rec.get("name", ""),
                "%.2f" % cell["pred_x"], "%.2f" % cell["pred_y"],
                "%.2f" % cell["cx"], "%.2f" % cell["cy"],
                "%.2f" % cell["radius"], "%.2f" % cell["angle_deg"],
                "%.2f" % cell["residual"], cell["area"], cell["fragments"],
                "%.2f" % cell["mean_grey"], "%.2f" % cell["median_grey"],
                "%.2f" % cell["p25_grey"],
                "%.2f" % (cell["sumr"] / area), "%.2f" % (cell["sumg"] / area),
                "%.2f" % (cell["sumb"] / area), "%.2f" % cell["mean_sat"]])
    blobs_path = HERE / "blobs.csv"
    with open(blobs_path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(["blob_id", "area_sampled", "centroid_x", "centroid_y",
                         "mean_grey", "mean_sat", "is_coin", "cell_n",
                         "bbox"])
        for bl in blobs:
            writer.writerow([bl["id"], bl["area"], "%.2f" % bl["cx"],
                             "%.2f" % bl["cy"], "%.2f" % bl["mean_grey"],
                             "%.2f" % bl["mean_sat"],
                             int(bool(bl.get("is_coin"))),
                             bl.get("cell", ""), bl["bbox"]])
    print("OUTPUT wrote %s and %s" % (geo_path.name, blobs_path.name))
    print("SUMMARY blobs=%d emoji_fragments=%d coin=%s best_family=%s "
          "sign=%+d covered_cells=%d filled_cells=%d attempts=%d hits=0 "
          "elapsed=%.2fs"
          % (len(blobs), len(emoji_blobs), coin_ok, best["family"],
             best["sign"], blob_stats["covered_cells"], len(filled),
             attempts, elapsed()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
