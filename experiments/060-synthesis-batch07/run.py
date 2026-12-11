#!/usr/bin/env python3
"""Seat 060 synthesis + Batch 07 ranking (Batch 06).

Batches 01-05 are closed negative in ANALYSIS.md (hits=0, roughly
847k counted attempts plus 35,056,500 MITM combos in seat 047).
Batch 06 seats 051-059 are parallel work NOT in this tree at HEAD
95f75b4: H-y scalars, structural bitmask, novelty bits, r/hash160
selectors, name-token ids, class-size stream, class-representative
stream, PGP selectors, transcription adjudication. Every synthesis
statement here is conditional on 051-059 closing negative; any live
lead from them pre-empts this pack and the Batch 07 ranking.

Park evaluation is honest but does not stop the programme: the
owner's standing order is to continue until solved, and that order
overrides the park criteria drafted by seat 050. This seat therefore
ranks Batch 07 instead of parking.

NEW candidate family, not in the dead list: quantized Cartesian
coordinate byte streams from draw index alone. Seat 004 tested
angle/radius byte generators (floor(frac(n*phi)*256), radius byte,
rational turn steps) over 17 selected index sequences, and seat 016
proved the sqrt-spiral geometry from pixels; no seat quantized the
(x, y) coordinates themselves into byte streams and read every
32-byte window. UTF-16 surrogate streams are explicitly NOT used:
RGI UTF-8/16/32 streams are dead (seat 017) and sel9 UTF-16 forms
are dead (seat 021). Coordinates need no PNG and no transcription,
so the family is also immune to transcription error.

Construction: for n = 1..256, theta = sign * n * golden angle,
radius = sqrt(n/256) (disc mode) or 1 (unit mode);
x_byte = min(255, floor((0.5 + 0.5*radius*cos(theta)) * 256)),
y_byte likewise with sin. Streams: sign x mode x coordinate.
Windows over the full stream, over arm A / arm B subsequences
(odd / even positions), and over the XY-interleaved stream.

Every unique candidate: one mul_jac, checked as k (x mod n == r,
z-free) and as d (compress == target). A hit prints HIT + family
only, never the scalar, never a WIF. Deterministic, pure stdlib,
exit 0 on a clean negative. No local execution was performed
(CI-only law); counts are exact by construction.
"""
import csv
import math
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
    assert oracle.compress(oracle.mul_jac(1)) == bytes.fromhex(
        "0279be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798")
    assert len(ARM_A) == 128 and len(ARM_B) == 128
    assert all(BY_POS[p][1] == "A" for p in SEL), "sel9 all arm A"
    # Batch 05 closure anchors, exact strings from ANALYSIS.md.
    for needle in ("Batch 05 results", "SMF/forum z dead (041)",
                   "35,056,500 combos", "Exact-Age and",
                   "aggregate streams (050) dead",
                   "strict no-useless-info stays falsified"):
        assert needle in analysis, needle
    print("anchor_ok=True sel=%s batch05_closed=True"
          % ",".join(str(p) for p in SEL))


# element, status, delta after Batch 05 (+ conditional Batch 06)
ROLE_TABLE = [
    ("headline_market_sentence", "UNASSIGNED_STRICT",
     "no Batch 05/06 lane assigns it; wording still z-fodder only"),
    ("headline_tail_no_loose_ends_no_hashing", "POINTER",
     "unchanged; excludes hash constructions"),
    ("date_2026_06_05", "UNASSIGNED_STRICT",
     "unchanged; digits carry no proven role"),
    ("separator_17_equals", "Z_FODDER",
     "unchanged; boundary assigned, count 17 arbitrary"),
    ("extra_LF", "ASSIGNED",
     "SMF/forum z dead (041); exact position still unpinned "
     "after >64k dead variants"),
    ("coin", "UNASSIGNED_STRICT",
     "modal/centre grey dead (046) excluded the coin disc; "
     "coin-interior pixels still unread"),
    ("pgp_period_LF", "POINTER",
     "conditional: PGP selector/pad lane (058) assumed negative; "
     "pointer only"),
    ("this_is_a_hint", "POINTER",
     "unchanged; post-hoc meta-pointer"),
    ("cracking_face", "UNASSIGNED_STRICT",
     "unchanged; referent unidentified, U+1FAEB absent"),
    ("shuffle_rotate", "POINTER",
     "unchanged; tested permutation families dead"),
    ("skin_tones", "ASSIGNED",
     "MITM (047): sel9 assemblies dead under every simultaneous "
     "tone/gender error pattern in alphabet"),
    ("count_256", "ASSIGNED",
     "aggregate one-byte-per-emoji streams dead (050)"),
    ("arm_structure", "ASSIGNED",
     "arm-pair bitstream dead (043); conditional: structural "
     "bitmask (052) and novelty bits (053) assumed negative"),
    ("point_H", "ASSIGNED",
     "point-algebra k dead (045); conditional: H-y scalars "
     "(051) assumed negative; checkpoint stands"),
    ("s_byte_order", "EXPLAINED_TRACE",
     "unchanged; sampling-order trace under P1"),
]

PIPELINES = [
    (1, "P1_subset_rejection_H_checkpoint_k_elsewhere",
     "all-odd s fingerprint, H length+on-curve cost, unsorted s; "
     "nothing in Batch 05 weakens it",
     "a k extraction needing arm-B data, or sel9/arm-A "
     "transcription proof of error (059, conditional)"),
    (2, "P5_armA_assembly_armB_filler_or_second",
     "arm A is the sampled/data arm under P1",
     "arm-pair bits (043) and MITM error-tolerant assembly (047) "
     "dead; P5 has no named extraction left and is demoted "
     "toward P6 unless Batch 07 names one"),
    (3, "P6_second_channel_d_or_z",
     "z still unrecovered after >64k variants incl. SMF pipeline "
     "(041); author-corpus exact-bytes prediction (049) in tension",
     "recovery of exact signed bytes removes its necessity"),
]

# Park criteria from seat 050, evaluated honestly. The owner's
# standing order to continue until solved overrides parking.
PARK_EVAL = [
    ("criterion_1_batches_negative_no_proven_subresult",
     "CONDITIONAL: Batch 05 negative with no role-changing proven "
     "sub-result; Batch 06 seats 051-059 assumed negative, "
     "unconfirmed in this tree"),
    ("criterion_2_author_unanswered",
     "NOT_MET: author questions Q1-Q9 were drafted (050) but not "
     "posted; no answer and no refusal exists"),
    ("criterion_3_two_batches_no_lead_no_reduction",
     "PARTLY_MET: Batches 04-05 produced no live lead, but the "
     "pipeline set did reduce (P5 weakened, P4 residue retired)"),
    ("verdict",
     "PARK_NOT_TRIGGERED on criteria alone; and in any case the "
     "owner standing order to continue until solved OVERRIDES "
     "parking, so Batch 07 is ranked and the programme continues"),
]

# seat, title, falsifiable deliverable, why not already dead
BATCH07 = [
    (61, "exact Age and exact CLDR streams",
     "supply DerivedAge.txt and emoji-test.txt as data; exact "
     "age-value, CLDR group/subgroup and true CLDR rank/order "
     "byte streams, windows over full/arm orders; counted hits",
     "seat 044 used proxies only; ANALYSIS.md records exact-Age "
     "and exact-CLDR as untested"),
    (62, "second transcription source cross-check",
     "align an independent transcription source (alternate draw "
     "orders / second community list) to the CSV position by "
     "position; disagreement census by arm and sel9; exact forms "
     "re-run only where sources disagree; counted",
     "seat 059 (conditional) adjudicates against pixels; no seat "
     "cross-checked two independent text sources"),
    (63, "measured centroid coordinate quantization",
     "stdlib PNG decode (seat 016 route); per-cell centroid "
     "residual dx/dy vs fitted spiral, quantized to bytes at "
     "pre-registered scales; windows in draw/arm order; counted",
     "031 read residual cells as scalars, 046 read grey values; "
     "measured coordinate residuals as a byte stream are unread; "
     "seat 060 reads formula coordinates, not measured ones"),
    (64, "coin-interior pixel channel",
     "coin disc only: radial/angular sector means, colour-"
     "quantized bytes, per-channel LSB planes in scan order; "
     "exact 32-byte forms and windows; counted",
     "024/029/031/046 all excluded the coin disc; the coin is "
     "UNASSIGNED_STRICT and its interior was never read as data"),
    (65, "headline and date parameter grid",
     "pre-registered grid: numbers in headline/date (2022, 2026, "
     "06, 05, 17, 256, 800000-scale) as start/step/rotation/count "
     "parameters of arm-A/full low-byte extraction; counted grid",
     "040 killed headline/date as pads and constants; using them "
     "as extraction parameters is a different, untested role"),
    (66, "author generation-script reconstruction",
     "test whether the 256 set/order matches a plausible script: "
     "contiguous or category-filtered slice of emoji-test order, "
     "sorted/filtered emoji-table order; order-correlation and "
     "set-membership statistics with counted candidate streams",
     "049 used author corpus style; nobody reconstructed the "
     "emoji selection/ordering script itself"),
    (67, "z via raw forum and archive captures",
     "byte reconstruction from raw SMF views (printpage/wap2/RSS "
     "shapes) and archive captures of the OP; recovery check "
     "per counted variant set",
     "041 simulated the SMF pipeline, 011 tried 8 archive-headed "
     "copies; raw-view and captured-byte forms are untested"),
    (68, "equivalence graph edge stream",
     "graph over 256 rows, edge iff rows differ by exactly one "
     "modifier (tone/gender/direction/VS16/ZWJ part); degree "
     "stream and edge-endpoint streams in draw order; counted",
     "005/018 read class ids and sizes; the pairwise equivalence "
     "graph itself was never read as data"),
    (69, "PNG scanline filter and IDAT byte streams",
     "per-scanline filter-type bytes (2048) and IDAT compressed "
     "bytes as streams; windows and exact forms; counted",
     "010 inventoried chunks, 031 read residuals, 036 gated "
     "fonts; encoder filter choices were never read as a channel"),
    (70, "synthesis and Batch 08 ranking",
     "role table re-audit after Batch 07, pipeline re-rank, "
     "park criteria re-evaluated under the standing order; "
     "Batch 08 seats ranked with falsifiers",
     "synthesis seats 030/040/050/060 each re-tested the verdict "
     "against new batches; 070 does the same for Batch 07"),
]

DEAD_NOT_PROPOSED = [
    "UTF-16 surrogate streams: RGI UTF-16 dead (017), sel9 UTF-16 "
    "dead (021)",
    "golden-angle fractional byte windows as a headline lane: "
    "angle/radius generators dead over selected sequences (004); "
    "only the Cartesian quantization in this seat is new",
    "Kangaroo/interval DLP, hash grinding, meta-clue revival, "
    "tone-mean re-tests, unnamed sel9 transforms",
    "contiguous low-byte window re-runs and element-role hunting "
    "for market sentence/date without a parameter role (065 is "
    "the bounded exception)",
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
          "unassigned=4_of_15")
    assert [p[0] for p in PIPELINES] == [1, 2, 3]
    for rank, name, basis, falsifier in PIPELINES:
        assert basis and falsifier
        print("pipeline rank=%d name=%s" % (rank, name))
    assert len(PARK_EVAL) == 4
    for key, verdict in PARK_EVAL:
        assert verdict
        print("park_eval %s=%s" % (key, verdict))
    print("standing_order_overrides_park=True programme_continues=True")
    assert [s[0] for s in BATCH07] == list(range(61, 71))
    for seat, title, deliverable, survives in BATCH07:
        assert title and deliverable and survives
        print("batch07 seat=%03d title=%s" % (seat, title))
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


def coord_streams():
    golden_angle = math.pi * (3.0 - math.sqrt(5.0))
    streams = []
    for sign in (1, -1):
        for disc in (True, False):
            xs = []
            ys = []
            for n in range(1, 257):
                theta = sign * n * golden_angle
                radius = math.sqrt(n / 256.0) if disc else 1.0
                x = 0.5 + 0.5 * radius * math.cos(theta)
                y = 0.5 + 0.5 * radius * math.sin(theta)
                xs.append(min(255, int(x * 256.0)))
                ys.append(min(255, int(y * 256.0)))
            streams.append((bytes(xs), bytes(ys)))
    return streams


def windows(family, stream):
    for start in range(len(stream) - 31):
        check(family, int.from_bytes(stream[start:start + 32], "big"))


def family_coordinates():
    for xs, ys in coord_streams():
        assert len(xs) == 256 and len(ys) == 256
        for stream in (xs, ys):
            windows("coord_window", stream)
            windows("coord_arm_window", stream[0::2])
            windows("coord_arm_window", stream[1::2])
        interleaved = bytes(v for pair in zip(xs, ys) for v in pair)
        assert len(interleaved) == 512
        windows("coord_interleave", interleaved)


def main():
    started = time.time()
    anchors()
    synthesis_pack()
    family_coordinates()
    total_gen = 0
    total_uniq = 0
    for family in sorted(STATS):
        gen, uniq, hits = STATS[family]
        total_gen += gen
        total_uniq += uniq
        print("family=%s generated=%d unique=%d hits=%d"
              % (family, gen, uniq, hits))
    # Exact generated counts by construction: 4 (sign x mode) pairs,
    # each with an x and a y stream.
    # coord_window:     4 x 2 streams x 225 windows        = 1800
    # coord_arm_window: 4 x 2 streams x 2 arms x 97        = 1552
    # coord_interleave: 4 interleaved streams x 481        = 1924
    assert STATS["coord_window"][0] == 1800
    assert STATS["coord_arm_window"][0] == 1552
    assert STATS["coord_interleave"][0] == 1924
    assert total_gen == 5276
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
