#!/usr/bin/env python3
"""Seat 090 synthesis + Batch 10 ranking (Batch 09).

Batches 01-08 are closed negative in ANALYSIS.md (hits=0; Batch 08
CI 48847537898 green: codepoint deltas, BIP322 z, non-RGI repair,
16-bit formula coords, CLDR keywords, modifier position/component,
author census, mean grey, H-selector depth3/arm and prefix-integral
streams all dead; cumulative signed dead space past 73k variants;
new author line "The third one helps as well.", msg67146555,
referent open; role verdict 4/15 unassigned; pipeline order
P1 > P6 > P5 stands). Batch 09 seats 081-089 are parallel work NOT
in this tree at HEAD 12d07e7: rendered-template transcription
ground truth, seeded RNG generation-script reconstruction,
bbox-corner/dimension streams, H-bitmask subset selection,
per-channel colour mean streams, geometric nearest-neighbour arm
pairing, Unicode normalization-form streams, wallet signing-format
z census, angular sector/turn-index streams. Every synthesis
statement here is conditional on 081-089 closing negative on those
named lanes; any live lead from them pre-empts this pack and the
Batch 10 ranking. Lane titles are seat 080's Batch 09 ranking; if a
parallel seat's actual lane differs, the conditional statements
attach to the lane as named, not to the seat number.

This seat also enumerates referent hypotheses for "The third one
helps as well." (HINTS.md, seat 077 census) and tests the one
bounded family among them that the dead list does not already
cover: third-position streams. Per row: third codepoint low byte,
third ZWJ-segment head low byte, and third UTF-8 byte of the row
sequence, each with sentinel 0 when absent, over full / reversed /
arm-A / arm-B orders, every 32-byte window BE and LE. Why it
survives: seat 076 read second and last component low bytes under
both component readings, never the third; seat 017 read
concatenated UTF-8 streams, never the per-row third byte isolated;
stride-3 row reads are a different quantity and are dead (026).
Construction is exact: 3 families x (225 + 225 + 97 + 97) windows
x 2 byte orders = 3 x 1,288 = 3,864 generated, asserted in code.
Unique candidates are at most the generated count, so oracle
multiplications stay under 10,000 by construction. Present/absent
census counts are printed, never asserted: their values are not
known before CI and no guessed assert is allowed.

Park evaluation is honest but does not stop the programme: the
owner's standing order is to continue until solved, and that order
overrides the park criteria. This seat therefore ranks Batch 10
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


def on_curve_body(body):
    if len(body) != 32:
        return False
    x = int.from_bytes(body, "big")
    if x >= P:
        return False
    y2 = (pow(x, 3, P) + 7) % P
    y = pow(y2, (P + 1) // 4, P)
    return (y * y) % P == y2


def read_text(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return f.read()


def anchors():
    analysis = read_text("ANALYSIS.md")
    hints = read_text("HINTS.md")
    assert HEADER == 39
    assert all(b % 2 == 1 for b in S_BYTES), "s bytes all odd"
    assert len(set(S_BYTES)) == 9
    assert SEL == [11, 41, 43, 91, 137, 161, 171, 177, 217]
    assert SEL[2] == 43, "third selected, ascending"
    assert S_BYTES[2] == 11, "third selected, s order"
    assert low_bytes([BY_POS[p] for p in SEL]) == H_BODY
    assert on_curve_body(H_BODY), "H on curve"
    assert 0 not in H_BODY, "H has no zero byte"
    assert oracle.compress(oracle.mul_jac(1)) == bytes.fromhex(
        "0279be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798")
    assert len(ARM_A) == 128 and len(ARM_B) == 128
    assert all(BY_POS[p][1] == "A" for p in SEL), "sel9 all arm A"
    # Batch 08 closure anchors, exact strings from ANALYSIS.md.
    for needle in ("Batch 08 results", "48847537898",
                   "367,406 generated",
                   "codepoint deltas (071:",
                   "cumulative signed dead >73k",
                   "non-RGI rows",
                   "16-bit formula coords (074:",
                   "253/256 exact CLDR 47-49",
                   "position/component (076: 22,032/13,669)",
                   "(077: 24 posts censused",
                   "mean-grey stream (078:",
                   "H-selector depth3 capped",
                   "prefix-integral streams (080:",
                   "The third one helps as well.",
                   "msg67146555",
                   "4/15 unassigned, P1 > P6 > P5 stands"):
        assert needle in analysis, needle
    assert "The third one helps as well." in hints
    assert "2026-09-15" in hints
    print("anchor_ok=True sel=%s batch08_closed=True third_line=True"
          % ",".join(str(p) for p in SEL))


# element, status, delta after Batch 08 (+ conditional Batch 09)
ROLE_TABLE = [
    ("headline_market_sentence", "UNASSIGNED_STRICT",
     "no Batch 08 lane assigns it; census parameters (077) dead "
     "unconditional; conditional seeded-RNG lane (082) would also "
     "spend headline numbers as seed material; wording still "
     "z-fodder only, bounded repairs exhausted"),
    ("headline_tail_no_loose_ends_no_hashing", "POINTER",
     "unchanged; excludes hash constructions"),
    ("date_2026_06_05", "UNASSIGNED_STRICT",
     "census parameters (077) dead unconditional; conditional "
     "seeded-RNG lane (082) spends date-derived seeds; digits "
     "carry no proven role and no named repair remains after it"),
    ("separator_17_equals", "Z_FODDER",
     "unchanged; boundary assigned, count 17 arbitrary; census "
     "grid (077) spent 17 as a parameter, dead"),
    ("extra_LF", "ASSIGNED",
     "BIP322/signing-standard z (072) dead unconditional, "
     "cumulative signed dead space past 73k variants; conditional "
     "wallet-format z census (088) assumed negative; exact signed "
     "bytes still unpinned, the z fork is the hardest open fact"),
    ("coin", "UNASSIGNED_STRICT",
     "coin-interior channel (064) dead unconditional in Batch 07 "
     "and no Batch 08 lane reopened it; coin retired as data "
     "completely; conditional Batch 09 lanes do not address it"),
    ("pgp_period_LF", "POINTER",
     "PGP packet selectors/pads dead (058); pointer at "
     "period+LF layout only, no unique payload"),
    ("this_is_a_hint", "POINTER",
     "unchanged; post-hoc meta-pointer, absent from signed text; "
     "the third-one line is the same class of statement and is "
     "audited separately, not as a 16th element"),
    ("cracking_face", "UNASSIGNED_STRICT",
     "author census (077) dead unconditional as a context lane: "
     "standalone question, no recorded follow-up, U+1FAEB absent "
     "from transcription with Emoji-17 neighbours present; "
     "conditional template lane (081) could confirm image "
     "absence but names no role; referent unidentified"),
    ("shuffle_rotate", "POINTER",
     "delta streams (071) dead unconditional; conditional "
     "seeded-RNG lane (082) is the first concrete mechanism "
     "proposed for the shuffle pointer and is assumed negative; "
     "referent still unidentified"),
    ("skin_tones", "ASSIGNED",
     "CLDR keywords (075) and modifier position/component (076) "
     "dead unconditional; conditional template ground truth "
     "(081) and normalization forms (087) assumed negative; "
     "tones load-bearing, MITM (047) stands"),
    ("count_256", "ASSIGNED",
     "byte-index capacity stands; conditional seeded-RNG lane "
     "(082) spends the selection/order mechanism question and "
     "is assumed negative; how the 256 were selected and "
     "ordered stays unknown"),
    ("arm_structure", "ASSIGNED",
     "16-bit formula coords (074), mean grey (078) and "
     "H-selector arm forms (079) dead unconditional; conditional "
     "bbox (083), colour channels (085), geometric pairing (086) "
     "and angular sector (089) lanes assumed negative; arm B "
     "still unproven as data"),
    ("point_H", "ASSIGNED",
     "H-selector depth3 and arm-restricted forms (079) dead "
     "unconditional, closing H-as-selector in its named forms; "
     "prefix-integral streams (080) dead; conditional H-bitmask "
     "lane (084) is a different operation and is assumed "
     "negative; checkpoint reading stands"),
    ("s_byte_order", "EXPLAINED_TRACE",
     "unchanged; sampling-order trace under P1; explained is "
     "not useful"),
]

# Referent hypotheses for "The third one helps as well."
# (2026-09-15, msg67146555; HINTS.md; seat 077 census: quoted post
# not in obtainable record). Classes: TESTED_HERE is the bounded
# family in this seat; DEAD_ALREADY is closed by a named seat;
# CHRONOLOGY_DEAD cannot be the referent on the date spoken;
# OUR_LABEL is an enumeration the author never made;
# UNTESTABLE_RECORD needs the quoted context (Batch 10 seat 091);
# NO_MECHANISM names no falsifiable extraction.
THIRD_HYPOTHESES = [
    ("third_clue_in_quoted_list", "UNTESTABLE_RECORD",
     "most literal grammar: as-well implies an enumeration in "
     "the quoted post seat 077 could not fetch; no test is "
     "possible until that context is recovered"),
    ("third_artifact_text_signature_image", "NO_MECHANISM",
     "third artifact is the image on the natural OP order; the "
     "image is already the centre of every pipeline, so this "
     "reading assigns nothing new and names no extraction"),
    ("third_hint_chronologically", "UNTESTABLE_RECORD",
     "grouping of author hint posts before 2026-09-15 is "
     "ambiguous (missing char, direct/indirect clues and PGP "
     "all land 2026-06-21); no unique third exists to test"),
    ("third_author_emoji", "CHRONOLOGY_DEAD",
     "only shuffle and rotate precede 2026-09-15 in the census; "
     "cracking face (2026-10-07) and think/box (2026-11-18) "
     "postdate the sentence, so a third author emoji did not "
     "yet exist to be referred to"),
    ("third_element_of_role_table", "OUR_LABEL",
     "the 15-element table is this programme's enumeration, not "
     "the author's; its third row (date) is unassigned with "
     "parameter lanes dead (065, 077) in any case"),
    ("third_pipeline_P3", "OUR_LABEL",
     "pipeline labels P1-P6 are this programme's, coined after "
     "the sentence; P3 tone-tweak rejection also stays retired "
     "on its own evidence (050)"),
    ("third_arm", "DEAD_ALREADY",
     "arms are exactly 128/128, so no literal third arm exists; "
     "the candidate third streams are spent: coin centre (064), "
     "H selector (070, 079), arm relation bits (043), with "
     "H-bitmask conditional (084)"),
    ("third_selected_emoji_or_s_byte", "DEAD_ALREADY",
     "third ascending is position 43, third in s order is 11, "
     "both asserted in anchors; anchored windows are contiguous "
     "reads (013 dead) and sel9 transforms, error neighbourhood "
     "and MITM assembly are dead (021, 022, 027, 047)"),
    ("every_third_row_stride3", "DEAD_ALREADY",
     "emoji-strided reads at stride 3 with residue starts are "
     "dead (026), as are arm-A stride forms (023) and census "
     "stride 3 (077)"),
    ("third_codepoint_segment_utf8_byte", "TESTED_HERE",
     "per-row third codepoint, third ZWJ-segment head and third "
     "UTF-8 byte streams; seat 076 read second and last "
     "components only, seat 017 concatenated UTF-8 only; this "
     "is the one bounded third-reading the dead list misses"),
    ("third_sentence_or_trusted_third_party", "NO_MECHANISM",
     "the signed text contains a trusted third party and its "
     "third sentence is z-fodder; word-level z (025) and "
     "headline parameters (065) are dead and no extraction "
     "mechanism is named by the pun reading"),
    ("third_operation_after_shuffle_rotate", "DEAD_ALREADY",
     "a third operation after shuffle and rotate (flip, mirror, "
     "reverse) is spent: mirror point and assemblies (032), "
     "permutation and walk families (014, 027, 034), with "
     "seeded shuffle conditional (082)"),
]

# Rank order P1 > P6 > P5, executed at seat 070 and confirmed
# unconditional after Batch 08. Conditional on Batch 09 closing
# negative, nothing reorders it: Batch 08 spent more extraction
# forms (071, 074, 075, 076, 078) without naming a surviving P5
# extraction, spent BIP322 (072) while leaving P6 necessity
# intact, and closed H-as-selector (079), consistent with H as
# checkpoint under P1. Batch 09 lanes that could pre-empt this
# order if live: 081 ground truth against P1, 086 geometric
# pairing for arm B, 088 z recovery against P6 necessity.
PIPELINES = [
    (1, "P1_subset_rejection_H_checkpoint_k_elsewhere",
     "all-odd s fingerprint (1/852 unrestricted successes), H "
     "length+on-curve cost, unsorted s, sel9 clean in "
     "adjudication (059); Batch 08 unconditional deaths and "
     "conditional Batch 09 deaths do not weaken it; H-selector "
     "closing at depth 3 (079) fits checkpoint over selector; "
     "honest weakness: no second transcription exists (062), so "
     "every exact-form death stays conditional on one "
     "transcription, and k elsewhere is still the least "
     "falsifiable clause in the programme",
     "a k extraction needing arm-B/non-arm-A data, or "
     "ground-truth proof that sel9/arm-A transcription rows "
     "are wrong (conditional lane 081)"),
    (2, "P6_second_channel_d_or_z",
     "second by the executed swap, on necessity: z unrecovered "
     "past 73k variants, BIP322 lane (072) dead unconditional, "
     "conditional wallet-format census (088) assumed negative; "
     "honest weakness deepened: its named second channels keep "
     "dying (coin 064, PNG filter/IDAT 069, ancillary payload "
     "empty by census, PGP 058, r/hash160 054); the promotion "
     "stays relative, not evidential",
     "recovery of exact signed bytes removes its necessity; "
     "that event remains the highest-value non-hit outcome"),
    (3, "P5_armA_assembly_armB_filler_or_second",
     "third, no named extraction left: arm-A assemblies (023), "
     "walks (034), length/gap (037), rank (038), sorted gaps "
     "(039), pair bits (043), MITM assembly (047), parameter "
     "grid (065), equivalence graph (068) dead unconditional, "
     "and delta (071), CLDR keyword (075), modifier position "
     "(076), mean grey (078) and prefix-integral (080) forms "
     "dead unconditional in Batch 08; conditional Batch 09 "
     "forms assumed negative",
     "any new named arm-A extraction with a prior the dead "
     "list does not already cover re-promotes it; unnamed "
     "arm-A grinding does not"),
]

# Park criteria from seat 050, evaluated honestly. The owner's
# standing order to continue until solved overrides parking.
PARK_EVAL = [
    ("criterion_1_batches_negative_no_proven_subresult",
     "MET_CONDITIONAL: Batches 05, 06, 07 and 08 closed "
     "negative with no role-changing proven sub-result; Batch "
     "08 census facts (third-one line, CLDR coverage 253/256, "
     "non-RGI repair census) bound existing anchors and change "
     "no role or pipeline; Batch 09 seats 081-089 assumed "
     "negative"),
    ("criterion_2_author_unanswered",
     "NOT_MET: author questions Q1-Q9 were drafted (050) but "
     "not posted; no answer and no refusal exists; the census "
     "(077) is not an author answer; a tenth question, the "
     "third-one referent, now belongs in that pack; posting "
     "remains the owner's call and the one actionable park item"),
    ("criterion_3_two_batches_no_lead_no_reduction",
     "PARTLY_MET: no live lead in Batches 05-09 (09 "
     "conditional) and the pipeline set {P1, P6, P5} has not "
     "reduced since the swap, but the hypothesis space reduced "
     "again in Batch 08: BIP322 z, delta, CLDR keyword, "
     "modifier, grey and H-selector depth3 lanes all closed; "
     "reduction of space is not reduction of the set, so the "
     "criterion as written still does not fire cleanly"),
    ("verdict",
     "PARK_NOT_TRIGGERED on criteria alone (criterion 2 "
     "unmet, criterion 3 partly met); and in any case the "
     "owner standing order to continue until solved OVERRIDES "
     "parking, so Batch 10 is ranked and the programme "
     "continues regardless"),
]

# seat, title, falsifiable deliverable, why not already dead
BATCH10 = [
    (91, "quoted-context recovery for msg67146555 and pages 3-7",
     "recover the quoted post the third-one sentence answers "
     "and census non-hint author posts on thread pages 3-7 via "
     "archive, mirror and search-index routes; print recovered "
     "context or a route-by-route boundary proof; any new "
     "author statement is censused with numbers and emoji",
     "seat 077 named this exact residual: census complete over "
     "the obtainable record only, pages 3-7 uncensused, "
     "third-one referent not in record; no Batch 09 lane is a "
     "record-recovery lane; highest information value in the "
     "batch because it can assign the third-one line and the "
     "cracking face at once"),
    (92, "prior-puzzle generation script retrieval and transfer",
     "retrieve the 80-bit generation script text the author "
     "posted 2024-11-04 from archive and secondary records; "
     "print its RNG, ordering and index-base structure, then "
     "run counted transfer tests of that structure on the Phy "
     "transcription; a failed retrieval prints the boundary",
     "seat 049 used prior-puzzle style priors and seat 077 "
     "recorded the script text as still not retrieved; "
     "conditional lane 082 searches seeded shuffles of Phy "
     "universes, which is not the author's own script; the "
     "script is the one author-code artifact never read"),
    (93, "bit-reversed and Gray-code index order reads",
     "reorder the 256 rows by 8-bit index bit-reversal and by "
     "Gray code of index, plus arm-restricted 7-bit forms; "
     "first/last/sum low-byte streams, every 32-byte window "
     "counted, permutation census printed first",
     "256 is exactly 2^8, so index-bit permutations are exact "
     "shuffles with no padding choice, matching the shuffle "
     "pointer; seat 026 read constant strides and diagonals, "
     "014 riffles, 034 variable-step walks; no seat permuted "
     "rows by index bits; conditional 082 is seeded RNG "
     "shuffle, a different mechanism"),
    (94, "matrix transpose and anti-diagonal reads",
     "lay the 256 rows out as 16x16, 8x32 and 32x8 matrices in "
     "draw order; transpose and anti-diagonal traversals as "
     "first/last/sum low-byte streams, windows counted, "
     "traversal census printed",
     "seat 026 named strides at and above 10 as its residual "
     "and a transpose traversal is not a stride gather of 32; "
     "seat 021 transposed the sel9 body only; seat 019 read "
     "matrix geometries on the meta-clue, not the emoji stream"),
    (95, "emoji name alphabetical rank stream",
     "rank each row by full CSV name among the 256, position "
     "tie-break, rank and reverse-rank bytes in draw and arm "
     "orders, windows counted, name-distinctness census "
     "printed first",
     "seat 055 read name-token dictionary ids and initials, "
     "040 name length metrics; the rank of the whole name was "
     "never a stream, and seat 066 found its only order signal "
     "in name_alpha (max rho 0.2074), which motivates reading "
     "name rank as data rather than as generation order"),
    (96, "equivalence class representative glyph stream",
     "per row, first-codepoint low byte of the first-"
     "occurrence representative of its 153-class and 129-class, "
     "draw and arm orders, windows counted, representative "
     "census printed",
     "seat 057 read representative position, 056 class size, "
     "018 class id; the representative glyph identity itself "
     "was never the stream; proof-of-equivalence names exactly "
     "this collapse to a representative"),
    (97, "concatenated ZWJ segment-length stream",
     "every ZWJ segment length in draw order as one byte per "
     "segment, plus arm subsequences, windows counted with "
     "segment census printed first so the stream length is "
     "derived, not assumed",
     "seat 076 read per-row segment count and a capped "
     "length-pattern byte; the concatenated segment lengths "
     "are a longer stream no seat read; conditional 087 "
     "normalization forms are a different dataset"),
    (98, "ink-coverage and dark-ink fraction streams",
     "per-cell ink coverage and dark-ink fraction quantized "
     "to bytes at pre-registered thresholds, draw and arm "
     "orders, windows counted, coverage census printed first",
     "seat 024 used ink area as a glyph-ID descriptor, never "
     "as a scalar stream; 046 read modal and centre grey, 078 "
     "mean grey, conditional 083 bbox dimensions and 085 "
     "channel means; thresholded area fraction is a distinct "
     "measured quantity from every luminance statistic"),
    (99, "three-artifact combination stream",
     "signed-text bytes tiled, signature bytes tiled and image "
     "first-codepoint low-byte stream combined bytewise by XOR, "
     "add and subtract in all artifact orders, windows "
     "counted; this executes the third-artifact reading of "
     "the third-one line as a mechanism",
     "seat 040 tiled single artifact pads over four fixed "
     "bases and 033 tested a bounded second-channel pool; no "
     "seat combined all three artifacts as equal streams; "
     "conditional 088 is wallet z formats, not artifact "
     "combination"),
    (100, "synthesis and Batch 11 ranking",
     "role table re-audit after Batch 10, third-one verdict "
     "updated from seat 091, pipeline re-rank, park criteria "
     "re-evaluated under the standing order; Batch 11 seats "
     "ranked with falsifiers",
     "synthesis seats 030/040/050/060/070/080/090 each "
     "re-tested the verdict against new batches; 100 does the "
     "same for Batch 10 and keeps the programme honest"),
]

DEAD_NOT_PROPOSED = [
    "coin, headline, date and cracking-face role hunting: "
    "repairs exhausted unconditional (064, 065, 077); no seat "
    "budget without a new named mechanism, and seat 091 is "
    "record recovery, not role hunting",
    "arm-A assembly re-runs in any covered form and unnamed "
    "sel9 transforms: P5 stays demoted until a new named "
    "extraction appears",
    "Kangaroo/interval DLP, hash grinding, meta-clue revival, "
    "tone-mean re-tests, contiguous low-byte window re-runs "
    "(013 dead), r/hash160/PGP/H byte-selector re-runs "
    "(054/058/070/079 dead)",
    "third-one re-grids: stride-3, third-selected and "
    "third-operation forms are dead as named in the hypothesis "
    "table; only the third-position streams in this seat and "
    "context recovery in seat 091 are new",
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
    classes = ("TESTED_HERE", "DEAD_ALREADY", "CHRONOLOGY_DEAD",
               "OUR_LABEL", "UNTESTABLE_RECORD", "NO_MECHANISM")
    for name, klass, basis in THIRD_HYPOTHESES:
        assert name and basis
        assert klass in classes, klass
        print("third_hypothesis name=%s kind=%s" % (name, klass))
    tested = [h[0] for h in THIRD_HYPOTHESES
              if h[1] == "TESTED_HERE"]
    assert tested == ["third_codepoint_segment_utf8_byte"]
    print("third_hypotheses=%d tested_here=%s"
          % (len(THIRD_HYPOTHESES), ",".join(tested)))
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
    assert [s[0] for s in BATCH10] == list(range(91, 101))
    for seat, title, deliverable, survives in BATCH10:
        assert title and deliverable and survives
        print("batch10 seat=%03d title=%s" % (seat, title))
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


def third_codepoint_byte(row):
    cps = row[2]
    if len(cps) >= 3:
        return cps[2] & 0xFF
    return 0


def third_segment_byte(row):
    segments = [[]]
    for cp in row[2]:
        if cp == 0x200D:
            segments.append([])
        else:
            segments[-1].append(cp)
    if len(segments) >= 3 and segments[2]:
        return segments[2][0] & 0xFF
    return 0


def third_utf8_byte(row):
    data = "".join(chr(cp) for cp in row[2]).encode("utf-8")
    if len(data) >= 3:
        return data[2]
    return 0


def family_third_streams():
    orders = (ROWS, list(reversed(ROWS)), ARM_A, ARM_B)
    assert [len(o) for o in orders] == [256, 256, 128, 128]
    extractors = (("third_codepoint", third_codepoint_byte),
                  ("third_segment", third_segment_byte),
                  ("third_utf8", third_utf8_byte))
    # Controls from transcription rows 1-2, read directly from
    # the CSV: row 1 is the single codepoint U+1F443, row 2 is
    # U+1F468 U+1F3FC U+200D U+2696 U+FE0F.
    assert third_codepoint_byte(BY_POS[1]) == 0
    assert third_segment_byte(BY_POS[1]) == 0
    assert third_utf8_byte(BY_POS[1]) == 0x91
    assert third_codepoint_byte(BY_POS[2]) == 0x0D
    assert third_segment_byte(BY_POS[2]) == 0
    print("third_controls_ok=True")
    for family, extract in extractors:
        present = 0
        for row in ROWS:
            if extract(row) != 0:
                present += 1
        # Census only: present/absent values are printed for CI,
        # never asserted, since they are not known in advance and
        # a present byte can itself be zero.
        print("third_census family=%s nonzero=%d zero_or_absent=%d"
              % (family, present, 256 - present))
        for rows in orders:
            stream = bytes(extract(r) for r in rows)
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
    family_third_streams()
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
    # Three families: 3,864 total.
    assert STATS["third_codepoint"][0] == 1288
    assert STATS["third_segment"][0] == 1288
    assert STATS["third_utf8"][0] == 1288
    assert total_gen == 3864
    assert MULS == total_uniq
    assert MULS < 10000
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
