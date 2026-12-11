#!/usr/bin/env python3
"""Seat 080 synthesis + Batch 09 ranking (Batch 08).

Batches 01-07 are closed negative in ANALYSIS.md (hits=0; Batch 07
CI 48840305795 green first push: exact Age/CLDR, alternate reading
orders, centroid residuals, coin interior, headline/date parameters,
generation-script rank transforms, raw-view z, equivalence graph,
PNG filter/IDAT, H-selector iteration all dead; no independent
second transcription obtainable; rows 9/52/244 not RGI in Emoji
17.0; PNG chunks are IHDR + 412 IDAT + IEND only; role verdict
4/15 unassigned; pipeline order P1 > P6 > P5, swap executed).
Batch 08 seats 071-079 are parallel work NOT in this tree at HEAD
8b61753: consecutive codepoint delta streams, z via BIP322 and
signing-standard variants, PNG ancillary chunk payload streams,
16-bit formula coordinate quantization, exact CLDR keyword and
annotation streams, modifier position and component streams,
complete author post census, per-cell mean grey byte stream,
H-selector depth 3 and arm-restricted forms. Every synthesis
statement here is conditional on 071-079 closing negative; any
live lead from them pre-empts this pack and the Batch 09 ranking.
Lane titles are seat 070's Batch 08 ranking; if a parallel seat's
actual lane differs from that plan, the conditional statements
attach to the lane as named, not to the seat number.
Note seat 073's lane is already pre-closed by the Batch 07 chunk
census (no ancillary chunks exist), so its conditional negative
is an empty-census formality, not new information.

Park evaluation is honest but does not stop the programme: the
owner's standing order is to continue until solved, and that order
overrides the park criteria. This seat therefore ranks Batch 09
instead of parking.

NEW candidate family, not in the dead list: inclusive prefix
(integral) streams. Per-row single bytes (first-codepoint,
last-codepoint, codepoint-sum low byte) over full / reversed /
arm-A / arm-B orders, transformed by inclusive prefix sum mod 256
and inclusive prefix XOR, every 32-byte window read BE and LE.
Why it survives: seat 071 (conditional) reads consecutive
differences, the derivative; no seat has read the integral, whose
every byte depends on all preceding rows, so its windows are not
windows of any dead stream (013 low-byte values, 037 length gaps,
039 sorted-set gaps, 043 arm-pair bits, 026 bit planes and
cumulative Fibonacci steps are all different quantities). The
cumulative reading also matches the signed text's own image of
measuring values into an ongoing chain, and it is a one-line
author-script operation with no hashing. Construction is exact:
3 streams x 4 orders, windows 225 + 225 + 97 + 97 = 644 per
stream, x 2 byte orders = 1,288 per stream per transform, so
3,864 generated per transform and 7,728 total, asserted in code.
Unique candidates are at most the generated count, so oracle
multiplications stay under 10,000 by construction.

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
    assert 0 not in H_BODY, "H has no zero byte"
    assert oracle.compress(oracle.mul_jac(1)) == bytes.fromhex(
        "0279be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798")
    assert len(ARM_A) == 128 and len(ARM_B) == 128
    assert all(BY_POS[p][1] == "A" for p in SEL), "sel9 all arm A"
    # Batch 07 closure anchors, exact strings from ANALYSIS.md.
    for needle in ("Batch 07 results", "48840305795",
                   "85,539 generated / 69,332 unique",
                   "exact Age/CLDR streams (061",
                   "no independent second transcription",
                   "9/52/244 as transcribed are not RGI in Emoji 17.0 (061)",
                   "IHDR + 412 IDAT + IEND only (no ancillary chunks)",
                   "cumulative signed dead >67k",
                   "H-selector iteration (070: 4,440/1,218)",
                   "4/15 unassigned (headline, date, coin, cracking face)",
                   "pipeline order P1 > P6 > P5"):
        assert needle in analysis, needle
    print("anchor_ok=True sel=%s batch07_closed=True"
          % ",".join(str(p) for p in SEL))


# element, status, delta after Batch 07 (+ conditional Batch 08)
ROLE_TABLE = [
    ("headline_market_sentence", "UNASSIGNED_STRICT",
     "headline/date parameter grid (065) dead unconditional in "
     "Batch 07; bounded parameter repair exhausted, wording "
     "still z-fodder only; no Batch 08 lane reopens it"),
    ("headline_tail_no_loose_ends_no_hashing", "POINTER",
     "unchanged; excludes hash constructions"),
    ("date_2026_06_05", "UNASSIGNED_STRICT",
     "parameter grid (065) dead unconditional; digits carry no "
     "proven role and no named repair remains"),
    ("separator_17_equals", "Z_FODDER",
     "unchanged; boundary assigned, count 17 arbitrary"),
    ("extra_LF", "ASSIGNED",
     "raw-view/archive z (067) dead unconditional, cumulative "
     "signed dead space past 67k variants; conditional BIP322 "
     "lane (072) assumed negative; exact signed bytes still "
     "unpinned, the z fork is the hardest open fact"),
    ("coin", "UNASSIGNED_STRICT",
     "coin-interior channel (064) dead unconditional in Batch "
     "07; that was the last named coin repair, coin retired "
     "as data completely"),
    ("pgp_period_LF", "POINTER",
     "PGP packet selectors/pads dead (058); pointer at "
     "period+LF layout only, no unique payload"),
    ("this_is_a_hint", "POINTER",
     "unchanged; post-hoc meta-pointer, absent from signed text"),
    ("cracking_face", "UNASSIGNED_STRICT",
     "conditional: complete author post census (077) assumed "
     "negative, spending the last untested context lane; "
     "U+1FAEB absent from transcription, referent unidentified"),
    ("shuffle_rotate", "POINTER",
     "generation-script (066) and equivalence-graph (068) dead "
     "unconditional; conditional delta streams (071) assumed "
     "negative; referent still unidentified"),
    ("skin_tones", "ASSIGNED",
     "exact Age/CLDR (061) dead unconditional, no second "
     "transcription obtainable (062), rows 9/52/244 not RGI; "
     "conditional CLDR keywords (075) and modifier positions "
     "(076) assumed negative; tones load-bearing, MITM (047) "
     "stands"),
    ("count_256", "ASSIGNED",
     "generation-script reconstruction (066) dead unconditional: "
     "ordered slice, sorted and library orders rejected, only "
     "a weak name_alpha signal; how the 256 were selected and "
     "ordered stays unknown"),
    ("arm_structure", "ASSIGNED",
     "centroid residuals (063) and equivalence graph (068) dead "
     "unconditional; conditional 16-bit formula coordinates "
     "(074) and mean grey stream (078) assumed negative; arm B "
     "still unproven as data"),
    ("point_H", "ASSIGNED",
     "H-selector iteration depth 1-2 (070) dead unconditional; "
     "conditional depth 3 and arm-restricted forms (079) "
     "assumed negative, closing H-as-selector in its named "
     "forms; checkpoint reading stands"),
    ("s_byte_order", "EXPLAINED_TRACE",
     "unchanged; sampling-order trace under P1"),
]

# Rank order P1 > P6 > P5 was executed unconditionally in Batch 07
# (seat 070 swap, confirmed in ANALYSIS.md). Conditional on Batch 08
# closing negative, nothing reorders it: 071/075/076 spend more
# arm-adjacent extraction forms without naming a surviving P5
# extraction, and 072/073 spend two more named P6 channels while
# leaving its necessity (z unrecovered past 67k variants) intact.
PIPELINES = [
    (1, "P1_subset_rejection_H_checkpoint_k_elsewhere",
     "all-odd s fingerprint (1/852 unrestricted successes), H "
     "length+on-curve cost, unsorted s, sel9 clean in "
     "adjudication (059); Batch 07 unconditional deaths and "
     "conditional Batch 08 deaths do not weaken it; honest "
     "weakness: no second transcription exists (062), so every "
     "exact-form death stays conditional on one transcription",
     "a k extraction needing arm-B/non-arm-A data, or "
     "ground-truth proof that sel9/arm-A transcription rows "
     "are wrong"),
    (2, "P6_second_channel_d_or_z",
     "second by the executed swap, on necessity: z unrecovered "
     "past 67k variants, raw-capture lane (067) dead "
     "unconditional, conditional BIP322 (072) assumed negative "
     "and ancillary-chunk lane (073) pre-closed by the 069 "
     "chunk census; honest weakness: its named second channels "
     "keep dying, the promotion is relative, not evidential",
     "recovery of exact signed bytes removes its necessity; "
     "that event remains the highest-value non-hit outcome"),
    (3, "P5_armA_assembly_armB_filler_or_second",
     "third, no named extraction left: arm-A assemblies (023), "
     "walks (034), length/gap (037), rank (038), sorted gaps "
     "(039), pair bits (043), MITM assembly (047), parameter "
     "grid (065), equivalence graph (068) dead unconditional, "
     "conditional delta (071), CLDR keyword (075) and modifier "
     "position (076) forms assumed negative",
     "any new named arm-A extraction with a prior the dead "
     "list does not already cover re-promotes it; unnamed "
     "arm-A grinding does not"),
]

# Park criteria from seat 050, evaluated honestly. The owner's
# standing order to continue until solved overrides parking.
PARK_EVAL = [
    ("criterion_1_batches_negative_no_proven_subresult",
     "MET_CONDITIONAL: Batches 05, 06 and 07 closed negative "
     "with no role-changing proven sub-result (proven), Batch "
     "08 seats 071-079 assumed negative"),
    ("criterion_2_author_unanswered",
     "NOT_MET: author questions Q1-Q9 were drafted (050) but "
     "not posted; no answer and no refusal exists; conditional "
     "author post census (077) is not an author answer; this "
     "remains the one actionable park item, owner's call"),
    ("criterion_3_two_batches_no_lead_no_reduction",
     "PARTLY_MET: no live lead in Batches 05-08 (08 "
     "conditional), but the hypothesis space did reduce: "
     "coin/headline/date repairs exhausted unconditional, "
     "cracking-face context lane spent conditional, H-as-"
     "selector closed in named forms, P5/P6 swap executed"),
    ("verdict",
     "PARK_NOT_TRIGGERED on criteria alone (criterion 2 "
     "unmet); and in any case the owner standing order to "
     "continue until solved OVERRIDES parking, so Batch 09 is "
     "ranked and the programme continues regardless"),
]

# seat, title, falsifiable deliverable, why not already dead
BATCH09 = [
    (81, "rendered-template transcription ground truth",
     "match each cell against rendered reference glyphs "
     "(Twemoji/Noto-class sets supplied as repo data), anchor "
     "on sel9 and source-confirmed rows, print disagreement "
     "census per row, counted repair assemblies from any "
     "disagreements",
     "024 descriptor pipeline was invalid and named template "
     "matching as the fix; 036 used analytic font models, no "
     "rendered templates; 062 obtained no second transcription "
     "and 059 was internal census only; transcription truth "
     "conditions every exact-form death in the programme"),
    (82, "seeded RNG generation-script reconstruction",
     "counted seed set (date, headline numbers, s-derived and "
     "bounded small integers) driving Python random shuffle/"
     "sample of candidate emoji universes; order-correlation "
     "against the transcription with a pre-registered "
     "threshold and control distribution; named-seed "
     "getrandbits values checked as k and d",
     "066 tested deterministic library, sorted and slice "
     "orders, never a seeded shuffle; 020 used seeded shuffles "
     "only as a simulation null, never searched seeds against "
     "the actual order; shuffle is the deleted-post pointer"),
    (83, "bbox-corner and bbox-dimension quantized streams",
     "per-cell bounding-box corner residuals and width/height/"
     "aspect quantized to bytes in draw/arm order, windows "
     "and exact forms, counted, with distribution census",
     "063 named bbox-corner residuals as explicitly not "
     "covered; 024 used bbox descriptors for glyph ID, never "
     "as a scalar stream; 078 (conditional) reads mean grey, "
     "a different measured quantity; transcription-immune"),
    (84, "H-bitmask subset selection",
     "H body as a 256-bit mask over draw-order rows, MSB and "
     "LSB bit order, mask and complement; selected rows read "
     "as first/last/sum and all-low-byte streams, bounded "
     "windows counted, popcounts printed first",
     "070/079 (079 conditional) used H bytes as position "
     "selectors with repetition and order; a bitmask is set "
     "selection without repetition, a different operation; "
     "052 masks were structural properties, not H bits"),
    (85, "per-channel colour mean streams",
     "per-cell R, G, B, A channel means and saturation/hue "
     "quantized to bytes in draw/arm order, windows counted, "
     "alpha census printed first",
     "016 measured mean RGB and saturation as a census only, "
     "never window-read as candidates; 046 read modal/centre "
     "grey and 078 (conditional) mean grey luminance; colour "
     "channels are a distinct measured quantity"),
    (86, "geometric nearest-neighbour arm pairing",
     "pair each arm-A row with its nearest arm-B row by "
     "measured centroid; relation bytes (position delta, "
     "low-byte xor and add, tone relation) as streams, "
     "windows counted, pairing census printed",
     "043 paired arms by index, 068 built an equivalence "
     "graph, 063 read centroid residuals; geometric pairing "
     "is a correspondence no seat has constructed"),
    (87, "Unicode normalization-form streams",
     "per-row NFD, NFKC and NFKD forms via unicodedata; "
     "changed-row census printed first, then low-byte and "
     "UTF-8 streams over full/arm orders, windows counted",
     "005/035 canonicalization stripped tones, gender and "
     "modifiers, which is equivalence collapsing, not Unicode "
     "normalization; 017 read raw RGI UTF streams; the "
     "normalization forms are a distinct dataset"),
    (88, "wallet signing-format z census",
     "counted z constructions from non-BIP wallet software "
     "formats (hardware-wallet protobuf sign-message forms, "
     "mobile-wallet message formats), each either proven "
     "equivalent to a dead construction or recovery-checked; "
     "equivalence census printed",
     "012 killed classic-prefix digest/layout variants and "
     "documented Electrum equivalence, 041 the forum pipeline, "
     "067 raw captures, 072 (conditional) BIP322/BIP137; "
     "non-BIP wallet formats were never censused"),
    (89, "angular sector and turn-index streams",
     "per-row angular sector (8 and 16 sectors) and spiral "
     "turn index from measured centroids as byte streams in "
     "draw/arm order, windows counted, sector census printed",
     "060/074 (074 conditional) read formula coordinates, 063 "
     "centroid residuals, 004 fitted the spiral geometry; "
     "coarse sector/turn quantization of measured positions "
     "was never read as a channel"),
    (90, "synthesis and Batch 10 ranking",
     "role table re-audit after Batch 09, pipeline re-rank, "
     "park criteria re-evaluated under the standing order; "
     "Batch 10 seats ranked with falsifiers",
     "synthesis seats 030/040/050/060/070/080 each re-tested "
     "the verdict against new batches; 090 does the same for "
     "Batch 09 and keeps the programme honest"),
]

DEAD_NOT_PROPOSED = [
    "coin, headline, date and cracking-face role hunting: "
    "repairs exhausted unconditional (064, 065) or conditional "
    "(077); no further seat budget without a new named mechanism",
    "arm-A assembly re-runs in any covered form and unnamed "
    "sel9 transforms: P5 stays demoted until a new named "
    "extraction appears",
    "Kangaroo/interval DLP, hash grinding, meta-clue revival, "
    "tone-mean re-tests, contiguous low-byte window re-runs "
    "(013 dead), r/hash160/PGP/H byte-selector re-runs "
    "(054/058/070 dead, 079 conditional)",
    "PNG ancillary payload re-runs: the 069 census proved no "
    "ancillary chunks exist, so that lane is empty by fact",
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
    assert [s[0] for s in BATCH09] == list(range(81, 91))
    for seat, title, deliverable, survives in BATCH09:
        assert title and deliverable and survives
        print("batch09 seat=%03d title=%s" % (seat, title))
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


def row_single_bytes(row):
    cps = row[2]
    return (cps[0] & 0xFF, cps[-1] & 0xFF, sum(cps) & 0xFF)


def prefix_sum(stream):
    out = []
    acc = 0
    for b in stream:
        acc = (acc + b) & 0xFF
        out.append(acc)
    return bytes(out)


def prefix_xor(stream):
    out = []
    acc = 0
    for b in stream:
        acc ^= b
        out.append(acc)
    return bytes(out)


def family_prefix_streams():
    orders = (ROWS, list(reversed(ROWS)), ARM_A, ARM_B)
    assert [len(o) for o in orders] == [256, 256, 128, 128]
    transforms = (("prefix_sum", prefix_sum),
                  ("prefix_xor", prefix_xor))
    # Internal controls: differencing each integral recovers the
    # original stream, so the transform code is verified in-run
    # before any candidate is checked.
    probe = bytes(row_single_bytes(r)[0] for r in ROWS)
    summed = prefix_sum(probe)
    assert summed[0] == probe[0]
    assert all((summed[i] - summed[i - 1]) & 0xFF == probe[i]
               for i in range(1, len(probe)))
    xored = prefix_xor(probe)
    assert xored[0] == probe[0]
    assert all((xored[i] ^ xored[i - 1]) == probe[i]
               for i in range(1, len(probe)))
    print("prefix_controls_ok=True")
    for family, transform in transforms:
        for rows in orders:
            for stream_idx in range(3):
                stream = bytes(row_single_bytes(r)[stream_idx]
                               for r in rows)
                assert len(stream) == len(rows)
                integral = transform(stream)
                assert len(integral) == len(stream)
                for start in range(len(integral) - 31):
                    body = integral[start:start + 32]
                    assert len(body) == 32
                    check(family, int.from_bytes(body, "big"))
                    check(family, int.from_bytes(body, "little"))


def main():
    started = time.time()
    anchors()
    synthesis_pack()
    family_prefix_streams()
    total_gen = 0
    total_uniq = 0
    for family in sorted(STATS):
        gen, uniq, hits = STATS[family]
        total_gen += gen
        total_uniq += uniq
        print("family=%s generated=%d unique=%d hits=%d"
              % (family, gen, uniq, hits))
    # Exact generated counts by construction: per transform,
    # 3 streams x (225 + 225 + 97 + 97) windows x 2 byte orders
    # = 3 x 644 x 2 = 3,864. Two transforms: 7,728 total.
    assert STATS["prefix_sum"][0] == 3864
    assert STATS["prefix_xor"][0] == 3864
    assert total_gen == 7728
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
