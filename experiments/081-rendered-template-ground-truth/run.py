#!/usr/bin/env python3
"""Seat 081 rendered-template transcription ground truth (Batch 09).

Mission: match each puzzle.png cell against rendered reference
glyphs (Twemoji/Noto-class), anchored on sel9 plus the
source-confirmed rows, print a per-row disagreement census, and
oracle-check counted repair assemblies built from disagreements.

Honest state at design time: NO rendered reference set exists in
this repo, CI is pure-stdlib python with no fetch step, and this
seat may not execute derivation code locally (CI-only law), so
templates.json ships EMPTY with a derivation contract instead of
fabricated bitmaps. The full matcher, geometry extraction, gates,
census and repair machinery below is real and runs in CI; with an
empty template set the pre-registered coverage gate fails, the
run prints GATE invalid, makes zero glyph claims, generates zero
repair candidates, and exits 0 -- the seat-024 honest-failure
shape. Populating templates.json per the contract in
templates.json / FINDINGS.md turns the same code into the real
test with no other change.

Pre-registered gates (ALL must hold before any glyph claim):
  G0 coverage: 240..1024 distinct valid templates; every template
     anchor row (sel9 + source-confirmed RGI rows, 13 rows; the
     non-RGI bunny rows 9/52/244 have no RGI rendered asset by
     construction and are judged, not anchored) has an own
     template.
  G1 geometry: chosen spiral sign -1 (seat 016) and >=200 filled
     cells (area >= 20 sampled pixels).
  G2 anchor match: top-1 tier match on >=12/13 template anchors
     and >=8/9 sel9 rows. Tier = codepoints stripped of skin
     tone, gender sign, facing-right and VS16, person bases
     unified (seat 024 T2): shape cannot see tone/gender detail.
  G3 margin: median over template anchors of (best other-tier
     distance - own distance) > 0.02.
  G4 permutation control: 20 seeded shuffles of template labels;
     real anchor top-1 tier count strictly exceeds every control.
  G5 leave-one-out template control: among templates whose tier
     has another template, nearest-other-template tier agreement
     >= 0.50 with denominator >= 20.

Distance (fixed in advance): 16x16 bbox-normalised ink bitmap
Hamming fraction + 0.25 * min(abs(log aspect ratio)), 1).
Disagreement (gate-pass only): best template tier differs from
the transcribed tier and beats the own template by >= 0.03, or
(no own template) best tier differs and beats the best
different-tier template by >= 0.03.

Repair assemblies (gate-pass only, counted): single-row repairs
for the top <=64 disagreements by margin plus one simultaneous
repair; 10 assemblies per variant (sel9 draw order, sel9 s-byte
order, full-stream first/last/at-row/end-at-row windows, arm-A
first/last, arm-B first/last), each as big-endian and reversed
scalar, plus a 2-scalar baseline control: generated <= 1302.
Every unique scalar gets one mul_jac, checked as k (x mod n
against r, z-free) and as d (target pubkey). No pubkey recovery
is performed anywhere in this seat, so no recid is used at all
(r + N >= P, so recids 2/3 would be out of field regardless).
A hit prints HIT plus family only, never the scalar or a WIF.
Pure stdlib, deterministic, exit 0 on clean negative or invalid.
"""
import csv
import importlib.util
import json
import math
import os
import random
import sys
import time

T0 = time.time()
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import oracle  # noqa: E402

_spec = importlib.util.spec_from_file_location(
    "seat024", os.path.join(
        ROOT, "experiments", "024-glyph-reidentification", "run.py"))
s24 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(s24)

P, N = oracle.P, oracle.N
HEADER, R_REAL, S_REAL = oracle.decode_signature()
S_BYTES = list(S_REAL.to_bytes(9, "big"))
SEL9 = [11, 41, 43, 91, 137, 161, 171, 177, 217]
H_BODY = bytes.fromhex(
    "1dffd7ff0d400f0afcc3fdcefc0d400"
    "f0da10f3a390f77ff0d400f68fe0d080f")
# Source-confirmed rows read off the original post (seat 062):
# sel9 plus seat-059 suspects. Same author as the CSV source, so
# these anchor extraction fidelity, not image truth by themselves.
SOURCE_ANCHORS = [
    (9, "A", "u1F9D1.u1F430.2.L+u1F9D1.u1F430.5.R"),
    (11, "A", "u261D.5"),
    (30, "B", "u26F9.1.W"),
    (41, "A", "u1F9D7.5.W"),
    (43, "A", "u270A.2"),
    (52, "B", "u1F468.u1F430.5.L+u1F468.u1F430.4.R"),
    (91, "A", "u1F3C3.3"),
    (129, "A", "u1F3CB.0.M"),
    (137, "A", "u1F9CE.2.W.u27A1"),
    (161, "A", "u1F63A"),
    (171, "A", "u2639"),
    (177, "A", "u1F477.5.W"),
    (196, "B", "u1F9D1_u1FA70.1"),
    (217, "A", "u1F468_u2708.4"),
    (232, "B", "u1FAEA"),
    (244, "B", "u1F469.u1F430.2.L+u1F469.u1F430.3.R"),
]
NON_RGI = (9, 52, 244)
TEMPLATE_ANCHORS = [pos for pos, _arm, _g in SOURCE_ANCHORS
                    if pos not in NON_RGI]
SUSPECTS = (9, 30, 52, 129, 196, 232, 244)
GRID = 16
MIN_TEMPLATES = 240
MAX_TEMPLATES = 1024
MIN_FILLED = 200
ANCHOR_MIN = 12
SEL9_MIN = 8
MARGIN_MIN = 0.02
DISAGREE_MARGIN = 0.03
PERM_REPS = 20
LOO_MIN_RATE = 0.50
LOO_MIN_DENOM = 20
MAX_REPAIR_ROWS = 64
STRIP_CPS = {0x1F3FB, 0x1F3FC, 0x1F3FD, 0x1F3FE, 0x1F3FF,
             0x2640, 0x2642, 0x27A1, 0xFE0F}
PERSON_CPS = {0x1F468, 0x1F469, 0x1F9D1}


def load_rows():
    path = os.path.join(ROOT, "experiments",
                        "002-emoji-transcription", "transcription.csv")
    rows = []
    with open(path, newline="", encoding="utf-8") as fh:
        for rec in csv.DictReader(fh):
            cps = [int(tok, 16) for tok in rec["codepoints_hex"].split()]
            rows.append({"pos": int(rec["index"]),
                         "arm": rec["arm"].strip(),
                         "glyph": rec["glyph"].strip(),
                         "cps": cps,
                         "confidence": rec["confidence"].strip()})
    rows.sort(key=lambda r: r["pos"])
    assert len(rows) == 256
    assert [r["pos"] for r in rows] == list(range(1, 257))
    return rows


ROWS = load_rows()
BY_POS = dict((r["pos"], r) for r in ROWS)


def low_bytes(cps_list):
    return bytes(cp & 0xFF for cps in cps_list for cp in cps)


def on_curve_body(body):
    if len(body) != 32:
        return False
    x = int.from_bytes(body, "big")
    if x >= P:
        return False
    y2 = (pow(x, 3, P) + 7) % P
    y = pow(y2, (P + 1) // 4, P)
    return (y * y) % P == y2


def tier_key(cps):
    clean = []
    for cp in cps:
        if cp in STRIP_CPS:
            continue
        if cp == 0x200D and (not clean or clean[-1] == 0x200D):
            continue
        clean.append(0x1F9D1 if cp in PERSON_CPS else cp)
    while clean and clean[-1] == 0x200D:
        clean.pop()
    return tuple(clean)


def anchors():
    assert HEADER == 39
    assert all(b % 2 == 1 for b in S_BYTES), "s bytes all odd"
    assert len(set(S_BYTES)) == 9
    assert sorted(S_BYTES) == SEL9
    assert low_bytes([BY_POS[p]["cps"] for p in SEL9]) == H_BODY
    assert on_curve_body(H_BODY), "H on curve"
    assert oracle.compress(oracle.mul_jac(1)) == bytes.fromhex(
        "0279be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798")
    assert all(BY_POS[p]["arm"] == "A" for p in SEL9), "sel9 all arm A"
    assert sum(1 for r in ROWS if r["arm"] == "A") == 128
    assert sum(1 for r in ROWS if r["arm"] == "B") == 128
    assert R_REAL + N >= P, "recids 2/3 out of field"
    agree = 0
    for pos, arm, glyph in SOURCE_ANCHORS:
        if BY_POS[pos]["arm"] == arm and BY_POS[pos]["glyph"] == glyph:
            agree += 1
    print("anchor_ok=True sel9=%s source_anchors_agree=%d/%d "
          "template_anchors=%d non_rgi=%s"
          % (",".join(str(p) for p in SEL9), agree,
             len(SOURCE_ANCHORS), len(TEMPLATE_ANCHORS),
             ",".join(str(p) for p in NON_RGI)))
    return agree


# ---------------------------------------------------------- templates

def load_templates():
    path = os.path.join(HERE, "templates.json")
    if not os.path.exists(path):
        print("templates_file=missing")
        return [], 0, 0
    with open(path, encoding="utf-8") as fh:
        doc = json.load(fh)
    raw = doc.get("templates", [])
    templates = []
    seen = set()
    invalid = 0
    duplicates = 0
    for entry in raw:
        try:
            cps = [int(cp) for cp in entry["cps"]]
            bits_hex = str(entry["bits_hex"]).strip().lower()
            aspect = float(entry["aspect"])
        except (KeyError, TypeError, ValueError):
            invalid += 1
            continue
        # Guard every length/range before trusting the entry.
        if (not cps or len(cps) > 16
                or any(cp <= 0 or cp > 0x10FFFF for cp in cps)
                or len(bits_hex) != 64
                or any(ch not in "0123456789abcdef" for ch in bits_hex)
                or not (0.05 < aspect < 20.0)):
            invalid += 1
            continue
        key = tuple(cps)
        if key in seen:
            duplicates += 1
            continue
        seen.add(key)
        templates.append({"cps": cps, "bits": int(bits_hex, 16),
                          "aspect": aspect, "tier": tier_key(cps)})
    print("templates_raw=%d templates_valid_distinct=%d "
          "templates_invalid=%d templates_duplicate=%d status=%s"
          % (len(raw), len(templates), invalid, duplicates,
             doc.get("status", "unspecified")))
    return templates, invalid, duplicates


def distance(cell_bits, cell_aspect, template):
    ham = bin(cell_bits ^ template["bits"]).count("1") / 256.0
    ratio = abs(math.log(cell_aspect / template["aspect"]))
    return ham + 0.25 * min(ratio, 1.0)


def matcher_self_test():
    # Exact-by-construction checks of the distance machinery only;
    # synthetic bitmaps, no glyph claim of any kind.
    full = (1 << 256) - 1
    same = {"cps": [0x1F600], "bits": full, "aspect": 1.0,
            "tier": tier_key([0x1F600])}
    assert distance(full, 1.0, same) == 0.0
    assert distance(0, 1.0, same) == 1.0
    assert tier_key([0x1F468, 0x1F3FF, 0x200D, 0x2708, 0xFE0F]) == \
        tier_key([0x1F469, 0x200D, 0x2708])
    print("matcher_self_test=ok synthetic_only=True")


# ------------------------------------------------------------- geometry

def cell_bitmap(pixels):
    area = len(pixels)
    if area < 20:
        return None
    xs = [p[0] for p in pixels]
    ys = [p[1] for p in pixels]
    minx, maxx = min(xs), max(xs)
    miny, maxy = min(ys), max(ys)
    bw = maxx - minx + 1
    bh = maxy - miny + 1
    counts = [0] * (GRID * GRID)
    for x, y, _lum in pixels:
        bx = min(GRID - 1, (x - minx) * GRID // bw)
        by = min(GRID - 1, (y - miny) * GRID // bh)
        counts[by * GRID + bx] += 1
    capacity = max(1.0, (bw / float(GRID)) * (bh / float(GRID)))
    bits = 0
    for k in range(GRID * GRID):
        if counts[k] / capacity > 0.12:
            bits |= (1 << k)
    return {"bits": bits, "aspect": bw / float(bh), "area": area,
            "bw_px": bw * s24.STRIDE, "bh_px": bh * s24.STRIDE}


def extract_cells():
    """Seat-024 geometry pipeline, reused by import (seat-036 shape).

    Returns (cells_by_pos, chosen_sign, theta_evals). cells_by_pos
    maps position to cell_bitmap dict or None for unfilled cells.
    """
    rows, width, height = s24.decode_png(s24.PNG_PATH)
    assert (width, height) == (2048, 2048), "puzzle.png dimensions"
    mask, mw, mh, fg, cx0, cy0, coin_r = s24.build_mask(
        rows, width, height)
    if len(fg) < 1000:
        print("GEOMETRY diagnostic=too_little_foreground fg=%d" % len(fg))
        return dict((p, None) for p in range(1, 257)), 0, 0
    radii = sorted(math.hypot((idx % mw) * s24.STRIDE - cx0,
                              (idx // mw) * s24.STRIDE - cy0)
                   for idx in fg)
    rmax = radii[int(0.995 * (len(radii) - 1))]
    density = s24.Density(mask, mw, mh)
    theta_evals = 0
    refined = []
    for sign in (-1, 1):
        best_cfg = None
        for scale in (0.92, 0.96, 1.0):
            for p1 in (0.5, 1.0, 2.0, 4.0):
                cfg = {"sign": sign, "scale": scale, "p1": p1,
                       "theta0": 0.0, "cx": cx0, "cy": cy0,
                       "score": None}
                best_theta = 0.0
                best_score = None
                for deg in range(360):
                    cfg["theta0"] = math.radians(deg)
                    score = density.score(cfg, rmax, subset=True)
                    theta_evals += 1
                    if best_score is None or score > best_score:
                        best_theta, best_score = cfg["theta0"], score
                cfg["theta0"] = best_theta
                cfg["score"] = best_score
                if best_cfg is None or best_score > best_cfg["score"]:
                    best_cfg = cfg

        def objective(trial, _density=density, _rmax=rmax):
            return _density.score(trial, _rmax, subset=False)

        refined.append(s24.hill_climb(best_cfg, objective, width, height))
    best = max(refined, key=lambda c: c["score"])
    print("GEOMETRY chosen_sign=%+d theta_evals=%d density_score=%d"
          % (best["sign"], theta_evals, best["score"]))
    # Centroid refit, fixed assignment (seat 016/024).
    centers = s24.centers_of(best, rmax)
    cells_px, coin_px, far_px = s24.assign_pixels(
        rows, fg, mw, centers, cx0, cy0, coin_r)
    fixed = {}
    for n in range(256):
        px = cells_px[n]
        if len(px) >= 20:
            fixed[n] = (len(px),
                        s24.mean([p[0] for p in px]) * s24.STRIDE,
                        s24.mean([p[1] for p in px]) * s24.STRIDE)
    if fixed:
        def refit_objective(trial):
            ctr = s24.centers_of(trial, rmax)
            num = 0.0
            den = 0.0
            for n, (area, ccx, ccy) in fixed.items():
                dx = ccx - ctr[n][0]
                dy = ccy - ctr[n][1]
                num += area * (dx * dx + dy * dy)
                den += area
            return -math.sqrt(num / den) if den else -1e9

        best = s24.hill_climb(best, refit_objective, width, height)
        centers = s24.centers_of(best, rmax)
        cells_px, coin_px, far_px = s24.assign_pixels(
            rows, fg, mw, centers, cx0, cy0, coin_r)
    cells = dict((n + 1, cell_bitmap(cells_px[n])) for n in range(256))
    filled = [p for p in range(1, 257) if cells[p] is not None]
    empty = [p for p in range(1, 257) if cells[p] is None]
    print("CELLS filled=%d/256 empty_indices=%s coin_px=%d far_px=%d"
          % (len(filled), ",".join(str(p) for p in empty) or "none",
             coin_px, far_px))
    for pos in TEMPLATE_ANCHORS + list(NON_RGI):
        cell = cells[pos]
        if cell is None:
            print("anchor_cell pos=%d filled=False" % pos)
        else:
            print("anchor_cell pos=%d filled=True area=%d aspect=%.3f "
                  "ink_bits=%d" % (pos, cell["area"], cell["aspect"],
                                   bin(cell["bits"]).count("1")))
    return cells, best["sign"], theta_evals


# -------------------------------------------------------------- matching

def match_cell(cell, templates):
    scored = []
    for idx, template in enumerate(templates):
        scored.append((distance(cell["bits"], cell["aspect"], template),
                       idx))
    scored.sort()
    return scored


def anchor_evaluation(cells, templates):
    """Anchor top-1/margin facts; counts only, no claim by itself."""
    by_cps = dict((tuple(t["cps"]), t) for t in templates)
    top1 = 0
    sel9_top1 = 0
    margins = []
    covered = 0
    for pos in TEMPLATE_ANCHORS:
        row = BY_POS[pos]
        own = by_cps.get(tuple(row["cps"]))
        cell = cells[pos]
        if own is not None:
            covered += 1
        if own is None or cell is None or not templates:
            print("anchor_match pos=%d covered=%s filled=%s top1=False"
                  % (pos, own is not None, cell is not None))
            continue
        scored = match_cell(cell, templates)
        best_template = templates[scored[0][1]]
        is_top1 = best_template["tier"] == tier_key(row["cps"])
        own_dist = distance(cell["bits"], cell["aspect"], own)
        other_dists = [d for d, idx in scored
                       if templates[idx]["tier"] != tier_key(row["cps"])]
        margin = (min(other_dists) - own_dist) if other_dists else 0.0
        margins.append(margin)
        if is_top1:
            top1 += 1
            if pos in SEL9:
                sel9_top1 += 1
        print("anchor_match pos=%d covered=True filled=True top1=%s "
              "own_dist=%.4f margin=%.4f best_cps=%s"
              % (pos, is_top1, own_dist, margin,
                 " ".join("%X" % cp for cp in best_template["cps"])))
    median_margin = s24.median(margins) if margins else 0.0
    print("anchor_summary covered=%d/%d top1=%d/%d sel9_top1=%d/9 "
          "median_margin=%.4f"
          % (covered, len(TEMPLATE_ANCHORS), top1,
             len(TEMPLATE_ANCHORS), sel9_top1, median_margin))
    return covered, top1, sel9_top1, median_margin


def permutation_control(cells, templates):
    if not templates:
        print("perm_control reps=0 reason=no_templates")
        return None
    rng = random.Random(81)
    counts = []
    for _rep in range(PERM_REPS):
        labels = [t["cps"] for t in templates]
        rng.shuffle(labels)
        shuffled = []
        for template, cps in zip(templates, labels):
            shuffled.append({"cps": cps, "bits": template["bits"],
                             "aspect": template["aspect"],
                             "tier": tier_key(cps)})
        count = 0
        for pos in TEMPLATE_ANCHORS:
            cell = cells[pos]
            if cell is None:
                continue
            scored = match_cell(cell, shuffled)
            if shuffled[scored[0][1]]["tier"] == tier_key(BY_POS[pos]["cps"]):
                count += 1
        counts.append(count)
    print("perm_control reps=%d max=%d mean=%.2f counts=%s"
          % (PERM_REPS, max(counts),
             sum(counts) / float(len(counts)),
             ",".join(str(c) for c in counts)))
    return max(counts)


def loo_control(templates):
    if not templates:
        print("loo_control denom=0 reason=no_templates")
        return 0, 0
    tier_counts = {}
    for template in templates:
        tier_counts[template["tier"]] = \
            tier_counts.get(template["tier"], 0) + 1
    denom = 0
    agree = 0
    for i, template in enumerate(templates):
        if tier_counts[template["tier"]] < 2:
            continue
        denom += 1
        best_dist = None
        best_tier = None
        for j, other in enumerate(templates):
            if i == j:
                continue
            dist = distance(template["bits"], template["aspect"], other)
            if best_dist is None or dist < best_dist:
                best_dist = dist
                best_tier = other["tier"]
        if best_tier == template["tier"]:
            agree += 1
    rate = (agree / float(denom)) if denom else 0.0
    print("loo_control denom=%d agree=%d rate=%.4f" % (denom, agree, rate))
    return denom, agree


# --------------------------------------------------------------- repairs

STATS = {}
SEEN = set()
HITS = 0
MULS = 0


def check(family, value):
    global HITS, MULS
    gen, uniq, hits = STATS.get(family, (0, 0, 0))
    gen += 1
    value %= N
    if value == 0 or value in SEEN:
        STATS[family] = (gen, uniq, hits)
        return
    SEEN.add(value)
    uniq += 1
    MULS += 1
    point = oracle.mul_jac(value)
    is_k = (point[0] % N) == R_REAL
    is_d = oracle.compress(point) == oracle.TARGET_PUBKEY
    if is_k or is_d:
        hits += 1
        HITS += 1
        print("HIT family=%s as_k=%s as_d=%s" % (family, is_k, is_d))
    STATS[family] = (gen, uniq, hits)


def submit_body(family, body):
    check(family, int.from_bytes(body, "big"))
    check(family, int.from_bytes(body[::-1], "big"))


def window(stream, start):
    start = max(0, min(start, len(stream) - 32))
    return stream[start:start + 32]


def assemblies_for(override):
    """10 assembly bodies for one repair variant (dict pos->cps)."""
    def cps_at(pos):
        return override.get(pos, BY_POS[pos]["cps"])

    bodies = [low_bytes([cps_at(p) for p in SEL9]),
              low_bytes([cps_at(p) for p in S_BYTES])]
    full = low_bytes([cps_at(p) for p in range(1, 257)])
    first_pos = min(override) if override else SEL9[0]
    offset = len(low_bytes([cps_at(p) for p in range(1, first_pos)]))
    bodies.append(window(full, 0))
    bodies.append(window(full, len(full) - 32))
    bodies.append(window(full, offset))
    bodies.append(window(full, offset + len(cps_at(first_pos)) - 32))
    for arm in ("A", "B"):
        stream = low_bytes([cps_at(p) for p in range(1, 257)
                            if BY_POS[p]["arm"] == arm])
        bodies.append(window(stream, 0))
        bodies.append(window(stream, len(stream) - 32))
    assert len(bodies) == 10
    return bodies


def disagreement_census_and_repairs(cells, templates):
    by_cps = dict((tuple(t["cps"]), t) for t in templates)
    disagreements = []
    counts = {"agree": 0, "disagree": 0, "unfilled": 0, "uncovered": 0}
    by_arm = {"A": 0, "B": 0}
    sel9_dis = 0
    suspect_dis = 0
    for pos in range(1, 257):
        row = BY_POS[pos]
        cell = cells[pos]
        if cell is None:
            counts["unfilled"] += 1
            continue
        scored = match_cell(cell, templates)
        best_dist, best_idx = scored[0]
        best = templates[best_idx]
        own = by_cps.get(tuple(row["cps"]))
        if own is None:
            counts["uncovered"] += 1
        if best["tier"] == tier_key(row["cps"]):
            counts["agree"] += 1
            continue
        if own is not None:
            own_dist = distance(cell["bits"], cell["aspect"], own)
            margin = own_dist - best_dist
        else:
            other = [d for d, idx in scored
                     if templates[idx]["tier"] != best["tier"]]
            margin = (min(other) - best_dist) if other else 0.0
        if margin < DISAGREE_MARGIN:
            counts["agree"] += 1
            continue
        counts["disagree"] += 1
        by_arm[row["arm"]] += 1
        if pos in SEL9:
            sel9_dis += 1
        if pos in SUSPECTS:
            suspect_dis += 1
        disagreements.append((margin, pos, best["cps"]))
        print("ROW pos=%d arm=%s verdict=disagree margin=%.4f "
              "csv_cps=%s best_cps=%s confidence=%s"
              % (pos, row["arm"], margin,
                 " ".join("%X" % cp for cp in row["cps"]),
                 " ".join("%X" % cp for cp in best["cps"]),
                 row["confidence"]))
    print("census agree=%d disagree=%d unfilled=%d uncovered=%d "
          "disagree_armA=%d disagree_armB=%d disagree_sel9=%d "
          "disagree_suspects=%d"
          % (counts["agree"], counts["disagree"], counts["unfilled"],
             counts["uncovered"], by_arm["A"], by_arm["B"],
             sel9_dis, suspect_dis))
    disagreements.sort(key=lambda item: (-item[0], item[1]))
    capped = disagreements[:MAX_REPAIR_ROWS]
    submit_body("baseline_sel9_control", H_BODY)
    for _margin, pos, best_cps in capped:
        for body in assemblies_for({pos: best_cps}):
            submit_body("repair_single_row", body)
    if len(capped) >= 2:
        override = dict((pos, cps) for _m, pos, cps in capped)
        for body in assemblies_for(override):
            submit_body("repair_simultaneous", body)
    print("repair_rows=%d repair_variants=%d"
          % (len(capped), len(capped) + (1 if len(capped) >= 2 else 0)))
    return counts


# ------------------------------------------------------------------ main

def main():
    anchors()
    matcher_self_test()
    templates, _invalid, _dups = load_templates()
    cells, sign, theta_evals = extract_cells()
    filled = sum(1 for p in range(1, 257) if cells[p] is not None)
    covered, top1, sel9_top1, median_margin = anchor_evaluation(
        cells, templates)
    perm_max = permutation_control(cells, templates)
    loo_denom, loo_agree = loo_control(templates)
    loo_rate = (loo_agree / float(loo_denom)) if loo_denom else 0.0

    reasons = []
    if not (MIN_TEMPLATES <= len(templates) <= MAX_TEMPLATES):
        reasons.append("coverage_templates_%d_outside_%d_%d"
                       % (len(templates), MIN_TEMPLATES, MAX_TEMPLATES))
    if covered != len(TEMPLATE_ANCHORS):
        reasons.append("anchor_coverage_%d_of_%d"
                       % (covered, len(TEMPLATE_ANCHORS)))
    if sign != -1:
        reasons.append("geometry_sign_%+d" % sign)
    if filled < MIN_FILLED:
        reasons.append("filled_cells_%d_below_%d" % (filled, MIN_FILLED))
    if top1 < ANCHOR_MIN:
        reasons.append("anchor_top1_%d_below_%d" % (top1, ANCHOR_MIN))
    if sel9_top1 < SEL9_MIN:
        reasons.append("sel9_top1_%d_below_%d" % (sel9_top1, SEL9_MIN))
    if median_margin <= MARGIN_MIN:
        reasons.append("median_margin_%.4f_not_above_%.2f"
                       % (median_margin, MARGIN_MIN))
    if perm_max is None or top1 <= perm_max:
        reasons.append("perm_control_not_beaten")
    if loo_denom < LOO_MIN_DENOM or loo_rate < LOO_MIN_RATE:
        reasons.append("loo_control_denom_%d_rate_%.4f"
                       % (loo_denom, loo_rate))

    if reasons:
        # Honest invalid: no glyph claims, no repair candidates.
        print("GATE invalid reasons=%s" % ",".join(reasons))
        print("census rows=256 armA_unscored=128 armB_unscored=128 "
              "sel9_unscored=9 suspects_unscored=7 glyph_claims=0 "
              "disagreements=unscored")
        total_gen = 0
        total_uniq = 0
    else:
        print("GATE valid anchor_top1=%d sel9_top1=%d "
              "median_margin=%.4f perm_max=%d loo_rate=%.4f"
              % (top1, sel9_top1, median_margin, perm_max, loo_rate))
        disagreement_census_and_repairs(cells, templates)
        total_gen = 0
        total_uniq = 0
        for family in sorted(STATS):
            gen, uniq, hits = STATS[family]
            total_gen += gen
            total_uniq += uniq
            print("family=%s generated=%d unique=%d hits=%d"
                  % (family, gen, uniq, hits))
        # Construction bound: baseline 2 + <=65 variants x 10
        # assemblies x 2 orientations = 1302.
        assert total_gen <= 1302
    print("SUMMARY theta_evals=%d filled=%d templates=%d "
          "generated=%d unique=%d oracle_muls=%d hits=%d elapsed=%.2fs"
          % (theta_evals, filled, len(templates), total_gen,
             total_uniq, MULS, HITS, time.time() - T0))
    if HITS:
        print("HIT")
    else:
        print("hits=0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
