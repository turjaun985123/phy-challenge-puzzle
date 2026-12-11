#!/usr/bin/env python3
"""Seat 070 synthesis + Batch 08 ranking (Batch 07).

Batches 01-06 are closed negative in ANALYSIS.md (hits=0; Batch 06
CI 48836733640 green: H-y / bitmask / novelty / selector / name /
class / PGP / coordinate families dead, adjudication suspects
arm A=2, arm B=5, sel9 clean). Batch 07 seats 061-069 are parallel
work NOT in this tree at HEAD 1ad5d82: exact Age/CLDR streams,
second transcription source, measured centroid quantization,
coin-interior channel, headline/date parameter grid, generation-
script reconstruction, raw-capture z, equivalence graph, PNG
filter/IDAT streams. Every synthesis statement here is conditional
on 061-069 closing negative; any live lead from them pre-empts
this pack and the Batch 08 ranking.

Park evaluation is honest but does not stop the programme: the
owner's standing order is to continue until solved, and that order
overrides the park criteria. This seat therefore ranks Batch 08
instead of parking.

NEW candidate family, not in the dead list: H bytes as position
selectors, iterated. The 9 s bytes select 9 emojis whose low bytes
form the 32-byte H body (seat 003, proven). No seat has run the
same operation one step further: H's 32 bytes as 1-based positions
into the 256-row transcription, reading the selected rows' low
bytes as a 32-byte candidate, then iterating that output as the
next selector string (depth 2). Seat 054 killed r / hash160 /
pubkey-x bytes as selectors and seat 058 killed PGP packet bytes
as selectors; H itself was never a selector source. Seats 015/021
tested H algebra and sel9 transforms, not H-as-index selection.

Construction: selector source = H body (depth 1), then each
depth-1 single-stream output byte string (depth 2). Per source:
3 byte-to-position maps (b with 0 mapped to 256; b+1; 256-b)
x 4 selector orders (given, ascending, descending, reversed)
x 10 scalar forms (first-cp / last-cp / codepoint-sum low bytes,
each BE+LE = 6; all-low-bytes concatenation first-32 / last-32,
each BE+LE = 4) = 120 generated per source. Depth 1: 1 source
= 120. Depth 2: 36 sources (3 maps x 4 orders x 3 single streams)
x 120 = 4,320. Total generated 4,440, asserted in code.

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
    assert HEADER == 39
    assert all(b % 2 == 1 for b in S_BYTES), "s bytes all odd"
    assert len(set(S_BYTES)) == 9
    assert SEL == [11, 41, 43, 91, 137, 161, 171, 177, 217]
    assert low_bytes([BY_POS[p] for p in SEL]) == H_BODY
    assert on_curve_body(H_BODY), "H on curve"
    assert 0 not in H_BODY, "H has no zero byte; skip/wrap maps coincide"
    assert oracle.compress(oracle.mul_jac(1)) == bytes.fromhex(
        "0279be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798")
    assert len(ARM_A) == 128 and len(ARM_B) == 128
    assert all(BY_POS[p][1] == "A" for p in SEL), "sel9 all arm A"
    # Batch 06 closure anchors, exact strings from ANALYSIS.md.
    for needle in ("Batch 06 results", "48836733640",
                   "H y-coordinate closure (051",
                   "structural bitmask (052",
                   "suspects arm A=2, arm B=5, sel9 all clean",
                   "P5 weakened, P6 strengthened"):
        assert needle in analysis, needle
    print("anchor_ok=True sel=%s batch06_closed=True"
          % ",".join(str(p) for p in SEL))


# element, status, delta after Batch 06 (+ conditional Batch 07)
ROLE_TABLE = [
    ("headline_market_sentence", "UNASSIGNED_STRICT",
     "conditional: headline/date parameter grid (065) assumed "
     "negative; bounded parameter repair exhausted, wording "
     "still z-fodder only"),
    ("headline_tail_no_loose_ends_no_hashing", "POINTER",
     "unchanged; excludes hash constructions"),
    ("date_2026_06_05", "UNASSIGNED_STRICT",
     "conditional: parameter grid (065) assumed negative; digits "
     "carry no proven role and no named repair remains"),
    ("separator_17_equals", "Z_FODDER",
     "unchanged; boundary assigned, count 17 arbitrary"),
    ("extra_LF", "ASSIGNED",
     "conditional: raw forum/archive capture z (067) assumed "
     "negative; exact signed bytes still unpinned, dead space "
     "past the >64k of Batch 05"),
    ("coin", "UNASSIGNED_STRICT",
     "conditional: coin-interior channel (064) assumed negative; "
     "the last named coin repair is spent, coin retired as data"),
    ("pgp_period_LF", "POINTER",
     "PGP packet selectors/pads dead (058, Batch 06 proven); "
     "pointer at period+LF layout only"),
    ("this_is_a_hint", "POINTER",
     "unchanged; post-hoc meta-pointer"),
    ("cracking_face", "UNASSIGNED_STRICT",
     "unchanged; referent unidentified, U+1FAEB absent; no "
     "Batch 07 lane addressed it"),
    ("shuffle_rotate", "POINTER",
     "conditional: generation-script (066) and equivalence-graph "
     "(068) lanes assumed negative; referent still unidentified"),
    ("skin_tones", "ASSIGNED",
     "conditional: exact Age/CLDR (061) and second-source "
     "cross-check (062) assumed negative; transcription "
     "strengthened, tones load-bearing, MITM (047) stands"),
    ("count_256", "ASSIGNED",
     "conditional: generation-script reconstruction (066) "
     "assumed negative; how the 256 were selected stays unknown"),
    ("arm_structure", "ASSIGNED",
     "conditional: centroid quantization (063) and equivalence "
     "graph (068) assumed negative; arm B still unproven as data"),
    ("point_H", "ASSIGNED",
     "H-y scalars dead (051, Batch 06 proven); checkpoint "
     "reading stands; H-as-selector family tested in this seat, "
     "verdict printed by CI, not assumed here"),
    ("s_byte_order", "EXPLAINED_TRACE",
     "unchanged; sampling-order trace under P1"),
]

# Rank order after the conditional P5/P6 swap (see FINDINGS.md):
# seat 060's swap condition was that Batch 07 naming no surviving
# arm-A extraction demotes P5 below P6. Conditional on 061-069
# closing negative, the arm-A lanes among them (065 parameter grid,
# 068 equivalence graph) are spent, so the swap executes.
PIPELINES = [
    (1, "P1_subset_rejection_H_checkpoint_k_elsewhere",
     "all-odd s fingerprint (1/852 unrestricted), H length+"
     "on-curve cost, unsorted s; nothing in Batches 05-06 and "
     "nothing conditional in 07 weakens it",
     "a k extraction needing arm-B/non-arm-A data, or proof "
     "that sel9/arm-A transcription rows are wrong (062 "
     "conditional negative would strengthen P1, not falsify it)"),
    (2, "P6_second_channel_d_or_z",
     "promoted by the seat-060 swap condition; z still "
     "unrecovered past >64k variants, conditional raw-capture "
     "lane (067) negative deepens the fork; honest weakness: "
     "its named second channels keep dying (coin 064 and PNG "
     "filter/IDAT 069 conditional negative)",
     "recovery of exact signed bytes removes its necessity; "
     "that event remains the highest-value non-hit outcome"),
    (3, "P5_armA_assembly_armB_filler_or_second",
     "demoted below P6: arm-A assemblies (023), walks (034), "
     "length/gap (037), rank (038), sorted gaps (039), pair "
     "bits (043), MITM error-tolerant assembly (047) all dead, "
     "conditional parameter grid (065) and equivalence graph "
     "(068) spent; P5 has no named extraction left",
     "any new named arm-A extraction with a prior the dead "
     "list does not already cover re-promotes it; unnamed "
     "arm-A grinding does not"),
]

# Park criteria from seat 050, evaluated honestly. The owner's
# standing order to continue until solved overrides parking.
PARK_EVAL = [
    ("criterion_1_batches_negative_no_proven_subresult",
     "MET_CONDITIONAL: Batches 05 and 06 closed negative with "
     "no role-changing proven sub-result (proven), Batch 07 "
     "seats 061-069 assumed negative"),
    ("criterion_2_author_unanswered",
     "NOT_MET: author questions Q1-Q9 were drafted (050) but "
     "not posted; no answer and no refusal exists; this is "
     "the one actionable park item and it is the owner's call"),
    ("criterion_3_two_batches_no_lead_no_reduction",
     "PARTLY_MET: no live lead in Batches 05-07 (07 "
     "conditional), but the hypothesis space did reduce: coin "
     "and headline/date repairs exhausted, P5 demoted below P6"),
    ("verdict",
     "PARK_NOT_TRIGGERED on criteria alone (criterion 2 "
     "unmet); and in any case the owner standing order to "
     "continue until solved OVERRIDES parking, so Batch 08 is "
     "ranked and the programme continues regardless"),
]

# seat, title, falsifiable deliverable, why not already dead
BATCH08 = [
    (71, "consecutive codepoint delta streams",
     "per-row value variants (first-cp, last-cp, codepoint-sum "
     "low byte) differenced consecutively mod 256 over full / "
     "arm / reversed orders, cyclic and non-cyclic; every "
     "32-byte window counted, k and d checked",
     "seat 009 listed codepoint sums/differences as explicitly "
     "not covered; 013 read low-byte values, 037 byte-length "
     "gaps, 039 sorted-set gaps -- draw-order consecutive "
     "differences were never read"),
    (72, "z via BIP322 and signing-standard variants",
     "counted z constructions: BIP322 simple tagged-hash "
     "forms, BIP137 header/recid reinterpretations, s-complement "
     "recovery; pubkey recovery check per variant",
     "012 killed digest/layout variants of the classic "
     "signed-message prefix and 041/067 (067 conditional) the "
     "forum-byte forms; BIP322 tagged-hash construction was "
     "never tried; z value is independent of every k lane"),
    (73, "PNG ancillary chunk payload streams",
     "chunk census first; payload bytes of every ancillary "
     "chunk present (gAMA, pHYs, tIME, iCCP, tEXt and kin) as "
     "streams, windows and exact forms; counted, with an "
     "explicit empty-census negative if none carry payload",
     "010 inventoried chunks, 031 read pixel residuals, 069 "
     "(conditional) filter/IDAT bytes; ancillary payload was "
     "inventoried, never read as a channel"),
    (74, "16-bit formula coordinate quantization",
     "seat 060 coordinates at 16-bit scale, BE and LE byte "
     "streams, windows forward and reversed; counted",
     "060 closed byte-scale formula coordinates only and "
     "named 16-bit quantization plus reversed/LE windows as "
     "its residual; 063 (conditional) read measured "
     "centroids, a different quantity"),
    (75, "exact CLDR keyword and annotation streams",
     "supply annotations data; per-row keyword count, "
     "first-keyword length and initial, annotation length as "
     "byte streams over full/arm orders; counted windows",
     "055 killed name-token dictionary ids and initials, 061 "
     "(conditional) exact Age and CLDR group/rank; CLDR "
     "keywords/annotations are a distinct dataset no seat read"),
    (76, "modifier position and component streams",
     "per-row position index of skin-tone / ZWJ / gender / "
     "VS16 within the sequence, component count, and "
     "second-component low byte as streams; counted windows",
     "052 read presence bits only; where in the sequence each "
     "modifier sits and what the second ZWJ component is were "
     "never read as data"),
    (77, "complete author post census",
     "archive every kTimesG post in the thread and prior "
     "puzzle threads; census of numbers, emoji and phrases "
     "with counted extraction-parameter candidates; cracking-"
     "face context settled or explicitly still open",
     "049 used prior-puzzle style, 008 single meta-clues, 066 "
     "(conditional) the emoji list script; no seat censused "
     "the author's complete post record as data"),
    (78, "per-cell mean grey byte stream",
     "stdlib PNG decode; per-cell mean grey quantized to a "
     "byte in draw/arm order, windows and exact forms; "
     "counted, with distribution census",
     "016 measured mean grey only as a tone-correlation "
     "proxy, 046 read modal/centre grey, 029 tone histograms; "
     "the mean-grey stream itself was never window-read"),
    (79, "H-selector depth 3 and arm-restricted forms",
     "iterate seat 070 selection one more depth on surviving "
     "distinct sources, plus arm-A/arm-B restricted position "
     "maps; counted, source census printed first",
     "070 closes depth 1-2 over the full 256 rows only and "
     "names depth 3 and arm restriction as its residual; "
     "054/058 selector deaths cover other sources, not H"),
    (80, "synthesis and Batch 09 ranking",
     "role table re-audit after Batch 08, pipeline re-rank, "
     "park criteria re-evaluated under the standing order; "
     "Batch 09 seats ranked with falsifiers",
     "synthesis seats 030/040/050/060/070 each re-tested the "
     "verdict against new batches; 080 does the same for "
     "Batch 08 and keeps the programme honest"),
]

DEAD_NOT_PROPOSED = [
    "coin, headline and date role hunting: conditional Batch 07 "
    "repairs (064, 065) spent; no further seat budget without a "
    "new named mechanism",
    "arm-A assembly re-runs in any covered form (023/034/037/038/"
    "039/043/047 proven dead, 065/068 conditional): P5 stays "
    "demoted until a new named extraction appears",
    "Kangaroo/interval DLP, hash grinding, meta-clue revival, "
    "tone-mean re-tests, unnamed sel9 transforms",
    "UTF-16 surrogate streams (017/021 dead), contiguous low-byte "
    "window re-runs (013 dead), r/hash160/PGP selector re-runs "
    "(054/058 dead)",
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
          "unassigned=4_of_15 repairs_exhausted=coin,headline,date")
    assert [p[0] for p in PIPELINES] == [1, 2, 3]
    assert PIPELINES[1][1].startswith("P6")
    assert PIPELINES[2][1].startswith("P5")
    for rank, name, basis, falsifier in PIPELINES:
        assert basis and falsifier
        print("pipeline rank=%d name=%s" % (rank, name))
    print("pipeline_swap_P5_P6=EXECUTED_CONDITIONAL "
          "order=P1,P6,P5")
    assert len(PARK_EVAL) == 4
    for key, verdict in PARK_EVAL:
        assert verdict
        print("park_eval %s=%s" % (key, verdict))
    print("standing_order_overrides_park=True programme_continues=True")
    assert [s[0] for s in BATCH08] == list(range(71, 81))
    for seat, title, deliverable, survives in BATCH08:
        assert title and deliverable and survives
        print("batch08 seat=%03d title=%s" % (seat, title))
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


def position_maps(b):
    # Three maps, each landing in 1..256 for every byte b.
    return (b if b else 256, b + 1, 256 - b)


def selector_orders(sel_bytes):
    return (list(sel_bytes), sorted(sel_bytes),
            sorted(sel_bytes, reverse=True),
            list(reversed(sel_bytes)))


def row_single_bytes(row):
    cps = row[2]
    return (cps[0] & 0xFF, cps[-1] & 0xFF, sum(cps) & 0xFF)


def apply_selector(family, source, collect):
    """120 generated candidates per 32-byte selector source.

    collect, when a list, receives the 36 depth-1 single-stream
    output byte strings (3 maps x 4 orders x 3 streams) for use
    as depth-2 selector sources.
    """
    for map_idx in range(3):
        for ordered in selector_orders(source):
            positions = [position_maps(b)[map_idx] for b in ordered]
            assert len(positions) == 32
            assert all(1 <= p <= 256 for p in positions)
            rows = [BY_POS[p] for p in positions]
            for stream_idx in range(3):
                body = bytes(row_single_bytes(r)[stream_idx]
                             for r in rows)
                assert len(body) == 32
                if collect is not None:
                    collect.append(body)
                check(family, int.from_bytes(body, "big"))
                check(family, int.from_bytes(body, "little"))
            joined = low_bytes(rows)
            assert len(joined) >= 32
            for part in (joined[:32], joined[-32:]):
                check(family, int.from_bytes(part, "big"))
                check(family, int.from_bytes(part, "little"))


def family_h_selector():
    depth2_sources = []
    apply_selector("h_selector_depth1", H_BODY, depth2_sources)
    assert len(depth2_sources) == 36
    for source in depth2_sources:
        apply_selector("h_selector_depth2", source, None)


def main():
    started = time.time()
    anchors()
    synthesis_pack()
    family_h_selector()
    total_gen = 0
    total_uniq = 0
    for family in sorted(STATS):
        gen, uniq, hits = STATS[family]
        total_gen += gen
        total_uniq += uniq
        print("family=%s generated=%d unique=%d hits=%d"
              % (family, gen, uniq, hits))
    # Exact generated counts by construction: per source
    # 3 maps x 4 orders x 10 forms = 120.
    # depth1: 1 source (H body)            = 120
    # depth2: 36 sources x 120             = 4320
    assert STATS["h_selector_depth1"][0] == 120
    assert STATS["h_selector_depth2"][0] == 4320
    assert total_gen == 4440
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
