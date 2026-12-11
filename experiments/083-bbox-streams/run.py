#!/usr/bin/env python3
"""Seat 083 -- bbox-corner residuals and bbox-dimension streams.

Batch 09 seat 083 (ranked third in seat 080 FINDINGS). Stdlib PNG
decode of assets/puzzle.png by the seat 016/063 route (chunk walk +
CRC, zlib inflate, SWAR unfilter for Sub/Up, per-byte Average/Paeth),
sampled at stride 2 exactly as seats 016/063/078, retaining only
sampled rows after unfiltering. The proven phyllotaxis sqrt-spiral
family is refit (sign +1 kept as a stage-1 control; seat 016 proved
sign -1), foreground pixels are assigned to the nearest predicted
centre (coin disc excluded, >100 px unassigned, as 016/063),
parameters are refit to per-cell centroids (as 016/063), and cells
are reassigned once. Assignment additionally tracks each cell's
sampled-pixel bounding box (min/max x/y).

The new channel, explicitly not covered by seat 063 (centroid
residuals, dead) and used by seat 024 only as glyph-identification
descriptors: per-cell bbox corner residuals against the formula
spiral position -- tl_dx = minx - pred_x, tl_dy = miny - pred_y,
br_dx = maxx - pred_x, br_dy = maxy - pred_y -- plus bbox width,
height and aspect = width/height, quantized to bytes at
PRE-REGISTERED scales (see FINDINGS.md, fixed before CI):
corner offset byte = clamp(round(128 + d*k), 0, 255) for k in
{1, 2} per pixel and corner wrap byte = round(d) mod 256;
width/height bytes = clamp(round(scale * extent), 0, 255) for
scale in {1, 2}; aspect bytes = clamp(round(128 * aspect), 0, 255)
and clamp(round(128 + 64 * log2(aspect)), 0, 255). Round-half-even
throughout. Width = maxx - minx + STRIDE, height likewise (extent
covering the sampled pixels). Cells below the seat 016 area
threshold (area < 20 sampled px) have no measured bbox: corner
residuals 0, width = height = 0, aspect = 1 by stated convention,
excluded from the census; the count is printed, never asserted.

Streams are read in six orders (draw, draw reversed, arm A, arm A
reversed, arm B, arm B reversed); every contiguous 32-byte window
is checked big- and little-endian, plus exact forms per order
(whole sequence mod n, first 32 bytes, last 32 bytes; each BE/LE --
the whole-sequence form is the exact 256-byte draw / 128-byte arm
form for single-quantity streams). Two interleaved streams are
added: (width, height) at scale 1 in all six orders, and the
four-corner quad (tl_dx, tl_dy, br_dx, br_dy) at offset k=1 in the
three forward orders (windows) plus all six orders (exact forms).

A distribution census (per-quantity distribution, arm means,
correlations with n/radius/area/centroid residual, quantized-byte
entropy/saturation, sel9 table, lag-1 and arm-difference statistics
against seeded permutation controls) tests structured vs
noise-like bbox quantities under a pre-registered flag rule.

Every unique candidate is checked once with oracle.mul_jac as both
k (x mod n == r, z-free) and d (compressed point == target pubkey).
A hit prints HIT + family only, never the scalar, never a WIF.
Pure stdlib, deterministic, exit 0 on a clean negative. No local
execution was performed (CI-only law); generated counts are exact
by construction, unique/muls/hits are printed by CI.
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
sys.path.insert(0, str((ROOT / "tools").resolve()))
import oracle  # noqa: E402

PNG_PATH = ROOT / "assets" / "puzzle.png"
CSV_PATH = ROOT / "experiments" / "002-emoji-transcription" / "transcription.csv"
GA = 2.0 * math.pi / ((1.0 + math.sqrt(5.0)) / 2.0) ** 2  # golden angle
STRIDE = 2  # sampled every 2nd pixel both axes, as seats 016/031
AREA_MIN = 20  # seat 016 covered/filled threshold, sampled px
SCALES = (1.0, 2.0)  # pre-registered corner offset: LSB = 1, 0.5 px
DIM_SCALES = (1.0, 2.0)  # pre-registered width/height byte scales
SEL = [11, 41, 43, 91, 137, 161, 171, 177, 217]  # sorted s bytes, 1-based
H_BODY = bytes.fromhex(
    "1dffd7ff0d400f0afcc3fdcefc0d400"
    "f0da10f3a390f77ff0d400f68fe0d080f")
PERM_TRIALS = 2000
PERM_SEED = 83083


def elapsed():
    return time.time() - T0


# ---------------------------------------------------------------- anchors

def anchors():
    header, r_value, s_value = oracle.decode_signature()
    assert header == 39
    s_bytes = list(s_value.to_bytes(9, "big"))
    assert all(b % 2 == 1 for b in s_bytes), "s bytes all odd"
    assert len(set(s_bytes)) == 9
    assert sorted(s_bytes) == SEL
    rows = []
    with open(CSV_PATH, newline="", encoding="utf-8") as fh:
        for rec in csv.DictReader(fh):
            cps = [int(tok, 16) for tok in rec["codepoints_hex"].split()]
            rows.append((int(rec["index"]), rec["arm"].strip(), cps))
    rows.sort(key=lambda row: row[0])
    assert len(rows) == 256
    assert [row[0] for row in rows] == list(range(1, 257))
    assert sum(1 for row in rows if row[1] == "A") == 128
    assert sum(1 for row in rows if row[1] == "B") == 128
    by_pos = dict((row[0], row) for row in rows)
    assert all(by_pos[p][1] == "A" for p in SEL), "sel9 all arm A"
    low = bytes(cp & 255 for p in SEL for cp in by_pos[p][2])
    assert low == H_BODY, "sel9 low bytes == H body"
    x = int.from_bytes(H_BODY, "big")
    assert x < oracle.P
    y2 = (pow(x, 3, oracle.P) + 7) % oracle.P
    y = pow(y2, (oracle.P + 1) // 4, oracle.P)
    assert (y * y) % oracle.P == y2, "H on curve"
    assert oracle.compress(oracle.mul_jac(1)) == bytes.fromhex(
        "0279be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798")
    with open(ROOT / "ANALYSIS.md", encoding="utf-8") as fh:
        analysis = fh.read()
    for needle in ("sqrt spiral sign=-1 covers 240/256",
                   "spearman(n, radius)=0.9978",
                   "centroid residuals (063: 15,921 unique,",
                   "Batch 08 results"):
        assert needle in analysis, needle
    print("anchor_ok=True sel=%s" % ",".join(str(p) for p in SEL))
    return r_value


# ---------------------------------------------------------------- PNG decode
# Seat 016 route, copied in substance: chunk walk + CRC, zlib inflate,
# unfilter with SWAR bytewise addition for Sub/Up. Difference: only
# rows with y % STRIDE == 0 are retained (downsample after unfilter;
# unfilter itself must see every row because filters chain).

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


def decode_png_sampled(path):
    """Decode PNG; return {y: RGBA row} for y % STRIDE == 0 only."""
    data = path.read_bytes()
    assert data[:8] == b"\x89PNG\r\n\x1a\n", "bad PNG signature"
    digest = hashlib.sha256(data).hexdigest()
    print("PNG file bytes=%d sha256=%s" % (len(data), digest))
    with open(ROOT / "data" / "puzzle.json", encoding="utf-8") as fh:
        meta = json.load(fh)
    assert digest == meta["image"]["sha256"], "PNG sha256 vs puzzle.json"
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
    assert width == 2048 and height == 2048, "PUZZLE.md dimensions"
    assert comp == 0 and filt == 0, "bad compression/filter method"
    assert bit_depth in (8, 16), "unsupported bit depth"
    assert color_type in (0, 2, 3, 4, 6), "unsupported color type"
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
    sampled = {}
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
            if y % STRIDE != 0:
                continue
            rgba = row_to_rgba(pass_rows[j], pw, color_type, bit_depth,
                               pal_tables)
            if dx == 1 and x0 == 0:
                sampled[y] = rgba
            else:
                full = sampled.get(y)
                if full is None:
                    full = bytearray(4 * width)
                    sampled[y] = full
                for c in range(4):
                    full[4 * x0 + c::4 * dx] = rgba[c::4]
    assert offset == len(raw), "inflated stream length mismatch"
    assert len(sampled) == (height + STRIDE - 1) // STRIDE
    print("PNG inflated_bytes=%d filter_counts=%s sampled_rows=%d "
          "decode_elapsed=%.2fs"
          % (len(raw), dict(sorted(total_filters.items())),
             len(sampled), elapsed()))
    return sampled, width, height


# ------------------------------------------------------------- mask and coin

def build_mask(sampled, width, height):
    """Foreground mask at STRIDE sampling; same rule as seat 016."""
    sample = Counter()
    for y in range(0, height, 4):
        row = sampled[y]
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
            row = sampled[sy * STRIDE]
            mask += row[3::4 * STRIDE].translate(alpha_table)[:mw]
    else:
        bg = top[0][0]
        print("PIXEL foreground rule: alpha>=128 and max channel diff "
              "from bg %s > 24" % (bg,))
        tables = [bytes(1 if abs(v - bg[c]) > 24 else 0 for v in range(256))
                  for c in range(3)]
        for sy in range(mh):
            row = sampled[sy * STRIDE]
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


def coin_and_rmax(sampled, fg, mw, width, height):
    """Coin = saturated (gold) foreground; glyphs are grey (016/031)."""
    sat_count = 0
    sumx = sumy = 0
    for idx in fg:
        x = (idx % mw) * STRIDE
        y = (idx // mw) * STRIDE
        row = sampled[y]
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
# Only the proven family: phyllo_sqrt (seat 016). Sign +1 is a stage-1
# control; the winner is chosen by density score, never asserted.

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
        half = 3  # box half-width in stride-4 units (~28 px box)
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


PARAM_STEPS = {  # theta0, scale, cx, cy, p1: (initial step, min step)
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


# ------------------------------------------------------------ per-cell stats

def assign_cells(fg, mw, centers, coin_ok, cx0, cy0, coin_r):
    """Assign sampled fg pixels to nearest predicted centre (016 rules:
    coin disc excluded, >100 px from every centre unassigned).

    Exactness of the 3x3 bucket search: buckets are 128 px, so any
    centre within 100 px of a pixel lies in the same or an adjacent
    bucket; a centre two buckets away is >128 px away in one axis
    and would be unassigned anyway.
    """
    cell_px = 128
    grid = {}
    for n in range(256):
        key = (int(centers[n][0] // cell_px), int(centers[n][1] // cell_px))
        grid.setdefault(key, []).append(n)
    grid_get = grid.get
    cells = [{"n": n, "area": 0, "sumx": 0, "sumy": 0,
              "minx": None, "maxx": None, "miny": None, "maxy": None}
             for n in range(256)]
    coin_pixels = unassigned = 0
    coin_r2 = coin_r * coin_r
    for idx in fg:
        x = (idx % mw) * STRIDE
        y = (idx // mw) * STRIDE
        if coin_ok and (x - cx0) ** 2 + (y - cy0) ** 2 < coin_r2:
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
        if cell["minx"] is None or x < cell["minx"]:
            cell["minx"] = x
        if cell["maxx"] is None or x > cell["maxx"]:
            cell["maxx"] = x
        if cell["miny"] is None or y < cell["miny"]:
            cell["miny"] = y
        if cell["maxy"] is None or y > cell["maxy"]:
            cell["maxy"] = y
    return cells, coin_pixels, unassigned


def derive_bbox(cells, centers, cfg):
    """Measured bbox quantities per cell vs formula spiral position.

    Corner residuals tl_dx/tl_dy/br_dx/br_dy are bbox corner minus
    predicted centre; width = maxx - minx + STRIDE (extent covering
    the sampled pixels), height likewise, aspect = width/height.
    Centroid residual cent_dx/cent_dy is carried for census
    correlation only (seat 063's channel, dead). Cells with
    area < AREA_MIN: residuals 0.0, width = height = 0.0,
    aspect = 1.0 by convention, filled=False.
    """
    out = []
    for cell in cells:
        n = cell["n"]
        pred_x, pred_y = centers[n]
        filled = cell["area"] >= AREA_MIN
        if filled:
            cent_dx = cell["sumx"] / cell["area"] - pred_x
            cent_dy = cell["sumy"] / cell["area"] - pred_y
            tl_dx = cell["minx"] - pred_x
            tl_dy = cell["miny"] - pred_y
            br_dx = cell["maxx"] - pred_x
            br_dy = cell["maxy"] - pred_y
            width = float(cell["maxx"] - cell["minx"] + STRIDE)
            height = float(cell["maxy"] - cell["miny"] + STRIDE)
            aspect = width / height
        else:
            cent_dx = cent_dy = 0.0
            tl_dx = tl_dy = br_dx = br_dy = 0.0
            width = height = 0.0
            aspect = 1.0
        out.append({
            "n": n, "area": cell["area"], "filled": filled,
            "pred_x": pred_x, "pred_y": pred_y,
            "pred_r": math.hypot(pred_x - cfg["cx"],
                                 pred_y - cfg["cy"]),
            "cent_dx": cent_dx, "cent_dy": cent_dy,
            "tl_dx": tl_dx, "tl_dy": tl_dy,
            "br_dx": br_dx, "br_dy": br_dy,
            "width": width, "height": height, "aspect": aspect,
        })
    return out


# ---------------------------------------------------------------- statistics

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


def sd(vals):
    if len(vals) < 2:
        return float("nan")
    m = mean(vals)
    return math.sqrt(sum((v - m) ** 2 for v in vals) / (len(vals) - 1))


def pearson(xs, ys):
    if len(xs) < 3:
        return float("nan")
    mx, my = mean(xs), mean(ys)
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den = math.sqrt(sum((x - mx) ** 2 for x in xs)
                    * sum((y - my) ** 2 for y in ys))
    return num / den if den > 0 else float("nan")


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


def spearman(xs, ys):
    if len(xs) < 3:
        return float("nan")
    return pearson(ranks(xs), ranks(ys))


def lag1(vals, pairs):
    """Pearson correlation over adjacent (i, j) index pairs."""
    xs = [vals[i] for (i, _j) in pairs]
    ys = [vals[j] for (_i, j) in pairs]
    return pearson(xs, ys)


def byte_entropy(byte_vals):
    counts = Counter(byte_vals)
    total = len(byte_vals)
    ent = 0.0
    for c in counts.values():
        p = c / total
        ent -= p * math.log(p, 2)
    return ent, len(counts), max(counts.values()) if counts else 0


def quantize_offset(d, k):
    v = int(round(128.0 + d * k))
    if v < 0:
        return 0, True
    if v > 255:
        return 255, True
    return v, False


def quantize_wrap(d, k):
    return int(round(d * k)) & 255


def quantize_dim(extent, scale):
    v = int(round(scale * extent))
    if v < 0:
        return 0, True
    if v > 255:
        return 255, True
    return v, False


def quantize_aspect128(aspect):
    v = int(round(128.0 * aspect))
    if v < 0:
        return 0, True
    if v > 255:
        return 255, True
    return v, False


def quantize_aspect_log(aspect):
    v = int(round(128.0 + 64.0 * math.log(aspect, 2)))
    if v < 0:
        return 0, True
    if v > 255:
        return 255, True
    return v, False


QUANTITIES = ("tl_dx", "tl_dy", "br_dx", "br_dy",
              "width", "height", "aspect")


def census(records):
    filled = [r for r in records if r["filled"]]
    unfilled = [r["n"] for r in records if not r["filled"]]
    print("CELLS filled_area>=%d=%d/256 unfilled=%d unfilled_n=%s"
          % (AREA_MIN, len(filled), len(unfilled), unfilled))
    print("CELLS unfilled arm_A=%d arm_B=%d sel9_unfilled=%d"
          % (sum(1 for n in unfilled if n % 2 == 0),
             sum(1 for n in unfilled if n % 2 == 1),
             sum(1 for p in SEL if (p - 1) in unfilled)))
    if len(filled) < 32:
        print("CENSUS too few filled cells (%d); census skipped, "
              "structured_flag=False" % len(filled))
        return False
    for key in QUANTITIES:
        vals = [r[key] for r in filled]
        print("CENSUS %s mean=%.2f median=%.2f sd=%.2f p10=%.2f "
              "p90=%.2f min=%.2f max=%.2f"
              % (key, mean(vals), median(vals), sd(vals),
                 percentile(vals, 0.10), percentile(vals, 0.90),
                 min(vals), max(vals)))
    for arm_label, arm_parity in (("A", 0), ("B", 1)):
        arm = [r for r in filled if r["n"] % 2 == arm_parity]
        print("CENSUS arm_%s filled=%d mean_width=%.2f "
              "mean_height=%.2f mean_aspect=%.3f mean_tl_dx=%.2f "
              "mean_br_dx=%.2f"
              % (arm_label, len(arm),
                 mean([r["width"] for r in arm]),
                 mean([r["height"] for r in arm]),
                 mean([r["aspect"] for r in arm]),
                 mean([r["tl_dx"] for r in arm]),
                 mean([r["br_dx"] for r in arm])))
    ns = [float(r["n"]) for r in filled]
    radii = [r["pred_r"] for r in filled]
    areas = [float(r["area"]) for r in filled]
    for key in QUANTITIES:
        vals = [r[key] for r in filled]
        print("CENSUS corr %s pearson_n=%.3f spearman_n=%.3f "
              "pearson_pred_r=%.3f pearson_area=%.3f"
              % (key, pearson(ns, vals), spearman(ns, vals),
                 pearson(radii, vals), pearson(areas, vals)))
    print("CENSUS corr width_height=%.3f tl_dx_cent_dx=%.3f "
          "br_dx_cent_dx=%.3f tl_dy_cent_dy=%.3f "
          "br_dy_cent_dy=%.3f"
          % (pearson([r["width"] for r in filled],
                     [r["height"] for r in filled]),
             pearson([r["tl_dx"] for r in filled],
                     [r["cent_dx"] for r in filled]),
             pearson([r["br_dx"] for r in filled],
                     [r["cent_dx"] for r in filled]),
             pearson([r["tl_dy"] for r in filled],
                     [r["cent_dy"] for r in filled]),
             pearson([r["br_dy"] for r in filled],
                     [r["cent_dy"] for r in filled])))
    for p in SEL:
        r = records[p - 1]
        print("CENSUS sel9 pos=%d n=%d filled=%s area=%d "
              "tl=(%.1f,%.1f) br=(%.1f,%.1f) width=%.0f "
              "height=%.0f aspect=%.3f"
              % (p, r["n"], r["filled"], r["area"],
                 r["tl_dx"], r["tl_dy"], r["br_dx"], r["br_dy"],
                 r["width"], r["height"], r["aspect"]))
    # Quantized-byte census at the pre-registered scales (filled
    # only): entropy / distinct / max frequency / saturation.
    byte_specs = []
    for k in SCALES:
        for key in ("tl_dx", "tl_dy", "br_dx", "br_dy"):
            byte_specs.append(
                ("corner_offset k=%.0f %s" % (k, key),
                 [quantize_offset(r[key], k) for r in filled]))
    for key in ("tl_dx", "tl_dy", "br_dx", "br_dy"):
        byte_specs.append(
            ("corner_wrap k=1 %s" % key,
             [(quantize_wrap(r[key], 1.0), False) for r in filled]))
    for scale in DIM_SCALES:
        for key in ("width", "height"):
            byte_specs.append(
                ("dim scale=%.0f %s" % (scale, key),
                 [quantize_dim(r[key], scale) for r in filled]))
    byte_specs.append(
        ("aspect128",
         [quantize_aspect128(r["aspect"]) for r in filled]))
    byte_specs.append(
        ("aspect_log64",
         [quantize_aspect_log(r["aspect"]) for r in filled]))
    for label, pairs in byte_specs:
        byte_vals = [v for (v, _sat) in pairs]
        saturated = sum(1 for (_v, sat) in pairs if sat)
        ent, distinct, max_freq = byte_entropy(byte_vals)
        print("CENSUS bytes %s entropy_bits=%.3f distinct=%d "
              "max_freq=%d saturated=%d of %d"
              % (label, ent, distinct, max_freq, saturated,
                 len(filled)))
    # Permutation controls: shuffle quantity values among filled
    # positions; adjacency pairs and arm labels stay fixed.
    pos_of_n = dict((r["n"], i) for i, r in enumerate(filled))
    pairs = [(pos_of_n[n], pos_of_n[n + 1]) for n in range(255)
             if n in pos_of_n and (n + 1) in pos_of_n]
    width_vals = [r["width"] for r in filled]
    height_vals = [r["height"] for r in filled]
    aspect_vals = [r["aspect"] for r in filled]
    arm_a_idx = [i for i, r in enumerate(filled) if r["n"] % 2 == 0]
    arm_b_idx = [i for i, r in enumerate(filled) if r["n"] % 2 == 1]

    def arm_diff_mag(pair_vals):
        mw_a = mean([pair_vals[i][0] for i in arm_a_idx])
        mw_b = mean([pair_vals[i][0] for i in arm_b_idx])
        mh_a = mean([pair_vals[i][1] for i in arm_a_idx])
        mh_b = mean([pair_vals[i][1] for i in arm_b_idx])
        return math.hypot(mw_a - mw_b, mh_a - mh_b)

    pair_vals = list(zip(width_vals, height_vals))
    obs = {
        "lag1_width": lag1(width_vals, pairs),
        "lag1_height": lag1(height_vals, pairs),
        "lag1_aspect": lag1(aspect_vals, pairs),
        "arm_diff_mag": arm_diff_mag(pair_vals),
    }
    extreme = dict((key, 0) for key in obs)
    rng = random.Random(PERM_SEED)
    for _trial in range(PERM_TRIALS):
        for stat_key, vals in (("lag1_width", width_vals),
                               ("lag1_height", height_vals),
                               ("lag1_aspect", aspect_vals)):
            shuffled = list(vals)
            rng.shuffle(shuffled)
            if abs(lag1(shuffled, pairs)) >= abs(obs[stat_key]):
                extreme[stat_key] += 1
        shuffled_pairs = list(pair_vals)
        rng.shuffle(shuffled_pairs)
        if arm_diff_mag(shuffled_pairs) >= obs["arm_diff_mag"]:
            extreme["arm_diff_mag"] += 1
    pvals = {}
    for key in sorted(obs):
        pvals[key] = (extreme[key] + 1) / (PERM_TRIALS + 1)
        print("CENSUS perm stat=%s obs=%.4f p_two=%.4f trials=%d "
              "adjacent_pairs=%d"
              % (key, obs[key], pvals[key], PERM_TRIALS, len(pairs)))
    # Pre-registered flag rule: any primary permutation p < 0.01.
    structured = any(p < 0.01 for p in pvals.values())
    print("CENSUS structured_flag=%s rule=any_primary_perm_p<0.01"
          % structured)
    return structured


# ---------------------------------------------------------------- candidates

STATS = {}
SEEN = set()
HITS = 0
MULS = 0
R_REAL = None


def check(family, value):
    global HITS, MULS
    gen, uniq, hits = STATS.get(family, (0, 0, 0))
    gen += 1
    value %= oracle.N
    if value == 0 or value in SEEN:
        STATS[family] = (gen, uniq, hits)
        return
    SEEN.add(value)
    uniq += 1
    MULS += 1
    point = oracle.mul_jac(value)
    is_k = point is not None and (point[0] % oracle.N) == R_REAL
    is_d = point is not None and oracle.compress(point) == oracle.TARGET_PUBKEY
    if is_k or is_d:
        hits += 1
        HITS += 1
        print("HIT family=%s as_k=%s as_d=%s" % (family, is_k, is_d))
    STATS[family] = (gen, uniq, hits)


ORDERS = (
    ("draw", list(range(256))),
    ("draw_rev", list(range(255, -1, -1))),
    ("armA", list(range(0, 256, 2))),
    ("armA_rev", list(range(254, -1, -2))),
    ("armB", list(range(1, 256, 2))),
    ("armB_rev", list(range(255, 0, -2))),
)
FORWARD_ORDERS = (ORDERS[0], ORDERS[2], ORDERS[4])


def stream_windows(family, seq):
    """Every 32-byte window of seq, big- and little-endian."""
    for start in range(len(seq) - 31):
        window = seq[start:start + 32]
        check(family, int.from_bytes(window, "big"))
        check(family, int.from_bytes(window, "little"))


def stream_exact(family, seq):
    """Exact forms of one ordered sequence: whole sequence (mod n
    inside check), first 32 bytes, last 32 bytes; each BE and LE.
    For single-quantity streams the whole form is the exact
    256-byte (draw) or 128-byte (arm) form."""
    for form in (seq, seq[:32], seq[-32:]):
        check(family, int.from_bytes(form, "big"))
        check(family, int.from_bytes(form, "little"))


def run_stream(family, byte_rows, window_orders):
    """byte_rows: 256 tuples of bytes-per-cell in draw order.

    Windows are read in window_orders; exact forms in all six
    ORDERS. Single-quantity stream (1 byte/cell), all six orders:
    windows (225+225+97+97+97+97) x 2 endian = 1676, exact
    6 orders x 3 forms x 2 endian = 36.
    """
    assert len(byte_rows) == 256
    for _order_name, order in window_orders:
        seq = bytes(v for i in order for v in byte_rows[i])
        stream_windows(family, seq)
    for _order_name, order in ORDERS:
        seq = bytes(v for i in order for v in byte_rows[i])
        stream_exact(family + "_exact", seq)


def candidate_families(records):
    # Corner offset: 4 quantities x 2 scales = 8 streams.
    for k in SCALES:
        for key in ("tl_dx", "tl_dy", "br_dx", "br_dy"):
            rows = [(quantize_offset(r[key], k)[0],) for r in records]
            run_stream("corner_offset", rows, ORDERS)
    # Corner wrap k=1: 4 streams.
    for key in ("tl_dx", "tl_dy", "br_dx", "br_dy"):
        rows = [(quantize_wrap(r[key], 1.0),) for r in records]
        run_stream("corner_wrap", rows, ORDERS)
    # Dimensions: width/height x 2 scales = 4 streams.
    for scale in DIM_SCALES:
        for key in ("width", "height"):
            rows = [(quantize_dim(r[key], scale)[0],)
                    for r in records]
            run_stream("dim", rows, ORDERS)
    # Aspect: 2 streams.
    rows = [(quantize_aspect128(r["aspect"])[0],) for r in records]
    run_stream("aspect", rows, ORDERS)
    rows = [(quantize_aspect_log(r["aspect"])[0],) for r in records]
    run_stream("aspect", rows, ORDERS)
    # Interleaved (width, height) at scale 1: 1 stream, 2 B/cell,
    # all six orders. Windows (481+481+225+225+225+225) x 2 = 3724.
    rows = [(quantize_dim(r["width"], 1.0)[0],
             quantize_dim(r["height"], 1.0)[0]) for r in records]
    run_stream("interleave_wh", rows, ORDERS)
    # Corner quad at offset k=1: 1 stream, 4 B/cell, windows in the
    # three forward orders only ((993+481+481) x 2 = 3910), exact
    # forms in all six orders (36).
    rows = [(quantize_offset(r["tl_dx"], 1.0)[0],
             quantize_offset(r["tl_dy"], 1.0)[0],
             quantize_offset(r["br_dx"], 1.0)[0],
             quantize_offset(r["br_dy"], 1.0)[0]) for r in records]
    run_stream("quad_corner", rows, FORWARD_ORDERS)


# --------------------------------------------------------------------- main

def main():
    global R_REAL
    R_REAL = anchors()
    sampled, width, height = decode_png_sampled(PNG_PATH)
    mask, mw, mh, fg = build_mask(sampled, width, height)
    if len(fg) < 1000:
        print("DIAGNOSTIC too few foreground pixels (%d). attempts=0 "
              "unique=0 hits=0" % len(fg))
        return 0
    coin_ok, cx0, cy0, coin_r, rmax = coin_and_rmax(sampled, fg, mw,
                                                    width, height)
    cfg = fit_spiral(mask, mw, mh, cx0, cy0, rmax, width, height)

    # Refit to per-cell centroids (seat 016), then final assignment.
    centers = centers_of(cfg, rmax)
    cells, coin_px, unassigned = assign_cells(fg, mw, centers,
                                              coin_ok, cx0, cy0, coin_r)
    fixed = dict((c["n"], (c["area"], c["sumx"] / c["area"],
                           c["sumy"] / c["area"]))
                 for c in cells if c["area"] >= AREA_MIN)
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

    rms_before = -refit_objective(cfg) if fixed else float("nan")
    if fixed:
        cfg = hill_climb(cfg, refit_objective, width, height)
        centers = centers_of(cfg, rmax)
        cells, coin_px, unassigned = assign_cells(fg, mw, centers,
                                                  coin_ok, cx0, cy0, coin_r)
    rms_after = -refit_objective(cfg) if fixed else float("nan")
    print("MODEL final sign=%+d scale=%.4f theta0_deg=%.3f "
          "center=(%.1f,%.1f) p1=%.4f centroid_rms_before=%.2f "
          "centroid_rms_after=%.2f coin_pixels=%d unassigned=%d "
          "elapsed=%.2fs"
          % (cfg["sign"], cfg["scale"], math.degrees(cfg["theta0"]) % 360.0,
             cfg["cx"], cfg["cy"], cfg["p1"], rms_before, rms_after,
             coin_px, unassigned, elapsed()))

    records = derive_bbox(cells, centers, cfg)
    structured = census(records)
    candidate_families(records)

    total_gen = 0
    total_uniq = 0
    for family in sorted(STATS):
        gen, uniq, hits = STATS[family]
        total_gen += gen
        total_uniq += uniq
        print("family=%s generated=%d unique=%d hits=%d"
              % (family, gen, uniq, hits))
    # Exact generated counts by construction (see FINDINGS.md).
    # Single-quantity stream, six orders: windows
    # (225+225+97+97+97+97) x 2 endian = 1676; exact forms
    # 6 orders x 3 forms x 2 endian = 36.
    # corner_offset: 8 streams -> 13408 windows, 288 exact
    # corner_wrap:   4 streams ->  6704 windows, 144 exact
    # dim:           4 streams ->  6704 windows, 144 exact
    # aspect:        2 streams ->  3352 windows,  72 exact
    # interleave_wh: 2 B/cell, six orders -> 3724 windows, 36 exact
    # quad_corner:   4 B/cell, forward-order windows
    #                (993+481+481) x 2 = 3910, exact 36
    assert STATS["corner_offset"][0] == 13408
    assert STATS["corner_offset_exact"][0] == 288
    assert STATS["corner_wrap"][0] == 6704
    assert STATS["corner_wrap_exact"][0] == 144
    assert STATS["dim"][0] == 6704
    assert STATS["dim_exact"][0] == 144
    assert STATS["aspect"][0] == 3352
    assert STATS["aspect_exact"][0] == 72
    assert STATS["interleave_wh"][0] == 3724
    assert STATS["interleave_wh_exact"][0] == 36
    assert STATS["quad_corner"][0] == 3910
    assert STATS["quad_corner_exact"][0] == 36
    assert total_gen == 38522
    print("total_generated=%d total_unique=%d oracle_muls=%d hits=%d "
          "structured_flag=%s elapsed=%.2fs"
          % (total_gen, total_uniq, MULS, HITS, structured, elapsed()))
    if HITS:
        print("HIT")
    else:
        print("hits=0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
