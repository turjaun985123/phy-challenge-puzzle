#!/usr/bin/env python3
"""Seat 113: human adjudication sheet for suspect rows (Batch 12).

Deliverable is ADJUDICATION.md in this directory: a decision sheet
for the owner's eyes covering the seat-059 suspect rows (arm A 2:
rows 9, 129; arm B 5: rows 30, 52, 196, 232, 244), the proven
non-RGI subset (rows 9, 52, 244, seats 061/073) inside that set,
and the nine sel9 rows as controls. Seat 042's arm-A census agrees
on the arm-A suspect count (2); seat 110 ranked this sheet because
machine routes failed (024 glyph shape re-ID invalid, 081 template
gate invalid, tone-vs-grey chance-level 016/029).

This seat makes NO glyph claim. It generates no key candidates
(hits=0 by construction) and commits no crop or image: coordinates
and instructions only. Crops, if the owner makes them, stay out of
the repo.

Geometry honesty: seat 016 proved the family (phyllotaxis sqrt
spiral, sign -1, 240/256 cells covered, in-out draw order) and
seat 042 used r = scale*sqrt(n+off), angle = theta0 - n*GOLDEN
with n = index-1. But no fitted theta0/scale/centre/off values are
committed anywhere in this repo (016/042 FINDINGS are CI-pending
texts; ANALYSIS.md records only covered-cell counts). Inventing
absolute pixel coordinates would be faking, so this run prints
only what proven constants determine: n, relative angle
(-n*golden_angle mod 360, i.e. angle relative to row 1), and the
radius-fraction interval over seat 042's offset grid
off in {0.5, 1, 2, 4}. ADJUDICATION.md gives the formula that
turns those into pixel coordinates once fitted parameters are
pasted from a geometry seat's CI log, plus a counting-from-the-
centre locating protocol that needs no fitted parameters, gated
on the sel9 controls matching first.

Validation performed here (CI only, pure stdlib, deterministic):
CSV anchors (256 rows, arms 128/128), signature header and sel9
anchor via the oracle, every sheet row's embedded arm/confidence/
skin_tone/codepoints/name checked character-for-character against
the seat-002 CSV, suspect/control/non-RGI set relations, the
non-RGI rows ending in the 200D 1F430 tail, question-code census,
ADJUDICATION.md containing every row id, every used question code
and the verdict vocabulary, containing no embedded image, and
this directory containing only .py/.md files (no committed crop).
Counts are printed; exit 0 on success. No scalar is ever printed.
"""
import csv
import json
import math
import os
import sys
import time

T0 = time.time()
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import oracle  # noqa: E402

SEL9 = [11, 41, 43, 91, 137, 161, 171, 177, 217]
SUSPECT_A = [9, 129]
SUSPECT_B = [30, 52, 196, 232, 244]
NON_RGI = [9, 52, 244]
GOLDEN_RAD = 2.39996322972865332
GOLDEN_DEG = 137.50776405003785
SIGN = -1
OFF_GRID = (0.5, 1.0, 2.0, 4.0)
CROP_HALF_PX = 100
CONTEXT_HALF_PX = 160
ENLARGE = 4
VERDICTS = ("CONFIRM", "DIFFER", "UNSURE", "CANNOT_LOCATE")

QUESTIONS = {
    "Q_FIG_COUNT": "how many figures are in the cell",
    "Q_BASE_LR": "left and right figure presentation",
    "Q_TONE_LR": "left vs right tone, relative and category",
    "Q_RABBIT_EARS": "bunny ears on each figure or separate rabbit",
    "Q_TONE_SINGLE": "single figure tone category or default",
    "Q_GENDER_PRESENT": "gender presentation visible or not",
    "Q_OBJECT": "object or prop visible, described blind",
    "Q_POSE": "pose and footwear described blind",
    "Q_FACE_FEATURES": "face features described blind",
    "Q_FACING": "facing direction of the figure",
    "Q_CONTROL_MATCH": "blind description matches CSV claim or not",
}

# (index, group, reason, question codes,
#  arm, confidence, skin_tone, codepoints_hex, name)
# CSV fields copied exactly from experiments/002 transcription.csv;
# run.py asserts them against the CSV so any drift fails CI.
SHEET = [
    (9, "suspect_A", "low_confidence+non_rgi_tail",
     ("Q_FIG_COUNT", "Q_BASE_LR", "Q_TONE_LR", "Q_RABBIT_EARS"),
     "A", "low", "medium-light+dark",
     "1F9D1 1F3FC 200D 1F430 200D 1F9D1 1F3FF 200D 1F430",
     "people with bunny ears: medium-light skin tone, "
     "dark skin tone"),
    (129, "suspect_A", "medium_confidence+vs16_watch",
     ("Q_TONE_SINGLE", "Q_GENDER_PRESENT", "Q_OBJECT"),
     "A", "medium", "default",
     "1F3CB 200D 2642 FE0F",
     "man lifting weights"),
    (30, "suspect_B", "medium_confidence+name_inferred",
     ("Q_TONE_SINGLE", "Q_GENDER_PRESENT", "Q_OBJECT"),
     "B", "medium", "light",
     "26F9 1F3FB 200D 2640 FE0F",
     "woman bouncing ball: light skin tone"),
    (52, "suspect_B", "low_confidence+non_rgi_tail",
     ("Q_FIG_COUNT", "Q_BASE_LR", "Q_TONE_LR", "Q_RABBIT_EARS"),
     "B", "low", "dark+medium-dark",
     "1F468 1F3FF 200D 1F430 200D 1F468 1F3FE 200D 1F430",
     "men with bunny ears: dark skin tone, "
     "medium-dark skin tone"),
    (196, "suspect_B", "medium_confidence+sequence_unverified",
     ("Q_TONE_SINGLE", "Q_POSE", "Q_OBJECT"),
     "B", "medium", "light",
     "1F9D1 1F3FB 200D 1FA70",
     "ballet dancer: light skin tone"),
    (232, "suspect_B", "medium_confidence+codepoint_unverified",
     ("Q_FACE_FEATURES", "Q_TONE_SINGLE"),
     "B", "medium", "none",
     "1FAEA",
     "distorted face"),
    (244, "suspect_B", "low_confidence+non_rgi_tail",
     ("Q_FIG_COUNT", "Q_BASE_LR", "Q_TONE_LR", "Q_RABBIT_EARS"),
     "B", "low", "medium-light+medium",
     "1F469 1F3FC 200D 1F430 200D 1F469 1F3FD 200D 1F430",
     "women with bunny ears: medium-light skin tone, "
     "medium skin tone"),
    (11, "control_sel9", "sel9_control",
     ("Q_CONTROL_MATCH", "Q_TONE_SINGLE"),
     "A", "high", "dark", "261D 1F3FF",
     "index pointing up: dark skin tone"),
    (41, "control_sel9", "sel9_control",
     ("Q_CONTROL_MATCH", "Q_TONE_SINGLE"),
     "A", "high", "dark", "1F9D7 1F3FF 200D 2640 FE0F",
     "woman climbing: dark skin tone"),
    (43, "control_sel9", "sel9_control",
     ("Q_CONTROL_MATCH", "Q_TONE_SINGLE"),
     "A", "high", "medium-light", "270A 1F3FC",
     "raised fist: medium-light skin tone"),
    (91, "control_sel9", "sel9_control",
     ("Q_CONTROL_MATCH", "Q_TONE_SINGLE"),
     "A", "high", "medium", "1F3C3 1F3FD",
     "person running: medium skin tone"),
    (137, "control_sel9", "sel9_control",
     ("Q_CONTROL_MATCH", "Q_TONE_SINGLE", "Q_FACING"),
     "A", "high", "medium-light",
     "1F9CE 1F3FC 200D 2640 FE0F 200D 27A1 FE0F",
     "woman kneeling: medium-light skin tone, facing right"),
    (161, "control_sel9", "sel9_control",
     ("Q_CONTROL_MATCH",),
     "A", "high", "none", "1F63A",
     "grinning cat"),
    (171, "control_sel9", "sel9_control",
     ("Q_CONTROL_MATCH",),
     "A", "high", "none", "2639 FE0F",
     "frowning face"),
    (177, "control_sel9", "sel9_control",
     ("Q_CONTROL_MATCH", "Q_TONE_SINGLE"),
     "A", "high", "dark", "1F477 1F3FF 200D 2640 FE0F",
     "woman construction worker: dark skin tone"),
    (217, "control_sel9", "sel9_control",
     ("Q_CONTROL_MATCH", "Q_TONE_SINGLE"),
     "A", "high", "medium-dark",
     "1F468 1F3FE 200D 2708 FE0F",
     "man pilot: medium-dark skin tone"),
]


def load_csv():
    path = os.path.join(ROOT, "experiments",
                        "002-emoji-transcription",
                        "transcription.csv")
    rows = {}
    with open(path, newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            rows[int(row["index"])] = row
    return rows


def band_of(n):
    # Sheet convention only (radial quartile by draw index),
    # not a fitted-geometry claim.
    if n < 64:
        return "inner"
    if n < 128:
        return "inner_mid"
    if n < 192:
        return "outer_mid"
    return "outer"


def main():
    rows = load_csv()
    assert len(rows) == 256
    assert sorted(rows) == list(range(1, 257))
    arm_counts = {"A": 0, "B": 0}
    for idx in range(1, 257):
        arm_counts[rows[idx]["arm"].strip()] += 1
        expected_arm = "A" if idx % 2 == 1 else "B"
        assert rows[idx]["arm"].strip() == expected_arm
    assert arm_counts == {"A": 128, "B": 128}

    header, _r_value, s_value = oracle.decode_signature()
    assert header == 39
    s_bytes = list(s_value.to_bytes(9, "big"))
    assert sorted(s_bytes) == SEL9
    assert all(rows[i]["arm"].strip() == "A" for i in SEL9)

    with open(os.path.join(ROOT, "data", "puzzle.json"),
              encoding="utf-8") as handle:
        puzzle = json.load(handle)
    assert puzzle["image"]["width"] == 2048
    assert puzzle["image"]["height"] == 2048
    assert abs(math.degrees(GOLDEN_RAD) - GOLDEN_DEG) < 0.000001

    sheet_ids = [entry[0] for entry in SHEET]
    assert len(sheet_ids) == 16
    assert len(set(sheet_ids)) == 16
    assert sorted(i for i in sheet_ids if i in SUSPECT_A) == SUSPECT_A
    assert sorted(i for i in sheet_ids if i in SUSPECT_B) == SUSPECT_B
    assert sorted(set(SUSPECT_A + SUSPECT_B) & set(SEL9)) == []
    assert sorted(set(NON_RGI) - set(SUSPECT_A + SUSPECT_B)) == []
    assert sorted(i for i in sheet_ids if i in SEL9) == SEL9

    used_questions = []
    prompt_total = 0
    prev_r_mid = -1.0
    for entry in sorted(SHEET, key=lambda item: item[0]):
        idx, group, reason, qcodes = entry[0], entry[1], entry[2], entry[3]
        arm, confidence, tone = entry[4], entry[5], entry[6]
        cps_hex, name = entry[7], entry[8]
        row = rows[idx]
        assert row["arm"].strip() == arm
        assert row["confidence"].strip() == confidence
        assert row["skin_tone"].strip() == tone
        assert row["codepoints_hex"].strip() == cps_hex
        assert row["name"].strip() == name
        if group == "control_sel9":
            assert idx in SEL9
            assert confidence == "high"
        else:
            assert idx in SUSPECT_A + SUSPECT_B
            assert confidence in ("low", "medium")
        if idx in NON_RGI:
            assert cps_hex.endswith("200D 1F430")
            assert "non_rgi_tail" in reason
        for code in qcodes:
            assert code in QUESTIONS
            used_questions.append(code)
        prompt_total += len(qcodes)

        n = idx - 1
        angle_rel = (SIGN * n * GOLDEN_DEG) % 360.0
        r_fracs = [math.sqrt((n + off) / (255.0 + off))
                   for off in OFF_GRID]
        r_lo = min(r_fracs)
        r_hi = max(r_fracs)
        assert 0.0 < r_lo <= r_hi < 1.0
        r_mid = r_fracs[1]
        assert r_mid > prev_r_mid
        prev_r_mid = r_mid
        neighbours = [idx - 2, idx - 1, idx + 1, idx + 2]
        assert all(1 <= nb <= 256 for nb in neighbours)
        print("SHEETROW row=%d id=ROW-%03d group=%s n=%d arm=%s "
              "angle_rel_deg=%.3f r_frac_lo=%.4f r_frac_hi=%.4f "
              "band=%s neighbours=%s prompts=%d non_rgi=%d" % (
                  idx, idx, group, n, arm, angle_rel, r_lo, r_hi,
                  band_of(n),
                  ",".join(str(nb) for nb in neighbours),
                  len(qcodes), 1 if idx in NON_RGI else 0))

    assert prompt_total == 40
    assert sorted(set(used_questions)) == sorted(QUESTIONS)

    sheet_path = os.path.join(HERE, "ADJUDICATION.md")
    with open(sheet_path, encoding="utf-8") as handle:
        sheet_text = handle.read()
    for idx in sheet_ids:
        assert ("ROW-%03d" % idx) in sheet_text
    for code in QUESTIONS:
        assert code in sheet_text
    for verdict in VERDICTS:
        assert verdict in sheet_text
    assert "theta0" in sheet_text
    assert "CANNOT_LOCATE" in sheet_text
    assert "![" not in sheet_text
    assert "<img" not in sheet_text

    dir_files = sorted(os.listdir(HERE))
    for fname in dir_files:
        assert fname.endswith(".py") or fname.endswith(".md"), fname

    print("SHEET rows=%d suspect_A=%d suspect_B=%d non_rgi=%d "
          "controls_sel9=%d prompts=%d question_codes=%d" % (
              len(SHEET), len(SUSPECT_A), len(SUSPECT_B),
              len(NON_RGI), len(SEL9), prompt_total,
              len(QUESTIONS)))
    print("GEOMETRY image=2048x2048 sign=%d golden_deg=%.6f "
          "off_grid=%s fitted_params_committed=0 "
          "crop_half_px=%d context_half_px=%d enlarge=%d" % (
              SIGN, GOLDEN_DEG,
              ",".join(str(off) for off in OFF_GRID),
              CROP_HALF_PX, CONTEXT_HALF_PX, ENLARGE))
    print("FILES dir_files=%s images_committed=0" % (
        ",".join(dir_files),))
    print("SUMMARY seat=113 attempts=%d generated=0 unique=0 "
          "hits=0 elapsed=%.2fs" % (prompt_total,
                                     time.time() - T0))
    return 0


if __name__ == "__main__":
    sys.exit(main())
