#!/usr/bin/env python3
"""Seat 130 synthesis + Batch 14 ranking (Batch 13).

Batch 12 is closed in ANALYSIS.md (CI 48884705933 green, head
abf7bca, 100,294 generated / 67,354 unique scalar checks + 5,211
unique z, key hits=0) with one major proven sub-result: seat 116
recovered the EXACT signed text (variant joins=1222 trail=0
recid=0 recovers the target pubkey). Exact z is therefore known:
any found k yields d by direct algebra, and the P6 second-channel
z necessity is dead. C is retired as a lead (111 negative actual);
meta continues for exactly one seat (121, parallel, conditional
here). Batch 13 seats 121-129 are parallel work NOT in this tree
at HEAD 619409e, on the lanes ranked by seat 120, with 124/128
premises re-aimed by the 116 recovery. Every statement here is
conditional on 121-129 closing negative; any live lead pre-empts
this synthesis and the Batch 14 ranking.

Role re-audit headline: extra LF, headline, date and separator
are now Z_ASSIGNED -- proven verbatim inside the signed bytes by
the 116 recovery -- so unassigned drops 4/15 to 2/15 (coin,
cracking face), with the honest caveat that z-assignment is a
weak assignment: it proves inclusion, not content-level purpose.
Strict no-useless-information stays falsified conditional on the
dead list, but by two elements, not four.

Pipelines re-ranked: P1 > P5 > P6-d. P6 as z-necessity is dead
(116); its only surviving form is P6-d (second channel encodes d
directly), demoted below P5 because necessity, its whole basis,
is gone. Park re-evaluated as seat 120 named: criterion 3 comes
due here, but the 116 proven sub-result resets criterion 1 and
the pipeline set did reduce (P6-z dead, c retired), so park is
not triggered on criteria; the owner standing order to continue
until solved overrides parking regardless.

New bounded family, not in the dead list: exact-z index
selection. The 32 bytes of the exact z (unknown before seat 116,
so no prior seat could test any form of it) select rows the way
the 9 s-bytes select sel9; one byte per selected row assembles a
32-byte candidate. Grid: 2 byte sources (z, reversed z) x 6
scopes (full byte+1, full byte-or-256, arm A/B byte mod 128,
arm A/B byte div 2) x 7 byte picks (first/last/second codepoint
low byte, sum/xor of low bytes, name length, tone index) x 2
orders (z order, sorted positions) x 2 byte orders = 336, plus
16 exact-z algebra scalars (z, -z, inverses, z +/- s, z +/- r,
z xor r/H/s-padded, z*s, z/s, z/r, z+s over r) = 352 generated.
Seat 054 tested r/hash160/pubx selectors and pads; z was not
available to it or to any seat before 116.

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
SEP = "=" * 17


def exact_signed_text():
    # Seat 116 construction, variant joins=1222 trail=0: joiner
    # indices into (" ", LF, blank line, CRLF blank line) are
    # 1,2,2,2 -- single LF after "online", blank lines after
    # "minimal structure.", after the 17-= separator and after
    # "since 2022", no trailing newline. Derived from
    # oracle.SIGNED_TEXT at the same evidenced markers as 116.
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
    # Batch 12 closure anchors, exact strings from ANALYSIS.md.
    for needle in ("Batch 12 results (CI run 48884705933, green first "
                   "push, head abf7bca",
                   "100,294 generated / 67,354 unique scalar checks",
                   "EXACT SIGNED TEXT RECOVERED (116, PROVEN in CI)",
                   "variant joins=1222 trail=0 recid=0 recovers target",
                   "P6 second-channel-z necessity is dead",
                   "Second transcription obtained (114)",
                   "246/256 identical",
                   "c-role H-selector/bitmask residue (111:",
                   "meta-letter arm interleavings (112: 11,496/9,105 k/d/c)",
                   "grey distinct/entropy (117: 16,632/10,436",
                   "name token-length (118: 18,054/17,636)",
                   "offset (120: 1,552/777)",
                   "CONTINUE one seat (op-triple exhaustion "
                   "certificate owed, 121)",
                   "c RETIRED AS LEAD (standard k/d/c oracle henceforth)",
                   "P6 z-necessity now dead via 116",
                   "note 116 z recovery postdates it"):
        assert needle in analysis, needle
    for needle in ("The third one helps as well.",
                   "This phrase provides two clues right away",
                   "This is a hint.",
                   "c=d/k, test c*R==Q"):
        assert needle in hints, needle
    print("anchor_ok=True sel=%s batch12_closed=True meta_words=6,8,3"
          % ",".join(str(p) for p in SEL))
    return r_point, q_point, z


CONDITIONAL_LANES = [
    "121 meta operation-triple exhaustion certificate (final meta "
    "seat; negative retires meta, positive pre-empts everything)",
    "122 c-role residue audit of Batch 12 (coverage certificate)",
    "123 transcription-diff exploitation or confirmation (106/113/114)",
    "124 wap2 z residual axes -- premise killed by 116 exact-z "
    "recovery; lane re-aimed by coordinator, assumed negative here",
    "125 author pack posting decision pack (does not post)",
    "126 cross-arm equivalence class-key residual (gated on 120 census)",
    "127 P1 construction simulation v2 (meta/c dead)",
    "128 second-channel inventory closure audit -- z half moot "
    "post-116, d half assumed negative here",
    "129 grey/coin/name signal-gated residuals (117/118/119 gates)",
]

ROLE_TABLE = [
    ("headline_market_sentence", "Z_ASSIGNED",
     "proven verbatim inside the signed bytes (116, joins=1222); "
     "inclusion assigned, content purpose still open -- weak "
     "assignment, stated honestly"),
    ("headline_tail_no_loose_ends_no_hashing", "POINTER",
     "also z-assigned verbatim as the signed tail; pointer reading "
     "unchanged; meta conditional on 121, c retired actual"),
    ("date_2026_06_05", "Z_ASSIGNED",
     "proven verbatim inside the signed bytes (116); no longer "
     "unassigned, content purpose still open"),
    ("separator_17_equals", "Z_ASSIGNED",
     "upgraded from Z_FODDER: proven blank-line-flanked inside the "
     "signed bytes (116); 17 = meta letter count stays coincidence "
     "unless 121 says otherwise"),
    ("extra_LF", "ASSIGNED_RESOLVED",
     "exactly pinned by 116: single LF after online, blank lines "
     "at the other three joins, no trailing newline; the extra-LF "
     "question is closed, not merely assigned"),
    ("coin", "UNASSIGNED_STRICT",
     "interior/colour dead, tick census gate fail (119 actual); "
     "not in signed bytes; retired as data"),
    ("pgp_period_LF", "POINTER",
     "unchanged; selectors/pads and three-artifact forms dead; "
     "exact z now known does not spend it"),
    ("this_is_a_hint", "POINTER_C_RETIRED",
     "c core/sel9/H-residue dead actual (103/104/111); pointer "
     "retired as a lead, c stays standard checked role; adjacency "
     "inference never confirmed"),
    ("cracking_face", "UNASSIGNED_STRICT",
     "template gate still invalid (106); adjudication sheet (113) "
     "verdict-free; no referent assigned"),
    ("shuffle_rotate", "POINTER",
     "meta home conditional on 121 exhaustion certificate; if "
     "121 negative, this pointer loses its last named home"),
    ("skin_tones", "ASSIGNED",
     "load-bearing (003), glyph-unconfirmed; second transcription "
     "(114) tone diffs exist but sel9/arm-A survive it"),
    ("count_256", "ASSIGNED",
     "second transcription (114) 246/256 identical, same author, "
     "not independent; single-transcription conditional weakened, "
     "not removed"),
    ("arm_structure", "ASSIGNED",
     "arm B unproven as data; interleave (112) and cross-arm "
     "offsets (120) dead actual; class-key residual conditional "
     "on 126"),
    ("point_H", "ASSIGNED",
     "checkpoint stands; H rests on seat-002 FE0F standardisation "
     "at row 171 per 114; H-operation dead k/d/c actual"),
    ("s_byte_order", "EXPLAINED_TRACE",
     "sampling-order trace under P1; meta re-readings dead actual "
     "(101/102/105/112), final word conditional on 121"),
]

CRITERIA_APPLICATION = [
    ("meta_confirmed", "NOT_MET actual: no hit in 101/102/105/112; "
     "conditional on 121, a hit there would confirm and solve"),
    ("meta_retired", "CONDITIONAL_ON_121: conjuncts 1-2 met actual "
     "(101/102/112 negative); conjunct 3 is exactly seat 121's "
     "exhaustion certificate, parallel and unrun in this tree"),
    ("meta_ruling", "ONE_SEAT_OWED_WAS_121: if 121 negative, meta "
     "retires as steps-exhausted (not bait), no further meta seat "
     "without author input Q10b; if 121 positive, it pre-empts "
     "this synthesis and Batch 14 entirely"),
    ("c_confirmed", "NOT_MET: no c hit in 103/104/111 actual; "
     "Q11 unanswered"),
    ("c_retired", "MET_ACTUAL: core, sel9 and H-selector/bitmask "
     "residue negative (103/104/111); c checked as standard oracle "
     "including this seat; 122 conditional audits coverage only"),
    ("c_ruling", "RETIRED_AS_LEAD_ACTUAL: standard k/d/c oracle "
     "henceforth at no seat cost; exact z removes even the z-free "
     "bypass motive; a Q11 yes would resurrect it"),
]

AUTHOR_PACK = [
    ("Q1_coin", "coin role", "UNPOSTED; tick census gate fail (119)"),
    ("Q2_headline_date", "payload vs flavour",
     "UNPOSTED; both now z-assigned, content purpose still open"),
    ("Q3_cracking_face", "referent", "UNPOSTED; template gate invalid"),
    ("Q4_signed_bytes", "exact z",
     "ANSWERED_BY_RECORD seat 116 joins=1222; retired from pack"),
    ("Q5_arm_b", "P1 vs P5", "UNPOSTED; interleave/offsets dead"),
    ("Q6_point_h", "H checkpoint intent", "UNPOSTED; H-operation dead"),
    ("Q7_k_d_or_c", "which unknown is encoded",
     "UNPOSTED; c retired, k-or-d remains, exact z makes k enough"),
    ("Q8_normalization", "equivalence relation", "UNPOSTED"),
    ("Q9_shuffle_rotate", "referent",
     "UNPOSTED; meta home conditional on 121"),
    ("Q10_third_one", "third-one referent",
     "ANSWERED_BY_RECORD seat 091: meta-clue third step-clue; retired"),
    ("Q10b_three_steps", "which three steps",
     "UNPOSTED; decides meta if 121 negative"),
    ("Q11_c_endorsement", "does This-is-a-hint endorse c",
     "UNPOSTED; a yes would resurrect the c lead"),
]

PIPELINES = [
    (1, "P1_subset_rejection_H_checkpoint_k_elsewhere",
     "lead; exact z strengthens it operationally -- a k hit now "
     "completes the solve by algebra with no second unknown -- "
     "while elsewhere remains its least falsifiable clause; "
     "meta overlay conditional on 121, c retired actual",
     "extraction needing arm-B data, ground-truth proof sel9 rows "
     "wrong, or 121 meta exhaustion plus transcription "
     "confirmation with still no named extraction"),
    (2, "P5_armA_assembly_armB_filler_or_second",
     "promoted over P6-d: a named extraction locus, however "
     "battered (interleave 112, cross-arm offsets 120 dead actual; "
     "class-key residual conditional on 126)",
     "126 negative leaves arm B with no named correspondence; "
     "then P5 survives only as P1 with arm-A elsewhere"),
    (3, "P6d_second_channel_encodes_d",
     "P6-z is DEAD (116 exact z); only the d form survives, "
     "demoted because necessity -- its whole basis -- is gone: "
     "k extraction plus algebra needs no second channel at all",
     "second-channel inventory closure (128 conditional) negative "
     "retires channel hunting; a d hit anywhere would revive it"),
]

PARK_EVAL = [
    ("criterion_1", "NOT_MET: seat 120 clock reset again by a "
     "proven sub-result -- exact signed text and z recovered "
     "(116, Batch 12 actual); negative-batch counting restarts "
     "from Batch 13 conditional"),
    ("criterion_2", "NOT_MET: pack still unposted; Q4 now answered "
     "by record, Q10b/Q11 still decide dying leads; conditional "
     "seat 125 prepares the owner decision"),
    ("criterion_3", "DUE_HERE_AS_NAMED_BUT_NOT_CLEANLY_MET: if 121 "
     "retires meta and 122-129 close negative, no live lead "
     "remains -- but the pipeline set DID reduce this cycle "
     "(P6-z dead, c retired, unassigned 4/15 to 2/15), so the "
     "no-reduction conjunct fails"),
    ("verdict", "PARK_NOT_TRIGGERED on criteria as written; owner "
     "standing order to continue until solved OVERRIDES parking "
     "regardless; Batch 14 ranked, next park re-evaluation at "
     "seat 140 synthesis"),
]

BATCH14 = [
    (131, "transcription truth execution",
     "run the 113 adjudication sheet to verdicts on suspect and "
     "non-RGI rows, or derive templates per the 106 contract "
     "outside seat constraints and rerun the gate unchanged",
     "single-transcription conditional still underlies every "
     "exact-form death; 114 is same-author, not independent"),
    (132, "P1 elsewhere simulation v3 with exact z",
     "author-script variants with text and z fixed first; "
     "fingerprint rates for k-from-image vs d-from-image orders; "
     "rank script-plausible elsewhere locations",
     "127 conditional is meta/c-dead simulation; exact z is a "
     "new fixed input no simulation has used"),
    (133, "exact-z selection expansion, gated",
     "only forms outside seat 130 grid: z bytes as offsets from "
     "sel9 positions, z-selected equivalence-class ids, z byte "
     "pairs as 16-bit positions mod 256",
     "z quantity itself is new since 116; gate is the named-form "
     "list, not a re-grid of 130"),
    (134, "alternate-transcription core rerun",
     "bounded core families (sel9/H, arm-A assembly forms) on "
     "the 114 author-repo CSV rows exactly as published, FE0F "
     "row 171 included",
     "123 conditional exploits verified diffs; the as-published "
     "alternate whole is a different, named input"),
    (135, "author pack short posting pack",
     "Q10b/Q11/Q7/Q5 only, Q4 struck as answered; one owner "
     "action, does not post",
     "pack never posted; two entries decide retired/dying leads "
     "outright; 125 conditional prepares, this executes the cut"),
    (136, "coin and cracking-face disposition certificate",
     "last two unassigned elements: any unspent bounded "
     "measurement named and run, else formal retire-as-flavour "
     "certificate with evidence list",
     "2/15 unassigned is now the whole strict-verdict residue; "
     "closure prevents perpetual role hunting"),
    (137, "arm-B correspondence closure certificate",
     "if 126 negative: inventory every arm correspondence tested "
     "and certify none named remains; else exploit the signal",
     "P5 falsifier seat; prevents both re-grinds and silent "
     "arm-B assumptions in P1"),
    (138, "construction-order algebra with exact z",
     "structured k/d relation families implied by the s equation "
     "with z known: small-ratio and affine k-d relations beyond "
     "c, bounded and pre-registered",
     "exact z makes relation families testable that were "
     "z-blocked; c itself is retired and not re-run"),
    (139, "image-channel gated residual",
     "scalar follow-up only if 129 gates fired; else PNG "
     "cell-assignment v2 measurement with pre-registered control",
     "grey/coin/name lanes must not spawn grinding without "
     "signal; measurement first, stated in advance"),
    (140, "synthesis and Batch 15 ranking",
     "role re-audit, meta final ruling post-121, park criteria "
     "re-evaluated, Batch 15 ranked",
     "synthesis seats each re-test the verdict; 140 is the next "
     "named park point"),
]

DEAD_NOT_PROPOSED = [
    "signed-text/z layout hunting in any form (116 recovered exact "
    "z; Q4 answered by record)",
    "meta seats beyond 121 if it closes negative; c-specific hunts "
    "(103/104/111 dead; c is standard oracle only)",
    "arm assembly/pairing/transpose/prime/gap/second-difference "
    "re-grids, contiguous low-byte windows, unnamed sel9 transforms",
    "Kangaroo/DLP, hash grinding, tone-mean and grey re-tests "
    "without a fired gate",
]


def synthesis_pack():
    assert len(CONDITIONAL_LANES) == 9
    for lane in CONDITIONAL_LANES:
        assert lane
        print("conditional_lane_121_129 %s" % lane)
    print("conditional_on_121_129_negative=True live_lead_preempts=True")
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
          "unassigned=2_of_15 meta=CONDITIONAL_ON_121 "
          "c=RETIRED_AS_LEAD_ACTUAL exact_z=KNOWN")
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
    print("author_pack entries=12 answered_by_record=2 posted=0")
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
    assert [s[0] for s in BATCH14] == list(range(131, 141))
    for seat, title, deliverable, survives in BATCH14:
        assert title and deliverable and survives
        print("batch14 seat=%03d title=%s" % (seat, title))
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


def scope_rows(scope, byte):
    if scope == "full_plus1":
        return BY_POS[byte + 1]
    if scope == "full_or256":
        return BY_POS[byte if byte != 0 else 256]
    if scope == "armA_mod128":
        return ARM_A[byte % 128]
    if scope == "armB_mod128":
        return ARM_B[byte % 128]
    if scope == "armA_div2":
        return ARM_A[byte // 2]
    assert scope == "armB_div2"
    return ARM_B[byte // 2]


def family_z_selection(z):
    # Synthetic controls: scope mapping and picks on known rows.
    assert scope_rows("full_plus1", 0)[0] == 1
    assert scope_rows("full_plus1", 255)[0] == 256
    assert scope_rows("full_or256", 0)[0] == 256
    assert scope_rows("full_or256", 7)[0] == 7
    assert scope_rows("armA_mod128", 128) is ARM_A[0]
    assert scope_rows("armB_div2", 255) is ARM_B[127]
    fake = (0, "A", [0x1F600, 0x1F3FD, 0x200D], "abcde")
    assert pick_first(fake) == 0x00
    assert pick_last(fake) == 0x0D
    assert pick_second(fake) == 0xFD
    assert pick_sum(fake) == (0x00 + 0xFD + 0x0D) & 0xFF
    assert pick_xor(fake) == (0x00 ^ 0xFD ^ 0x0D)
    assert pick_name_len(fake) == 5
    assert pick_tone(fake) == 3
    assert pick_tone((0, "A", [0x1F600], "x")) == 0
    print("z_selection_controls_ok=True")
    z_bytes = z.to_bytes(32, "big")
    assert len(z_bytes) == 32
    sources = (("z", z_bytes), ("zrev", z_bytes[::-1]))
    scopes = ("full_plus1", "full_or256", "armA_mod128",
              "armB_mod128", "armA_div2", "armB_div2")
    picks = (("first", pick_first), ("last", pick_last),
             ("second", pick_second), ("sum", pick_sum),
             ("xor", pick_xor), ("namelen", pick_name_len),
             ("tone", pick_tone))
    for src_name, src in sources:
        for scope in scopes:
            selected = [scope_rows(scope, b) for b in src]
            assert len(selected) == 32
            orders = (("zorder", selected),
                      ("sortedpos",
                       sorted(selected, key=lambda r: r[0])))
            for pick_name, pick_fn in picks:
                for order_name, ordered in orders:
                    body = bytes(pick_fn(r) for r in ordered)
                    assert len(body) == 32
                    family = "zsel_%s_%s_%s_%s" % (
                        src_name, scope, pick_name, order_name)
                    check(family, int.from_bytes(body, "big"))
                    check(family, int.from_bytes(body, "little"))


def family_z_algebra(z):
    s_pad = int.from_bytes(bytes(23) + bytes(S_BYTES), "big")
    assert s_pad == S_REAL
    h_int = int.from_bytes(H_BODY, "big")
    values = [
        ("z", z),
        ("neg_z", -z),
        ("z_inv", oracle.inv(z, N)),
        ("neg_z_inv", -oracle.inv(z, N)),
        ("z_plus_s", z + S_REAL),
        ("z_minus_s", z - S_REAL),
        ("z_plus_r", z + R_REAL),
        ("z_minus_r", z - R_REAL),
        ("z_xor_r", z ^ R_REAL),
        ("z_xor_s", z ^ s_pad),
        ("z_xor_h", z ^ h_int),
        ("z_times_s", z * S_REAL),
        ("z_div_s", z * oracle.inv(S_REAL, N)),
        ("z_div_r", z * oracle.inv(R_REAL, N)),
        ("z_plus_s_div_r", (z + S_REAL) * oracle.inv(R_REAL, N)),
        ("z_minus_s_div_r", (z - S_REAL) * oracle.inv(R_REAL, N)),
    ]
    assert len(values) == 16
    for name, value in values:
        check("zalgebra_" + name, value)


def main():
    global R_POINT, Q_POINT
    started = time.time()
    R_POINT, Q_POINT, z = anchors()
    synthesis_pack()
    family_z_selection(z)
    family_z_algebra(z)
    total_gen = 0
    total_uniq = 0
    for family in sorted(STATS):
        gen, uniq, hits = STATS[family]
        total_gen += gen
        total_uniq += uniq
        print("family=%s generated=%d unique=%d hits=%d"
              % (family, gen, uniq, hits))
    # Exact: selection 2 sources x 6 scopes x 7 picks x 2 orders
    # x 2 byte orders = 336 in 168 families of 2; algebra 16 in
    # 16 families of 1. Total generated 352.
    zsel = [f for f in STATS if f.startswith("zsel_")]
    zalg = [f for f in STATS if f.startswith("zalgebra_")]
    assert len(zsel) == 168
    assert len(zalg) == 16
    for family in zsel:
        assert STATS[family][0] == 2, family
    for family in zalg:
        assert STATS[family][0] == 1, family
    assert total_gen == 352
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
