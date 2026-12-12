#!/usr/bin/env python3
"""Seat 160 synthesis + Batch 17 ranking (Batch 16).

Batch 15 is closed in ANALYSIS.md (CI 48941992676 green, head
e410536, ~27,901 generated / ~23,535 unique scalar checks, key
hits=0, all 150 experiments ran): author pack GO_POST_SHORT
(141, 5 questions Q10b/Q11/Q7/Q5/Q9, draft only, NOT posted);
independent transcription gate invalid again (142, gates 3
pass/8 fail, transcription_truth=NOT_ESTABLISHED); P1 elsewhere
exhaustion (143, 19 named rows, residuals 11,670/9,620 hits=0,
13 certified, elsewhere survives only unnamed, author Q7, or
transcription diff); joint arm-bit expansion (144), prior-
puzzle transfer v2 (145), complement checkpoint oracle (146,
151 candidates, on-curve 151/295 vs 147.5 expected null),
tone_vs_gender equivalence form (147) and known-quantity
faro/bit-transpose permutations (150, 120/88) all dead;
certificates: equivalence sensitivity registry (147), flavour
final with strict no-useless FALSIFIED by 2/15 and
unassigned_strict 0/15 (148), dead-list registry 131 entries
(149); synthesis (150) pipelines P1 > P6-d, P5 collapsed into
P1, park NOT triggered, Batch 16 ranking fixed, park triggers
(a)(b)(c) fixed for this seat with certificates counting as
proven sub-results.

Batch 16 seats 151-159 are parallel work NOT in this tree at
HEAD 887b097, on seat 150's named lanes: 151 author pack
posting execution and silence protocol, 152 transcription
truth unblock execution, 153 P1 construction simulation v4
fingerprint fit, 154 second-checkpoint absence certificate
gated, 155 known-quantity permutation expansion gated, 156
normalization sensitivity exploitation or closure, 157
prior-puzzle step-map residual or corpus certificate, 158 PNG
encoder fingerprint re-encode test, 159 dead-list registry v2
and revival audit. Every statement here about Batch 16 is
conditional on 151-159 closing negative; any live lead
pre-empts this synthesis and the Batch 17 ranking.

Park verdict under seat 150's fixed triggers: park criteria
are met ONLY if the batch closes with (a) no proven
sub-result, (b) no lead/pipeline reduction, AND (c) pack
posted with silence or owner declines posting outright;
certificates count as proven sub-results. Batch 15 actuals
already fail all three: (a) 147/148/149 certificates, (b)
143 elsewhere exhaustion and 146/147 scope closure, (c) pack
GO_POST_SHORT but NOT posted (141). Conditional Batch 16
fails (a) and (b) by construction (154/159 certificates,
153/154/155/159 reduction) regardless of (c), which 151 alone
can settle. Park NOT triggered; and the owner standing order
to continue until solved overrides parking regardless, so
park could only ever be a recommendation to the owner, never
an executed stop. Seat 170 re-evaluates under the same fixed
(a)(b)(c) triggers.

New bounded family, not in the dead list: elementary byte/bit
transforms of exact z alone (nibble-swap, per-byte bit-
reverse, full 256-bit reversal, Gray-code encode, Gray-code
decode). Seat 001 applied nibble-swap/bit-reverse to r and s
and seat 015 to H, but exact z was unknown before seat 116,
so no seat could apply them to z; seat 122 tested z affine
algebra, 130 z algebra/selection, 133 z selection, 138
construction-order algebra, 150 faro/bit-transpose
permutations of z/r/H-body/Q-x -- none is an elementary
transform of z itself. Gray code appears only as row-index
order (093) and tone coding (052), never as a scalar
transform of a known quantity. Grid: 5 transforms x 2 byte
orders = 10 generated in 5 families of 2. Prior is weak and
stated as such in FINDINGS; this closes the elementary-
transform class for the one quantity that became known at
116, it is not a motivated reading rule.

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
    # re-derived and CI-proven by seats 130/140/150.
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


def normalized(text):
    # Robust needles: collapse all whitespace runs (line wraps,
    # indentation) so anchors survive reflowing of ANALYSIS.md
    # and HINTS.md; needles below are written single-spaced.
    return " ".join(text.split())


def anchors():
    analysis = normalized(read_text("ANALYSIS.md"))
    hints = normalized(read_text("HINTS.md"))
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
    # Batch 15 closure anchors, normalized exact strings from
    # ANALYSIS.md (whitespace collapsed on both sides).
    for needle in ("Batch 15 results (CI run 48941992676, green, "
                   "head e410536;",
                   "all 150 experiments ran)",
                   "**Key hits: 0. Still UNSOLVED.** ~27,901 generated "
                   "/ ~23,535 unique",
                   "**Author pack GO (141):** recommendation "
                   "GO_POST_SHORT, 5 questions (Q10b/Q11/Q7/Q5/Q9), "
                   "options priced, draft only, NOT posted.",
                   "**Independent transcription gate invalid (142):** "
                   "contract + diff engine executable, artifact "
                   "absent, gates 3 pass/8 fail, "
                   "transcription_truth=NOT_ESTABLISHED, generated=0.",
                   "**P1 elsewhere exhaustion (143):** 19 named rows, "
                   "6 run residuals 11,670/9,620 hits=0, "
                   "13 certified; elsewhere survives only unnamed, "
                   "author Q7, or transcription diff.",
                   "joint arm-bit expansion (144: 704/352)",
                   "prior-puzzle transfer v2 text/z flanks "
                   "(145: 7,761/7,629, lane retires absent script "
                   "retrieval)",
                   "complement checkpoint oracle (146: 151 "
                   "candidates, on-curve 151/295 vs 147.5 expected "
                   "null, 2,414 unique scalars)",
                   "tone_vs_gender equivalence form "
                   "(147: 5,232/3,432; distinct=163)",
                   "known-quantity faro/bit-transpose permutations "
                   "(150: 120/88)",
                   "equivalence sensitivity registry 19 families "
                   "revival rules R1-R4 (147)",
                   "flavour final, strict no-useless FALSIFIED by "
                   "2/15, unassigned_strict 0/15 (148, generated=0)",
                   "dead-list registry 131 entries, 1,226 checks, "
                   "discrepancies X1-X11 pinned not fixed "
                   "(149, generated=0)",
                   "**Synthesis (150):** pipelines P1 > P6-d, P5 "
                   "collapsed into P1, park NOT triggered under "
                   "pre-registered triggers (standing order "
                   "overrides), Batch 16 ranking in experiments/150 "
                   "FINDINGS.",
                   # Batch 14 anchors carried forward (meta/c/
                   # flavour/P5 rulings this synthesis rests on).
                   "meta RETIRED_STEPS_EXHAUSTED final, c retired,",
                   "Coin + cracking face RETIRE_AS_FLAVOUR_BOTH "
                   "(136):",
                   "Arm-B correspondence closure (137):"):
        assert needle in analysis, needle
    for needle in ("The third one helps as well.",
                   "This is a hint.",
                   "c=d/k"):
        assert needle in hints, needle
    print("anchor_ok=True sel=%s batch15_closed=True meta_words=6,8,3 "
          "needles=normalized" % ",".join(str(p) for p in SEL))
    return r_point, q_point, z


CONDITIONAL_LANES = [
    "151 author pack posting execution and silence protocol, "
    "owner-gated",
    "152 transcription truth unblock execution",
    "153 P1 construction simulation v4, fingerprint fit",
    "154 second-checkpoint absence certificate, gated",
    "155 known-quantity permutation expansion, gated forms only",
    "156 normalization sensitivity exploitation or closure",
    "157 prior-puzzle step-map residual or corpus certificate",
    "158 PNG encoder fingerprint re-encode test",
    "159 dead-list registry v2 and revival audit",
]

ROLE_TABLE = [
    ("headline_market_sentence", "Z_ASSIGNED",
     "verbatim in signed bytes (116), z unique in scope (124); "
     "purpose open; unchanged by Batch 15 actuals"),
    ("headline_tail_no_loose_ends_no_hashing", "POINTER",
     "z-assigned verbatim; meta/c homes retired; construction "
     "claim only; Q10b/Q11 in 141 short pack, unposted actual"),
    ("date_2026_06_05", "Z_ASSIGNED",
     "verbatim in signed bytes (116); purpose open, unchanged"),
    ("separator_17_equals", "Z_ASSIGNED",
     "blank-line-flanked in signed bytes; 17 = meta count is "
     "coincidence post-121, unchanged"),
    ("extra_LF", "ASSIGNED_RESOLVED",
     "pinned (116), uniqueness certified (124); closed"),
    ("coin", "FLAVOUR_CERTIFIED",
     "flavour final actual (148): strict no-useless FALSIFIED "
     "by 2/15, unassigned_strict 0/15; revival only via author "
     "input or new named signal"),
    ("pgp_period_LF", "POINTER",
     "second-channel residuals dead (128), image-channel "
     "NO_GATE_CERTIFICATE (139); pointer unspent, unchanged"),
    ("this_is_a_hint", "POINTER_C_RETIRED",
     "c retired as lead; Q11 sole revival, in 141 5-question "
     "short pack, NOT posted actual"),
    ("cracking_face", "FLAVOUR_CERTIFIED",
     "flavour final actual (148); pointer readings not retired; "
     "revival only via author input or new named signal"),
    ("shuffle_rotate", "POINTER_PROCESS",
     "process reading under P1 survives; Q9 added to the short "
     "pack actual (141, 5 questions), still unposted"),
    ("skin_tones", "ASSIGNED",
     "load-bearing (003); transcription truth NOT established "
     "again actual (142, gate invalid 3 pass/8 fail); 152 "
     "conditional is the unblock lane"),
    ("count_256", "ASSIGNED",
     "single-transcription conditional stands actual (142); "
     "equivalence form dead actual (147, 5,232/3,432)"),
    ("arm_structure", "ASSIGNED",
     "arm-B closure (137) and P5 collapse into P1 stand; joint "
     "arm-bit expansion dead actual (144, 704/352)"),
    ("point_H", "ASSIGNED",
     "checkpoint stands; complement checkpoint oracle null-"
     "consistent actual (146, on-curve 151/295 vs 147.5 null); "
     "154 conditional certifies absence scope"),
    ("s_byte_order", "EXPLAINED_TRACE",
     "sampling-order trace under P1; meta exhausted (121); "
     "final unless Q10b, unposted actual"),
]

CRITERIA_APPLICATION = [
    ("meta_ruling", "RETIRED_STEPS_EXHAUSTED_FINAL (121, 140, "
     "150); no meta seat without an operation outside the 121 "
     "set or author Q10b"),
    ("c_ruling", "RETIRED_AS_LEAD; standard k/d/c oracle; Q11 "
     "yes is the only resurrection route, unposted actual (141)"),
    ("flavour_ruling", "FLAVOUR_FINAL actual (148): strict "
     "no-useless-information FALSIFIED by 2/15, "
     "unassigned_strict 0/15"),
    ("p5_ruling", "P5_COLLAPSED_INTO_P1 (137, 150); Batch 17 "
     "must not re-rank P5 as separate"),
    ("elsewhere_ruling", "P1 elsewhere survives only unnamed, "
     "author Q7, or transcription diff actual (143); a named "
     "successor location must come from 153 conditional "
     "fingerprint ranking or author input, not invention"),
]

AUTHOR_PACK = [
    ("Q1_coin", "coin role",
     "UNPOSTED; flavour final actual (148), confirmation only"),
    ("Q2_headline_date", "payload vs flavour",
     "UNPOSTED; z-assigned, purpose open"),
    ("Q3_cracking_face", "referent",
     "UNPOSTED; flavour final actual (148), confirmation only"),
    ("Q4_signed_bytes", "exact z",
     "ANSWERED_BY_RECORD seat 116; z unique in scope (124)"),
    ("Q5_arm_b", "P1 vs P5",
     "UNPOSTED; in 141 short pack; author intent only post-137"),
    ("Q6_point_h", "H checkpoint intent", "UNPOSTED"),
    ("Q7_k_d_or_c", "which unknown is encoded",
     "UNPOSTED; in 141 short pack; one of only three surviving "
     "elsewhere routes actual (143)"),
    ("Q8_normalization", "equivalence relation",
     "UNPOSTED; sensitivity registry actual (147, R1-R4); 156 "
     "conditional exploitation or closure"),
    ("Q9_shuffle_rotate", "referent",
     "UNPOSTED; added to short pack actual (141)"),
    ("Q10_third_one", "third-one referent",
     "ANSWERED_BY_RECORD seat 091; retired"),
    ("Q10b_three_steps", "which three steps",
     "UNPOSTED; in 141 short pack; sole meta revival route"),
    ("Q11_c_endorsement", "does This-is-a-hint endorse c",
     "UNPOSTED; in 141 short pack; sole c revival route"),
]

PIPELINES = [
    (1, "P1_subset_rejection_H_checkpoint_k_elsewhere",
     "lead, sole surviving construction pipeline, weakened "
     "actual (143): elsewhere is unnamed, author Q7, or "
     "transcription diff only; arm-A or off-image, never arm B "
     "(137); exact unique z means a k hit completes the solve "
     "by algebra; 153 conditional fingerprint ranking is the "
     "only named route to a successor location",
     "extraction needing arm-B data, sel9 rows proven wrong "
     "(152 conditional), or 153 naming no successor location "
     "above its pre-registered threshold while Q7 stays "
     "unanswered -- P1 then survives as construction history, "
     "not as a hunt"),
    (2, "P6d_second_channel_encodes_d",
     "residual second only; residuals dead (128), no-signal "
     "(129), image-channel NO_GATE_CERTIFICATE (139); survives "
     "as a role possibility for d, not as a channel hunt",
     "a d hit anywhere revives it; falsified as a hunt already "
     "-- no Batch 17 channel seat without a fired gate or "
     "author input"),
]

PARK_EVAL = [
    ("trigger_a_no_proven_subresult",
     "NOT_MET actual for Batch 15 (147 sensitivity registry, "
     "148 flavour final, 149 dead-list registry are proven "
     "sub-results at hits=0, certificates counting per seat "
     "150's fixed rule) and NOT_MET conditional for Batch 16 "
     "(154 absence certificate and 159 registry v2 are "
     "certificate seats by design)"),
    ("trigger_b_no_lead_pipeline_reduction",
     "NOT_MET actual for Batch 15 (143 elsewhere exhaustion, "
     "144/145/146/147 scope closures) and NOT_MET conditional "
     "for Batch 16 (153 successor ranking, 154 checkpoint "
     "scope, 155 permutation-class closure, 159 registry are "
     "reduction by construction)"),
    ("trigger_c_pack_posted_silence_or_declined",
     "NOT_MET on Batch 15 actuals: GO_POST_SHORT (141) but "
     "NOT posted, no owner decline recorded; conditional "
     "Batch 16 outcome rests on 151 alone (posting plus "
     "silence clock, or owner decline) and is genuinely "
     "unknown from this seat"),
    ("verdict",
     "PARK_NOT_TRIGGERED: the fixed conjunction (a AND b AND "
     "c) fails on (a) and (b) actual and conditional "
     "regardless of (c), and fails on (c) on actuals; only a "
     "bare-negative batch with no certificates and no "
     "reduction plus (c) could meet the criteria, and the "
     "owner standing order to continue until solved OVERRIDES "
     "parking regardless -- park is at most a recommendation "
     "to the owner, never an executed stop. Batch 17 ranked; "
     "seat 170 re-evaluates under the same fixed (a)(b)(c) "
     "triggers with certificates counting as proven "
     "sub-results"),
]

BATCH17 = [
    (161, "author pack silence-clock adjudication",
     "owner-gated: if 151 posted, adjudicate responses or "
     "certify silence past the pre-registered clock and close "
     "the external lane in writing; if owner declined at 151, "
     "the decline certificate instead; never posts on its own",
     "trigger (c) is the one park input still unsettled; only "
     "this seat can make it an actual either way"),
    (162, "transcription truth final disposition",
     "whichever branch 152 leaves: if the gate passed, "
     "adjudicate every diff row with named verdicts; if still "
     "invalid, a closure certificate naming the exact "
     "blocking artifact/gate and what external input unblocks "
     "it; glyph claims only on a passed gate",
     "142 actual gate invalid again; the conditional must "
     "terminate in truth or in a named blocker, not roll "
     "forward unnamed"),
    (163, "P1 successor-location test or unnamed-only "
     "certificate",
     "run only the elsewhere location(s) 153 fingerprint "
     "ranking names above its pre-registered threshold, "
     "bounded extraction pre-registered here in advance of "
     "results; if 153 names none, certify P1 elsewhere "
     "unnamed-only (143) as pipeline reduction",
     "143 actual left elsewhere unnamed/Q7/diff; 153 is the "
     "only route to a named successor, and either branch "
     "terminates the question for this cycle"),
    (164, "second-checkpoint scope final certificate",
     "close exactly the subset-rule scope 154 certifies, "
     "running only gated forms 154 names in advance; no new "
     "subset rules invented at this seat",
     "146 actual null-consistent; without a final scope "
     "certificate the checkpoint variant stays perpetually "
     "re-openable"),
    (165, "known-quantity transform class closure certificate",
     "registry-style certificate that faro/bit-transpose "
     "(150), gated expansion (155 conditional) and elementary "
     "z transforms (160) close the known-quantity transform "
     "class as defined; generated=0, no new transforms",
     "prevents transform-of-known-quantity grinding from "
     "becoming an unbounded lane one permutation at a time"),
    (166, "normalization revival final audit",
     "apply 147 rules R1-R4 and the 156 outcome to the 159 "
     "registry: certify no dead family is revivable under a "
     "certified alternate relation, or run only the named "
     "revivable families pre-registered",
     "Q8 unanswered; sensitivity is the only route by which "
     "a transcription diff revives a dead family"),
    (167, "author corpus retrieval final or exhaustion "
     "certificate",
     "retrieve only an artifact 157 names as retrievable "
     "(script/source), one bounded step-map family from it; "
     "if 157 names none, author-corpus exhaustion certificate",
     "145 actual retired the transfer lane absent script "
     "retrieval; this seat ends the half-open corpus question"),
    (168, "PNG encoder verdict exploitation or closure",
     "if 158 fires a named encoder gate, one bounded family "
     "from that gate only; else encoder-channel closure "
     "certificate; generated=0 on the closure branch",
     "069 census plus 158 re-encode must terminate in a gate "
     "or a closure, not a standing fingerprint curiosity"),
    (169, "dead-list registry v3 and park evidence pack",
     "159 registry extended with Batch 16/17 closures, "
     "machine-checked against ANALYSIS.md, plus a fixed "
     "(a)(b)(c) evidence table for seat 170; every revival "
     "condition re-audited for a fired gate",
     "at 160+ experiments scope creep outranks any single "
     "family; park evidence must be assembled before the "
     "verdict seat, not argued at it"),
    (170, "synthesis and Batch 18 ranking or park "
     "recommendation",
     "role re-audit, park verdict under seat 150's fixed "
     "(a)(b)(c) triggers with certificates counting as proven "
     "sub-results, Batch 18 ranked or park recommendation "
     "stated to the owner (standing order overrides execution)",
     "triggers fixed in advance at seat 150 and re-fixed at "
     "160; the verdict cannot drift one batch at a time"),
]

DEAD_NOT_PROPOSED = [
    "meta seats inside the 121 declared op set; c-specific "
    "hunts (c is standard oracle only); P5 as a separate "
    "pipeline (collapsed into P1, 137/150)",
    "signed-text/z layout hunting (116 exact, 124 unique); "
    "z-selection re-grids of 130/133/140/144 forms; z affine/"
    "algebra re-grids of 122/130 forms",
    "known-quantity faro/bit-transpose re-grids (150 dead "
    "120/88; 155 conditional expansion is the gated closure, "
    "not a licence for further transforms)",
    "coin/cracking-face grinding (flavour final actual, 148; "
    "revival needs author input or a new named signal)",
    "arm assembly/pairing/transpose/prime/gap/second-"
    "difference re-grids, contiguous low-byte windows, "
    "unnamed sel9 transforms, unnamed elsewhere locations, "
    "unnamed subset/checkpoint rules",
    "grey/coin/name/image-channel grinding without a fired "
    "gate (129 and 139 certificates govern)",
    "Kangaroo/DLP, hash grinding",
]


def synthesis_pack():
    assert len(CONDITIONAL_LANES) == 9
    for lane in CONDITIONAL_LANES:
        assert lane
        print("conditional_lane_151_159 %s" % lane)
    print("conditional_on_151_159_negative=True live_lead_preempts=True")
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
          "c=RETIRED_AS_LEAD exact_z=KNOWN_UNIQUE_IN_SCOPE "
          "elsewhere=UNNAMED_OR_Q7_OR_DIFF")
    assert [c[0] for c in CRITERIA_APPLICATION] == [
        "meta_ruling", "c_ruling", "flavour_ruling", "p5_ruling",
        "elsewhere_ruling"]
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
    print("author_pack entries=12 answered_by_record=2 live=10 "
          "short_pack=Q10b,Q11,Q7,Q5,Q9 posted=0")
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
          "programme_continues=True next_park_seat=170")
    assert [s[0] for s in BATCH17] == list(range(161, 171))
    for seat, title, deliverable, survives in BATCH17:
        assert title and deliverable and survives
        print("batch17 seat=%03d title=%s" % (seat, title))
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


def nibble_swap(data):
    assert len(data) == 32
    return bytes(((b & 0x0F) << 4) | (b >> 4) for b in data)


def byte_bitrev(data):
    assert len(data) == 32
    out = bytearray()
    for b in data:
        rev = 0
        for i in range(8):
            rev |= ((b >> i) & 1) << (7 - i)
        out.append(rev)
    return bytes(out)


def full_bitrev(data):
    # Reverse all 256 bits: byte order reversed and each byte
    # bit-reversed.
    assert len(data) == 32
    return byte_bitrev(data[::-1])


def gray_encode(value):
    assert 0 <= value < 2 ** 256
    return value ^ (value >> 1)


def gray_decode(value):
    assert 0 <= value < 2 ** 256
    out = 0
    cur = value
    while cur:
        out ^= cur
        cur >>= 1
    return out


def family_z_elementary_transforms(z):
    # Synthetic controls, exact known values.
    assert nibble_swap(bytes([0xAB]) + bytes(31))[0] == 0xBA
    assert nibble_swap(nibble_swap(bytes(range(32)))) == bytes(range(32))
    assert byte_bitrev(bytes([0x80]) + bytes(31))[0] == 0x01
    assert byte_bitrev(bytes([0xC0]) + bytes(31))[0] == 0x03
    assert byte_bitrev(byte_bitrev(bytes(range(32)))) == bytes(range(32))
    one = bytes([0x80]) + bytes(31)
    assert full_bitrev(one) == bytes(31) + bytes([0x01])
    assert full_bitrev(full_bitrev(bytes(range(32)))) == bytes(range(32))
    assert gray_encode(0) == 0
    assert gray_encode(1) == 1
    assert gray_encode(2) == 3
    assert gray_encode(3) == 2
    assert gray_encode(4) == 6
    pattern = int.from_bytes(
        bytes((i * 37 + 11) & 0xFF for i in range(32)), "big")
    assert gray_decode(gray_encode(pattern)) == pattern
    assert gray_encode(gray_decode(pattern)) == pattern
    assert gray_encode(pattern) != pattern
    print("z_elementary_transform_controls_ok=True")
    z_bytes = z.to_bytes(32, "big")
    assert len(z_bytes) == 32
    byte_forms = (
        ("nibble_swap", nibble_swap(z_bytes)),
        ("byte_bitrev", byte_bitrev(z_bytes)),
        ("full_bitrev", full_bitrev(z_bytes)),
    )
    for name, body in byte_forms:
        assert len(body) == 32
        family = "ztransform_%s" % name
        check(family, int.from_bytes(body, "big"))
        check(family, int.from_bytes(body, "little"))
    int_forms = (
        ("gray_enc", gray_encode(z)),
        ("gray_dec", gray_decode(z)),
    )
    for name, value in int_forms:
        assert 0 <= value < 2 ** 256
        body = value.to_bytes(32, "big")
        family = "ztransform_%s" % name
        check(family, int.from_bytes(body, "big"))
        check(family, int.from_bytes(body, "little"))


def main():
    global R_POINT, Q_POINT
    started = time.time()
    R_POINT, Q_POINT, z = anchors()
    synthesis_pack()
    family_z_elementary_transforms(z)
    total_gen = 0
    total_uniq = 0
    for family in sorted(STATS):
        gen, uniq, hits = STATS[family]
        total_gen += gen
        total_uniq += uniq
        print("family=%s generated=%d unique=%d hits=%d"
              % (family, gen, uniq, hits))
    # Exact: 5 transforms x 2 byte orders = 10 generated in
    # 5 families of 2.
    assert len(STATS) == 5
    for family in STATS:
        assert family.startswith("ztransform_"), family
        assert STATS[family][0] == 2, family
    assert total_gen == 10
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
