#!/usr/bin/env python3
"""Seat 131 transcription truth execution (Batch 14, seat 1).

Mission (seat 130 ranking #1): execute transcription truth, best
effort, honestly. Two routes were named: run the seat-113 human
adjudication sheet to verdicts, or derive rendered templates per
the seat-106 contract and rerun the seat-081 gate unchanged.

Neither route can be completed inside this seat's constraints,
and this file says so in machine-checked form instead of faking
either one:

  * Template derivation needs downloading, decoding and
    downsampling 240-1024 rendered glyphs from a pinned licensed
    set (Twemoji v17.0.3 CC BY 4.0 graphics, or Noto Emoji 2.057
    OFL/Apache split, per seat 106). This seat may not execute
    derivation code locally (CI-only law), CI is checkout plus
    pure-stdlib Python with no fetch step, and no rendered set
    exists in the repo. Bitmaps authored by hand would be
    fabrication. So the template gate is executed as a coverage /
    schema / provenance certificate over the data that actually
    exists (seat 081 templates.json, plus an optional templates
    file dropped beside this run.py by a future integrator), and
    it is expected to FAIL: GATE invalid, glyph_claims=0.
  * Human adjudication needs the owner's eyes. This seat executes
    the machine half: it parses the seat-113 sheet, counts sheet
    rows and filled verdicts, and reports the human gate as
    pending while any verdict cell is empty. It invents no
    verdict.

What CAN be executed in CI stdlib, and is, with pre-registered
gates (a gate failure is a printed finding, never a crash; only
proven anchors assert):

  T  template-data gate: schema, distinct coverage against the
     seat-081 G0 window 240-1024, own-template coverage of the
     13 template anchors and of sel9, provenance/licence tokens.
     Even if coverage were satisfied, glyph_claims stays 0 here:
     the matcher gates G1-G5 belong to seat 081 unchanged.
  C  internal consistency of the seat-002 transcription, every
     cross-encoding the CSV itself carries: glyph notation vs
     codepoint sequence (base tokens, tone digits, gender
     markers, pair markers), skin_tone column vs tone codepoints,
     sequence grammar (ZWJ/FE0F/tone/gender/facing placement),
     confidence/notes vs the suspect set, duplicate census
     (exact, glyph, tier, tone-stripped).
  D  seat-114 diff execution: the 10 same-author diff rows are
     re-classified mechanically (tone / FE0F / pair-tail / base)
     and checked against their declared kinds; tier identity,
     singleton and combined H keep/break are recomputed.
  S  suspect rows: the 7 seat-059 suspects cross-tabulated
     against confidence, notes, diffs, non-RGI status and the
     seat-113 sheet; adjudication verdicts counted, not filled.
  H  H anchors: sel9 low bytes, on-curve roundtrip, H distinct
     from target/R/G, sel9 confidence/suspect/diff status.

No oracle candidates are generated (generated=0, unique=0,
hits=0 by construction): seats 114/123 already re-ran the core
forms a diff can change, and a repair family without a passed
template or human gate would be a re-grind. Oracle use is
controls only. A hit, if one were ever printed by a future
variant of this seat, prints HIT + family + role only -- never
a scalar, never a WIF. Deterministic, pure stdlib, exit 0 on a
clean negative. No local execution was performed (CI-only law);
counts are exact by construction, proven repo facts, or printed
by CI and not guessed here.
"""
import csv
import json
import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
sys.path.insert(0, os.path.join(ROOT, "tools"))
import oracle  # noqa: E402

P, N = oracle.P, oracle.N
HEADER, R_REAL, S_REAL = oracle.decode_signature()
S_BYTES = list(S_REAL.to_bytes(9, "big"))
SEL9 = [11, 41, 43, 91, 137, 161, 171, 177, 217]
H_BODY = bytes.fromhex(
    "1dffd7ff0d400f0afcc3fdcefc0d400"
    "f0da10f3a390f77ff0d400f68fe0d080f")
SUSPECTS = (9, 30, 52, 129, 196, 232, 244)
NON_RGI = (9, 52, 244)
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
TEMPLATE_ANCHORS = [pos for pos, _arm, _g in SOURCE_ANCHORS
                    if pos not in NON_RGI]
MIN_TEMPLATES = 240
MAX_TEMPLATES = 1024
TONES = (0x1F3FB, 0x1F3FC, 0x1F3FD, 0x1F3FE, 0x1F3FF)
TONE_NAMES = ("light", "medium-light", "medium", "medium-dark",
              "dark")
STRIP_CPS = set(TONES) | {0x2640, 0x2642, 0x27A1, 0xFE0F}
PERSON_CPS = {0x1F468, 0x1F469, 0x1F9D1}
ZWJ = 0x200D
FE0F = 0xFE0F

# Seat-114 verified diff rows (same author, NOT independent):
# (position, side, declared kind, our cps, their cps).
# Source cited in seat 114 FINDINGS: SecretAdmirere upload at
# commit 21f3014a79e79b84914227913c7b0da065aff97c, file sha256
# d4b119061519b51f81c651b4b1fc20c6ba6762b92e45640e9da7c91a673f40c9.
# The "ours" side is asserted against the seat-002 CSV below;
# their side is seat 114's cited transcription.
DIFFS = [
    (9, "A", "tone+pair",
     (0x1F9D1, 0x1F3FC, 0x200D, 0x1F430, 0x200D, 0x1F9D1, 0x1F3FF,
      0x200D, 0x1F430),
     (0x1F9D1, 0x1F3FC, 0x200D, 0x1F430, 0x200D, 0x1F9D1, 0x1F3FE)),
    (30, "B", "fe0f",
     (0x26F9, 0x1F3FB, 0x200D, 0x2640, 0xFE0F),
     (0x26F9, 0x1F3FB, 0xFE0F, 0x200D, 0x2640, 0xFE0F)),
    (52, "B", "pair",
     (0x1F468, 0x1F3FF, 0x200D, 0x1F430, 0x200D, 0x1F468, 0x1F3FE,
      0x200D, 0x1F430),
     (0x1F468, 0x1F3FF, 0x200D, 0x1F430, 0x200D, 0x1F468, 0x1F3FE)),
    (78, "B", "fe0f",
     (0x26F9, 0x1F3FC),
     (0x26F9, 0x1F3FC, 0xFE0F)),
    (171, "A", "fe0f",
     (0x2639, 0xFE0F),
     (0x2639,)),
    (187, "A", "tone",
     (0x1F574, 0x1F3FF),
     (0x1F574, 0x1F3FE)),
    (243, "A", "fe0f",
     (0x1F441, 0xFE0F),
     (0x1F441,)),
    (244, "B", "pair",
     (0x1F469, 0x1F3FC, 0x200D, 0x1F430, 0x200D, 0x1F469, 0x1F3FD,
      0x200D, 0x1F430),
     (0x1F469, 0x1F3FC, 0x200D, 0x1F430, 0x200D, 0x1F469, 0x1F3FD)),
    (251, "A", "tone",
     (0x1F977, 0x1F3FC),
     (0x1F977,)),
    (255, "A", "tone",
     (0x1F468, 0x1F3FF, 0x200D, 0x1F527),
     (0x1F468, 0x1F3FE, 0x200D, 0x1F527)),
]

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
                "name": rec["name"].strip(),
                "skin": rec["skin_tone"].strip(),
                "conf": rec["confidence"].strip(),
                "notes": rec["notes"].strip(),
            })
    rows.sort(key=lambda r: r["pos"])
    return rows


ROWS = load_rows()
BY_POS = dict((r["pos"], r) for r in ROWS)


def tier_key(cps):
    # Seat 081 / seat 024 T2 tier, reproduced exactly.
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


def low_bytes(cps):
    return bytes(cp & 0xFF for cp in cps)


def sel9_body(table):
    out = b""
    for pos in SEL9:
        out += low_bytes(table[pos])
    return out


TOKEN_RE = re.compile(r"u([0-9A-Fa-f]{4,6})")
TONE_DIGIT_RE = re.compile(r"\.([0-5])(?=\.|\+|$)")
GENDER_RE = re.compile(r"\.([WM])(?=\.|\+|$)")
PAIR_RE = re.compile(r"\.([LR])(?=\.|\+|$)")


def parse_glyph(glyph):
    tokens = tuple(int(t, 16) for t in TOKEN_RE.findall(glyph))
    digits = tuple(int(d) for d in TONE_DIGIT_RE.findall(glyph))
    genders = tuple(GENDER_RE.findall(glyph))
    pairs = tuple(PAIR_RE.findall(glyph))
    return tokens, digits, genders, pairs


def classify_diff(ours, theirs):
    """Mechanical kind flags for one seat-114 diff row."""
    flags = []
    if ours.count(FE0F) != theirs.count(FE0F):
        flags.append("fe0f")
    our_tones = [cp for cp in ours if cp in TONES]
    their_tones = [cp for cp in theirs if cp in TONES]
    if our_tones != their_tones:
        flags.append("tone")
    tail = (ZWJ, 0x1F430)
    if (len(ours) >= 2 and ours[-2:] == tail
            and theirs == ours[:-2]):
        flags.append("pair")
    strip = set(TONES) | {FE0F, ZWJ}
    our_base = tuple(cp for cp in ours if cp not in strip)
    their_base = tuple(cp for cp in theirs if cp not in strip)
    # A pair-tail truncation removes a base 1F430 by construction;
    # that is the pair flag, not a base-identity change.
    if "pair" in flags:
        their_base = their_base + (0x1F430,)
    if our_base != their_base:
        flags.append("base")
    return flags


def synthetic_controls():
    # Machinery validation only; no glyph claim.
    tokens, digits, genders, pairs = parse_glyph(
        "u1F9CE.2.W.u27A1")
    assert tokens == (0x1F9CE, 0x27A1)
    assert digits == (2,) and genders == ("W",) and pairs == ()
    tokens, digits, genders, pairs = parse_glyph(
        "u1F9D1.u1F430.2.L+u1F9D1.u1F430.5.R")
    assert tokens == (0x1F9D1, 0x1F430, 0x1F9D1, 0x1F430)
    assert digits == (2, 5) and pairs == ("L", "R")
    assert parse_glyph("u2639") == ((0x2639,), (), (), ())
    assert parse_glyph("u1F3CB.0.M")[1] == (0,)
    assert classify_diff((0x2639, FE0F), (0x2639,)) == ["fe0f"]
    assert classify_diff((0x1F574, 0x1F3FF),
                         (0x1F574, 0x1F3FE)) == ["tone"]
    assert classify_diff((0x1F468, ZWJ, 0x1F430),
                         (0x1F468,)) == ["pair"]
    assert classify_diff((0x1F600,), (0x1F601,)) == ["base"]
    assert tier_key((0x1F468, 0x1F3FF, ZWJ, 0x1F527)) == \
        tier_key((0x1F469, 0x1F3FB, ZWJ, 0x1F527))
    print("synthetic_controls ok=True glyph_claims=0")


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
    body = sel9_body(table)
    assert body == H_BODY and len(body) == 32
    assert all(b != 0 for b in body)
    h_point = oracle.decompress(b"\x03" + body)
    assert oracle.compress(h_point) == b"\x03" + body
    assert oracle.compress(oracle.mul_jac(1)) == \
        oracle.compress(oracle.G)
    assert oracle.decompress(oracle.TARGET_PUBKEY) is not None
    assert oracle.compress(oracle.decompress(
        oracle.TARGET_PUBKEY)) == oracle.TARGET_PUBKEY
    assert b"\x03" + body != oracle.TARGET_PUBKEY
    assert not oracle.is_hit(0) and not oracle.is_hit(1)
    agree = 0
    for pos, arm, glyph in SOURCE_ANCHORS:
        if BY_POS[pos]["arm"] == arm and \
                BY_POS[pos]["glyph"] == glyph:
            agree += 1
    assert agree == 16, "source anchors agree 16/16"
    assert len(TEMPLATE_ANCHORS) == 13
    assert len(SUSPECTS) == 7 and len(NON_RGI) == 3
    print("anchor_ok=True sel9=%s arms=128/128 h_prefix=03 "
          "h_on_curve=True source_anchors=16/16 "
          "template_anchors=13 suspects=7 non_rgi=9,52,244"
          % ",".join(str(p) for p in SEL9))
    return table


def template_gate():
    """T gates: executed certificate over template data present."""
    sources = []
    seat081 = os.path.join(
        ROOT, "experiments",
        "081-rendered-template-ground-truth", "templates.json")
    sources.append(("seat081", seat081))
    local = os.path.join(HERE, "templates.json")
    sources.append(("seat131_local", local))
    total_valid = 0
    total_invalid = 0
    total_dup = 0
    seen = set()
    provenance_tokens = 0
    for label, path in sources:
        if not os.path.exists(path):
            print("templates source=%s present=False" % label)
            continue
        with open(path, encoding="utf-8") as fh:
            raw_text = fh.read()
        data = json.loads(raw_text)
        entries = data.get("templates", [])
        valid = 0
        invalid = 0
        dup = 0
        with_provenance = 0
        for entry in entries:
            try:
                cps = tuple(int(cp) for cp in entry["cps"])
                bits = entry["bits_hex"]
                aspect = float(entry["aspect"])
                ok = (1 <= len(cps) <= 16
                      and all(0 < cp <= 0x10FFFF for cp in cps)
                      and len(bits) == 64
                      and all(ch in "0123456789abcdefABCDEF"
                              for ch in bits)
                      and 0.05 < aspect < 20)
            except (KeyError, TypeError, ValueError):
                ok = False
                cps = ()
            if not ok:
                invalid += 1
                continue
            if cps in seen:
                dup += 1
                continue
            seen.add(cps)
            valid += 1
            if entry.get("source_file") and \
                    entry.get("source_sha256"):
                with_provenance += 1
        tokens = sum(1 for tok in
                     ("alpha >= 128", "0.12", "16x16", "FE0F",
                      "CC BY 4.0")
                     if tok in raw_text)
        provenance_tokens += tokens
        print("templates source=%s present=True format=%s "
              "status=%s entries=%d valid=%d invalid=%d dup=%d "
              "with_source_provenance=%d contract_tokens=%d/5"
              % (label, data.get("format"), data.get("status"),
                 len(entries), valid, invalid, dup,
                 with_provenance, tokens))
        total_valid += valid
        total_invalid += invalid
        total_dup += dup
    anchors_covered = sum(
        1 for p in TEMPLATE_ANCHORS if BY_POS[p]["cps"] in seen)
    sel9_covered = sum(1 for p in SEL9 if BY_POS[p]["cps"] in seen)
    rows_covered = sum(1 for r in ROWS if r["cps"] in seen)
    distinct_rows = len(set(r["cps"] for r in ROWS))
    shortfall = max(0, MIN_TEMPLATES - distinct_rows)
    print("template_coverage distinct_valid=%d invalid=%d dup=%d "
          "rows_covered=%d/256 template_anchors_covered=%d/13 "
          "sel9_covered=%d/9 distinct_row_sequences=%d "
          "row_only_distractor_shortfall=%d window=%d-%d"
          % (total_valid, total_invalid, total_dup, rows_covered,
             anchors_covered, sel9_covered, distinct_rows,
             shortfall, MIN_TEMPLATES, MAX_TEMPLATES))
    gate("T0_coverage_window",
         MIN_TEMPLATES <= total_valid <= MAX_TEMPLATES,
         "distinct_valid=%d window=%d-%d"
         % (total_valid, MIN_TEMPLATES, MAX_TEMPLATES))
    gate("T1_anchor_coverage", anchors_covered == 13,
         "covered=%d/13 sel9=%d/9"
         % (anchors_covered, sel9_covered))
    gate("T2_schema_clean", total_invalid == 0 and total_dup == 0,
         "invalid=%d dup=%d" % (total_invalid, total_dup))
    gate("T3_provenance_tokens", provenance_tokens >= 5,
         "contract_or_licence_tokens=%d" % provenance_tokens)
    coverage_ok = (MIN_TEMPLATES <= total_valid <= MAX_TEMPLATES
                   and anchors_covered == 13
                   and total_invalid == 0)
    if coverage_ok:
        print("GATE coverage_satisfied matcher_owned_by_seat081 "
              "glyph_claims=0")
    else:
        print("GATE invalid reasons=coverage_templates_%d_"
              "outside_%d_%d,anchor_coverage_%d_of_13 "
              "glyph_claims=0"
              % (total_valid, MIN_TEMPLATES, MAX_TEMPLATES,
                 anchors_covered))
    return coverage_ok


def consistency_gates():
    """C gates: every cross-encoding inside the CSV itself."""
    parity_bad = [r["pos"] for r in ROWS
                  if r["arm"] != ("A" if r["pos"] % 2 else "B")]
    empty_bad = [r["pos"] for r in ROWS
                 if not r["glyph"] or not r["name"]
                 or not r["cps"] or not r["skin"]
                 or not r["conf"]]
    range_bad = [r["pos"] for r in ROWS
                 if any(cp <= 0 or cp > 0x10FFFF
                        or 0xD800 <= cp <= 0xDFFF
                        for cp in r["cps"])]
    gate("C1_structure",
         not parity_bad and not empty_bad and not range_bad,
         "parity_bad=%s empty_bad=%s range_bad=%s"
         % (parity_bad[:8], empty_bad[:8], range_bad[:8]))

    base_bad = []
    tone_bad = []
    gender_bad = []
    pair_bad = []
    skin_bad = []
    toneless_bad = []
    digit0_rows = []
    nodigit_toneless = []
    for r in ROWS:
        tokens, digits, genders, pairs = parse_glyph(r["glyph"])
        strip = set(TONES) | {FE0F, ZWJ, 0x2640, 0x2642}
        base = tuple(cp for cp in r["cps"] if cp not in strip)
        if base != tokens:
            base_bad.append(r["pos"])
        tone_cps = [cp for cp in r["cps"] if cp in TONES]
        digit_tones = [TONES[d - 1] for d in digits if d > 0]
        if digit_tones != tone_cps:
            tone_bad.append(r["pos"])
        if genders.count("W") != r["cps"].count(0x2640) or \
                genders.count("M") != r["cps"].count(0x2642):
            gender_bad.append(r["pos"])
        if pairs and not (pairs == ("L", "R")
                          and "+" in r["glyph"]):
            pair_bad.append(r["pos"])
        if "+" in r["glyph"] and pairs not in (("L", "R"), ()):
            pair_bad.append(r["pos"])
        if tone_cps:
            expect = "+".join(
                TONE_NAMES[TONES.index(cp)] for cp in tone_cps)
            if r["skin"] != expect:
                skin_bad.append(r["pos"])
        else:
            if r["skin"] not in ("none", "default"):
                toneless_bad.append(r["pos"])
            if 0 in digits:
                digit0_rows.append(r["pos"])
            elif not digits:
                nodigit_toneless.append(r["pos"])
    gate("C2_glyph_base_tokens", not base_bad,
         "mismatch_rows=%s count=%d" % (base_bad[:12], len(base_bad)))
    gate("C3_glyph_tone_digits", not tone_bad,
         "mismatch_rows=%s count=%d" % (tone_bad[:12], len(tone_bad)))
    gate("C4_glyph_gender_pair", not gender_bad and not pair_bad,
         "gender_bad=%s pair_bad=%s"
         % (gender_bad[:12], pair_bad[:12]))
    gate("C5_skin_column", not skin_bad and not toneless_bad,
         "tone_bearing_bad=%s toneless_bad=%s digit0_rows=%d "
         "nodigit_toneless_rows=%d"
         % (skin_bad[:12], toneless_bad[:12], len(digit0_rows),
            len(nodigit_toneless)))

    rules = {
        "zwj_edge": [], "zwj_double": [], "fe0f_placement": [],
        "tone_placement": [], "gender_placement": [],
        "facing_placement": [],
    }
    for r in ROWS:
        cps = r["cps"]
        for i, cp in enumerate(cps):
            prev = cps[i - 1] if i else None
            nxt = cps[i + 1] if i + 1 < len(cps) else None
            if cp == ZWJ and (i == 0 or i == len(cps) - 1):
                rules["zwj_edge"].append(r["pos"])
            if cp == ZWJ and prev == ZWJ:
                rules["zwj_double"].append(r["pos"])
            if cp == FE0F and prev in (None, ZWJ, FE0F):
                rules["fe0f_placement"].append(r["pos"])
            if cp in TONES and prev in (None, ZWJ, FE0F) + TONES:
                rules["tone_placement"].append(r["pos"])
            if cp in (0x2640, 0x2642) and \
                    (prev != ZWJ or nxt != FE0F):
                rules["gender_placement"].append(r["pos"])
            if cp == 0x27A1 and prev != ZWJ:
                rules["facing_placement"].append(r["pos"])
    grammar_bad = dict((k, sorted(set(v)))
                       for k, v in rules.items() if v)
    gate("C6_sequence_grammar", not grammar_bad,
         "violations=%s" % grammar_bad)

    conf_census = {}
    for r in ROWS:
        conf_census[r["conf"]] = conf_census.get(r["conf"], 0) + 1
    non_high = tuple(r["pos"] for r in ROWS if r["conf"] != "high")
    note_rows = {}
    for r in ROWS:
        for note in r["notes"].split(";"):
            if note:
                note_rows.setdefault(note, []).append(r["pos"])
    fe0f_note = note_rows.get("fe0f-standard", [])
    fe0f_note_ok = all(FE0F in BY_POS[p]["cps"]
                       for p in fe0f_note)
    default_note = note_rows.get("default-tone-0", [])
    default_note_ok = all(
        0 in parse_glyph(BY_POS[p]["glyph"])[1]
        and not [cp for cp in BY_POS[p]["cps"] if cp in TONES]
        for p in default_note)
    pair_note = note_rows.get("pair-sequence-reconstructed-"
                              "unverified", [])
    print("census confidence=%s non_high=%s notes=%s"
          % (conf_census, list(non_high),
             dict((k, len(v)) for k, v in sorted(note_rows.items()))))
    gate("C7_suspects_are_non_high", non_high == SUSPECTS,
         "non_high=%s suspects=%s"
         % (list(non_high), list(SUSPECTS)))
    gate("C8_notes_alignment",
         fe0f_note_ok and default_note_ok
         and tuple(pair_note) == NON_RGI,
         "fe0f_standard_rows=%s default_tone0_rows=%d "
         "pair_reconstructed_rows=%s"
         % (fe0f_note, len(default_note), pair_note))

    def dup_groups(keyfn):
        groups = {}
        for r in ROWS:
            groups.setdefault(keyfn(r), []).append(r["pos"])
        return [v for v in groups.values() if len(v) > 1]

    exact_dups = dup_groups(lambda r: r["cps"])
    glyph_dups = dup_groups(lambda r: r["glyph"])
    tier_dups = dup_groups(lambda r: tier_key(r["cps"]))
    notone_dups = dup_groups(
        lambda r: tuple(cp for cp in r["cps"] if cp not in TONES))
    print("census duplicates exact_groups=%d glyph_groups=%d "
          "tier_groups=%d tone_stripped_groups=%d "
          "distinct_sequences=%d distinct_tiers=%d"
          % (len(exact_dups), len(glyph_dups), len(tier_dups),
             len(notone_dups), len(set(r["cps"] for r in ROWS)),
             len(set(tier_key(r["cps"]) for r in ROWS))))
    gate("C9_no_exact_duplicates",
         not exact_dups and not glyph_dups,
         "exact_groups=%s glyph_groups=%s"
         % (exact_dups[:4], glyph_dups[:4]))
    for arm in ("A", "B"):
        arm_rows = [r for r in ROWS if r["arm"] == arm]
        print("census arm=%s rows=%d tone_bearing=%d "
              "high_confidence=%d mean_cps=%.3f"
              % (arm, len(arm_rows),
                 sum(1 for r in arm_rows
                     if [cp for cp in r["cps"] if cp in TONES]),
                 sum(1 for r in arm_rows if r["conf"] == "high"),
                 sum(len(r["cps"]) for r in arm_rows)
                 / float(len(arm_rows))))


def diff_gates(table):
    """D gates: seat-114 diffs, mechanically re-classified."""
    declared_map = {
        "tone": ["tone"], "fe0f": ["fe0f"], "pair": ["pair"],
        "tone+pair": ["pair", "tone"],
    }
    kind_bad = []
    tier_changed = []
    base_changed = []
    for pos, side, declared, ours, theirs in DIFFS:
        assert BY_POS[pos]["cps"] == ours, \
            "diff ours side mismatch at row %d" % pos
        assert BY_POS[pos]["arm"] == side
        flags = classify_diff(ours, theirs)
        if sorted(flags) != sorted(declared_map[declared]):
            kind_bad.append(pos)
        if tier_key(ours) != tier_key(theirs):
            tier_changed.append(pos)
        if "base" in flags:
            base_changed.append(pos)
        single = dict(table)
        single[pos] = theirs
        body = sel9_body(single)
        print("diff pos=%d side=%s declared=%s mechanical=%s "
              "tier_same=%s singleton_h_keep=%s body_len=%d"
              % (pos, side, declared, "+".join(sorted(flags)),
                 tier_key(ours) == tier_key(theirs),
                 body == H_BODY, len(body)))
    gate("D1_diff_kinds_mechanical", not kind_bad,
         "mismatch_rows=%s diffs=%d" % (kind_bad, len(DIFFS)))
    gate("D2_diff_tier_identity", not tier_changed
         and not base_changed,
         "tier_changed=%s base_changed=%s"
         % (tier_changed, base_changed))
    sel9_diffs = [d[0] for d in DIFFS if d[0] in SEL9]
    combined = dict(table)
    for pos, _side, _kind, _ours, theirs in DIFFS:
        combined[pos] = theirs
    combined_body = sel9_body(combined)
    print("diff_summary identical_rows=%d/256 diff_rows=%d "
          "sel9_diff_rows=%s combined_body_len=%d "
          "combined_h_keep=%s same_author=True independent=False"
          % (256 - len(DIFFS), len(DIFFS), sel9_diffs,
             len(combined_body), combined_body == H_BODY))
    gate("D3_sel9_diff_only_171", sel9_diffs == [171],
         "sel9_diff_rows=%s" % sel9_diffs)
    gate("D4_combined_breaks_h_by_fe0f",
         len(combined_body) == 31 and combined_body != H_BODY,
         "combined_body_len=%d" % len(combined_body))


def suspect_gates():
    """S gates: suspects cross-tab + adjudication status."""
    diff_positions = set(d[0] for d in DIFFS)
    for pos in SUSPECTS:
        r = BY_POS[pos]
        print("suspect pos=%d arm=%s conf=%s glyph=%s notes=%s "
              "non_rgi=%s in_114_diff=%s in_sel9=%s"
              % (pos, r["arm"], r["conf"], r["glyph"],
                 r["notes"] or "-", pos in NON_RGI,
                 pos in diff_positions, pos in SEL9))
    gate("S1_suspects_disjoint_sel9",
         not (set(SUSPECTS) & set(SEL9)),
         "overlap=%s" % sorted(set(SUSPECTS) & set(SEL9)))
    gate("S2_non_rgi_subset_suspects",
         set(NON_RGI) <= set(SUSPECTS),
         "non_rgi=%s" % list(NON_RGI))
    sel9_conf = [BY_POS[p]["conf"] for p in SEL9]
    gate("S3_sel9_all_high_confidence",
         all(c == "high" for c in sel9_conf),
         "sel9_confidence=%s" % sel9_conf)

    sheet_path = os.path.join(
        ROOT, "experiments", "113-human-adjudication-sheet",
        "ADJUDICATION.md")
    with open(sheet_path, encoding="utf-8") as fh:
        sheet = fh.read()
    sheet_rows = sorted(set(
        int(m) for m in re.findall(r"ROW-(\d{3})", sheet)))
    log_filled = 0
    log_rows = 0
    for line in sheet.splitlines():
        if re.match(r"\|\s*ROW-\d{3}\s*\|", line):
            cells = [c.strip() for c in line.strip().strip("|")
                     .split("|")]
            # Verdict-log rows have 6 cells; sheet rows have more.
            if len(cells) == 6:
                log_rows += 1
                if cells[1]:
                    log_filled += 1
    expect_rows = sorted(set(SUSPECTS) | set(SEL9))
    print("adjudication sheet_rows=%s log_rows=%d "
          "verdicts_filled=%d verdicts_pending=%d"
          % (sheet_rows, log_rows, log_filled,
             log_rows - log_filled))
    gate("S4_sheet_covers_suspects_and_controls",
         sheet_rows == expect_rows and log_rows == 16,
         "sheet_rows=%d log_rows=%d" % (len(sheet_rows), log_rows))
    gate("S5_human_verdicts_complete", log_filled == log_rows
         and log_rows > 0,
         "filled=%d/%d" % (log_filled, log_rows))
    return log_filled, log_rows


def main():
    start = time.time()
    synthetic_controls()
    table = anchors()
    coverage_ok = template_gate()
    consistency_gates()
    diff_gates(table)
    filled, log_rows = suspect_gates()
    passed = [name for name, ok in GATES if ok]
    failed = [name for name, ok in GATES if not ok]
    print("gates passed=%d failed=%d failed_names=%s"
          % (len(passed), len(failed), ",".join(failed)))
    # Transcription truth needs an image-side route: a passed
    # template matcher (seat 081 G1-G5, not executed here) or
    # completed human verdicts. Internal consistency and the
    # same-author diff, however clean, cannot see coherent error.
    if coverage_ok and filled == log_rows and log_rows:
        verdict = "routes_available_see_seat081_and_sheet"
    else:
        verdict = "NOT_ESTABLISHED"
    print("SUMMARY transcription_truth=%s template_gate=%s "
          "human_verdicts=%d/%d generated=0 unique=0 hits=0 "
          "glyph_claims=0 elapsed=%.2fs"
          % (verdict,
             "coverage_satisfied" if coverage_ok else "invalid",
             filled, log_rows, time.time() - start))
    return 0


if __name__ == "__main__":
    sys.exit(main())
