#!/usr/bin/env python3
"""Seat 042: sel9 + arm-A transcription ground-truth census (CI only).

Best-effort consistency census, NOT glyph re-identification. Seat 024
showed shape descriptors do not identify glyphs; seats 016/029 showed
grey level / histogram shape vs CSV tone is chance-level. So pixel
flags here are disagreement suspects with stated confidence, never a
claimed corrected identity. A hit prints HIT plus a count only.
"""
import csv
import hashlib
import json
import math
import os
import re
import struct
import sys
import time
import unicodedata
import zlib
from collections import Counter, defaultdict

T0 = time.time()
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import oracle  # noqa: E402

SEL9 = [11, 41, 43, 91, 137, 161, 171, 177, 217]
TONES = {"default": 0, "light": 1, "medium-light": 2, "medium": 3,
         "medium-dark": 4, "dark": 5}
TONE_CPS = [0x1F3FB, 0x1F3FC, 0x1F3FD, 0x1F3FE, 0x1F3FF]
ZWJ = 0x200D
VS16 = 0xFE0F
GENDER = (0x2640, 0x2642)
FACING = 0x27A1
FE0F_EXPECTED = {0x2695, 0x2696, 0x2708, 0x2764, 0x2639, 0x2620,
                 0x26A0, 0x1F441}
GOLDEN = 2.39996322972865332


def median(vals):
    s = sorted(vals)
    n = len(s)
    if n == 0:
        return 0.0
    if n % 2:
        return float(s[n // 2])
    return 0.5 * (s[n // 2 - 1] + s[n // 2])


def pct_from_hist(hist, total, q):
    if total <= 0:
        return -1
    need = max(1, int(math.ceil(q * total)))
    acc = 0
    for i in range(256):
        acc += hist[i]
        if acc >= need:
            return i
    return 255


# ---------------------------------------------------------------- PNG
def bytewise_add(a_bytes, b_bytes):
    n = len(a_bytes)
    if n == 0:
        return bytearray()
    a = int.from_bytes(a_bytes, "little")
    b = int.from_bytes(b_bytes, "little")
    mask7 = int.from_bytes(b"\x7f" * n, "little")
    mask8 = int.from_bytes(b"\x80" * n, "little")
    out = ((a & mask7) + (b & mask7)) ^ ((a ^ b) & mask8)
    return bytearray(out.to_bytes(n, "little"))


def unfilter(ftype, row, prev, bpp):
    n = len(row)
    if ftype == 0:
        return bytearray(row)
    if ftype == 1:
        out = bytearray(row)
        shift = bpp
        while shift < n:
            shifted = bytearray(n)
            shifted[shift:] = out[:n - shift]
            out = bytewise_add(out, shifted)
            shift *= 2
        return out
    if ftype == 2:
        if prev is None:
            return bytearray(row)
        return bytewise_add(row, prev)
    out = bytearray(n)
    if ftype == 3:
        for i in range(n):
            left = out[i - bpp] if i >= bpp else 0
            up = prev[i] if prev is not None else 0
            out[i] = (row[i] + ((left + up) >> 1)) & 255
        return out
    if ftype == 4:
        for i in range(n):
            a = out[i - bpp] if i >= bpp else 0
            b = prev[i] if prev is not None else 0
            c = prev[i - bpp] if (prev is not None and i >= bpp) else 0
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
                pred = a
            elif pb <= pc:
                pred = b
            else:
                pred = c
            out[i] = (row[i] + pred) & 255
        return out
    raise ValueError("bad PNG filter type")


def decode_png_sampled(path):
    """Decode PNG (stdlib), return stride-2 sampled channel planes.

    Returns dict with width, height, sw, sh, r/g/b/a bytearrays of the
    sampled grid, chunk census and filter census.
    """
    data = open(path, "rb").read()
    assert data[:8] == b"\x89PNG\r\n\x1a\n", "PNG signature"
    pos = 8
    ihdr = None
    plte = None
    idat = []
    chunks = Counter()
    while pos + 8 <= len(data):
        length = struct.unpack(">I", data[pos:pos + 4])[0]
        ctype = data[pos + 4:pos + 8]
        payload = data[pos + 8:pos + 8 + length]
        crc_stored = struct.unpack(
            ">I", data[pos + 8 + length:pos + 12 + length])[0]
        assert zlib.crc32(ctype + payload) & 0xFFFFFFFF == crc_stored, \
            "PNG CRC mismatch"
        chunks[ctype.decode("latin1")] += 1
        if ctype == b"IHDR":
            ihdr = struct.unpack(">IIBBBBB", payload[:13])
        elif ctype == b"PLTE":
            plte = payload
        elif ctype == b"IDAT":
            idat.append(payload)
        pos += 12 + length
        if ctype == b"IEND":
            break
    assert ihdr is not None, "no IHDR"
    width, height, bitdepth, colortype, _comp, _filt, interlace = ihdr
    channels = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[colortype]
    raw = zlib.decompress(b"".join(idat))
    sw = (width + 1) // 2
    sh = (height + 1) // 2
    planes = [bytearray(sw * sh) for _ in range(4)]
    planes[3] = bytearray(b"\xff" * (sw * sh))
    filters = Counter()
    if interlace == 1:
        passes = [(0, 0, 8, 8), (4, 0, 8, 8), (0, 4, 4, 8),
                  (2, 0, 4, 4), (0, 2, 2, 4), (1, 0, 2, 2),
                  (0, 1, 1, 2)]
    else:
        passes = [(0, 0, 1, 1)]
    offset = 0
    for (x0, y0, dx, dy) in passes:
        pw = max(0, (width - x0 + dx - 1) // dx)
        ph = max(0, (height - y0 + dy - 1) // dy)
        if pw == 0 or ph == 0:
            continue
        bpp = max(1, (channels * bitdepth + 7) // 8)
        rowbytes = (pw * channels * bitdepth + 7) // 8
        prev = None
        for py in range(ph):
            ftype = raw[offset]
            filters[ftype] += 1
            row = raw[offset + 1:offset + 1 + rowbytes]
            offset += 1 + rowbytes
            recon = unfilter(ftype, row, prev, bpp)
            prev = recon
            y = y0 + py * dy
            if y % 2:
                continue
            sy = y // 2
            base = sy * sw
            if dx % 2 == 0:
                if x0 % 2:
                    continue
                px_range = range(pw)
            else:
                px_range = range(x0 % 2, pw, 2)
            for px in px_range:
                x = x0 + px * dx
                vals = pixel_values(recon, px, channels, bitdepth,
                                    colortype, plte)
                idx = base + x // 2
                planes[0][idx] = vals[0]
                planes[1][idx] = vals[1]
                planes[2][idx] = vals[2]
                planes[3][idx] = vals[3]
    return {"width": width, "height": height, "bitdepth": bitdepth,
            "colortype": colortype, "interlace": interlace,
            "sw": sw, "sh": sh, "planes": planes, "chunks": chunks,
            "filters": filters, "sha256": hashlib.sha256(data).hexdigest()}


def pixel_values(row, px, channels, bitdepth, colortype, plte):
    if bitdepth == 8:
        o = px * channels
        comp = [row[o + i] for i in range(channels)]
    elif bitdepth == 16:
        o = px * channels * 2
        comp = [row[o + 2 * i] for i in range(channels)]
    elif bitdepth < 8:
        per = 8 // bitdepth
        byte = row[px // per]
        shift = 8 - bitdepth * (px % per + 1)
        v = (byte >> shift) & ((1 << bitdepth) - 1)
        v = v * 255 // ((1 << bitdepth) - 1)
        comp = [v]
    else:
        raise ValueError("unsupported bit depth")
    if colortype == 0:
        return (comp[0], comp[0], comp[0], 255)
    if colortype == 2:
        return (comp[0], comp[1], comp[2], 255)
    if colortype == 3:
        idx = comp[0]
        if bitdepth < 8:
            per = 8 // bitdepth
            byte = row[px // per]
            shift = 8 - bitdepth * (px % per + 1)
            idx = (byte >> shift) & ((1 << bitdepth) - 1)
        o = idx * 3
        return (plte[o], plte[o + 1], plte[o + 2], 255)
    if colortype == 4:
        return (comp[0], comp[0], comp[0], comp[1])
    return (comp[0], comp[1], comp[2], comp[3])


# ------------------------------------------------------------ geometry
def build_integral(fg, sw, sh):
    # stride-4 grid: sampled indices even in both axes
    gw = (sw + 1) // 2
    gh = (sh + 1) // 2
    integ = [[0] * (gw + 1) for _ in range(gh + 1)]
    for gy in range(gh):
        rowsum = 0
        sy = gy * 2
        src = sy * sw
        above = integ[gy]
        cur = integ[gy + 1]
        for gx in range(gw):
            rowsum += fg[src + gx * 2]
            cur[gx + 1] = above[gx + 1] + rowsum
    return integ, gw, gh


def box_density(integ, gw, gh, cx, cy):
    gx = int(cx // 4)
    gy = int(cy // 4)
    x1 = max(0, gx - 4)
    x2 = min(gw, gx + 5)
    y1 = max(0, gy - 4)
    y2 = min(gh, gy + 5)
    return (integ[y2][x2] - integ[y1][x2] - integ[y2][x1]
            + integ[y1][x1])


def centers_for(sign, off, scale, theta, cx, cy, step):
    out = []
    for n in range(0, 256, step):
        r = scale * math.sqrt(n + off)
        ang = theta + sign * n * GOLDEN
        out.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    return out


def score_params(integ, gw, gh, sign, off, scale, theta, cx, cy):
    total = 0
    covered = 0
    for (x, y) in centers_for(sign, off, scale, theta, cx, cy, 1):
        d = box_density(integ, gw, gh, x, y)
        total += d
        if d >= 5:
            covered += 1
    return total, covered


def fit_geometry(integ, gw, gh, cx0, cy0, r_outer):
    configs = []
    plan = []
    for off in (0.5, 1.0, 2.0, 4.0):
        for fac in (0.94, 0.97, 1.0, 1.03):
            plan.append((-1, off, fac))
    for off in (1.0, 2.0):
        for fac in (0.97, 1.0):
            plan.append((1, off, fac))
    theta_evals = 0
    for (sign, off, fac) in plan:
        scale = fac * max(10.0, (r_outer - 40.0)) / math.sqrt(255.0 + off)
        units = []
        for n in range(0, 256, 4):
            r = scale * math.sqrt(n + off)
            ang = sign * n * GOLDEN
            units.append((r * math.cos(ang), r * math.sin(ang)))
        best = None
        for deg in range(360):
            theta_evals += 1
            theta = math.radians(deg)
            ct = math.cos(theta)
            st = math.sin(theta)
            total = 0
            for (ux, uy) in units:
                total += box_density(integ, gw, gh,
                                     cx0 + ux * ct - uy * st,
                                     cy0 + ux * st + uy * ct)
            if best is None or total > best[0]:
                best = (total, theta)
        configs.append((best[0], sign, off, scale, best[1], cx0, cy0))
    configs.sort(reverse=True)
    refined = []
    for cfg in configs[:6]:
        _score, sign, off, scale, theta, cx, cy = cfg
        cur, cov = score_params(integ, gw, gh, sign, off, scale,
                                theta, cx, cy)
        steps = [(0.02, 2.0, 16.0), (0.01, 1.0, 8.0),
                 (0.005, 0.5, 4.0), (0.0025, 0.25, 2.0),
                 (0.0012, 0.12, 1.0)]
        for (dtheta, dscale, dcen) in steps:
            improved = True
            rounds = 0
            while improved and rounds < 12:
                improved = False
                rounds += 1
                trials = [(theta + dtheta, scale, cx, cy),
                          (theta - dtheta, scale, cx, cy),
                          (theta, scale + dscale, cx, cy),
                          (theta, scale - dscale, cx, cy),
                          (theta, scale, cx + dcen, cy),
                          (theta, scale, cx - dcen, cy),
                          (theta, scale, cx, cy + dcen),
                          (theta, scale, cx, cy - dcen)]
                for (t2, s2, x2, y2) in trials:
                    sc, cv = score_params(integ, gw, gh, sign, off,
                                          s2, t2, x2, y2)
                    if sc > cur:
                        cur, cov = sc, cv
                        theta, scale, cx, cy = t2, s2, x2, y2
                        improved = True
        refined.append((cur, cov, sign, off, scale, theta, cx, cy))
    refined.sort(reverse=True)
    return refined, theta_evals


# --------------------------------------------------------- transcription
def load_rows():
    path = os.path.join(ROOT, "experiments",
                        "002-emoji-transcription", "transcription.csv")
    rows = []
    with open(path, newline="", encoding="utf-8") as fh:
        for rec in csv.DictReader(fh):
            cps = [int(tok, 16) for tok in rec["codepoints_hex"].split()]
            tone_field = rec["skin_tone"].strip()
            if tone_field in ("default", "none"):
                tone_list = [TONES[tone_field]] if tone_field == "default" else []
            else:
                tone_list = [TONES[t.strip()]
                             for t in tone_field.split("+")]
            rows.append({
                "index": int(rec["index"]), "arm": rec["arm"].strip(),
                "glyph": rec["glyph"], "cps": cps, "name": rec["name"],
                "tone_field": tone_field, "tone_list": tone_list,
                "confidence": rec["confidence"].strip(),
                "notes": rec["notes"]})
    rows.sort(key=lambda r: r["index"])
    return rows


def stripped_key(cps):
    out = []
    for i, cp in enumerate(cps):
        if cp in TONE_CPS or cp == VS16 or cp in GENDER or cp == FACING:
            continue
        if cp == ZWJ and i + 1 < len(cps) and \
                (cps[i + 1] in GENDER or cps[i + 1] == FACING):
            continue
        out.append(cp)
    while out and out[-1] == ZWJ:
        out.pop()
    return tuple(out)


def rgi_flags(row):
    """Sequence-grammar flags. Structural only; no identity claim."""
    cps = row["cps"]
    flags = []
    tone_cps = [cp for cp in cps if cp in TONE_CPS]
    expected = [t for t in row["tone_list"] if t > 0]
    if len(tone_cps) != len(expected):
        flags.append("tone_count_mismatch")
    elif [TONE_CPS.index(cp) + 1 for cp in tone_cps] != expected:
        flags.append("tone_value_mismatch")
    for i, cp in enumerate(cps):
        prev = cps[i - 1] if i > 0 else None
        nxt = cps[i + 1] if i + 1 < len(cps) else None
        if cp in TONE_CPS and (prev is None or prev in TONE_CPS
                               or prev in (ZWJ, VS16) or prev in GENDER):
            flags.append("tone_position")
        if cp == ZWJ and (prev is None or nxt is None or prev == ZWJ
                          or nxt == ZWJ):
            flags.append("zwj_position")
        if cp in GENDER and (prev != ZWJ or nxt != VS16):
            flags.append("gender_sequence")
        if cp == FACING and (prev != ZWJ or nxt != VS16):
            flags.append("facing_sequence")
        if cp == VS16 and (prev is None or prev == ZWJ
                           or prev in TONE_CPS):
            flags.append("vs16_position")
        if cp in FE0F_EXPECTED and nxt != VS16:
            flags.append("missing_expected_vs16")
    if len(cps) == 1 and cps[0] < 0x1F000 and cps[0] not in TONE_CPS:
        flags.append("bmp_standalone_vs16_ambiguity")
    # name tone words vs tone field
    name_tones = []
    for m in re.finditer(r"(medium-light|medium-dark|medium|light|dark)"
                         r" skin tone", row["name"]):
        name_tones.append(TONES[m.group(1)])
    if name_tones != expected:
        flags.append("name_tone_mismatch")
    if row["tone_field"] in ("default", "none") and \
            "skin tone" in row["name"]:
        flags.append("name_tone_mismatch")
    # glyph notation tone digits vs tone field
    digits = [int(d) for d in re.findall(r"\.([0-5])(?![0-9])",
                                         row["glyph"])]
    want_digits = row["tone_list"] if row["tone_list"] else []
    if row["tone_field"] == "none":
        want_digits = []
    if digits != want_digits:
        flags.append("notation_digit_mismatch")
    # codepoints unknown to this Python unicodedata: version suspect
    for cp in cps:
        if cp in (ZWJ, VS16) or cp in TONE_CPS or cp in GENDER:
            continue
        if unicodedata.name(chr(cp), None) is None:
            flags.append("codepoint_unknown_to_unicodedata")
            break
    return sorted(set(flags))


def low_bytes(cps):
    return bytes(cp & 255 for cp in cps)


# ---------------------------------------------------------------- main
def main():
    puzzle = json.load(open(os.path.join(ROOT, "data", "puzzle.json")))
    rows = load_rows()
    assert len(rows) == 256, "row count"
    assert [r["index"] for r in rows] == list(range(1, 257)), "indices"
    arm_a = [r for r in rows if r["arm"] == "A"]
    assert len(arm_a) == 128, "arm A count"
    assert all(r["index"] % 2 == 1 for r in arm_a), "arm A parity"
    by_index = dict((r["index"], r) for r in rows)
    header, r_val, s_val = oracle.decode_signature()
    s_bytes = [b for b in s_val.to_bytes(32, "big") if b != 0]
    assert header == 39, "signature header"
    assert sorted(s_bytes) == SEL9, "sel9 positions from s bytes"
    assert all(by_index[i]["arm"] == "A" for i in SEL9), "sel9 arm A"
    body = b"".join(low_bytes(by_index[i]["cps"]) for i in SEL9)
    assert len(body) == 32, "sel9 body length"
    x_h = int.from_bytes(body, "big")
    y2 = (pow(x_h, 3, oracle.P) + 7) % oracle.P
    y_h = pow(y2, (oracle.P + 1) // 4, oracle.P)
    assert y_h * y_h % oracle.P == y2, "H on curve"
    assert oracle.mul_jac(1) == oracle.G, "mul_jac control"
    print("ANCHOR rows=256 arm_a=128 sel9=%s body_len=32 on_curve=1"
          % ",".join(str(i) for i in SEL9))
    print("ANCHOR unicodedata_version=%s" % unicodedata.unidata_version)

    # ---- image decode + foreground
    img = decode_png_sampled(os.path.join(ROOT, "assets", "puzzle.png"))
    assert img["sha256"] == puzzle["image"]["sha256"], "png sha256"
    assert (img["width"], img["height"]) == (2048, 2048), "png size"
    print("PNG size=%dx%d bitdepth=%d colortype=%d interlace=%d "
          "chunks=%s filters=%s" % (
              img["width"], img["height"], img["bitdepth"],
              img["colortype"], img["interlace"],
              dict(img["chunks"]), dict(img["filters"])))
    sw, sh = img["sw"], img["sh"]
    pr, pg, pb, pa = img["planes"]
    total_sampled = sw * sh
    transparent = sum(1 for v in pa if v < 128)
    bg_counter = Counter()
    for i in range(0, total_sampled, 16):
        bg_counter[(pr[i], pg[i], pb[i])] += 1
    bg = bg_counter.most_common(1)[0][0]
    alpha_rule = transparent > 0.20 * total_sampled
    fg = bytearray(total_sampled)
    xs, ys, greys, sats, exacts = [], [], [], [], []
    sat_x = sat_y = sat_n = 0
    for sy in range(sh):
        base = sy * sw
        y = sy * 2
        for sx in range(sw):
            i = base + sx
            if pa[i] < 128:
                continue
            rv, gv, bv = pr[i], pg[i], pb[i]
            if not alpha_rule:
                dist = max(abs(rv - bg[0]), abs(gv - bg[1]),
                           abs(bv - bg[2]))
                if dist <= 24:
                    continue
            fg[i] = 1
            grey = (2126 * rv + 7152 * gv + 722 * bv) // 10000
            sat = max(rv, gv, bv) - min(rv, gv, bv)
            xs.append(sx * 2)
            ys.append(y)
            greys.append(grey)
            sats.append(sat)
            exacts.append(1 if rv == gv == bv else 0)
            if sat > 70:
                sat_x += sx * 2
                sat_y += y
                sat_n += 1
    print("MASK sampled=%d transparent=%d alpha_rule=%d bg=%s fg=%d "
          "saturated=%d" % (total_sampled, transparent,
                            1 if alpha_rule else 0, bg, len(xs), sat_n))
    if sat_n >= 50:
        coin_cx = sat_x / sat_n
        coin_cy = sat_y / sat_n
        coin_r = math.sqrt(sat_n * 4.0 / math.pi)
    else:
        coin_cx, coin_cy, coin_r = 1024.0, 1024.0, 0.0
    print("COIN centre=%.1f,%.1f radius_est=%.1f" % (coin_cx, coin_cy,
                                                     coin_r))
    # outer radius percentile from foreground (10px bins)
    rbins = Counter()
    for i in range(len(xs)):
        if sats[i] > 70:
            continue
        d = math.hypot(xs[i] - coin_cx, ys[i] - coin_cy)
        rbins[int(d // 10)] += 1
    glyph_fg = sum(rbins.values())
    acc = 0
    r_outer = 950.0
    for b in sorted(rbins):
        acc += rbins[b]
        if acc >= 0.995 * glyph_fg:
            r_outer = (b + 1) * 10.0
            break
    print("RADIUS glyph_fg=%d r_p995=%.0f" % (glyph_fg, r_outer))

    integ, gw, gh = build_integral(fg, sw, sh)
    refined, theta_evals = fit_geometry(integ, gw, gh, coin_cx, coin_cy,
                                        r_outer)
    for rank, cfg in enumerate(refined):
        print("MODEL rank=%d density=%d covered=%d sign=%d off=%.1f "
              "scale=%.3f theta=%.5f centre=%.1f,%.1f" % (
                  rank, cfg[0], cfg[1], cfg[2], cfg[3], cfg[4], cfg[5],
                  cfg[6], cfg[7]))
    _dens, covered, sign, off, scale, theta, ccx, ccy = refined[0]
    geom_trusted = 1 if (sign == -1 and covered >= 200) else 0
    print("GEOMETRY chosen_sign=%d covered=%d trusted=%d theta_evals=%d"
          % (sign, covered, geom_trusted, theta_evals))
    centers = centers_for(sign, off, scale, theta, ccx, ccy, 1)

    # ---- assign foreground pixels to nearest centre
    buckets = defaultdict(list)
    for n, (cx, cy) in enumerate(centers):
        buckets[(int(cx // 128), int(cy // 128))].append(n)
    cells = []
    for n in range(256):
        cells.append({"area": 0, "sumx": 0, "sumy": 0, "hist": [0] * 256,
                      "satsum": 0, "exact": 0, "ambig": 0,
                      "minx": 9999, "miny": 9999, "maxx": -1, "maxy": -1,
                      "distsum": 0.0})
    unassigned = coin_excluded = sat_excluded = 0
    for i in range(len(xs)):
        x, y = xs[i], ys[i]
        if sats[i] > 70:
            sat_excluded += 1
            continue
        if coin_r > 0 and math.hypot(x - coin_cx, y - coin_cy) < coin_r:
            coin_excluded += 1
            continue
        bx, by = int(x // 128), int(y // 128)
        best = -1
        best_d2 = 1e18
        second_d2 = 1e18
        for dbx in (-1, 0, 1):
            for dby in (-1, 0, 1):
                for n in buckets.get((bx + dbx, by + dby), ()):
                    cx, cy = centers[n]
                    d2 = (x - cx) * (x - cx) + (y - cy) * (y - cy)
                    if d2 < best_d2:
                        second_d2 = best_d2
                        best_d2 = d2
                        best = n
                    elif d2 < second_d2:
                        second_d2 = d2
        if best < 0 or best_d2 > 110.0 * 110.0:
            unassigned += 1
            continue
        cell = cells[best]
        cell["area"] += 1
        cell["sumx"] += x
        cell["sumy"] += y
        cell["hist"][greys[i]] += 1
        cell["satsum"] += sats[i]
        cell["exact"] += exacts[i]
        cell["distsum"] += math.sqrt(best_d2)
        if math.sqrt(second_d2) - math.sqrt(best_d2) < 10.0:
            cell["ambig"] += 1
        if x < cell["minx"]:
            cell["minx"] = x
        if x > cell["maxx"]:
            cell["maxx"] = x
        if y < cell["miny"]:
            cell["miny"] = y
        if y > cell["maxy"]:
            cell["maxy"] = y
    print("ASSIGN fg=%d unassigned=%d coin_excluded=%d sat_excluded=%d"
          % (len(xs), unassigned, coin_excluded, sat_excluded))

    # per-cell derived stats
    for n in range(256):
        cell = cells[n]
        area = cell["area"]
        cx, cy = centers[n]
        cell["pred"] = (cx, cy)
        cell["box_density"] = box_density(integ, gw, gh, cx, cy)
        if area > 0:
            cell["centroid"] = (cell["sumx"] / area, cell["sumy"] / area)
            cell["residual"] = math.hypot(cell["centroid"][0] - cx,
                                          cell["centroid"][1] - cy)
            hist = cell["hist"]
            cell["mean"] = sum(g * hist[g] for g in range(256)) / area
            cell["p10"] = pct_from_hist(hist, area, 0.10)
            cell["p25"] = pct_from_hist(hist, area, 0.25)
            cell["p50"] = pct_from_hist(hist, area, 0.50)
            cell["p75"] = pct_from_hist(hist, area, 0.75)
            cell["p90"] = pct_from_hist(hist, area, 0.90)
            cell["dark64"] = sum(hist[:64]) / area
            cell["dark128"] = sum(hist[:128]) / area
            cell["light192"] = sum(hist[192:]) / area
            cell["modal"] = max(range(256), key=lambda g: hist[g])
            ent = 0.0
            for b in range(32):
                mass = sum(hist[b * 8:(b + 1) * 8]) / area
                if mass > 0:
                    ent -= mass * math.log(mass, 2)
            cell["entropy32"] = ent
            cell["hist16"] = [sum(hist[b * 16:(b + 1) * 16])
                              for b in range(16)]
            bw = cell["maxx"] - cell["minx"] + 2
            bh = cell["maxy"] - cell["miny"] + 2
            cell["bbox"] = (bw, bh)
            cell["aspect"] = bw / float(bh)
            cell["density"] = area * 4.0 / float(bw * bh)
            cell["ambig_frac"] = cell["ambig"] / area
            cell["exact_frac"] = cell["exact"] / area
            cell["sat_mean"] = cell["satsum"] / area
        else:
            cell["centroid"] = (cx, cy)
            cell["residual"] = -1.0
            cell["mean"] = cell["entropy32"] = -1.0
            cell["p10"] = cell["p25"] = cell["p50"] = -1
            cell["p75"] = cell["p90"] = cell["modal"] = -1
            cell["dark64"] = cell["dark128"] = cell["light192"] = -1.0
            cell["hist16"] = [0] * 16
            cell["bbox"] = (0, 0)
            cell["aspect"] = cell["density"] = -1.0
            cell["ambig_frac"] = cell["exact_frac"] = -1.0
            cell["sat_mean"] = -1.0
    filled = [n for n in range(256) if cells[n]["area"] >= 20]
    empty = [n + 1 for n in range(256) if cells[n]["area"] < 20]
    print("CELLS filled=%d empty_or_low=%d indices=%s" % (
        len(filled), len(empty), ",".join(str(i) for i in empty)))

    # ---- transcription-internal consistency census
    exact_groups = defaultdict(list)
    strip_groups = defaultdict(list)
    first_groups = defaultdict(list)
    for row in rows:
        exact_groups[tuple(row["cps"])].append(row["index"])
        strip_groups[stripped_key(row["cps"])].append(row["index"])
        first_groups[row["cps"][0]].append(row["index"])
    dup_exact = [v for v in exact_groups.values() if len(v) > 1]
    print("CENSUS exact_dup_groups=%d stripped_unique=%d "
          "stripped_collision_groups=%d first_cp_unique=%d" % (
              len(dup_exact), len(strip_groups),
              sum(1 for v in strip_groups.values() if len(v) > 1),
              len(first_groups)))
    for row in rows:
        row["rgi"] = rgi_flags(row)
        row["strip_mates"] = [i for i in strip_groups[stripped_key(
            row["cps"])] if i != row["index"]]
        row["first_mates"] = [i for i in first_groups[row["cps"][0]]
                              if i != row["index"]]
    flag_counter = Counter()
    for row in arm_a:
        for fl in row["rgi"]:
            flag_counter[fl] += 1
    print("CENSUS arm_a_rgi_flags=%s" % dict(flag_counter))
    print("CENSUS arm_a_confidence=%s" % dict(Counter(
        r["confidence"] for r in arm_a)))
    print("CENSUS arm_a_tone=%s" % dict(Counter(
        r["tone_field"] for r in arm_a)))
    print("CENSUS arm_a_stripped_collision_rows=%d "
          "sel9_stripped_collision_rows=%d" % (
              sum(1 for r in arm_a if r["strip_mates"]),
              sum(1 for i in SEL9 if by_index[i]["strip_mates"])))

    # ---- tone plausibility from grey DISTRIBUTION (weak, seats 016/029)
    features = ["p10", "p25", "p50", "modal", "dark128", "light192",
                "entropy32"]
    direction = {"p10": -1, "p25": -1, "p50": -1, "modal": -1,
                 "dark128": 1, "light192": -1}  # darker tone: sign
    tone_stats = {}
    for tone in range(0, 6):
        members = [r for r in rows if r["tone_list"] == [tone]
                   and cells[r["index"] - 1]["area"] >= 20]
        tone_stats[tone] = {}
        for feat in features:
            vals = [cells[r["index"] - 1][feat] for r in members]
            med = median(vals)
            mad = median([abs(v - med) for v in vals])
            tone_stats[tone][feat] = (med, max(mad, 1e-6), len(vals))
        print("TONEGROUP tone=%d n=%d p50_med=%.1f dark128_med=%.3f "
              "light192_med=%.3f entropy_med=%.3f" % (
                  tone, len(members), tone_stats[tone]["p50"][0],
                  tone_stats[tone]["dark128"][0],
                  tone_stats[tone]["light192"][0],
                  tone_stats[tone]["entropy32"][0]))
    pair_checks = pair_concordant = 0
    for row in rows:
        cell = cells[row["index"] - 1]
        row["tone_outlier"] = -1.0
        row["concordance"] = -1.0
        row["concordance_mates"] = 0
        if len(row["tone_list"]) != 1 or cell["area"] < 20:
            continue
        tone = row["tone_list"][0]
        zs = []
        for feat in features:
            med, mad, _n = tone_stats[tone][feat]
            zs.append(abs(cell[feat] - med) / (1.4826 * mad))
        row["tone_outlier"] = median(zs)
        # same stripped-base mates with a different single tone
        conc = tot = 0
        mates = 0
        for mi in row["strip_mates"]:
            mate = by_index[mi]
            mcell = cells[mi - 1]
            if len(mate["tone_list"]) != 1 or mcell["area"] < 20:
                continue
            if mate["tone_list"][0] == tone:
                continue
            mates += 1
            darker = 1 if tone > mate["tone_list"][0] else -1
            for feat, sgn in direction.items():
                diff = cell[feat] - mcell[feat]
                expect = sgn * darker
                tot += 1
                if diff == 0:
                    conc += 0.5
                elif (diff > 0) == (expect > 0):
                    conc += 1.0
        row["concordance_mates"] = mates
        if tot:
            row["concordance"] = conc / tot
            if row["arm"] == "A":
                pair_checks += tot
                pair_concordant += conc
    print("TONECHECK arm_a_same_base_feature_checks=%d concordance=%.3f "
          "(0.5 is chance; seats 016/029 say expect near chance)" % (
              pair_checks,
              pair_concordant / pair_checks if pair_checks else -1))

    # ---- suspect census for arm A (confidence labelled, no glyph ID)
    arm_a_areas = [cells[r["index"] - 1]["area"] for r in arm_a
                   if cells[r["index"] - 1]["area"] >= 20]
    med_area = median(arm_a_areas)
    print("CENSUS arm_a_median_filled_area=%.0f" % med_area)
    for row in arm_a:
        cell = cells[row["index"] - 1]
        reasons = []
        score = 0
        if row["confidence"] == "low":
            score += 3
            reasons.append("transcription_confidence_low")
        elif row["confidence"] == "medium":
            score += 2
            reasons.append("transcription_confidence_medium")
        for fl in row["rgi"]:
            if fl == "bmp_standalone_vs16_ambiguity":
                score += 1
            elif fl == "codepoint_unknown_to_unicodedata":
                score += 1
            else:
                score += 3
            reasons.append("rgi:" + fl)
        if not geom_trusted:
            reasons.append("geometry_untrusted_not_scored")
        elif cell["area"] < 20:
            score += 3
            reasons.append("geometry_empty_or_low_cell")
        else:
            if cell["area"] < 0.35 * med_area:
                score += 2
                reasons.append("geometry_low_area")
            if cell["area"] > 2.2 * med_area:
                score += 2
                reasons.append("geometry_high_area_merged_suspect")
            if cell["residual"] > 40:
                score += 2
                reasons.append("geometry_centroid_residual_high")
            elif cell["residual"] > 25:
                score += 1
                reasons.append("geometry_centroid_residual_watch")
            if cell["box_density"] < 5:
                score += 2
                reasons.append("geometry_centre_density_low")
            if cell["ambig_frac"] > 0.35:
                score += 1
                reasons.append("geometry_assignment_ambiguous")
            if cell["aspect"] > 2.5 or cell["aspect"] < 0.4:
                score += 1
                reasons.append("geometry_bbox_aspect_extreme")
        tone_watch = (row["tone_outlier"] >= 2.5 or
                      (row["concordance_mates"] >= 2 and
                       0 <= row["concordance"] <= 0.35))
        tone_suspect = (row["tone_outlier"] >= 2.5 and
                        row["concordance_mates"] >= 2 and
                        0 <= row["concordance"] <= 0.35)
        if tone_suspect:
            score += 2
            reasons.append("tone_grey_distribution_suspect_lowconf")
        elif tone_watch:
            score += 1
            reasons.append("tone_grey_distribution_watch_lowconf")
        row["suspect_score"] = score
        row["suspect_reasons"] = reasons
        if any(r.startswith("rgi:") and "ambiguity" not in r
               and "unknown" not in r for r in reasons):
            row["suspect_confidence"] = "medium_structural"
        elif score >= 3:
            row["suspect_confidence"] = "medium"
        elif score >= 1:
            row["suspect_confidence"] = "low_watch"
        else:
            row["suspect_confidence"] = "none"
    suspects = [r for r in arm_a if r["suspect_score"] >= 2]
    watch = [r for r in arm_a if r["suspect_score"] == 1]
    clean = [r for r in arm_a if r["suspect_score"] == 0]
    print("SUSPECT arm_a_suspect_ge2=%d watch_eq1=%d clean=%d "
          "sel9_suspect=%d sel9_watch=%d sel9_clean=%d" % (
              len(suspects), len(watch), len(clean),
              sum(1 for i in SEL9 if by_index[i]["suspect_score"] >= 2),
              sum(1 for i in SEL9 if by_index[i]["suspect_score"] == 1),
              sum(1 for i in SEL9 if by_index[i]["suspect_score"] == 0)))
    reason_counter = Counter()
    for row in arm_a:
        for reason in row["suspect_reasons"]:
            reason_counter[reason] += 1
    print("SUSPECT arm_a_reason_census=%s" % dict(reason_counter))

    def cell_line(tag, row):
        cell = cells[row["index"] - 1]
        print("%s index=%d arm=%s tone=%s conf=%s name=%s cps=%s "
              "area=%d pred=%.0f,%.0f centroid=%.0f,%.0f residual=%.1f "
              "boxdens=%d bbox=%dx%d aspect=%.2f density=%.2f "
              "ambig=%.2f grey_mean=%.1f p10=%d p25=%d p50=%d p75=%d "
              "p90=%d modal=%d dark64=%.3f dark128=%.3f light192=%.3f "
              "entropy32=%.2f exact_grey=%.2f sat_mean=%.1f "
              "hist16=%s strip_mates=%s first_mates=%d rgi=%s "
              "tone_outlier=%.2f concordance=%.2f mates=%d "
              "suspect_score=%d suspect_conf=%s reasons=%s" % (
                  tag, row["index"], row["arm"], row["tone_field"],
                  row["confidence"], row["name"],
                  " ".join("%X" % cp for cp in row["cps"]),
                  cell["area"], cell["pred"][0], cell["pred"][1],
                  cell["centroid"][0], cell["centroid"][1],
                  cell["residual"], cell["box_density"],
                  cell["bbox"][0], cell["bbox"][1], cell["aspect"],
                  cell["density"], cell["ambig_frac"], cell["mean"],
                  cell["p10"], cell["p25"], cell["p50"], cell["p75"],
                  cell["p90"], cell["modal"], cell["dark64"],
                  cell["dark128"], cell["light192"], cell["entropy32"],
                  cell["exact_frac"], cell["sat_mean"],
                  ",".join(str(v) for v in cell["hist16"]),
                  ",".join(str(i) for i in row["strip_mates"]) or "-",
                  len(row["first_mates"]),
                  ",".join(row["rgi"]) or "-",
                  row["tone_outlier"], row["concordance"],
                  row["concordance_mates"], row["suspect_score"],
                  row["suspect_confidence"],
                  ";".join(row["suspect_reasons"]) or "-"))

    for i in SEL9:
        cell_line("SEL9", by_index[i])
    ranked = sorted(arm_a, key=lambda r: (-r["suspect_score"],
                                          r["index"]))
    for row in ranked[:32]:
        if row["suspect_score"] > 0:
            cell_line("SUSPECTROW", row)

    # ---- CSV output for all arm-A rows (CI-generated, own directory)
    out_path = os.path.join(HERE, "arm_a_cells.csv")
    with open(out_path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(["index", "arm", "name", "confidence",
                         "tone_field", "codepoints_hex", "area",
                         "pred_x", "pred_y", "centroid_x", "centroid_y",
                         "residual", "box_density", "bbox_w", "bbox_h",
                         "aspect", "density", "ambig_frac", "grey_mean",
                         "p10", "p25", "p50", "p75", "p90", "modal",
                         "dark64", "dark128", "light192", "entropy32",
                         "exact_grey_frac", "sat_mean", "hist16",
                         "strip_mates", "rgi_flags", "tone_outlier",
                         "concordance", "concordance_mates",
                         "suspect_score", "suspect_confidence",
                         "suspect_reasons"])
        for row in arm_a:
            cell = cells[row["index"] - 1]
            writer.writerow([
                row["index"], row["arm"], row["name"], row["confidence"],
                row["tone_field"],
                " ".join("%X" % cp for cp in row["cps"]), cell["area"],
                "%.1f" % cell["pred"][0], "%.1f" % cell["pred"][1],
                "%.1f" % cell["centroid"][0],
                "%.1f" % cell["centroid"][1], "%.1f" % cell["residual"],
                cell["box_density"], cell["bbox"][0], cell["bbox"][1],
                "%.3f" % cell["aspect"], "%.3f" % cell["density"],
                "%.3f" % cell["ambig_frac"], "%.2f" % cell["mean"],
                cell["p10"], cell["p25"], cell["p50"], cell["p75"],
                cell["p90"], cell["modal"], "%.4f" % cell["dark64"],
                "%.4f" % cell["dark128"], "%.4f" % cell["light192"],
                "%.3f" % cell["entropy32"], "%.3f" % cell["exact_frac"],
                "%.2f" % cell["sat_mean"],
                " ".join(str(v) for v in cell["hist16"]),
                " ".join(str(i) for i in row["strip_mates"]),
                ";".join(row["rgi"]), "%.3f" % row["tone_outlier"],
                "%.3f" % row["concordance"], row["concordance_mates"],
                row["suspect_score"], row["suspect_confidence"],
                ";".join(row["suspect_reasons"])])
    print("OUTPUT arm_a_cells_csv_rows=128")

    # ---- repaired-row candidate assemblies (counted, HIT-only)
    def variants(row):
        cps = row["cps"]
        out = []
        seen = set()

        def add(label, new_cps):
            key = tuple(new_cps)
            if key != tuple(cps) and key not in seen and new_cps:
                seen.add(key)
                out.append((label, list(new_cps)))

        tone_pos = [i for i, cp in enumerate(cps) if cp in TONE_CPS]
        if tone_pos:
            i = tone_pos[0]
            for tcp in TONE_CPS:
                if tcp != cps[i]:
                    add("tone_swap", cps[:i] + [tcp] + cps[i + 1:])
            add("tone_remove_default", cps[:i] + cps[i + 1:])
        elif row["tone_field"] == "default":
            for tcp in TONE_CPS:
                add("tone_insert", cps[:1] + [tcp] + cps[1:])
        if VS16 in cps:
            i = cps.index(VS16)
            add("vs16_remove", cps[:i] + cps[i + 1:])
        elif cps[0] < 0x1F000:
            add("vs16_add", cps[:1] + [VS16] + cps[1:])
        for i, cp in enumerate(cps):
            if cp in GENDER:
                other = GENDER[1] if cp == GENDER[0] else GENDER[0]
                add("gender_swap", cps[:i] + [other] + cps[i + 1:])
                start = i - 1 if i > 0 and cps[i - 1] == ZWJ else i
                end = i + 2 if i + 1 < len(cps) and \
                    cps[i + 1] == VS16 else i + 1
                add("gender_remove", cps[:start] + cps[end:])
            if cp == FACING:
                start = i - 1 if i > 0 and cps[i - 1] == ZWJ else i
                end = i + 2 if i + 1 < len(cps) and \
                    cps[i + 1] == VS16 else i + 1
                add("facing_remove", cps[:start] + cps[end:])
        if 0x1F430 in cps and cps.count(0x1F9D1) >= 2:
            for base in (0x1F468, 0x1F469):
                add("bunny_base_swap",
                    [base if cp == 0x1F9D1 else cp for cp in cps])
            # drop the ZWJ joining the two halves
            idx = [i for i, cp in enumerate(cps) if cp == ZWJ]
            if len(idx) >= 3:
                i = idx[1]
                add("bunny_unjoin", cps[:i] + cps[i + 1:])
        return out

    repair_indices = set(SEL9)
    for row in ranked[:32]:
        if row["suspect_score"] >= 2:
            repair_indices.add(row["index"])
    for row in arm_a:
        if row["confidence"] in ("low", "medium"):
            repair_indices.add(row["index"])
    repair_indices = sorted(repair_indices)
    print("REPAIR rows=%d indices=%s" % (
        len(repair_indices),
        ",".join(str(i) for i in repair_indices)))

    arm_a_stream = b"".join(low_bytes(r["cps"]) for r in arm_a)
    # byte offset of each arm-A row inside the arm-A stream
    offsets = {}
    running = 0
    for row in arm_a:
        offsets[row["index"]] = running
        running += len(row["cps"])

    candidates = set()
    generated = 0
    variant_total = 0

    def add_scalar(raw):
        nonlocal generated
        generated += 1
        if len(raw) != 32:
            return
        for blob in (raw, raw[::-1]):
            val = int.from_bytes(blob, "big")
            if 1 <= val < oracle.N:
                candidates.add(val)

    def assemblies(modified_index, modified_cps):
        # sel9 inside-out body when the repaired row is a sel9 row
        if modified_index in SEL9:
            parts = []
            for i in SEL9:
                cps = modified_cps if i == modified_index \
                    else by_index[i]["cps"]
                parts.append(low_bytes(cps))
            sel_body = b"".join(parts)
            if len(sel_body) == 32:
                add_scalar(sel_body)
        # arm-A low-byte stream assemblies
        if modified_index is None:
            stream = arm_a_stream
            row_start, row_end = 0, 0
        else:
            row = by_index[modified_index]
            start = offsets[modified_index]
            stream = (arm_a_stream[:start] + low_bytes(modified_cps)
                      + arm_a_stream[start + len(row["cps"]):])
            row_start = start
            row_end = start + len(modified_cps)
        add_scalar(stream[:32])
        add_scalar(stream[-32:])
        if modified_index is not None:
            if row_start + 32 <= len(stream):
                add_scalar(stream[row_start:row_start + 32])
            if row_end >= 32:
                add_scalar(stream[row_end - 32:row_end])

    assemblies(None, None)  # unrepaired control assemblies
    for idx in repair_indices:
        row = by_index[idx]
        for _label, new_cps in variants(row):
            variant_total += 1
            assemblies(idx, new_cps)
    hits = 0
    r_matches = 0
    target_x = int.from_bytes(oracle.TARGET_PUBKEY[1:], "big")
    target_parity = oracle.TARGET_PUBKEY[0] & 1
    for val in candidates:
        point = oracle.mul_jac(val)
        if point is None:
            continue
        if point[0] % oracle.N == r_val:
            r_matches += 1
        if point[0] == target_x and (point[1] & 1) == target_parity:
            hits += 1
    if hits:
        print("HIT count=%d" % hits)
    print("CANDIDATES repair_variants=%d generated=%d unique=%d "
          "muls=%d r_matches=%d hits=%d" % (
              variant_total, generated, len(candidates),
              len(candidates), r_matches, hits))
    attempts = theta_evals + pair_checks + generated
    print("SUMMARY attempts=%d theta_evals=%d pair_feature_checks=%d "
          "candidates_generated=%d candidates_unique=%d hits=%d "
          "r_matches=%d elapsed=%.1fs" % (
              attempts, theta_evals, pair_checks, generated,
              len(candidates), hits, r_matches, time.time() - T0))
    print("VERDICT census_only_no_glyph_identification_claimed "
          "tone_flags_low_confidence geometry_trusted=%d" % geom_trusted)
    return 0


if __name__ == "__main__":
    sys.exit(main())
