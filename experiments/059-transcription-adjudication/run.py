#!/usr/bin/env python3
"""Seat 059: full-256 transcription adjudication census (CI only).

Internal-consistency adjudication of the seat-002 transcription, both
arms: RGI sequence patterns, name vs codepoints (tone/gender/facing/
hair words vs modifiers), glyph notation vs codepoints (notation is
reconstructed to a codepoint sequence by the seat-002 rules and
compared), confidence/notes agreement, duplicate/equivalence
anomalies, and arm alternation. Suspect rows are scored per row; no
pixel work is done and no glyph identity is claimed from pixels
(seat 024 shape re-ID was invalid; seats 016/029 tone-vs-grey is
chance-level; seat 016 sqrt-spiral geometry is not re-used here).

Repair variants (tone/gender/VS16 flips) for suspect rows plus the
sel9 control rows are re-run through bounded exact forms: sel9
low-byte body (H reproduction measured per variant; baseline H must
hold exactly), arm low-byte windows and full low-byte windows.
Every unique scalar is checked as d (target pubkey) and as k
(z-free x mod n vs r). A hit prints HIT plus family only, never
the scalar. Stdlib only, deterministic, exit 0 unless an anchor
(proven fact) or a construction bound fails.
"""
import csv
import os
import re
import sys
import time
import unicodedata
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
GENDER = (0x2640, 0x2642)          # female, male sign
FACING = 0x27A1
# Components whose standard RGI sequence carries VS16 (seat 002/042).
FE0F_EXPECTED = {0x2695, 0x2696, 0x2708, 0x2764, 0x2639, 0x2620,
                 0x26A0, 0x1F441}
# Bases that are text-presentation without tone/VS16 in RGI form;
# flagged only when neither a tone modifier nor VS16 follows.
VS16_BASE_WATCH = FE0F_EXPECTED | {0x270D, 0x1F3CB, 0x26F9, 0x1F3CC}
HAIR = {0x1F9B0: "red hair", 0x1F9B1: "curly hair",
        0x1F9B2: "bald", 0x1F9B3: "white hair"}
# Bases with inherent gender in the name (no gender sign expected).
GENDERED_BASE = {0x1F468: "man", 0x1F469: "woman", 0x1F475: "woman",
                 0x1F478: "woman", 0x1F934: "man", 0x1F483: "woman",
                 0x1F930: "woman", 0x1F385: "man", 0x1FAC3: "man",
                 0x1F466: "man"}
PERSON_BASES = {0x1F468, 0x1F469, 0x1F9D1}
KNOWN_NOTES = {"default-tone-0", "fe0f-standard",
               "pair-sequence-reconstructed-unverified",
               "name-inferred-source-name-equals-notation",
               "sequence-unverified-possible-emoji17",
               "codepoint-unverified-possible-emoji17"}
STRUCTURAL = {
    "arm_parity_mismatch", "glyph_reconstruction_mismatch",
    "glyph_components_not_subsequence", "tone_count_mismatch",
    "tone_value_mismatch", "tone_position", "zwj_position",
    "gender_sequence", "facing_sequence", "vs16_position",
    "vs16_unexpected", "name_tone_mismatch", "name_gender_mismatch",
    "name_facing_mismatch", "name_hair_mismatch",
    "notation_digit_mismatch", "notation_gender_mismatch",
    "notation_facing_mismatch", "exact_duplicate",
    "invalid_codepoint", "pair_marker_mismatch",
}
WATCH = {
    "missing_expected_vs16", "bmp_standalone_vs16_ambiguity",
    "codepoint_unknown_to_unicodedata", "notes_disagreement",
    "unknown_note_token", "name_gender_without_marker",
    "default_tone_population_watch", "name_equals_notation",
}


def load_rows():
    path = os.path.join(ROOT, "experiments",
                        "002-emoji-transcription", "transcription.csv")
    rows = []
    with open(path, newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        fields = reader.fieldnames
        for rec in reader:
            cps = [int(tok, 16)
                   for tok in rec["codepoints_hex"].split()]
            tone_field = rec["skin_tone"].strip()
            if tone_field == "none":
                tone_list = []
            elif tone_field == "default":
                tone_list = [0]
            else:
                tone_list = [TONES[t.strip()]
                             for t in tone_field.split("+")]
            notes = [t for t in rec["notes"].strip().split(";") if t]
            rows.append({
                "index": int(rec["index"]), "arm": rec["arm"].strip(),
                "glyph": rec["glyph"].strip(), "cps": cps,
                "name": rec["name"].strip(),
                "tone_field": tone_field, "tone_list": tone_list,
                "confidence": rec["confidence"].strip(),
                "notes": notes})
    rows.sort(key=lambda r: r["index"])
    return rows, fields


def parse_glyph(glyph):
    """Split seat-002 notation into per-segment features.

    Returns list of dicts: components (u-tokens except facing),
    digit (tone digit or None), gender letter, facing bool, marker.
    """
    segments = []
    for seg in glyph.split("+"):
        comps = []
        digit = None
        gender = None
        facing = False
        marker = None
        for m in re.finditer(r"u([0-9A-Fa-f]+)|\.([0-5])|\.([WMLR])",
                             seg):
            if m.group(1) is not None:
                cp = int(m.group(1), 16)
                if cp == FACING:
                    facing = True
                else:
                    comps.append(cp)
            elif m.group(2) is not None:
                digit = int(m.group(2))
            else:
                letter = m.group(3)
                if letter in ("W", "M"):
                    gender = letter
                else:
                    marker = letter
        segments.append({"comps": comps, "digit": digit,
                         "gender": gender, "facing": facing,
                         "marker": marker})
    return segments


def reconstruct(segments):
    """Seat-002 rules: notation segments -> codepoint sequence."""
    out = []
    for si, seg in enumerate(segments):
        if si > 0:
            out.append(ZWJ)
        comps = seg["comps"]
        if not comps:
            continue
        out.append(comps[0])
        if seg["digit"] is not None and seg["digit"] >= 1:
            out.append(TONE_CPS[seg["digit"] - 1])
        elif comps[0] in FE0F_EXPECTED:
            out.append(VS16)
        for comp in comps[1:]:
            out.append(ZWJ)
            out.append(comp)
            if comp in FE0F_EXPECTED:
                out.append(VS16)
        if seg["gender"] is not None:
            out.append(ZWJ)
            out.append(GENDER[0] if seg["gender"] == "W"
                       else GENDER[1])
            out.append(VS16)
        if seg["facing"]:
            out.append(ZWJ)
            out.append(FACING)
            out.append(VS16)
    return out


def stripped_key(cps, unify_person):
    out = []
    for i, cp in enumerate(cps):
        if cp in TONE_CPS or cp == VS16 or cp in GENDER \
                or cp == FACING:
            continue
        if cp == ZWJ and i + 1 < len(cps) and \
                (cps[i + 1] in GENDER or cps[i + 1] == FACING):
            continue
        if unify_person and cp in (0x1F468, 0x1F469):
            cp = 0x1F9D1
        out.append(cp)
    while out and out[-1] == ZWJ:
        out.pop()
    return tuple(out)


def low_bytes(cps):
    return bytes(cp & 255 for cp in cps)


def name_tones(name):
    return [TONES[m.group(1)] for m in re.finditer(
        r"(medium-light|medium-dark|medium|light|dark) skin tone",
        name)]


def row_flags(row):
    """All internal-consistency flags for one row (no pixel claim)."""
    cps = row["cps"]
    flags = []
    # arm alternation: odd index = A, even = B (seat 002 draw order)
    want_arm = "A" if row["index"] % 2 == 1 else "B"
    if row["arm"] != want_arm:
        flags.append("arm_parity_mismatch")
    # codepoint sanity
    for cp in cps:
        if cp <= 0 or cp > 0x10FFFF or 0xD800 <= cp <= 0xDFFF:
            flags.append("invalid_codepoint")
            break
    # glyph notation vs codepoints
    segments = parse_glyph(row["glyph"])
    recon = reconstruct(segments)
    if recon != cps:
        if [c for c in recon if c != VS16] == \
                [c for c in cps if c != VS16]:
            flags.append("glyph_reconstruction_vs16_only_diff")
        else:
            flags.append("glyph_reconstruction_mismatch")
    notation_comps = []
    for seg in segments:
        notation_comps.extend(seg["comps"])
    pos = 0
    for cp in cps:
        if pos < len(notation_comps) and cp == notation_comps[pos]:
            pos += 1
    if pos != len(notation_comps):
        flags.append("glyph_components_not_subsequence")
    digits = [s["digit"] for s in segments if s["digit"] is not None]
    if digits != row["tone_list"]:
        flags.append("notation_digit_mismatch")
    notation_gender = [s["gender"] for s in segments
                       if s["gender"] is not None]
    cp_gender = ["W" if cp == GENDER[0] else "M"
                 for cp in cps if cp in GENDER]
    if notation_gender != cp_gender:
        flags.append("notation_gender_mismatch")
    if any(s["facing"] for s in segments) != (FACING in cps):
        flags.append("notation_facing_mismatch")
    if len(segments) > 1:
        markers = [s["marker"] for s in segments]
        if markers != ["L", "R"]:
            flags.append("pair_marker_mismatch")
    elif segments and segments[0]["marker"] is not None:
        flags.append("pair_marker_mismatch")
    # RGI sequence patterns
    tone_cps = [cp for cp in cps if cp in TONE_CPS]
    expected_tones = [t for t in row["tone_list"] if t > 0]
    if len(tone_cps) != len(expected_tones):
        flags.append("tone_count_mismatch")
    elif [TONE_CPS.index(cp) + 1 for cp in tone_cps] != expected_tones:
        flags.append("tone_value_mismatch")
    for i, cp in enumerate(cps):
        prev = cps[i - 1] if i > 0 else None
        nxt = cps[i + 1] if i + 1 < len(cps) else None
        if cp in TONE_CPS and (prev is None or prev in TONE_CPS
                               or prev in (ZWJ, VS16)
                               or prev in GENDER):
            flags.append("tone_position")
        if cp == ZWJ and (prev is None or nxt is None
                          or prev == ZWJ or nxt == ZWJ):
            flags.append("zwj_position")
        if cp in GENDER and (prev != ZWJ or nxt != VS16):
            flags.append("gender_sequence")
        if cp == FACING and (prev != ZWJ or nxt != VS16):
            flags.append("facing_sequence")
        if cp == VS16:
            if prev is None or prev == ZWJ or prev in TONE_CPS:
                flags.append("vs16_position")
            elif prev not in FE0F_EXPECTED and prev not in GENDER \
                    and prev != FACING:
                flags.append("vs16_unexpected")
        if cp in FE0F_EXPECTED and nxt != VS16:
            flags.append("missing_expected_vs16")
    if cps and cps[0] in VS16_BASE_WATCH:
        second = cps[1] if len(cps) > 1 else None
        if second != VS16 and second not in TONE_CPS:
            flags.append("missing_expected_vs16")
    if len(cps) == 1 and cps[0] < 0x1F000 and cps[0] not in TONE_CPS:
        flags.append("bmp_standalone_vs16_ambiguity")
    for cp in cps:
        if cp in (ZWJ, VS16) or cp in TONE_CPS or cp in GENDER:
            continue
        if unicodedata.name(chr(cp), None) is None:
            flags.append("codepoint_unknown_to_unicodedata")
            break
    # name vs codepoints: tone words
    if name_tones(row["name"]) != expected_tones:
        flags.append("name_tone_mismatch")
    if row["tone_field"] in ("default", "none") and \
            "skin tone" in row["name"]:
        flags.append("name_tone_mismatch")
    # name vs codepoints: gender words vs sign / gendered base
    has_woman = re.search(r"\b(woman|women)\b", row["name"]) is not None
    has_man = re.search(r"\b(man|men)\b", row["name"]) is not None
    has_person = re.search(r"\b(person|people)\b",
                           row["name"]) is not None
    if GENDER[0] in cps and has_man and not has_woman:
        flags.append("name_gender_mismatch")
    if GENDER[1] in cps and has_woman and not has_man:
        flags.append("name_gender_mismatch")
    if (GENDER[0] in cps or GENDER[1] in cps) and has_person \
            and not has_woman and not has_man:
        flags.append("name_gender_mismatch")
    base_gender = GENDERED_BASE.get(cps[0]) if cps else None
    if base_gender == "man" and has_woman:
        flags.append("name_gender_mismatch")
    if base_gender == "woman" and has_man and not has_woman:
        flags.append("name_gender_mismatch")
    if (has_woman or has_man) and not cp_gender \
            and base_gender is None and len(segments) == 1:
        flags.append("name_gender_without_marker")
    if row["name"] == row["glyph"]:
        flags.append("name_equals_notation")
    # name vs codepoints: facing and hair
    if ("facing right" in row["name"]) != (FACING in cps):
        flags.append("name_facing_mismatch")
    for cp, phrase in HAIR.items():
        if (cp in cps) != (phrase in row["name"]):
            # blond hair is carried by base 1F471, not a hair cp
            flags.append("name_hair_mismatch")
            break
    # confidence / notes agreement
    notes = set(row["notes"])
    if notes - KNOWN_NOTES:
        flags.append("unknown_note_token")
    disagree = False
    if ("default-tone-0" in notes) != (row["tone_field"] == "default"):
        # 129 carries it with an extra name-inferred token; the
        # biconditional is on presence, so that still agrees
        disagree = True
    if "fe0f-standard" in notes and VS16 not in cps:
        disagree = True
    if "pair-sequence-reconstructed-unverified" in notes and \
            len(segments) < 2:
        disagree = True
    if row["confidence"] == "low" and len(segments) < 2:
        disagree = True
    if disagree:
        flags.append("notes_disagreement")
    # population-level watch: default may be a misread medium
    # (seat 002 medium deficit); not row-level evidence
    if row["tone_field"] == "default":
        flags.append("default_tone_population_watch")
    return sorted(set(flags))


def score_row(row):
    score = 0
    reasons = []
    if row["confidence"] == "low":
        score += 3
        reasons.append("confidence_low")
    elif row["confidence"] == "medium":
        score += 2
        reasons.append("confidence_medium")
    elif row["confidence"] != "high":
        score += 2
        reasons.append("confidence_unknown_value")
    watch_flags = []
    for flag in row["flags"]:
        if flag in STRUCTURAL:
            score += 3
            reasons.append(flag)
        else:
            watch_flags.append(flag)
            reasons.append(flag)
    # Watch flags are capped at +1 total: several watches often
    # describe one underlying ambiguity (e.g. row 141 VS16), and
    # watch evidence alone never makes a row a suspect.
    if watch_flags:
        score += 1
    return score, reasons


def variants(row):
    """Bounded tone/gender/VS16 repair flips for one row."""
    cps = row["cps"]
    out = []
    seen = set()

    def add(label, new_cps):
        key = tuple(new_cps)
        if new_cps and key != tuple(cps) and key not in seen:
            seen.add(key)
            out.append((label, list(new_cps)))

    tone_pos = [i for i, cp in enumerate(cps) if cp in TONE_CPS]
    for i in tone_pos:
        for tcp in TONE_CPS:
            if tcp != cps[i]:
                add("tone_flip", cps[:i] + [tcp] + cps[i + 1:])
        add("tone_remove_default", cps[:i] + cps[i + 1:])
    if not tone_pos and row["tone_field"] == "default":
        for tcp in TONE_CPS:
            add("tone_insert", cps[:1] + [tcp] + cps[1:])
    for i, cp in enumerate(cps):
        if cp in GENDER:
            other = GENDER[1] if cp == GENDER[0] else GENDER[0]
            add("gender_flip", cps[:i] + [other] + cps[i + 1:])
            start = i - 1 if i > 0 and cps[i - 1] == ZWJ else i
            end = i + 2 if i + 1 < len(cps) and \
                cps[i + 1] == VS16 else i + 1
            add("gender_remove", cps[:start] + cps[end:])
    if cps and cps[0] in PERSON_BASES and not cp_has_gender(cps):
        for base in sorted(PERSON_BASES):
            if base != cps[0]:
                add("gender_base_flip", [base] + cps[1:])
    if VS16 in cps:
        for i, cp in enumerate(cps):
            if cp == VS16:
                add("vs16_remove", cps[:i] + cps[i + 1:])
        add("vs16_remove_all", [cp for cp in cps if cp != VS16])
    else:
        add("vs16_add_base", cps[:1] + [VS16] + cps[1:])
    return out


def cp_has_gender(cps):
    return any(cp in GENDER for cp in cps)


def fmt_counter(counter):
    return ",".join("%s:%d" % (k, counter[k])
                    for k in sorted(counter)) or "-"


def main():
    rows, fields = load_rows()
    assert fields == ["index", "arm", "glyph", "codepoints_hex",
                      "name", "skin_tone", "confidence", "notes"], \
        "csv header"
    assert len(rows) == 256, "row count"
    assert [r["index"] for r in rows] == list(range(1, 257)), "indices"
    by_index = dict((r["index"], r) for r in rows)
    arm_rows = {"A": [r for r in rows if r["arm"] == "A"],
                "B": [r for r in rows if r["arm"] == "B"]}
    assert len(arm_rows["A"]) == 128 and len(arm_rows["B"]) == 128, \
        "arm counts"
    header, r_val, s_val = oracle.decode_signature()
    s_bytes = [b for b in s_val.to_bytes(32, "big") if b != 0]
    assert header == 39, "signature header"
    assert sorted(s_bytes) == SEL9, "sel9 from s bytes"
    assert all(by_index[i]["arm"] == "A" for i in SEL9), "sel9 arm A"
    baseline_body = b"".join(low_bytes(by_index[i]["cps"])
                             for i in SEL9)
    assert len(baseline_body) == 32, "sel9 body length"
    x_h = int.from_bytes(baseline_body, "big")
    y2 = (pow(x_h, 3, oracle.P) + 7) % oracle.P
    y_h = pow(y2, (oracle.P + 1) // 4, oracle.P)
    assert y_h * y_h % oracle.P == y2, "baseline H on curve"
    assert oracle.mul_jac(1) == oracle.G, "mul_jac control"
    print("ANCHOR rows=256 arm_a=128 arm_b=128 sel9=%s "
          "baseline_h_len=32 baseline_h_on_curve=1 "
          "unicodedata=%s" % (",".join(str(i) for i in SEL9),
                              unicodedata.unidata_version))

    # ---- arm alternation census
    adjacent_same = sum(1 for a, b in zip(rows, rows[1:])
                        if a["arm"] == b["arm"])
    parity_bad = [r["index"] for r in rows
                  if r["arm"] != ("A" if r["index"] % 2 else "B")]
    print("CENSUS arm_alternation adjacent_same_arm=%d "
          "parity_mismatch=%d indices=%s" % (
              adjacent_same, len(parity_bad),
              ",".join(str(i) for i in parity_bad) or "-"))
    for arm in ("A", "B"):
        sub = arm_rows[arm]
        print("CENSUS arm=%s confidence=%s tone=%s notes=%s "
              "cp_len=%s" % (
                  arm,
                  fmt_counter(Counter(r["confidence"] for r in sub)),
                  fmt_counter(Counter(r["tone_field"] for r in sub)),
                  fmt_counter(Counter(t for r in sub
                                      for t in r["notes"])),
                  fmt_counter(Counter(str(len(r["cps"]))
                                      for r in sub))))

    # ---- per-row flags, then duplicate/equivalence census
    for row in rows:
        row["flags"] = row_flags(row)
    exact_groups = defaultdict(list)
    glyph_groups = defaultdict(list)
    name_groups = defaultdict(list)
    strip_groups = defaultdict(list)
    unify_groups = defaultdict(list)
    first_groups = defaultdict(list)
    lowbyte_groups = defaultdict(list)
    for row in rows:
        exact_groups[tuple(row["cps"])].append(row["index"])
        glyph_groups[row["glyph"]].append(row["index"])
        name_groups[row["name"]].append(row["index"])
        strip_groups[stripped_key(row["cps"], False)].append(
            row["index"])
        unify_groups[stripped_key(row["cps"], True)].append(
            row["index"])
        first_groups[row["cps"][0]].append(row["index"])
        lowbyte_groups[low_bytes(row["cps"])].append(row["index"])
    for row in rows:
        if len(exact_groups[tuple(row["cps"])]) > 1:
            row["flags"] = sorted(set(row["flags"]
                                      + ["exact_duplicate"]))
        row["strip_mates"] = [i for i in strip_groups[
            stripped_key(row["cps"], False)] if i != row["index"]]
        row["unify_mates"] = [i for i in unify_groups[
            stripped_key(row["cps"], True)] if i != row["index"]]

    def group_stats(groups):
        dup = [v for v in groups.values() if len(v) > 1]
        cross = 0
        within = 0
        for v in dup:
            arms = set(by_index[i]["arm"] for i in v)
            if len(arms) > 1:
                cross += 1
            else:
                within += 1
        return len(groups), len(dup), cross, within, \
            sum(len(v) for v in dup)

    for label, groups in (("exact_cps", exact_groups),
                          ("exact_glyph", glyph_groups),
                          ("exact_name", name_groups),
                          ("stripped_tone_vs_gender_facing",
                           strip_groups),
                          ("person_unified_stripped", unify_groups),
                          ("first_codepoint", first_groups),
                          ("low_byte_tuple", lowbyte_groups)):
        uniq, dup, cross, within, dup_rows = group_stats(groups)
        print("CENSUS duplicate_view=%s unique=%d dup_groups=%d "
              "cross_arm_groups=%d within_arm_groups=%d "
              "rows_in_dup_groups=%d" % (label, uniq, dup, cross,
                                         within, dup_rows))
    for arm in ("A", "B"):
        sub = arm_rows[arm]
        print("CENSUS arm=%s stripped_collision_rows=%d "
              "unify_collision_rows=%d max_strip_mates=%d" % (
                  arm,
                  sum(1 for r in sub if r["strip_mates"]),
                  sum(1 for r in sub if r["unify_mates"]),
                  max([len(r["strip_mates"]) for r in sub] + [0])))

    # ---- disagreement census by flag type and arm
    flag_by_arm = {"A": Counter(), "B": Counter()}
    for row in rows:
        for flag in row["flags"]:
            flag_by_arm[row["arm"]][flag] += 1
    all_flags = sorted(set(flag_by_arm["A"]) | set(flag_by_arm["B"]))
    for flag in all_flags:
        print("DISAGREE type=%s arm_a=%d arm_b=%d total=%d" % (
            flag, flag_by_arm["A"].get(flag, 0),
            flag_by_arm["B"].get(flag, 0),
            flag_by_arm["A"].get(flag, 0)
            + flag_by_arm["B"].get(flag, 0)))
    print("DISAGREE types_present=%d clean_rows_a=%d clean_rows_b=%d"
          % (len(all_flags),
             sum(1 for r in arm_rows["A"] if not r["flags"]),
             sum(1 for r in arm_rows["B"] if not r["flags"])))

    # ---- suspect scoring, both arms
    for row in rows:
        row["score"], row["reasons"] = score_row(row)
    for arm in ("A", "B"):
        sub = arm_rows[arm]
        print("SCORE arm=%s suspect_ge2=%d watch_eq1=%d clean0=%d "
              "distribution=%s" % (
                  arm,
                  sum(1 for r in sub if r["score"] >= 2),
                  sum(1 for r in sub if r["score"] == 1),
                  sum(1 for r in sub if r["score"] == 0),
                  fmt_counter(Counter(str(r["score"]) for r in sub))))
    print("SCORE sel9=%s" % ",".join(
        "%d:%d" % (i, by_index[i]["score"]) for i in SEL9))
    ranked = sorted(rows, key=lambda r: (-r["score"], r["index"]))
    for row in ranked:
        if row["score"] >= 2:
            print("SUSPECTROW index=%d arm=%s score=%d conf=%s "
                  "tone=%s name=%s glyph=%s cps=%s reasons=%s "
                  "strip_mates=%s" % (
                      row["index"], row["arm"], row["score"],
                      row["confidence"], row["tone_field"],
                      row["name"], row["glyph"],
                      " ".join("%X" % cp for cp in row["cps"]),
                      ";".join(row["reasons"]) or "-",
                      ",".join(str(i) for i in row["strip_mates"])
                      or "-"))

    # ---- repair variants + bounded exact forms
    repair_indices = sorted(set(
        [r["index"] for r in rows if r["score"] >= 2] + SEL9))
    print("REPAIR rows=%d indices=%s" % (
        len(repair_indices),
        ",".join(str(i) for i in repair_indices)))
    streams = {}
    offsets = {}
    for label, sub in (("full", rows), ("armA", arm_rows["A"]),
                       ("armB", arm_rows["B"])):
        streams[label] = b"".join(low_bytes(r["cps"]) for r in sub)
        running = 0
        for r in sub:
            offsets[(label, r["index"])] = running
            running += len(r["cps"])
    s_order = sorted(SEL9, key=lambda i: s_bytes.index(i))
    candidates = set()
    fam_generated = Counter()
    fam_hits = Counter()
    generated = 0
    hits = 0
    r_matches = 0
    variant_total = 0
    h_exact = 0
    h_on_curve = 0
    h_wrong_len = 0
    h_checked = 0

    def add_scalar(family, raw):
        nonlocal generated
        generated += 1
        fam_generated[family] += 1
        if len(raw) != 32:
            return
        for blob in (raw, raw[::-1]):
            val = int.from_bytes(blob, "big")
            if 1 <= val < oracle.N:
                candidates.add((family, val))

    def assemblies(mod_index, mod_cps):
        # sel9 forms; H reproduction measured, baseline asserted
        nonlocal h_exact, h_on_curve, h_wrong_len, h_checked
        body_parts = []
        for i in SEL9:
            cps = mod_cps if i == mod_index else by_index[i]["cps"]
            body_parts.append(low_bytes(cps))
        body = b"".join(body_parts)
        h_checked += 1
        if len(body) != 32:
            h_wrong_len += 1
        else:
            if body == baseline_body:
                h_exact += 1
            xx = int.from_bytes(body, "big")
            yy2 = (pow(xx, 3, oracle.P) + 7) % oracle.P
            yy = pow(yy2, (oracle.P + 1) // 4, oracle.P)
            if yy * yy % oracle.P == yy2:
                h_on_curve += 1
        add_scalar("sel9_lowbyte_draw", body)
        s_body = b"".join(
            low_bytes(mod_cps if i == mod_index
                      else by_index[i]["cps"]) for i in s_order)
        add_scalar("sel9_lowbyte_s_order", s_body)
        # arm + full low-byte windows (bounded)
        if mod_index is None:
            targets = [("armA", None), ("armB", None),
                       ("full", None)]
        else:
            arm_label = "arm" + by_index[mod_index]["arm"]
            targets = [(arm_label, mod_index), ("full", mod_index)]
        for label, idx in targets:
            stream = streams[label]
            if idx is not None:
                start = offsets[(label, idx)]
                old_len = len(by_index[idx]["cps"])
                stream = (stream[:start] + low_bytes(mod_cps)
                          + stream[start + old_len:])
                row_start = start
                row_end = start + len(mod_cps)
            add_scalar(label + "_window_first32", stream[:32])
            add_scalar(label + "_window_last32", stream[-32:])
            if idx is not None:
                if row_start + 32 <= len(stream):
                    add_scalar(label + "_window_at_row",
                               stream[row_start:row_start + 32])
                if row_end >= 32:
                    add_scalar(label + "_window_ending_row",
                               stream[row_end - 32:row_end])

    assemblies(None, None)
    for idx in repair_indices:
        row = by_index[idx]
        for _label, new_cps in variants(row):
            variant_total += 1
            assemblies(idx, new_cps)
    assert variant_total <= 600, "variant bound"
    assert generated <= 12000, "generated bound"
    print("REPAIR variants=%d h_checked=%d h_exact=%d "
          "h_on_curve=%d h_wrong_len=%d" % (
              variant_total, h_checked, h_exact, h_on_curve,
              h_wrong_len))
    target_x = int.from_bytes(oracle.TARGET_PUBKEY[1:], "big")
    target_parity = oracle.TARGET_PUBKEY[0] & 1
    seen_scalars = set()
    for family, val in sorted(candidates):
        if val in seen_scalars:
            continue
        seen_scalars.add(val)
        point = oracle.mul_jac(val)
        if point is None:
            continue
        if point[0] % oracle.N == r_val:
            r_matches += 1
            fam_hits[family] += 1
            print("HIT family=%s" % family)
        if point[0] == target_x and (point[1] & 1) == target_parity:
            hits += 1
            fam_hits[family] += 1
            print("HIT family=%s" % family)
    for family in sorted(fam_generated):
        print("FAMILY name=%s generated=%d hits=%d" % (
            family, fam_generated[family], fam_hits.get(family, 0)))
    print("SUMMARY generated=%d unique=%d hits=%d r_matches=%d "
          "variants=%d elapsed=%.1fs" % (
              generated, len(seen_scalars), hits, r_matches,
              variant_total, time.time() - T0))
    print("VERDICT internal_census_only_no_glyph_id_claim "
          "suspects_a=%d suspects_b=%d" % (
              sum(1 for r in arm_rows["A"] if r["score"] >= 2),
              sum(1 for r in arm_rows["B"] if r["score"] >= 2)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
