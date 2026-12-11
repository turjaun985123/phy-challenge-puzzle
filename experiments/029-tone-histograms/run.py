#!/usr/bin/env python3
"""Seat 029 -- tone re-derivation from per-cell grey histogram SHAPE.

Seat 016 killed whole-glyph mean grey as a tone proxy (chance-level
concordance). Hypothesis here: skin is a sub-population inside the
glyph, so tone should move the histogram shape -- a dark shoulder /
mode, band mass near the canonical skin grey levels, dark-pixel
fraction, percentile spread, bimodality -- even when the mean is
diluted by hair, clothes and objects.

Method: reuse seat 016 PNG decode / mask / blobs / spiral fit code by
import (phyllotaxis sqrt family only, both signs, the family seat 016
proved), assign stride-2 foreground pixels to the nearest fitted
center, build a 256-bin Rec.709 grey histogram per cell, derive shape
features, and test them against seat-002 CSV tones with split-half
cross-fitting, permutation nulls, same-base demeaning and radius/area
partial correlation. Suspect cells are ranked by a nearest-centroid
model; corrected tone streams are oracle/r-match checked. A hitting
scalar is never printed: HIT plus count only. Pure stdlib, CI only.
"""

import csv
import importlib.util
import math
import random
import sys
import time
from collections import Counter
from pathlib import Path

T0 = time.time()
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import oracle  # noqa: E402

_spec = importlib.util.spec_from_file_location(
    "seat016", str(ROOT / "experiments" / "016-image-reextraction" / "run.py"))
s16 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(s16)

TONE_ORD = {"light": 1, "medium-light": 2, "medium": 3,
            "medium-dark": 4, "dark": 5}
# Approx Rec.709 grey of the canonical emoji skin colours, light..dark.
# Labelled approximate: the test is whether band mass tracks CSV tone.
BAND_CENTERS = [224, 203, 172, 124, 78]
FEATURES = [
    "mean", "p05", "p10", "p25", "p50", "p75", "p90", "p95",
    "iqr", "p90_p10", "sd", "skew", "kurt", "entropy32",
    "dark32", "dark64", "dark96", "dark128", "light192", "light224",
    "mid_frac", "trim_mean", "low_half_mean", "high_half_mean",
    "tail_asym", "bc_bimodal", "otsu_thresh", "otsu_eta",
    "otsu_dark_frac", "otsu_dark_mean", "otsu_light_mean",
    "dark_peak", "light_peak", "peak_sep", "valley_ratio",
    "band1", "band2", "band3", "band4", "band5",
    "bandn1", "bandn2", "bandn3", "bandn4", "bandn5",
    "band_score", "band_argmax",
]
# Expected sign of correlation with tone ordinal (darker tone = larger
# ordinal). 0 means shape feature with no pre-registered direction.
EXPECT = {
    "mean": -1, "p05": -1, "p10": -1, "p25": -1, "p50": -1,
    "p75": -1, "p90": -1, "p95": -1, "iqr": 0, "p90_p10": 0,
    "sd": 0, "skew": 0, "kurt": 0, "entropy32": 0,
    "dark32": 1, "dark64": 1, "dark96": 1, "dark128": 1,
    "light192": -1, "light224": -1, "mid_frac": 0,
    "trim_mean": -1, "low_half_mean": -1, "high_half_mean": -1,
    "tail_asym": 0, "bc_bimodal": 0, "otsu_thresh": -1,
    "otsu_eta": 0, "otsu_dark_frac": 1, "otsu_dark_mean": -1,
    "otsu_light_mean": -1, "dark_peak": -1, "light_peak": -1,
    "peak_sep": 0, "valley_ratio": 0,
    "band1": -1, "band2": 0, "band3": 0, "band4": 0, "band5": 1,
    "bandn1": -1, "bandn2": 0, "bandn3": 0, "bandn4": 0, "bandn5": 1,
    "band_score": 1, "band_argmax": 1,
}
SUBSETS = {
    "level": ["mean", "p50"],
    "percentiles": ["p05", "p10", "p25", "p50", "p75", "p90", "p95"],
    "fractions": ["dark64", "dark96", "dark128", "light192", "light224"],
    "shape_only": ["sd", "iqr", "p90_p10", "skew", "kurt", "entropy32",
                   "bc_bimodal", "otsu_eta", "valley_ratio", "peak_sep",
                   "tail_asym"],
    "bands": ["band1", "band2", "band3", "band4", "band5"],
    "otsu": ["otsu_thresh", "otsu_eta", "otsu_dark_frac",
             "otsu_dark_mean", "otsu_light_mean"],
    "all": FEATURES,
}


def elapsed():
    return time.time() - T0


# ------------------------------------------------------------ geometry

def fit_geometry(rows, width, height, mask, mw, mh):
    """Seat-016 pipeline restricted to phyllo_sqrt, both signs."""
    blobs = s16.find_blobs(mask, mw, mh, rows)
    big = [b for b in blobs if b["area"] >= 100]
    coin = max(big, key=lambda b: b["mean_sat"]) if big else None
    coin_ok = coin is not None and coin["mean_sat"] > 40.0
    if coin_ok:
        coin_r = math.sqrt(coin["area"] * s16.STRIDE * s16.STRIDE / math.pi)
        cx0, cy0 = coin["cx"], coin["cy"]
    else:
        coin_r = 0.0
        cx0, cy0 = width / 2.0, height / 2.0
    print("GEOM blobs=%d coin_ok=%s coin_center=(%.1f,%.1f) coin_r=%.1f"
          % (len(blobs), coin_ok, cx0, cy0, coin_r))
    emoji = []
    for b in blobs:
        if b["area"] < 6:
            continue
        if coin_ok and math.hypot(b["cx"] - cx0, b["cy"] - cy0) < coin_r * 1.05:
            continue
        emoji.append(b)
    radii = sorted(math.hypot(b["cx"] - cx0, b["cy"] - cy0) for b in emoji)
    rmax = radii[int(0.995 * (len(radii) - 1))]
    print("GEOM emoji_fragments=%d rmax_p995=%.1f" % (len(emoji), rmax))
    density = s16.Density(mask, mw, mh)
    theta_evals = 0
    refined = []
    for sign in (-1, 1):
        cfgs = []
        for scale in (0.95, 0.985, 1.02):
            for p1 in (0.5, 1.0, 2.0):
                cfgs.append({"family": "phyllo_sqrt", "sign": sign,
                             "scale": scale, "theta0": 0.0, "cx": cx0,
                             "cy": cy0, "p1": p1, "p2": 0.0, "score": None})
        for cfg in cfgs:
            pts = s16.model_points(cfg, rmax)
            best_theta, best_score = 0.0, None
            for deg in range(360):
                cfg["theta0"] = math.radians(deg)
                val = density.score(cfg, rmax, subset=True, pts=pts)
                theta_evals += 1
                if best_score is None or val > best_score:
                    best_theta, best_score = cfg["theta0"], val
            cfg["theta0"], cfg["score"] = best_theta, best_score
        cfgs.sort(key=lambda c: -c["score"])
        rc = s16.hill_climb(
            cfgs[0], lambda t: density.score(t, rmax, subset=False),
            width, height)
        stats = s16.assign_blobs(emoji, s16.centers_of(rc, rmax))
        rc["assign"] = stats
        refined.append(rc)
        print("GEOM sign=%+d scale=%.4f theta0_deg=%.3f center=(%.1f,%.1f) "
              "p1=%.4f covered=%d/256 within60=%.3f rms=%.1f"
              % (sign, rc["scale"], math.degrees(rc["theta0"]) % 360.0,
                 rc["cx"], rc["cy"], rc["p1"], stats["covered_cells"],
                 stats["within60_frac"], stats["rms"]))
    refined.sort(key=lambda c: (-c["assign"]["covered_cells"],
                                -c["assign"]["within60_frac"],
                                c["assign"]["rms"]))
    best = refined[0]
    # Refit to per-cell blob centroids, as seat 016.
    centers = s16.centers_of(best, rmax)
    stats = s16.assign_blobs(emoji, centers)
    agg = {}
    for b, n, d in zip(emoji, stats["mapping"], stats["dists"]):
        if d > 90.0:
            continue
        a = agg.setdefault(n, [0, 0.0, 0.0])
        a[0] += b["area"]
        a[1] += b["area"] * b["cx"]
        a[2] += b["area"] * b["cy"]
    fixed = dict((n, (a[0], a[1] / a[0], a[2] / a[0]))
                 for n, a in agg.items() if a[0] >= 20)

    def refit_obj(trial):
        ctr = s16.centers_of(trial, rmax)
        num = den = 0.0
        for n, (area, ccx, ccy) in fixed.items():
            num += area * ((ccx - ctr[n][0]) ** 2 + (ccy - ctr[n][1]) ** 2)
            den += area
        return -math.sqrt(num / den) if den else -1e9

    fitted = s16.hill_climb(best, refit_obj, width, height)
    centers = s16.centers_of(fitted, rmax)
    stats = s16.assign_blobs(emoji, centers)
    print("GEOM final sign=%+d scale=%.4f theta0_deg=%.3f center=(%.1f,%.1f) "
          "p1=%.4f covered=%d/256 within60=%.3f rms=%.1f theta_evals=%d "
          "elapsed=%.2fs"
          % (fitted["sign"], fitted["scale"],
             math.degrees(fitted["theta0"]) % 360.0, fitted["cx"],
             fitted["cy"], fitted["p1"], stats["covered_cells"],
             stats["within60_frac"], stats["rms"], theta_evals, elapsed()))
    return fitted, centers, coin_ok, cx0, cy0, coin_r, theta_evals


def cell_histograms(rows, fg, mw, centers, coin_ok, cx0, cy0, coin_r):
    """256-bin grey histogram per cell; nearest center within 100 px."""
    bucket = 128
    grid = {}
    for n in range(256):
        key = (int(centers[n][0] // bucket), int(centers[n][1] // bucket))
        grid.setdefault(key, []).append(n)
    cells = [{"n": n, "hist": [0] * 256, "area": 0, "sumx": 0, "sumy": 0,
              "sumsat": 0} for n in range(256)]
    coin_px = unassigned = 0
    for idx in fg:
        x = (idx % mw) * s16.STRIDE
        y = (idx // mw) * s16.STRIDE
        if coin_ok and (x - cx0) ** 2 + (y - cy0) ** 2 < coin_r * coin_r:
            coin_px += 1
            continue
        gx, gy = int(x // bucket), int(y // bucket)
        best_n, best_d2 = -1, 100.0 * 100.0
        for by in (gy - 1, gy, gy + 1):
            for bx in (gx - 1, gx, gx + 1):
                for n in grid.get((bx, by), ()):
                    d2 = (x - centers[n][0]) ** 2 + (y - centers[n][1]) ** 2
                    if d2 < best_d2:
                        best_d2, best_n = d2, n
        if best_n < 0:
            unassigned += 1
            continue
        row = rows[y]
        i = 4 * x
        r, g, b = row[i], row[i + 1], row[i + 2]
        lum = (2126 * r + 7152 * g + 722 * b) // 10000
        cell = cells[best_n]
        cell["hist"][lum] += 1
        cell["area"] += 1
        cell["sumx"] += x
        cell["sumy"] += y
        cell["sumsat"] += max(r, g, b) - min(r, g, b)
    print("CELLS assigned=%d coin_px=%d unassigned=%d filled_area>=20=%d/256 "
          "elapsed=%.2fs"
          % (sum(c["area"] for c in cells), coin_px, unassigned,
             sum(1 for c in cells if c["area"] >= 20), elapsed()))
    return cells


# ------------------------------------------------------------ features

def hist_features(hist):
    total = sum(hist)
    if total < 20:
        return None
    cum = []
    acc = 0
    for v in hist:
        acc += v
        cum.append(acc)

    def pct(q):
        target = q * total
        for v in range(256):
            if cum[v] >= target:
                return float(v)
        return 255.0

    def frac_below(t):
        return (cum[t - 1] / total) if t > 0 else 0.0

    def frac_above(t):
        return 1.0 - cum[t] / total

    mean = sum(v * hist[v] for v in range(256)) / total
    m2 = sum(hist[v] * (v - mean) ** 2 for v in range(256)) / total
    m3 = sum(hist[v] * (v - mean) ** 3 for v in range(256)) / total
    m4 = sum(hist[v] * (v - mean) ** 4 for v in range(256)) / total
    sd = math.sqrt(m2)
    skew = m3 / (sd ** 3) if sd > 0 else 0.0
    kurt = m4 / (m2 * m2) - 3.0 if m2 > 0 else 0.0
    ent = 0.0
    for b in range(32):
        p = sum(hist[8 * b:8 * b + 8]) / total
        if p > 0:
            ent -= p * math.log(p, 2)
    p05, p10, p25, p50 = pct(0.05), pct(0.10), pct(0.25), pct(0.50)
    p75, p90, p95 = pct(0.75), pct(0.90), pct(0.95)

    def band_mean(lo, hi):
        cnt = sum(hist[lo:hi + 1])
        if cnt == 0:
            return mean
        return sum(v * hist[v] for v in range(lo, hi + 1)) / cnt

    # Otsu threshold over the 256 bins.
    sum_all = mean * total
    w0 = 0
    sum0 = 0.0
    best_var, otsu_t = -1.0, 0
    for t in range(255):
        w0 += hist[t]
        sum0 += t * hist[t]
        w1 = total - w0
        if w0 == 0 or w1 == 0:
            continue
        mu0, mu1 = sum0 / w0, (sum_all - sum0) / w1
        between = w0 * w1 * (mu0 - mu1) ** 2
        if between > best_var:
            best_var, otsu_t = between, t
    otsu_eta = (best_var / (total * total * m2)) if m2 > 0 else 0.0
    # Smoothed 16-bin shape: dark peak, light peak, valley between.
    bins16 = [sum(hist[16 * b:16 * b + 16]) / total for b in range(16)]
    smooth = []
    for b in range(16):
        lo = bins16[b - 1] if b > 0 else bins16[b]
        hi = bins16[b + 1] if b < 15 else bins16[b]
        smooth.append(0.25 * lo + 0.5 * bins16[b] + 0.25 * hi)
    dark_b = max(range(8), key=lambda b: smooth[b])
    light_b = max(range(8, 16), key=lambda b: smooth[b])
    valley = min(smooth[dark_b:light_b + 1]) if light_b > dark_b else 0.0
    peak_min = min(smooth[dark_b], smooth[light_b])
    bands, bands_n = [], []
    for center in BAND_CENTERS:
        lo, hi = max(0, center - 14), min(255, center + 14)
        bands.append(sum(hist[lo:hi + 1]) / total)
        lo, hi = max(0, center - 7), min(255, center + 7)
        bands_n.append(sum(hist[lo:hi + 1]) / total)
    band_score = sum((k + 1) * bands[k] for k in range(5))
    band_argmax = max(range(5), key=lambda k: bands[k]) + 1
    feat = {
        "mean": mean, "p05": p05, "p10": p10, "p25": p25, "p50": p50,
        "p75": p75, "p90": p90, "p95": p95, "iqr": p75 - p25,
        "p90_p10": p90 - p10, "sd": sd, "skew": skew, "kurt": kurt,
        "entropy32": ent,
        "dark32": frac_below(32), "dark64": frac_below(64),
        "dark96": frac_below(96), "dark128": frac_below(128),
        "light192": frac_above(192), "light224": frac_above(224),
        "mid_frac": frac_below(192) - frac_below(64),
        "trim_mean": band_mean(int(p10), int(p90)),
        "low_half_mean": band_mean(0, int(p50)),
        "high_half_mean": band_mean(int(p50), 255),
        "tail_asym": (p90 - p50) - (p50 - p10),
        "bc_bimodal": (skew * skew + 1.0) / (kurt + 3.0) if kurt > -3 else 0.0,
        "otsu_thresh": float(otsu_t), "otsu_eta": otsu_eta,
        "otsu_dark_frac": cum[otsu_t] / total,
        "otsu_dark_mean": band_mean(0, otsu_t),
        "otsu_light_mean": band_mean(otsu_t + 1, 255),
        "dark_peak": dark_b * 16 + 8.0, "light_peak": light_b * 16 + 8.0,
        "peak_sep": (light_b - dark_b) * 16.0,
        "valley_ratio": valley / peak_min if peak_min > 0 else 1.0,
        "band_score": band_score, "band_argmax": float(band_argmax),
    }
    for k in range(5):
        feat["band%d" % (k + 1)] = bands[k]
        feat["bandn%d" % (k + 1)] = bands_n[k]
    return feat


# ------------------------------------------------------------ statistics

def eta_squared(vals, groups):
    grand = s16.mean(vals)
    total_ss = sum((v - grand) ** 2 for v in vals)
    if total_ss <= 0:
        return 0.0
    by = {}
    for v, g in zip(vals, groups):
        by.setdefault(g, []).append(v)
    between = sum(len(vs) * (s16.mean(vs) - grand) ** 2
                  for vs in by.values())
    return between / total_ss


def auc_score(scores, labels):
    """AUC for label==1 vs label==0 by ranks; 0.5 is chance."""
    pos = [s for s, lab in zip(scores, labels) if lab == 1]
    neg = [s for s, lab in zip(scores, labels) if lab == 0]
    if not pos or not neg:
        return float("nan")
    rk = s16.ranks(scores)
    rank_pos = sum(r for r, lab in zip(rk, labels) if lab == 1)
    return (rank_pos - len(pos) * (len(pos) + 1) / 2.0) / (len(pos) * len(neg))


def residualize(vals, covariates):
    """Residuals of vals regressed on [1] + covariates (small solve)."""
    cols = [[1.0] * len(vals)] + covariates
    k = len(cols)
    ata = [[sum(cols[i][t] * cols[j][t] for t in range(len(vals)))
            for j in range(k)] for i in range(k)]
    aty = [sum(cols[i][t] * vals[t] for t in range(len(vals)))
           for i in range(k)]
    # Gaussian elimination with partial pivoting.
    aug = [ata[i][:] + [aty[i]] for i in range(k)]
    for c in range(k):
        piv = max(range(c, k), key=lambda r: abs(aug[r][c]))
        if abs(aug[piv][c]) < 1e-12:
            return vals[:]
        aug[c], aug[piv] = aug[piv], aug[c]
        for r in range(k):
            if r != c:
                factor = aug[r][c] / aug[c][c]
                for cc in range(c, k + 1):
                    aug[r][cc] -= factor * aug[c][cc]
    beta = [aug[i][k] / aug[i][i] for i in range(k)]
    return [vals[t] - sum(beta[j] * cols[j][t] for j in range(k))
            for t in range(len(vals))]


def centroid_model(items, feat_names):
    """Standardize on items; per-tone centroid in z space."""
    stats = {}
    for name in feat_names:
        vals = [it["feat"][name] for it in items]
        mu = s16.mean(vals)
        sd = math.sqrt(s16.mean([(v - mu) ** 2 for v in vals])) or 1.0
        stats[name] = (mu, sd)
    sums, counts = {}, Counter()
    for it in items:
        tone = it["tone"]
        counts[tone] += 1
        acc = sums.setdefault(tone, [0.0] * len(feat_names))
        for j, name in enumerate(feat_names):
            mu, sd = stats[name]
            acc[j] += (it["feat"][name] - mu) / sd
    centroids = dict((tone, [v / counts[tone] for v in acc])
                     for tone, acc in sums.items())
    return stats, centroids


def centroid_predict(model, feat_names, item):
    stats, centroids = model
    z = [(item["feat"][name] - stats[name][0]) / stats[name][1]
         for name in feat_names]
    dists = {}
    for tone, cen in centroids.items():
        dists[tone] = math.sqrt(sum((z[j] - cen[j]) ** 2
                                    for j in range(len(z))))
    pred = min(dists, key=lambda t: dists[t])
    return pred, dists


def crossfit(items, feat_names):
    """Even-index train / odd test and swapped; pooled accuracy."""
    correct = total = 0
    per_tone = {}
    confusion = Counter()
    for parity in (0, 1):
        train = [it for it in items if it["index"] % 2 == parity]
        test = [it for it in items if it["index"] % 2 != parity]
        model = centroid_model(train, feat_names)
        for it in test:
            pred, _d = centroid_predict(model, feat_names, it)
            total += 1
            confusion[(it["tone"], pred)] += 1
            rec = per_tone.setdefault(it["tone"], [0, 0])
            rec[1] += 1
            if pred == it["tone"]:
                correct += 1
                rec[0] += 1
    balanced = s16.mean([c / n for c, n in per_tone.values() if n])
    return correct / total, balanced, confusion


def top_features(items, k, tone_override=None):
    tones = tone_override if tone_override is not None else \
        [it["tone"] for it in items]
    scored = []
    for name in FEATURES:
        vals = [it["feat"][name] for it in items]
        scored.append((abs(s16.spearman(tones, vals)), name))
    scored.sort(reverse=True)
    return [name for _s, name in scored[:k]]


# ------------------------------------------------------------ candidates

CHK = {"seen": set(), "generated": 0, "unique": 0, "muls": 0,
       "hits": 0, "k_matches": 0, "family": Counter()}
_R = None
_S = None
_Z = None


def check_scalar(value, label, family):
    CHK["generated"] += 1
    CHK["family"][family] += 1
    v = value % oracle.N
    if v == 0 or v in CHK["seen"]:
        return
    CHK["seen"].add(v)
    CHK["unique"] += 1
    CHK["muls"] += 1
    pt = oracle.mul_jac(v)
    if pt is None:
        return
    if oracle.compress(pt) == oracle.TARGET_PUBKEY:
        CHK["hits"] += 1
        print("HIT label=%s hits=%d" % (label, CHK["hits"]))
    if pt[0] % oracle.N == _R:
        CHK["k_matches"] += 1
        print("K_X_MATCHES_R label=%s k_matches=%d"
              % (label, CHK["k_matches"]))
        d = oracle.inv(_R, oracle.N) * (_S * v - _Z) % oracle.N
        if 1 <= d < oracle.N:
            CHK["muls"] += 1
            pt2 = oracle.mul_jac(d)
            if pt2 is not None and \
                    oracle.compress(pt2) == oracle.TARGET_PUBKEY:
                CHK["hits"] += 1
                print("HIT label=%s hits=%d" % (label + ":k_to_d",
                                                CHK["hits"]))


def pack_width(values, width):
    acc = nbits = 0
    out = bytearray()
    for v in values:
        acc = (acc << width) | (v & ((1 << width) - 1))
        nbits += width
        while nbits >= 8:
            nbits -= 8
            out.append((acc >> nbits) & 0xFF)
        acc &= (1 << nbits) - 1 if nbits else 0
    if nbits:
        out.append((acc << (8 - nbits)) & 0xFF)
    return bytes(out)


def stream_candidates(name, values, family):
    """3-bit packed + raw-byte windows + base-6 integer for one stream."""
    packed = pack_width(values, 3)
    starts = sorted(set([0, max(0, len(packed) - 32)] +
                        list(range(0, max(1, len(packed) - 31), 8))))
    for st in starts:
        window = packed[st:st + 32]
        if len(window) == 32:
            check_scalar(int.from_bytes(window, "big"),
                         name + ":pack3@" + str(st), family)
    raw = bytes(values)
    starts = sorted(set([0, max(0, len(raw) - 32)] +
                        list(range(0, max(1, len(raw) - 31), 16))))
    for st in starts:
        window = raw[st:st + 32]
        if len(window) == 32:
            check_scalar(int.from_bytes(window, "big"),
                         name + ":bytes@" + str(st), family)
    val = 0
    for v in values:
        val = (val * 6 + v) % oracle.N
    check_scalar(val, name + ":base6", family)
    val = 0
    for v in reversed(values):
        val = (val * 6 + v) % oracle.N
    check_scalar(val, name + ":base6_rev", family)


# ------------------------------------------------------------ main

def main():
    global _R, _S, _Z
    _h, _R, _S = oracle.decode_signature()
    _Z = oracle.message_z(oracle.SIGNED_TEXT)
    rows, width, height = s16.decode_png(ROOT / "assets" / "puzzle.png")
    mask, mw, mh, fg = s16.build_mask(rows, width, height)
    fitted, centers, coin_ok, cx0, cy0, coin_r, theta_evals = \
        fit_geometry(rows, width, height, mask, mw, mh)
    cells = cell_histograms(rows, fg, mw, centers, coin_ok, cx0, cy0, coin_r)
    del rows, mask

    transcription = []
    csv_path = ROOT / "experiments" / "002-emoji-transcription" / \
        "transcription.csv"
    with open(csv_path, newline="", encoding="utf-8") as fh:
        for rec in csv.DictReader(fh):
            transcription.append(rec)
    transcription.sort(key=lambda rec: int(rec["index"]))
    assert len(transcription) == 256

    items = []
    for n in range(256):
        rec = transcription[n]
        cell = cells[n]
        feat = hist_features(cell["hist"])
        raw_tone = rec["skin_tone"]
        primary = raw_tone.split("+")[0].strip()
        tone = TONE_ORD.get(primary)
        radius = math.hypot(centers[n][0] - fitted["cx"],
                            centers[n][1] - fitted["cy"])
        items.append({
            "n": n, "index": int(rec["index"]), "arm": rec["arm"],
            "glyph": rec["glyph"], "name": rec["name"],
            "tone_raw": raw_tone, "tone": tone,
            "is_default": primary == "default",
            "is_none": primary == "none",
            "base": rec["codepoints_hex"].split()[0],
            "cps": [int(tok, 16) for tok in rec["codepoints_hex"].split()],
            "area": cell["area"], "radius": radius,
            "mean_sat": cell["sumsat"] / cell["area"] if cell["area"] else 0.0,
            "feat": feat,
        })
    toned = [it for it in items if it["tone"] is not None and it["feat"]]
    defaults = [it for it in items if it["is_default"] and it["feat"]]
    nones = [it for it in items if it["is_none"] and it["feat"]]
    print("DATA toned=%d default=%d none=%d missing_feat=%d tone_counts=%s"
          % (len(toned), len(defaults), len(nones),
             sum(1 for it in items if not it["feat"]),
             dict(sorted(Counter(it["tone"] for it in toned).items()))))
    print("DATA mean_sat toned=%.2f default=%.2f none=%.2f "
          "(near 0 confirms greyscale glyphs)"
          % (s16.mean([it["mean_sat"] for it in toned]),
             s16.mean([it["mean_sat"] for it in defaults]),
             s16.mean([it["mean_sat"] for it in nones])))
    if len(toned) < 100:
        print("DIAGNOSTIC too few toned cells with features; hits=0")
        return 0

    tones = [it["tone"] for it in toned]
    tone_ranks = s16.ranks(tones)
    # Per-feature association, same-base concordance, partial control.
    by_base = {}
    for it in toned:
        by_base.setdefault(it["base"], []).append(it)
    base_groups = [g for g in by_base.values() if len(g) >= 2]
    print("DATA same_base_groups=%d cells_in_them=%d"
          % (len(base_groups), sum(len(g) for g in base_groups)))
    feat_rows = []
    for name in FEATURES:
        vals = [it["feat"][name] for it in toned]
        rho = s16.spearman(tones, vals)
        eta2 = eta_squared(vals, tones)
        conc = disc = 0
        for grp in base_groups:
            for i in range(len(grp)):
                for j in range(i + 1, len(grp)):
                    if grp[i]["tone"] == grp[j]["tone"]:
                        continue
                    darker, lighter = (grp[i], grp[j]) \
                        if grp[i]["tone"] > grp[j]["tone"] \
                        else (grp[j], grp[i])
                    dv = darker["feat"][name] - lighter["feat"][name]
                    if dv > 1e-9:
                        conc += 1
                    elif dv < -1e-9:
                        disc += 1
        pairs = conc + disc
        conc_rate = conc / pairs if pairs else float("nan")
        # Same-base demeaned pooled correlation.
        dm_t, dm_v = [], []
        for grp in base_groups:
            mt = s16.mean([it["tone"] for it in grp])
            mv = s16.mean([it["feat"][name] for it in grp])
            for it in grp:
                dm_t.append(it["tone"] - mt)
                dm_v.append(it["feat"][name] - mv)
        demeaned = s16.pearson(dm_t, dm_v)
        # Partial spearman controlling radius + area (rank residuals).
        covs = [s16.ranks([it["radius"] for it in toned]),
                s16.ranks([float(it["area"]) for it in toned])]
        partial = s16.pearson(residualize(tone_ranks, covs),
                              residualize(s16.ranks(vals), covs))
        feat_rows.append((name, rho, eta2, conc_rate, pairs, demeaned,
                          partial))
    feat_rows.sort(key=lambda r: -abs(r[1]))
    for name, rho, eta2, conc_rate, pairs, demeaned, partial in feat_rows:
        print("FEATURE %-16s spearman=%+.3f eta2=%.3f same_base_conc=%.3f "
              "pairs=%d demeaned_r=%+.3f partial_rho=%+.3f expect=%+d"
              % (name, rho, eta2, conc_rate, pairs, demeaned, partial,
                 EXPECT[name]))
    best_name, best_rho = feat_rows[0][0], feat_rows[0][1]
    shape_rows = [r for r in feat_rows if r[0] in SUBSETS["shape_only"]]
    print("FEATURE best=%s rho=%+.3f best_shape_only=%s rho=%+.3f "
          "mean_rho=%+.3f"
          % (best_name, best_rho, shape_rows[0][0], shape_rows[0][1],
             [r[1] for r in feat_rows if r[0] == "mean"][0]))
    # Band mass vs exact-tone indicator AUC (the skin-mode test).
    for k in range(5):
        for prefix in ("band", "bandn"):
            name = prefix + str(k + 1)
            scores = [it["feat"][name] for it in toned]
            labels = [1 if it["tone"] == k + 1 else 0 for it in toned]
            print("BAND %s auc_tone%d=%.3f mean_in=%.4f mean_out=%.4f"
                  % (name, k + 1, auc_score(scores, labels),
                     s16.mean([s for s, lab in zip(scores, labels) if lab]),
                     s16.mean([s for s, lab in zip(scores, labels)
                               if not lab])))
    band_acc = s16.mean([1.0 if int(it["feat"]["band_argmax"]) == it["tone"]
                         else 0.0 for it in toned])
    print("BAND argmax_accuracy=%.3f (chance ~%.3f by largest tone share)"
          % (band_acc, max(Counter(tones).values()) / len(tones)))
    # Group feature means incl. default/none controls, key features only.
    for name in ("mean", "p25", "dark96", "otsu_dark_mean", "band_score",
                 "bc_bimodal", "entropy32"):
        parts = []
        for tone in (1, 2, 3, 4, 5):
            vals = [it["feat"][name] for it in toned if it["tone"] == tone]
            parts.append("t%d=%.3f" % (tone, s16.mean(vals)))
        parts.append("default=%.3f" % s16.mean(
            [it["feat"][name] for it in defaults]))
        parts.append("none=%.3f" % s16.mean(
            [it["feat"][name] for it in nones]))
        print("GROUP %-16s %s" % (name, " ".join(parts)))

    # Cross-fit classifiers: fixed subsets + data-driven top-k.
    rng = random.Random(29)
    perm_trials = 0
    results = {}
    for sub_name, feat_names in SUBSETS.items():
        acc, bal, _conf = crossfit(toned, feat_names)
        results[sub_name] = (acc, bal)
        print("CLASSIFY subset=%-12s d=%d crossfit_acc=%.3f balanced=%.3f"
              % (sub_name, len(feat_names), acc, bal))
    # Top-k with selection inside each training half (honest cross-fit).
    def crossfit_topk(items, k, tone_override=None):
        correct = total = 0
        per_tone = {}
        for parity in (0, 1):
            train_idx = [i for i, it in enumerate(items)
                         if it["index"] % 2 == parity]
            test_idx = [i for i, it in enumerate(items)
                        if it["index"] % 2 != parity]
            train = [items[i] for i in train_idx]
            if tone_override is not None:
                train = [dict(it, tone=tone_override[i])
                         for it, i in zip(train, train_idx)]
            chosen = top_features(train, k)
            model = centroid_model(train, chosen)
            for i in test_idx:
                it = items[i]
                pred, _d = centroid_predict(model, chosen, it)
                true_tone = tone_override[i] if tone_override is not None \
                    else it["tone"]
                total += 1
                rec = per_tone.setdefault(true_tone, [0, 0])
                rec[1] += 1
                if pred == true_tone:
                    correct += 1
                    rec[0] += 1
        bal = s16.mean([c / n for c, n in per_tone.values() if n])
        return correct / total, bal

    topk_acc, topk_bal = crossfit_topk(toned, 10)
    print("CLASSIFY subset=top10_inside d=10 crossfit_acc=%.3f balanced=%.3f"
          % (topk_acc, topk_bal))
    # Permutation nulls: best-feature |rho| and top10 cross-fit accuracy.
    best_vals_ranks = s16.ranks([it["feat"][best_name] for it in toned])
    exceed_rho = 0
    for _trial in range(2000):
        perm = tone_ranks[:]
        rng.shuffle(perm)
        perm_trials += 1
        if abs(s16.pearson(perm, best_vals_ranks)) >= abs(best_rho):
            exceed_rho += 1
    p_rho = (exceed_rho + 1) / 2001.0
    exceed_acc = 0
    for _trial in range(300):
        perm_tones = tones[:]
        rng.shuffle(perm_tones)
        perm_trials += 1
        acc_p, _bal_p = crossfit_topk(toned, 10, tone_override=perm_tones)
        if acc_p >= topk_acc:
            exceed_acc += 1
    p_acc = (exceed_acc + 1) / 301.0
    print("PERM best_feature=%s abs_rho=%.3f p=%.4f trials=2000 "
          "(note: best-of-%d selection, p is optimistic)"
          % (best_name, abs(best_rho), p_rho, len(FEATURES)))
    print("PERM top10_crossfit_acc=%.3f p=%.4f trials=300"
          % (topk_acc, p_acc))
    gate = topk_acc >= 0.32 and topk_bal >= 0.30 and p_acc < 0.01
    print("GATE verdict=%s (pre-registered: acc>=0.32, balanced>=0.30, "
          "perm_p<0.01)" % ("signal" if gate else "no_signal"))

    # Suspect ranking from full-data top-10 centroid model.
    chosen_full = top_features(toned, 10)
    print("MODEL top10_full=%s" % ",".join(chosen_full))
    model = centroid_model(toned, chosen_full)
    suspects = []
    pred_by_n = {}
    for it in toned:
        pred, dists = centroid_predict(model, chosen_full, it)
        pred_by_n[it["n"]] = pred
        margin = dists[it["tone"]] - dists[pred]
        it["pred"] = pred
        it["margin"] = margin
        if pred != it["tone"]:
            suspects.append(it)
    suspects.sort(key=lambda it: -it["margin"])
    pred_counts = Counter(pred_by_n.values())
    print("MODEL in_sample_agreement=%.3f predicted_counts=%s csv_counts=%s "
          "suspects=%d"
          % (1.0 - len(suspects) / len(toned),
             dict(sorted(pred_counts.items())),
             dict(sorted(Counter(tones).items())), len(suspects)))
    print("MODEL medium_deficit_check: csv_medium=%d predicted_medium=%d "
          "suspects_into_medium=%d suspects_out_of_medium=%d"
          % (Counter(tones)[3], pred_counts[3],
             sum(1 for it in suspects if it["pred"] == 3),
             sum(1 for it in suspects if it["tone"] == 3)))
    for rank, it in enumerate(suspects[:32]):
        print("SUSPECT rank=%d index=%d arm=%s base=%s csv_tone=%d "
              "pred_tone=%d margin=%.3f area=%d radius=%.0f name=%s"
              % (rank + 1, it["index"], it["arm"], it["base"], it["tone"],
                 it["pred"], it["margin"], it["area"], it["radius"],
                 it["name"]))

    # Corrected tone streams as k/d candidates (exploratory if no gate).
    orig = [(it["tone"] if it["tone"] is not None else 0) for it in items]
    variants = {"orig": orig[:]}
    pred_all = orig[:]
    for n, pred in pred_by_n.items():
        pred_all[n] = pred
    variants["pred_all"] = pred_all
    for k in (4, 8, 16, 32):
        arr = orig[:]
        for it in suspects[:k]:
            arr[it["n"]] = it["pred"]
        variants["corr_top%d" % k] = arr
    orders = {
        "inout": list(range(256)),
        "rev": list(range(255, -1, -1)),
        "armA_B": list(range(0, 256, 2)) + list(range(1, 256, 2)),
        "armB_A": list(range(1, 256, 2)) + list(range(0, 256, 2)),
    }
    for vname, arr in variants.items():
        for oname, order in orders.items():
            stream_candidates(vname + ":" + oname,
                              [arr[i] for i in order], "tone_stream")
        compact = [arr[it["n"]] for it in toned]
        stream_candidates(vname + ":toned_compact", compact, "tone_compact")
        stream_candidates(vname + ":toned_compact_rev", compact[::-1],
                          "tone_compact")
    # Sel-9 inside-out body with corrected primary tone modifiers.
    s_bytes = bytes.fromhex(oracle.PUZZLE["signature_s_significant_hex"])
    sel_pos = sorted(s_bytes)
    print("SEL9 positions_1based=%s" % sel_pos)
    for vname, arr in variants.items():
        bodies = {"identity": bytearray(), "per_emoji_rev": bytearray()}
        for pos in sel_pos:
            it = items[pos - 1]
            cps = it["cps"][:]
            if it["tone"] is not None and arr[it["n"]] != it["tone"]:
                for j, cp in enumerate(cps):
                    if 0x1F3FB <= cp <= 0x1F3FF:
                        cps[j] = 0x1F3FA + arr[it["n"]]
                        break
            low = bytes(cp & 0xFF for cp in cps)
            bodies["identity"] += low
            bodies["per_emoji_rev"] += low[::-1]
        for tname, body in bodies.items():
            for raw in (bytes(body), bytes(body)[::-1]):
                if len(raw) >= 32:
                    check_scalar(int.from_bytes(raw[:32], "big"),
                                 "sel9:" + vname + ":" + tname,
                                 "sel9_corrected")
                    check_scalar(int.from_bytes(raw[:32], "little"),
                                 "sel9:" + vname + ":" + tname + ":le",
                                 "sel9_corrected")
    # Full codepoint low-byte stream windows covering corrected cells.
    offsets = []
    pos = 0
    for it in items:
        offsets.append(pos)
        pos += len(it["cps"])
    corr_arr = variants["corr_top16"]
    low_stream = bytearray()
    for it in items:
        cps = it["cps"][:]
        if it["tone"] is not None and corr_arr[it["n"]] != it["tone"]:
            for j, cp in enumerate(cps):
                if 0x1F3FB <= cp <= 0x1F3FF:
                    cps[j] = 0x1F3FA + corr_arr[it["n"]]
                    break
        low_stream += bytes(cp & 0xFF for cp in cps)
    starts = set()
    for it in suspects[:16]:
        off = offsets[it["n"]]
        for delta in (-24, -16, -8, 0):
            starts.add(max(0, min(len(low_stream) - 32, off + delta)))
    for st in sorted(starts):
        window = bytes(low_stream[st:st + 32])
        check_scalar(int.from_bytes(window, "big"),
                     "lowbyte_corr16@" + str(st), "lowbyte_window")
        check_scalar(int.from_bytes(window, "little"),
                     "lowbyte_corr16_le@" + str(st), "lowbyte_window")
    print("CANDIDATES generated=%d unique=%d muls=%d k_matches=%d hits=%d "
          "by_family=%s"
          % (CHK["generated"], CHK["unique"], CHK["muls"],
             CHK["k_matches"], CHK["hits"],
             dict(sorted(CHK["family"].items()))))

    out_path = HERE / "tone_histograms.csv"
    with open(out_path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(["index", "arm", "base", "csv_tone", "pred_tone",
                         "margin", "area", "radius"] + FEATURES)
        for it in items:
            feat = it["feat"] or {}
            writer.writerow(
                [it["index"], it["arm"], it["base"], it["tone_raw"],
                 it.get("pred", ""), "%.4f" % it.get("margin", 0.0),
                 it["area"], "%.1f" % it["radius"]] +
                ["%.5f" % feat[name] if name in feat else ""
                 for name in FEATURES])
    attempts = theta_evals + perm_trials + CHK["generated"]
    print("OUTPUT wrote %s" % out_path.name)
    print("SUMMARY toned=%d best_feature=%s best_rho=%+.3f "
          "top10_crossfit_acc=%.3f balanced=%.3f perm_p_acc=%.4f "
          "gate=%s suspects=%d theta_evals=%d perm_trials=%d "
          "candidates_generated=%d unique=%d muls=%d k_matches=%d "
          "attempts=%d hits=%d elapsed=%.2fs"
          % (len(toned), best_name, best_rho, topk_acc, topk_bal, p_acc,
             "signal" if gate else "no_signal", len(suspects), theta_evals,
             perm_trials, CHK["generated"], CHK["unique"], CHK["muls"],
             CHK["k_matches"], attempts, CHK["hits"], elapsed()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
