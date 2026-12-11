#!/usr/bin/env python3
"""Seat 089 -- angular sector and turn-index streams.

Batch 09 seat 089 (ranked in seat 080 FINDINGS): per-row angular
sector (8 and 16 sectors there; 32 added here) and spiral turn index
from measured centroids as byte streams in draw/arm order, sector
census printed. Coarse sector/turn quantization of measured
positions was never read as a channel: seat 004 fitted the spiral
geometry, seats 060/074 read formula coordinates at byte/16-bit
scale, seat 063 read measured centroid residuals. This seat reads
the coarse polar quantization itself, from three position sources:

  measured  per-cell centroid angle about the fitted spiral centre
            (stdlib PNG decode, seat 016/063 route: chunk walk +
            CRC, zlib inflate, SWAR unfilter, stride-2 sampling,
            foreground mask, coin centre, sqrt-spiral fit,
            nearest-centre assignment, centroid refit, reassignment).
            Cells below the seat 016 area threshold have no measured
            centroid: they fall back to the fitted centre for that
            cell, are listed in the census, and no filled-cell count
            is ever asserted (missing cells are graceful, not fatal).
  fitted    the fitted spiral centres themselves (formula positions
            with the measured centre/rotation/scale/p1).
  pure      seat 060 formula positions: cell i (0-based, draw order)
            at angle -(i+1) * golden angle (sign -1, seat 016),
            radius sqrt((i+1)/256) in disc mode. Only the angle and
            the turn index are read, so the radius mode is inert.

Per cell and source: sector_S = floor(frac(angle / 2pi) * S) for
S in {8, 16, 32}, angle = atan2(dy, dx) in image coordinates (the
generation angle of a script placing x = cx + r cos t,
y = cy + r sin t); turn index = floor(alpha * i) for fitted
(alpha = golden angle / 2pi = 1/phi^2, i 0-based draw index),
floor(alpha * (i+1)) for pure, and for measured the radius-derived
index: invert r = rmax*scale*sqrt((i+p1)/(255+p1)) on the measured
centroid radius to i_est, clamp i_est to [0, 255], turn =
floor(alpha * i_est). Combined sector+turn bytes: pack_turn_S =
((turn mod (256/S)) << log2(S)) | sector_S for S in {8, 16, 32},
plus pack_sector_16 = (sector_16 << 4) | (turn mod 16). Also a
sector_16/turn interleaved stream (2 bytes per cell, cell-aligned
windows).

Orders: draw, arm A (even 0-based cells), arm B (odd cells), and
each reversed. Forward windows are read big- and little-endian;
reversed-order windows are read big-endian only, because a reversed
window read little-endian is exactly the forward window read
big-endian (and reversed big-endian is forward little-endian), so
every distinct BE/LE/reverse value is generated exactly once by
construction. Exact 32-byte forms add sel9 tilings, arm-concatenated
first/last forms and stride-8 selections (sector_16/combined_16).

Every unique candidate is checked once with oracle.mul_jac as both
k (x mod n == r, z-free) and d (compressed point == target pubkey).
A hit prints HIT + family only, never the scalar, never a WIF.
Pure stdlib, deterministic, exit 0 on a clean negative. No local
execution was performed (CI-only law); generated counts are exact
by construction and asserted, unique/muls/hits are printed by CI.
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
from pathlib import Path

T0 = time.time()
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str((ROOT / "tools").resolve()))
import oracle  # noqa: E402

PNG_PATH = ROOT / "assets" / "puzzle.png"
CSV_PATH = ROOT / "experiments" / "002-emoji-transcription" / "transcription.csv"
GA = 2.0 * math.pi / ((1.0 + math.sqrt(5.0)) / 2.0) ** 2  # golden angle
ALPHA = GA / (2.0 * math.pi)  # 1/phi^2, turns per cell
STRIDE = 2  # sampled every 2nd pixel both axes, as seats 016/031/063
AREA_MIN = 20  # seat 016 covered/filled threshold, sampled px
SECTORS = (8, 16, 32)
SEL = [11, 41, 43, 91, 137, 161, 171, 177, 217]  # sorted s bytes, 1-based
H_BODY = bytes.fromhex(
    "1dffd7ff0d400f0afcc3fdcefc0d400"
    "f0da10f3a390f77ff0d400f68fe0d080f")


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
    # 0-based even cells are arm A, odd cells arm B (draw order A,B,...).
    assert all(rows[i][1] == "A" for i in range(0, 256, 2))
    assert all(rows[i][1] == "B" for i in range(1, 256, 2))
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
                   "centroid residuals (063",
                   "16-bit formula coords (074"):
        assert needle in analysis, needle
    seat080 = ROOT / "experiments" / "080-synthesis-batch09" / "FINDINGS.md"
    with open(seat080, encoding="utf-8") as fh:
        ranking = fh.read()
    for needle in ("Angular sector and turn-index streams",
                   "coarse sector/turn quantization"):
        assert needle in ranking, needle
    print("anchor_ok=True sel=%s alpha=%.12f" % (",".join(str(p) for p in SEL),
                                                 ALPHA))
    return r_value


# ---------------------------------------------------------------- PNG decode
# Seat 016/063 route, copied in substance: chunk walk + CRC, zlib
# inflate, unfilter with SWAR bytewise addition for Sub/Up. Only rows
# with y % STRIDE == 0 are retained (downsample after unfilter;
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
    """Foreground mask at STRIDE sampling; same rule as seat 016/063."""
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
    """Coin = saturated (gold) foreground; glyphs are grey (016/063)."""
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
    cells = [{"n": n, "area": 0, "sumx": 0, "sumy": 0} for n in range(256)]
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
    return cells, coin_pixels, unassigned


# ------------------------------------------------------- sector/turn sources

def sector_of(angle, count):
    frac = (angle / (2.0 * math.pi)) % 1.0
    value = int(frac * count)
    if value >= count:
        value = count - 1
    return value


def build_source(name, angles, turns):
    """Per-cell sector/turn/combined byte streams for one source.

    angles/turns are length-256 in draw order. Returns a dict with
    the raw sector lists (for the census) and byte streams.
    """
    assert len(angles) == 256 and len(turns) == 256
    assert all(0 <= t <= 255 for t in turns)
    sectors = {}
    for count in SECTORS:
        sectors[count] = [sector_of(a, count) for a in angles]
    combined = []
    for count in SECTORS:
        bits = {8: 3, 16: 4, 32: 5}[count]
        mask = (256 // count) - 1
        combined.append(bytes(((turns[i] & mask) << bits) | sectors[count][i]
                              for i in range(256)))
    combined.append(bytes((sectors[16][i] << 4) | (turns[i] & 15)
                          for i in range(256)))
    interleave = [bytes((sectors[16][i], turns[i])) for i in range(256)]
    return {
        "name": name,
        "sectors": sectors,
        "turns": list(turns),
        "sector_streams": [bytes(sectors[count]) for count in SECTORS],
        "turn_stream": bytes(turns),
        "combined_streams": combined,
        "combined16": combined[1],
        "interleave_cells": interleave,
    }


def census_source(src):
    name = src["name"]
    for count in SECTORS:
        counts = [0] * count
        for value in src["sectors"][count]:
            counts[value] += 1
        arm_a = [0] * count
        arm_b = [0] * count
        for i, value in enumerate(src["sectors"][count]):
            if i % 2 == 0:
                arm_a[value] += 1
            else:
                arm_b[value] += 1
        print("CENSUS source=%s sectors=%d counts=%s distinct=%d "
              "min_count=%d max_count=%d"
              % (name, count, counts, sum(1 for c in counts if c),
                 min(counts), max(counts)))
        if count == 16:
            print("CENSUS source=%s sectors=16 armA_counts=%s armB_counts=%s"
                  % (name, arm_a, arm_b))
    turns = src["turns"]
    turn_counts = Counter(turns)
    print("CENSUS source=%s turn_min=%d turn_max=%d turn_distinct=%d "
          "turn_max_freq=%d sel9_sector16=%s sel9_turn=%s sel9_combined16=%s"
          % (name, min(turns), max(turns), len(turn_counts),
             max(turn_counts.values()),
             [src["sectors"][16][p - 1] for p in SEL],
             [turns[p - 1] for p in SEL],
             [src["combined16"][p - 1] for p in SEL]))


def census_agreement(first, second):
    for count in SECTORS:
        agree = sum(1 for i in range(256)
                    if first["sectors"][count][i] == second["sectors"][count][i])
        print("AGREEMENT %s_vs_%s sectors=%d agree=%d/256"
              % (first["name"], second["name"], count, agree))
    agree = sum(1 for i in range(256)
                if first["turns"][i] == second["turns"][i])
    print("AGREEMENT %s_vs_%s turn agree=%d/256"
          % (first["name"], second["name"], agree))


# ---------------------------------------------------------------- candidates

STATS = {}
SEEN = set()
HITS = 0
MULS = 0
R_REAL = None

ORDERS = (
    ("draw", list(range(256))),
    ("armA", list(range(0, 256, 2))),
    ("armB", list(range(1, 256, 2))),
    ("rev_draw", list(range(255, -1, -1))),
    ("rev_armA", list(range(254, -1, -2))),
    ("rev_armB", list(range(255, -1, -2))),
)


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


def add_stream_windows(family, cells, step):
    """32-byte windows over per-cell byte chunks in every order.

    cells: 256 bytes objects of equal length (1 for sector/turn/
    combined, 2 for interleaved). Forward orders are read BE and
    LE; reversed orders BE only (reversed LE is exactly forward BE,
    reversed BE is exactly forward LE, so no distinct value is lost
    and none is generated twice by that symmetry). step is 1 for
    single-byte streams, 2 (cell-aligned) for interleaved.
    """
    assert len(cells) == 256
    for order_name, order in ORDERS:
        flat = b"".join(cells[i] for i in order)
        endians = ("big",) if order_name.startswith("rev") else ("big", "little")
        for start in range(0, len(flat) - 31, step):
            window = flat[start:start + 32]
            for endian in endians:
                check(family, int.from_bytes(window, endian))


def add_exact_forms(family, src):
    sector16 = src["sector_streams"][1]
    turn = src["turn_stream"]
    combined16 = src["combined16"]
    # sel9 tilings: sector16 / turn / combined16 at sel9 (9 bytes)
    # and sector16+turn interleaved at sel9 (18 bytes), tiled to 32.
    sel_idx = [p - 1 for p in SEL]
    seqs = [
        bytes(sector16[i] for i in sel_idx),
        bytes(turn[i] for i in sel_idx),
        bytes(combined16[i] for i in sel_idx),
        bytes(v for i in sel_idx for v in (sector16[i], turn[i])),
    ]
    for seq in seqs:
        tiled = (seq * 4)[:32]
        assert len(tiled) == 32
        check(family, int.from_bytes(tiled, "big"))
        check(family, int.from_bytes(tiled, "little"))
    # Arm-concatenated first/last forms, sector16 and combined16.
    for stream in (sector16, combined16):
        for concat in (stream[0::2] + stream[1::2],
                       stream[1::2] + stream[0::2]):
            for form in (concat[:32], concat[-32:]):
                check(family, int.from_bytes(form, "big"))
                check(family, int.from_bytes(form, "little"))
    # Stride-8 selections: 32 cells exactly, offsets 0..7.
    for stream in (sector16, combined16):
        for offset in range(8):
            seq = bytes(stream[offset + 8 * j] for j in range(32))
            check(family, int.from_bytes(seq, "big"))
            check(family, int.from_bytes(seq, "little"))


def candidate_families(src):
    name = src["name"]
    for stream in src["sector_streams"]:
        add_stream_windows(name + "_sector", [bytes((b,)) for b in stream], 1)
    add_stream_windows(name + "_turn",
                       [bytes((b,)) for b in src["turn_stream"]], 1)
    for stream in src["combined_streams"]:
        add_stream_windows(name + "_combined",
                           [bytes((b,)) for b in stream], 1)
    add_stream_windows(name + "_interleave", src["interleave_cells"], 2)
    add_exact_forms(name + "_exact", src)


# --------------------------------------------------------------------- main

def measured_and_fitted_sources():
    """Measured-centroid and fitted-formula sources, or [] if the
    foreground is too small to fit (pure formula still runs)."""
    sampled, width, height = decode_png_sampled(PNG_PATH)
    mask, mw, mh, fg = build_mask(sampled, width, height)
    if len(fg) < 1000:
        print("DIAGNOSTIC too few foreground pixels (%d); measured and "
              "fitted sources skipped, pure formula source still runs"
              % len(fg))
        return []
    coin_ok, cx0, cy0, coin_r, rmax = coin_and_rmax(sampled, fg, mw,
                                                    width, height)
    cfg = fit_spiral(mask, mw, mh, cx0, cy0, rmax, width, height)

    # Refit to per-cell centroids (seat 016/063), then final assignment.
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

    fitted_angles = []
    fitted_turns = []
    measured_angles = []
    measured_turns = []
    missing = []
    turn_clamps = 0
    denom = rmax * cfg["scale"]
    for cell in cells:
        i = cell["n"]
        pred_x, pred_y = centers[i]
        fitted_angle = math.atan2(pred_y - cfg["cy"], pred_x - cfg["cx"])
        fitted_angles.append(fitted_angle)
        fitted_turns.append(int(ALPHA * i))
        if cell["area"] >= AREA_MIN:
            cent_x = cell["sumx"] / cell["area"]
            cent_y = cell["sumy"] / cell["area"]
            measured_angles.append(
                math.atan2(cent_y - cfg["cy"], cent_x - cfg["cx"]))
            rho = math.hypot(cent_x - cfg["cx"], cent_y - cfg["cy"])
            if denom > 0.0:
                i_est = (255.0 + cfg["p1"]) * (rho / denom) ** 2 - cfg["p1"]
            else:
                i_est = float(i)
            if i_est < 0.0 or i_est > 255.0:
                turn_clamps += 1
            i_clamped = min(255.0, max(0.0, i_est))
            measured_turns.append(int(ALPHA * i_clamped))
        else:
            # Missing cell: no measured centroid. Fall back to the
            # fitted centre/turn for this cell; never asserted away.
            missing.append(i + 1)
            measured_angles.append(fitted_angle)
            measured_turns.append(int(ALPHA * i))
    filled = 256 - len(missing)
    print("CELLS filled=%d/256 missing=%d missing_positions_1based=%s "
          "measured_turn_clamps=%d elapsed=%.2fs"
          % (filled, len(missing), missing, turn_clamps, elapsed()))
    return [build_source("measured", measured_angles, measured_turns),
            build_source("fitted", fitted_angles, fitted_turns)]


def pure_source():
    angles = [-(i + 1) * GA for i in range(256)]
    turns = [int(ALPHA * (i + 1)) for i in range(256)]
    return build_source("pure", angles, turns)


def main():
    global R_REAL
    R_REAL = anchors()
    sources = measured_and_fitted_sources()
    sources.append(pure_source())
    for src in sources:
        census_source(src)
    if len(sources) >= 3:
        census_agreement(sources[0], sources[1])
        census_agreement(sources[2], sources[1])
    for src in sources:
        candidate_families(src)
        print("SOURCE done name=%s elapsed=%.2fs" % (src["name"], elapsed()))

    total_gen = 0
    total_uniq = 0
    for family in sorted(STATS):
        gen, uniq, hits = STATS[family]
        total_gen += gen
        total_uniq += uniq
        print("family=%s generated=%d unique=%d hits=%d"
              % (family, gen, uniq, hits))
    # Exact generated counts by construction (see FINDINGS.md), per
    # source. Single-byte stream: forward starts 225+97+97=419 read
    # BE+LE (838) plus reversed starts 419 read BE (419) = 1257.
    # sector: 3 streams x 1257 = 3771. turn: 1257.
    # combined: 4 streams x 1257 = 5028.
    # interleave (cell-aligned): forward starts 241+113+113=467 read
    # BE+LE (934) plus reversed starts 467 read BE = 1401.
    # exact: sel9 tilings 8 + arm-concat 16 + stride-8 32 = 56.
    # Per source total 11513; sources run = 3 normally (measured,
    # fitted, pure), 1 if the foreground diagnostic fired.
    expected = {"sector": 3771, "turn": 1257, "combined": 5028,
                "interleave": 1401, "exact": 56}
    for src in sources:
        for kind, count in expected.items():
            family = src["name"] + "_" + kind
            assert STATS[family][0] == count, family
    assert total_gen == 11513 * len(sources)
    print("total_generated=%d total_unique=%d oracle_muls=%d hits=%d "
          "sources=%d elapsed=%.2fs"
          % (total_gen, total_uniq, MULS, HITS, len(sources), elapsed()))
    if HITS:
        print("HIT")
    else:
        print("hits=0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
