#!/usr/bin/env python3
"""Seat 150 synthesis + Batch 16 ranking (Batch 15).

Batch 14 is closed in ANALYSIS.md (CI 48918456867 green, head
e5e4a6c, 33,198 generated / 27,058 unique scalar checks, key
hits=0, all 140 experiments ran): transcription truth still NOT
established (131, template gate invalid, glyph_claims=0); coin +
cracking face RETIRE_AS_FLAVOUR_BOTH (136, pointer readings not
retired); arm-B correspondence closure (137, P5 falsifier
discharged); P1 sim v3 (132), exact-z selection expansion (133,
z-selection lane closes with 130), alternate-transcription core
rerun (134), construction-order algebra (138), joint arm-bit z
selection (140: 224/112) all dead; image-channel NO_GATE_
CERTIFICATE (139); author short pack Q10b/Q11/Q7/Q5 post-ready,
NOT posted (135); synthesis (140) meta RETIRED_STEPS_EXHAUSTED
final, c retired, park NOT triggered, park re-eval seat 150
pre-registered.

Batch 15 seats 141-149 are parallel work NOT in this tree at
HEAD d669688, on seat 140's named lanes: 141 author pack posting
go/no-go, 142 independent transcription second renderer stack,
143 P1 elsewhere named-location exhaustion, 144 joint arm-bit
selector expansion gated, 145 construction script archaeology
prior-puzzle transfer v2, 146 sel9 complement checkpoint search,
147 equivalence normalization ground-truth certificate, 148
flavour disposition final certificate, 149 dead-list audit and
revival-gate registry. Every statement here is conditional on
141-149 closing negative; any live lead pre-empts this synthesis
and the Batch 16 ranking.

Park verdict under seat 140's pre-registered triggers: park
criteria are met ONLY if Batch 15 closes with (a) no proven
sub-result, (b) no lead/pipeline reduction, AND (c) pack posted
with silence or owner declines posting outright. Under the
designed-negative branch (141-149 deliver their named
certificates/exhaustions and still hit nothing), (a) and (b)
both FAIL -- certificates are proven sub-results and elsewhere/
scope/flavour/registry closure is pipeline reduction -- so the
conjunction fails regardless of (c), which is in any case not
met on actuals (pack NOT posted at HEAD, 135; 141 is a go/no-go
seat that does not post; no owner decline is recorded). Only a
bare-negative Batch 15 (no certificates, no reduction) plus (c)
would meet the criteria, and even then the owner standing order
to continue until solved overrides parking. Park NOT triggered.

New bounded family, not in the dead list: faro-shuffle and
bit-matrix-transpose permutations of the four known 32-byte
quantities (exact z, r, H body, target Q x-coordinate). Exact z
was unknown before seat 116, so no earlier seat could permute
its bytes/bits; 122 tested z affine/boundary algebra, 130/133/
140 tested z as a row selector, 138 tested construction-order
algebra -- none permutes the quantity itself. Riffle deaths
(004/014/102/121) are arm/stream riffles and meta-surface ops;
matrix transpose (094) is draw-order rectangle reads; bit
planes (026/031) are stream/cell planes. Seat 144's gated
expansion is joint arm-bit selection, a different construction.
Grid: 4 sources x 15 transforms (faro-out iterations 1-4,
faro-in iterations 1-9, bit-transpose 32x8, bit-transpose
8x32 inverse) x 2 byte orders = 120 generated in 60 families
of 2. Motivation is the shuffle pointer only; prior is weak
and stated as such in FINDINGS.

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
SEP = "=" * 17


def exact_signed_text():
    # Seat 116 construction, variant joins=1222 trail=0, as
    # re-derived and CI-proven by seats 130/140.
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
    # Batch 14 closure anchors, exact strings from ANALYSIS.md.
    for needle in ("Batch 14 results (CI run 48918456867, green, "
                   "head e5e4a6c;",
                   "all 140 experiments ran)",
                   "**Key hits: 0. Still UNSOLVED.** 33,198 generated "
                   "/ 27,058 unique",
                   "**Transcription truth still NOT established "
                   "(131):** template gate",
                   "glyph_claims=0, generated=0.",
                   "sel9 diff only row 171 stands.",
                   "**Coin + cracking face RETIRE_AS_FLAVOUR_BOTH "
                   "(136):**",
                   "556 generated / 394 unique hits=0;",
                   "Pointer readings not retired.",
                   "**Arm-B correspondence closure (137):** residuals "
                   "15,222",
                   "generated / 11,510 unique hits=0;",
                   "P5 falsifier discharged, P1 elsewhere cannot",
                   "P1 sim v3 rest windows/fold/stride/segment/",
                   "exact-z selection expansion (133: 1,136/698",
                   "alternate-transcription core rerun",
                   "(134: 1,294/1,126, author sel9 body 31 bytes not H)",
                   "construction-order algebra (138: 12,312 equations, "
                   "12,338",
                   "joint arm-bit z selection",
                   "(140: 224/112)",
                   "covered 252/256, 6 channels gated=0, "
                   "NO_GATE_CERTIFICATE,",
                   "author short pack Q10b/Q11/Q7/Q5 post-ready,",
                   "generated=0, NOT posted (135).",
                   "**Synthesis (140):** meta RETIRED_STEPS_EXHAUSTED "
                   "final, c retired,",
                   "unassigned 2/15 now flavour-certified conditional "
                   "on 136 actual,",
                   "pipelines P1 > P5 > P6-d (P5 collapses toward P1 "
                   "post-137),",
                   "park NOT triggered (standing order overrides), "
                   "Batch 15 ranking",
                   "in experiments/140 FINDINGS, park re-eval seat 150 "
                   "pre-registered."):
        assert needle in analysis, needle
    for needle in ("The third one helps as well.",
                   "This phrase provides two clues right away",
                   "This is a hint.",
                   "c=d/k, test c*R==Q"):
        assert needle in hints, needle
    print("anchor_ok=True sel=%s batch14_closed=True meta_words=6,8,3"
          % ",".join(str(p) for p in SEL))
    return r_point, q_point, z


CONDITIONAL_LANES = [
    "141 author pack posting go/no-go, owner decision seat "
    "(does not post)",
    "142 independent transcription, second renderer stack",
    "143 P1 elsewhere named-location exhaustion",
    "144 joint arm-bit selector expansion, gated named forms only",
    "145 construction script archaeology, prior-puzzle transfer v2",
    "146 sel9 complement checkpoint search, bounded",
    "147 equivalence normalization ground-truth certificate",
    "148 flavour disposition final certificate",
    "149 dead-list audit and revival-gate registry",
]

ROLE_TABLE = [
    ("headline_market_sentence", "Z_ASSIGNED",
     "verbatim in signed bytes (116), z unique in scope (124); "
     "content purpose open -- weak assignment, unchanged"),
    ("headline_tail_no_loose_ends_no_hashing", "POINTER",
     "z-assigned verbatim; meta/c homes retired actual; "
     "construction claim only, unchanged"),
    ("date_2026_06_05", "Z_ASSIGNED",
     "verbatim in signed bytes (116); purpose open, unchanged"),
    ("separator_17_equals", "Z_ASSIGNED",
     "blank-line-flanked in signed bytes; 17 = meta count is "
     "coincidence post-121, unchanged"),
    ("extra_LF", "ASSIGNED_RESOLVED",
     "pinned (116), uniqueness certified (124); closed"),
    ("coin", "FLAVOUR_CERTIFIED",
     "RETIRE_AS_FLAVOUR_BOTH actual (136): no primary detector, "
     "coin gate fail, coin_generated=0; revival only via author "
     "input or new named signal; 148 conditional restates"),
    ("pgp_period_LF", "POINTER",
     "second-channel residuals dead (128), image-channel "
     "NO_GATE_CERTIFICATE actual (139); pointer unspent"),
    ("this_is_a_hint", "POINTER_C_RETIRED",
     "c dead actual, 122 audit dead; Q11 sole revival, in 135 "
     "short pack, unposted actual"),
    ("cracking_face", "FLAVOUR_CERTIFIED",
     "RETIRE_AS_FLAVOUR_BOTH actual (136): forms 556/394 "
     "hits=0; pointer readings not retired; 148 conditional"),
    ("shuffle_rotate", "POINTER_PROCESS",
     "meta home retired (121); process reading under P1 "
     "survives; pointer readings explicitly not retired (136); "
     "Q9 unanswered"),
    ("skin_tones", "ASSIGNED",
     "load-bearing (003); diff reruns dead (123); truth still "
     "NOT established actual (131), 142 conditional"),
    ("count_256", "ASSIGNED",
     "114 same-author 246/256; alternate core rerun dead "
     "actual (134); single-transcription conditional weakened, "
     "not removed; 142 conditional"),
    ("arm_structure", "ASSIGNED",
     "arm-B correspondence closure actual (137): no named "
     "bounded arm correspondence remains; P5 falsifier "
     "discharged"),
    ("point_H", "ASSIGNED",
     "checkpoint stands; z-algebra/selection dead actual "
     "(122/130/133/140); FE0F row-171 standardisation noted"),
    ("s_byte_order", "EXPLAINED_TRACE",
     "sampling-order trace under P1; meta re-readings exhausted "
     "actual (121); final unless Q10b"),
]

CRITERIA_APPLICATION = [
    ("meta_ruling", "RETIRED_STEPS_EXHAUSTED_FINAL actual (121, "
     "140); no further meta seat without an operation outside "
     "the 121 set or author Q10b"),
    ("c_ruling", "RETIRED_AS_LEAD actual; standard k/d/c oracle "
     "henceforth; Q11 yes is the only resurrection route"),
    ("flavour_ruling", "COIN_AND_CRACKING_FACE_FLAVOUR_CERTIFIED "
     "actual (136); strict-unassigned falls 2/15 to 0/15, but "
     "flavour is admitted useless information, so strict "
     "no-useless-information stays FALSIFIED by 2/15 elements"),
    ("p5_ruling", "P5_COLLAPSED_INTO_P1 actual (137 closure): "
     "arm-A elsewhere is P1, not a separate pipeline; Batch 16 "
     "must not re-rank P5 as separate"),
]

AUTHOR_PACK = [
    ("Q1_coin", "coin role",
     "UNPOSTED; flavour-certified actual (136), narrowed"),
    ("Q2_headline_date", "payload vs flavour",
     "UNPOSTED; z-assigned, purpose open"),
    ("Q3_cracking_face", "referent",
     "UNPOSTED; flavour-certified actual (136), narrowed"),
    ("Q4_signed_bytes", "exact z",
     "ANSWERED_BY_RECORD seat 116; z unique in scope (124)"),
    ("Q5_arm_b", "P1 vs P5",
     "UNPOSTED; in 135 short pack; 137 closure actual narrows "
     "it to author intent only"),
    ("Q6_point_h", "H checkpoint intent", "UNPOSTED"),
    ("Q7_k_d_or_c", "which unknown is encoded",
     "UNPOSTED; in 135 short pack; c retired, k-or-d remains"),
    ("Q8_normalization", "equivalence relation",
     "UNPOSTED; 147 conditional certificate may narrow"),
    ("Q9_shuffle_rotate", "referent",
     "UNPOSTED; process reading survives, pointer not retired"),
    ("Q10_third_one", "third-one referent",
     "ANSWERED_BY_RECORD seat 091; retired"),
    ("Q10b_three_steps", "which three steps",
     "UNPOSTED; in 135 short pack; sole meta revival route"),
    ("Q11_c_endorsement", "does This-is-a-hint endorse c",
     "UNPOSTED; in 135 short pack; sole c revival route"),
]

PIPELINES = [
    (1, "P1_subset_rejection_H_checkpoint_k_elsewhere",
     "lead, sole surviving construction pipeline; P5 collapsed "
     "into it actual (137), so elsewhere now explicitly means "
     "arm-A or off-image, never arm B; exact unique z means a "
     "k hit completes the solve by algebra; 143 conditional "
     "shrinks elsewhere by named-location exhaustion",
     "extraction needing arm-B data, sel9 rows proven wrong "
     "(142 conditional), or 143 certifying every named "
     "elsewhere location infeasible/dead with no successor "
     "location named"),
    (2, "P6d_second_channel_encodes_d",
     "residual second only; second-channel residuals dead "
     "(128), no-signal certificate (129), image-channel "
     "NO_GATE_CERTIFICATE actual (139); survives as a role "
     "possibility for d, not as a channel hunt",
     "a d hit anywhere revives it; it is falsified as a hunt "
     "already -- no Batch 16 seat allocated to channel hunting "
     "without a fired gate or author input"),
]

PARK_EVAL = [
    ("trigger_a_no_proven_subresult",
     "NOT_MET under designed-negative Batch 15 conditional: "
     "146/147/148/149 certificates and 143 exhaustion are "
     "proven sub-results even at hits=0, as 121/124/129 were "
     "in Batch 13; met only in the bare-negative branch where "
     "141-149 deliver no certificate at all"),
    ("trigger_b_no_lead_pipeline_reduction",
     "NOT_MET under designed-negative conditional: 143 "
     "elsewhere shrinkage, 144 scope closure, 146 checkpoint "
     "absence, 148 flavour finality and 149 registry are "
     "lead/pipeline reduction by construction; Batch 14 actual "
     "already reduced the set (136 flavour, 137 P5 collapse)"),
    ("trigger_c_pack_posted_silence_or_declined",
     "NOT_MET on actuals: pack NOT posted at HEAD d669688 "
     "(135 short pack post-ready, generated=0); 141 "
     "conditional is a go/no-go seat that does not post; no "
     "owner decline is recorded in the tree"),
    ("verdict",
     "PARK_NOT_TRIGGERED: the pre-registered conjunction "
     "(a AND b AND c) fails on (a) and (b) under the designed-"
     "negative branch regardless of (c), and fails on (c) on "
     "actuals; only bare-negative Batch 15 plus (c) would meet "
     "the criteria, and the owner standing order to continue "
     "until solved OVERRIDES parking regardless -- park could "
     "only ever be a recommendation to the owner. Batch 16 "
     "ranked; seat 160 re-evaluates under the same (a)(b)(c) "
     "triggers with certificates counting as proven "
     "sub-results, fixed here so the definition cannot drift"),
]

BATCH16 = [
    (151, "author pack posting execution and silence protocol",
     "owner-gated: if 141 conditional says go, final post text "
     "from the 135 short pack plus a pre-registered response-"
     "triage and silence-clock protocol; if owner declines, a "
     "written external-lane closure certificate instead; the "
     "seat itself does not post without the owner word",
     "pack remains the only unspent external information "
     "source and trigger (c) cannot be evaluated until posting "
     "or decline is an actual, not a conditional"),
    (152, "transcription truth unblock execution",
     "execute whichever route 142 conditional leaves open: "
     "derive templates.json under the 106 contract and rerun "
     "the gate unchanged, or complete the 113 human "
     "adjudication sheet with named verdicts; glyph claims "
     "only if the gate passes",
     "131 actual: truth still NOT established, gate invalid; "
     "every exact-form death carries this conditional and it "
     "is now the oldest open gate in the programme"),
    (153, "P1 construction simulation v4, fingerprint fit",
     "generative simulation of author scripts scored against "
     "observed fingerprints (9 odd distinct s bytes, sel9 all "
     "arm A, H no zero byte, arms 128/128); rank elsewhere "
     "locations by fingerprint likelihood, generated=0 scalars",
     "132 simulated named orders and 143 conditional exhausts "
     "named locations; a fingerprint-fit ranking is a "
     "different input -- it can name a successor location "
     "instead of only closing named ones"),
    (154, "second-checkpoint absence certificate, gated",
     "if 146 conditional negative: certify exactly which "
     "9-row subset rules were excluded and run only the "
     "pre-registered gated complement forms 146 names; no "
     "unnamed subset rules",
     "a second checkpoint is the one P1 variant never "
     "certified absent; 146 starts it, this seat closes its "
     "scope so it cannot become a perpetual subset hunt"),
    (155, "known-quantity permutation expansion, gated",
     "only the forms seat 150 names in advance: faro and "
     "bit-transpose permutations of H y-coordinate, Q "
     "y-coordinate, s zero-padded to 32 bytes and hash160 "
     "zero-extended; same transform grid, counts pre-registered",
     "150 tests z/r/H-body/Q-x first; expansion closes the "
     "known-quantity permutation class, it is not a re-grid"),
    (156, "normalization sensitivity exploitation or closure",
     "if 147 conditional certifies any dead family as "
     "normalization-sensitive, rerun only those families "
     "under the certified alternate relation, pre-registered; "
     "if none sensitive, a closure certificate",
     "Q8 unanswered; sensitivity is the only route by which "
     "142 transcription diffs could revive a dead family, so "
     "either branch terminates that question"),
    (157, "prior-puzzle step-map residual or corpus certificate",
     "take only the steps 145 conditional leaves unmapped or "
     "uncertified, one bounded family or certificate each; if "
     "145 closes the whole map, an author-corpus exhaustion "
     "certificate instead",
     "author-corpus prior is untested at step level until 145; "
     "this seat prevents the step map from staying permanently "
     "half-open"),
    (158, "PNG encoder fingerprint re-encode test",
     "re-encode decoded pixels under named encoders/levels "
     "and census chunking, filter choices and zlib header "
     "against the actual file, per the separate-seat route "
     "seat 069 named; generated=0 scalars unless a named "
     "gate fires",
     "069 census stands as fingerprint only; the re-encode "
     "test is the proper encoder test and is transcription-"
     "independent, unlike every emoji-stream family"),
    (159, "dead-list registry v2 and revival audit",
     "149 conditional registry extended with Batch 15/16 "
     "closures, machine-checked against ANALYSIS.md; every "
     "revival condition re-audited for whether its gate has "
     "fired",
     "at 150+ experiments scope creep and silent re-grids "
     "outrank any single family as a risk; the registry only "
     "works if it is maintained"),
    (160, "synthesis and Batch 17 ranking",
     "role re-audit, park verdict under seat 150's fixed "
     "(a)(b)(c) triggers with certificates counting as proven "
     "sub-results, Batch 17 ranked or park recommendation "
     "stated to the owner",
     "triggers and definitions fixed in advance at seat 150; "
     "the verdict cannot drift one batch at a time"),
]

DEAD_NOT_PROPOSED = [
    "meta seats inside the 121 declared op set; c-specific "
    "hunts (c is standard oracle only); P5 as a separate "
    "pipeline (collapsed into P1 actual, 137)",
    "signed-text/z layout hunting (116 exact, 124 unique); "
    "z-selection re-grids of 130/133/140/144 forms",
    "coin/cracking-face measurement or scalar grinding "
    "(flavour-certified actual, 136; revival needs author "
    "input or a new named signal)",
    "arm assembly/pairing/transpose/prime/gap/second-"
    "difference re-grids, contiguous low-byte windows, "
    "unnamed sel9 transforms, unnamed elsewhere locations",
    "grey/coin/name/image-channel grinding without a fired "
    "gate (129 and 139 certificates govern)",
    "Kangaroo/DLP, hash grinding",
]


def synthesis_pack():
    assert len(CONDITIONAL_LANES) == 9
    for lane in CONDITIONAL_LANES:
        assert lane
        print("conditional_lane_141_149 %s" % lane)
    print("conditional_on_141_149_negative=True live_lead_preempts=True")
    counts = {}
    for name, status, delta in ROLE_TABLE:
        assert name and status and delta
        counts[status] = counts.get(status, 0) + 1
        print("role element=%s status=%s" % (name, status))
    assert len(ROLE_TABLE) == 15
    unassigned = [r[0] for r in ROLE_TABLE
                  if r[1] == "UNASSIGNED_STRICT"]
    assert unassigned == []
    flavour = [r[0] for r in ROLE_TABLE
               if r[1] == "FLAVOUR_CERTIFIED"]
    assert flavour == ["coin", "cracking_face"]
    z_assigned = [r[0] for r in ROLE_TABLE if r[1] == "Z_ASSIGNED"]
    assert z_assigned == ["headline_market_sentence",
                          "date_2026_06_05", "separator_17_equals"]
    print("role_counts=%s elements=%d unassigned_strict=%d "
          "flavour_certified=%s z_assigned=%s"
          % (sorted(counts.items()), len(ROLE_TABLE),
             len(unassigned), ",".join(flavour),
             ",".join(z_assigned)))
    print("verdict_strict_no_useless=FALSIFIED_BY_FLAVOUR_2_OF_15 "
          "unassigned_strict=0_of_15 meta=RETIRED_STEPS_EXHAUSTED "
          "c=RETIRED_AS_LEAD exact_z=KNOWN_UNIQUE_IN_SCOPE")
    assert [c[0] for c in CRITERIA_APPLICATION] == [
        "meta_ruling", "c_ruling", "flavour_ruling", "p5_ruling"]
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
    assert [p[0] for p in PIPELINES] == [1, 2]
    assert PIPELINES[0][1].startswith("P1")
    assert PIPELINES[1][1].startswith("P6d")
    for rank, name, basis, falsifier in PIPELINES:
        assert basis and falsifier
        print("pipeline rank=%d name=%s" % (rank, name))
    print("pipeline_order=P1,P6d p5=COLLAPSED_INTO_P1 "
          "secret_roles=k,d,c_standard")
    assert [k for k, _v in PARK_EVAL] == [
        "trigger_a_no_proven_subresult",
        "trigger_b_no_lead_pipeline_reduction",
        "trigger_c_pack_posted_silence_or_declined",
        "verdict"]
    for key, verdict in PARK_EVAL:
        assert verdict
        print("park_eval %s=%s" % (key, verdict))
    print("park_triggered=False standing_order_overrides_park=True "
          "programme_continues=True next_park_seat=160")
    assert [s[0] for s in BATCH16] == list(range(151, 161))
    for seat, title, deliverable, survives in BATCH16:
        assert title and deliverable and survives
        print("batch16 seat=%03d title=%s" % (seat, title))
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


def faro_out(data):
    # Perfect out-shuffle of 32 bytes: top half first.
    assert len(data) == 32
    out = bytearray()
    for i in range(16):
        out.append(data[i])
        out.append(data[16 + i])
    return bytes(out)


def faro_in(data):
    # Perfect in-shuffle of 32 bytes: bottom half first.
    assert len(data) == 32
    out = bytearray()
    for i in range(16):
        out.append(data[16 + i])
        out.append(data[i])
    return bytes(out)


def bit_transpose_32x8(data):
    # 32 bytes x 8 bits matrix, read column-major (MSB first):
    # output bit (b*32 + i) = bit b of input byte i.
    assert len(data) == 32
    bits = []
    for byte in data:
        for b in range(8):
            bits.append((byte >> (7 - b)) & 1)
    out_bits = [0] * 256
    for i in range(32):
        for b in range(8):
            out_bits[b * 32 + i] = bits[i * 8 + b]
    out = bytearray()
    for j in range(32):
        value = 0
        for b in range(8):
            value = (value << 1) | out_bits[j * 8 + b]
        out.append(value)
    return bytes(out)


def bit_transpose_8x32(data):
    # Exact inverse of bit_transpose_32x8.
    assert len(data) == 32
    bits = []
    for byte in data:
        for b in range(8):
            bits.append((byte >> (7 - b)) & 1)
    out_bits = [0] * 256
    for i in range(32):
        for b in range(8):
            out_bits[i * 8 + b] = bits[b * 32 + i]
    out = bytearray()
    for j in range(32):
        value = 0
        for b in range(8):
            value = (value << 1) | out_bits[j * 8 + b]
        out.append(value)
    return bytes(out)


def family_known_quantity_permutations(z, q_point):
    # Synthetic controls: faro mapping and periods at 32 bytes.
    seq = bytes(range(32))
    assert list(faro_out(seq)[:6]) == [0, 16, 1, 17, 2, 18]
    assert list(faro_in(seq)[:6]) == [16, 0, 17, 1, 18, 2]
    assert faro_out(seq)[-1] == 31
    assert faro_in(seq)[-1] == 15
    cur = seq
    for _i in range(5):
        cur = faro_out(cur)
    assert cur == seq, "faro-out period at 32 bytes is 5"
    cur = seq
    for _i in range(10):
        cur = faro_in(cur)
    assert cur == seq, "faro-in period at 32 bytes is 10"
    assert faro_out(seq) != seq and faro_in(seq) != seq
    # Synthetic controls: bit transpose single-bit positions and
    # exact roundtrip on a fixed pattern.
    one = bytes([0x80]) + bytes(31)
    assert bit_transpose_32x8(one) == one
    two = bytes([0, 0x80]) + bytes(30)
    assert bit_transpose_32x8(two) == bytes([0x40]) + bytes(31)
    three = bytes([0x01]) + bytes(31)
    assert bit_transpose_32x8(three)[28] == 0x80
    assert sum(bit_transpose_32x8(three)) == 0x80
    pattern = bytes((i * 37 + 11) & 0xFF for i in range(32))
    assert bit_transpose_8x32(bit_transpose_32x8(pattern)) == pattern
    assert bit_transpose_32x8(bit_transpose_8x32(pattern)) == pattern
    assert bit_transpose_32x8(pattern) != pattern
    print("known_quantity_permutation_controls_ok=True")
    sources = (
        ("z", z.to_bytes(32, "big")),
        ("r", R_REAL.to_bytes(32, "big")),
        ("hbody", H_BODY),
        ("qx", q_point[0].to_bytes(32, "big")),
    )
    for src_name, src in sources:
        assert len(src) == 32
        transforms = []
        cur = src
        for step in range(1, 5):
            cur = faro_out(cur)
            transforms.append(("faro_out_%d" % step, cur))
        cur = src
        for step in range(1, 10):
            cur = faro_in(cur)
            transforms.append(("faro_in_%d" % step, cur))
        transforms.append(("bittranspose32x8",
                           bit_transpose_32x8(src)))
        transforms.append(("bittranspose8x32",
                           bit_transpose_8x32(src)))
        assert len(transforms) == 15
        for tr_name, body in transforms:
            assert len(body) == 32
            family = "kqperm_%s_%s" % (src_name, tr_name)
            check(family, int.from_bytes(body, "big"))
            check(family, int.from_bytes(body, "little"))


def main():
    global R_POINT, Q_POINT
    started = time.time()
    R_POINT, Q_POINT, z = anchors()
    synthesis_pack()
    family_known_quantity_permutations(z, Q_POINT)
    total_gen = 0
    total_uniq = 0
    for family in sorted(STATS):
        gen, uniq, hits = STATS[family]
        total_gen += gen
        total_uniq += uniq
        print("family=%s generated=%d unique=%d hits=%d"
              % (family, gen, uniq, hits))
    # Exact: 4 sources x 15 transforms x 2 byte orders = 120
    # generated in 60 families of 2.
    assert len(STATS) == 60
    for family in STATS:
        assert family.startswith("kqperm_"), family
        assert STATS[family][0] == 2, family
    assert total_gen == 120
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
