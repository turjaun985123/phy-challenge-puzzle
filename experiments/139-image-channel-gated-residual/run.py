#!/usr/bin/env python3
"""Seat 139 -- image-channel gated residual / PNG cell-assignment v2.

Batch 14 seat 139 (ranked in seat 130 FINDINGS): "Scalar follow-up
only if 129 gates fired; else PNG cell-assignment v2 measurement
with pre-registered control." Seat 129 closed NO_SIGNAL_CERTIFICATE
(9 channels, gated=0, generated=0; ANALYSIS.md, asserted below as
the entering premise), so no grey/coin/name scalar lane is owed.
This seat therefore does NOT re-grind those channels. It measures
the one image quantity every extraction seat since 016 has assumed
rather than audited: the cell-assignment rule itself.

Assignment v2 measurement (pre-registered, FINDINGS.md): the proven
phyllo_sqrt geometry is refit exactly as seats 016/063/129 (sign -1
expected, covered 252/256 at area>=20 in 129; both printed, never
asserted), centres are then FROZEN, and one detailed pixel pass
records each sampled foreground pixel's nearest and second-nearest
centre and distances. Six assignment variants are derived from
that single pass, so variant differences isolate the assignment
rule, not refit slack:

  cap60 / cap80 / cap100_base / cap140
      nearest centre, coin disc excluded, distance cap in px
      (cap100_base is the 016/063/129 rule);
  coin_incl_cap100
      cap100 but coin-disc pixels are assigned, not excluded
      (contamination control);
  margin90_cap100
      cap100, coin excluded, and a pixel is assigned only if
      d_nearest <= 0.90 * d_second (ambiguity-filtered).

Per variant: assigned/unassigned/coin pixel counts, covered cells
at area thresholds 10/20/40, centroid-residual RMS/median/max vs
the frozen predicted centres, and vs baseline the covered cells
gained/lost and centroid shift (mean/max over cells covered in
both). Pre-registered stability verdict (printed, not asserted):
assignment is STABLE iff cap80 and cap140 covered counts are each
within 4 cells of baseline, their mean centroid shift vs baseline
is <= 2.0 px, and margin90 loses <= 8 covered cells; otherwise
UNSTABLE, naming which clause failed. Monotonicity identities
(cap ladder assigned/covered non-decreasing, margin90 subset of
baseline, coin_incl assigned >= baseline) are arithmetic and are
asserted.

Gated residual channels (the only scalar route): six per-cell
assignment-residual channels over baseline-covered cells, none of
them a 129 channel (grey distinct/entropy/density/norm-entropy,
name aggregates, coin ticks) and none a 063 direct byte stream
(dx/dy/dr/dt windows at 1/2/4 px-per-LSB, already dead):

  assign_log_area_resid   log2(area), OLS residual vs log2(1+pred_r)
  assign_res_mag_resid    |centroid residual|, OLS vs log2(area)
  assign_dr_resid         radial residual, demeaned
  assign_dt_resid         tangential residual, demeaned
  assign_margin_frac      fraction of the cell's baseline pixels
                          with d_second - d_nearest < 10 px, demeaned
  assign_mean_dist_resid  mean pixel-to-centre distance,
                          OLS vs log2(area)

Each channel gets seat 129's gate UNCHANGED: lag-1 / arm-diff /
sel9-dev statistics, 1,999 deterministic xorshift64* permutation
shuffles among covered positions, gate iff some test has
p <= 0.001 and its effect floor is met (|lag1| >= 0.20, arm diff
>= 0.35 sd, sel9 dev >= 0.50 sd). Gates force-close if geometry
diverges (sign != -1 or covered < 200). Scalar follow-up runs
ONLY for a channel whose gate fires in this run, in seat 129's
exact bounded form (z-byte stream, windows/arm/sel9/fold/whole,
856 generated per gated channel, k/d/c oracle, 2 muls per unique).
No gate -> generated=0, unique=0, hits=0, and the assignment
measurement is the result. Expected: no gate (129's certificate
plus 063's census); the measurement, not scalars, is the point.

PNG decode / mask / coin / spiral fit are copied in substance from
seat 129 (itself 016/063/117-proven in CI): chunk walk + CRC,
zlib inflate, SWAR unfilter, colour types 0/2/3/4/6, bit depths
8/16, Adam7, stride-2 sampling. The detailed assignment uses
160 px buckets with a 3x3 search, exact for every cap <= 140
(a centre within 140 px lies in the same or an adjacent bucket);
a synthetic brute-force equivalence control is asserted.
Pure stdlib, deterministic, exit 0 either way. A hit prints HIT +
family + role only -- never the scalar, never a stream, never a
WIF. No local execution was performed (CI-only law).
"""

import csv
import hashlib
import json
import math
import struct
import sys
import time
import zlib
from collections import Counter
from operator import mul as _mul
from pathlib import Path

T0 = time.time()
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str((ROOT / "tools").resolve()))
import oracle  # noqa: E402

PNG_PATH = ROOT / "assets" / "puzzle.png"
CSV_PATH = ROOT / "experiments" / "002-emoji-transcription" / "transcription.csv"
GA = 2.0 * math.pi / ((1.0 + math.sqrt(5.0)) / 2.0) ** 2  # golden angle
STRIDE = 2  # mask/pixel stats sampled every 2nd pixel both axes (016)
AREA_MIN = 20  # seat 016 covered/filled threshold, sampled px
AREA_THRESHOLDS = (10, 20, 40)
SEL9_S_ORDER = (90, 136, 10, 40, 42, 160, 170, 216, 176)  # s bytes - 1
SEL9_ASC = tuple(sorted(SEL9_S_ORDER))
SEL = [11, 41, 43, 91, 137, 161, 171, 177, 217]  # 1-based sel9
H_BODY = bytes.fromhex(
    "1dffd7ff0d400f0afcc3fdcefc0d400"
    "f0da10f3a390f77ff0d400f68fe0d080f")

# Pre-registered gate: seat 129's thresholds, unchanged.
PERMS = 1999
P_GATE = 0.001
LAG1_FLOOR = 0.20
ARM_FLOOR_SD = 0.35
SEL9_FLOOR_SD = 0.50
CHANNEL_COUNT = 6
GENERATED_PER_CHANNEL = 856  # seat 129 construction, asserted below
GENERATED_MAX = CHANNEL_COUNT * GENERATED_PER_CHANNEL  # 5136

# Pre-registered assignment variants and stability verdict.
CAPS = (60.0, 80.0, 100.0, 140.0)
BASE_CAP = 100.0
MARGIN_RATIO = 0.90
AMBIG_GAP_PX = 10.0
STABLE_COVERED_TOL = 4
STABLE_SHIFT_MAX_PX = 2.0
STABLE_MARGIN_LOSS_MAX = 8
EXPECTED_COVERED_129 = 252  # printed comparison only, never asserted

def elapsed():
    return time.time() - T0


def mean(values):
    return sum(values) / len(values) if values else 0.0


def median(values):
    ordered = sorted(values)
    n = len(ordered)
    if n == 0:
        return 0.0
    mid = n // 2
    if n % 2:
        return ordered[mid]
    return 0.5 * (ordered[mid - 1] + ordered[mid])


def pstdev(values):
    if not values:
        return 0.0
    mu = mean(values)
    return math.sqrt(mean([(v - mu) ** 2 for v in values]))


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



# ------------------------------------------------- assignment v2 (this seat)

def _round_half_up(value):
    return int(math.floor(value + 0.5))


def _clamp_byte(value):
    return 0 if value < 0 else 255 if value > 255 else value


def nearest_two(fg, mw, centers, coin_ok, cx0, cy0, coin_r):
    """One detailed pass: per sampled fg pixel, nearest and
    second-nearest centre (index, distance) and coin-disc flag.

    160 px buckets, 3x3 search. Exactness: a centre within 140 px
    (the largest cap) of a pixel lies in the same or an adjacent
    bucket, so the nearest centre is exact whenever it is within
    any cap; a missed second centre is > 160 px away in one axis
    from the bucket edge geometry, hence its gap over a within-cap
    nearest exceeds AMBIG_GAP_PX and cannot flip the ambiguity
    flag. Pixels whose nearest centre is beyond every cap may get
    an inexact (overstated) nearest distance; they are unassigned
    under every variant either way, and the count is printed.
    """
    cell_px = 160
    grid = {}
    for n in range(256):
        key = (int(centers[n][0] // cell_px),
               int(centers[n][1] // cell_px))
        grid.setdefault(key, []).append(n)
    grid_get = grid.get
    coin_r2 = coin_r * coin_r
    records = []
    for idx in fg:
        x = (idx % mw) * STRIDE
        y = (idx // mw) * STRIDE
        in_coin = bool(coin_ok
                       and (x - cx0) ** 2 + (y - cy0) ** 2 < coin_r2)
        gx, gy = int(x // cell_px), int(y // cell_px)
        best_n, best_d2 = -1, None
        second_d2 = None
        for by in range(gy - 1, gy + 2):
            for bx in range(gx - 1, gx + 2):
                for n in grid_get((bx, by), ()):
                    dx = x - centers[n][0]
                    dy = y - centers[n][1]
                    d2 = dx * dx + dy * dy
                    if best_d2 is None or d2 < best_d2:
                        second_d2 = best_d2
                        best_d2, best_n = d2, n
                    elif second_d2 is None or d2 < second_d2:
                        second_d2 = d2
        d1 = math.sqrt(best_d2) if best_d2 is not None else float("inf")
        d2nd = (math.sqrt(second_d2) if second_d2 is not None
                else float("inf"))
        records.append((x, y, best_n, d1, d2nd, in_coin))
    return records


def variant_cells(records, cap, exclude_coin, margin_ratio):
    """Per-cell accumulators for one assignment variant.

    Returns (cells, assigned, unassigned, coin_excluded) where
    cells[n] = [area, sumx, sumy, sum_dist, ambig_count]; sum_dist
    and ambig_count use the baseline definitions (distance to the
    assigned centre; d_second - d_nearest < AMBIG_GAP_PX)."""
    cells = [[0, 0, 0, 0.0, 0] for _ in range(256)]
    assigned = unassigned = coin_excluded = 0
    for (x, y, n, d1, d2nd, in_coin) in records:
        if in_coin and exclude_coin:
            coin_excluded += 1
            continue
        if n < 0 or d1 > cap:
            unassigned += 1
            continue
        if margin_ratio is not None and d1 > margin_ratio * d2nd:
            unassigned += 1
            continue
        cell = cells[n]
        cell[0] += 1
        cell[1] += x
        cell[2] += y
        cell[3] += d1
        if d2nd - d1 < AMBIG_GAP_PX:
            cell[4] += 1
        assigned += 1
    return cells, assigned, unassigned, coin_excluded


def covered_set(cells, area_min):
    return set(n for n in range(256) if cells[n][0] >= area_min)


def centroid_of(cell):
    return (cell[1] / cell[0], cell[2] / cell[0])


def variant_census(name, cells, assigned, unassigned, coin_excluded,
                   centers, baseline):
    """Print one variant row; return its summary dict. baseline is
    the baseline variant's cells, or None for baseline itself."""
    covered = dict((t, len(covered_set(cells, t)))
                   for t in AREA_THRESHOLDS)
    cov = covered_set(cells, AREA_MIN)
    residuals = []
    for n in sorted(cov):
        cx, cy = centroid_of(cells[n])
        residuals.append(math.hypot(cx - centers[n][0],
                                    cy - centers[n][1]))
    rms = (math.sqrt(mean([r * r for r in residuals]))
           if residuals else float("nan"))
    if baseline is None:
        gained = lost = 0
        shift_mean = shift_max = 0.0
        common = len(cov)
    else:
        base_cov = covered_set(baseline, AREA_MIN)
        gained = len(cov - base_cov)
        lost = len(base_cov - cov)
        shifts = []
        for n in sorted(cov & base_cov):
            cx, cy = centroid_of(cells[n])
            bx, by = centroid_of(baseline[n])
            shifts.append(math.hypot(cx - bx, cy - by))
        common = len(shifts)
        shift_mean = mean(shifts) if shifts else float("nan")
        shift_max = max(shifts) if shifts else float("nan")
    print("ASSIGN variant=%s assigned=%d unassigned=%d coin_excluded=%d "
          "covered10=%d covered20=%d covered40=%d resid_rms=%.2f "
          "resid_median=%.2f resid_max=%.2f gained_vs_base=%d "
          "lost_vs_base=%d common=%d shift_mean=%.3f shift_max=%.3f"
          % (name, assigned, unassigned, coin_excluded,
             covered[10], covered[20], covered[40], rms,
             median(residuals), max(residuals) if residuals else -1.0,
             gained, lost, common, shift_mean, shift_max))
    return {"name": name, "assigned": assigned,
            "covered20": covered[20], "gained": gained, "lost": lost,
            "shift_mean": shift_mean, "shift_max": shift_max,
            "resid_rms": rms}


def assignment_channels(baseline_cells, centers, cfg):
    """Six gated residual channels over baseline-covered cells.

    Channel dict shape matches seat 129 (name/kind/positions/raw/
    resid/predictor_corr) so its permutation gate and scalar lane
    apply unchanged."""
    positions = sorted(covered_set(baseline_cells, AREA_MIN))
    areas, log_area, log_pred_r = [], [], []
    res_mag, dr_vals, dt_vals, margin_frac, mean_dist = [], [], [], [], []
    for n in positions:
        cell = baseline_cells[n]
        area = float(cell[0])
        cx, cy = centroid_of(cell)
        dx = cx - centers[n][0]
        dy = cy - centers[n][1]
        rx = centers[n][0] - cfg["cx"]
        ry = centers[n][1] - cfg["cy"]
        pred_r = math.hypot(rx, ry)
        if pred_r > 0.0:
            erx, ery = rx / pred_r, ry / pred_r
        else:
            erx, ery = 1.0, 0.0
        areas.append(area)
        log_area.append(math.log2(area))
        log_pred_r.append(math.log2(1.0 + pred_r))
        res_mag.append(math.hypot(dx, dy))
        dr_vals.append(dx * erx + dy * ery)
        dt_vals.append(-dx * ery + dy * erx)
        margin_frac.append(cell[4] / area)
        mean_dist.append(cell[3] / area)
    print("ASSIGN_CENSUS covered=%d/256 expected_129=%d area_mean=%.2f "
          "area_min=%d area_max=%d res_mag_mean=%.2f res_mag_sd=%.2f "
          "dr_mean=%.2f dr_sd=%.2f dt_mean=%.2f dt_sd=%.2f "
          "margin_frac_mean=%.4f mean_dist_mean=%.2f sel9_covered=%d/9"
          % (len(positions), EXPECTED_COVERED_129, mean(areas),
             int(min(areas)) if areas else 0,
             int(max(areas)) if areas else 0,
             mean(res_mag), pstdev(res_mag),
             mean(dr_vals), pstdev(dr_vals),
             mean(dt_vals), pstdev(dt_vals),
             mean(margin_frac), mean(mean_dist),
             sum(1 for p in SEL9_ASC if p in positions)))
    specs = (
        ("assign_log_area_resid", log_area, log_pred_r),
        ("assign_res_mag_resid", res_mag, log_area),
        ("assign_dr_resid", dr_vals, None),
        ("assign_dt_resid", dt_vals, None),
        ("assign_margin_frac", margin_frac, None),
        ("assign_mean_dist_resid", mean_dist, log_area),
    )
    channels = []
    for (name, raw, predictor) in specs:
        if predictor is not None:
            resid, slope, intercept, corr = ols_residuals(raw, predictor)
            print("ASSIGN_RESID channel=%s model=value~1+predictor "
                  "slope=%.4f intercept=%.4f corr=%.4f resid_sd=%.4f"
                  % (name, slope, intercept, corr, pstdev(resid)))
        else:
            mu = mean(raw)
            resid = [v - mu for v in raw]
            corr = pearson(log_area, raw)
            print("ASSIGN_RESID channel=%s model=demeaned "
                  "corr_with_logarea=%.4f resid_sd=%.4f"
                  % (name, corr, pstdev(resid)))
        channels.append({"name": name, "kind": "image_assign",
                         "positions": positions, "raw": raw,
                         "resid": resid, "predictor_corr": corr})
    assert len(channels) == CHANNEL_COUNT, "channel count"
    return channels, positions

# ------------------------------------------------------------ signal tests

class XorShift64Star:
    """Deterministic RNG for permutation shuffles (no reliance on
    the random module's cross-version shuffle stability)."""

    def __init__(self, seed):
        self.state = seed & 0xFFFFFFFFFFFFFFFF
        assert self.state != 0, "rng seed"

    def next64(self):
        x = self.state
        x ^= x >> 12
        x ^= (x << 25) & 0xFFFFFFFFFFFFFFFF
        x ^= x >> 27
        self.state = x & 0xFFFFFFFFFFFFFFFF
        return (self.state * 0x2545F4914F6CDD1D) & 0xFFFFFFFFFFFFFFFF

    def shuffled(self, values):
        out = list(values)
        for i in range(len(out) - 1, 0, -1):
            j = self.next64() % (i + 1)
            out[i], out[j] = out[j], out[i]
        return out


def pearson(xs, ys):
    n = len(xs)
    if n < 2:
        return 0.0
    mx = mean(xs)
    my = mean(ys)
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den_x = sum((x - mx) ** 2 for x in xs)
    den_y = sum((y - my) ** 2 for y in ys)
    if den_x <= 0.0 or den_y <= 0.0:
        return 0.0
    return num / math.sqrt(den_x * den_y)


def ols_residuals(ys, xs):
    """Residuals of y ~ 1 + x, plus slope/intercept/correlation."""
    mx = mean(xs)
    my = mean(ys)
    var_x = sum((x - mx) ** 2 for x in xs)
    if var_x <= 0.0:
        return [y - my for y in ys], 0.0, my, 0.0
    slope = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / var_x
    intercept = my - slope * mx
    resid = [y - (intercept + slope * x) for x, y in zip(xs, ys)]
    return resid, slope, intercept, pearson(xs, ys)


def channel_index_sets(positions):
    arm_a = [i for i, p in enumerate(positions) if p % 2 == 0]
    arm_b = [i for i, p in enumerate(positions) if p % 2 == 1]
    sel = [i for i, p in enumerate(positions) if p in SEL9_ASC]
    return arm_a, arm_b, sel


def channel_stats(values, positions, index_sets=None):
    """The 3 pre-registered statistics for one value ordering.

    positions are the fixed 0-based slots the values occupy;
    arm is position parity (even = arm A), sel9 slots are fixed.
    Returns (lag1, arm_diff, sel9_dev, n_arm_a, n_arm_b, n_sel9).
    Sums run through built-in sum/map so 1,999 permutations per
    channel stay cheap; lag1 is the Pearson correlation of
    adjacent pairs, computed from raw sums."""
    if index_sets is None:
        index_sets = channel_index_sets(positions)
    arm_a_idx, arm_b_idx, sel_idx = index_sets
    head = values[:-1]
    tail = values[1:]
    n_pair = len(head)
    if n_pair >= 2:
        sum_x = sum(head)
        sum_y = sum(tail)
        cov = sum(map(_mul, head, tail)) - sum_x * sum_y / n_pair
        var_x = sum(map(_mul, head, head)) - sum_x * sum_x / n_pair
        var_y = sum(map(_mul, tail, tail)) - sum_y * sum_y / n_pair
        lag1 = cov / math.sqrt(var_x * var_y) \
            if var_x > 0.0 and var_y > 0.0 else 0.0
    else:
        lag1 = 0.0
    get = values.__getitem__
    arm_diff = (sum(map(get, arm_a_idx)) / len(arm_a_idx)
                - sum(map(get, arm_b_idx)) / len(arm_b_idx)) \
        if arm_a_idx and arm_b_idx else 0.0
    sel9_dev = (sum(map(get, sel_idx)) / len(sel_idx)
                - sum(values) / len(values)) if sel_idx else 0.0
    return (lag1, arm_diff, sel9_dev,
            len(arm_a_idx), len(arm_b_idx), len(sel_idx))


def permutation_gate(channel, seed, force_closed):
    """Print census + permutation tests; return gate boolean."""
    values = channel["resid"]
    positions = channel["positions"]
    raw = channel["raw"]
    sd = pstdev(values)
    print("CHANNEL %s kind=%s n=%d raw_mean=%.4f raw_sd=%.4f "
          "raw_min=%.4f raw_max=%.4f resid_sd=%.4f predictor_corr=%s"
          % (channel["name"], channel["kind"], len(values),
             mean(raw), pstdev(raw),
             min(raw) if raw else 0.0, max(raw) if raw else 0.0, sd,
             "%.4f" % channel["predictor_corr"]
             if channel["predictor_corr"] is not None else "none"))
    obs = channel_stats(values, positions)
    lag1, arm_diff, sel9_dev = obs[0], obs[1], obs[2]
    print("CHANNEL %s slots armA=%d armB=%d sel9=%d lag1=%.4f "
          "arm_diff=%.4f arm_diff_sd=%.4f sel9_dev=%.4f "
          "sel9_dev_sd=%.4f"
          % (channel["name"], obs[3], obs[4], obs[5], lag1,
             arm_diff, arm_diff / sd if sd > 0 else 0.0,
             sel9_dev, sel9_dev / sd if sd > 0 else 0.0))
    if sd <= 0.0 or len(values) < 20:
        print("GATE channel=%s gate_pass=False reason=degenerate "
              "perms=0" % channel["name"])
        channel["gate"] = False
        return False
    rng = XorShift64Star(seed)
    index_sets = channel_index_sets(positions)
    exceed = [0, 0, 0]
    for _perm in range(PERMS):
        shuffled = rng.shuffled(values)
        stats = channel_stats(shuffled, positions, index_sets)
        if abs(stats[0]) >= abs(lag1) - 1e-12:
            exceed[0] += 1
        if abs(stats[1]) >= abs(arm_diff) - 1e-12:
            exceed[1] += 1
        if abs(stats[2]) >= abs(sel9_dev) - 1e-12:
            exceed[2] += 1
    p_values = [(1.0 + e) / (1.0 + PERMS) for e in exceed]
    effects = (abs(lag1),
               abs(arm_diff) / sd,
               abs(sel9_dev) / sd)
    floors = (LAG1_FLOOR, ARM_FLOOR_SD, SEL9_FLOOR_SD)
    labels = ("lag1", "arm_diff", "sel9_dev")
    passing = [labels[i] for i in range(3)
               if p_values[i] <= P_GATE and effects[i] >= floors[i]]
    gate = bool(passing) and not force_closed
    print("PERM channel=%s perms=%d p_lag1=%.4f p_arm=%.4f "
          "p_sel9=%.4f exceed=%d,%d,%d"
          % (channel["name"], PERMS, p_values[0], p_values[1],
             p_values[2], exceed[0], exceed[1], exceed[2]))
    print("GATE channel=%s gate_pass=%s passing_tests=%s "
          "force_closed=%s p_gate=%.3f floors=lag1:%.2f,arm_sd:%.2f,"
          "sel9_sd:%.2f"
          % (channel["name"], gate,
             ",".join(passing) if passing else "none",
             force_closed, P_GATE, LAG1_FLOOR, ARM_FLOOR_SD,
             SEL9_FLOOR_SD))
    channel["gate"] = gate
    channel["p_values"] = p_values
    return gate


def residual_byte_stream(channel):
    """256-byte z-quantized residual stream, positions retained.

    Slots the channel does not occupy (uncovered grey cells)
    read the neutral byte 128."""
    values = channel["resid"]
    sd = pstdev(values)
    stream = bytearray([128] * 256)
    if sd > 0.0:
        for value, pos in zip(values, channel["positions"]):
            stream[pos] = _clamp_byte(
                _round_half_up(128.0 + 32.0 * value / sd))
    return bytes(stream)


# ---------------------------------------------------------------- candidates

class Checker:
    """k/d/c oracle with dedupe; HIT + family + role only."""

    def __init__(self, r_value, r_point, q_point):
        self.r_value = r_value
        self.r_point = r_point
        self.q_point = q_point
        self.seen = set()
        self.generated = 0
        self.invalid = 0
        self.muls = 0
        self.hits = {"k": 0, "d": 0, "c": 0}
        self.family_stats = {}

    def add(self, family, scalar):
        self.generated += 1
        stats = self.family_stats.setdefault(family, [0, 0])
        stats[0] += 1
        if not (1 <= scalar < oracle.N):
            self.invalid += 1
            return
        if scalar in self.seen:
            return
        self.seen.add(scalar)
        stats[1] += 1
        self.muls += 2
        point_g = oracle.mul_jac(scalar)
        roles = []
        if point_g is not None and point_g[0] % oracle.N == self.r_value:
            roles.append("k")
        if point_g is not None \
                and oracle.compress(point_g) == oracle.TARGET_PUBKEY:
            roles.append("d")
        point_r = oracle.mul_jac(scalar, self.r_point)
        if point_r is not None and point_r == self.q_point:
            roles.append("c")
        for role in roles:
            self.hits[role] += 1
            print("HIT family=%s role=%s" % (family, role))

    def add_bytes_both_endian(self, family, body):
        self.add(family, int.from_bytes(body, "big"))
        self.add(family, int.from_bytes(body, "little"))

    @property
    def unique(self):
        return len(self.seen)

    @property
    def total_hits(self):
        return self.hits["k"] + self.hits["d"] + self.hits["c"]


def tile32(body):
    if not body:
        return bytes(32)
    reps = (32 + len(body) - 1) // len(body)
    return (body * reps)[:32]


def pad_right32(body):
    return body[:32] + bytes(32 - min(len(body), 32))


def pad_left32(body):
    return bytes(32 - min(len(body), 32)) + body[:32]


def fold32(stream, add_mode):
    out = bytearray(32)
    for i, byte in enumerate(stream):
        if add_mode:
            out[i % 32] = (out[i % 32] + byte) & 255
        else:
            out[i % 32] ^= byte
    return bytes(out)


def run_channel_candidates(checker, channel):
    """Exactly GENERATED_PER_CHANNEL generated (asserted by caller
    via the planned count)."""
    family = channel["name"]
    stream = channel["byte_stream"]
    assert len(stream) == 256, "residual stream length"
    subsequences = (
        stream,
        bytes(stream[i] for i in range(0, 256, 2)),
        bytes(stream[i] for i in range(1, 256, 2)),
    )
    for sub in subsequences:
        for start in range(len(sub) - 31):
            checker.add_bytes_both_endian(family, sub[start:start + 32])
    for order in (SEL9_ASC, SEL9_S_ORDER):
        sel_bytes = bytes(stream[p] for p in order)
        for form in (tile32, pad_right32, pad_left32):
            checker.add_bytes_both_endian(family, form(sel_bytes))
    checker.add_bytes_both_endian(family, fold32(stream, False))
    checker.add_bytes_both_endian(family, fold32(stream, True))
    checker.add(family, int.from_bytes(stream, "big") % oracle.N)
    checker.add(family, int.from_bytes(stream, "little") % oracle.N)
def load_rows():
    rows = []
    with open(CSV_PATH, newline="", encoding="utf-8") as fh:
        for rec in csv.DictReader(fh):
            cps = [int(tok, 16) for tok in rec["codepoints_hex"].split()]
            rows.append((int(rec["index"]), rec["arm"].strip(), cps,
                         rec["name"]))
    rows.sort(key=lambda row: row[0])
    return rows


# ------------------------------------------------------------------ anchors

def anchors(rows):
    header, r_value, s_value = oracle.decode_signature()
    s_bytes = list(s_value.to_bytes(9, "big"))
    assert header == 39, "signature header"
    assert bytes(s_bytes).hex() == "5b890b292ba1abd9b1", "s bytes"
    assert all(b % 2 == 1 for b in s_bytes), "s bytes all odd"
    assert sorted(s_bytes) == SEL, "sel9 positions"
    assert tuple(b - 1 for b in s_bytes) == SEL9_S_ORDER, "sel9 order"
    assert len(rows) == 256, "transcription rows"
    assert [row[0] for row in rows] == list(range(1, 257)), "indices"
    assert all(rows[i][1] == "A" for i in range(0, 256, 2)), "arm A"
    assert all(rows[i][1] == "B" for i in range(1, 256, 2)), "arm B"
    low = bytes(cp & 255 for p in SEL for cp in rows[p - 1][2])
    assert low == H_BODY, "sel9 low bytes == H body"
    h_point = oracle.decompress(bytes([3]) + H_BODY)
    assert oracle.compress(h_point) == bytes([3]) + H_BODY, "H on curve"
    assert oracle.mul_jac(1) == oracle.G, "mul_jac generator control"
    r_point = oracle.decompress(bytes([2]) + r_value.to_bytes(32, "big"))
    q_point = oracle.decompress(oracle.TARGET_PUBKEY)
    assert r_point[0] == r_value and r_point[1] % 2 == 0, "R anchor"
    assert oracle.compress(q_point) == oracle.TARGET_PUBKEY, "Q anchor"
    assert oracle.mul_jac(1, r_point) == r_point, "mul_jac R control"
    print("ANCHOR ok=True header=%d sel9=%s arms=128/128 "
          "H_on_curve=True c_role=c*R_eq_Q"
          % (header, ",".join(str(p) for p in SEL)))
    return r_value, r_point, q_point


# ------------------------------------------------------------ controls/main

def synthetic_controls():
    # Entering premise: seat 129's certificate is on record.
    with open(ROOT / "ANALYSIS.md", encoding="utf-8") as fh:
        analysis = fh.read()
    for needle in ("NO_SIGNAL_CERTIFICATE, 9 channels,",
                   "gated=0, generated=0",
                   "Grey/coin/name measurement retired-as-data"):
        assert needle in analysis, needle
    print("PREMISE seat129_no_signal_certificate_on_record=True "
          "gated=0 generated=0")
    # Bucket nearest-two vs brute force (exact within caps).
    centers = [((i * 137) % 1900 + 74.0, (i * 389) % 1900 + 74.0)
               for i in range(256)]
    mw = 1024
    points = [(2 * ((i * 53) % 1000 + 12), 2 * ((i * 97) % 1000 + 12))
              for i in range(400)]
    fg = [(y // STRIDE) * mw + (x // STRIDE) for (x, y) in points]
    records = nearest_two(fg, mw, centers, False, 0.0, 0.0, 0.0)
    checked = 0
    for (x, y), rec in zip(points, records):
        dists = sorted((math.hypot(x - cx, y - cy), n)
                       for n, (cx, cy) in enumerate(centers))
        if dists[0][0] <= max(CAPS):
            # Exact ties may break either way; distance must match.
            assert abs(rec[3] - dists[0][0]) < 1e-9, "bucket d1"
            rec_dist = math.hypot(x - centers[rec[2]][0],
                                  y - centers[rec[2]][1])
            assert abs(rec_dist - dists[0][0]) < 1e-9, "bucket nearest"
            brute_ambig = dists[1][0] - dists[0][0] < AMBIG_GAP_PX
            bucket_ambig = rec[4] - rec[3] < AMBIG_GAP_PX
            assert brute_ambig == bucket_ambig, "ambiguity flag"
            checked += 1
    assert checked > 0, "bucket control exercised"
    # Variant monotonicity on synthetic records.
    synth = [(0, 0, 3, 50.0, 200.0, False),
             (0, 0, 3, 90.0, 95.0, False),
             (0, 0, 4, 130.0, 400.0, True),
             (0, 0, 4, 500.0, 600.0, False)]
    _c, a60, _u, _e = variant_cells(synth, 60.0, True, None)
    _c, a100, _u, _e = variant_cells(synth, 100.0, True, None)
    _c, a140, _u, _e = variant_cells(synth, 140.0, True, None)
    _c, a_coin, _u, _e = variant_cells(synth, 100.0, False, None)
    _c, a_marg, _u, _e = variant_cells(synth, 100.0, True, MARGIN_RATIO)
    assert (a60, a100, a140, a_coin, a_marg) == (1, 2, 2, 2, 1), \
        "variant synthetic counts"
    # OLS on an exact line; alternating/constant channel statistics.
    xs = [float(i) for i in range(10)]
    resid, slope, intercept, corr = ols_residuals(
        [2.0 * x + 1.0 for x in xs], xs)
    assert slope == 2.0 and intercept == 1.0 and corr == 1.0
    assert all(abs(v) < 1e-12 for v in resid), "ols synthetic"
    stats = channel_stats([1.0, -1.0] * 128, list(range(256)))
    assert abs(stats[0] + 1.0) < 1e-12 and stats[1] == 2.0
    assert stats[3] == 128 and stats[4] == 128 and stats[5] == 9
    stats = channel_stats([3.0] * 256, list(range(256)))
    assert stats[0] == 0.0 and stats[1] == 0.0 and stats[2] == 0.0
    # Shuffle deterministic permutation.
    rng_a = XorShift64Star(0x139)
    rng_b = XorShift64Star(0x139)
    shuffled_a = rng_a.shuffled(list(range(256)))
    assert shuffled_a == rng_b.shuffled(list(range(256)))
    assert sorted(shuffled_a) == list(range(256))
    # Residual byte quantization anchors (seat 129 form).
    probe = {"resid": [0.0, 1.0, -1.0], "positions": [0, 1, 2]}
    stream = residual_byte_stream(probe)
    sd = pstdev([0.0, 1.0, -1.0])
    assert stream[0] == 128 and stream[3] == 128, "neutral byte"
    assert stream[1] == _clamp_byte(_round_half_up(128.0 + 32.0 / sd))
    assert stream[2] == _clamp_byte(_round_half_up(128.0 - 32.0 / sd))
    # Candidate-form count identity, by construction.
    windows = (256 - 31) + 2 * (128 - 31)
    assert windows * 2 + 12 + 4 + 2 == GENERATED_PER_CHANNEL
    assert GENERATED_MAX == 5136
    print("SELFTEST synthetic_controls_ok=True bucket_checked=%d "
          "perms=%d p_gate=%.3f channels=%d generated_per_channel=%d "
          "generated_max=%d"
          % (checked, PERMS, P_GATE, CHANNEL_COUNT,
             GENERATED_PER_CHANNEL, GENERATED_MAX))


def main():
    rows = load_rows()
    r_value, r_point, q_point = anchors(rows)
    synthetic_controls()
    pixel_rows, width, height = decode_png(PNG_PATH)
    mask, mw, mh, fg = build_mask(pixel_rows, width, height)
    if len(fg) < 1000:
        print("DIAGNOSTIC too few foreground pixels (%d); assignment "
              "measurement unavailable" % len(fg))
        print("SUMMARY generated=0 unique=0 hits=0 gated_channels=0 "
              "elapsed=%.2fs" % elapsed())
        return 0
    coin_ok, cx0, cy0, coin_r, rmax = coin_and_rmax(
        pixel_rows, fg, mw, width, height)
    cfg = fit_spiral(mask, mw, mh, cx0, cy0, rmax, width, height)

    # Baseline assignment, centroid refit (016/063/129), then freeze.
    centers = centers_of(cfg, rmax)
    records = nearest_two(fg, mw, centers, coin_ok, cx0, cy0, coin_r)
    cells, assigned, unassigned, coin_px = variant_cells(
        records, BASE_CAP, True, None)
    fixed = dict((n, (cells[n][0],) + centroid_of(cells[n]))
                 for n in covered_set(cells, AREA_MIN))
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
        records = nearest_two(fg, mw, centers, coin_ok, cx0, cy0, coin_r)
    rms_after = -refit_objective(cfg) if fixed else float("nan")
    base_cells, base_assigned, base_unassigned, base_coin = variant_cells(
        records, BASE_CAP, True, None)
    covered = len(covered_set(base_cells, AREA_MIN))
    print("MODEL final sign=%+d scale=%.4f theta0_deg=%.3f "
          "center=(%.1f,%.1f) p1=%.4f covered_area>=%d=%d/256 "
          "expected_129=%d centroid_rms_before=%.2f "
          "centroid_rms_after=%.2f coin_pixels=%d unassigned=%d "
          "elapsed=%.2fs"
          % (cfg["sign"], cfg["scale"],
             math.degrees(cfg["theta0"]) % 360.0,
             cfg["cx"], cfg["cy"], cfg["p1"], AREA_MIN, covered,
             EXPECTED_COVERED_129, rms_before, rms_after,
             base_coin, base_unassigned, elapsed()))
    geometry_ok = cfg["sign"] == -1 and covered >= 200
    if not geometry_ok:
        print("DIAGNOSTIC geometry diverged from seat 016/129 "
              "(sign -1, 252 covered expected); assignment stats are "
              "extraction-suspect and all gates are forced closed")

    # Assignment v2 variants from the single frozen-centre pass.
    summaries = {}
    cap_assigned = []
    cap_covered = []
    for cap in CAPS:
        name = "cap%d" % int(cap)
        if cap == BASE_CAP:
            name = "cap100_base"
            vcells = base_cells
            vassigned, vunassigned, vcoin = (base_assigned,
                                             base_unassigned, base_coin)
            summaries[name] = variant_census(
                name, vcells, vassigned, vunassigned, vcoin,
                centers, None)
        else:
            vcells, vassigned, vunassigned, vcoin = variant_cells(
                records, cap, True, None)
            summaries[name] = variant_census(
                name, vcells, vassigned, vunassigned, vcoin,
                centers, base_cells)
        cap_assigned.append(vassigned)
        cap_covered.append(summaries[name]["covered20"])
    vcells, vassigned, vunassigned, vcoin = variant_cells(
        records, BASE_CAP, False, None)
    summaries["coin_incl_cap100"] = variant_census(
        "coin_incl_cap100", vcells, vassigned, vunassigned, vcoin,
        centers, base_cells)
    vcells, vassigned, vunassigned, vcoin = variant_cells(
        records, BASE_CAP, True, MARGIN_RATIO)
    summaries["margin90_cap100"] = variant_census(
        "margin90_cap100", vcells, vassigned, vunassigned, vcoin,
        centers, base_cells)
    # Arithmetic identities of the variant construction.
    assert cap_assigned == sorted(cap_assigned), "cap assigned monotone"
    assert cap_covered == sorted(cap_covered), "cap covered monotone"
    assert summaries["margin90_cap100"]["assigned"] <= base_assigned
    assert summaries["coin_incl_cap100"]["assigned"] >= base_assigned
    assert base_assigned + base_unassigned + base_coin == len(records)
    beyond = sum(1 for rec in records if rec[3] > max(CAPS))
    print("ASSIGN records=%d nearest_beyond_cap140=%d "
          "coin_disc_pixels=%d" % (len(records), beyond, base_coin))
    # Pre-registered stability verdict (printed, never asserted).
    failures = []
    for name in ("cap80", "cap140"):
        if abs(summaries[name]["covered20"] - covered) \
                > STABLE_COVERED_TOL:
            failures.append(name + "_covered")
        if summaries[name]["shift_mean"] > STABLE_SHIFT_MAX_PX:
            failures.append(name + "_shift")
    if summaries["margin90_cap100"]["lost"] > STABLE_MARGIN_LOSS_MAX:
        failures.append("margin90_loss")
    print("ASSIGN_STABILITY verdict=%s failures=%s rule=cap80_cap140_"
          "covered_within_%d_and_shift_mean<=%.1fpx_and_margin90_"
          "lost<=%d"
          % ("STABLE" if not failures else "UNSTABLE",
             ",".join(failures) if failures else "none",
             STABLE_COVERED_TOL, STABLE_SHIFT_MAX_PX,
             STABLE_MARGIN_LOSS_MAX))

    # Gated residual channels; scalars only if a gate fires in-run.
    if covered < 50:
        print("DIAGNOSTIC covered cells %d below 50; channels "
              "unavailable, gates closed" % covered)
        print("SUMMARY generated=0 unique=0 hits=0 gated_channels=0 "
              "elapsed=%.2fs" % elapsed())
        return 0
    channels, _positions = assignment_channels(base_cells, centers, cfg)
    gated = []
    for index, channel in enumerate(channels):
        seed = 0x139000 + index
        if permutation_gate(channel, seed, not geometry_ok):
            channel["byte_stream"] = residual_byte_stream(channel)
            gated.append(channel)
    print("GATE_SUMMARY channels=%d gated=%d gated_names=%s "
          "geometry_ok=%s elapsed=%.2fs"
          % (len(channels), len(gated),
             ",".join(c["name"] for c in gated) if gated else "none",
             geometry_ok, elapsed()))
    planned = len(gated) * GENERATED_PER_CHANNEL
    assert planned <= GENERATED_MAX, "planned bound"
    print("CANDIDATES_PLANNED generated=%d gated_channels=%d"
          % (planned, len(gated)))
    checker = Checker(r_value, r_point, q_point)
    for channel in gated:
        run_channel_candidates(checker, channel)
    assert checker.generated == planned, "planned equals generated"
    assert checker.muls == 2 * checker.unique, "muls identity"
    for family in sorted(checker.family_stats):
        gen, uniq = checker.family_stats[family]
        print("FAMILY %s generated=%d unique_new=%d" % (family, gen, uniq))
    print("CANDIDATES generated=%d unique=%d invalid=%d muls=%d "
          "hits=%d hits_k=%d hits_d=%d hits_c=%d"
          % (checker.generated, checker.unique, checker.invalid,
             checker.muls, checker.total_hits, checker.hits["k"],
             checker.hits["d"], checker.hits["c"]))
    if not gated:
        print("NO_GATE_CERTIFICATE channels_tested=%d stat_tests=%d "
              "perms_per_channel=%d permutation_shuffles=%d "
              "assignment_variants=6 gated_channels=0 generated=0 "
              "unique=0 hits=0"
              % (len(channels), 3 * len(channels), PERMS,
                 PERMS * len(channels)))
    print("SUMMARY generated=%d unique=%d hits=%d gated_channels=%d "
          "elapsed=%.2fs"
          % (checker.generated, checker.unique, checker.total_hits,
             len(gated), elapsed()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
