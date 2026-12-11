#!/usr/bin/env python3
"""Seat 117 -- Per-cell distinct-grey count and grey-entropy streams.

Batch 12 (ranked seat 110 item 7; displaced seat-100 proposal).
Mean/modal/median grey VALUE streams are dead (046, 078: 21,624
generated / 10,444 unique, cells 252/256, hits=0), colour is dead
(085) and ink-coverage fractions are dead (098: 18,054 / 12,017,
cells 252/256, hits=0). None of those reads the SHAPE WIDTH of a
cell's grey histogram: how many distinct grey levels the glyph
uses, or how evenly its pixels spread over them (Shannon entropy
in bits). Two cells with identical mean, median and dark fraction
can differ widely in distinct count and entropy, so these are not
re-encodings of the dead streams. They are also transcription-
immune: no emoji row is read. If a quantized distinct/entropy
stream (or a 32-byte window of it) is k, d or c, the z-free
oracles fire (x(kG) mod n == r; compressed dG == target;
c*R == Q, R = (r, even y), Q = target point).

  * stdlib PNG decode + seat 016 geometry copied from the proven
    078/098 extraction (chunk walk + CRC, zlib inflate, SWAR
    unfilter, colour types 0/2/3/4/6, bit depths 8/16, Adam7;
    sha256 cross-checked; stride-2 foreground, coin disc excluded,
    phyllo_sqrt refit both signs, nearest-centre assignment
    within 100 px). Covered cells (area >= 20 sampled px) are
    expected at 252/256 as in 078/098; all 256 positions are kept
    in every stream (never dropped or reindexed), empty cells
    read raw 0 and low-area cells keep measured values, both
    listed by position -- see FINDINGS for the 252/256 handling;
  * per-cell exact 256-bin Rec.709 luminance histogram over
    assigned foreground pixels, giving distinct-grey count D and
    histogram entropy H bits (precomputed via a count cache:
    H = log2(area) - sum(c*log2(c))/area over nonzero bins), plus
    two area-shape normalizations, density D/area and normalized
    entropy H/log2(D), as labelled controls for the area confound
    (D <= area and H <= log2(area) mechanically);
  * 12 pre-registered byte scales: distinct raw (clamped),
    distinct scaled x255/256, distinct rank, distinct min-max,
    distinct inverted; entropy x32 round, entropy x32 floor,
    entropy rank, entropy min-max, entropy inverted; density
    rank, normalized-entropy rank;
  * census FIRST (raw spread/quartiles/arm split/sel9 aggregate,
    covered-only repeats, area correlations, saturation counts,
    per-stream distinct/entropy/top values, scale agreement), so
    a negative also measures channel capacity and the area
    confound, then candidates: orders draw asc/desc, arm A asc,
    arm B asc, sel9 s-order/asc/desc; every contiguous 32-byte
    window both endianesses plus exact forms; 16,632 generated,
    unique <= 16,632 by construction, exactly 2 oracle
    multiplications per unique scalar (against G for k/d,
    against R for c).

A hit prints HIT + coarse family + role only -- never the scalar,
never a raw stream. Pure stdlib, deterministic, exit 0 on a clean
negative. No local execution: CI is the judge.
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


SOURCE_NAMES = (
    "distinct_raw", "distinct_scaled", "distinct_rank",
    "distinct_minmax", "distinct_inv",
    "entropy_x32_round", "entropy_x32_floor", "entropy_rank",
    "entropy_minmax", "entropy_inv",
    "density_rank", "norm_entropy_rank",
)


def _round_half_up(value):
    return int(math.floor(value + 0.5))


def _clamp_byte(value):
    return 0 if value < 0 else 255 if value > 255 else value


def _entropy_bits(hist, area, cache):
    """Shannon entropy (bits) of the 256-bin histogram.

    H = log2(area) - sum(c * log2(c)) / area over nonzero bins c;
    the cache memoizes c*log2(c) by count, so the whole seat costs
    at most one log per distinct bin count, not per bin per cell.
    Empty cell: 0.0 by stated convention.
    """
    if area <= 0:
        return 0.0
    total = 0.0
    for count in hist:
        if count:
            term = cache.get(count)
            if term is None:
                term = count * math.log2(count)
                cache[count] = term
            total += term
    return math.log2(area) - total / area


def _synthetic_controls():
    """Construction-exact anchors for D/H, asserted before use."""
    cache = {}
    one_bin = [0] * 256
    one_bin[77] = 500
    assert sum(1 for c in one_bin if c) == 1
    assert abs(_entropy_bits(one_bin, 500, cache)) < 1e-12
    four_bin = [0] * 256
    for v in (0, 85, 170, 255):
        four_bin[v] = 250
    assert sum(1 for c in four_bin if c) == 4
    assert abs(_entropy_bits(four_bin, 1000, cache) - 2.0) < 1e-12
    assert _entropy_bits([0] * 256, 0, cache) == 0.0
    print("CONTROL synthetic distinct/entropy anchors ok "
          "(1 bin -> D=1 H=0; uniform 4 bins -> D=4 H=2; "
          "empty -> D=0 H=0)")


def _rank_bytes(raw, nonempty):
    """Rank scaled to 0..255 over nonempty cells, ties by cell
    index; empty cells read 0 (colliding with the lowest rank,
    stated convention)."""
    out = [0] * 256
    ranked = sorted(nonempty, key=lambda n: (raw[n], n))
    if len(ranked) > 1:
        for rank, n in enumerate(ranked):
            out[n] = _round_half_up(rank * 255.0 / (len(ranked) - 1))
    return out


def _minmax_bytes(raw, nonempty):
    """Min-max scaled to 0..255 (round-half-up) over nonempty
    cells; empty cells read 0 and are excluded from the range.
    Returns (bytes, lo, hi); a flat series reads all-zero."""
    vals = [raw[n] for n in nonempty]
    lo = min(vals) if vals else 0.0
    hi = max(vals) if vals else 0.0
    out = [0] * 256
    if hi > lo:
        for n in nonempty:
            out[n] = _clamp_byte(
                _round_half_up((raw[n] - lo) * 255.0 / (hi - lo)))
    return out, lo, hi


def derive_streams(cells):
    """Per-cell distinct-grey D, entropy H and normalizations.

    All 256 positions are retained in every stream. Empty cells
    (area 0): D=0, H=0.0, density=0.0, normalized entropy=0.0 by
    stated convention, so raw/scaled/rank/min-max read 0 and the
    inverted scales read 255; empty cells are excluded from
    ranking and from min-max ranges. Low-area cells (nonempty,
    area < AREA_MIN) keep their measured values and are listed;
    their D/H are mechanically capped (D <= area,
    H <= log2(area)), which the census exposes rather than hides.
    Covered cells (area >= AREA_MIN) are expected at 252/256.
    """
    raw_distinct = []
    raw_entropy = []
    raw_density = []
    raw_norm = []
    areas = []
    diag = {"empty": [], "low_area": [], "covered": [],
            "global_hist": [0] * 256}
    cache = {}
    for cell in cells:
        n = cell["n"]
        area = cell["area"]
        hist = cell["hist"]
        for v in range(256):
            diag["global_hist"][v] += hist[v]
        areas.append(area)
        if area == 0:
            diag["empty"].append(n)
            raw_distinct.append(0)
            raw_entropy.append(0.0)
            raw_density.append(0.0)
            raw_norm.append(0.0)
            continue
        if area < AREA_MIN:
            diag["low_area"].append(n)
        else:
            diag["covered"].append(n)
        distinct = sum(1 for c in hist if c)
        entropy = _entropy_bits(hist, area, cache)
        assert 1 <= distinct <= min(256, area), "distinct bound"
        assert -1e-9 <= entropy <= 8.0 + 1e-9, "entropy bound"
        assert entropy <= math.log2(min(256, area)) + 1e-9, \
            "entropy area cap"
        norm = entropy / math.log2(distinct) if distinct > 1 else 0.0
        assert -1e-9 <= norm <= 1.0 + 1e-9, "normalized entropy bound"
        raw_distinct.append(distinct)
        raw_entropy.append(entropy)
        raw_density.append(distinct / float(area))
        raw_norm.append(min(1.0, max(0.0, norm)))
    nonempty = [n for n in range(256) if cells[n]["area"] > 0]
    diag["nonempty"] = nonempty
    diag["areas"] = areas
    diag["raw"] = {
        "distinct": [float(v) for v in raw_distinct],
        "entropy": list(raw_entropy),
        "density": list(raw_density),
        "norm_entropy": list(raw_norm),
        "area": [float(v) for v in areas],
    }
    distinct_minmax, d_lo, d_hi = _minmax_bytes(
        diag["raw"]["distinct"], nonempty)
    entropy_minmax, h_lo, h_hi = _minmax_bytes(raw_entropy, nonempty)
    diag["distinct_range"] = (d_lo, d_hi)
    diag["entropy_range"] = (h_lo, h_hi)
    streams = {
        "distinct_raw": [_clamp_byte(v) for v in raw_distinct],
        "distinct_scaled": [
            _clamp_byte(_round_half_up(v * 255.0 / 256.0))
            for v in raw_distinct],
        "distinct_rank": _rank_bytes(diag["raw"]["distinct"], nonempty),
        "distinct_minmax": distinct_minmax,
        "distinct_inv": [255 - _clamp_byte(v) for v in raw_distinct],
        "entropy_x32_round": [
            _clamp_byte(_round_half_up(v * 32.0))
            for v in raw_entropy],
        "entropy_x32_floor": [
            _clamp_byte(int(math.floor(v * 32.0)))
            for v in raw_entropy],
        "entropy_rank": _rank_bytes(raw_entropy, nonempty),
        "entropy_minmax": entropy_minmax,
        "entropy_inv": [
            255 - _clamp_byte(_round_half_up(v * 32.0))
            for v in raw_entropy],
        "density_rank": _rank_bytes(raw_density, nonempty),
        "norm_entropy_rank": _rank_bytes(raw_norm, nonempty),
    }
    return streams, diag


def _pearson(xs, ys):
    """Pearson correlation; nan when either side is flat."""
    n = len(xs)
    if n < 2:
        return float("nan")
    mx = sum(xs) / n
    my = sum(ys) / n
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    sxx = sum((x - mx) ** 2 for x in xs)
    syy = sum((y - my) ** 2 for y in ys)
    if sxx <= 0.0 or syy <= 0.0:
        return float("nan")
    return sxy / math.sqrt(sxx * syy)


def _dist_line(label, raw, indices):
    """Census line: spread/quartiles/arm split/sel9 aggregate.
    Aggregates only -- never the raw stream."""
    vals = sorted(raw[n] for n in indices)
    if not vals:
        print("DIST %s n=0" % label)
        return
    avg = sum(vals) / len(vals)
    sd = math.sqrt(sum((v - avg) ** 2 for v in vals) / len(vals))
    arm_a = [raw[n] for n in indices if n % 2 == 0]
    arm_b = [raw[n] for n in indices if n % 2 == 1]
    sel9 = [raw[n] for n in SEL9_ASC if n in set(indices)]
    print("DIST %s n=%d min=%.4f p25=%.4f median=%.4f p75=%.4f "
          "max=%.4f mean=%.4f sd=%.4f distinct_3dp=%d "
          "armA_mean=%.4f armB_mean=%.4f sel9_n=%d sel9_mean=%.4f "
          "sel9_min=%.4f sel9_max=%.4f"
          % (label, len(vals), vals[0], vals[len(vals) // 4],
             vals[len(vals) // 2], vals[(3 * len(vals)) // 4],
             vals[-1], avg, sd,
             len(set(round(v, 3) for v in vals)),
             sum(arm_a) / len(arm_a) if arm_a else float("nan"),
             sum(arm_b) / len(arm_b) if arm_b else float("nan"),
             len(sel9),
             sum(sel9) / len(sel9) if sel9 else float("nan"),
             min(sel9) if sel9 else float("nan"),
             max(sel9) if sel9 else float("nan")))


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
        self.first_family = {}  # scalar -> first coarse family

    def add_scalar(self, scalar, family):
        self.generated += 1
        stats = self.family.setdefault(family, [0, 0])
        stats[0] += 1
        if not (1 <= scalar < oracle.N):
            self.invalid += 1
            return
        if scalar not in self.seen:
            self.seen.add(scalar)
            self.first_family[scalar] = family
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
    """Draw/arm orders (length 256 or 128) + sel9 orders (length 9).

    Arm-desc and arm-concatenation (A+B / B+A) orders are
    deliberately omitted to keep the unique count bounded, as in
    seat 098; that is the stated residual gap. Draw-desc is the
    reversed interleaving, not a contiguous arm-desc stream.
    """
    arm_a = [values[n] for n in range(0, 256, 2)]
    arm_b = [values[n] for n in range(1, 256, 2)]
    long_orders = [
        list(values),                       # draw asc (in-out)
        list(reversed(values)),             # draw desc (out-in)
        arm_a,                              # arm A asc
        arm_b,                              # arm B asc
    ]
    sel9_orders = [
        [values[n] for n in SEL9_S_ORDER],
        [values[n] for n in SEL9_ASC],
        [values[n] for n in reversed(SEL9_ASC)],
    ]
    return long_orders, sel9_orders


def family_of(source_name):
    if source_name.startswith("distinct"):
        return "distinct"
    if source_name.startswith("entropy"):
        return "entropy"
    return "normalized"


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
    # c role anchors: R = (r, even y) for recid 0, Q = target.
    r_point = oracle.decompress(bytes([2]) + r_value.to_bytes(32, "big"))
    q_point = oracle.decompress(oracle.TARGET_PUBKEY)
    assert r_point[0] == r_value and r_point[1] % 2 == 0, "R anchor"
    assert oracle.compress(q_point) == oracle.TARGET_PUBKEY, "Q anchor"
    assert oracle.mul_jac(1, r_point) == r_point, "mul_jac R control"
    print("CONTROL c_role R_x_eq_r=True R_even_y=True "
          "Q_roundtrip=True test=c*R_eq_Q")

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
              "(sign -1, 252 covered expected); downstream "
              "numbers are extraction-suspect")

    # Controls: geometry coverage (above), centroid residual scale,
    # sel9 derivation/coverage, and H (community point) on-curve.
    residuals = []
    for cell in cells:
        if cell["area"] >= AREA_MIN:
            cx = cell["sumx"] / cell["area"]
            cy = cell["sumy"] / cell["area"]
            px, py = centers[cell["n"]]
            residuals.append(math.hypot(cx - px, cy - py))
    residuals.sort()
    print("CONTROL geometry covered_area>=%d=%d/256 residual_px "
          "median=%.2f p90=%.2f max=%.2f"
          % (AREA_MIN, covered,
             residuals[len(residuals) // 2] if residuals else float("nan"),
             residuals[int(0.9 * (len(residuals) - 1))]
             if residuals else float("nan"),
             residuals[-1] if residuals else float("nan")))
    h_raw = bytes.fromhex(oracle.PUZZLE["community_point_claim"])
    h_point = oracle.decompress(h_raw)
    print("CONTROL H_on_curve=%s H_prefix=%02x sel9_all_arm_A=%s "
          "sel9_cells_covered=%d/9"
          % (oracle.compress(h_point) == h_raw, h_raw[0],
             all(n % 2 == 0 for n in SEL9_ASC),
             sum(1 for n in SEL9_ASC
                 if cells[n]["area"] >= AREA_MIN)))

    _synthetic_controls()
    streams, diag = derive_streams(cells)
    nonempty = diag["nonempty"]
    covered_cells = diag["covered"]
    uncovered = sorted(diag["empty"] + diag["low_area"])
    print("CELLS covered_area>=%d=%d/256 expected=252 nonempty=%d "
          "empty_area0=%d positions=%s low_area<%d=%d positions=%s "
          "uncovered=%d positions=%s max_area=%d"
          % (AREA_MIN, len(covered_cells), len(nonempty),
             len(diag["empty"]), diag["empty"],
             AREA_MIN, len(diag["low_area"]), diag["low_area"],
             len(uncovered), uncovered,
             max(diag["areas"]) if diag["areas"] else 0))
    if len(covered_cells) != 252:
        print("DIAGNOSTIC covered cells %d != 252 (078/098 value); "
              "all 256 positions still retained, no reindexing"
              % len(covered_cells))

    # Census first: capacity and the area confound are measured
    # before any candidate is generated.
    for label in ("area", "distinct", "entropy", "density",
                  "norm_entropy"):
        _dist_line(label, diag["raw"][label], nonempty)
        _dist_line(label + "_covered", diag["raw"][label],
                   covered_cells)
    print("DIST scaled_ranges distinct=(%.4f,%.4f) "
          "entropy=(%.4f,%.4f)"
          % (diag["distinct_range"][0], diag["distinct_range"][1],
             diag["entropy_range"][0], diag["entropy_range"][1]))
    for scope, indices in (("nonempty", nonempty),
                           ("covered", covered_cells)):
        raw = diag["raw"]
        print("CORR scope=%s n=%d distinct_vs_area=%.4f "
              "entropy_vs_area=%.4f distinct_vs_entropy=%.4f "
              "density_vs_area=%.4f norm_entropy_vs_area=%.4f"
              % (scope, len(indices),
                 _pearson([raw["distinct"][n] for n in indices],
                          [raw["area"][n] for n in indices]),
                 _pearson([raw["entropy"][n] for n in indices],
                          [raw["area"][n] for n in indices]),
                 _pearson([raw["distinct"][n] for n in indices],
                          [raw["entropy"][n] for n in indices]),
                 _pearson([raw["density"][n] for n in indices],
                          [raw["area"][n] for n in indices]),
                 _pearson([raw["norm_entropy"][n] for n in indices],
                          [raw["area"][n] for n in indices])))
    raw_d = diag["raw"]["distinct"]
    raw_h = diag["raw"]["entropy"]
    print("SATURATION distinct_eq0=%d distinct_ge255=%d "
          "distinct_eq_area=%d entropy_eq0=%d entropy_ge7p5=%d "
          "entropy_lt1=%d norm_entropy_eq0=%d"
          % (sum(1 for n in range(256) if raw_d[n] == 0),
             sum(1 for n in range(256) if raw_d[n] >= 255),
             sum(1 for n in nonempty
                 if raw_d[n] == diag["areas"][n]),
             sum(1 for n in range(256) if raw_h[n] == 0.0),
             sum(1 for n in range(256) if raw_h[n] >= 7.5),
             sum(1 for n in nonempty if raw_h[n] < 1.0),
             sum(1 for n in range(256)
                 if diag["raw"]["norm_entropy"][n] == 0.0)))
    global_hist = diag["global_hist"]
    global_top = sorted(((v, c) for v, c in enumerate(global_hist) if c),
                        key=lambda kv: (-kv[1], kv[0]))[:10]
    print("CENSUS global_assigned_fg sampled_px=%d distinct_grey=%d "
          "top=%s" % (sum(global_hist),
                      sum(1 for c in global_hist if c), global_top))
    for name in SOURCE_NAMES:
        assert len(streams[name]) == 256, "stream length"
        assert all(0 <= v <= 255 for v in streams[name]), "byte range"
        census(name, streams[name])
    for left, right in (("distinct_raw", "distinct_scaled"),
                        ("distinct_raw", "distinct_rank"),
                        ("distinct_rank", "entropy_rank"),
                        ("entropy_x32_round", "entropy_x32_floor"),
                        ("entropy_x32_round", "entropy_rank"),
                        ("density_rank", "norm_entropy_rank")):
        agree = sum(1 for a, b in zip(streams[left], streams[right])
                    if a == b)
        print("AGREE %s_eq_%s=%d/256" % (left, right, agree))

    cand = Candidates(s_bytes)
    for name in SOURCE_NAMES:
        family = family_of(name)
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

    # Exact by construction: 12 sources x [windows
    # (225+225+97+97) x 2 endianesses = 1,288 + 7 sequences x
    # (12 exact forms + 2 whole) = 98] = 12 x 1,386 = 16,632
    # generated; unique is therefore <= 16,632 (< ~20k cap) and
    # oracle multiplications are exactly 2 x unique.
    assert cand.generated == 16632, \
        "generated count drift: %d" % cand.generated
    assert len(cand.seen) <= 16632, "unique bound"
    for family in sorted(cand.family):
        gen, uniq = cand.family[family]
        print("FAMILY %s generated=%d unique_new=%d" % (family, gen, uniq))

    hits_k = 0
    hits_d = 0
    hits_c = 0
    oracle_muls = 0
    for scalar in cand.seen:
        point_g = oracle.mul_jac(scalar)
        oracle_muls += 1
        if point_g is not None:
            if point_g[0] % oracle.N == r_value:
                hits_k += 1
                print("HIT family=%s role=k"
                      % cand.first_family[scalar])
            if oracle.compress(point_g) == oracle.TARGET_PUBKEY:
                hits_d += 1
                print("HIT family=%s role=d"
                      % cand.first_family[scalar])
        point_r = oracle.mul_jac(scalar, r_point)
        oracle_muls += 1
        if point_r is not None and point_r == q_point:
            hits_c += 1
            print("HIT family=%s role=c"
                  % cand.first_family[scalar])
    assert oracle_muls == 2 * len(cand.seen), "oracle mul count"
    hits = hits_k + hits_d + hits_c
    print("CANDIDATES attempts=%d unique=%d invalid=%d hits_k=%d "
          "hits_d=%d hits_c=%d oracle_muls=%d elapsed=%.2fs"
          % (cand.generated, len(cand.seen), cand.invalid, hits_k,
             hits_d, hits_c, oracle_muls, elapsed()))
    print("SUMMARY cells_covered=%d/256 cells_nonempty=%d "
          "generated=%d unique=%d hits=%d elapsed=%.2fs"
          % (covered, len(nonempty), cand.generated, len(cand.seen),
             hits, elapsed()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
