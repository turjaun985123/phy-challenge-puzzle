#!/usr/bin/env python3
"""Seat 031 -- PNG residual channel: geometry-unmatched cells (CI only).

Seat 016 proved sqrt phyllotaxis, sign -1, covering 240/256 cells at its
area>=20 threshold. This seat refits that one proven family, takes the
residual cells below the same threshold (expected ~16; the count is
printed, never asserted), and tests whether they carry a channel:

  * positions / grey ranks / areas / tones / codepoint low bytes of the
    residual cells, as byte sequences in several orders, as scalars;
  * exact LSB-plane forms: 256-bit per-cell bit planes in draw order
    (incl. the unmatched-indicator plane), pixel LSB paths, cell-center
    LSBs, bit plane 1 controls;
  * rank scalars: subset rank of the residual set, permutation ranks
    (mod n) of the grey-rank and area-rank orders;
  * a falsifiable structure test (arm bias, adjacency, area-rank,
    sel9 overlap) against exact binomial/hypergeometric tails and
    seeded Monte Carlo random-subset controls.

Every unique scalar is checked both as k (x(k*G) mod n == r, z-free)
and as d (compressed d*G == target pubkey) with one Jacobian multiply.
A hit prints HIT + count only -- never the scalar, never its label.
Pure stdlib, deterministic, exit 0 on a clean negative.
"""

import csv
import hashlib
import json
import math
import random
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
CSV_PATH = ROOT / "experiments" / "002-emoji-transcription" / "transcription.csv"
GA = 2.0 * math.pi / ((1.0 + math.sqrt(5.0)) / 2.0) ** 2  # golden angle
STRIDE = 2  # mask/pixel stats sampled every 2nd pixel both axes (as 016)
AREA_MIN = 20  # seat 016 covered/filled threshold, sampled px
SEL9_0BASED = (10, 40, 42, 90, 136, 160, 170, 176, 216)  # s bytes - 1
TONE_ORD = {"light": 1, "medium-light": 2, "medium": 3,
            "medium-dark": 4, "dark": 5}


def elapsed():
    return time.time() - T0


# ---------------------------------------------------------------- PNG decode
# Copied from seat 016 (proven in CI): chunk walk + CRC, zlib inflate,
# unfilter with SWAR bytewise addition for Sub/Up.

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
    """Foreground mask at STRIDE sampling; same rule as seat 016.

    Row construction uses translate tables + big-int OR/AND over 0/1
    bytes instead of a per-pixel loop (identical result, faster).
    """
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
    lsb_ones = 0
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
        lum = (2126 * r + 7152 * g + 722 * b) // 10000
        lsb_ones += lum & 1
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
    print("LSB fg_lum_ones=%d of %d frac=%.4f"
          % (lsb_ones, len(fg), lsb_ones / len(fg) if fg else float("nan")))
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


PARAM_STEPS = {  # theta0, scale, cx, cy, p1 : (initial step, min step)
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


def assign_cells(rows, fg, mw, centers, coin_ok, cx0, cy0, coin_r):
    """Assign sampled fg pixels to nearest predicted center (016 rules:
    coin disc excluded, >100 px from every center unassigned)."""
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
              "hist": [0] * 32, "lsb_ones": 0} for n in range(256)]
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
        cell["hist"][min(31, lum // 8)] += 1
        cell["lsb_ones"] += lum & 1
    return cells, coin_pixels, unassigned


def derive_cells(cells, centers, cfg, transcription):
    for cell in cells:
        n = cell["n"]
        cell["pred_x"], cell["pred_y"] = centers[n]
        if cell["area"]:
            cell["cx"] = cell["sumx"] / cell["area"]
            cell["cy"] = cell["sumy"] / cell["area"]
            cell["mean_grey"] = cell["sumlum"] / cell["area"]
            cell["median_grey"] = hist_quantile(cell["hist"], 0.5)
            cell["p25_grey"] = hist_quantile(cell["hist"], 0.25)
            cell["residual"] = math.hypot(cell["cx"] - cell["pred_x"],
                                          cell["cy"] - cell["pred_y"])
        else:
            cell["cx"], cell["cy"] = cell["pred_x"], cell["pred_y"]
            cell["mean_grey"] = 0.0  # ranking convention, flagged by area
            cell["median_grey"] = float("nan")
            cell["p25_grey"] = float("nan")
            cell["residual"] = float("nan")
        cell["radius"] = math.hypot(cell["cx"] - cfg["cx"],
                                    cell["cy"] - cfg["cy"])
        rec = transcription[n]
        cell["tone"] = TONE_ORD.get(rec["skin_tone"].split("+")[0].strip(), 0)
        cps = [int(tok, 16) for tok in rec["codepoints_hex"].split()]
        cell["cps"] = cps
        cell["first_cp_low"] = cps[0] & 255 if cps else 0
        cell["cp_count"] = len(cps)
        cell["utf8_len"] = sum(len(chr(cp).encode("utf-8")) for cp in cps)
    for key, rank_key in (("mean_grey", "grey_rank"), ("area", "area_rank")):
        order = sorted(range(256), key=lambda n: (cells[n][key], n))
        for rank, n in enumerate(order):
            cells[n][rank_key] = rank
    return cells


def byte_of(value):
    if value != value:  # NaN
        return 0
    return int(round(value)) & 255


# ------------------------------------------------------------- candidates

class Candidates:
    def __init__(self, s_bytes):
        self.s_bytes = s_bytes
        self.seen = {}
        self.generated = 0
        self.invalid = 0
        self.family = {}  # name -> [generated, unique]

    def add_scalar(self, scalar, family):
        self.generated += 1
        stats = self.family.setdefault(family, [0, 0])
        stats[0] += 1
        if not (1 <= scalar < oracle.N):
            self.invalid += 1
            return
        if scalar not in self.seen:
            self.seen[scalar] = family
            stats[1] += 1

    def add_bytes(self, seq, family):
        """Exact byte-sequence forms: BE/LE, tiled to 32, right-padded,
        complement, nibble-swap, xor with the 9 significant s bytes."""
        if not seq:
            return
        tile = (seq * (32 // len(seq) + 1))[:32]
        rightpad = seq[:32].ljust(32, b"\x00")
        comp = bytes(255 - b for b in seq)
        nib = bytes(((b & 15) << 4) | (b >> 4) for b in seq)
        xors = bytes(b ^ self.s_bytes[i % len(self.s_bytes)]
                     for i, b in enumerate(seq))
        for form in (seq, tile, rightpad, comp, nib, xors):
            self.add_scalar(int.from_bytes(form, "big"), family)
            self.add_scalar(int.from_bytes(form, "little"), family)

    def add_bits(self, bits, family):
        """Pack a bit sequence MSB-first and LSB-first per byte; the
        byte forms above then cover inversion / reversal / tiling."""
        for lsb_first in (False, True):
            out = bytearray()
            for i in range(0, len(bits), 8):
                chunk = bits[i:i + 8]
                byte = 0
                for j, bit in enumerate(chunk):
                    if lsb_first:
                        byte |= (bit & 1) << j
                    else:
                        byte |= (bit & 1) << (7 - j)
                out.append(byte)
            self.add_bytes(bytes(out), family)


def permutation_rank_mod_n(order):
    """Lehmer-code rank of a permutation of 0..255, reduced mod n."""
    available = list(range(256))
    rank = 0
    for i, value in enumerate(order):
        idx = available.index(value)
        available.pop(idx)
        rank = (rank * (256 - i) + idx) % oracle.N
    return rank


def subset_rank(subset):
    """Lexicographic rank of a subset of 0..255 among same-size subsets."""
    m = len(subset)
    rank = 0
    prev = -1
    for i, n in enumerate(subset):
        for v in range(prev + 1, n):
            rank += math.comb(255 - v, m - i - 1)
        prev = n
    return rank


# ---------------------------------------------------------- structure test

def binom_two_sided(k, m):
    probs = [math.comb(m, i) / (2.0 ** m) for i in range(m + 1)]
    pk = probs[k]
    return sum(p for p in probs if p <= pk * (1.0 + 1e-12))


def hypergeom_tail(k, m, big_k=9, pop=256):
    """P(X >= k), X = overlap of an m-subset with a fixed big_k set."""
    denom = math.comb(pop, m)
    total = 0.0
    for i in range(k, min(big_k, m) + 1):
        if m - i <= pop - big_k:
            total += math.comb(big_k, i) * math.comb(pop - big_k, m - i) / denom
    return total


def subset_stats(subset, cells):
    s = set(subset)
    m = len(subset)
    return {
        "mean_n": sum(subset) / m if m else float("nan"),
        "adjacent_pairs": sum(1 for n in subset if n + 1 in s),
        "step2_pairs": sum(1 for n in subset if n + 2 in s),
        "mean_area_rank": (sum(cells[n]["area_rank"] for n in subset) / m
                           if m else float("nan")),
        "mean_tone": (sum(cells[n]["tone"] for n in subset) / m
                      if m else float("nan")),
        "sel9_overlap": sum(1 for n in subset if n in SEL9_0BASED),
    }


def mc_controls(unmatched, cells, pool, trials, seed, label):
    """Seeded random-subset controls; two-sided empirical p per stat."""
    m = len(unmatched)
    obs = subset_stats(unmatched, cells)
    rng = random.Random(seed)
    samples = {key: [] for key in obs}
    for _ in range(trials):
        draw = rng.sample(pool, m)
        stats = subset_stats(draw, cells)
        for key in obs:
            samples[key].append(stats[key])
    pvals = {}
    for key in sorted(obs):
        vals = samples[key]
        mean_v = sum(vals) / len(vals)
        dev = abs(obs[key] - mean_v)
        extreme = sum(1 for v in vals if abs(v - mean_v) >= dev - 1e-12)
        pvals[key] = (extreme + 1) / (trials + 1)
        print("STRUCTURE %s stat=%s obs=%.3f control_mean=%.3f p_two=%.4f "
              "trials=%d" % (label, key, obs[key], mean_v, pvals[key], trials))
    return pvals


# --------------------------------------------------------------------- main

def main():
    _header, r_value, s_value = oracle.decode_signature()
    s_bytes = s_value.to_bytes((s_value.bit_length() + 7) // 8, "big")
    print("SIG r_bits=%d s_significant_bytes=%d"
          % (r_value.bit_length(), len(s_bytes)))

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
    print("MODEL final sign=%+d scale=%.4f theta0_deg=%.3f "
          "center=(%.1f,%.1f) p1=%.4f coin_pixels=%d unassigned=%d "
          "elapsed=%.2fs"
          % (cfg["sign"], cfg["scale"], math.degrees(cfg["theta0"]) % 360.0,
             cfg["cx"], cfg["cy"], cfg["p1"], coin_px, unassigned, elapsed()))

    with open(CSV_PATH, newline="", encoding="utf-8") as fh:
        transcription = list(csv.DictReader(fh))
    transcription.sort(key=lambda rec: int(rec["index"]))
    assert len(transcription) == 256, "transcription row count"
    cells = derive_cells(cells, centers, cfg, transcription)

    unmatched = [n for n in range(256) if cells[n]["area"] < AREA_MIN]
    residual_far = [n for n in range(256)
                    if cells[n]["residual"] == cells[n]["residual"]
                    and cells[n]["residual"] > 60.0]
    print("RESIDUAL unmatched_area<%d count=%d positions=%s"
          % (AREA_MIN, len(unmatched), unmatched))
    print("RESIDUAL residual>60px count=%d positions=%s"
          % (len(residual_far), residual_far))
    print("RESIDUAL unmatched arm_A=%d arm_B=%d empty_area0=%d"
          % (sum(1 for n in unmatched if n % 2 == 0),
             sum(1 for n in unmatched if n % 2 == 1),
             sum(1 for n in unmatched if cells[n]["area"] == 0)))
    for n in unmatched:
        c = cells[n]
        rec = transcription[n]
        print("CELL n=%d index=%d arm=%s pred=(%.1f,%.1f) area=%d "
              "mean_grey=%.2f median_grey=%.2f grey_rank=%d area_rank=%d "
              "residual=%.1f tone=%s name=%s"
              % (n, n + 1, "A" if n % 2 == 0 else "B",
                 c["pred_x"], c["pred_y"], c["area"], c["mean_grey"],
                 c["median_grey"], c["grey_rank"], c["area_rank"],
                 c["residual"], rec["skin_tone"], rec["name"]))

    cand = Candidates(s_bytes)

    # ---- Family 1: residual-cell byte sequences in several orders.
    if unmatched:
        gap_next = {}
        gap_prev = {}
        for i, n in enumerate(unmatched):
            nxt = unmatched[(i + 1) % len(unmatched)]
            prv = unmatched[i - 1]
            gap_next[n] = (nxt - n) % 256
            gap_prev[n] = (n - prv) % 256
        orders = {
            "asc": list(unmatched),
            "desc": list(reversed(unmatched)),
            "armA_then_B": ([n for n in unmatched if n % 2 == 0]
                            + [n for n in unmatched if n % 2 == 1]),
            "armB_then_A": ([n for n in unmatched if n % 2 == 1]
                            + [n for n in unmatched if n % 2 == 0]),
            "grey_rank_asc": sorted(unmatched,
                                    key=lambda n: cells[n]["grey_rank"]),
            "area_asc": sorted(unmatched, key=lambda n: cells[n]["area"]),
            "area_desc": sorted(unmatched,
                                key=lambda n: -cells[n]["area"]),
            "residual_desc": sorted(
                unmatched,
                key=lambda n: -(cells[n]["residual"]
                                if cells[n]["residual"]
                                == cells[n]["residual"] else -1.0)),
        }
        sources = {
            "pos_n": lambda n: n & 255,
            "pos_index": lambda n: (n + 1) & 255,
            "grey_rank": lambda n: cells[n]["grey_rank"] & 255,
            "area_rank": lambda n: cells[n]["area_rank"] & 255,
            "mean_grey": lambda n: byte_of(cells[n]["mean_grey"]),
            "median_grey": lambda n: byte_of(cells[n]["median_grey"]),
            "p25_grey": lambda n: byte_of(cells[n]["p25_grey"]),
            "area_mod": lambda n: cells[n]["area"] & 255,
            "tone_ord": lambda n: cells[n]["tone"] & 255,
            "first_cp_low": lambda n: cells[n]["first_cp_low"],
            "cp_count": lambda n: cells[n]["cp_count"] & 255,
            "utf8_len": lambda n: cells[n]["utf8_len"] & 255,
            "gap_next": lambda n: gap_next[n],
            "gap_prev": lambda n: gap_prev[n],
            "residual_mod": lambda n: byte_of(cells[n]["residual"]),
            "radius_mod": lambda n: byte_of(cells[n]["radius"]),
            "pred_x_div8": lambda n: int(cells[n]["pred_x"] // 8) & 255,
            "pred_y_div8": lambda n: int(cells[n]["pred_y"] // 8) & 255,
            "arm_letter": lambda n: 65 if n % 2 == 0 else 66,
        }
        for order_name in sorted(orders):
            order = orders[order_name]
            for source_name in sorted(sources):
                seq = bytes(sources[source_name](n) for n in order)
                cand.add_bytes(seq, "residual_seq")
        # Concatenated codepoint streams of the residual glyphs.
        for order_name in ("asc", "desc", "armA_then_B"):
            order = orders[order_name]
            low = bytes(cp & 255 for n in order for cp in cells[n]["cps"])
            utf8 = b"".join(chr(cp).encode("utf-8")
                            for n in order for cp in cells[n]["cps"])
            for stream in (low, utf8):
                cand.add_bytes(stream[:32], "residual_concat")
                cand.add_bytes(stream[-32:], "residual_concat")
                cand.add_scalar(int.from_bytes(stream, "big") % oracle.N,
                                "residual_concat")
                cand.add_scalar(int.from_bytes(stream, "little") % oracle.N,
                                "residual_concat")
        # Rank scalars of the residual set itself.
        rank = subset_rank(unmatched)
        cand.add_scalar(rank % oracle.N, "subset_rank")
        rank_len = max(16, (rank.bit_length() + 7) // 8)
        cand.add_bytes(rank.to_bytes(rank_len, "big"), "subset_rank")
        cand.add_bytes(rank.to_bytes(rank_len, "little"), "subset_rank")

    # ---- Family 2: 256-bit per-cell bit planes in draw orders.
    all_orders = {
        "asc": list(range(256)),
        "desc": list(range(255, -1, -1)),
        "armA_then_B": list(range(0, 256, 2)) + list(range(1, 256, 2)),
        "armB_then_A": list(range(1, 256, 2)) + list(range(0, 256, 2)),
    }
    unmatched_set = set(unmatched)
    bit_sources = {
        "unmatched_indicator": lambda n: 1 if n in unmatched_set else 0,
        "mean_grey_lsb": lambda n: byte_of(cells[n]["mean_grey"]) & 1,
        "median_grey_lsb": lambda n: byte_of(cells[n]["median_grey"]) & 1,
        "p25_grey_lsb": lambda n: byte_of(cells[n]["p25_grey"]) & 1,
        "area_lsb": lambda n: cells[n]["area"] & 1,
        "grey_rank_lsb": lambda n: cells[n]["grey_rank"] & 1,
        "area_rank_lsb": lambda n: cells[n]["area_rank"] & 1,
        "lsb_majority": lambda n: 1 if cells[n]["lsb_ones"] * 2
        > cells[n]["area"] else 0,
        "lsb_parity": lambda n: cells[n]["lsb_ones"] & 1,
        "residual_lsb": lambda n: byte_of(cells[n]["residual"]) & 1,
        "centroid_x_lsb": lambda n: byte_of(cells[n]["cx"]) & 1,
        "centroid_y_lsb": lambda n: byte_of(cells[n]["cy"]) & 1,
        "tone_lsb": lambda n: cells[n]["tone"] & 1,
        "arm_bit": lambda n: n & 1,
        "mean_grey_bit1": lambda n: (byte_of(cells[n]["mean_grey"]) >> 1) & 1,
        "median_grey_bit1": lambda n: (byte_of(cells[n]["median_grey"])
                                       >> 1) & 1,
        "area_bit1": lambda n: (cells[n]["area"] >> 1) & 1,
    }
    for order_name in sorted(all_orders):
        order = all_orders[order_name]
        for source_name in sorted(bit_sources):
            bits = [bit_sources[source_name](n) for n in order]
            cand.add_bits(bits, "cell_bitplane")

    # Permutation-rank scalars of the grey / area orders.
    grey_order = sorted(range(256), key=lambda n: cells[n]["grey_rank"])
    area_order = sorted(range(256), key=lambda n: cells[n]["area_rank"])
    cand.add_scalar(permutation_rank_mod_n(grey_order), "perm_rank")
    cand.add_scalar(permutation_rank_mod_n(list(reversed(grey_order))),
                    "perm_rank")
    cand.add_scalar(permutation_rank_mod_n(area_order), "perm_rank")
    cand.add_scalar(permutation_rank_mod_n(list(reversed(area_order))),
                    "perm_rank")

    # ---- Family 3: pixel LSB-plane exact paths.
    def pixel(x, y):
        x = min(max(int(x), 0), width - 1)
        y = min(max(int(y), 0), height - 1)
        row = rows[y]
        i = 4 * x
        return row[i], row[i + 1], row[i + 2], row[i + 3]

    def lum_of(px):
        return (2126 * px[0] + 7152 * px[1] + 722 * px[2]) // 10000

    paths = {
        "raster_first256": [(i, 0) for i in range(256)],
        "raster_last256": [(width - 256 + i, height - 1)
                           for i in range(256)],
        "center_row": [(width // 2 - 128 + i, height // 2)
                       for i in range(256)],
        "center_col": [(width // 2, height // 2 - 128 + i)
                       for i in range(256)],
        "main_diag": [(8 * i, 8 * i) for i in range(256)],
        "anti_diag": [(width - 1 - 8 * i, 8 * i) for i in range(256)],
        "cell_centers_asc": [(cells[n]["pred_x"], cells[n]["pred_y"])
                             for n in range(256)],
        "cell_centers_desc": [(cells[n]["pred_x"], cells[n]["pred_y"])
                              for n in range(255, -1, -1)],
    }
    if unmatched:
        paths["residual_centers"] = [(cells[n]["pred_x"], cells[n]["pred_y"])
                                     for n in unmatched]
    for path_name in sorted(paths):
        pixels = [pixel(x, y) for (x, y) in paths[path_name]]
        for channel in range(4):
            cand.add_bits([px[channel] & 1 for px in pixels], "pixel_lsb")
        cand.add_bits([lum_of(px) & 1 for px in pixels], "pixel_lsb")
        cand.add_bits([(lum_of(px) >> 1) & 1 for px in pixels], "pixel_lsb")
        if path_name in ("cell_centers_asc", "residual_centers"):
            cand.add_bytes(bytes(lum_of(px) & 255 for px in pixels),
                           "pixel_lsb")

    for family in sorted(cand.family):
        gen, uniq = cand.family[family]
        print("FAMILY %s generated=%d unique_new=%d" % (family, gen, uniq))

    # ---- Check every unique scalar as k and as d (one multiply each).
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

    # ---- Falsifiable structure test with controls.
    structure_flag = False
    if unmatched:
        m = len(unmatched)
        arm_a = sum(1 for n in unmatched if n % 2 == 0)
        p_arm = binom_two_sided(arm_a, m)
        overlap = sum(1 for n in unmatched if n in SEL9_0BASED)
        p_sel9 = hypergeom_tail(overlap, m)
        print("STRUCTURE arm_A=%d of %d binom_p_two=%.4f" % (arm_a, m, p_arm))
        print("STRUCTURE sel9_overlap=%d expected=%.3f hypergeom_p_ge=%.4f"
              % (overlap, 9.0 * m / 256.0, p_sel9))
        pvals = mc_controls(unmatched, cells, list(range(256)), 20000,
                            31031, "random256")
        if max(unmatched) < 128 and m <= 128:
            mc_controls(unmatched, cells, list(range(128)), 20000,
                        31032, "random_inner128")
        else:
            print("STRUCTURE random_inner128 skipped: residual set not "
                  "confined to inner 128 cells")
        # Pre-registered flag rule: any primary p < 0.01. mean_n is
        # excluded -- radial concentration is a geometry artifact
        # (inner glyphs crowd the coin), not channel evidence.
        primary = [p_arm, p_sel9, pvals["adjacent_pairs"],
                   pvals["mean_area_rank"]]
        structure_flag = any(p < 0.01 for p in primary)
        print("STRUCTURE primary_p arm=%.4f sel9=%.4f adjacent=%.4f "
              "area_rank=%.4f flag_threshold=0.01"
              % (p_arm, p_sel9, pvals["adjacent_pairs"],
                 pvals["mean_area_rank"]))
    lsb_ones = sum(byte_of(cells[n]["mean_grey"]) & 1 for n in range(256))
    print("STRUCTURE cell_mean_grey_lsb_ones=%d of 256 binom_p_two=%.4f"
          % (lsb_ones, binom_two_sided(lsb_ones, 256)))
    print("STRUCTURE_FLAG=%s" % structure_flag)
    print("SUMMARY unmatched=%d attempts=%d unique=%d hits=%d "
          "structure_flag=%s elapsed=%.2fs"
          % (len(unmatched), cand.generated, len(cand.seen), hits,
             structure_flag, elapsed()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
