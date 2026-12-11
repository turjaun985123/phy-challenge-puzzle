#!/usr/bin/env python3
"""Seat 086 -- geometric nearest-neighbour arm pairing (Batch 09).

Ranked sixth in seat 080 FINDINGS. Every earlier arm pairing was by
index: seat 043 paired adjacent draw-order neighbours (A_i, B_i) and
the shifted adjacency, seat 068 built an equivalence graph over
modifier differences, and seat 063 read measured centroid residuals
against the fitted spiral. No seat has constructed the GEOMETRIC
correspondence: pair each arm-A glyph with the arm-B glyph whose
measured centroid is nearest in the image (and symmetrically
B -> A, plus the mutual nearest-neighbour pairs). If arm B carries
data as a comparison against arm A, the comparison partner the
author's layout actually puts next to each A glyph is this one, not
the index neighbour; this is also the first lane that would give
arm B a data role without re-running a dead assembly form.

Method: measured centroids per cell by the seat 016/063 route
(stdlib PNG decode, stride-2 sampling, foreground mask, coin
exclusion, phyllotaxis sqrt-spiral fit, assignment to nearest
predicted centre, centroid refit, one reassignment). A cell with
sampled area < 20 has no measured centroid and is EXCLUDED from
pairing (count and positions printed, never asserted -- coverage
may vary). Pairing is then exact nearest neighbour over the filled
centroids of the opposite arm, ties broken by smallest draw
position, with the second-nearest margin recorded so fragile
pairings (centroid noise could flip them) are visible in the log.

Three pair sets, each read in A-order and in B-order (six ordered
pair lists; A-order sorts by the arm-A member's position, B-order
by the arm-B member's, ties by the other member):
  a2b    -- one pair per filled A row: (A, nearest B)
  b2a    -- one pair per filled B row: (nearest A, B)
  mutual -- pairs that are each other's nearest neighbour
Relation orientation is canonical (a = arm-A member, b = arm-B
member) in every list, so direction changes which pairs are
selected and their order, never the sign convention of a byte.

Sixteen relation byte channels per pair (see FINDINGS.md):
position delta (mod 256, absolute), partner positions minus 1,
first-codepoint low-byte xor/add/sub, whole-glyph low-byte-sum
xor/add/sub, tone pair code and tone difference, centroid distance
quantized at 1 px and 2 px per LSB (saturating), and centroid
dx/dy offset bytes. Every contiguous 32-byte window of every
channel stream is read big- and little-endian; exact forms add the
whole stream mod n in both endians (plus a tiled 32-byte form when
a stream is shorter than 32 bytes, so a short mutual list is still
tested). Candidates are deduplicated globally; each unique scalar
gets one oracle.mul_jac, checked as k (x mod n == r, z-free) and
as d (compressed point == target pubkey).

Pairing census printed before candidates: filled/missing cells per
arm, mutual count, distinct partners and partner-reuse histogram,
distance distribution, index-delta histogram, how often the
geometric partner is the index neighbour (A+1 / A-1), tone-relation
counts, second-nearest margins, and the sel9 rows' partners.

A hit prints HIT + family only -- never the scalar, channel,
pairing or partner, never a WIF. Pure stdlib, deterministic,
exit 0 on a clean negative. No local execution was performed
(CI-only law); generated counts are exact formulas of the printed
pair-list lengths, unique/muls/hits are printed by CI.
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
STRIDE = 2  # sampled every 2nd pixel both axes, as seats 016/031/063
AREA_MIN = 20  # seat 016 covered/filled threshold, sampled px
SEL = [11, 41, 43, 91, 137, 161, 171, 177, 217]  # sorted s bytes, 1-based
H_BODY = bytes.fromhex(
    "1dffd7ff0d400f0afcc3fdcefc0d400"
    "f0da10f3a390f77ff0d400f68fe0d080f")
TONE_CPS = (0x1F3FB, 0x1F3FC, 0x1F3FD, 0x1F3FE, 0x1F3FF)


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
    # Draw order alternates arms: odd positions A, even positions B.
    assert all(row[1] == ("A" if row[0] % 2 == 1 else "B") for row in rows)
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
                   "Batch 08 results"):
        assert needle in analysis, needle
    print("anchor_ok=True sel=%s" % ",".join(str(p) for p in SEL))
    return r_value, by_pos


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


# ------------------------------------------------------- geometric pairing

def median(vals):
    ordered = sorted(vals)
    mid = len(ordered) // 2
    if len(ordered) % 2:
        return ordered[mid]
    return 0.5 * (ordered[mid - 1] + ordered[mid])


def percentile(vals, q):
    ordered = sorted(vals)
    return ordered[int(q * (len(ordered) - 1))]


def nearest(centroids, src, targets):
    """Nearest target centroid to src; ties by smallest position.

    Returns (partner, distance, margin, tie_count) where margin is
    second-nearest distance minus nearest distance (inf if there is
    only one target) and tie_count counts targets at the exact
    nearest squared distance.
    """
    sx, sy = centroids[src][0], centroids[src][1]
    scored = []
    for tgt in targets:
        dx = centroids[tgt][0] - sx
        dy = centroids[tgt][1] - sy
        scored.append((dx * dx + dy * dy, tgt))
    scored.sort()
    best_d2, partner = scored[0]
    tie_count = sum(1 for d2, _t in scored if d2 == best_d2)
    if len(scored) > 1:
        margin = math.sqrt(scored[1][0]) - math.sqrt(best_d2)
    else:
        margin = float("inf")
    return partner, math.sqrt(best_d2), margin, tie_count


def build_pairs(centroids, a_positions, b_positions):
    """a2b / b2a / mutual pair lists; a is always the arm-A member."""
    a2b = []
    a_partner = {}
    for a in a_positions:
        b, dist, margin, ties = nearest(centroids, a, b_positions)
        a_partner[a] = (b, dist, margin, ties)
        a2b.append({"a": a, "b": b, "dist": dist,
                    "margin": margin, "ties": ties})
    b2a = []
    b_partner = {}
    for b in b_positions:
        a, dist, margin, ties = nearest(centroids, b, a_positions)
        b_partner[b] = (a, dist, margin, ties)
        b2a.append({"a": a, "b": b, "dist": dist,
                    "margin": margin, "ties": ties})
    mutual = []
    for a in a_positions:
        b, dist, margin_a, ties_a = a_partner[a]
        back_a, _dist_b, margin_b, ties_b = b_partner[b]
        if back_a == a:
            mutual.append({"a": a, "b": b, "dist": dist,
                           "margin": min(margin_a, margin_b),
                           "ties": max(ties_a, ties_b)})
    return a2b, b2a, mutual


def pairing_controls():
    """Synthetic nearest-neighbour checks, true by construction."""
    fake = {1: (0.0, 0.0, 100), 3: (100.0, 0.0, 100),
            2: (3.0, 4.0, 100), 4: (90.0, 0.0, 100)}
    a2b, b2a, mutual = build_pairs(fake, [1, 3], [2, 4])
    assert [(p["a"], p["b"]) for p in a2b] == [(1, 2), (3, 4)]
    assert [(p["a"], p["b"]) for p in b2a] == [(1, 2), (3, 4)]
    assert [(p["a"], p["b"]) for p in mutual] == [(1, 2), (3, 4)]
    assert abs(a2b[0]["dist"] - 5.0) < 1e-9
    # Exact tie: smallest target position wins, tie_count reports it.
    tied = {1: (0.0, 0.0, 100), 2: (10.0, 0.0, 100),
            4: (-10.0, 0.0, 100)}
    partner, _dist, margin, ties = nearest(tied, 1, [4, 2])
    assert partner == 2 and ties == 2 and margin == 0.0
    print("pairing_controls_ok=True")


def first_tone(cps):
    for cp in cps:
        if cp in TONE_CPS:
            return cp - 0x1F3FB + 1
    return 0


DELTA_BUCKETS = ((-255, -129), (-127, -65), (-63, -33), (-31, -17),
                 (-15, -9), (-7, -3), (-1, -1), (1, 1), (3, 7),
                 (9, 15), (17, 31), (33, 63), (65, 127), (129, 255))


def census_pairs(name, pairs, a_positions, b_positions, by_pos):
    """Pairing census: mutual/reuse, distances, index-delta histogram."""
    if not pairs:
        print("PAIRING name=%s pairs=0" % name)
        return
    dists = [p["dist"] for p in pairs]
    deltas = [p["b"] - p["a"] for p in pairs]
    buckets = []
    for lo, hi in DELTA_BUCKETS:
        buckets.append("%d..%d:%d" % (
            lo, hi, sum(1 for d in deltas if lo <= d <= hi)))
    reuse_a = Counter(p["a"] for p in pairs)
    reuse_b = Counter(p["b"] for p in pairs)
    hist_a = Counter(reuse_a.get(pos, 0) for pos in a_positions)
    hist_b = Counter(reuse_b.get(pos, 0) for pos in b_positions)
    margins = [p["margin"] for p in pairs if p["margin"] != float("inf")]
    tone_eq = tone_a_gt = tone_b_gt = 0
    for p in pairs:
        ta = first_tone(by_pos[p["a"]][2])
        tb = first_tone(by_pos[p["b"]][2])
        if ta == tb:
            tone_eq += 1
        elif ta > tb:
            tone_a_gt += 1
        else:
            tone_b_gt += 1
    print("PAIRING name=%s pairs=%d distinct_a=%d distinct_b=%d "
          "reuse_a_hist=%s reuse_b_hist=%s"
          % (name, len(pairs), len(reuse_a), len(reuse_b),
             dict(sorted(hist_a.items())), dict(sorted(hist_b.items()))))
    print("PAIRING name=%s dist_min=%.1f dist_p10=%.1f dist_median=%.1f "
          "dist_mean=%.1f dist_p90=%.1f dist_max=%.1f"
          % (name, min(dists), percentile(dists, 0.10), median(dists),
             sum(dists) / len(dists), percentile(dists, 0.90), max(dists)))
    print("PAIRING name=%s index_delta_hist=%s top_deltas=%s"
          % (name, " ".join(buckets),
             Counter(deltas).most_common(8)))
    print("PAIRING name=%s partner_is_a_plus_1=%d partner_is_a_minus_1=%d "
          "partner_other=%d tone_eq=%d tone_a_gt=%d tone_b_gt=%d"
          % (name,
             sum(1 for d in deltas if d == 1),
             sum(1 for d in deltas if d == -1),
             sum(1 for d in deltas if d not in (1, -1)),
             tone_eq, tone_a_gt, tone_b_gt))
    if margins:
        print("PAIRING name=%s margin_p10=%.2f margin_median=%.2f "
              "margin_lt_2px=%d exact_ties=%d"
              % (name, percentile(margins, 0.10), median(margins),
                 sum(1 for m in margins if m < 2.0),
                 sum(1 for p in pairs if p["ties"] > 1)))


# --------------------------------------------------------- relation bytes

CHANNELS = ("idx_delta_mod", "idx_delta_abs", "partner_b_minus1",
            "partner_a_minus1", "low_first_xor", "low_first_add",
            "low_first_sub", "low_sum_xor", "low_sum_add",
            "low_sum_sub", "tone_pair_code", "tone_diff_offset",
            "dist_q1", "dist_q2", "dx_offset", "dy_offset")


def clamp_byte(value):
    return max(0, min(255, value))


def relation_bytes(pair, centroids, by_pos):
    """16 relation bytes for one pair, canonical a=A member, b=B member."""
    a, b = pair["a"], pair["b"]
    cps_a = by_pos[a][2]
    cps_b = by_pos[b][2]
    first_a = cps_a[0] & 255
    first_b = cps_b[0] & 255
    sum_a = sum(cp & 255 for cp in cps_a) % 256
    sum_b = sum(cp & 255 for cp in cps_b) % 256
    tone_a = first_tone(cps_a)
    tone_b = first_tone(cps_b)
    dx = centroids[b][0] - centroids[a][0]
    dy = centroids[b][1] - centroids[a][1]
    return (
        (b - a) % 256,
        min(255, abs(b - a)),
        b - 1,
        a - 1,
        first_a ^ first_b,
        (first_a + first_b) % 256,
        (first_a - first_b) % 256,
        sum_a ^ sum_b,
        (sum_a + sum_b) % 256,
        (sum_a - sum_b) % 256,
        tone_a * 6 + tone_b,
        clamp_byte(128 + tone_a - tone_b),
        clamp_byte(round(pair["dist"])),
        clamp_byte(round(pair["dist"] / 2.0)),
        clamp_byte(128 + round(dx)),
        clamp_byte(128 + round(dy)),
    )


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


def ordered_lists(a2b, b2a, mutual):
    """Six ordered pair lists: each pair set in A-order and B-order."""
    out = []
    for name, pairs in (("a2b", a2b), ("b2a", b2a), ("mutual", mutual)):
        out.append((name, "a_order",
                    sorted(pairs, key=lambda p: (p["a"], p["b"]))))
        out.append((name, "b_order",
                    sorted(pairs, key=lambda p: (p["b"], p["a"]))))
    return out


def candidate_families(lists, centroids, by_pos):
    """Windows BE/LE + exact forms; returns expected generated counts."""
    expected = {}
    for name, _order, pairs in lists:
        length = len(pairs)
        rows = [relation_bytes(p, centroids, by_pos) for p in pairs]
        assert all(len(row) == len(CHANNELS) for row in rows)
        window_family = name + "_window"
        starts = max(0, length - 31)
        expected[window_family] = expected.get(window_family, 0) \
            + len(CHANNELS) * starts * 2
        exact_per_stream = 2 + (2 if 0 < length < 32 else 0)
        expected["exact_form"] = expected.get("exact_form", 0) \
            + (len(CHANNELS) * exact_per_stream if length else 0)
        if not length:
            continue
        for channel in range(len(CHANNELS)):
            stream = bytes(row[channel] for row in rows)
            for start in range(starts):
                window = stream[start:start + 32]
                check(window_family, int.from_bytes(window, "big"))
                check(window_family, int.from_bytes(window, "little"))
            check("exact_form", int.from_bytes(stream, "big"))
            check("exact_form", int.from_bytes(stream, "little"))
            if length < 32:
                tiled = (stream * (32 // length + 1))[:32]
                check("exact_form", int.from_bytes(tiled, "big"))
                check("exact_form", int.from_bytes(tiled, "little"))
    return expected


# --------------------------------------------------------------------- main

def main():
    global R_REAL
    R_REAL, by_pos = anchors()
    pairing_controls()
    sampled, width, height = decode_png_sampled(PNG_PATH)
    mask, mw, mh, fg = build_mask(sampled, width, height)
    if len(fg) < 1000:
        print("DIAGNOSTIC too few foreground pixels (%d). attempts=0 "
              "unique=0 hits=0" % len(fg))
        return 0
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

    # Measured centroids only: area < AREA_MIN cells are excluded from
    # pairing entirely (no predicted-centre substitution). Coverage is
    # printed, never asserted.
    centroids = {}
    for cell in cells:
        if cell["area"] >= AREA_MIN:
            pos = cell["n"] + 1
            centroids[pos] = (cell["sumx"] / cell["area"],
                              cell["sumy"] / cell["area"],
                              cell["area"])
    a_positions = sorted(p for p in centroids if p % 2 == 1)
    b_positions = sorted(p for p in centroids if p % 2 == 0)
    missing_a = [p for p in range(1, 257, 2) if p not in centroids]
    missing_b = [p for p in range(2, 257, 2) if p not in centroids]
    print("CENTROIDS filled=%d filled_a=%d filled_b=%d missing_a=%s "
          "missing_b=%s elapsed=%.2fs"
          % (len(centroids), len(a_positions), len(b_positions),
             missing_a, missing_b, elapsed()))
    if not a_positions or not b_positions:
        print("DIAGNOSTIC an arm has no measured centroids. attempts=0 "
              "unique=0 hits=0")
        return 0

    a2b, b2a, mutual = build_pairs(centroids, a_positions, b_positions)
    print("PAIRING mutual_count=%d mutual_frac_of_filled_a=%.3f "
          "mutual_frac_of_filled_b=%.3f"
          % (len(mutual), len(mutual) / len(a_positions),
             len(mutual) / len(b_positions)))
    census_pairs("a2b", a2b, a_positions, b_positions, by_pos)
    census_pairs("b2a", b2a, a_positions, b_positions, by_pos)
    census_pairs("mutual", mutual, a_positions, b_positions, by_pos)
    sel_lines = []
    a_partner = dict((p["a"], p) for p in a2b)
    for pos in SEL:
        if pos in a_partner:
            pair = a_partner[pos]
            sel_lines.append("%d->%d(d=%.1f,delta=%+d)"
                             % (pos, pair["b"], pair["dist"],
                                pair["b"] - pos))
        else:
            sel_lines.append("%d->missing" % pos)
    print("PAIRING sel9_nearest_b=%s" % " ".join(sel_lines))

    lists = ordered_lists(a2b, b2a, mutual)
    print("STREAMS channels=%d ordered_lists=%s"
          % (len(CHANNELS),
             ",".join("%s/%s:%d" % (name, order, len(pairs))
                      for name, order, pairs in lists)))
    expected = candidate_families(lists, centroids, by_pos)

    total_gen = 0
    total_uniq = 0
    for family in sorted(STATS):
        gen, uniq, hits = STATS[family]
        total_gen += gen
        total_uniq += uniq
        print("family=%s generated=%d unique=%d hits=%d"
              % (family, gen, uniq, hits))
        # Generated counts are exact formulas of the printed pair-list
        # lengths (16 channels x 2 orders x max(0, L-31) starts x 2
        # endians for windows; exact forms as in FINDINGS.md).
        assert gen == expected.get(family, 0), family
    assert total_gen == sum(expected.values())
    # Worst case by construction: every list length 128 gives
    # 6 lists x 16 channels x 97 starts x 2 endians = 18624 windows
    # plus 6 x 16 x 2 = 192 exact forms.
    assert total_gen <= 18816
    print("total_generated=%d total_unique=%d oracle_muls=%d hits=%d "
          "elapsed=%.2fs" % (total_gen, total_uniq, MULS, HITS, elapsed()))
    if HITS:
        print("HIT")
    else:
        print("hits=0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
