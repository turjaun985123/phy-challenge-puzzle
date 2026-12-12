#!/usr/bin/env python3
"""Seat 140 synthesis + Batch 15 ranking (Batch 14).

Batch 13 is closed in ANALYSIS.md (CI 48898206923 green, head
646ad8f, 91,898 generated / 41,266 unique scalar checks, key
hits=0): meta RETIRED as steps-exhausted (121, declared 25-op
set, triple space exhausted), z-uniqueness certificate (124,
exactly one recovering variant within axes a-k), z-exploitation
algebra dead (122), transcription-diff reruns dead (123),
cross-arm class-key dead (126), P1 simulation v2 dead (127),
second-channel residuals dead (128), NO_SIGNAL_CERTIFICATE for
grey/coin/name (129), exact-z selection/algebra dead (130).
Author pack (125): 12 entries / 10 live, Q4 and Q10 answered by
record, short post Q10b+Q11, defer-after-121, NOT posted.
Unassigned 2/15 (coin, cracking face); pipelines P1 > P5 > P6-d;
park not triggered, standing order overrides.

Batch 14 seats 131-139 are parallel work NOT in this tree at
HEAD 28cc746, on seat 130's named lanes: 131 transcription
truth execution, 132 P1 elsewhere simulation v3 with exact z,
133 exact-z selection expansion (gated named forms), 134
alternate-transcription core rerun, 135 author pack short
posting pack, 136 coin/cracking-face disposition certificate,
137 arm-B correspondence closure certificate, 138
construction-order algebra with exact z, 139 image-channel
gated residual. Every statement here is conditional on 131-139
closing negative; any live lead pre-empts this synthesis and
the Batch 15 ranking.

Meta final ruling post-121: RETIRED as steps-exhausted, actual
(not conditional, not bait). Scope is the declared 25-op set /
surfaces / assemblies of seat 121; revival requires an operation
outside that set or an author Q10b answer. C stays retired as a
lead; k/d/c remains the standard oracle at no seat cost.

Park re-evaluated at the point seat 130 named (this seat):
criterion 1 clock restarted at Batch 12 (116 proven sub-result),
so Batches 13 + 14-conditional are two negative batches;
criterion 2 unmet (pack unposted, 125/135); criterion 3 due but
not cleanly met -- the pipeline/lead set DID reduce in Batch 13
actual (meta retired) and would reduce further under 136/137
conditional, so the no-reduction conjunct fails. Park not
triggered on criteria; the owner standing order to continue
until solved overrides parking regardless. Next re-evaluation
seat 150, with pre-registered trigger conditions in FINDINGS.

New bounded family, not in the dead list: joint arm-bit + index
exact-z selection. Seat 130 tested z bytes as full positions or
fixed-arm indices (armA_mod128, armB_div2, ...); seat 133's
gated expansion names z offsets from sel9, z-selected class ids
and 16-bit z pairs. Neither tests a z byte split into an arm
choice plus a within-arm index -- the literal analogue of the
proven s-byte parity -> arm A structure (all 9 s bytes odd, all
sel9 rows arm A). Grid: 2 byte sources (z, reversed z) x 4
joint scopes (high-bit arm + low-7 index, swapped; parity arm
+ byte//2 index, swapped) x 7 byte picks x 2 orders x 2 byte
orders = 224 generated. Exact z was unknown before seat 116,
so no seat before 130 could test any z form, and 130/133 do
not name these scopes.

Every unique candidate checked as k (x(kG) mod n == r), d
(compress(kG) == target) and c (c*R == Q). A hit prints HIT +
family + role only, never the scalar, never a WIF.
Deterministic, pure stdlib, exit 0 on clean negative. No local
execution (CI-only law); counts exact by construction.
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
SEP = "=" * 17


def exact_signed_text():
    # Seat 116 construction, variant joins=1222 trail=0, as
    # re-derived and CI-proven by seat 130.
    base = oracle.SIGNED_TEXT
    assert base.count("would allow online ") == 1
    i = base.index("would allow online ")
    p0 = base[:i + len("would allow online")]
    rest = base[i + len("would allow online "):]
    assert rest.count("minimal structure. ") == 1
    j = rest.index("minimal structure. ")
    p1 = rest[:j + len("minimal structure.")]
    rest2 = rest[j + len("minimal structure. "):]
    assert rest2.startswith(SEP + " ")
    rest3 = rest2[len(SEP) + 1:]
    assert rest3.count("since 2022 ") == 1
    k = rest3.index("since 2022 ")
    head = rest3[:k + len("since 2022")]
    tail = rest3[k + len("since 2022 "):]
    assert p0.endswith("online") and p1.startswith("payments")
    assert head.startswith("The kTimesG 2026/06/05 Bitcoin")
    assert tail.startswith("looks bad") and tail.endswith("no hashing.")
    text = p0 + "\n" + p1 + "\n\n" + SEP + "\n\n" + head + "\n\n" + tail
    assert " ".join(text.split()) == base
    assert text.count("\n\n") == 3
    assert text.count("\n") == 7
    assert not text.endswith("\n")
    assert ("\n\n" + SEP + "\n\n") in text
    assert "online\npayments" in text
    assert "online\n\npayments" not in text
    return text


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
    # Exact-z recovery via the seat 116 construction (joins=1222).
    text = exact_signed_text()
    assert oracle.recover_pubkey(text) == oracle.TARGET_PUBKEY
    z = oracle.message_z(text)
    assert 0 < z < 2 ** 256
    print("exact_z_recovered=True joins=1222 trail=0 recid=0 "
          "text_len=%d" % len(text))
    # Batch 13 closure anchors, exact strings from ANALYSIS.md.
    for needle in ("Batch 13 results (CI run 48898206923, green, "
                   "head 646ad8f",
                   "91,898 generated / 41,266 unique",
                   "Meta RETIRED as steps-exhausted (121):",
                   "triple space 15,625 + typed 6,760 = 22,385 "
                   "generated / 9,249",
                   "**z-uniqueness certificate (124):** 5,323 generated "
                   "/ 5,243 unique",
                   "known_hit=1, equiv_distinct=0, new_hits=0,",
                   "z-exploitation algebra cross-role/affine/pair/",
                   "transcription-diff reruns (123: 38,054/9,656",
                   "cross-arm 153/129 class-key gated pass",
                   "P1 sim v2 rest-of-arm-A + neighbour shifts",
                   "second-channel residuals",
                   "exact-z\n  selection/algebra (130: 352/184)",
                   "NO_SIGNAL_CERTIFICATE, 9 channels,",
                   "**Author pack (125):** Q4 answered by record (116) "
                   "beside Q10;",
                   "12 entries / 10 live, short post = Q10b+Q11, "
                   "defer-after-121",
                   "unassigned 4/15 -> 2/15 (coin, cracking",
                   "P1 > P5 > P6-d, park not triggered (standing "
                   "order overrides)",
                   "Batch 14 ranking in experiments/130 FINDINGS."):
        assert needle in analysis, needle
    for needle in ("The third one helps as well.",
                   "This phrase provides two clues right away",
                   "This is a hint.",
                   "c=d/k, test c*R==Q"):
        assert needle in hints, needle
    print("anchor_ok=True sel=%s batch13_closed=True meta_words=6,8,3"
          % ",".join(str(p) for p in SEL))
    return r_point, q_point, z


CONDITIONAL_LANES = [
    "131 transcription truth execution (113 sheet verdicts or 106 "
    "template contract rerun)",
    "132 P1 elsewhere simulation v3 with exact z fixed first",
    "133 exact-z selection expansion, gated named forms only "
    "(sel9 offsets, class ids, 16-bit pairs)",
    "134 alternate-transcription core rerun on 114 as-published rows",
    "135 author pack short posting pack (does not post)",
    "136 coin and cracking-face disposition certificate",
    "137 arm-B correspondence closure certificate (P5 falsifier)",
    "138 construction-order algebra with exact z, beyond c",
    "139 image-channel gated residual (129 gates govern)",
]

ROLE_TABLE = [
    ("headline_market_sentence", "Z_ASSIGNED",
     "proven verbatim in signed bytes (116); z now unique in scope "
     "(124); inclusion assigned, content purpose open -- weak "
     "assignment"),
    ("headline_tail_no_loose_ends_no_hashing", "POINTER",
     "z-assigned verbatim; meta home retired actual (121), c "
     "retired actual; pointer now reads as construction claim, "
     "not a named extraction"),
    ("date_2026_06_05", "Z_ASSIGNED",
     "proven verbatim in signed bytes (116); content purpose open"),
    ("separator_17_equals", "Z_ASSIGNED",
     "blank-line-flanked in signed bytes (116); 17 = meta letter "
     "count is coincidence post-121 unless author says otherwise"),
    ("extra_LF", "ASSIGNED_RESOLVED",
     "exactly pinned (116) and z unique in scope (124); closed"),
    ("coin", "UNASSIGNED_STRICT",
     "NO_SIGNAL_CERTIFICATE (129 actual); disposition conditional "
     "on 136 -- measurement assigns or flavour certificate closes"),
    ("pgp_period_LF", "POINTER",
     "unchanged; exact z known and unique does not spend it; "
     "second-channel residuals dead (128 actual)"),
    ("this_is_a_hint", "POINTER_C_RETIRED",
     "c dead actual (103/104/111), 122 audit dead actual; Q11 "
     "unanswered is the only revival route"),
    ("cracking_face", "UNASSIGNED_STRICT",
     "grey/name gates no-signal (129 actual); template gate "
     "invalid (106); disposition conditional on 136"),
    ("shuffle_rotate", "POINTER_PROCESS",
     "meta home retired actual (121); surviving reading is "
     "process pointer -- shuffle = subset sampling, rotate = "
     "spiral arms under P1; not payload, hence not strict-"
     "unassigned; Q9 unanswered"),
    ("skin_tones", "ASSIGNED",
     "load-bearing (003); diff reruns dead (123 actual), sel9/"
     "arm-A survive 114; truth execution conditional on 131"),
    ("count_256", "ASSIGNED",
     "114 same-author 246/256; 123 dead actual; single-"
     "transcription conditional weakened, not removed; 131/134 "
     "conditional"),
    ("arm_structure", "ASSIGNED",
     "class-key dead actual (126); arm B unproven as data; "
     "closure conditional on 137 (P5 falsifier)"),
    ("point_H", "ASSIGNED",
     "checkpoint stands; H-operation and z-algebra dead actual "
     "(122/130); FE0F row-171 standardisation noted (114)"),
    ("s_byte_order", "EXPLAINED_TRACE",
     "sampling-order trace under P1; meta re-readings exhausted "
     "actual (121) -- final word unless Q10b"),
]

CRITERIA_APPLICATION = [
    ("meta_confirmed", "NOT_MET actual: no hit in 101/102/105/112 "
     "and none in the 121 exhaustion certificate"),
    ("meta_retired", "MET_ACTUAL post-121: declared 25-op set, "
     "triple space 15,625 + typed 6,760 exhausted, k/d/c hits=0; "
     "scope is declared ops/surfaces/assemblies only"),
    ("meta_ruling", "RETIRED_STEPS_EXHAUSTED_FINAL: not bait -- "
     "the three step-clues reading (091) was real, the steps are "
     "not in the declared space; no further meta seat without an "
     "operation outside the 121 set or author Q10b"),
    ("c_confirmed", "NOT_MET: no c hit 103/104/111, 122 audit "
     "dead actual; Q11 unanswered"),
    ("c_retired", "MET_ACTUAL, unchanged since seat 120"),
    ("c_ruling", "RETIRED_AS_LEAD_ACTUAL: standard k/d/c oracle "
     "henceforth; Q11 yes is the only resurrection route"),
]

AUTHOR_PACK = [
    ("Q1_coin", "coin role", "UNPOSTED; no-signal (129), 136 cond"),
    ("Q2_headline_date", "payload vs flavour",
     "UNPOSTED; z-assigned, purpose open"),
    ("Q3_cracking_face", "referent", "UNPOSTED; 136 conditional"),
    ("Q4_signed_bytes", "exact z",
     "ANSWERED_BY_RECORD seat 116; z unique in scope (124)"),
    ("Q5_arm_b", "P1 vs P5", "UNPOSTED; 137 conditional closure"),
    ("Q6_point_h", "H checkpoint intent", "UNPOSTED"),
    ("Q7_k_d_or_c", "which unknown is encoded",
     "UNPOSTED; c retired, k-or-d remains"),
    ("Q8_normalization", "equivalence relation", "UNPOSTED"),
    ("Q9_shuffle_rotate", "referent",
     "UNPOSTED; meta home retired, process reading survives"),
    ("Q10_third_one", "third-one referent",
     "ANSWERED_BY_RECORD seat 091; retired"),
    ("Q10b_three_steps", "which three steps",
     "UNPOSTED; sole meta revival route post-121"),
    ("Q11_c_endorsement", "does This-is-a-hint endorse c",
     "UNPOSTED; sole c revival route"),
]

PIPELINES = [
    (1, "P1_subset_rejection_H_checkpoint_k_elsewhere",
     "lead, unchanged order; meta overlay retired actual (121), "
     "exact z known and unique (116/124) so a k hit completes "
     "the solve by algebra; elsewhere still least falsifiable; "
     "132 conditional ranks script-plausible elsewhere locations",
     "extraction needing arm-B data, ground-truth proof sel9 "
     "rows wrong (131 conditional), or 132 naming no elsewhere "
     "location that survives its own fingerprint rates"),
    (2, "P5_armA_assembly_armB_filler_or_second",
     "class-key dead actual (126) removes its last named arm-B "
     "correspondence candidate; survives only pending 137 "
     "conditional closure certificate",
     "137 negative certifies no named arm correspondence "
     "remains; P5 then collapses into P1 with arm-A elsewhere "
     "and Batch 15 must not re-rank it as separate"),
    (3, "P6d_second_channel_encodes_d",
     "second-channel residuals dead actual (128), no-signal "
     "certificate actual (129); d-form only, necessity long dead",
     "139 conditional gated residual negative closes channel "
     "hunting; a d hit anywhere would revive it"),
]

PARK_EVAL = [
    ("criterion_1", "TWO_NEGATIVE_BATCHES_SINCE_RESET: clock "
     "reset Batch 12 (116); Batch 13 actual negative, Batch 14 "
     "conditional negative -- but Batch 13 carried proven "
     "certificates (121 exhaustion, 124 uniqueness, 129 "
     "no-signal), not a bare negative"),
    ("criterion_2", "NOT_MET: pack unposted (125 actual defer-"
     "after-121 now spent; 135 conditional prepares short pack); "
     "posting is owner action, silence-after-posting would "
     "satisfy this criterion without parking anything"),
    ("criterion_3", "DUE_HERE_BUT_NOT_CLEANLY_MET: no live lead "
     "remains actual (meta and c retired) -- but the lead/"
     "pipeline set DID reduce in Batch 13 actual (meta retired) "
     "and would reduce further under 136/137 conditional, so "
     "the no-reduction conjunct fails on actuals"),
    ("verdict", "PARK_NOT_TRIGGERED on criteria as written; "
     "owner standing order to continue until solved OVERRIDES "
     "parking regardless; Batch 15 ranked, next park "
     "re-evaluation seat 150 under pre-registered triggers: "
     "park criteria met only if Batch 15 closes with no proven "
     "sub-result, no lead/pipeline reduction, AND pack posted "
     "with silence or owner declines posting outright"),
]

BATCH15 = [
    (141, "author pack posting go/no-go, owner decision seat",
     "135 short pack priced post-121/136/137 conditional: Q10b "
     "and Q11 are now sole revival routes for retired leads, "
     "Q5/Q7/Q9 decide pipeline shape; one-page owner options, "
     "does not post",
     "pack is the only unspent external information source; "
     "125 defer-after-121 condition is now spent actual"),
    (142, "independent transcription, second renderer stack",
     "fresh cell-by-cell transcription via a renderer/font stack "
     "different from 002/114 sources, pre-registered diff "
     "threshold; rerun only sel9/H anchor check on diffs",
     "131 conditional executes the 113 sheet on suspect rows; "
     "a fully independent whole is a different input and the "
     "single-transcription conditional underlies all exact-form "
     "deaths"),
    (143, "P1 elsewhere named-location exhaustion",
     "take 132 conditional ranked elsewhere locations in order; "
     "for each, one bounded pre-registered extraction family or "
     "a written infeasibility certificate; no unnamed locations",
     "P1 elsewhere is the lead pipeline's least falsifiable "
     "clause; naming-and-closing is the only way it shrinks"),
    (144, "joint arm-bit selector expansion, gated",
     "only forms outside seat 140 grid: H-body and r joint "
     "arm-bit scopes, z joint scopes with class-id picks; named "
     "list is the gate",
     "140 tests z joint scopes first; expansion only if the "
     "scope class itself is to be closed, not as a re-grid"),
    (145, "construction script archaeology, prior-puzzle transfer v2",
     "published prior-puzzle solution structure (092 script "
     "unobtainable) mapped step-by-step onto Phy artifacts; "
     "each mapped step one bounded family or certificate",
     "author-corpus prior is untested at step level; 049 style "
     "and 092 transfer do not cover the step map"),
    (146, "sel9 complement checkpoint search, bounded",
     "arm-A complement and arm-B rows at sel9-mirrored positions: "
     "9-row subsets whose low bytes form an on-curve point with "
     "no zero byte, pre-registered subset rules only",
     "a second checkpoint is the one P1 variant never certified "
     "absent; mirror/neighbour families dead do not cover "
     "on-curve subset rules"),
    (147, "equivalence normalization ground-truth certificate",
     "author normalization relation pinned from RGI/equivalence "
     "data alone; certify which dead families are normalization-"
     "sensitive and which are not",
     "Q8 unanswered; normalization sensitivity decides whether "
     "142 diffs could revive any dead family"),
    (148, "flavour disposition final certificate",
     "if 136/139 conditional negative: coin, cracking face, "
     "shuffle/rotate, PGP pointer formally retired-as-flavour "
     "with evidence list; strict verdict restated",
     "prevents perpetual role hunting over the last unassigned "
     "and pointer-only elements"),
    (149, "dead-list audit and revival-gate registry",
     "machine-checked registry of every dead family with its "
     "exact scope and named revival condition; grep-asserted "
     "against ANALYSIS.md batch closures",
     "130+ experiments: scope creep and silent re-grids are now "
     "a bigger risk than any single family"),
    (150, "synthesis and Batch 16 ranking",
     "role re-audit, park criteria under seat 140 pre-registered "
     "triggers, Batch 16 ranked or park recommendation stated",
     "150 is the next named park point; triggers were fixed in "
     "advance so the verdict cannot drift"),
]

DEAD_NOT_PROPOSED = [
    "meta seats in any form inside the 121 declared op set; "
    "c-specific hunts (c is standard oracle only)",
    "signed-text/z layout hunting (116 exact, 124 unique in scope)",
    "exact-z selection/algebra re-grids of 130/133 forms; joint "
    "arm-bit scopes beyond the 144 gated named list",
    "arm assembly/pairing/transpose/prime/gap/second-difference "
    "re-grids, contiguous low-byte windows, unnamed sel9 transforms",
    "grey/coin/name scalar grinding without a fired gate (129 "
    "no-signal certificate governs)",
    "Kangaroo/DLP, hash grinding",
]


def synthesis_pack():
    assert len(CONDITIONAL_LANES) == 9
    for lane in CONDITIONAL_LANES:
        assert lane
        print("conditional_lane_131_139 %s" % lane)
    print("conditional_on_131_139_negative=True live_lead_preempts=True")
    counts = {}
    for name, status, delta in ROLE_TABLE:
        assert name and status and delta
        counts[status] = counts.get(status, 0) + 1
        print("role element=%s status=%s" % (name, status))
    assert len(ROLE_TABLE) == 15
    unassigned = [r[0] for r in ROLE_TABLE
                  if r[1] == "UNASSIGNED_STRICT"]
    assert unassigned == ["coin", "cracking_face"]
    z_assigned = [r[0] for r in ROLE_TABLE if r[1] == "Z_ASSIGNED"]
    assert z_assigned == ["headline_market_sentence",
                          "date_2026_06_05", "separator_17_equals"]
    print("role_counts=%s elements=%d unassigned=%s z_assigned=%s"
          % (sorted(counts.items()), len(ROLE_TABLE),
             ",".join(unassigned), ",".join(z_assigned)))
    print("verdict_strict_no_useless=FALSIFIED_CONDITIONAL "
          "unassigned=2_of_15 meta=RETIRED_STEPS_EXHAUSTED_ACTUAL "
          "c=RETIRED_AS_LEAD_ACTUAL exact_z=KNOWN_UNIQUE_IN_SCOPE")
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
    assert answered == ["Q4_signed_bytes", "Q10_third_one"]
    print("author_pack entries=12 answered_by_record=2 live=10 posted=0")
    assert [p[0] for p in PIPELINES] == [1, 2, 3]
    assert PIPELINES[1][1].startswith("P5")
    assert PIPELINES[2][1].startswith("P6d")
    for rank, name, basis, falsifier in PIPELINES:
        assert basis and falsifier
        print("pipeline rank=%d name=%s" % (rank, name))
    print("pipeline_order=P1,P5,P6d p6z=DEAD secret_roles=k,d,c_standard")
    assert len(PARK_EVAL) == 4
    for key, verdict in PARK_EVAL:
        assert verdict
        print("park_eval %s=%s" % (key, verdict))
    print("standing_order_overrides_park=True programme_continues=True")
    assert [s[0] for s in BATCH15] == list(range(141, 151))
    for seat, title, deliverable, survives in BATCH15:
        assert title and deliverable and survives
        print("batch15 seat=%03d title=%s" % (seat, title))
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


def pick_first(row):
    return row[2][0] & 0xFF


def pick_last(row):
    return row[2][-1] & 0xFF


def pick_second(row):
    return row[2][1] & 0xFF if len(row[2]) > 1 else row[2][0] & 0xFF


def pick_sum(row):
    return sum(cp & 0xFF for cp in row[2]) & 0xFF


def pick_xor(row):
    out = 0
    for cp in row[2]:
        out ^= cp & 0xFF
    return out


def pick_name_len(row):
    return len(row[3]) & 0xFF


def pick_tone(row):
    for cp in row[2]:
        if cp in TONES:
            return cp - 0x1F3FB + 1
    return 0


def joint_scope_row(scope, byte):
    # One byte = arm choice + within-arm index (128 rows per arm).
    if scope == "armbit_hi":
        return ARM_B[byte & 127] if byte >= 128 else ARM_A[byte & 127]
    if scope == "armbit_hi_swap":
        return ARM_A[byte & 127] if byte >= 128 else ARM_B[byte & 127]
    if scope == "armbit_parity":
        return ARM_B[byte // 2] if byte % 2 == 1 else ARM_A[byte // 2]
    assert scope == "armbit_parity_swap"
    # Odd byte -> arm A: the proven s-byte parity structure.
    return ARM_A[byte // 2] if byte % 2 == 1 else ARM_B[byte // 2]


def family_joint_arm_z(z):
    # Synthetic controls: joint scope mapping at boundaries.
    assert joint_scope_row("armbit_hi", 0) is ARM_A[0]
    assert joint_scope_row("armbit_hi", 127) is ARM_A[127]
    assert joint_scope_row("armbit_hi", 128) is ARM_B[0]
    assert joint_scope_row("armbit_hi", 255) is ARM_B[127]
    assert joint_scope_row("armbit_hi_swap", 0) is ARM_B[0]
    assert joint_scope_row("armbit_hi_swap", 255) is ARM_A[127]
    assert joint_scope_row("armbit_parity", 0) is ARM_A[0]
    assert joint_scope_row("armbit_parity", 1) is ARM_B[0]
    assert joint_scope_row("armbit_parity", 254) is ARM_A[127]
    assert joint_scope_row("armbit_parity", 255) is ARM_B[127]
    assert joint_scope_row("armbit_parity_swap", 1) is ARM_A[0]
    assert joint_scope_row("armbit_parity_swap", 255) is ARM_A[127]
    assert joint_scope_row("armbit_parity_swap", 254) is ARM_B[127]
    fake = (0, "A", [0x1F600, 0x1F3FD, 0x200D], "abcde")
    assert pick_first(fake) == 0x00
    assert pick_last(fake) == 0x0D
    assert pick_second(fake) == 0xFD
    assert pick_sum(fake) == (0x00 + 0xFD + 0x0D) & 0xFF
    assert pick_xor(fake) == (0x00 ^ 0xFD ^ 0x0D)
    assert pick_name_len(fake) == 5
    assert pick_tone(fake) == 3
    assert pick_tone((0, "A", [0x1F600], "x")) == 0
    print("joint_arm_z_controls_ok=True")
    z_bytes = z.to_bytes(32, "big")
    assert len(z_bytes) == 32
    sources = (("z", z_bytes), ("zrev", z_bytes[::-1]))
    scopes = ("armbit_hi", "armbit_hi_swap",
              "armbit_parity", "armbit_parity_swap")
    picks = (("first", pick_first), ("last", pick_last),
             ("second", pick_second), ("sum", pick_sum),
             ("xor", pick_xor), ("namelen", pick_name_len),
             ("tone", pick_tone))
    for src_name, src in sources:
        for scope in scopes:
            selected = [joint_scope_row(scope, b) for b in src]
            assert len(selected) == 32
            orders = (("zorder", selected),
                      ("sortedpos",
                       sorted(selected, key=lambda r: r[0])))
            for pick_name, pick_fn in picks:
                for order_name, ordered in orders:
                    body = bytes(pick_fn(r) for r in ordered)
                    assert len(body) == 32
                    family = "zjoint_%s_%s_%s_%s" % (
                        src_name, scope, pick_name, order_name)
                    check(family, int.from_bytes(body, "big"))
                    check(family, int.from_bytes(body, "little"))


def main():
    global R_POINT, Q_POINT
    started = time.time()
    R_POINT, Q_POINT, z = anchors()
    synthesis_pack()
    family_joint_arm_z(z)
    total_gen = 0
    total_uniq = 0
    for family in sorted(STATS):
        gen, uniq, hits = STATS[family]
        total_gen += gen
        total_uniq += uniq
        print("family=%s generated=%d unique=%d hits=%d"
              % (family, gen, uniq, hits))
    # Exact: 2 sources x 4 joint scopes x 7 picks x 2 orders x 2
    # byte orders = 224 generated in 112 families of 2.
    assert len(STATS) == 112
    for family in STATS:
        assert family.startswith("zjoint_"), family
        assert STATS[family][0] == 2, family
    assert total_gen == 224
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
