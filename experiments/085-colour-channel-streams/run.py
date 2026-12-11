#!/usr/bin/env python3
"""Seat 085 -- Per-channel colour mean streams (CI only).

Batch 09, seat 080 ranking #5. The grey lanes are dead in every
tested reading (016 mean grey vs tone, 046 modal/centre/median/
min/max grey streams, 078 mean grey luminance stream: 21,624
generated / 10,444 unique, hits=0), but colour itself was never
window-read as data: seat 016 measured per-cell mean RGB and mean
saturation as a census only, and no seat has read per-cell R, G, B
or A channel means, saturation, or hue as candidate byte streams.
Colour channels are a distinct measured quantity from every grey
lane -- if the glyphs are not perfectly grey, the channel split
(or the alpha channel, or hue) is exactly where a planted byte
could hide while every luminance reading stays clean. This seat:

  * stdlib PNG decode + seat 016 geometry (sqrt phyllotaxis refit,
    stride-2 foreground, coin disc excluded, nearest-centre
    assignment within 100 px), reimplemented from the proven
    016/046/078 extraction (SWAR unfilter; all 2048 scanlines are
    filter type 2 per 063/069, so decode is the fast Up path);
  * an alpha census and a per-channel census over ALL pixels,
    printed first (before mask, fit, or any candidate), so the
    capacity of the alpha/colour channels is measured before a
    single scalar is generated;
  * per-cell means over assigned foreground pixels: mean R, G, B,
    A; mean per-pixel saturation (max-min); saturation of the mean
    colour (max-min of mean RGB); hue of the mean colour; mean
    per-pixel HSV saturation (255*(max-min)/max);
  * 16 quantized byte sources: each channel mean floor / round-
    half-up / min-max-scaled-round (12), plus scaled saturation
    (per-pixel and of-mean), hue byte (floor(deg*256/360)), and
    scaled HSV saturation (4). Quantization variants are counted
    in the generated total and deduplicated before any multiply;
  * orders: draw asc/desc (reverse), arm A asc/desc, arm B
    asc/desc, plus sel9 s-order/asc/desc; every contiguous
    32-byte window in both endianesses plus exact byte forms,
    each unique scalar checked once with mul_jac as k
    (x(k*G) mod n == r, z-free) and as d (compressed d*G ==
    target pubkey). Reverse-order windows duplicate the forward
    windows with endianesses swapped, so dedupe (not generation)
    is what bounds the multiply count;
  * distribution/channel censuses (raw quantity spread, arm and
    sel9 aggregates, channel-difference and agreement counts,
    hue-defined cell counts, per-source distinct/entropy) so a
    negative also measures how much information colour could
    carry at all. Controls: geometry coverage, sel9 derivation/
    coverage, H on-curve.

A hit prints HIT + count only -- never the scalar, never a raw
stream, never its construction label. Pure stdlib, deterministic,
exit 0 on a clean negative. No local execution: CI is the judge.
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



# ------------------------------------------------- alpha / channel census
# Printed first in main(), before mask/fit/candidates: the capacity
# question (is alpha constant? are R=G=B everywhere?) is answered
# before any scalar exists. Full-resolution, all pixels, exact
# counters over channel slices (Counter/sum over bytes are C loops;
# the R=G=B test is a big-int XOR zero-byte count per row).

def global_census(rows, width, height):
    counters = [Counter() for _c in range(4)]
    sums = [0, 0, 0, 0]
    grey_equal = 0
    for row in rows:
        parts = [row[c::4] for c in range(4)]
        for c in range(4):
            counters[c].update(parts[c])
            sums[c] += sum(parts[c])
        r_int = int.from_bytes(parts[0], "little")
        diff = (r_int ^ int.from_bytes(parts[1], "little")) | \
            (r_int ^ int.from_bytes(parts[2], "little"))
        grey_equal += Counter(
            diff.to_bytes(width, "little")).get(0, 0)
    total = width * height
    alpha = counters[3]
    alpha_top = sorted(alpha.items(),
                       key=lambda kv: (-kv[1], kv[0]))[:10]
    print("ALPHA_CENSUS total_px=%d distinct=%d mean=%.4f min=%d "
          "max=%d zero=%d lt128=%d mid128_254=%d full255=%d top=%s"
          % (total, len(alpha), sums[3] / total if total else 0.0,
             min(alpha) if alpha else -1,
             max(alpha) if alpha else -1,
             alpha.get(0, 0),
             sum(n for v, n in alpha.items() if v < 128),
             sum(n for v, n in alpha.items() if 128 <= v < 255),
             alpha.get(255, 0), alpha_top))
    for c, name in enumerate(("R", "G", "B", "A")):
        counts = counters[c]
        top = sorted(counts.items(),
                     key=lambda kv: (-kv[1], kv[0]))[:5]
        print("CHANNEL_CENSUS channel=%s distinct=%d mean=%.4f "
              "min=%d max=%d zero=%d full255=%d top=%s"
              % (name, len(counts),
                 sums[c] / total if total else 0.0,
                 min(counts) if counts else -1,
                 max(counts) if counts else -1,
                 counts.get(0, 0), counts.get(255, 0), top))
    print("CHANNEL_CENSUS grey_rgb_equal_px=%d frac=%.6f "
          "(1.0 would mean colour carries nothing beyond grey "
          "outside the coin/background split)"
          % (grey_equal, grey_equal / total if total else 0.0))
    return grey_equal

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
    coin disc excluded, >100 px from every center unassigned).
    Per-cell channel sums R/G/B/A plus per-pixel saturation sums
    (this seat's addition; seat 078 summed luminance instead)."""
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

    cells = [{"n": n, "area": 0, "sumx": 0, "sumy": 0,
              "sumr": 0, "sumg": 0, "sumb": 0, "suma": 0,
              "sumsat": 0, "sumhsv": 0} for n in range(256)]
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
        r, g, b, a = row[i], row[i + 1], row[i + 2], row[i + 3]
        mx = max(r, g, b)
        mn = min(r, g, b)
        cell = cells[n]
        cell["area"] += 1
        cell["sumx"] += x
        cell["sumy"] += y
        cell["sumr"] += r
        cell["sumg"] += g
        cell["sumb"] += b
        cell["suma"] += a
        cell["sumsat"] += mx - mn
        cell["sumhsv"] += (255 * (mx - mn) // mx) if mx else 0
    return cells, coin_pixels, unassigned


SOURCE_NAMES = (
    "meanR_floor", "meanR_round", "meanR_scaled",
    "meanG_floor", "meanG_round", "meanG_scaled",
    "meanB_floor", "meanB_round", "meanB_scaled",
    "meanA_floor", "meanA_round", "meanA_scaled",
    "sat_px_scaled", "sat_of_mean_scaled",
    "hue_of_mean", "hsv_sat_px_scaled",
)

RAW_NAMES = (
    "meanR", "meanG", "meanB", "meanA",
    "sat_px", "sat_of_mean", "hsv_sat_px", "hue_deg",
)


def _round_half_up(value):
    return int(math.floor(value + 0.5))


def _clamp_byte(value):
    return 0 if value < 0 else 255 if value > 255 else value


def _hue_degrees(r, g, b):
    """HSV hue of a colour, degrees in [0, 360). Caller ensures
    max != min (hue is undefined for exact grey)."""
    mx = max(r, g, b)
    delta = mx - min(r, g, b)
    if mx == r:
        return (60.0 * ((g - b) / delta)) % 360.0
    if mx == g:
        return 60.0 * ((b - r) / delta) + 120.0
    return 60.0 * ((r - g) / delta) + 240.0


def derive_streams(cells):
    """Per-cell channel/saturation/hue means, quantized to bytes.

    Means are over assigned stride-2 foreground pixels (coin disc
    excluded), so meanA is truncated by the foreground rule
    (alpha >= 128, plus the background-distance rule when it
    applies) -- the global ALPHA_CENSUS printed first is the
    untruncated reference. Empty cells (area 0): raw quantities
    read 0.0 by stated convention, floor/round/hue read 0, and
    scaled sources read 0 and are excluded from the min-max
    range. Low-area cells (< AREA_MIN) keep measured values and
    are listed by position. Hue is the hue OF THE MEAN COLOUR
    (not a circular mean of per-pixel hues, which is undefined
    for the near-grey pixels that dominate); cells whose mean
    colour is exact grey read hue byte 0 and are counted.
    """
    raw = dict((name, [0.0] * 256) for name in RAW_NAMES)
    diag = {"empty": [], "low_area": []}
    for cell in cells:
        n = cell["n"]
        area = cell["area"]
        if area == 0:
            diag["empty"].append(n)
            continue
        if area < AREA_MIN:
            diag["low_area"].append(n)
        mean_r = cell["sumr"] / area
        mean_g = cell["sumg"] / area
        mean_b = cell["sumb"] / area
        raw["meanR"][n] = mean_r
        raw["meanG"][n] = mean_g
        raw["meanB"][n] = mean_b
        raw["meanA"][n] = cell["suma"] / area
        raw["sat_px"][n] = cell["sumsat"] / area
        raw["hsv_sat_px"][n] = cell["sumhsv"] / area
        sat_mean = max(mean_r, mean_g, mean_b) - \
            min(mean_r, mean_g, mean_b)
        raw["sat_of_mean"][n] = sat_mean
        raw["hue_deg"][n] = _hue_degrees(mean_r, mean_g, mean_b) \
            if sat_mean > 0.0 else 0.0
    nonempty = [n for n in range(256) if cells[n]["area"] > 0]
    diag["nonempty"] = nonempty
    diag["raw"] = raw

    def scaled(values):
        vals = [values[n] for n in nonempty]
        lo = min(vals) if vals else 0.0
        hi = max(vals) if vals else 0.0
        out = [0] * 256
        if hi > lo:
            for n in nonempty:
                q = (values[n] - lo) * 255.0 / (hi - lo)
                out[n] = _clamp_byte(_round_half_up(q))
        return out, lo, hi

    streams = {}
    ranges = {}
    for ch in ("R", "G", "B", "A"):
        values = raw["mean" + ch]
        streams["mean%s_floor" % ch] = [
            _clamp_byte(int(math.floor(v))) for v in values]
        streams["mean%s_round" % ch] = [
            _clamp_byte(_round_half_up(v)) for v in values]
        scaled_out, lo, hi = scaled(values)
        streams["mean%s_scaled" % ch] = scaled_out
        ranges["mean" + ch] = (lo, hi)
    for source, raw_name in (("sat_px_scaled", "sat_px"),
                             ("sat_of_mean_scaled", "sat_of_mean"),
                             ("hsv_sat_px_scaled", "hsv_sat_px")):
        scaled_out, lo, hi = scaled(raw[raw_name])
        streams[source] = scaled_out
        ranges[raw_name] = (lo, hi)
    hue_byte = [0] * 256
    for n in nonempty:
        if raw["sat_of_mean"][n] > 0.0:
            hue_byte[n] = int(raw["hue_deg"][n] * 256.0 / 360.0) % 256
    streams["hue_of_mean"] = hue_byte
    diag["ranges"] = ranges
    # Reorder to the declared source order (dict order is the
    # generation order, kept deterministic and readable).
    streams = dict((name, streams[name]) for name in SOURCE_NAMES)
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
    rows, width, height = decode_png(PNG_PATH)
    # Alpha + channel census FIRST, before mask/fit/candidates.
    global_census(rows, width, height)

    header, r_value, s_value = oracle.decode_signature()
    s_bytes = s_value.to_bytes((s_value.bit_length() + 7) // 8, "big")
    assert header == 39, "signature header"
    assert len(s_bytes) == 9, "s significant byte count"
    assert tuple(b - 1 for b in s_bytes) == SEL9_S_ORDER, "sel9 s order"
    assert oracle.mul_jac(1) == oracle.G, "mul_jac generator control"
    print("SIG header=%d r_bits=%d s_significant_bytes=%d "
          "sel9_all_arm_A=%s"
          % (header, r_value.bit_length(), len(s_bytes),
             all(n % 2 == 0 for n in SEL9_ASC)))

    mask, mw, mh, fg = build_mask(rows, width, height)
    if len(fg) < 1000:
        print("DIAGNOSTIC too few foreground pixels (%d). "
              "generated=0 unique=0 hits=0" % len(fg))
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
          % (cfg["sign"], cfg["scale"],
             math.degrees(cfg["theta0"]) % 360.0,
             cfg["cx"], cfg["cy"], cfg["p1"], AREA_MIN, covered,
             coin_px, unassigned, elapsed()))
    if cfg["sign"] != -1 or covered < 200:
        print("DIAGNOSTIC geometry diverged from seat 016 "
              "(sign -1, ~240-252 covered expected); downstream "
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

    streams, diag = derive_streams(cells)
    nonempty = diag["nonempty"]
    raw = diag["raw"]
    print("CELLS nonempty=%d empty_area0=%d positions=%s "
          "low_area<%d=%d positions=%s"
          % (len(nonempty), len(diag["empty"]), diag["empty"],
             AREA_MIN, len(diag["low_area"]), diag["low_area"]))
    for label in RAW_NAMES:
        values = raw[label]
        vals = sorted(values[n] for n in nonempty)
        if not vals:
            continue
        avg = sum(vals) / len(vals)
        sd = math.sqrt(sum((v - avg) ** 2 for v in vals) / len(vals))
        arm_a = [values[n] for n in nonempty if n % 2 == 0]
        arm_b = [values[n] for n in nonempty if n % 2 == 1]
        sel9 = [values[n] for n in SEL9_ASC if cells[n]["area"] > 0]
        print("DIST %s n=%d min=%.3f p25=%.3f median=%.3f "
              "p75=%.3f max=%.3f mean=%.3f sd=%.3f "
              "distinct_2dp=%d armA_mean=%.3f armB_mean=%.3f "
              "sel9_n=%d sel9_mean=%.3f sel9_min=%.3f "
              "sel9_max=%.3f"
              % (label, len(vals), vals[0],
                 vals[len(vals) // 4], vals[len(vals) // 2],
                 vals[(3 * len(vals)) // 4], vals[-1], avg, sd,
                 len(set(round(v, 2) for v in vals)),
                 sum(arm_a) / len(arm_a) if arm_a else float("nan"),
                 sum(arm_b) / len(arm_b) if arm_b else float("nan"),
                 len(sel9),
                 sum(sel9) / len(sel9) if sel9 else float("nan"),
                 min(sel9) if sel9 else float("nan"),
                 max(sel9) if sel9 else float("nan")))
    print("DIST scaled_ranges %s"
          % " ".join("%s=(%.3f,%.3f)" % (name, lo, hi)
                     for name, (lo, hi) in sorted(diag["ranges"].items())))
    sat_mean = raw["sat_of_mean"]
    print("COLOUR_CENSUS cells_sat_of_mean_eq0=%d lt0.5=%d lt1=%d "
          "lt2=%d ge10=%d of_nonempty=%d hue_byte_distinct=%d "
          "(hue is noise-dominated where sat_of_mean is tiny; "
          "the thresholds say how many cells that is)"
          % (sum(1 for n in nonempty if sat_mean[n] == 0.0),
             sum(1 for n in nonempty if sat_mean[n] < 0.5),
             sum(1 for n in nonempty if sat_mean[n] < 1.0),
             sum(1 for n in nonempty if sat_mean[n] < 2.0),
             sum(1 for n in nonempty if sat_mean[n] >= 10.0),
             len(nonempty), len(set(streams["hue_of_mean"]))))
    if nonempty:
        print("COLOUR_CENSUS mean_channel_diffs R-G=%.4f G-B=%.4f "
              "R-B=%.4f mean_abs_R-G=%.4f mean_abs_G-B=%.4f "
              "mean_abs_R-B=%.4f"
              % (sum(raw["meanR"][n] - raw["meanG"][n]
                     for n in nonempty) / len(nonempty),
                 sum(raw["meanG"][n] - raw["meanB"][n]
                     for n in nonempty) / len(nonempty),
                 sum(raw["meanR"][n] - raw["meanB"][n]
                     for n in nonempty) / len(nonempty),
                 sum(abs(raw["meanR"][n] - raw["meanG"][n])
                     for n in nonempty) / len(nonempty),
                 sum(abs(raw["meanG"][n] - raw["meanB"][n])
                     for n in nonempty) / len(nonempty),
                 sum(abs(raw["meanR"][n] - raw["meanB"][n])
                     for n in nonempty) / len(nonempty)))
    for name in SOURCE_NAMES:
        assert len(streams[name]) == 256, "stream length"
        assert all(0 <= v <= 255 for v in streams[name]), "byte range"
        census(name, streams[name])
    for left, right in (("meanR_round", "meanG_round"),
                        ("meanG_round", "meanB_round"),
                        ("meanR_round", "meanB_round"),
                        ("meanR_floor", "meanR_round"),
                        ("meanG_floor", "meanG_round"),
                        ("meanB_floor", "meanB_round"),
                        ("meanA_floor", "meanA_round"),
                        ("meanR_scaled", "meanG_scaled"),
                        ("meanG_scaled", "meanB_scaled")):
        agree = sum(1 for a, b in zip(streams[left], streams[right])
                    if a == b)
        print("AGREE %s_eq_%s=%d/256" % (left, right, agree))

    cand = Candidates(s_bytes)
    for name in SOURCE_NAMES:
        if name.startswith(("sat_", "hue_", "hsv_")):
            family = "sat_hue"
        elif name.endswith("_scaled"):
            family = "channel_scaled"
        elif name.endswith("_floor"):
            family = "channel_floor"
        else:
            family = "channel_round"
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

    # Exact by construction: 16 sources x [windows (2x225 + 4x97)
    # x 2 endianesses = 1,676 + 9 sequences x (12 exact forms + 2
    # whole) = 126] = 16 x 1,802 = 28,832 generated. Every
    # reverse-order window is a forward window byte-reversed, so
    # its BE/LE scalars duplicate the forward window's LE/BE:
    # distinct window scalars per source are at most
    # (225 + 97 + 97) x 2 = 838, plus at most 126 exact-form
    # scalars. The unique count (the mul_jac count, deduplicated
    # before multiplying) is therefore at most 16 x 964 = 15,424
    # by construction, before any floor/round/scaled overlap.
    assert cand.generated == 28832, \
        "generated count drift: %d" % cand.generated
    assert len(cand.seen) <= 15424, "unique bound"
    for family in sorted(cand.family):
        gen, uniq = cand.family[family]
        print("FAMILY %s generated=%d unique_new=%d" % (family, gen, uniq))

    hits_k = 0
    hits_d = 0
    for scalar in sorted(cand.seen):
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
    print("CANDIDATES generated=%d unique=%d invalid=%d hits_k=%d "
          "hits_d=%d elapsed=%.2fs"
          % (cand.generated, len(cand.seen), cand.invalid, hits_k,
             hits_d, elapsed()))
    print("SUMMARY cells_covered=%d/256 cells_nonempty=%d "
          "generated=%d unique=%d hits=%d elapsed=%.2fs"
          % (covered, len(nonempty), cand.generated, len(cand.seen),
             hits, elapsed()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
