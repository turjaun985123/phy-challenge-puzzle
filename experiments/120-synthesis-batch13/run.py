#!/usr/bin/env python3
"""Seat 120 synthesis + Batch 13 ranking (Batch 12).

Batch 11 is closed negative in ANALYSIS.md (CI 48876328033 green,
head 870a1c7, 163,217 generated / 90,257 unique, hits=0): meta
steps 1-2 (101), meta third step (102), c-role core (103), c-role
sel9/arm-A/H (104), meta extraction parameters (105), second
differences (107), ZWJ segment head (108), adjacent edit distance
(109) and recurrence gaps (110) all dead; template gate still
invalid (106). Phrase shape is 6-8-3 / 17 letters. Batch 12 seats
111-119 are parallel work NOT in this tree at HEAD b5a103a, on the
lanes ranked by seat 110: c-role H-selector/bitmask residue (111),
meta-letter arm interleavings (112), human adjudication (113),
second transcription (114), author pack v2 (115), wap2 OP z lane
(116), distinct-grey/entropy (117), name token lengths (118), coin
tick census (119). Every statement here is conditional on those
lanes closing negative; any live lead pre-empts this synthesis.

Seat 110 pre-registered meta/c verdict criteria; this seat applies
them. Meta: step/third-step lanes negative (101/102, actual) and
112 assumed negative, but the third conjunct -- enumerated
operation-triple space over the s-to-H pipeline printed with its
size and exhausted -- has not been certified by any seat, so meta
is NOT retired; it continues for exactly one exhaustion-certificate
seat (121), then retires if negative. C: core/sel9 negative
(103/104, actual), 111 assumed negative, and c checked as standard
oracle from Batch 12 onward (this seat does), so conditional on
111, c is RETIRED AS A LEAD and demoted to a standard checked role
(k/d/c forever, at no extra seat cost). Neither ruling moves the
goalposts seat 110 set.

New bounded family, not in the dead list: cross-arm equivalence
offset streams. For each row of one arm, the signed arm-step offset
to the nearest equivalent row in the OTHER arm (tone-stripped or
gender-neutral key), sentinel if none. Seat 110 read gaps to the
previous equivalent in the same order; 086 geometric pairing, 043
pair relation bits, 057 first/last positions -- none read the
cross-arm nearest-equivalent offset itself. Construction exact:
2 keys x 2 directions x 2 encodings (signed+128 sentinel 0;
absolute sentinel 255) x 97 windows x 2 byte orders = 1,552
generated. Census (match counts) printed, never guessed-asserted.

Park: not triggered on criteria; owner standing order overrides
regardless. Batch 13 ranked 121-130 with falsifiers.

Every unique candidate checked as k (x(kG) mod n == r), d
(compress(kG) == target) and c (c*R == Q). A hit prints HIT +
family + role only, never the scalar, never a WIF. Deterministic,
pure stdlib, exit 0 on clean negative. No local execution (CI-only
law); counts exact by construction.
"""
import csv
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
sys.path.insert(0, os.path.join(ROOT, "tools"))
import oracle  # noqa: E402

P, N = oracle.P, oracle.N
HEADER, R_REAL, S_REAL = oracle.decode_signature()
S_BYTES = list(S_REAL.to_bytes(9, "big"))
SEL = sorted(S_BYTES)
H_BODY = bytes.fromhex(
    "1dffd7ff0d400f0afcc3fdcefc0d400"
    "f0da10f3a390f77ff0d400f68fe0d080f")
META_WORDS = ("gvonys", "fhelucrM", "kbZ")
TONES = (0x1F3FB, 0x1F3FC, 0x1F3FD, 0x1F3FE, 0x1F3FF)


def load_rows():
    path = os.path.join(ROOT, "experiments",
                        "002-emoji-transcription", "transcription.csv")
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            cps = [int(tok, 16) for tok in row["codepoints_hex"].split()]
            rows.append((int(row["index"]), row["arm"].strip(), cps,
                         row["name"]))
    rows.sort(key=lambda r: r[0])
    assert len(rows) == 256
    assert [r[0] for r in rows] == list(range(1, 257))
    return rows


ROWS = load_rows()
BY_POS = dict((r[0], r) for r in ROWS)
ARM_A = [r for r in ROWS if r[1] == "A"]
ARM_B = [r for r in ROWS if r[1] == "B"]


def low_bytes(rows):
    return bytes(cp & 0xFF for r in rows for cp in r[2])


def read_text(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return f.read()


def anchors():
    analysis = read_text("ANALYSIS.md")
    hints = read_text("HINTS.md")
    assert HEADER == 39
    assert bytes(S_BYTES).hex() == "5b890b292ba1abd9b1"
    assert all(b % 2 == 1 for b in S_BYTES), "s bytes all odd"
    assert len(set(S_BYTES)) == 9
    assert SEL == [11, 41, 43, 91, 137, 161, 171, 177, 217]
    assert low_bytes([BY_POS[p] for p in SEL]) == H_BODY
    h_point = oracle.decompress(bytes([3]) + H_BODY)
    assert oracle.compress(h_point) == bytes([3]) + H_BODY
    assert 0 not in H_BODY, "H has no zero byte"
    assert oracle.compress(oracle.mul_jac(1)) == bytes.fromhex(
        "0279be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798")
    assert len(ARM_A) == 128 and len(ARM_B) == 128
    assert all(BY_POS[p][1] == "A" for p in SEL), "sel9 all arm A"
    r_point = oracle.decompress(bytes([2]) + R_REAL.to_bytes(32, "big"))
    assert r_point[0] == R_REAL
    q_point = oracle.decompress(oracle.TARGET_PUBKEY)
    assert oracle.compress(q_point) == oracle.TARGET_PUBKEY
    assert [len(w) for w in META_WORDS] == [6, 8, 3]
    meta = "".join(META_WORDS)
    assert len(meta) == 17
    assert len(set(meta.lower())) == 17
    assert [ch for ch in meta if ch.isupper()] == ["M", "Z"]
    # Batch 11 closure anchors, exact strings from ANALYSIS.md.
    for needle in ("Batch 11 results (CI run 48876328033, green first "
                   "push, head 870a1c7",
                   "163,217 generated",
                   "90,257 unique checks",
                   "words **6-8-3**",
                   "meta steps1-2 reversal x half/rot operations",
                   "(101: 2,940/2,705, k/d/c)",
                   "meta third-step 3-step pipelines",
                   "(102: 1,868/1,868, k/d/c)",
                   "c-role core dead-k families",
                   "(103: 9,316/8,118, c/-c/c^-1/-c^-1)",
                   "c-role sel9/arm-A/H",
                   "extraction parameters (105: 14,214/12,800, k/d/c)",
                   "second-difference streams (107: 74,480/14,584, k/d/c)",
                   "segment-head/tail (108: 14,976/14,796, k/d/c)",
                   "edit-distance (109: 31,736/15,234, k/d/c)",
                   "recurrence-gap (110: 7,728/4,945, k/d/c)",
                   "Template gate still invalid (106)",
                   "4/15 unassigned, P1 > P6 > P5 stands",
                   "meta/c verdict criteria",
                   "111 c-role H-selector/bitmask",
                   "112 meta-letter arm interleavings first"):
        assert needle in analysis, needle
    for needle in ("The third one helps as well.",
                   "This phrase provides two clues right away",
                   "This is a hint.",
                   "c=d/k, test c*R==Q"):
        assert needle in hints, needle
    print("anchor_ok=True sel=%s batch11_closed=True meta_words=6,8,3"
          % ",".join(str(p) for p in SEL))
    return r_point, q_point


CONDITIONAL_LANES = [
    "111 c-role H-selector and H-bitmask residue (070/079/084 forms "
    "checked c*R == Q only)",
    "112 meta-letter-indexed arm interleavings (phrase as interleave "
    "program, k/d/c)",
    "113 human adjudication sheet for suspect and non-RGI rows",
    "114 second transcription fetch and row diff (SecretAdmirere)",
    "115 author pack Q1-Q11 post-ready v2 (does not post)",
    "116 wap2 OP reconstruction z lane (new source text)",
    "117 per-cell distinct-grey and grey-entropy streams (k/d/c)",
    "118 name token-length concatenated stream (k/d/c)",
    "119 coin tick alignment census (measurement, gated scalars)",
]

ROLE_TABLE = [
    ("headline_market_sentence", "UNASSIGNED_STRICT",
     "no Batch 11 lane assigns it; conditional Batch 12 lanes do not "
     "address it except 116 as z source text, assumed negative; "
     "wording stays z-fodder only"),
    ("headline_tail_no_loose_ends_no_hashing", "POINTER",
     "unchanged; meta steps and c ratio are reading rules/algebra, "
     "consistent; both leads now dying under seat 110 criteria "
     "without touching the pointer"),
    ("date_2026_06_05", "UNASSIGNED_STRICT",
     "no Batch 11 or conditional Batch 12 lane assigns the digits"),
    ("separator_17_equals", "Z_FODDER",
     "meta parameter lane (105) dead actual, spending the 17 = meta "
     "letter count coincidence as a parameter; boundary only"),
    ("extra_LF", "ASSIGNED",
     "exact signed bytes still unpinned past 76k dead; conditional "
     "wap2 lane (116) is the first new source text, assumed "
     "negative; a k or c hit would bypass the fork"),
    ("coin", "UNASSIGNED_STRICT",
     "interior/colour dead; conditional tick census (119) assumed "
     "no alignment signal; retired as data"),
    ("pgp_period_LF", "POINTER",
     "unchanged; selectors/pads and three-artifact forms dead"),
    ("this_is_a_hint", "POINTER_C_RATIO",
     "c core (103) and c sel9 (104) dead actual; conditional 111 "
     "assumed negative completes seat 110 c-retirement conjuncts, "
     "so the pointer retires as a lead and c demotes to standard "
     "checked role; adjacency inference never confirmed"),
    ("cracking_face", "UNASSIGNED_STRICT",
     "template gate still invalid (106 actual); conditional human "
     "adjudication (113) assumed verdict-free or confirming rows; "
     "no referent assigned"),
    ("shuffle_rotate", "POINTER",
     "meta step lanes (101/102) dead actual spend the named home "
     "for a shuffle/rotate reading; only the op-triple exhaustion "
     "certificate (Batch 13 seat 121) remains"),
    ("skin_tones", "ASSIGNED",
     "load-bearing (003), still glyph-unconfirmed; template "
     "derivation infeasible under seat constraints (106), pinned "
     "sources and rerun contract shipped"),
    ("count_256", "ASSIGNED",
     "selection/order unknown; conditional second transcription "
     "(114) assumed no verified diffs; single-transcription "
     "conditional stands"),
    ("arm_structure", "ASSIGNED",
     "arm B unproven as data; conditional meta interleave (112) "
     "assumed negative; this seat cross-arm offset family is the "
     "last named arm-correspondence reading"),
    ("point_H", "ASSIGNED",
     "checkpoint stands; H-operation dead k/d and, via 104, in c "
     "sel9/arm forms; conditional 111 assumed negative closes the "
     "H-selector/bitmask c residue"),
    ("s_byte_order", "EXPLAINED_TRACE",
     "sampling-order trace under P1; meta re-readings dead actual "
     "(101/102/105), conditional 112 assumed negative"),
]

# Seat 110 criteria applied to Batch 11 actual + Batch 12 conditional.
CRITERIA_APPLICATION = [
    ("meta_confirmed", "NOT_MET: no hit in 101/102/105 actual; "
     "conditional 112 assumed negative; author has not named steps"),
    ("meta_retired", "NOT_YET: conjunct 1 met actual (101/102 "
     "negative), conjunct 2 met conditional (112 assumed "
     "negative), conjunct 3 UNMET -- no seat has printed and "
     "exhausted the enumerated operation-triple space over the "
     "s-to-H pipeline as a certificate; 101/102 grids are named "
     "subspaces, not that exhaustion"),
    ("meta_ruling", "CONTINUE_NARROWLY: exactly one seat (121) to "
     "enumerate, size-print and exhaust the op-triple space; "
     "negative there retires meta as steps-exhausted, no further "
     "meta seats without author input (Q10b)"),
    ("c_confirmed", "NOT_MET: no c hit in 103/104 actual; "
     "conditional 111 assumed negative; Q11 unanswered"),
    ("c_retired", "MET_CONDITIONAL: c core and c sel9 negative "
     "actual (103/104), 111 assumed negative, c checked as "
     "standard oracle from Batch 12 onward including this seat"),
    ("c_ruling", "RETIRED_AS_LEAD_CONDITIONAL_ON_111: c demotes "
     "to standard checked role alongside k/d in every future "
     "family; no c-specific seat after the 122 residue audit; "
     "algebra was never wrong, the lead simply found no hit"),
]

AUTHOR_PACK = [
    ("Q1_coin", "coin role", "UNPOSTED; conditional tick census "
     "assumed no signal"),
    ("Q2_headline_date", "payload vs flavour", "UNPOSTED; both "
     "rows unassigned strict"),
    ("Q3_cracking_face", "referent", "UNPOSTED; template gate "
     "invalid (106)"),
    ("Q4_signed_bytes", "exact z; P6 necessity", "UNPOSTED; "
     "conditional wap2 lane assumed negative; highest value"),
    ("Q5_arm_b", "P1 vs P5", "UNPOSTED; conditional interleave "
     "assumed negative"),
    ("Q6_point_h", "H checkpoint intent", "UNPOSTED; H-operation "
     "dead k/d/c conditional on 111"),
    ("Q7_k_d_or_c", "which unknown is encoded", "UNPOSTED; c lead "
     "retiring conditional, k/d remain"),
    ("Q8_normalization", "equivalence relation", "UNPOSTED; gap "
     "keys (110) and cross-arm keys (120) are candidates only"),
    ("Q9_shuffle_rotate", "referent", "UNPOSTED; meta home dying, "
     "seat 121 last test"),
    ("Q10_third_one", "third-one referent",
     "ANSWERED_BY_RECORD seat 091: meta-clue third step-clue; retired"),
    ("Q10b_three_steps", "which three steps", "UNPOSTED; rises in "
     "value as seat 121 approaches meta retirement"),
    ("Q11_c_endorsement", "does This-is-a-hint endorse c",
     "UNPOSTED; a yes would resurrect the c lead, a no confirms "
     "retirement"),
]

PIPELINES = [
    (1, "P1_subset_rejection_H_checkpoint_secret_elsewhere",
     "lead, narrowed: meta overlay dying (101/102/105 dead, 112 "
     "conditional, 121 final), c role retiring as lead conditional "
     "on 111; elsewhere is back to k/d extraction on one "
     "transcription, which is weaker falsifiability, honestly "
     "stated; fingerprint/H-cost/sel9 evidence unchanged",
     "extraction needing arm-B data, ground-truth proof sel9 rows "
     "wrong, or meta exhaustion (121) plus transcription "
     "confirmation (113/114) with still no named extraction"),
    (2, "P6_second_channel_d_or_z",
     "second on necessity; conditional wap2 z lane (116) assumed "
     "negative keeps z unrecovered; c retirement removes the "
     "z-free bypass hope, raising P6 relative weight",
     "exact signed bytes recovered (116 or Q4) removes necessity"),
    (3, "P5_armA_assembly_armB_filler_or_second",
     "third; conditional interleave (112) and this seat cross-arm "
     "offsets are the last named arm correspondences; no assembly "
     "extraction survives",
     "a new named arm-A extraction not in the dead list"),
]

PARK_EVAL = [
    ("criterion_1", "NOT_MET_AS_WRITTEN: Batch 10 record "
     "recoveries reset it; Batch 11 negative actual and Batch 12 "
     "assumed negative add no proven sub-result, so the reset "
     "clock is running but one batch pair does not fire it"),
    ("criterion_2", "NOT_MET: pack unposted; conditional seat 115 "
     "makes it post-ready; posting is the owner decision and the "
     "single highest-value action available"),
    ("criterion_3", "NOT_MET_YET: meta lead still formally alive "
     "until seat 121 and pipeline set unreduced; if 121 retires "
     "meta and Batch 13 otherwise closes negative, criterion 3 "
     "comes due at seat 130"),
    ("verdict", "PARK_NOT_TRIGGERED on criteria; owner standing "
     "order to continue until solved OVERRIDES parking in any "
     "case; Batch 13 ranked regardless, with seat 130 as the "
     "named park re-evaluation point"),
]

BATCH13 = [
    (121, "meta operation-triple exhaustion certificate",
     "declare the operation set, print the triple-space size over "
     "the s-to-H pipeline, exhaust it k/d/c, counts exact; "
     "negative retires meta per seat 110 criteria",
     "101/102/105 are named subspaces, not the printed exhaustion "
     "seat 110 requires; this is the final meta seat without Q10b"),
    (122, "c-role residue audit of Batch 12",
     "audit every Batch 12 family for c-role checking; rerun any "
     "unchecked residue c-only; certificate closes c retirement",
     "c retirement conjunct 3 is an obligation, not yet audited; "
     "111 conditional negative alone does not prove coverage"),
    (123, "transcription-diff exploitation or confirmation",
     "verified diffs from 106/113/114 feed bounded core-family "
     "reruns on corrected rows only; no diffs prints a "
     "confirmation certificate strengthening every negative",
     "single-transcription conditional underlies all exact-form "
     "deaths; either outcome changes programme weight"),
    (124, "wap2 z residual axes",
     "layout axes 116 did not cover, count exact, pubkey-recovery "
     "oracle; if z found, derive and check d immediately",
     "z past 76k dead from one source text; wap2 residuals are "
     "the only unspent source; P6 falsifier"),
    (125, "author pack posting decision pack",
     "one-page owner decision: short Q4/Q10b/Q11 wording from "
     "115, posting cost/benefit, park-criterion-2 consequence; "
     "does not post",
     "pack has never been posted; Q10b/Q11 now decide two dying "
     "leads; owner action, prepared to one step"),
    (126, "cross-arm equivalence class-key residual",
     "153-class and 129-class keys in this seat cross-arm offset "
     "construction, gated on seat 120 match census showing "
     "non-trivial match density; else no-signal certificate",
     "120 tests tone/gender keys only; class keys are the named "
     "residual, gated so it cannot become grinding"),
    (127, "P1 construction simulation v2",
     "simulate subset-rejection author scripts with meta/c dead; "
     "measure H/s fingerprints per script variant; rank which "
     "elsewhere locations remain script-plausible",
     "P1 elsewhere clause is least falsifiable; simulation is "
     "the only seat type that can shrink it without a hit"),
    (128, "second-channel inventory closure audit",
     "audit PNG/PGP/coin/r-hash160 channels against dead list; "
     "any unspent bounded form named and tested, else closure "
     "certificate for P6 channel hunting",
     "P6 channels keep dying piecemeal; an inventory prevents "
     "both re-grinds and missed forms"),
    (129, "grey/coin/name signal-gated residuals",
     "only if 117/118/119 censuses beat their controls at "
     "pre-registered thresholds, bounded scalar follow-up k/d/c; "
     "else no-signal certificate",
     "measurement seats must not spawn role hunting without "
     "signal; gate stated before results are known here"),
    (130, "synthesis and Batch 14 ranking",
     "role re-audit, meta/c rulings finalised, park criterion 3 "
     "re-evaluated as named at seat 120, Batch 14 ranked",
     "synthesis seats 030-120 each re-tested the verdict; 130 is "
     "where park first can fire on criteria"),
]

DEAD_NOT_PROPOSED = [
    "meta English decoding and further meta parameter grids "
    "(019/101/102/105 dead; 121 exhaustion is the only meta seat)",
    "c-specific stream hunts beyond 111/122 (103/104 dead; c "
    "continues as standard oracle role, not a lead)",
    "element-role hunting for headline/date/coin/cracking face; "
    "arm assembly, pairing, transpose, prime-residue, gap and "
    "second-difference re-grids (all dead, ANALYSIS.md)",
    "Kangaroo/DLP, hash grinding, contiguous low-byte windows, "
    "sel9 unnamed transforms, tone-mean re-tests",
]


def synthesis_pack():
    assert len(CONDITIONAL_LANES) == 9
    for lane in CONDITIONAL_LANES:
        assert lane
        print("conditional_lane_111_119 %s" % lane)
    print("conditional_on_111_119_negative=True live_lead_preempts=True")
    counts = {}
    for name, status, delta in ROLE_TABLE:
        assert name and status and delta
        counts[status] = counts.get(status, 0) + 1
        print("role element=%s status=%s" % (name, status))
    assert len(ROLE_TABLE) == 15
    unassigned = [r[0] for r in ROLE_TABLE
                  if r[1] == "UNASSIGNED_STRICT"]
    assert unassigned == ["headline_market_sentence",
                          "date_2026_06_05", "coin", "cracking_face"]
    print("role_counts=%s elements=%d unassigned=%s"
          % (sorted(counts.items()), len(ROLE_TABLE),
             ",".join(unassigned)))
    print("verdict_strict_no_useless=FALSIFIED_CONDITIONAL "
          "unassigned=4_of_15 meta=CONTINUE_ONE_SEAT "
          "c=RETIRED_AS_LEAD_CONDITIONAL")
    assert [c[0] for c in CRITERIA_APPLICATION] == [
        "meta_confirmed", "meta_retired", "meta_ruling",
        "c_confirmed", "c_retired", "c_ruling"]
    for key, text in CRITERIA_APPLICATION:
        assert text
        print("criteria_application %s=%s" % (key, text))
    assert [q[0] for q in AUTHOR_PACK] == [
        "Q1_coin", "Q2_headline_date", "Q3_cracking_face",
        "Q4_signed_bytes", "Q5_arm_b", "Q6_point_h", "Q7_k_d_or_c",
        "Q8_normalization", "Q9_shuffle_rotate", "Q10_third_one",
        "Q10b_three_steps", "Q11_c_endorsement"]
    answered = [q[0] for q in AUTHOR_PACK
                if q[2].startswith("ANSWERED_BY_RECORD")]
    assert answered == ["Q10_third_one"]
    print("author_pack entries=12 answered_by_record=1 posted=0")
    assert [p[0] for p in PIPELINES] == [1, 2, 3]
    assert PIPELINES[1][1].startswith("P6")
    assert PIPELINES[2][1].startswith("P5")
    for rank, name, basis, falsifier in PIPELINES:
        assert basis and falsifier
        print("pipeline rank=%d name=%s" % (rank, name))
    print("pipeline_order=P1,P6,P5 secret_roles=k,d,c_standard")
    assert len(PARK_EVAL) == 4
    for key, verdict in PARK_EVAL:
        assert verdict
        print("park_eval %s=%s" % (key, verdict))
    print("standing_order_overrides_park=True programme_continues=True")
    assert [s[0] for s in BATCH13] == list(range(121, 131))
    for seat, title, deliverable, survives in BATCH13:
        assert title and deliverable and survives
        print("batch13 seat=%03d title=%s" % (seat, title))
    for line in DEAD_NOT_PROPOSED:
        print("not_proposed %s" % line)


STATS = {}
SEEN = set()
HITS = 0
MULS = 0
R_POINT = None
Q_POINT = None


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
    MULS += 2
    point = oracle.mul_jac(value)
    is_k = point is not None and (point[0] % N) == R_REAL
    is_d = point is not None and oracle.compress(point) == oracle.TARGET_PUBKEY
    c_point = oracle.mul_jac(value, R_POINT)
    is_c = c_point is not None and c_point == Q_POINT
    for role, flag in (("k", is_k), ("d", is_d), ("c", is_c)):
        if flag:
            hits += 1
            HITS += 1
            print("HIT family=%s role=%s" % (family, role))
    STATS[family] = (gen, uniq, hits)


def key_tone_stripped(row):
    return tuple(cp for cp in row[2]
                 if cp not in TONES and cp != 0xFE0F)


def key_gender_neutral(row):
    drop = TONES + (0xFE0F, 0x200D, 0x2640, 0x2642)
    return tuple(cp for cp in row[2] if cp not in drop)


def cross_stream(src, dst, key_fn, encoding):
    # Nearest equivalent in dst by arm-step distance; ties to the
    # lower dst index. Signed: offset+128, sentinel 0. Absolute:
    # abs(offset), sentinel 255 (unreachable as a real abs value
    # when both arms have 128 rows; asserted by range below).
    dst_by_key = {}
    for j, row in enumerate(dst):
        dst_by_key.setdefault(key_fn(row), []).append(j)
    out = []
    matched = 0
    for i, row in enumerate(src):
        cands = dst_by_key.get(key_fn(row), [])
        if cands:
            matched += 1
            j = min(cands, key=lambda t: (abs(t - i), t))
            offset = j - i
            assert -127 <= offset <= 127
            if encoding == "signed":
                out.append(offset + 128)
            else:
                out.append(abs(offset))
        else:
            out.append(0 if encoding == "signed" else 255)
    return bytes(out), matched


def family_cross_arm_offsets():
    assert len(ARM_A) == 128 and len(ARM_B) == 128
    # Synthetic controls: known nearest offsets, tie-break, sentinel.
    src = [(0, "A", [10], ""), (0, "A", [20], ""),
           (0, "A", [30], ""), (0, "A", [40], "")]
    dst = [(0, "B", [99], ""), (0, "B", [20], ""),
           (0, "B", [10], ""), (0, "B", [10], "")]
    stream, matched = cross_stream(src, dst, lambda r: r[2][0],
                                   "signed")
    # 10->nearest j=2 offset+2; 20->j=1 offset0; 30,40 no match.
    assert list(stream) == [130, 128, 0, 0]
    assert matched == 2
    stream_abs, matched_abs = cross_stream(src, dst,
                                           lambda r: r[2][0], "abs")
    assert list(stream_abs) == [2, 0, 255, 255]
    assert matched_abs == 2
    print("cross_arm_controls_ok=True")
    key_forms = (("tone_stripped", key_tone_stripped),
                 ("gender_neutral", key_gender_neutral))
    directions = (("AtoB", ARM_A, ARM_B), ("BtoA", ARM_B, ARM_A))
    for key_name, key_fn in key_forms:
        for dir_name, src_rows, dst_rows in directions:
            for encoding in ("signed", "abs"):
                family = "xarm_%s_%s_%s" % (key_name, dir_name,
                                            encoding)
                stream, matched = cross_stream(src_rows, dst_rows,
                                               key_fn, encoding)
                assert len(stream) == 128
                # Census printed, never guessed-asserted.
                print("xarm_census family=%s matched=%d unmatched=%d"
                      % (family, matched, 128 - matched))
                for start in range(len(stream) - 31):
                    body = stream[start:start + 32]
                    assert len(body) == 32
                    check(family, int.from_bytes(body, "big"))
                    check(family, int.from_bytes(body, "little"))


def main():
    global R_POINT, Q_POINT
    started = time.time()
    R_POINT, Q_POINT = anchors()
    synthesis_pack()
    family_cross_arm_offsets()
    total_gen = 0
    total_uniq = 0
    for family in sorted(STATS):
        gen, uniq, hits = STATS[family]
        total_gen += gen
        total_uniq += uniq
        print("family=%s generated=%d unique=%d hits=%d"
              % (family, gen, uniq, hits))
    # Exact: 8 families x 97 windows x 2 byte orders = 1,552.
    assert len(STATS) == 8
    for family in STATS:
        assert STATS[family][0] == 194, family
    assert total_gen == 1552
    assert total_uniq <= total_gen
    assert total_uniq < 15000
    assert MULS == 2 * total_uniq
    print("total_generated=%d total_unique=%d oracle_muls=%d hits=%d "
          "elapsed=%.2fs" % (total_gen, total_uniq, MULS, HITS,
                             time.time() - started))
    if HITS:
        print("HIT")
    else:
        print("hits=0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
