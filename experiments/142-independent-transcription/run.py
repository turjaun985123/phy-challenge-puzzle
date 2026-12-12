#!/usr/bin/env python3
"""Seat 142 independent transcription, second renderer stack.

Mission (seat 140 Batch 15 ranking #2): a fresh cell-by-cell
transcription via a different renderer/font stack than the human
identifications behind seat 002 and the same-author revision of
seat 114 (246/256 identical, not independent), with a
pre-registered diff threshold and a sel9/H anchor check on diffs.

Honest constraint, stated up front: that transcription cannot be
produced inside this seat. CI is checkout plus pure-stdlib Python
with no fetch step, so no font/glyph set can be downloaded at run
time; this seat may not execute derivation/matching code locally
(CI-only law); and no rendered reference set exists in the repo
(seat 081 templates.json still carries 0 templates; seats 081/106
contracts, seat 131 certificate: transcription truth NOT
established). Inventing glyph labels or bitmaps would be
fabrication, worse than an invalid gate.

So this seat ships the executable contract that makes a future
independent transcription decidable the moment it lands, plus
every in-repo check that can run today:

  * Renderer-stack specification: two pinned, licensed stacks
    (seat 106 pins). The independent artifact must name one,
    record its licence, and differ from any stack behind a prior
    template claim.
  * Artifact schema + validator gates I0-I6: format, stack pin,
    blind attestation (matcher never saw seat 002/114 labels;
    thresholds frozen before the diff was seen; only cell
    geometry may be reused), image sha256, 256-row schema,
    per-row matcher margins (a bare label table cannot pass),
    cell-geometry provenance (spiral sign -1, >= 200 filled
    cells, seat 081 G1 vocabulary).
  * Pre-registered diff engine: mechanical classification
    (identical / fe0f / tone / pair_tail / gender_facing /
    tier_identity / sequence), claimed diffs only at margin
    >= 0.03 (seat 081 disagree margin), verdict bands fixed
    below, sel9/H anchor check on sel9 diffs (raw and
    FE0F-normalised bodies both printed).
  * In-repo checks executed now: proven anchors (sel9/H, arms,
    oracle controls, source-anchor extraction fidelity), image
    geometry anchors (PNG signature, IHDR, sha256 vs
    data/puzzle.json), suspect-row census, template census.
  * Synthetic controls assert the classifier, normaliser,
    verdict bands and schema validator on known inputs.
    Machinery only; glyph_claims stays 0 while no artifact
    passes I0-I6.

No oracle candidates are generated in any verdict band
(generated=0, unique=0, hits=0 by construction): seats 114/123/
134 already re-ran the core forms a verified diff can change,
and repair assemblies from new diffs belong to a future
pre-registered seat (or seat 081 unchanged if its G0-G5 gates
ever pass), not to an ad-hoc grind inside the gate seat. A hit,
if a future variant ever printed one, prints HIT + family +
role only -- never a scalar, never a WIF. Deterministic, pure
stdlib, exit 0 on the expected honest gate failure. No local
execution was performed (CI-only law); counts are exact by
construction, proven repo facts, or printed by CI.
"""
import csv
import hashlib
import json
import os
import struct
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
sys.path.insert(0, os.path.join(ROOT, "tools"))
import oracle  # noqa: E402

HEADER, R_REAL, S_REAL = oracle.decode_signature()
S_BYTES = list(S_REAL.to_bytes(9, "big"))
SEL9 = [11, 41, 43, 91, 137, 161, 171, 177, 217]
H_BODY = bytes.fromhex(
    "1dffd7ff0d400f0afcc3fdcefc0d400"
    "f0da10f3a390f77ff0d400f68fe0d080f")
SUSPECTS = (9, 30, 52, 129, 196, 232, 244)
NON_RGI = (9, 52, 244)
# Seat 114 same-author diff positions (cited there; not independent).
DIFF_114 = (9, 30, 52, 78, 171, 187, 243, 244, 251, 255)
# Source-confirmed rows (seat 062 via 081): sel9 plus suspects.
# Same author as the CSV source: these anchor extraction
# fidelity, not image truth by themselves.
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
TONES = (0x1F3FB, 0x1F3FC, 0x1F3FD, 0x1F3FE, 0x1F3FF)
STRIP_CPS = set(TONES) | {0x2640, 0x2642, 0x27A1, 0xFE0F}
PERSON_CPS = {0x1F468, 0x1F469, 0x1F9D1}
GENDER_FACING = (0x2640, 0x2642, 0x27A1)
ZWJ = 0x200D
FE0F = 0xFE0F
PAIR_TAIL = (ZWJ, 0x1F430)
# Standalone bases where seat 002 added FE0F as the standard RGI
# form (its notes list). Normalisation inserts FE0F after these
# when absent; it changes convention, never identity.
FE0F_STANDARD_BASES = {0x2639, 0x2764, 0x2620, 0x1F441, 0x26A0}

# --- Renderer-stack specification (seat 106 pins, reused) ---
# Exactly one stack per artifact. "Second stack" means: machine
# template matching against a pinned rendered set, independent
# of the human identification behind 002/114, and different
# from any stack behind a prior template claim in this repo
# (none has passed yet: seat 081 gate invalid, 0 templates).
STACKS = {
    "twemoji-v17.0.3": {
        "source": "jdecked/twemoji",
        "pin": "v17.0.3",
        "assets": "assets/72x72/",
        "licence": "graphics CC BY 4.0 (attribution required); "
                   "code MIT",
        "note": "RGI sequences only; rows 9/52/244 have no asset "
                "by construction and must be logged missing, "
                "never substituted",
    },
    "noto-emoji-2.057": {
        "source": "googlefonts/noto-emoji",
        "pin": "2.057",
        "assets": "png/128/",
        "licence": "fonts SIL OFL 1.1; tools and most image "
                   "resources Apache-2.0 (record per asset class)",
        "note": "FE0F filename handling confirmed per file in "
                "the pinned tree; missing rows logged, never "
                "substituted",
    },
}
ARTIFACT_NAME = "independent_transcription.json"
ARTIFACT_FORMAT = "seat142-independent-transcription-v1"
BLIND_KEYS = ("blind_to_002", "blind_to_114",
              "matcher_frozen_before_diff",
              "cell_geometry_reuse_only")

# --- Pre-registered diff thresholds (fixed before any diff) ---
# Claimed diff: matcher margin at least seat 081's disagree
# margin. Below it a row is uncertain, not a diff.
MARGIN_MIN = 0.03
# Tone budget: author claim 97% recolouring (seat 002) prices
# ~3% of 256 = 7.68 rows; budget 8. A claim-derived budget,
# not a truth threshold.
TONE_BUDGET = 8
# Beyond 16 claimed diffs (6.25%) one of the two tables, or the
# matcher, is systematically wrong; repair-grinding is banned.
TOTAL_DIFF_MAX = 16
# Beyond 32 uncertain rows (12.5%) the matcher has not earned a
# verdict either way.
UNCERTAIN_MAX = 32
MIN_FILLED_CELLS = 200

GATES = []


def gate(name, ok, detail):
    GATES.append((name, bool(ok)))
    print("gate %s %s %s" % (name, "PASS" if ok else "FAIL", detail))
    return bool(ok)


def load_rows():
    path = os.path.join(ROOT, "experiments",
                        "002-emoji-transcription",
                        "transcription.csv")
    rows = []
    with open(path, newline="", encoding="utf-8") as fh:
        for rec in csv.DictReader(fh):
            rows.append({
                "pos": int(rec["index"]),
                "arm": rec["arm"].strip(),
                "glyph": rec["glyph"].strip(),
                "cps": tuple(int(tok, 16)
                             for tok in rec["codepoints_hex"].split()),
                "conf": rec["confidence"].strip(),
                "notes": rec["notes"].strip(),
            })
    rows.sort(key=lambda r: r["pos"])
    return rows


ROWS = load_rows()
BY_POS = dict((r["pos"], r) for r in ROWS)


def tier_key(cps):
    # Seat 081 / seat 024 T2 tier, reproduced exactly: tone,
    # gender sign, facing and VS16 stripped; person unified.
    clean = []
    for cp in cps:
        if cp in STRIP_CPS:
            continue
        if cp == ZWJ and (not clean or clean[-1] == ZWJ):
            continue
        clean.append(0x1F9D1 if cp in PERSON_CPS else cp)
    while clean and clean[-1] == ZWJ:
        clean.pop()
    return tuple(clean)


def trim_pair_tail(ours, theirs):
    """Return (ours, theirs, is_pair_tail) with a bunny-ears
    pair tail trimmed from whichever side carries it."""
    if len(ours) >= 2 and ours[-2:] == PAIR_TAIL \
            and len(theirs) == len(ours) - 2:
        return ours[:-2], theirs, True
    if len(theirs) >= 2 and theirs[-2:] == PAIR_TAIL \
            and len(ours) == len(theirs) - 2:
        return ours, theirs[:-2], True
    return ours, theirs, False


def classify(ours, theirs):
    """Mechanical diff flags for one row pair. Precedence is
    definitional, not tuned: pair tail is trimmed first (so a
    tone+pair row like seat 114 row 9 is tone+pair_tail, never
    a tier change), then tone / fe0f / gender_facing sequence
    comparisons, then pair-adjusted tier identity."""
    if ours == theirs:
        return ("identical",)
    flags = []
    a, b, is_pair = trim_pair_tail(ours, theirs)
    # Tone/fe0f/gender comparisons run on the untrimmed pair so
    # a combined tone+pair diff keeps both flags; tier identity
    # runs on the trimmed pair.
    if [c for c in ours if c in TONES] != \
            [c for c in theirs if c in TONES]:
        flags.append("tone")
    if ours.count(FE0F) != theirs.count(FE0F):
        flags.append("fe0f")
    if [c for c in ours if c in GENDER_FACING] != \
            [c for c in theirs if c in GENDER_FACING]:
        flags.append("gender_facing")
    if is_pair:
        flags.append("pair_tail")
    if tier_key(a) != tier_key(b):
        flags.append("tier_identity")
    if not flags:
        flags.append("sequence")
    return tuple(flags)


def fe0f_normalise(cps):
    out = []
    for i, cp in enumerate(cps):
        out.append(cp)
        if cp in FE0F_STANDARD_BASES:
            nxt = cps[i + 1] if i + 1 < len(cps) else None
            if nxt != FE0F:
                out.append(FE0F)
    return tuple(out)


def low_bytes(cps):
    return bytes(cp & 0xFF for cp in cps)


def sel9_body(table, normalise):
    out = b""
    for pos in SEL9:
        cps = table[pos]
        if normalise:
            cps = fe0f_normalise(cps)
        out += low_bytes(cps)
    return out


def verdict_band(total_claimed, tier_diffs, tone_diffs,
                 uncertain, anchor_state):
    """Pre-registered reading of a validated diff census.
    anchor_state: pass / conflict / uncertain (sel9/H check)."""
    if anchor_state == "conflict":
        return "ANCHOR_CONFLICT"
    if anchor_state == "uncertain" or uncertain > UNCERTAIN_MAX:
        return "INCONCLUSIVE_UNCERTAIN"
    if total_claimed > TOTAL_DIFF_MAX:
        return "SYSTEMATIC_DISAGREEMENT"
    if tier_diffs == 0 and tone_diffs <= TONE_BUDGET:
        return "CORROBORATED_WITHIN_BUDGET"
    return "REPAIR_AXIS_NAMED"


def validate_artifact(doc, image_sha):
    """I1-I6 schema/provenance checks over a parsed artifact.
    Returns list of (gate_name, ok, detail). Pure function so
    synthetic controls can exercise every branch."""
    results = []
    if not isinstance(doc, dict):
        return [("I1_stack_pin_licence", False, "not_an_object"),
                ("I2_blind_attestation", False, "not_an_object"),
                ("I3_image_sha_match", False, "not_an_object"),
                ("I4_rows_schema_256", False, "not_an_object"),
                ("I5_matcher_margins", False, "not_an_object"),
                ("I6_geometry_provenance", False, "not_an_object")]
    stack_id = doc.get("stack_id")
    spec = STACKS.get(stack_id)
    prior = doc.get("prior_stack_id")
    i1 = (doc.get("format") == ARTIFACT_FORMAT
          and spec is not None
          and doc.get("source_pin") == spec["pin"]
          and doc.get("licence_recorded") == spec["licence"]
          and prior != stack_id)
    results.append(("I1_stack_pin_licence", i1,
                    "stack_id=%s prior_stack_id=%s"
                    % (stack_id, prior)))
    blind = doc.get("blind_attestation")
    i2 = isinstance(blind, dict) and all(
        blind.get(k) is True for k in BLIND_KEYS)
    results.append(("I2_blind_attestation", i2,
                    "keys=%s" % (",".join(BLIND_KEYS),)))
    i3 = doc.get("image_sha256") == image_sha
    results.append(("I3_image_sha_match", i3,
                    "match=%s" % i3))
    rows = doc.get("rows")
    i4 = False
    i5 = False
    if isinstance(rows, list) and len(rows) == 256:
        seen = []
        schema_ok = True
        margins_ok = True
        for rec in rows:
            if not isinstance(rec, dict):
                schema_ok = False
                margins_ok = False
                break
            pos = rec.get("pos")
            cps = rec.get("cps")
            if not isinstance(pos, int) or isinstance(pos, bool) \
                    or not 1 <= pos <= 256:
                schema_ok = False
                break
            seen.append(pos)
            want_arm = "A" if pos % 2 == 1 else "B"
            if rec.get("arm") != want_arm:
                schema_ok = False
                break
            if not isinstance(cps, list) or not 1 <= len(cps) <= 16 \
                    or not all(isinstance(c, int)
                               and not isinstance(c, bool)
                               and 0x20 <= c <= 0x10FFFF
                               for c in cps):
                schema_ok = False
                break
            margin = rec.get("margin")
            if not isinstance(margin, (int, float)) \
                    or isinstance(margin, bool) \
                    or not 0.0 <= float(margin) <= 2.0:
                margins_ok = False
        i4 = schema_ok and sorted(seen) == list(range(1, 257))
        i5 = i4 and margins_ok
    results.append(("I4_rows_schema_256", i4,
                    "rows=%s" % (len(rows) if isinstance(rows, list)
                                  else "absent",)))
    results.append(("I5_matcher_margins", i5,
                    "margin_per_row_required=True"))
    geom = doc.get("cell_geometry")
    matcher = doc.get("matcher")
    i6 = (isinstance(geom, dict)
          and geom.get("spiral_sign") == -1
          and isinstance(geom.get("filled_cells"), int)
          and geom.get("filled_cells") >= MIN_FILLED_CELLS
          and isinstance(matcher, dict)
          and bool(matcher.get("distance"))
          and bool(matcher.get("margin_definition")))
    results.append(("I6_geometry_provenance", i6,
                    "sign=-1 filled>=%d distance+margin_named"
                    % MIN_FILLED_CELLS))
    return results


def synthetic_artifact(image_sha):
    rows = []
    for pos in range(1, 257):
        rows.append({"pos": pos,
                     "arm": "A" if pos % 2 == 1 else "B",
                     "cps": [0x1F600], "margin": 0.1})
    spec = STACKS["noto-emoji-2.057"]
    return {
        "format": ARTIFACT_FORMAT,
        "stack_id": "noto-emoji-2.057",
        "source_pin": spec["pin"],
        "licence_recorded": spec["licence"],
        "prior_stack_id": None,
        "blind_attestation": dict((k, True) for k in BLIND_KEYS),
        "image_sha256": image_sha,
        "cell_geometry": {"spiral_sign": -1, "filled_cells": 240},
        "matcher": {"distance": "synthetic",
                    "margin_definition": "synthetic"},
        "rows": rows,
    }


def synthetic_controls(image_sha):
    # Classifier: known pairs, including the seat 114 row 9
    # tone+pair shape whose kind classification failed in
    # seat 131's actual CI run.
    assert classify((0x1F600,), (0x1F600,)) == ("identical",)
    assert classify((0x2639, FE0F), (0x2639,)) == ("fe0f",)
    assert classify((0x1F574, 0x1F3FF),
                    (0x1F574, 0x1F3FE)) == ("tone",)
    ours9 = (0x1F9D1, 0x1F3FC, ZWJ, 0x1F430, ZWJ, 0x1F9D1,
             0x1F3FF, ZWJ, 0x1F430)
    theirs9 = (0x1F9D1, 0x1F3FC, ZWJ, 0x1F430, ZWJ, 0x1F9D1,
               0x1F3FE)
    assert classify(ours9, theirs9) == ("tone", "pair_tail")
    assert classify((0x1F468, ZWJ, 0x1F430),
                    (0x1F468,)) == ("pair_tail",)
    assert classify((0x1F600,), (0x1F601,)) == ("tier_identity",)
    assert classify((0x26F9, ZWJ, 0x2640, FE0F),
                    (0x26F9, ZWJ, 0x2642, FE0F)) == \
        ("gender_facing",)
    assert classify((0x1F468, 0x1F3FF, ZWJ, 0x1F527),
                    (0x1F469, 0x1F3FB, ZWJ, 0x1F527)) == ("tone",)
    # FE0F normaliser: convention only, idempotent.
    assert fe0f_normalise((0x2639,)) == (0x2639, FE0F)
    assert fe0f_normalise((0x2639, FE0F)) == (0x2639, FE0F)
    assert fe0f_normalise((0x1F600,)) == (0x1F600,)
    # Verdict bands at every pre-registered boundary.
    assert verdict_band(0, 0, 0, 0, "pass") == \
        "CORROBORATED_WITHIN_BUDGET"
    assert verdict_band(8, 0, 8, 0, "pass") == \
        "CORROBORATED_WITHIN_BUDGET"
    assert verdict_band(9, 0, 9, 0, "pass") == "REPAIR_AXIS_NAMED"
    assert verdict_band(1, 1, 0, 0, "pass") == "REPAIR_AXIS_NAMED"
    assert verdict_band(16, 4, 4, 0, "pass") == "REPAIR_AXIS_NAMED"
    assert verdict_band(17, 0, 0, 0, "pass") == \
        "SYSTEMATIC_DISAGREEMENT"
    assert verdict_band(0, 0, 0, 33, "pass") == \
        "INCONCLUSIVE_UNCERTAIN"
    assert verdict_band(0, 0, 0, 0, "uncertain") == \
        "INCONCLUSIVE_UNCERTAIN"
    assert verdict_band(99, 9, 9, 99, "conflict") == \
        "ANCHOR_CONFLICT"
    # Schema validator: a fully valid synthetic artifact passes
    # I1-I6; each single mutation fails its own gate.
    doc = synthetic_artifact(image_sha)
    base = validate_artifact(doc, image_sha)
    assert len(base) == 6 and all(ok for _n, ok, _d in base)
    mutations = []
    bad = synthetic_artifact(image_sha)
    bad["source_pin"] = "latest"
    mutations.append(("I1_stack_pin_licence", bad))
    bad = synthetic_artifact(image_sha)
    bad["prior_stack_id"] = "noto-emoji-2.057"
    mutations.append(("I1_stack_pin_licence", bad))
    bad = synthetic_artifact(image_sha)
    bad["blind_attestation"]["blind_to_002"] = False
    mutations.append(("I2_blind_attestation", bad))
    bad = synthetic_artifact(image_sha)
    bad["image_sha256"] = "0" * 64
    mutations.append(("I3_image_sha_match", bad))
    bad = synthetic_artifact(image_sha)
    bad["rows"] = bad["rows"][:255]
    mutations.append(("I4_rows_schema_256", bad))
    bad = synthetic_artifact(image_sha)
    del bad["rows"][0]["margin"]
    mutations.append(("I5_matcher_margins", bad))
    bad = synthetic_artifact(image_sha)
    bad["cell_geometry"]["spiral_sign"] = 1
    mutations.append(("I6_geometry_provenance", bad))
    for want_gate, mutated in mutations:
        got = dict((n, ok) for n, ok, _d
                   in validate_artifact(mutated, image_sha))
        assert got[want_gate] is False, want_gate
    print("synthetic_controls ok=True classifier=8 normaliser=3 "
          "bands=9 validator_mutations=%d glyph_claims=0"
          % len(mutations))


def anchors():
    assert HEADER == 39
    assert bytes(S_BYTES).hex() == "5b890b292ba1abd9b1"
    assert all(b % 2 == 1 for b in S_BYTES)
    assert len(set(S_BYTES)) == 9
    assert sorted(S_BYTES) == SEL9
    assert len(ROWS) == 256
    assert [r["pos"] for r in ROWS] == list(range(1, 257))
    assert sum(1 for r in ROWS if r["arm"] == "A") == 128
    assert sum(1 for r in ROWS if r["arm"] == "B") == 128
    assert all(BY_POS[p]["arm"] == "A" for p in SEL9)
    table = dict((r["pos"], r["cps"]) for r in ROWS)
    body = sel9_body(table, False)
    assert body == H_BODY and len(body) == 32
    assert sel9_body(table, True) == H_BODY
    assert all(b != 0 for b in body)
    h_point = oracle.decompress(b"\x03" + body)
    assert oracle.compress(h_point) == b"\x03" + body
    assert oracle.compress(oracle.mul_jac(1)) == \
        oracle.compress(oracle.G)
    assert oracle.compress(oracle.decompress(
        oracle.TARGET_PUBKEY)) == oracle.TARGET_PUBKEY
    assert b"\x03" + body != oracle.TARGET_PUBKEY
    assert not oracle.is_hit(0) and not oracle.is_hit(1)
    agree = sum(1 for pos, arm, glyph in SOURCE_ANCHORS
                if BY_POS[pos]["arm"] == arm
                and BY_POS[pos]["glyph"] == glyph)
    assert agree == 16, "source anchors agree 16/16"
    print("anchor_ok=True sel9=%s arms=128/128 h_prefix=03 "
          "h_on_curve=True source_anchors=16/16"
          % ",".join(str(p) for p in SEL9))
    return table


def image_geometry_anchor():
    with open(os.path.join(ROOT, "data", "puzzle.json"),
              encoding="utf-8") as fh:
        puzzle = json.load(fh)
    img_path = os.path.join(ROOT, puzzle["image"]["file"])
    with open(img_path, "rb") as fh:
        img = fh.read()
    assert img[:8] == b"\x89PNG\r\n\x1a\n"
    assert img[12:16] == b"IHDR"
    width, height = struct.unpack(">II", img[16:24])
    assert width == puzzle["image"]["width"]
    assert height == puzzle["image"]["height"]
    sha = hashlib.sha256(img).hexdigest()
    assert sha == puzzle["image"]["sha256"]
    assert puzzle["image"]["emoji_count_claim"] == 256
    print("geometry_anchor png=%dx%d bytes=%d sha256_match=True "
          "emoji_count_claim=256" % (width, height, len(img)))
    return sha


def suspect_census():
    for pos in SUSPECTS:
        row = BY_POS[pos]
        print("suspect pos=%d arm=%s conf=%s non_rgi=%s "
              "in_114_diff=%s in_sel9=%s notes=%s"
              % (pos, row["arm"], row["conf"],
                 pos in NON_RGI, pos in DIFF_114, pos in SEL9,
                 row["notes"] or "-"))
    gate("S1_suspects_disjoint_sel9",
         not (set(SUSPECTS) & set(SEL9)),
         "overlap=%s" % sorted(set(SUSPECTS) & set(SEL9)))
    gate("S2_non_rgi_subset_suspects",
         set(NON_RGI) <= set(SUSPECTS),
         "non_rgi=%s" % (list(NON_RGI),))
    sel9_conf = [BY_POS[p]["conf"] for p in SEL9]
    gate("S3_sel9_all_high_confidence",
         all(c == "high" for c in sel9_conf),
         "sel9_conf=%s" % ",".join(sel9_conf))
    conf_census = {}
    for row in ROWS:
        conf_census[row["conf"]] = conf_census.get(row["conf"], 0) + 1
    print("confidence_census %s"
          % " ".join("%s=%d" % (k, conf_census[k])
                     for k in sorted(conf_census)))


def template_census():
    path = os.path.join(ROOT, "experiments",
                        "081-rendered-template-ground-truth",
                        "templates.json")
    count = -1
    status = "missing"
    if os.path.exists(path):
        with open(path, encoding="utf-8") as fh:
            doc = json.load(fh)
        templates = doc.get("templates", [])
        count = len(templates) if isinstance(templates, list) else -1
        status = str(doc.get("status", "unstated"))
    print("templates_seat081 count=%d status=%s" % (count, status))
    return count


def print_stack_spec():
    for stack_id in sorted(STACKS):
        spec = STACKS[stack_id]
        print("stack_spec id=%s source=%s pin=%s assets=%s "
              "licence=%s note=%s"
              % (stack_id, spec["source"], spec["pin"],
                 spec["assets"], spec["licence"], spec["note"]))
    print("thresholds margin_min=%.2f tone_budget=%d "
          "total_diff_max=%d uncertain_max=%d min_filled=%d"
          % (MARGIN_MIN, TONE_BUDGET, TOTAL_DIFF_MAX,
             UNCERTAIN_MAX, MIN_FILLED_CELLS))


def diff_engine(doc, table):
    """Run only on an artifact that passed I0-I6. Returns
    (verdict, claimed, uncertain, glyph_claims)."""
    theirs = {}
    margins = {}
    for rec in doc["rows"]:
        theirs[rec["pos"]] = tuple(rec["cps"])
        margins[rec["pos"]] = float(rec["margin"])
    claimed = []
    uncertain = []
    tier_diffs = 0
    tone_diffs = 0
    for pos in range(1, 257):
        flags = classify(table[pos], theirs[pos])
        if flags == ("identical",):
            continue
        if margins[pos] < MARGIN_MIN:
            uncertain.append(pos)
            continue
        claimed.append((pos, flags, margins[pos]))
        if "tier_identity" in flags:
            tier_diffs += 1
        if "tone" in flags:
            tone_diffs += 1
        print("diff pos=%d arm=%s flags=%s margin=%.4f sel9=%s "
              "suspect=%s"
              % (pos, BY_POS[pos]["arm"], "+".join(flags),
                 margins[pos], pos in SEL9, pos in SUSPECTS))
    for pos in uncertain:
        print("uncertain pos=%d margin=%.4f sel9=%s"
              % (pos, margins[pos], pos in SEL9))
    # sel9/H anchor check on diffs only: with no sel9 diff the
    # body is the proven H by construction; each claimed sel9
    # diff is also priced singleton against the baseline table.
    sel9_claimed = [p for p, _f, _m in claimed if p in SEL9]
    sel9_uncertain = [p for p in uncertain if p in SEL9]
    raw_body = sel9_body(theirs, False)
    norm_body = sel9_body(theirs, True)
    print("sel9_anchor claimed_diffs=%s uncertain=%s "
          "raw_len=%d raw_is_h=%s normalised_len=%d "
          "normalised_is_h=%s"
          % (sel9_claimed, sel9_uncertain, len(raw_body),
             raw_body == H_BODY, len(norm_body),
             norm_body == H_BODY))
    for pos in sel9_claimed:
        single = dict(table)
        single[pos] = theirs[pos]
        print("sel9_singleton pos=%d normalised_is_h=%s"
              % (pos, sel9_body(single, True) == H_BODY))
    if norm_body == H_BODY and len(norm_body) == 32:
        anchor_state = "pass"
    elif sel9_uncertain and not sel9_claimed:
        anchor_state = "uncertain"
    else:
        anchor_state = "conflict"
    verdict = verdict_band(len(claimed), tier_diffs, tone_diffs,
                           len(uncertain), anchor_state)
    print("diff_census claimed=%d tier=%d tone=%d uncertain=%d "
          "anchor_state=%s verdict=%s"
          % (len(claimed), tier_diffs, tone_diffs,
             len(uncertain), anchor_state, verdict))
    return verdict, len(claimed), len(uncertain), 256


def main():
    start = time.time()
    table = anchors()
    image_sha = image_geometry_anchor()
    synthetic_controls(image_sha)
    print_stack_spec()
    suspect_census()
    templates = template_census()

    artifact_path = os.path.join(HERE, ARTIFACT_NAME)
    present = os.path.exists(artifact_path)
    gate("I0_artifact_present", present,
         "path=experiments/142-independent-transcription/%s"
         % ARTIFACT_NAME)
    verdict = "GATE_INVALID"
    glyph_claims = 0
    reasons = []
    if not present:
        for name in ("I1_stack_pin_licence", "I2_blind_attestation",
                     "I3_image_sha_match", "I4_rows_schema_256",
                     "I5_matcher_margins",
                     "I6_geometry_provenance"):
            gate(name, False, "artifact_absent")
        reasons.append("independent_artifact_absent")
        if templates == 0:
            reasons.append("seat081_templates_0_no_rendered_set_in_repo")
        reasons.append("ci_stdlib_no_fetch_cannot_obtain_glyph_set")
        reasons.append("seat_may_not_execute_derivation_locally")
        gate("D0_diff_threshold_evaluated", False, "artifact_absent")
    else:
        with open(artifact_path, encoding="utf-8") as fh:
            doc = json.load(fh)
        results = validate_artifact(doc, image_sha)
        all_ok = True
        for name, ok, detail in results:
            all_ok = gate(name, ok, detail) and all_ok
        if all_ok:
            verdict, _c, _u, glyph_claims = diff_engine(doc, table)
            gate("D0_diff_threshold_evaluated", True,
                 "verdict=%s" % verdict)
        else:
            reasons.append("artifact_failed_I1_I6")
            gate("D0_diff_threshold_evaluated", False,
                 "artifact_invalid")
    passed = sum(1 for _n, ok in GATES if ok)
    print("gates pass=%d fail=%d total=%d"
          % (passed, len(GATES) - passed, len(GATES)))
    if verdict == "GATE_INVALID":
        print("GATE invalid reasons=%s" % ",".join(reasons))
        print("transcription_truth=NOT_ESTABLISHED "
              "independent_transcription=ABSENT")
    else:
        print("GATE valid verdict=%s" % verdict)
        print("transcription_truth=SEE_VERDICT_BAND "
              "independent_transcription=PRESENT")
    print("unblock_1 integrator_with_execution_rights fetches ONE "
          "pinned stack (twemoji v17.0.3 assets/72x72 CC BY 4.0, "
          "or noto-emoji 2.057 png/128 OFL/Apache split); "
          "never latest")
    print("unblock_2 derive templates per seat 081 contract "
          "(ink alpha>=128, 16x16 bins >0.12, 64-hex bits, "
          "aspect, exact cps, source_file+sha256 per entry, "
          "240-1024 distinct incl. pre-registered distractors, "
          "non-RGI 9/52/244 logged missing)")
    print("unblock_3 match all 256 cells blind to 002/114 labels "
          "(cell geometry reuse only, sign -1, >=200 filled), "
          "thresholds frozen before diff, per-row margin kept")
    print("unblock_4 commit %s beside this run.py with stack pin, "
          "licence, blind attestation, image sha256; CI then "
          "evaluates I0-I6 + diff bands unchanged" % ARTIFACT_NAME)
    print("SUMMARY generated=0 unique=0 hits=0 glyph_claims=%d "
          "verdict=%s elapsed=%.2fs"
          % (glyph_claims, verdict, time.time() - start))
    return 0


if __name__ == "__main__":
    sys.exit(main())
