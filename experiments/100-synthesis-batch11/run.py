#!/usr/bin/env python3
"""Seat 100 synthesis + Batch 11 ranking (Batch 10).

Batches 01-09 are closed negative in ANALYSIS.md (hits=0; Batch 09
CI 48852690883 green first push: template ground-truth gate INVALID
with templates.json empty and glyph_claims=0, seeded RNG no signal,
bbox, H-bitmask, colour, geometric pairing, normalization census
changed_rows=0, wallet-format z past 76k cumulative signed variants,
angular and third-position streams dead; 157,501 generated /
~95,735 unique scalar checks + 3,047 unique wallet-format z;
4/15 unassigned, P1 > P6 > P5 stands; Q10 added to the unposted
author pack). Batch 10 seats 091-099 are parallel work NOT in this
tree at HEAD e165bab: quoted-context recovery for msg67146555 and
pages 3-7, prior-puzzle generation script retrieval and transfer,
bit-reversed and Gray-code index order reads, matrix transpose and
anti-diagonal reads, emoji name alphabetical rank stream,
equivalence class representative glyph stream, concatenated ZWJ
segment-length stream, ink-coverage and dark-ink fraction streams,
three-artifact combination stream. Every synthesis statement here
is conditional on 091-099 closing negative on those named lanes;
any live lead from them pre-empts this pack and the Batch 11
ranking. Lane titles are seat 090's Batch 10 ranking; if a parallel
seat's actual lane differs, the conditional statements attach to
the lane as named, not to the seat number.

This seat also tests one new bounded family not in the dead list:
prime-modulus residue streams. Per row, the first codepoint value
and the sum of codepoint values, each reduced modulo m for m in
the four largest primes below 256 (251, 241, 239, 233), over full /
reversed / arm-A / arm-B orders, every 32-byte window BE and LE.
Why it survives: the low byte is the residue modulo 256 and is dead
(seats 009/013), first differences modulo 256 are dead (071) and
prefix sums modulo 256 are dead (080), but the residue of the full
codepoint value under a prime modulus below 256 was never read as a
stream; the signed text itself says "modular values", and the rule
is a one-line author-script reduction with no hashing. Honest
limit: the modulus set is this seat's pre-registration (the four
largest primes that fit a byte), not an author-named constant, so a
negative closes exactly these four moduli and no others.
Construction is exact: 2 value forms x 4 moduli x (225 + 225 + 97 +
97) windows x 2 byte orders = 8 x 1,288 = 10,304 generated,
asserted in code. Unique candidates are at most the generated
count, so oracle multiplications stay under 11,000 by construction.
Residue census values are printed, never asserted: their distinct
counts are not known before CI and no guessed assert is allowed.

Park evaluation is honest but does not stop the programme: the
owner's standing order is to continue until solved, and that order
overrides the park criteria. This seat therefore ranks Batch 11
instead of parking.

Every unique candidate: one mul_jac, checked as k (x mod n == r,
z-free) and as d (compress == target). A hit prints HIT + family
only, never the scalar, never a WIF. Deterministic, pure stdlib,
exit 0 on a clean negative. No local execution was performed
(CI-only law); counts are exact by construction.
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
    assert HEADER == 39
    assert bytes(S_BYTES).hex() == "5b890b292ba1abd9b1"
    assert all(b % 2 == 1 for b in S_BYTES), "s bytes all odd"
    assert len(set(S_BYTES)) == 9
    assert SEL == [11, 41, 43, 91, 137, 161, 171, 177, 217]
    assert low_bytes([BY_POS[p] for p in SEL]) == H_BODY
    # H body on-curve via tools/oracle.py: decompress the 03-prefixed
    # body and require the compressed roundtrip to be byte-identical.
    h_point = oracle.decompress(bytes([3]) + H_BODY)
    assert oracle.compress(h_point) == bytes([3]) + H_BODY
    assert 0 not in H_BODY, "H has no zero byte"
    assert oracle.compress(oracle.mul_jac(1)) == bytes.fromhex(
        "0279be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798")
    assert len(ARM_A) == 128 and len(ARM_B) == 128
    assert all(BY_POS[p][1] == "A" for p in SEL), "sel9 all arm A"
    # Batch 09 closure anchors, exact strings from ANALYSIS.md.
    for needle in ("Batch 09 results (CI run 48852690883, green first "
                   "push, head 46571bf)",
                   "157,501 generated / ~95,735 unique",
                   "3,047 unique wallet-format z",
                   "ground truth gate INVALID (081)",
                   "templates.json ships",
                   "glyph_claims=0",
                   "Seeded RNG no signal (082):",
                   "43,362 order trials",
                   "bbox corner/dimension/aspect (083: 38,522/22,862,",
                   "H/h_y",
                   "bitmask + controls (084: 19,452/17,132;",
                   "colour channels (085: 28,832/5,377;",
                   "geometric arm pairing (086: 15,104/14,737;",
                   "mutual 74/126",
                   "partner_other=126/126",
                   "Unicode normalization (087: census changed_rows=0",
                   "cumulative signed dead >76k",
                   "angular sector/turn (089: 34,539/20,419)",
                   "(090: 3,864/2,146)",
                   "4/15 unassigned, P1 > P6 > P5 stands",
                   "add Q10 (referent) to unposted author pack"):
        assert needle in analysis, needle
    print("anchor_ok=True sel=%s batch09_closed=True"
          % ",".join(str(p) for p in SEL))


# element, status, delta after Batch 09 (+ conditional Batch 10)
ROLE_TABLE = [
    ("headline_market_sentence", "UNASSIGNED_STRICT",
     "seeded-RNG lane (082) dead unconditional: headline numbers as "
     "seed material spent with no signal in 43,362 trials; "
     "conditional three-artifact lane (099) would spend the signed "
     "text as a stream, not assign the sentence; wording still "
     "z-fodder only, bounded repairs exhausted"),
    ("headline_tail_no_loose_ends_no_hashing", "POINTER",
     "unchanged; excludes hash constructions; the residue family "
     "in this seat is a modular reduction, not a hash, and is "
     "consistent with the pointer"),
    ("date_2026_06_05", "UNASSIGNED_STRICT",
     "date-derived seeds spent inside the dead seeded-RNG lane "
     "(082); digits carry no proven role and no named repair "
     "remains after it; conditional Batch 10 lanes do not address "
     "the date"),
    ("separator_17_equals", "Z_FODDER",
     "unchanged; boundary assigned, count 17 arbitrary; no Batch "
     "09 or conditional Batch 10 lane assigns the count"),
    ("extra_LF", "ASSIGNED",
     "wallet-format z census (088) dead unconditional, cumulative "
     "signed dead space past 76k variants; exact signed bytes "
     "still unpinned, the z fork is the hardest open fact; no "
     "conditional Batch 10 lane is a z lane"),
    ("coin", "UNASSIGNED_STRICT",
     "coin-interior channel (064) dead in Batch 07; colour "
     "channels (085) dead unconditional by capacity, so the coin "
     "gains no colour role either; coin retired as data "
     "completely"),
    ("pgp_period_LF", "POINTER",
     "PGP packet selectors/pads dead (058); pointer at period+LF "
     "layout only, no unique payload; unchanged by Batch 09"),
    ("this_is_a_hint", "POINTER",
     "unchanged; post-hoc meta-pointer, absent from signed text; "
     "the third-one line remains audited separately, not as a "
     "16th element, and conditional quoted-context recovery (091) "
     "is the only lane that could assign it"),
    ("cracking_face", "UNASSIGNED_STRICT",
     "template ground-truth gate INVALID (081): templates.json "
     "empty, glyph_claims=0, so even image absence is unconfirmed "
     "by that route; referent still unidentified; conditional "
     "quoted-context recovery (091) could assign it from the "
     "record, and is assumed negative"),
    ("shuffle_rotate", "POINTER",
     "seeded-RNG lane (082) dead unconditional, spending the "
     "first concrete shuffle mechanism; conditional bit-reversed/"
     "Gray-code (093) and matrix transpose (094) lanes are the "
     "remaining exact-permutation mechanisms and are assumed "
     "negative; referent still unidentified"),
    ("skin_tones", "ASSIGNED",
     "normalization forms (087) dead unconditional with census "
     "changed_rows=0 in all four forms; template ground truth "
     "(081) invalid, so tones stay load-bearing and unconfirmed "
     "by glyph; MITM (047) stands"),
    ("count_256", "ASSIGNED",
     "byte-index capacity stands; seeded-RNG selection/order lane "
     "(082) dead unconditional, so how the 256 were selected and "
     "ordered stays unknown; conditional prior-script lane (092) "
     "is the remaining author-code route and is assumed negative"),
    ("arm_structure", "ASSIGNED",
     "bbox (083), colour channels (085), geometric pairing (086) "
     "and angular sector (089) dead unconditional; pairing was a "
     "genuinely new correspondence (mutual 74/126, "
     "partner_other=126/126) and still hits=0, so arm B remains "
     "unproven as data; conditional ink-coverage lane (098) "
     "assumed negative"),
    ("point_H", "ASSIGNED",
     "H-bitmask subset selection (084) dead unconditional, "
     "closing the last named H operation after H-as-selector "
     "(070, 079); checkpoint reading stands; no small relation "
     "(015), mirror dead (032), not a checksum (028)"),
    ("s_byte_order", "EXPLAINED_TRACE",
     "unchanged; sampling-order trace under P1; explained is "
     "not useful; third-position streams (090) dead unconditional "
     "close the bounded third-reading without touching the trace"),
]

# Author question pack status. Q1-Q9 drafted at seat 050, Q10 added
# at seat 090. None posted, none answered; posting is the owner's
# call. Each entry: id, fork it decides, status after Batch 09.
AUTHOR_PACK = [
    ("Q1_coin", "coin role",
     "UNPOSTED; coin interior (064) and colour channels (085) "
     "dead, so a flavour answer would retire the row and a data "
     "answer would need a mechanism no seat has named"),
    ("Q2_headline_date", "headline/date payload vs flavour",
     "UNPOSTED; seeded-RNG seeds from headline/date numbers dead "
     "(082); both rows stay unassigned strict"),
    ("Q3_cracking_face", "cracking-face referent",
     "UNPOSTED; template gate invalid (081) leaves even image "
     "absence unconfirmed; conditional record recovery (091) is "
     "the non-author route"),
    ("Q4_signed_bytes", "exact z; P6 necessity",
     "UNPOSTED; wallet-format census (088) dead, cumulative "
     "signed dead past 76k; still the highest-value either/or"),
    ("Q5_arm_b", "P1 vs P5; arm B role",
     "UNPOSTED; geometric pairing (086) dead, so arm B has no "
     "surviving data correspondence"),
    ("Q6_point_h", "H checkpoint intent (P1 core)",
     "UNPOSTED; H-selector (070, 079) and H-bitmask (084) both "
     "dead, consistent with checkpoint over operation"),
    ("Q7_k_or_d", "construction order; where the secret lives",
     "UNPOSTED; unchanged, decides which oracle lane matters"),
    ("Q8_normalization", "equivalence relation definition",
     "UNPOSTED; normalization census changed_rows=0 (087), so "
     "the named forms collapse nothing in this transcription"),
    ("Q9_shuffle_rotate", "shuffle/rotate referent",
     "UNPOSTED; seeded shuffle dead (082), conditional exact "
     "permutations (093, 094) assumed negative"),
    ("Q10_third_one", "third-one referent (msg67146555)",
     "UNPOSTED, added seat 090; third-position streams dead "
     "(090), quoted-list reading untestable until conditional "
     "record recovery (091); cheapest either/or in the pack"),
]

# Rank order P1 > P6 > P5, executed at seat 070 and confirmed
# unconditional after Batches 07, 08 and 09. Conditional on Batch 10
# closing negative, nothing reorders it. Batch 10 lanes that could
# pre-empt this order if live: 091 quoted context assigning the
# third-one line, 092 author generation script, 099 three-artifact
# combination requiring all three artifacts as data.
PIPELINES = [
    (1, "P1_subset_rejection_H_checkpoint_k_elsewhere",
     "all-odd s fingerprint (1/852 unrestricted successes), H "
     "length+on-curve cost, unsorted s, sel9 clean in "
     "adjudication (059); Batch 09 unconditional deaths do not "
     "weaken it and H-bitmask closing negative (084) fits "
     "checkpoint over operation; honest weakness deepened: the "
     "template gate is INVALID (081), so the one route that "
     "could remove the single-transcription conditional produced "
     "no evidence either way, and k elsewhere is still the least "
     "falsifiable clause in the programme",
     "a k extraction needing arm-B/non-arm-A data, or "
     "ground-truth proof that sel9/arm-A transcription rows are "
     "wrong (Batch 11 seat 101 unblocks that route)"),
    (2, "P6_second_channel_d_or_z",
     "second by the executed swap, on necessity: z unrecovered "
     "past 76k variants, wallet-format census (088) dead "
     "unconditional, removing the last cheap named z lane; "
     "honest weakness deepened again: its named second channels "
     "keep dying (coin 064, PNG filter/IDAT 069, ancillary "
     "payload empty by census, PGP 058, r/hash160 054, colour "
     "085); the promotion stays relative, not evidential",
     "recovery of exact signed bytes removes its necessity; "
     "that event remains the highest-value non-hit outcome"),
    (3, "P5_armA_assembly_armB_filler_or_second",
     "third, no named extraction left: arm-A assemblies (023), "
     "walks (034), length/gap (037), rank (038), sorted gaps "
     "(039), pair bits (043), MITM assembly (047), parameter "
     "grid (065), equivalence graph (068), delta (071), CLDR "
     "keyword (075), modifier position (076), mean grey (078) "
     "and prefix-integral (080) dead unconditional, and Batch 09 "
     "spent the arm-B correspondence itself: geometric pairing "
     "(086) was genuinely new and still hits=0; conditional "
     "Batch 10 stream lanes assumed negative",
     "any new named arm-A extraction with a prior the dead "
     "list does not already cover re-promotes it; unnamed "
     "arm-A grinding does not"),
]

# Park criteria from seat 050, evaluated honestly. The owner's
# standing order to continue until solved overrides parking.
PARK_EVAL = [
    ("criterion_1_batches_negative_no_proven_subresult",
     "MET_CONDITIONAL: Batches 05, 06, 07, 08 and 09 closed "
     "negative with no role-changing proven sub-result; Batch 09 "
     "facts (template gate invalid, RNG no signal, pairing "
     "census, normalization census) bound existing anchors and "
     "change no role or pipeline; Batch 10 seats 091-099 assumed "
     "negative"),
    ("criterion_2_author_unanswered",
     "NOT_MET: author questions Q1-Q10 drafted (050, 090) but "
     "not posted; no answer and no refusal exists; posting "
     "remains the owner's call and the one actionable park item; "
     "Batch 11 seat 103 makes the pack post-ready without "
     "posting it"),
    ("criterion_3_two_batches_no_lead_no_reduction",
     "PARTLY_MET: no live lead in Batches 05-10 (10 conditional) "
     "and the pipeline set {P1, P6, P5} has not reduced since "
     "the swap, but the hypothesis space reduced again in Batch "
     "09: seeded RNG, bbox, H-bitmask, colour, geometric "
     "pairing, normalization, wallet z, angular and "
     "third-position lanes all closed; reduction of space is "
     "not reduction of the set, so the criterion as written "
     "still does not fire cleanly"),
    ("verdict",
     "PARK_NOT_TRIGGERED on criteria alone (criterion 2 unmet, "
     "criterion 3 partly met); and in any case the owner "
     "standing order to continue until solved OVERRIDES parking, "
     "so Batch 11 is ranked and the programme continues "
     "regardless"),
]

# seat, title, falsifiable deliverable, why not already dead
BATCH11 = [
    (101, "template data derivation and seat 081 rerun",
     "derive templates.json from a pinned Twemoji v17.0 or "
     "Noto-class rendered set per the contract in that file, "
     "commit it as data with attribution, and rerun seat 081 "
     "unchanged; print the anchor gates and the per-row verdicts, "
     "or a route-by-route boundary if no pinned set is obtainable",
     "seat 081 gate is INVALID, not negative: templates.json "
     "empty, glyph_claims=0, geometry half passed; this is the "
     "only named route that removes the single-transcription "
     "conditional under every exact-form death and the P1 "
     "falsifier; no Batch 10 lane is a ground-truth lane"),
    (102, "human adjudication sheet for suspect rows",
     "print cell coordinates and a decision sheet for the "
     "adjudication suspects (arm A 2, arm B 5, seat 059), the "
     "non-RGI rows 9/52/244 and the sel9 rows as controls; crops "
     "are delivered to the owner out of repo, never committed, "
     "and the owner's per-row verdict is recorded verbatim",
     "glyph shape re-ID (024) and the template gate (081) both "
     "failed as machines; the owner's eyes are the remaining "
     "adjudicator and have never been given the named suspect "
     "set as one bounded sheet; conditional record recovery "
     "(091) is text, not image adjudication"),
    (103, "author pack Q1-Q10 post-ready decision pack",
     "final post-ready wording of Q1-Q10 with the fork map "
     "updated after Batch 09, a short three-question version "
     "(Q4, Q10, Q6) and the exact either/or each answer decides; "
     "the seat does not post it and prints the pack shape only",
     "the pack has been unposted since seat 050 and Q10 was "
     "added at seat 090 without final wording; park criterion 2 "
     "cannot fire until the owner can post in one step; no "
     "grinding seat substitutes for an author either/or"),
    (104, "second-difference streams",
     "per-row second differences of first-codepoint and "
     "codepoint-sum values modulo 256, full/reversed/arm orders, "
     "windows counted, first-difference control stream printed "
     "for comparison",
     "seat 071 closed first differences unconditional and named "
     "second differences as its untested residue; prefix-integral "
     "streams (080) are the inverse operation, not the second "
     "difference"),
    (105, "concatenated ZWJ segment-head stream",
     "every ZWJ segment head codepoint low byte in draw order as "
     "one concatenated stream, plus arm subsequences, windows "
     "counted with the segment census printed first so the stream "
     "length is derived, not assumed",
     "seat 076 read per-row second and last segment heads and "
     "seat 090 the per-row third; conditional seat 097 reads "
     "segment lengths; the concatenated heads are a longer stream "
     "no seat read"),
    (106, "adjacent-row edit-distance stream",
     "Levenshtein distance and codepoint-multiset symmetric "
     "difference between consecutive rows, and between "
     "arm-consecutive rows, as one byte per adjacent pair, "
     "windows counted, distance census printed first",
     "seat 043 packed pair relation bits for A/B pairs and seat "
     "071 read value deltas; edit distance between neighbouring "
     "sequences is a different quantity and is not named in the "
     "dead list"),
    (107, "recurrence-gap stream",
     "per row, distance to the previous occurrence of the same "
     "153-class, same 129-class and same stripped base, sentinel "
     "0 when first occurrence, full and arm orders, windows "
     "counted, first-occurrence census printed first",
     "seat 053 read novelty bits and seat 057 first/last "
     "occurrence positions; the gap to the previous occurrence "
     "itself was never the stream"),
    (108, "per-cell distinct-grey and grey-entropy streams",
     "per image cell, distinct grey-level count and grey "
     "histogram entropy quantized to bytes at pre-registered "
     "scales, draw and arm orders, windows counted, census "
     "printed first",
     "seat 029 used grey histograms for tone inference, 046 "
     "modal/centre grey, 078 mean grey, 085 colour channels and "
     "conditional 098 thresholded ink fraction; distinct count "
     "and entropy are distinct measured quantities from every "
     "luminance statistic; transcription-immune"),
    (109, "name token-length concatenated stream",
     "every name token length in draw order as one byte per "
     "token, plus arm subsequences, windows counted with the "
     "token census printed first so the stream length is derived, "
     "not assumed",
     "seat 055 read name-token dictionary ids and initials, 040 "
     "whole-name length metrics and conditional 095 whole-name "
     "rank; the concatenated token lengths are a longer stream "
     "no seat read"),
    (110, "synthesis and Batch 12 ranking",
     "role table re-audit after Batch 11, template and "
     "adjudication verdicts folded in, pipeline re-rank, park "
     "criteria re-evaluated under the standing order; Batch 12 "
     "seats ranked with falsifiers",
     "synthesis seats 030/040/050/060/070/080/090/100 each "
     "re-tested the verdict against new batches; 110 does the "
     "same for Batch 11 and keeps the programme honest"),
]

DEAD_NOT_PROPOSED = [
    "coin, headline, date and cracking-face role hunting: "
    "repairs exhausted unconditional (064, 065, 077, 082, 085); "
    "seats 101-103 are ground truth, human adjudication and "
    "record/author routes, not role hunting",
    "arm-A assembly re-runs in any covered form and unnamed "
    "sel9 transforms: P5 stays demoted until a new named "
    "extraction appears; geometric pairing re-grids are dead "
    "(086) including partner index-delta streams",
    "Kangaroo/interval DLP, hash grinding, meta-clue revival, "
    "tone-mean re-tests, contiguous low-byte window re-runs "
    "(013 dead), r/hash160/PGP/H byte-selector re-runs "
    "(054/058/070/079/084 dead), seeded-RNG re-grids (082 dead)",
    "third-one re-grids: stride-3, third-selected, "
    "third-operation and third-position forms are dead "
    "(026/013/032/090); only quoted-context recovery and Q10 "
    "remain, both already ranked",
]


def synthesis_pack():
    counts = {}
    for name, status, delta in ROLE_TABLE:
        assert name and status and delta
        counts[status] = counts.get(status, 0) + 1
        print("role element=%s status=%s" % (name, status))
    assert len(ROLE_TABLE) == 15
    unassigned = [r[0] for r in ROLE_TABLE
                  if r[1] == "UNASSIGNED_STRICT"]
    assert unassigned == ["headline_market_sentence", "date_2026_06_05",
                          "coin", "cracking_face"]
    print("role_counts=%s elements=%d unassigned=%s"
          % (sorted(counts.items()), len(ROLE_TABLE),
             ",".join(unassigned)))
    print("verdict_strict_no_useless=FALSIFIED_CONDITIONAL "
          "unassigned=4_of_15 "
          "repairs_exhausted=coin,headline,date,cracking_face")
    assert [q[0] for q in AUTHOR_PACK] == [
        "Q1_coin", "Q2_headline_date", "Q3_cracking_face",
        "Q4_signed_bytes", "Q5_arm_b", "Q6_point_h", "Q7_k_or_d",
        "Q8_normalization", "Q9_shuffle_rotate", "Q10_third_one"]
    for qid, fork, status in AUTHOR_PACK:
        assert fork and status.startswith("UNPOSTED")
        print("author_question id=%s fork=%s status=UNPOSTED"
              % (qid, fork))
    print("author_pack questions=10 posted=0 answered=0")
    assert [p[0] for p in PIPELINES] == [1, 2, 3]
    assert PIPELINES[1][1].startswith("P6")
    assert PIPELINES[2][1].startswith("P5")
    for rank, name, basis, falsifier in PIPELINES:
        assert basis and falsifier
        print("pipeline rank=%d name=%s" % (rank, name))
    print("pipeline_order=P1,P6,P5 swap=EXECUTED_BATCH07")
    assert len(PARK_EVAL) == 4
    for key, verdict in PARK_EVAL:
        assert verdict
        print("park_eval %s=%s" % (key, verdict))
    print("standing_order_overrides_park=True programme_continues=True")
    assert [s[0] for s in BATCH11] == list(range(101, 111))
    for seat, title, deliverable, survives in BATCH11:
        assert title and deliverable and survives
        print("batch11 seat=%03d title=%s" % (seat, title))
    for line in DEAD_NOT_PROPOSED:
        print("not_proposed %s" % line)


STATS = {}
SEEN = set()
HITS = 0
MULS = 0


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
    MULS += 1
    point = oracle.mul_jac(value)
    is_k = (point[0] % N) == R_REAL
    is_d = oracle.compress(point) == oracle.TARGET_PUBKEY
    if is_k or is_d:
        hits += 1
        HITS += 1
        print("HIT family=%s as_k=%s as_d=%s" % (family, is_k, is_d))
    STATS[family] = (gen, uniq, hits)


def first_value(row):
    return row[2][0]


def sum_value(row):
    return sum(row[2])


MODULI = (251, 241, 239, 233)


def family_prime_residues():
    orders = (ROWS, list(reversed(ROWS)), ARM_A, ARM_B)
    assert [len(o) for o in orders] == [256, 256, 128, 128]
    # Synthetic controls only: residue arithmetic on known values,
    # never a guessed census count.
    for m in MODULI:
        assert (m + 5) % m == 5
        assert (2 * m) % m == 0
        assert (m - 1) % m == m - 1
    print("residue_controls_ok=True moduli=%s"
          % ",".join(str(m) for m in MODULI))
    value_forms = (("first", first_value), ("sum", sum_value))
    for form_name, extract in value_forms:
        for m in MODULI:
            family = "mod%d_%s" % (m, form_name)
            stream_all = bytes(extract(r) % m for r in ROWS)
            assert len(stream_all) == 256
            assert max(stream_all) < m
            # Census only: distinct-residue counts are printed for
            # CI, never asserted, since they are not known in
            # advance.
            print("residue_census family=%s distinct=%d max=%d"
                  % (family, len(set(stream_all)), max(stream_all)))
            for rows in orders:
                stream = bytes(extract(r) % m for r in rows)
                assert len(stream) == len(rows)
                for start in range(len(stream) - 31):
                    body = stream[start:start + 32]
                    assert len(body) == 32
                    check(family, int.from_bytes(body, "big"))
                    check(family, int.from_bytes(body, "little"))


def main():
    started = time.time()
    anchors()
    synthesis_pack()
    family_prime_residues()
    total_gen = 0
    total_uniq = 0
    for family in sorted(STATS):
        gen, uniq, hits = STATS[family]
        total_gen += gen
        total_uniq += uniq
        print("family=%s generated=%d unique=%d hits=%d"
              % (family, gen, uniq, hits))
    # Exact generated counts by construction: per family,
    # (225 + 225 + 97 + 97) windows x 2 byte orders = 1,288.
    # Eight families (2 value forms x 4 moduli): 10,304 total.
    assert len(STATS) == 8
    for family in STATS:
        assert STATS[family][0] == 1288, family
    assert total_gen == 10304
    assert MULS == total_uniq
    assert MULS < 11000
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
