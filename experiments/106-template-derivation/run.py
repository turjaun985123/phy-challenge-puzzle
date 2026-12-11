#!/usr/bin/env python3
"""Seat 106 template-data derivation + seat-081 rerun contract.

Mission: determine whether seat 081's rendered-template ground
truth gate can be unblocked honestly, and pin the exact contract
under which a future populated templates.json may rerun seat 081.

State at HEAD d2e857e (verified by reading, not execution):
experiments/081-rendered-template-ground-truth/templates.json
ships EMPTY (status empty_no_rendered_reference_set_supplied),
so seat 081's pre-registered gate is invalid by coverage and it
makes zero glyph claims. This seat does NOT fake templates, does
NOT download bulk assets, and does NOT execute derivation code
locally (CI-only law). Web research (text only, 2026-12-12)
identified two pinned, licensed candidate sources:

  * Twemoji jdecked/twemoji tag v17.0.3 (Emoji 17.0, RGI
    sequences only), PNG assets at assets/72x72/<hex>.png,
    graphics CC BY 4.0 (attribution required), code MIT.
  * Noto Emoji googlefonts/noto-emoji (release line 2.057,
    2026-11-09), PNGs at png/128/emoji_u<hex>_<hex>.png
    (128x128), fonts SIL OFL 1.1, tools and most image
    resources Apache-2.0. The licence split must be recorded
    per asset class; it is NOT a single-licence set.

Either source is usable ONLY by an integrator/owner derivation
run with execution rights, version pinned by tag/commit (never
"latest"), with attribution/licence note committed in
templates.json. Deriving ~240-1024 bitmaps requires downloading,
decoding and downsampling rendered PNGs and validating that
derivation -- execution this seat is forbidden. Embedding
bitmaps not actually derived would be fabrication.

What this run.py does in CI (pure stdlib, deterministic,
bounded: 256 rows, <=1024 template entries, no network):
  1. Geometry/provenance anchors: puzzle.png IHDR dimensions
     and sha256 against data/puzzle.json; header 39; s 9 bytes
     all odd/distinct; sorted s-bytes = sel9; sel9 low-byte
     body == H and on-curve; arms 128/128; 16/16 source
     anchors agree with the transcription.
  2. Template schema validation of seat 081's templates.json
     under the exact seat-081 acceptance rules (cps 1..16 in
     range, bits_hex exactly 64 hex chars, aspect in
     (0.05, 20)); invalid or duplicate entries FAIL this seat
     (contract enforcement), where seat 081 merely counts them.
  3. Coverage accounting: distinct row sequences, distinct
     tier keys, own-template coverage of rows / 13 template
     anchors / sel9, shortfall of the row-only universe
     against seat 081's G0 minimum of 240 distinct templates
     (distractor templates beyond the 256 rows are required
     if distinct row sequences < 240 -- selection rule must be
     pre-registered in provenance before any match is seen).
  4. Derivation manifest arithmetic: Twemoji and Noto filename
     for every distinct row sequence, filename collisions,
     ZWJ/FE0F/skin-tone/multi-codepoint census, and the exact
     filenames expected for the 13 template anchors and the
     3 non-RGI rows (9/52/244, for which an RGI-only set has
     no asset by construction).
  5. Gate verdict + exact unblock steps. This seat never
     matches glyphs and never generates oracle candidates:
     glyph_claims=0, generated=0, unique=0, hits=0 always.
     If a future populated templates.json satisfies coverage,
     the verdict flips to coverage_satisfied and seat 081 --
     unchanged, thresholds unlowered -- is the rerun that
     decides G1-G5. Exit 0 on the honest invalid state.
"""
import csv
import hashlib
import json
import os
import struct
import sys
import time

T0 = time.time()
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import oracle  # noqa: E402

P, N = oracle.P, oracle.N
HEADER, R_REAL, S_REAL = oracle.decode_signature()
S_BYTES = list(S_REAL.to_bytes(9, "big"))
SEL9 = [11, 41, 43, 91, 137, 161, 171, 177, 217]
H_BODY = bytes.fromhex(
    "1dffd7ff0d400f0afcc3fdcefc0d400"
    "f0da10f3a390f77ff0d400f68fe0d080f")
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
MIN_TEMPLATES = 240
MAX_TEMPLATES = 1024
STRIP_CPS = {0x1F3FB, 0x1F3FC, 0x1F3FD, 0x1F3FE, 0x1F3FF,
             0x2640, 0x2642, 0x27A1, 0xFE0F}
PERSON_CPS = {0x1F468, 0x1F469, 0x1F9D1}
SKIN_TONES = {0x1F3FB, 0x1F3FC, 0x1F3FD, 0x1F3FE, 0x1F3FF}
PINNED_SOURCES = [
    ("twemoji", "jdecked/twemoji", "tag v17.0.3",
     "assets/72x72/<lowercase-hex-cps-joined-by-dash>.png",
     "graphics CC BY 4.0 attribution required; code MIT; "
     "RGI sequences only"),
    ("noto-emoji", "googlefonts/noto-emoji", "release 2.057",
     "png/128/emoji_u<lowercase-hex-cps-joined-by-underscore>.png",
     "fonts SIL OFL 1.1; tools/most images Apache-2.0; "
     "record licence per asset class"),
]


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
                         "cps": cps})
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
    # Seat 081 / seat 024 T2 tier, reproduced exactly.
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


def twemoji_filename(cps):
    # Seat 081 contract: strip FE0F/FE0E when no ZWJ, keep FE0F
    # when a ZWJ is present; lowercase hex joined by '-'.
    seq = list(cps)
    if 0x200D not in seq:
        seq = [cp for cp in seq if cp not in (0xFE0F, 0xFE0E)]
    return "-".join("%x" % cp for cp in seq) + ".png"


def noto_filename(cps):
    # Candidate name only: FE0F handling in the pinned Noto tree
    # must be confirmed per file by the derivation run; a miss
    # is logged, never silently substituted.
    return "emoji_u" + "_".join("%x" % cp for cp in cps) + ".png"


def geometry_anchors():
    with open(os.path.join(ROOT, "data", "puzzle.json"),
              encoding="utf-8") as fh:
        puzzle = json.load(fh)
    img_path = os.path.join(ROOT, "assets", "puzzle.png")
    with open(img_path, "rb") as fh:
        img = fh.read()
    assert img[:8] == b"\x89PNG\r\n\x1a\n", "puzzle.png signature"
    assert img[12:16] == b"IHDR", "puzzle.png IHDR"
    width, height = struct.unpack(">II", img[16:24])
    assert (width, height) == (2048, 2048), "puzzle.png dimensions"
    assert puzzle["image"]["width"] == 2048
    assert puzzle["image"]["height"] == 2048
    assert puzzle["image"]["emoji_count_claim"] == 256
    digest = hashlib.sha256(img).hexdigest()
    assert digest == puzzle["image"]["sha256"], "puzzle.png sha256"
    print("geometry_anchor png=%dx%d bytes=%d sha256_match=True "
          "emoji_count_claim=256" % (width, height, len(img)))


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
    assert agree == 16, "source anchors agree 16/16"
    assert len(TEMPLATE_ANCHORS) == 13
    assert len(SUSPECTS) == 7
    print("anchor_ok=True sel9=%s source_anchors_agree=16/16 "
          "template_anchors=13 non_rgi=9,52,244 suspects=7"
          % ",".join(str(p) for p in SEL9))


def filename_self_test():
    # Exact-by-construction checks of the naming contract only;
    # synthetic sequences, no glyph claim of any kind.
    assert twemoji_filename([0x2764, 0xFE0F]) == "2764.png"
    assert twemoji_filename([0x261D, 0x1F3FF]) == "261d-1f3ff.png"
    assert twemoji_filename(
        [0x1F468, 0x200D, 0x2708, 0xFE0F]) == "1f468-200d-2708-fe0f.png"
    assert noto_filename([0x1F600]) == "emoji_u1f600.png"
    assert noto_filename(
        [0x1F468, 0x200D, 0x1F4BB]) == "emoji_u1f468_200d_1f4bb.png"
    assert tier_key([0x1F468, 0x1F3FF, 0x200D, 0x2708, 0xFE0F]) == \
        tier_key([0x1F469, 0x200D, 0x2708])
    print("filename_self_test=ok synthetic_only=True")


def manifest():
    distinct = {}
    for row in ROWS:
        distinct.setdefault(tuple(row["cps"]), []).append(row["pos"])
    seqs = sorted(distinct)
    tw_names = [twemoji_filename(list(s)) for s in seqs]
    noto_names = [noto_filename(list(s)) for s in seqs]
    tiers = set(tier_key(list(s)) for s in seqs)
    repeated_rows = sum(len(v) for v in distinct.values() if len(v) > 1)
    census = {
        "distinct_sequences": len(seqs),
        "distinct_tiers": len(tiers),
        "distinct_twemoji_filenames": len(set(tw_names)),
        "twemoji_filename_collisions": len(seqs) - len(set(tw_names)),
        "distinct_noto_filenames": len(set(noto_names)),
        "rows_in_repeated_sequences": repeated_rows,
        "seq_with_zwj": sum(1 for s in seqs if 0x200D in s),
        "seq_with_fe0f": sum(1 for s in seqs if 0xFE0F in s),
        "seq_with_skin_tone": sum(
            1 for s in seqs if any(cp in SKIN_TONES for cp in s)),
        "seq_multi_codepoint": sum(1 for s in seqs if len(s) > 1),
        "max_codepoints": max(len(s) for s in seqs),
        "total_codepoints_rows": sum(len(r["cps"]) for r in ROWS),
    }
    assert census["distinct_sequences"] <= 256
    assert census["distinct_tiers"] <= census["distinct_sequences"]
    shortfall = max(0, MIN_TEMPLATES - census["distinct_sequences"])
    print("manifest " + " ".join(
        "%s=%d" % (k, census[k]) for k in sorted(census)))
    print("coverage_need distinct_row_sequences=%d g0_min=%d "
          "g0_max=%d distractor_shortfall_if_row_only=%d"
          % (census["distinct_sequences"], MIN_TEMPLATES,
             MAX_TEMPLATES, shortfall))
    for pos in TEMPLATE_ANCHORS + list(NON_RGI):
        cps = BY_POS[pos]["cps"]
        print("anchor_file pos=%d non_rgi=%s twemoji=%s noto=%s"
              % (pos, pos in NON_RGI, twemoji_filename(cps),
                 noto_filename(cps)))
    return census, shortfall


def validate_templates():
    path = os.path.join(
        ROOT, "experiments", "081-rendered-template-ground-truth",
        "templates.json")
    assert os.path.exists(path), "seat 081 templates.json exists"
    with open(path, encoding="utf-8") as fh:
        doc = json.load(fh)
    assert isinstance(doc, dict), "templates.json is an object"
    assert doc.get("format") == "seat081-templates-v1", "format pin"
    status = doc.get("status", "unspecified")
    contract = doc.get("derivation_contract", {})
    tokens = ["alpha >= 128", "0.12", "64", "FE0F", "16x16"]
    blob = json.dumps(contract, sort_keys=True)
    present = sum(1 for tok in tokens if tok in blob)
    attribution = str(doc.get("attribution_required_if_twemoji", ""))
    raw = doc.get("templates", [])
    assert isinstance(raw, list)
    seen = set()
    invalid = 0
    duplicates = 0
    provenance_fields = 0
    for entry in raw:
        try:
            cps = [int(cp) for cp in entry["cps"]]
            bits_hex = str(entry["bits_hex"]).strip().lower()
            aspect = float(entry["aspect"])
        except (KeyError, TypeError, ValueError):
            invalid += 1
            continue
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
        if entry.get("source_file") and entry.get("source_sha256"):
            provenance_fields += 1
    # Contract enforcement: a populated file with malformed or
    # duplicate entries is a derivation bug; fail loudly here
    # rather than letting seat 081 silently count-and-exclude.
    assert invalid == 0, "templates_invalid must be 0"
    assert duplicates == 0, "templates_duplicate must be 0"
    print("templates status=%s raw=%d valid_distinct=%d invalid=0 "
          "duplicate=0 contract_tokens=%d/5 attribution_cc_by=%s "
          "entries_with_source_provenance=%d"
          % (status, len(raw), len(seen), present,
             "CC BY 4.0" in attribution, provenance_fields))
    return status, seen


def coverage(seen):
    rows_covered = sum(1 for r in ROWS if tuple(r["cps"]) in seen)
    anchors_covered = sum(
        1 for p in TEMPLATE_ANCHORS if tuple(BY_POS[p]["cps"]) in seen)
    sel9_covered = sum(1 for p in SEL9 if tuple(BY_POS[p]["cps"]) in seen)
    non_rgi_covered = sum(
        1 for p in NON_RGI if tuple(BY_POS[p]["cps"]) in seen)
    print("coverage templates=%d rows_covered=%d/256 "
          "template_anchors_covered=%d/13 sel9_covered=%d/9 "
          "non_rgi_covered=%d/3"
          % (len(seen), rows_covered, anchors_covered,
             sel9_covered, non_rgi_covered))
    return anchors_covered


def main():
    geometry_anchors()
    anchors()
    filename_self_test()
    for name, repo, pin, pattern, licence in PINNED_SOURCES:
        print("pinned_source name=%s repo=%s pin=%s pattern=%s "
              "licence=%s" % (name, repo, pin, pattern, licence))
    _census, shortfall = manifest()
    _status, seen = validate_templates()
    anchors_covered = coverage(seen)

    reasons = []
    if not (MIN_TEMPLATES <= len(seen) <= MAX_TEMPLATES):
        reasons.append("coverage_templates_%d_outside_%d_%d"
                       % (len(seen), MIN_TEMPLATES, MAX_TEMPLATES))
    if anchors_covered != len(TEMPLATE_ANCHORS):
        reasons.append("anchor_coverage_%d_of_%d"
                       % (anchors_covered, len(TEMPLATE_ANCHORS)))
    if reasons:
        print("GATE invalid reasons=%s" % ",".join(reasons))
        print("verdict=template_data_not_derived_under_seat_"
              "constraints glyph_claims=0")
    else:
        print("GATE coverage_satisfied templates=%d "
              "anchor_coverage=13/13 rerun=seat081_unchanged "
              "glyph_claims=0" % len(seen))
        print("verdict=coverage_contract_satisfied_seat081_"
              "decides_g1_g5 glyph_claims=0")

    print("unblock_step_1 integrator_with_execution_rights "
          "fetches ONE pinned source (twemoji tag v17.0.3 "
          "assets/72x72 OR noto-emoji release 2.057 png/128); "
          "never latest; records tag_or_commit and licence "
          "attribution in templates.json provenance")
    print("unblock_step_2 candidate_universe = every distinct "
          "row sequence plus pre-registered distractor RGI "
          "sequences totalling 240..1024 distinct templates "
          "(row-only shortfall=%d); selection rule written in "
          "provenance before any match result is seen" % shortfall)
    print("unblock_step_3 derive per contract: ink alpha>=128, "
          "ink bbox, 16x16 bins set iff count/capacity>0.12, "
          "bits_hex exactly 64 lowercase hex, aspect=bbox_w/"
          "bbox_h, cps exact; log every missing filename "
          "(non-RGI 9/52/244 expected missing in RGI sets); "
          "never substitute silently; record source_file and "
          "source_sha256 per entry")
    print("unblock_step_4 commit ONLY populated "
          "experiments/081-rendered-template-ground-truth/"
          "templates.json as data (plus derivation script in a "
          "new seat for reproducibility); do not edit seat 081 "
          "run.py or lower any threshold")
    print("unblock_step_5 push; CI reruns seat 081 (G0-G5) and "
          "seat 106 (schema/coverage); paste GEOMETRY/CELLS/"
          "anchor_match/GATE/SUMMARY lines into seat 081 "
          "FINDINGS; gate failure with templates populated "
          "means a different rendered set under a new "
          "pre-registered seat, not tuned thresholds")
    print("SUMMARY rows=256 templates=%d generated=0 unique=0 "
          "candidate_muls=0 hits=0 glyph_claims=0 elapsed=%.2fs"
          % (len(seen), time.time() - T0))
    print("hits=0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
