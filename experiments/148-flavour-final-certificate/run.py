#!/usr/bin/env python3
"""Seat 148 flavour disposition final certificate (Batch 15).

Seat 140 ranked this eighth: if 136/139 negative, coin, cracking
face, shuffle/rotate and the PGP pointer are retired-as-flavour
(or pointer) with an evidence list, and the strict verdict is
restated; seat 148 does not re-hunt them. Both conditions are now
actual, not conditional: Batch 14 closed in ANALYSIS.md (CI run
48918456867 green, head e5e4a6c, key hits=0) with coin + cracking
face RETIRE_AS_FLAVOUR_BOTH (136: coin gate fail,
coin_generated=0; cracking forms 556 generated / 394 unique,
hits=0) and the image-channel gate NO_GATE_CERTIFICATE,
generated=0 (139), on top of the 129 NO_SIGNAL_CERTIFICATE
(9 channels, gated=0) and meta RETIRED as steps-exhausted (121).

This seat is a certificate, not a hunt. Every evidence claim is
grep-asserted below against ANALYSIS.md, HINTS.md and the
FINDINGS.md of seats 121/128/129/136/139/140 with exact strings
(bold markers included). No bounded candidate family is named
untested by those seats for any of the four elements: the
residual gaps 136 names are gate-blocked widenings or pointer
interpretations, not owed forms, so generated=0 by design.
A hit is impossible by construction; nothing here can print a
scalar, and no WIF is ever printed. Deterministic, pure stdlib,
exit 0. No local execution (CI-only law).
"""
import csv
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
sys.path.insert(0, os.path.join(ROOT, "tools"))
import oracle  # noqa: E402

HEADER, R_REAL, S_REAL = oracle.decode_signature()
S_BYTES = list(S_REAL.to_bytes(9, "big"))
SEL = sorted(S_BYTES)
H_BODY = bytes.fromhex(
    "1dffd7ff0d400f0afcc3fdcefc0d400"
    "f0da10f3a390f77ff0d400f68fe0d080f")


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
    assert all(b % 2 == 1 for b in S_BYTES), "s bytes all odd"
    assert len(set(S_BYTES)) == 9
    assert SEL == [11, 41, 43, 91, 137, 161, 171, 177, 217]
    assert low_bytes([BY_POS[p] for p in SEL]) == H_BODY
    h_point = oracle.decompress(bytes([3]) + H_BODY)
    assert oracle.compress(h_point) == bytes([3]) + H_BODY
    assert 0 not in H_BODY, "H has no zero byte"
    arm_a = [r for r in ROWS if r[1] == "A"]
    arm_b = [r for r in ROWS if r[1] == "B"]
    assert len(arm_a) == 128 and len(arm_b) == 128
    assert all(BY_POS[p][1] == "A" for p in SEL), "sel9 all arm A"
    # Cracking face U+1FAEB is absent from the transcription
    # (seat 136 presence census; transcription-conditional).
    all_cps = [cp for r in ROWS for cp in r[2]]
    assert 0x1FAEB not in all_cps, "cracking face absent"
    print("ANCHOR anchor_ok=True sel=%s cracking_absent=True"
          % ",".join(str(p) for p in SEL))


# Evidence list: (element, disposition, revival gate,
#                 [(file, exact needle), ...])
# Every needle was copied from the file named and is asserted
# verbatim in CI, bold markers and punctuation included.
EVIDENCE = [
    ("coin", "RETIRED_AS_FLAVOUR",
     "author input naming the coin, or a genuinely new named "
     "signal passing a pre-registered gate (136 rule); pointer "
     "readings were never retired",
     [("ANALYSIS.md",
       "**Coin + cracking face RETIRE_AS_FLAVOUR_BOTH (136):**"),
      ("ANALYSIS.md", "coin_generated=0; cracking-face forms"),
      ("ANALYSIS.md",
       "author input or new named signal. Pointer readings not retired."),
      ("ANALYSIS.md",
       "**Signal gates (129):** NO_SIGNAL_CERTIFICATE, 9 channels,"),
      ("ANALYSIS.md",
       "24 tests, 15,992 permutation shuffles, gated=0, generated=0."),
      ("ANALYSIS.md",
       "Grey/coin/name measurement retired-as-data at these gates."),
      ("ANALYSIS.md", "NO_GATE_CERTIFICATE,"),
      ("ANALYSIS.md",
       "generated=0 (139); author short pack Q10b/Q11/Q7/Q5 post-ready,"),
      ("experiments/136-coin-cracking-face-disposition/FINDINGS.md",
       "`RETIRE_AS_FLAVOUR_BOTH`:"),
      ("experiments/136-coin-cracking-face-disposition/FINDINGS.md",
       "coin interior dead (064), coin colour"),
      ("experiments/136-coin-cracking-face-disposition/FINDINGS.md",
       "rim-tick alignment no primary detector"),
      ("experiments/136-coin-cracking-face-disposition/FINDINGS.md",
       "grey/coin/name no-signal certificate"),
      ("experiments/136-coin-cracking-face-disposition/FINDINGS.md",
       "signals beyond the nine now measured (119's five + this seat's"),
      ("experiments/129-signal-gated-residuals/FINDINGS.md",
       "- **No channel gates**"),
      ("experiments/129-signal-gated-residuals/FINDINGS.md",
       "no-signal certificate: grey residuals"),
      ("experiments/139-image-channel-gated-residual/FINDINGS.md",
       "Seat 129 closed **NO_SIGNAL_CERTIFICATE** "
       "**[PROVEN, ANALYSIS.md]**:"),
      ("experiments/139-image-channel-gated-residual/FINDINGS.md",
       "retired-as-data at those gates."),
      ("experiments/140-synthesis-batch15/FINDINGS.md",
       "| Coin | **UNASSIGNED_STRICT** | No-signal (129); "
       "disposition conditional 136 |")]),
    ("cracking_face", "RETIRED_AS_FLAVOUR",
     "author input naming the cracking face, or a genuinely new "
     "named signal (136 rule); pointer semantics (masking -> "
     "reveal) survive as interpretation, not encoding",
     [("ANALYSIS.md",
       "556 generated / 394 unique hits=0; certificate revival only via"),
      ("experiments/136-coin-cracking-face-disposition/FINDINGS.md",
       "stand as flavour-or-pointer only. The strict"),
      ("experiments/136-coin-cracking-face-disposition/FINDINGS.md",
       '"no useless information" claim stays falsified by these 2/15'),
      ("experiments/136-coin-cracking-face-disposition/FINDINGS.md",
       "Revival requires author input (e.g. an author-pack"),
      ("experiments/136-coin-cracking-face-disposition/FINDINGS.md",
       "RETIRED_AS_FLAVOUR with this seat as the certificate."),
      ("experiments/136-coin-cracking-face-disposition/FINDINGS.md",
       "cracking-face chronology postdating the image"),
      ("experiments/136-coin-cracking-face-disposition/FINDINGS.md",
       "U+1FAEB absent from the transcription with"),
      ("experiments/136-coin-cracking-face-disposition/FINDINGS.md",
       "only as encodings; transcription conditional"),
      ("experiments/140-synthesis-batch15/FINDINGS.md",
       "| Cracking face | **UNASSIGNED_STRICT** | No-signal (129); "
       "disposition conditional 136 |")]),
    ("shuffle_rotate", "RETIRED_AS_POINTER_PROCESS",
     "author Q9 answer, or an operation outside the seat-121 "
     "declared set / author Q10b (meta revival rule); the P1 "
     "process reading is inference, not payload",
     [("HINTS.md", "just 🔀🔄 (shuffle, repeat/rotate)"),
      ("ANALYSIS.md", "shuffle + rotate/repeat"),
      ("ANALYSIS.md",
       "247 under shuffle/rotate families (9,401 attempts),"),
      ("ANALYSIS.md",
       "**Meta RETIRED as steps-exhausted (121):** declared 25-op set,"),
      ("ANALYSIS.md", "revival needs op outside set or author Q10b."),
      ("experiments/121-meta-op-triple-certificate/FINDINGS.md",
       "riffle_shuffle (13)"),
      ("experiments/121-meta-op-triple-certificate/FINDINGS.md",
       "shuffle half of the deleted"),
      ("experiments/121-meta-op-triple-certificate/FINDINGS.md",
       "rot_pos13, rot_pos_minus13, rot_half, rot128, byte_add13, "
       "byte_sub13, byte_xor13, byte_atbash, alpha_rot13, "
       "rot13_mixed, atbash_mixed, xor_mz_mask (12)"),
      ("experiments/140-synthesis-batch15/FINDINGS.md",
       "shuffle/rotate loses its meta home (121"),
      ("experiments/140-synthesis-batch15/FINDINGS.md",
       "| Shuffle/rotate 🔀🔄 | POINTER_PROCESS | Meta home "
       "retired (121); P1 process reading survives |")]),
    ("pgp_pointer", "RETIRED_AS_POINTER_ONLY",
     "author input on what period+LF instructs, or a genuinely "
     "new named bounded form; packet/pad encodings are dead, "
     "the pointer semantics were never an encoding claim",
     [("ANALYSIS.md", "**PGP hint DECRYPTED (seat 007, proven):**"),
      ("ANALYSIS.md", "PGP packet selectors/pads (058: 11,428/6,359),"),
      ("ANALYSIS.md",
       "Treating the PGP plaintext as the missing character: "
       "author denied it."),
      ("ANALYSIS.md",
       "(128: 9,692/6,594, closure conditional on dead list),"),
      ("experiments/128-second-channel-closure-audit/FINDINGS.md",
       "plaintext `.\\n` pointer; packet selectors, XOR/add/sub pads read BE,"),
      ("experiments/128-second-channel-closure-audit/FINDINGS.md",
       "`pgp_pad_reverse_le` tested here"),
      ("experiments/140-synthesis-batch15/FINDINGS.md",
       "| PGP `.\\n` | POINTER | Second-channel residuals dead (128) |")]),
]

# Seat 140 role table, restated: (element, status at 140).
# The strict count is computed from this table, not asserted
# from prose; the four dispositioned elements are cross-checked
# against EVIDENCE above.
ROLE_TABLE = [
    ("headline_market_sentence", "Z_ASSIGNED"),
    ("headline_tail", "POINTER"),
    ("date", "Z_ASSIGNED"),
    ("separator_17_equals", "Z_ASSIGNED"),
    ("extra_LF", "ASSIGNED_RESOLVED"),
    ("coin", "UNASSIGNED_STRICT"),
    ("pgp_pointer", "POINTER"),
    ("this_is_a_hint", "POINTER_C_RETIRED"),
    ("cracking_face", "UNASSIGNED_STRICT"),
    ("shuffle_rotate", "POINTER_PROCESS"),
    ("skin_tones", "ASSIGNED"),
    ("count_256", "ASSIGNED"),
    ("arm_structure", "ASSIGNED"),
    ("point_H", "ASSIGNED"),
    ("s_byte_order", "EXPLAINED_TRACE"),
]

# Residual gaps named by seat 136, classified: none is a named
# untested bounded form owed a candidate family, so this seat
# generates zero candidates. Each becomes a lead only through
# its revival gate above.
RESIDUAL_GAPS = [
    ("coin_signals_beyond_nine_measured",
     "gate-blocked widening; 129/136 gates failed, no signal "
     "named with a pre-registered test"),
    ("coin_symbol_texture_ocr",
     "named in 136 as residual only, explicitly not a lead "
     "without printed structure; gate failed"),
    ("coin_rim_bands_inside_0p70R_angular",
     "widening of dead rim census; radial profile already "
     "covered radially in 136"),
    ("detrend_widths_thresholds_other",
     "parameter widening of a failed gate; cherry-picking "
     "route 136 pre-registered against"),
    ("tick_to_emoji_alignment_new_signals",
     "owed only if the 136 coin gate passed; it failed, "
     "coin_generated=0"),
    ("cracking_pointer_semantics",
     "interpretation, not an encoding; certificate does not "
     "retire it and no candidate form exists"),
    ("shuffle_rotate_keyed_shuffles",
     "unbounded without a named key source; outside the "
     "121 declared set by construction, Q9/Q10b route"),
    ("pgp_sliding_windows_beyond_128",
     "grinding widening named excluded in 128 closure; "
     "no bounded form named"),
]


def check_needles(texts, evidence):
    total = 0
    for element, disposition, revival, needles in evidence:
        assert needles, element
        for rel, needle in needles:
            assert rel in texts, rel
            assert needle in texts[rel], (element, rel, needle)
            total += 1
        print("EVIDENCE element=%s disposition=%s needles=%d "
              "revival=\"%s\""
              % (element, disposition, len(needles), revival))
    return total


def selftest():
    # Synthetic controls: the needle checker must catch a
    # missing string, and the strict counter must count only
    # UNASSIGNED_STRICT rows.
    fake = {"X.md": "alpha **bold** omega"}
    ok = [("e", "D", "r", [("X.md", "**bold**")])]
    assert check_needles(fake, ok) == 1
    bad = [("e", "D", "r", [("X.md", "**missing**")])]
    caught = False
    try:
        check_needles(fake, bad)
    except AssertionError:
        caught = True
    assert caught, "needle checker must catch missing strings"
    sample = [("a", "UNASSIGNED_STRICT"), ("b", "POINTER"),
              ("c", "UNASSIGNED_STRICT"), ("d", "ASSIGNED")]
    assert sum(1 for _, s in sample if s == "UNASSIGNED_STRICT") == 2
    print("SELFTEST needle_checker_catches_missing=True "
          "strict_counter_ok=True")


def main():
    start = time.time()
    anchors()
    selftest()
    files = sorted(set(rel for _, _, _, needles in EVIDENCE
                       for rel, _ in needles)
                   | set(["ANALYSIS.md",
                          "experiments/140-synthesis-batch15/FINDINGS.md"]))
    texts = dict((rel, read_text(rel)) for rel in files)
    # Programme-level closure anchors (136/139 now actual).
    for needle in ("## Batch 14 results (CI run 48918456867, green, "
                   "head e5e4a6c;",
                   "**Key hits: 0. Still UNSOLVED.** 33,198 generated "
                   "/ 27,058 unique",
                   "unassigned 2/15 now flavour-certified conditional "
                   "on 136 actual,"):
        assert needle in texts["ANALYSIS.md"], needle
    seat140 = texts["experiments/140-synthesis-batch15/FINDINGS.md"]
    for needle in ("Unassigned stays **2/15 (coin, cracking face)**.",
                   'Strict "no useless information" stays '
                   "**FALSIFIED, conditional on",
                   "the dead list, by 2/15 elements**.",
                   "8. **148 — Flavour disposition final "
                   "certificate.** If 136/139",
                   "negative: coin, cracking face, shuffle/rotate, "
                   "PGP pointer",
                   "retired-as-flavour with evidence list; strict "
                   "verdict restated.",
                   "148 restates the strict verdict, it does not "
                   "re-hunt them)."):
        assert needle in seat140, needle
    print("CLOSURE batch14_actual=True seat140_mandate=True files=%d"
          % len(files))
    total_needles = check_needles(texts, EVIDENCE)
    # Role-table arithmetic: 15 elements, strict residue is
    # exactly coin + cracking face; shuffle/rotate and the PGP
    # pointer carry pointer/process status at seat 140 and so
    # do not add to the strict count.
    assert len(ROLE_TABLE) == 15
    assert len(set(e for e, _ in ROLE_TABLE)) == 15
    strict = [e for e, s in ROLE_TABLE if s == "UNASSIGNED_STRICT"]
    assert strict == ["coin", "cracking_face"], strict
    status = dict(ROLE_TABLE)
    assert status["shuffle_rotate"] == "POINTER_PROCESS"
    assert status["pgp_pointer"] == "POINTER"
    dispositioned = [e for e, _, _, _ in EVIDENCE]
    assert dispositioned == ["coin", "cracking_face",
                             "shuffle_rotate", "pgp_pointer"]
    for element in dispositioned:
        assert element in status, element
    print("ROLE_TABLE elements=15 strict_unassigned=%d "
          "strict_elements=%s" % (len(strict), ",".join(strict)))
    for name, why in RESIDUAL_GAPS:
        print("RESIDUAL gap=%s owed_candidate=False why=\"%s\""
              % (name, why))
    print("CERTIFICATE FLAVOUR_FINAL_CERTIFICATE coin="
          "RETIRED_AS_FLAVOUR cracking_face=RETIRED_AS_FLAVOUR "
          "shuffle_rotate=RETIRED_AS_POINTER_PROCESS "
          "pgp_pointer=RETIRED_AS_POINTER_ONLY "
          "evidence_needles=%d" % total_needles)
    print("VERDICT strict_no_useless_information=FALSIFIED "
          "conditional_on_dead_list strict_unassigned=2/15 "
          "elements=coin,cracking_face")
    print("CANDIDATES generated=0 unique=0 hits=0 "
          "reason=no_named_untested_bounded_form")
    print("SUMMARY seat=148 generated=0 unique=0 hits=0 "
          "evidence_needles=%d residual_gaps=%d elapsed=%.3f"
          % (total_needles, len(RESIDUAL_GAPS), time.time() - start))


if __name__ == "__main__":
    main()
