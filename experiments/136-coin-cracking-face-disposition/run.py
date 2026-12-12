#!/usr/bin/env python3
"""Seat 136 -- coin + cracking-face disposition certificate (Batch 14).

Seat 130 ranked this sixth: coin and cracking face are the last
2/15 UNASSIGNED_STRICT elements. Coin interior (064), colour
(085), rim-tick alignment (119, no primary detector, gate fail,
attempts=0) and grey/coin/name gated residuals (129,
NO_SIGNAL_CERTIFICATE) are dead. Cracking face U+1FAEB was
identified in seat 008 (Emoji 18.0, approved Sep 2026, author
post 2026-10-07) with literal byte forms tested against the
pre-exact-z oracle context; its role stayed open.

This seat runs the remaining named, bounded measurements, then
issues or withholds a retire-as-flavour certificate:

  COIN (unspent signals named as residuals in seat 119):
  edge-radius profile (outermost saturated radius per angle),
  outermost dark-outline radius, radial-gradient magnitude, and
  red-blue balance in the rim -- none of the five seat-119
  signals (lum/spread/dark_frac/sat_frac/alpha). 720 angle bins,
  detrend/smooth and peak detector copied from 119 (61-bin
  detrend, 3/4/5 robust sigma, 4-degree minimum separation),
  Fourier census m=8..64, synthetic planted-34 and smooth-shading
  controls asserted, amp34 bin-shuffle permutation diagnostic
  (999 shuffles, cannot gate). Primary detector by the seat-119
  strength rule (4 sigma, 20..60 peaks, no targeting of 34).
  Scalars ONLY if the pre-registered gate passes in full:
  primary count 30..38, spacing CV <= 0.20, Fourier amp at
  m=count >= 2x median amp over m=24..44 (excluding count), and
  bin-shuffle permutation p <= 0.001 (999 shuffles) for that amp.
  Gate-pass streams: angle byte, spacing byte, edge-radius byte,
  peak-strength byte (<= 80 generated). Coin geometry (centre,
  radius, bbox, fill, second-moment eccentricity/axis, offset
  from image centre, nice-number distances) and a 44-ring radial
  profile print as disposition evidence; geometry generates NO
  scalars (numerology lane refused in advance).

  CRACKING FACE: chronology arithmetic (puzzle 2026-06-05,
  Emoji 18.0 approval Sep 2026 bounded 09-01..09-30, author post
  2026-10-07), presence census in the transcription (U+1FAEB
  count, face-family neighbours, face-name rows), and role
  forms oracle-checked with the post-116 oracle context seat 008
  did not have: every candidate checked as k, d, c (c*R == Q)
  AND as k with d derived from exact z (d = (s*k - z)/r mod n).
  54 base byte strings (5 face-family codepoints x 6 encodings,
  13 phrase forms, 4 shuffle/repeat sequences, 7 chronology
  strings) x 10 expansions (tile/pad-right/pad-left/reversed-tile
  and raw integer, BE+LE) = 540, plus 2 face-row streams x 8
  forms = 16; cracking generated = 556 exactly.

Certificate rule, fixed in advance: hits=0 and coin gate fail
=> RETIRE_AS_FLAVOUR for both elements as data channels in all
tested forms (evidence list printed). Gate pass with hits=0 =>
coin NOT retired, anomaly is the result. Any hit => element
assigned, HIT + family + role only, never the scalar/stream/WIF.
Coin extraction failure => certificate withheld for the coin.

Deterministic, pure stdlib, exit 0 on every diagnostic path.
No local execution was performed (CI-only law).
"""

import csv
import datetime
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
PNG_PATH = ROOT / "assets" / "puzzle.png"
CSV_PATH = ROOT / "experiments" / "002-emoji-transcription" / "transcription.csv"
sys.path.insert(0, str(ROOT / "tools"))
import oracle  # noqa: E402

SAT_LO = 40
BINS = 720
SIGNALS = ("edge_sat", "edge_dark", "grad_mag", "rb_balance")
THRESHOLDS = (3.0, 4.0, 5.0)
MIN_SEP_BINS = 8
DETREND_BINS = 61
PRIMARY_MIN_PEAKS = 20
PRIMARY_MAX_PEAKS = 60
GATE_COUNT_LO = 30
GATE_COUNT_HI = 38
GATE_CV_MAX = 0.20
GATE_AMP_RATIO_MIN = 2.0
GATE_P_MAX = 0.001
PERM_SHUFFLES = 999
CRACKING_GENERATED = 556
COIN_GENERATED_MAX = 80
SEL = [11, 41, 43, 91, 137, 161, 171, 177, 217]
H_BODY = bytes.fromhex(
    "1dffd7ff0d400f0afcc3fdcefc0d400"
    "f0da10f3a390f77ff0d400f68fe0d080f")
SEP = "=" * 17


def elapsed():
    return time.time() - T0


def median(values):
    ordered = sorted(values)
    n = len(ordered)
    if n == 0:
        return 0.0
    mid = n // 2
    if n % 2:
        return ordered[mid]
    return 0.5 * (ordered[mid - 1] + ordered[mid])


def mean(values):
    return sum(values) / len(values) if values else 0.0


def pstdev(values):
    if not values:
        return 0.0
    mu = mean(values)
    return math.sqrt(mean([(v - mu) ** 2 for v in values]))


# ------------------------------------------------------------------ anchors

def exact_signed_text():
    # Seat 116 construction (joins=1222, trail=0), as in seat 130.
    base = oracle.SIGNED_TEXT
    assert base.count("would allow online ") == 1
    i = base.index("would allow online ")
    p0 = base[:i + len("would allow online")]
    rest = base[i + len("would allow online "):]
    assert rest.count("minimal structure. ") == 1
    j = rest.index("minimal structure. ")
    p1 = rest[:j + len("minimal structure.")]
    rest2 = rest[j + len("minimal structure. "):]
    assert rest2.startswith(SEP + " ")
    rest3 = rest2[len(SEP) + 1:]
    assert rest3.count("since 2022 ") == 1
    k = rest3.index("since 2022 ")
    head = rest3[:k + len("since 2022")]
    tail = rest3[k + len("since 2022 "):]
    text = p0 + "\n" + p1 + "\n\n" + SEP + "\n\n" + head + "\n\n" + tail
    assert " ".join(text.split()) == base
    assert text.count("\n") == 7 and not text.endswith("\n")
    return text


def load_rows():
    rows = []
    with open(CSV_PATH, newline="", encoding="utf-8") as fh:
        for rec in csv.DictReader(fh):
            cps = [int(tok, 16) for tok in rec["codepoints_hex"].split()]
            rows.append((int(rec["index"]), rec["arm"].strip(), cps,
                         rec["name"]))
    rows.sort(key=lambda row: row[0])
    assert len(rows) == 256
    assert [row[0] for row in rows] == list(range(1, 257))
    return rows


def anchors(rows):
    header, r_value, s_value = oracle.decode_signature()
    assert header == 39, "signature header"
    s_bytes = list(s_value.to_bytes(9, "big"))
    assert all(b % 2 == 1 for b in s_bytes), "s bytes all odd"
    assert sorted(s_bytes) == SEL, "s significant bytes"
    by_pos = dict((row[0], row) for row in rows)
    assert all(by_pos[p][1] == "A" for p in SEL), "sel9 all arm A"
    low = bytes(cp & 255 for p in SEL for cp in by_pos[p][2])
    assert low == H_BODY, "sel9 low bytes == H body"
    assert oracle.mul_jac(1) == oracle.G, "mul_jac generator control"
    r_point = oracle.decompress(bytes([2]) + r_value.to_bytes(32, "big"))
    assert r_point[0] == r_value, "R x-coordinate"
    q_point = oracle.decompress(oracle.TARGET_PUBKEY)
    assert oracle.compress(q_point) == oracle.TARGET_PUBKEY, "Q anchor"
    assert oracle.mul_jac(1, r_point) == r_point, "mul_jac R control"
    text = exact_signed_text()
    assert oracle.recover_pubkey(text) == oracle.TARGET_PUBKEY, "exact z"
    z_value = oracle.message_z(text)
    assert 0 < z_value < 2 ** 256
    # k->d algebra identity on a synthetic k (not a candidate).
    k_syn = 12345
    d_syn = ((s_value * k_syn - z_value)
             * oracle.inv(r_value, oracle.N)) % oracle.N
    assert (z_value + r_value * d_syn) % oracle.N == \
        (s_value * k_syn) % oracle.N, "k-to-d algebra identity"
    print("ANCHOR ok=True header=%d sel9=%s exact_z_recovered=True"
          % (header, ",".join(str(p) for p in SEL)))
    return r_value, s_value, z_value, r_point, q_point


def evidence_audit():
    def read(rel):
        with open(ROOT / rel, encoding="utf-8") as fh:
            return fh.read()
    analysis = read("ANALYSIS.md")
    hints = read("HINTS.md")
    seat008 = read("experiments/008-meta-clues/FINDINGS.md")
    seat130 = read("experiments/130-synthesis-batch14/FINDINGS.md")
    checks = [
        ("coin_interior_064_dead", "coin interior (064:" in analysis),
        ("coin_colour_085_dead",
         "colour channels (085: 28,832/5,377" in analysis),
        ("coin_tick_119_no_primary",
         "coin tick census: no primary detector" in analysis),
        ("gated_129_no_signal",
         "NO_SIGNAL_CERTIFICATE, 9 channels" in analysis),
        ("unassigned_2_of_15",
         "unassigned 4/15 -> 2/15 (coin, cracking" in analysis),
        ("cracking_post_2026_10_07",
         '2026-10-07 | "So what does everyone think about the '
         'cracking face emoji?"' in hints),
        ("cracking_u1faeb_emoji18",
         "U+1FAEB" in seat008 and "Emoji 18.0" in seat008),
        ("seat136_ranked",
         "136 \u2014 Coin and cracking-face disposition" in seat130),
    ]
    for label, ok in checks:
        assert ok, label
        print("EVIDENCE %s=True" % label)
    print("EVIDENCE items=%d all_present=True" % len(checks))
    return len(checks)


# ------------------------------------------------------------------ checker

class Checker:
    """k/d/c plus exact-z k->d oracle; HIT + family + role only."""

    def __init__(self, r_value, s_value, z_value, r_point, q_point):
        self.r_value = r_value
        self.s_value = s_value
        self.z_value = z_value
        self.r_point = r_point
        self.q_point = q_point
        self.r_inv = oracle.inv(r_value, oracle.N)
        self.seen = set()
        self.generated = 0
        self.invalid = 0
        self.muls = 0
        self.hits = {"k": 0, "d": 0, "c": 0, "k_to_d": 0}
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
        self.muls += 3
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
        d_derived = ((self.s_value * scalar - self.z_value)
                     * self.r_inv) % oracle.N
        point_d = oracle.mul_jac(d_derived) if d_derived else None
        if point_d is not None \
                and oracle.compress(point_d) == oracle.TARGET_PUBKEY:
            roles.append("k_to_d")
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
        return sum(self.hits.values())


def tile32(body):
    if not body:
        return bytes(32)
    reps = (32 + len(body) - 1) // len(body)
    return (body * reps)[:32]


def pad_right32(body):
    return (body + bytes(32))[:32]


def pad_left32(body):
    return (bytes(32) + body)[-32:]


# ------------------------------------------------------------- PNG decode
# Seat 064 route, copied: chunk walk with CRC, zlib inflate, SWAR
# unfilter for Sub/Up, per-byte Average/Paeth, colour types
# 0/2/3/4/6, bit depths 8/16 (16 keeps high bytes), Adam7.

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
    filter_counts = Counter()
    for _y in range(height):
        f = raw[pos]
        pos += 1
        line = raw[pos:pos + rowbytes]
        pos += rowbytes
        filter_counts[f] += 1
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
    digest = hashlib.sha256(data).hexdigest()
    meta = json.loads((ROOT / "data" / "puzzle.json").read_text())
    assert digest == meta["image"]["sha256"], "PNG sha256 vs puzzle.json"
    print("PNG file bytes=%d sha256_matches_puzzle_json=True" % len(data))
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
    assert width == meta["image"]["width"], "width vs puzzle.json"
    assert height == meta["image"]["height"], "height vs puzzle.json"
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


# --------------------------------------------------------------- coin locate

def locate_coin(rows, width, height):
    rough = []
    for y in range(0, height, 4):
        row = rows[y]
        for x in range(0, width, 4):
            i = 4 * x
            if row[i + 3] < 128:
                continue
            spread = max(row[i], row[i + 1], row[i + 2]) - \
                min(row[i], row[i + 1], row[i + 2])
            if spread > SAT_LO:
                rough.append((x, y))
    print("COIN rough_stride4 saturated_gt%d=%d" % (SAT_LO, len(rough)))
    if len(rough) < 20:
        return None
    xs = sorted(p[0] for p in rough)
    ys = sorted(p[1] for p in rough)
    x_lo = max(0, xs[0] - 20)
    x_hi = min(width - 1, xs[-1] + 20)
    y_lo = max(0, ys[0] - 20)
    y_hi = min(height - 1, ys[-1] + 20)
    stride = 1
    if (x_hi - x_lo + 1) * (y_hi - y_lo + 1) > 900 * 900:
        stride = 2
    count = 0
    sumx = sumy = 0.0
    sumxx = sumyy = sumxy = 0.0
    minx = miny = None
    maxx = maxy = None
    colours = Counter()
    for y in range(y_lo, y_hi + 1, stride):
        row = rows[y]
        for x in range(x_lo, x_hi + 1, stride):
            i = 4 * x
            if row[i + 3] < 128:
                continue
            spread = max(row[i], row[i + 1], row[i + 2]) - \
                min(row[i], row[i + 1], row[i + 2])
            if spread > SAT_LO:
                count += 1
                sumx += x
                sumy += y
                sumxx += x * x
                sumyy += y * y
                sumxy += x * y
                colours[(row[i], row[i + 1], row[i + 2])] += 1
                minx = x if minx is None or x < minx else minx
                maxx = x if maxx is None or x > maxx else maxx
                miny = y if miny is None or y < miny else miny
                maxy = y if maxy is None or y > maxy else maxy
    if count < 100 or minx is None:
        print("COIN diagnostic saturated count=%d too small" % count)
        return None
    cx = (minx + maxx) / 2.0
    cy = (miny + maxy) / 2.0
    box_w = maxx - minx + 1
    box_h = maxy - miny + 1
    radius = (box_w + box_h) / 4.0
    if radius < 16.0:
        print("COIN diagnostic radius %.2f too small" % radius)
        return None
    area = count * stride * stride
    cenx = sumx / count
    ceny = sumy / count
    varx = sumxx / count - cenx * cenx
    vary = sumyy / count - ceny * ceny
    covxy = sumxy / count - cenx * ceny
    trace = varx + vary
    disc = math.sqrt(max(0.0, (varx - vary) ** 2 + 4.0 * covxy * covxy))
    lam_hi = 0.5 * (trace + disc)
    lam_lo = 0.5 * (trace - disc)
    axis_ratio = math.sqrt(lam_lo / lam_hi) if lam_hi > 0 else 0.0
    axis_angle = math.degrees(0.5 * math.atan2(2.0 * covxy, varx - vary))
    img_cx = (width - 1) / 2.0
    img_cy = (height - 1) / 2.0
    top_colour, top_count = colours.most_common(1)[0]
    print("COIN centre=(%.2f,%.2f) radius=%.2f diameter=%.2f bbox_w=%d "
          "bbox_h=%d aspect=%.4f fill_ratio=%.4f scan_stride=%d"
          % (cx, cy, radius, 2.0 * radius, box_w, box_h, box_w / box_h,
             area / (math.pi * radius * radius), stride))
    print("GEOMETRY centroid=(%.2f,%.2f) centroid_offset_frac_R=%.4f "
          "centre_offset_from_image_centre_px=(%.2f,%.2f) "
          "centre_offset_frac_R=%.4f"
          % (cenx, ceny, math.hypot(cenx - cx, ceny - cy) / radius,
             cx - img_cx, cy - img_cy,
             math.hypot(cx - img_cx, cy - img_cy) / radius))
    print("GEOMETRY moment_axis_ratio=%.4f moment_axis_angle_deg=%.2f "
          "saturated_distinct_colours=%d top_colour_share=%.4f"
          % (axis_ratio, axis_angle, len(colours), top_count / count))
    for label, value in (("cx", cx), ("cy", cy), ("radius", radius),
                         ("diameter", 2.0 * radius)):
        dists = []
        for step in (1, 8, 16, 32, 64, 128, 256):
            dists.append("mod%d=%.2f" % (step, abs(value
                                                  - round(value / step)
                                                  * step)))
        print("GEOMETRY nice_number %s=%.2f distances %s"
              % (label, value, " ".join(dists)))
    return {"cx": cx, "cy": cy, "radius": radius}


def radial_profile(rows, width, height, coin):
    cx, cy, radius = coin["cx"], coin["cy"], coin["radius"]
    rings = 44
    ring_w = 1.10 / rings
    sums = [[0, 0.0, 0.0, 0] for _ in range(rings)]
    reach = int(1.10 * radius) + 2
    x_lo = max(0, int(cx) - reach)
    x_hi = min(width - 1, int(cx) + reach)
    y_lo = max(0, int(cy) - reach)
    y_hi = min(height - 1, int(cy) + reach)
    for y in range(y_lo, y_hi + 1):
        row = rows[y]
        dy = y - cy
        for x in range(x_lo, x_hi + 1):
            dx = x - cx
            frac = math.hypot(dx, dy) / radius
            if frac >= 1.10:
                continue
            i = 4 * x
            if row[i + 3] < 128:
                continue
            idx = int(frac / ring_w)
            spread = max(row[i], row[i + 1], row[i + 2]) - \
                min(row[i], row[i + 1], row[i + 2])
            lum = 0.2126 * row[i] + 0.7152 * row[i + 1] \
                + 0.0722 * row[i + 2]
            cell = sums[idx]
            cell[0] += 1
            cell[1] += lum
            cell[2] += spread
            cell[3] += 1 if spread > SAT_LO else 0
    for idx, cell in enumerate(sums):
        n = cell[0]
        print("RADIAL ring=%d r_frac=%.3f-%.3f px=%d mean_lum=%.1f "
              "mean_spread=%.1f sat_frac=%.3f"
              % (idx, idx * ring_w, (idx + 1) * ring_w, n,
                 cell[1] / n if n else 0.0,
                 cell[2] / n if n else 0.0,
                 cell[3] / n if n else 0.0))


# ------------------------------------------------- new rim signals (unspent)

def rim_edge_signals(rows, width, height, coin):
    cx, cy, radius = coin["cx"], coin["cy"], coin["radius"]
    series = dict((name, [0.0] * BINS) for name in SIGNALS)
    missing_sat = 0
    missing_dark = 0
    r_lo = 0.70 * radius
    r_hi = 1.12 * radius
    steps = int((r_hi - r_lo) / 0.5) + 1
    for b in range(BINS):
        theta = 2.0 * math.pi * (b + 0.5) / BINS
        cos_t = math.cos(theta)
        sin_t = math.sin(theta)
        edge_sat = None
        edge_dark = None
        grad_sum = 0.0
        grad_n = 0
        rb_sum = 0.0
        rb_n = 0
        prev_lum = None
        prev_r = None
        for s in range(steps + 1):
            r = r_lo + 0.5 * s
            x = int(round(cx + r * cos_t))
            y = int(round(cy + r * sin_t))
            if x < 0 or x >= width or y < 0 or y >= height:
                prev_lum = None
                continue
            row = rows[y]
            i = 4 * x
            if row[i + 3] < 128:
                prev_lum = None
                continue
            spread = max(row[i], row[i + 1], row[i + 2]) - \
                min(row[i], row[i + 1], row[i + 2])
            lum = 0.2126 * row[i] + 0.7152 * row[i + 1] \
                + 0.0722 * row[i + 2]
            frac = r / radius
            if spread > SAT_LO:
                edge_sat = frac
            if 0.85 <= frac <= 1.10 and lum < 100.0:
                edge_dark = frac
            if 0.88 <= frac <= 1.04 and prev_lum is not None \
                    and prev_r is not None and r - prev_r <= 0.51:
                grad_sum += abs(lum - prev_lum)
                grad_n += 1
            if 0.90 <= frac <= 1.00:
                rb_sum += (row[i] - row[i + 2]) / (spread + 1.0)
                rb_n += 1
            prev_lum = lum
            prev_r = r
        if edge_sat is None:
            missing_sat += 1
            edge_sat = 0.70
        if edge_dark is None:
            missing_dark += 1
            edge_dark = 0.85
        series["edge_sat"][b] = edge_sat
        series["edge_dark"][b] = edge_dark
        series["grad_mag"][b] = grad_sum / grad_n if grad_n else 0.0
        series["rb_balance"][b] = rb_sum / rb_n if rb_n else 0.0
    for name in SIGNALS:
        vals = series[name]
        print("RIMNEW signal=%s mean=%.4f min=%.4f max=%.4f sd=%.4f"
              % (name, mean(vals), min(vals), max(vals), pstdev(vals)))
    print("RIMNEW bins=%d radial_steps=%d missing_edge_sat=%d "
          "missing_edge_dark=%d" % (BINS, steps, missing_sat, missing_dark))
    return series


def detrend_smooth(values):
    n = len(values)
    half = DETREND_BINS // 2
    doubled = values + values + values
    prefix = [0.0]
    for v in doubled:
        prefix.append(prefix[-1] + v)
    residual = []
    for k in range(n):
        centre = k + n
        window_sum = prefix[centre + half + 1] - prefix[centre - half]
        residual.append(values[k] - window_sum / DETREND_BINS)
    smoothed = []
    for k in range(n):
        smoothed.append((residual[k - 1] + residual[k]
                         + residual[(k + 1) % n]) / 3.0)
    return smoothed


def robust_sigma(values):
    med = median(values)
    mad = median([abs(v - med) for v in values])
    return 1.4826 * mad, med


def detect_peaks(smoothed, sign, threshold_sigma):
    sigma, _med = robust_sigma(smoothed)
    if sigma <= 0.0:
        return [], sigma
    n = len(smoothed)
    candidates = []
    for k in range(n):
        value = sign * smoothed[k]
        prev_v = sign * smoothed[k - 1]
        next_v = sign * smoothed[(k + 1) % n]
        if value >= prev_v and value > next_v \
                and value >= threshold_sigma * sigma:
            candidates.append((k, value / sigma))
    candidates.sort(key=lambda item: (-item[1], item[0]))
    accepted = []
    for bin_idx, strength in candidates:
        ok = True
        for other_bin, _other_strength in accepted:
            dist = abs(bin_idx - other_bin)
            dist = min(dist, n - dist)
            if dist < MIN_SEP_BINS:
                ok = False
                break
        if ok:
            accepted.append((bin_idx, strength))
    accepted.sort()
    return accepted, sigma


def refined_angles(smoothed, sign, peaks):
    n = len(smoothed)
    angles = []
    for bin_idx, _strength in peaks:
        a = sign * smoothed[bin_idx - 1]
        b = sign * smoothed[bin_idx]
        c = sign * smoothed[(bin_idx + 1) % n]
        denom = a - 2.0 * b + c
        delta = 0.5 * (a - c) / denom if denom != 0.0 else 0.0
        if delta > 1.0:
            delta = 1.0
        if delta < -1.0:
            delta = -1.0
        angles.append(((bin_idx + 0.5 + delta) * 360.0 / n) % 360.0)
    angles.sort()
    return angles


def fourier_amps(smoothed):
    n = len(smoothed)
    amps = {}
    for m in range(8, 65):
        re = 0.0
        im = 0.0
        for k in range(n):
            phase = 2.0 * math.pi * m * k / n
            re += smoothed[k] * math.cos(phase)
            im -= smoothed[k] * math.sin(phase)
        amps[m] = 2.0 * math.hypot(re, im) / n
    return amps


def fourier_amp_m(values, m):
    n = len(values)
    re = 0.0
    im = 0.0
    for k in range(n):
        phase = 2.0 * math.pi * m * k / n
        re += values[k] * math.cos(phase)
        im -= values[k] * math.sin(phase)
    return 2.0 * math.hypot(re, im) / n


class XorShift:
    def __init__(self, seed):
        self.state = seed & ((1 << 64) - 1)
        assert self.state != 0

    def next(self):
        x = self.state
        x ^= (x << 13) & ((1 << 64) - 1)
        x ^= x >> 7
        x ^= (x << 17) & ((1 << 64) - 1)
        self.state = x & ((1 << 64) - 1)
        return self.state

    def shuffle(self, values):
        out = list(values)
        for i in range(len(out) - 1, 0, -1):
            j = self.next() % (i + 1)
            out[i], out[j] = out[j], out[i]
        return out


def amp_permutation_p(values, m, seed):
    observed = fourier_amp_m(values, m)
    rng = XorShift(seed)
    exceed = 0
    for _ in range(PERM_SHUFFLES):
        if fourier_amp_m(rng.shuffle(values), m) >= observed:
            exceed += 1
    return observed, exceed, (1.0 + exceed) / (1.0 + PERM_SHUFFLES)


def detector_census(series):
    detrended = {}
    rows_out = []
    for name in SIGNALS:
        smoothed = detrend_smooth(series[name])
        detrended[name] = smoothed
        amps = fourier_amps(smoothed)
        ranked = sorted(amps.items(), key=lambda kv: (-kv[1], kv[0]))
        neighbours = [amps[m] for m in range(24, 45) if m != 34]
        med_nb = median(neighbours)
        ratio = amps[34] / med_nb if med_nb > 0 else 0.0
        print("FOURIER signal=%s top5_m=%s amp34=%.5f "
              "amp34_over_median_m24_44=%.3f"
              % (name, ",".join("%d:%.5f" % (m, a) for m, a in ranked[:5]),
                 amps[34], ratio))
        for sign in (-1, 1):
            counts = []
            peaks_by_threshold = {}
            sigma = 0.0
            for threshold in THRESHOLDS:
                peaks, sigma = detect_peaks(smoothed, sign, threshold)
                counts.append(len(peaks))
                peaks_by_threshold[threshold] = peaks
            peaks4 = peaks_by_threshold[4.0]
            strengths = [s for _bin, s in peaks4]
            med_strength = median(strengths) if strengths else 0.0
            label = "%s_sign%+d" % (name, sign)
            print("DETECTOR %s sigma=%.5f count3=%d count4=%d count5=%d "
                  "median_strength4_sigma=%.2f"
                  % (label, sigma, counts[0], counts[1], counts[2],
                     med_strength))
            rows_out.append({
                "label": label, "signal": name, "sign": sign,
                "counts": counts, "peaks4": peaks4,
                "median_strength": med_strength, "amps": amps,
            })
    count4_values = [row["counts"][1] for row in rows_out]
    print("DETECTOR summary rows=%d count4_min=%d count4_median=%.1f "
          "count4_max=%d rows_count4_exact34=%d rows_count4_30_38=%d"
          % (len(rows_out), min(count4_values), median(count4_values),
             max(count4_values),
             sum(1 for c in count4_values if c == 34),
             sum(1 for c in count4_values if 30 <= c <= 38)))
    eligible = [row for row in rows_out
                if PRIMARY_MIN_PEAKS <= row["counts"][1]
                <= PRIMARY_MAX_PEAKS]
    eligible.sort(key=lambda row: (-row["median_strength"],
                                   SIGNALS.index(row["signal"]),
                                   row["sign"]))
    print("DETECTOR primary_eligible=%d top5=%s"
          % (len(eligible),
             ",".join("%s:n=%d:med=%.2f" % (row["label"],
                                            row["counts"][1],
                                            row["median_strength"])
                      for row in eligible[:5])))
    primary = eligible[0] if eligible else None
    return primary, detrended


def coin_lane(checker, rows, width, height):
    """Returns (gate_pass, extraction_ok, coin_generated)."""
    coin = locate_coin(rows, width, height)
    if coin is None:
        print("COIN diagnostic extraction_failed certificate_withheld=True")
        return False, False, 0
    radial_profile(rows, width, height, coin)
    series = rim_edge_signals(rows, width, height, coin)
    primary, detrended = detector_census(series)
    for name, seed in (("edge_sat", 0x13600001), ("grad_mag", 0x13600002)):
        amp, exceed, p_value = amp_permutation_p(detrended[name], 34, seed)
        print("PERM diagnostic signal=%s m=34 amp=%.5f exceed=%d/%d "
              "p=%.4f gates=False" % (name, amp, exceed, PERM_SHUFFLES,
                                      p_value))
    if primary is None:
        print("GATE coin primary_exists=False gate_pass=False "
              "coin_generated=0")
        return False, True, 0
    smoothed = detrended[primary["signal"]]
    peaks = primary["peaks4"]
    angles = refined_angles(smoothed, primary["sign"], peaks)
    count = len(angles)
    spacings = []
    for i in range(count):
        spacings.append((angles[(i + 1) % count] - angles[i]) % 360.0)
    cv = pstdev(spacings) / mean(spacings) if spacings and mean(spacings) \
        else 0.0
    print("TICKS primary=%s count=%d spacing_mean=%.2f spacing_min=%.2f "
          "spacing_max=%.2f spacing_cv=%.4f angles_deg=%s"
          % (primary["label"], count, mean(spacings), min(spacings),
             max(spacings), cv,
             ",".join("%.1f" % a for a in angles)))
    amps = primary["amps"]
    neighbours = [amps[m] for m in range(24, 45) if m != count]
    med_nb = median(neighbours) if neighbours else 0.0
    amp_ratio = amps.get(count, 0.0) / med_nb if med_nb > 0 else 0.0
    count_ok = GATE_COUNT_LO <= count <= GATE_COUNT_HI
    cv_ok = cv <= GATE_CV_MAX
    ratio_ok = amp_ratio >= GATE_AMP_RATIO_MIN
    p_value = None
    exceed = None
    if count_ok and cv_ok and ratio_ok:
        _amp, exceed, p_value = amp_permutation_p(
            smoothed, count, 0x13600003)
    p_ok = p_value is not None and p_value <= GATE_P_MAX
    gate_pass = count_ok and cv_ok and ratio_ok and p_ok
    print("GATE coin count_ok=%s cv_ok=%s amp_ratio=%.3f ratio_ok=%s "
          "perm_exceed=%s perm_p=%s p_ok=%s gate_pass=%s"
          % (count_ok, cv_ok, amp_ratio, ratio_ok,
             exceed, ("%.4f" % p_value) if p_value is not None else "not_run",
             p_ok, gate_pass))
    if not gate_pass:
        print("GATE coin_generated=0")
        return False, True, 0
    before = checker.generated
    edge = series["edge_sat"]
    strengths = dict((bin_idx, s) for bin_idx, s in peaks)
    streams = {
        "coin_angle_byte": bytes(
            int(a / 360.0 * 256.0) % 256 for a in angles),
        "coin_spacing_byte": bytes(
            min(255, int(round(sp * 16.0))) for sp in spacings),
        "coin_edge_byte": bytes(
            min(255, max(0, int(round(
                (edge[bin_idx] - 0.70) * 500.0))))
            for bin_idx, _s in peaks),
        "coin_strength_byte": bytes(
            min(255, int(round(strengths[bin_idx] * 16.0)))
            for bin_idx, _s in peaks),
    }
    for family in sorted(streams):
        stream = streams[family]
        for start in range(0, max(0, len(stream) - 31)):
            checker.add_bytes_both_endian(
                family, stream[start:start + 32])
        checker.add_bytes_both_endian(family, tile32(stream))
        checker.add_bytes_both_endian(family, tile32(stream[::-1]))
        checker.add_bytes_both_endian(family, pad_right32(stream))
    generated = checker.generated - before
    assert generated <= COIN_GENERATED_MAX, "coin generated bound"
    print("GATE coin_generated=%d" % generated)
    return True, True, generated


# ---------------------------------------------------------- cracking face

def cracking_lane(checker, rows):
    puzzle_date = datetime.date(2026, 6, 5)
    approval_lo = datetime.date(2026, 9, 1)
    approval_hi = datetime.date(2026, 9, 30)
    post_date = datetime.date(2026, 10, 7)
    assert puzzle_date < approval_lo <= approval_hi < post_date
    print("CHRONOLOGY puzzle=%s emoji18_approval_bounded=%s..%s "
          "author_post=%s puzzle_to_approval_days=%d..%d "
          "puzzle_to_post_days=%d approval_to_post_days=%d..%d"
          % (puzzle_date, approval_lo, approval_hi, post_date,
             (approval_lo - puzzle_date).days,
             (approval_hi - puzzle_date).days,
             (post_date - puzzle_date).days,
             (post_date - approval_hi).days,
             (post_date - approval_lo).days))
    print("CHRONOLOGY cracking_face_postdates_image=True "
          "in_image_as_approved_glyph=False")
    family = [(0x1FAEB, "cracking"), (0x1FAEA, "distorted"),
              (0x1FAE8, "shaking"), (0x1FAE0, "melting"),
              (0x1FAE9, "bags")]
    for cp, label in family:
        positions = [row[0] for row in rows if cp in row[2]]
        print("PRESENCE U+%04X %s count=%d positions=%s"
              % (cp, label, len(positions),
                 ",".join(str(p) for p in positions)))
    cracking_count = sum(1 for row in rows if 0x1FAEB in row[2])
    assert cracking_count == 0, "U+1FAEB absent from transcription"
    face_rows = [row for row in rows if "face" in row[3].lower()]
    face_positions = [row[0] for row in face_rows]
    print("PRESENCE face_name_rows=%d positions=%s arm_A=%d arm_B=%d "
          "sel9_overlap=%s"
          % (len(face_rows), ",".join(str(p) for p in face_positions),
             sum(1 for row in face_rows if row[1] == "A"),
             sum(1 for row in face_rows if row[1] == "B"),
             ",".join(str(p) for p in face_positions if p in SEL)))
    bases = []
    for cp, _label in family:
        ch = chr(cp)
        bases.append(ch.encode("utf-8"))
        bases.append(ch.encode("utf-16-be"))
        bases.append(cp.to_bytes(3, "big"))
        bases.append(cp.to_bytes(4, "big"))
        bases.append(str(cp).encode("ascii"))
        bases.append(("%x" % cp).encode("ascii"))
    assert len(bases) == 30
    phrases = ("cracking face", "cracking", "breaking", "crumbling",
               "masking", "resilience", "reveal", "tension",
               "transformation", "Cracking Face", "CRACKING FACE",
               "cracking-face", "cracking_face")
    for phrase in phrases:
        bases.append(phrase.encode("utf-8"))
    sequences = ("\U0001FAEB\U0001F500", "\U0001FAEB\U0001F504",
                 "\U0001F500\U0001FAEB", "\U0001F504\U0001FAEB")
    for seq in sequences:
        bases.append(seq.encode("utf-8"))
    chronology = ("2026-10-07", "2026/10/07", "2026-09", "Emoji 18.0",
                  "18.0", "1FAEB", "U+1FAEB")
    for item in chronology:
        bases.append(item.encode("ascii"))
    assert len(bases) == 54, "cracking base count"
    before = checker.generated
    for body in bases:
        checker.add_bytes_both_endian("cracking_tile", tile32(body))
        checker.add_bytes_both_endian("cracking_pad_right",
                                      pad_right32(body))
        checker.add_bytes_both_endian("cracking_pad_left",
                                      pad_left32(body))
        checker.add_bytes_both_endian("cracking_reversed_tile",
                                      tile32(body[::-1]))
        checker.add("cracking_raw", int.from_bytes(body, "big"))
        checker.add("cracking_raw", int.from_bytes(body, "little"))
    face_pos_stream = bytes(p % 256 for p in face_positions)
    face_low_stream = bytes(row[2][0] & 255 for row in face_rows)
    for family_name, stream in (("face_positions", face_pos_stream),
                                ("face_low_bytes", face_low_stream)):
        checker.add_bytes_both_endian(family_name, tile32(stream))
        checker.add_bytes_both_endian(family_name, pad_right32(stream))
        checker.add_bytes_both_endian(family_name, pad_left32(stream))
        checker.add_bytes_both_endian(family_name, tile32(stream[::-1]))
    generated = checker.generated - before
    assert generated == CRACKING_GENERATED, "cracking generated identity"
    print("CRACKING bases=%d expansions_per_base=10 face_streams=2 "
          "generated=%d" % (len(bases), generated))
    return generated


# ---------------------------------------------------------------- controls

def synthetic_controls():
    # Pure 34-cycle sinusoid at 0.5 sigma, both signs (seat 119
    # control; a sinusoid peak is ~0.95 robust sigma, so 4 sigma
    # would be a false control). Impulse ticks at 4 sigma: sparse
    # protrusions are what the gate detector must recover.
    planted = [1.0 + 0.01 * math.cos(2.0 * math.pi * 34 * k / BINS)
               for k in range(BINS)]
    smoothed = detrend_smooth(planted)
    for sign in (-1, 1):
        peaks, sigma = detect_peaks(smoothed, sign, 0.5)
        assert sigma > 0.0 and len(peaks) == 34, \
            "planted 34-cycle detector control"
    amp = fourier_amp_m(smoothed, 34)
    assert amp > 0.005, "planted amp34 control"
    # Tiny m=2 dither: without it most background bins share one
    # exact detrended value, MAD sigma is 0 and detect_peaks
    # returns no peaks at all (CI 48909893106/48912324361).
    impulses = [1.0 + 0.0001 * math.cos(2.0 * math.pi * 2 * k / BINS)
                for k in range(BINS)]
    for i in range(34):
        impulses[int(round(i * BINS / 34.0)) % BINS] += 0.02
    peaks, _sigma = detect_peaks(detrend_smooth(impulses), 1, 4.0)
    assert len(peaks) == 34, "planted impulse-tick control at 4 sigma"
    shading = [1.0 + 0.05 * math.cos(2.0 * math.pi * 2 * k / BINS)
               for k in range(BINS)]
    smooth_shading = detrend_smooth(shading)
    for sign in (-1, 1):
        peaks, _sigma = detect_peaks(smooth_shading, sign, 4.0)
        assert len(peaks) == 0, "smooth shading negative control"
    constant = detrend_smooth([1.0] * BINS)
    peaks, sigma = detect_peaks(constant, 1, 4.0)
    assert peaks == [] and sigma == 0.0, "constant series control"
    rng = XorShift(0x13600009)
    shuffled = rng.shuffle(list(range(64)))
    assert sorted(shuffled) == list(range(64)), "shuffle permutation"
    assert tile32(b"ab")[:5] == b"ababa"
    assert pad_left32(b"ab")[-2:] == b"ab"
    assert pad_right32(b"ab")[:2] == b"ab"
    print("SELFTEST planted34_sinusoid_both_signs_0p5sigma=True "
          "impulse_ticks34_4sigma=True shading_peaks4=0 "
          "constant_peaks=0 shuffle_ok=True")


def main():
    rows = load_rows()
    r_value, s_value, z_value, r_point, q_point = anchors(rows)
    evidence_items = evidence_audit()
    synthetic_controls()
    checker = Checker(r_value, s_value, z_value, r_point, q_point)
    cracking_generated = cracking_lane(checker, rows)
    png_rows, width, height = decode_png(PNG_PATH)
    gate_pass, extraction_ok, coin_generated = coin_lane(
        checker, png_rows, width, height)
    for family in sorted(checker.family_stats):
        gen, uniq = checker.family_stats[family]
        print("FAMILY %s generated=%d unique=%d" % (family, gen, uniq))
    assert checker.generated == cracking_generated + coin_generated
    assert checker.generated <= CRACKING_GENERATED + COIN_GENERATED_MAX
    assert checker.unique <= checker.generated
    assert checker.muls == 3 * checker.unique
    hits = checker.total_hits
    if hits > 0:
        verdict = "ASSIGNED_BY_HIT"
    elif not extraction_ok:
        verdict = "CERTIFICATE_WITHHELD_COIN_EXTRACTION"
    elif gate_pass:
        verdict = "COIN_NOT_RETIRED_GATE_ANOMALY_CRACKING_RETIRE"
    else:
        verdict = "RETIRE_AS_FLAVOUR_BOTH"
    print("CERTIFICATE verdict=%s evidence_items=%d coin_gate_pass=%s "
          "coin_extraction_ok=%s" % (verdict, evidence_items, gate_pass,
                                     extraction_ok))
    if verdict == "RETIRE_AS_FLAVOUR_BOTH":
        print("CERTIFICATE coin=flavour_or_pointer_only "
              "cracking_face=flavour_or_pointer_only "
              "revival=author_input_or_new_named_signal_only")
    print("CANDIDATES generated=%d unique=%d invalid=%d muls=%d hits=%d "
          "hits_by_role=k:%d,d:%d,c:%d,k_to_d:%d"
          % (checker.generated, checker.unique, checker.invalid,
             checker.muls, hits, checker.hits["k"], checker.hits["d"],
             checker.hits["c"], checker.hits["k_to_d"]))
    print("SUMMARY generated=%d unique=%d hits=%d elapsed=%.2fs"
          % (checker.generated, checker.unique, hits, elapsed()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
