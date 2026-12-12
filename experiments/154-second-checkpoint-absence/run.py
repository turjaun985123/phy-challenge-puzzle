#!/usr/bin/env python3
"""Seat 154 -- second-checkpoint absence certificate, gated.

Seat 150 ranked this seat fourth in Batch 16: if 146 negative,
certify exactly which 9-row subset rules were excluded, and run
only the gated complement forms 146 names. Seat 146 is now actual
negative (ANALYSIS.md, Batch 15 results, CI run 48941992676
green): 11,049 rule subset trials + 4,000 controls separate,
151 candidates, on-curve 151/295 against 147.5 expected under
the null, 2,414 unique oracle scalars, hits=0.

This seat is a scope certificate, not a new hunt. It machine-
checks, by exact-string needles against the 146 FINDINGS, the
146 run.py, the 150 FINDINGS and ANALYSIS.md, exactly which
rule families, pools, checkpoint form, oracle assemblies and
relation checks 146 excluded, and it classifies every remainder
146 names. The three remainders 146 names in its traps section
-- gap rotations, other selector streams/mappings, and class
definitions outside the 30 filters -- are named as untested
categories, with no parameter set, gate, or owed form specified
for any of them; seat 150 also lists gap re-grids and unnamed
sel9 transforms as not proposed for Batch 16. They are therefore
not gated complement forms, and inventing parameters for them
here would be the post-hoc rule addition 146 pre-registered
against. No other gated complement form is named: the oracle
cap and the relation-check cap did not bind on the actual
counts (arithmetic asserted below), so no truncated remainder
is owed either.

Consequently generated=0 by design: no subset, scalar, or
candidate is generated in this seat, no oracle multiplication
is performed on a candidate, and a hit is impossible by
construction. Nothing here prints a scalar or a WIF.
Deterministic, pure stdlib, exit 0. No local execution
(CI-only law); counts printed are parsed from ANALYSIS.md or
computed by asserted arithmetic, never guessed.
"""
import csv
import math
import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
sys.path.insert(0, os.path.join(ROOT, "tools"))
import oracle  # noqa: E402

HEADER, R_REAL, S_REAL = oracle.decode_signature()
S_BYTES = list(S_REAL.to_bytes(9, "big"))
SEL = sorted(S_BYTES)
SEL_SET = set(SEL)
H_BODY = bytes.fromhex(
    "1dffd7ff0d400f0afcc3fdcefc0d400"
    "f0da10f3a390f77ff0d400f68fe0d080f")

F146 = "experiments/146-sel9-complement-checkpoint/FINDINGS.md"
R146 = "experiments/146-sel9-complement-checkpoint/run.py"
F150 = "experiments/150-synthesis-batch16/FINDINGS.md"
ANALYSIS = "ANALYSIS.md"


def read_text(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return f.read()


def load_rows():
    path = os.path.join(ROOT, "experiments",
                        "002-emoji-transcription", "transcription.csv")
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            cps = [int(tok, 16) for tok in row["codepoints_hex"].split()]
            rows.append((int(row["index"]), row["arm"].strip(), cps))
    rows.sort(key=lambda r: r[0])
    assert len(rows) == 256
    assert [r[0] for r in rows] == list(range(1, 257))
    return rows


ROWS = load_rows()
BY_POS = dict((r[0], r) for r in ROWS)


def low_bytes(rows):
    return bytes(cp & 0xFF for r in rows for cp in r[2])


def anchors():
    assert HEADER == 39
    assert bytes(S_BYTES).hex() == "5b890b292ba1abd9b1"
    assert all(b % 2 == 1 for b in S_BYTES)
    assert len(set(S_BYTES)) == 9
    assert SEL == [11, 41, 43, 91, 137, 161, 171, 177, 217]
    assert low_bytes([BY_POS[p] for p in SEL]) == H_BODY
    assert 0 not in H_BODY
    h_point = oracle.decompress(bytes([3]) + H_BODY)
    assert oracle.compress(h_point) == bytes([3]) + H_BODY
    arm_a = [r for r in ROWS if r[1] == "A"]
    arm_b = [r for r in ROWS if r[1] == "B"]
    assert len(arm_a) == 128 and len(arm_b) == 128
    assert all(BY_POS[p][1] == "A" for p in SEL)
    pool_a = [r for r in arm_a if r[0] not in SEL_SET]
    assert len(pool_a) == 119
    mirror = [p + 1 for p in SEL]
    assert all(BY_POS[p][1] == "B" for p in mirror)
    print("ANCHOR anchor_ok=True sel=%s pools=Acomp119,B128 "
          "mirror_in_B=True h_oncurve=True"
          % ",".join(str(p) for p in SEL))


# The exact 146 scope. Each entry: (family, generated statement,
# specification, [(file, exact needle), ...]). Needles are copied
# verbatim from the named file and asserted in CI.
FAMILIES = [
    ("stride_pool", "5690",
     "circular strides in pool order, every start, steps "
     "{1,2,3,5,7,9,11,13,17,19,23,29,31} coprime to pool "
     "length, both directions, 9 rows, pools Acomp+B",
     [(F146, "`stride_pool` | Circular strides in pool order: "
             "every start, steps "
             "{1,2,3,5,7,9,11,13,17,19,23,29,31}"),
      (F146, "coprime to pool length (11 steps for 119=7\u00b717, "
             "12 for 128 (step 2 not coprime)), both directions, "
             "9 rows"),
      (F146, "119\u00b711\u00b72 + 128\u00b712\u00b72 = **5,690**"),
      (R146, "assert total == 5690, total")]),
    ("byte_source", "2048",
     "8 selector streams (r, z, H body, Q-x, r^z, r^H, z^H, "
     "bytewise r+z) x 32 windows (24 consecutive 9-byte + 8 "
     "stride-3) x 4 mappings (pool index mod len; arm index "
     "mod 128; parity-forced direct position; scaled pool "
     "index) x 2 pools; sel9/out-of-pool landings invalid, "
     "never repaired",
     [(F146, "Selector streams `r`, `z`, H body, Q-x, `r^z`, "
             "`r^H`, `z^H`,"),
      (F146, "bytewise `r+z` (8) \u00d7 windows (24 consecutive "
             "9-byte + 8 stride-3 = 32)"),
      (F146, "mappings (pool index mod len; arm index mod 128;"),
      (F146, "parity-forced direct position; scaled pool index) "
             "\u00d7 2 pools."),
      (F146, "Landings on sel9 / outside the pool are invalid, "
             "never repaired"),
      (F146, "8\u00b732\u00b74\u00b72 = **2,048**"),
      (R146, "assert total == 2048, total")]),
    ("sel_transform", "1023",
     "sel9 translations, xor masks, reflections (256 each, "
     "position 0 read as 256) and multiplications mod 257 "
     "(255), classified into Acomp / B / out-of-pool; sel9 "
     "itself excluded; mixed-arm results out-of-pool invalid",
     [(F146, "Sel9 translations, xor masks, reflections "
             "(256 each, position 0 read as 256)"),
      (F146, "multiplications mod 257 (255), classified into "
             "Acomp / B / out-of-pool; sel9 itself excluded"),
      (F146, "| **1,023** |"),
      (R146, "assert total == 1023, total")]),
    ("class_rules", "at_most_360_actual_derived_312",
     "30 row-class filters x 6 picks (first 9, last 9, evenly "
     "spaced, step 2/3/5) x 2 pools, generated only where the "
     "class has >=9 rows",
     [(F146, "30 row-class filters (codepoint length 1\u20138; "
             "tone presence and each of 5 tones;"),
      (F146, "ZWJ/VS16/gender presence and absence; name-length "
             "parity/mod-3;"),
      (F146, "first-low-byte parity; last-low-byte "
             "modifier/plain) \u00d7 6 picks"),
      (F146, "(first 9, last 9, evenly spaced, step 2/3/5) "
             "\u00d7 2 pools,"),
      (F146, "generated only where the class has \u22659 rows "
             "| **\u2264 360** (printed) |"),
      (R146, "assert total <= 360, total"),
      (R146, "assert len(filters) == 30, len(filters)")]),
    ("gap_walk", "1976",
     "walks from every pool row, both directions: sel9 internal "
     "gaps (30,2,48,46,24,10,6,40) in position space and halved "
     "in pool-index space; s bytes as pool steps in s order and "
     "sorted order",
     [(F146, "Walks from every pool row, both directions: sel9 "
             "internal gaps (30,2,48,46,24,10,6,40)"),
      (F146, "in position space and halved in pool-index space; "
             "`s` bytes as pool steps"),
      (F146, "in `s` order and sorted order "
             "| 247\u00b74\u00b72 = **1,976** |"),
      (R146, "assert total == 1976, total")]),
]

# Checkpoint form and downstream checks 146 applied to every
# unique valid subset / candidate. Exclusion is scoped to this
# form exactly: other row counts, codepoint totals, zero-byte
# bodies, x>=p, off-curve x, known x, mixed-arm subsets and
# non-ascending reads were not candidate checkpoints under 146.
FORM_NEEDLES = [
    (F146, "does a **second** subset of the same form "
           "\u2014 9 rows,"),
    (F146, "exactly 32 codepoints, low-byte body with no zero "
           "byte, `x < p`,"),
    (F146, "on-curve, `x` distinct from `x_H`, `r`, `x_Q` "
           "\u2014 exist in the rows"),
    (F146, "- **B**: arm B, **128 rows**, containing the sel9 "
           "mirror rows"),
    (F146, "4,000 deterministic LCG subsets (2,000 per pool, "
           "fixed seed)"),
    (F146, "contributes 16 scalar"),
    (F146, "checked as `k` (`x(vG) mod n == r`), `d` "
           "(`compress(vG)` == target)"),
    (F146, "and `c` (`vR == Q`) \u2014 exactly 2 "
           "multiplications per scalar,"),
    (F146, "The first 400 candidates also get 10 "
           "small-combination"),
    (F146, "- **Prefix parity carries no information.** "
           "Any on-curve `x`"),
    (F146, "(131: transcription truth still not established)."),
    (R146, "ORACLE_CAP = 4000"),
    (R146, "CONTROL_PER_POOL = 2000"),
    (R146, "assert len(forms) == 16"),
    (R146, "assert len(combos) == 10"),
    (R146, "relation_candidates = candidates[:400]"),
]

# The 16 oracle scalar forms and the 30 class filters, by the
# exact names/patterns in the 146 run.py.
ORACLE_FORMS = [
    "body_be", "body_le", "body_neg", "body_inv", "body_xor_r",
    "body_xor_z", "body_xor_H", "body_plus_r", "body_minus_r",
    "body_plus_z", "body_minus_z", "pos_be", "pos_le",
    "armidx_be", "firstlow_be", "lastlow_be",
]
FILTER_PATTERNS = [
    "len%d", "has_tone", "no_tone", "tone_%x", "has_zwj",
    "no_zwj", "has_vs16", "no_vs16", "has_gender", "no_gender",
    "namelen_par%d", "namelen_mod3_%d", "firstlow_par%d",
    "lastlow_modifier", "lastlow_plain",
]

# Every remainder 146 names, classified. gated=False means: named
# as an untested category only, with no parameter set, gate, or
# owed form specified in 146, so seat 154 must not invent one.
REMAINDERS = [
    ("gap_rotations", False,
     "named only as untested by construction; no rotation set, "
     "walk mode, pool, start, direction or oracle assembly "
     "specified in 146; seat 150 lists gap re-grids as not "
     "proposed for Batch 16",
     [(F146, "nothing wider. Gap rotations, other selector "
             "streams/mappings,"),
      (F150, "assembly/pairing/transpose/prime/gap/"
             "second-difference re-grids,")]),
    ("other_selector_streams_mappings", False,
     "explicitly 'other': no stream or mapping named, unbounded "
     "as stated; seat 150 lists unnamed sel9 transforms as not "
     "proposed",
     [(F146, "nothing wider. Gap rotations, other selector "
             "streams/mappings,"),
      (F150, "contiguous low-byte windows, unnamed sel9 "
             "transforms, unnamed")]),
    ("class_definitions_outside_30_filters", False,
     "explicitly outside the certified 30 filters; no class "
     "definition named, unbounded as stated",
     [(F146, "and class definitions outside the 30 filters "
             "remain untested by")]),
]

MANDATE_NEEDLES = [
    (F150, "4. **154 \u2014 Second-checkpoint absence "
           "certificate, gated.** If 146"),
    (F150, "negative: certify exactly which 9-row subset rules "
           "were"),
    (F150, "excluded, run only the gated complement forms "
           "146 names."),
    (F146, "- **Absence is not certified.**"),
    (F146, "- **No repair, no post-hoc rules.** Invalid "
           "landings (sel9 rows,"),
    (F146, "fixed before any result. Adding a rule after seeing "
           "CI output"),
    (F146, "would be a new seat, not a fix round."),
    (ANALYSIS, "## Batch 15 results (CI run 48941992676, green, "
               "head e410536;"),
    (ANALYSIS, "- **Key hits: 0. Still UNSOLVED.**"),
]


def check_needles(texts, entries):
    total = 0
    for rel, needle in entries:
        assert rel in texts, rel
        assert needle in texts[rel], (rel, needle)
        total += 1
    return total


def parse_actuals(analysis):
    # Actual 146 counts, parsed from ANALYSIS.md, not hardcoded
    # into the printout; the asserted values are the recorded
    # Batch 15 actuals.
    m = re.search(r"146 subset trials ([\d,]+) \+ controls "
                  r"([\d,]+) separate", analysis)
    assert m is not None
    trials = int(m.group(1).replace(",", ""))
    controls = int(m.group(2).replace(",", ""))
    m = re.search(r"\(146: (\d+) candidates, on-curve "
                  r"(\d+)/(\d+) vs ([\d.]+) expected null,",
                  analysis)
    assert m is not None
    candidates = int(m.group(1))
    oncurve = int(m.group(2))
    eligible = int(m.group(3))
    expected = float(m.group(4))
    m = re.search(r"([\d,]+) unique scalars\), tone_vs_gender",
                  analysis)
    assert m is not None
    unique_scalars = int(m.group(1).replace(",", ""))
    actuals = {"trials": trials, "controls": controls,
               "candidates": candidates, "oncurve": oncurve,
               "eligible": eligible, "expected": expected,
               "unique_scalars": unique_scalars}
    assert actuals == {"trials": 11049, "controls": 4000,
                       "candidates": 151, "oncurve": 151,
                       "eligible": 295, "expected": 147.5,
                       "unique_scalars": 2414}, actuals
    return actuals


def selftest():
    fake = {"X.md": "alpha **bold** omega"}
    assert check_needles(fake, [("X.md", "**bold**")]) == 1
    caught = False
    try:
        check_needles(fake, [("X.md", "**missing**")])
    except AssertionError:
        caught = True
    assert caught, "needle checker must catch missing strings"
    print("SELFTEST needle_checker_catches_missing=True")


def main():
    start = time.time()
    anchors()
    selftest()
    texts = dict((rel, read_text(rel))
                 for rel in (ANALYSIS, F146, R146, F150))
    needles = check_needles(texts, MANDATE_NEEDLES)
    needles += check_needles(texts, FORM_NEEDLES)
    for _name, _gen, _spec, entries in FAMILIES:
        needles += check_needles(texts, entries)
    for _name, _gated, _why, entries in REMAINDERS:
        needles += check_needles(texts, entries)
    for form in ORACLE_FORMS:
        assert ('"%s"' % form) in texts[R146], form
        needles += 1
    for pattern in FILTER_PATTERNS:
        assert ('"%s"' % pattern) in texts[R146], pattern
        needles += 1
    assert len(ORACLE_FORMS) == 16
    assert len(FAMILIES) == 5
    print("MANDATE seat150_gated_certificate=True "
          "seat146_negative_actual=True needles=%d" % needles)

    # Family arithmetic, exact by construction.
    steps = [1, 2, 3, 5, 7, 9, 11, 13, 17, 19, 23, 29, 31]
    steps_a = [s for s in steps if math.gcd(s, 119) == 1]
    steps_b = [s for s in steps if math.gcd(s, 128) == 1]
    assert len(steps_a) == 11 and len(steps_b) == 12
    assert 119 * 11 * 2 + 128 * 12 * 2 == 5690
    assert 8 * 32 * 4 * 2 == 2048
    assert 256 + 256 + 256 + 255 == 1023
    # 30 filters: len 8 + has/no tone 2 + tones 5 + zwj 2 +
    # vs16 2 + gender 2 + namelen parity 2 + namelen mod3 3 +
    # firstlow parity 2 + lastlow 2.
    assert 8 + 2 + 5 + 2 + 2 + 2 + 2 + 3 + 2 + 2 == 30
    assert 247 * 4 * 2 == 1976
    exact_sum = 5690 + 2048 + 1023 + 1976
    assert exact_sum == 10737

    actuals = parse_actuals(texts[ANALYSIS])
    # class_rules actual is the residual of the recorded total
    # over the four exact families; labelled derived, and it
    # must respect the pre-registered bound.
    class_actual = actuals["trials"] - exact_sum
    assert class_actual == 312, class_actual
    assert 0 <= class_actual <= 360
    assert exact_sum + class_actual == actuals["trials"]
    for name, gen, spec, _entries in FAMILIES:
        print("EXCLUDED family=%s generated146=%s spec=\"%s\""
              % (name, gen, spec))
    print("FORM pools=Acomp119,B128 rows=9 codepoints=32 "
          "body=low_bytes_ascending_draw_order no_zero=True "
          "x_lt_p=True oncurve=True x_not_in=xH_r_xQ "
          "controls146=%d oracle_forms=16 roles=k,d,c "
          "relation_combos=10 relation_cap=400 oracle_cap=4000"
          % actuals["controls"])
    print("ACTUAL146 trials=%d controls=%d eligible=%d "
          "oncurve=%d expected_oncurve=%.1f candidates=%d "
          "unique_scalars=%d class_rules_derived=%d hits=0"
          % (actuals["trials"], actuals["controls"],
             actuals["eligible"], actuals["oncurve"],
             actuals["expected"], actuals["candidates"],
             actuals["unique_scalars"], class_actual))

    # No truncated remainder is owed: relation checks covered
    # the first 400 candidates and only 151 existed; the oracle
    # cap admitted a candidate only if its at most 16 new
    # scalars fit under 4000, and the final scalar count was
    # 2414, so 2414+16<=4000 at every admission decision.
    assert actuals["candidates"] <= 400
    assert actuals["unique_scalars"] + 16 <= 4000
    # Candidates equal on-curve eligible subsets, so the known-x
    # exclusion removed none of them.
    assert actuals["candidates"] == actuals["oncurve"]
    print("CAPS relation_truncated=0 oracle_truncated=0 "
          "known_x_excluded_derived=0")

    gated = [name for name, is_gated, _why, _e in REMAINDERS
             if is_gated]
    for name, is_gated, why, _entries in REMAINDERS:
        print("REMAINDER name=%s gated=%s why=\"%s\""
              % (name, is_gated, why))
    assert gated == []
    print("CERTIFICATE SECOND_CHECKPOINT_ABSENCE scope="
          "146_rules_only families=5 trials146=%d "
          "remainders_named=%d gated_complement_forms=%d"
          % (actuals["trials"], len(REMAINDERS), len(gated)))
    print("VERDICT no_second_checkpoint_under_146_rules=True "
          "absence_beyond_146_rules_certified=False "
          "revival=new_named_bounded_rule_or_author_input")
    print("CANDIDATES generated=0 unique=0 hits=0 "
          "reason=no_gated_complement_form_named_by_146")
    print("SUMMARY seat=154 generated=0 unique=0 hits=0 "
          "needles=%d families_certified=5 "
          "remainders_classified=%d gated_forms=0 elapsed=%.3f"
          % (needles, len(REMAINDERS), time.time() - start))
    return 0


if __name__ == "__main__":
    sys.exit(main())
