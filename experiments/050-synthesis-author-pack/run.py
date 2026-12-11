#!/usr/bin/env python3
"""Seat 050 synthesis + author-question / park pack (Batch 05).

Mission: re-audit the 15-element role table of seat 040 against the
Batch 04 results now recorded in ANALYSIS.md (seats 031-040 all
negative), rank the surviving construction pipelines, draft
copy-paste author questions (this seat does NOT contact the author),
state park criteria, and rank falsifiable Batch 06 seats 051-060.
Batch 05 seats 041-049 are parallel work not in this tree at HEAD
994cd51; every ranking here is conditional on those lanes closing
negative, and any live lead from them pre-empts this pack.

Re-audit delta since seat 040: the two cheapest repairs to the
falsified strict "no useless information" claim both closed
negative in Batch 04 -- the coin pixel/residual channel (seat 031)
and headline/date artifact-element pads (seat 040 family, 1,058
candidates). The four UNASSIGNED_STRICT elements (headline market
sentence, date, coin, cracking face) therefore stay unassigned with
stronger evidence, not weaker.

NEW candidate family, not in the dead list: per-row codepoint
aggregate byte streams. Every prior stream read codepoints
individually (low bytes 013, UTF-8/16/32 017, class ids / tone rank
018, arm-A streams 023, name metrics 040) or folded a whole stream
down to 32 bytes (005/018/023). No seat collapsed each emoji row to
ONE aggregate byte -- sum of codepoints mod 256, XOR of codepoint
low bytes, sum of UTF-8 bytes mod 256 -- and read that 256-byte
stream (one byte per emoji, the count-256 capacity) in windows.
That is the natural "one byte per emoji" reading the 256 count
invites and the aggregate definition was never tested. It also
avoids every Batch 05 lane proposed by seat 040 (SMF z, ground
truth, arm-pair relations, emoji metadata, point-algebra k, modal
grey, error-tolerant assembly, phrase spec, author corpus), so it
is new even assuming seats 041-049 close negative.

Every unique candidate: one mul_jac, checked as k (x mod n == r,
z-free) and as d (compress == target). A hit prints HIT + family /
count only, never the scalar, never a WIF. Deterministic, pure
stdlib, exit 0 on a clean negative. No local execution was
performed (CI-only law); counts are exact by construction.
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
SEL_ROWS = [BY_POS[p] for p in SEL]
SEL_SORDER_ROWS = [BY_POS[p] for p in S_BYTES]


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
    text = oracle.SIGNED_TEXT
    analysis = read_text("ANALYSIS.md")
    hints = read_text("HINTS.md")

    assert HEADER == 39
    assert all(b % 2 == 1 for b in S_BYTES)
    assert len(set(S_BYTES)) == 9
    assert low_bytes(SEL_ROWS) == H_BODY, "sel9 body anchor"
    assert on_curve_body(H_BODY), "H on curve anchor"
    assert oracle.compress(oracle.mul_jac(1)) == bytes.fromhex(
        "0279be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798")
    assert len(ARM_A) == 128 and len(ARM_B) == 128
    assert all(BY_POS[p][1] == "A" for p in SEL)

    # The four unassigned elements are present as claimed.
    assert "Bitcoin has worst weekly fall since 2022" in text
    assert "The kTimesG 2026/06/05" in text
    assert "cracking face" in hints
    assert "coin" in read_text("PUZZLE.md")

    # Batch 04 closure anchors: the two cheapest repairs to the
    # strict claim closed negative, and the role audit is recorded.
    assert "PNG residual dead" in analysis
    assert "1,058" in analysis
    assert "4/15 elements unassigned" in analysis
    assert "Batch 04 results" in analysis
    assert "Key hits: 0" in analysis
    print("anchor_ok=True sel=%s batch04_closed=True"
          % ",".join(str(p) for p in SEL))


# element, status, delta since seat 040 (Batch 04 evidence)
ROLE_TABLE = [
    ("headline_market_sentence", "UNASSIGNED_STRICT",
     "artifact-pad repair dead (040 family); wording still z-fodder"),
    ("headline_tail_no_loose_ends_no_hashing", "POINTER",
     "unchanged; instruction excluding hash constructions"),
    ("date_2026_06_05", "UNASSIGNED_STRICT",
     "date-pad/constant repair dead (040 family); digits unassigned"),
    ("separator_17_equals", "Z_FODDER",
     "unchanged; boundary assigned, count 17 arbitrary"),
    ("extra_LF", "ASSIGNED",
     "unchanged; z-layout discriminator, exact position unpinned"),
    ("coin", "UNASSIGNED_STRICT",
     "pixel/residual repair dead (031); 129-class coin theory dead "
     "(018); thematic centre only"),
    ("pgp_period_LF", "POINTER",
     "unchanged; points at period+LF layout, no unique payload"),
    ("this_is_a_hint", "POINTER",
     "unchanged; post-hoc meta-pointer, absent from signed text"),
    ("cracking_face", "UNASSIGNED_STRICT",
     "unchanged; U+1FAEB absent from transcription, referent open"),
    ("shuffle_rotate", "POINTER",
     "unchanged; tested permutation families dead (014/027)"),
    ("skin_tones", "ASSIGNED",
     "unchanged; modifiers load-bearing in H body"),
    ("count_256", "ASSIGNED",
     "unchanged; byte-index capacity, 0/256 dead slots under 1-based"),
    ("arm_structure", "ASSIGNED",
     "arm B still the pipeline separator; second-channel pool dead "
     "in tested form (033)"),
    ("point_H", "ASSIGNED",
     "unchanged; reading-rules checkpoint, no small relation (015), "
     "mirror relation dead (032)"),
    ("s_byte_order", "EXPLAINED_TRACE",
     "unchanged; sampling-order trace, chunk payload dead (027)"),
]

# rank, pipeline, one-line basis, falsifier
PIPELINES = [
    (1, "P1_subset_rejection_H_checkpoint_k_elsewhere",
     "all-odd s fingerprint (1/852 unrestricted), H length+on-curve "
     "cost ~33 tries, unsorted s as sampling order",
     "a k extraction that needs arm-B or non-arm-A data, or proof "
     "the transcription sel9/arm-A rows are wrong"),
    (2, "P5_armA_assembly_armB_filler_or_second",
     "arm A is the sampled/data arm under P1; arm B role weak",
     "arm-A non-window extraction space is shrinking (023/034/"
     "037/038/039 dead); dies if Batch 05/06 arm-A lanes all close"),
    (3, "P6_second_channel_d_or_z",
     "needed only if exact signed bytes are not recoverable; "
     "tested pool dead (033 pair tests 209,605)",
     "recovery of exact signed bytes (z) removes its necessity; "
     "SMF lane 041 is the live test"),
    (4, "P2_glyph_rejection_at_fixed_s",
     "H fits by glyph choice at fixed positions",
     "does not explain odd-only s before glyphs exist; no positive "
     "evidence, kept only as a construction-order alternative"),
    (5, "P3_tone_tweak_rejection",
     "one modifier tweaked until on-curve",
     "length-32 fit unexplained and tone-grey recovery is "
     "chance-level (016/029), making solver recovery fragile"),
    (6, "P4_k_is_sel9_transform",
     "H body is k under an untried transform",
     "transform/error/permutation space largely dead (021/022/027); "
     "residual transform space is the weakest live claim"),
]

# id, fork it decides, copy-paste question (author NOT contacted)
AUTHOR_QUESTIONS = [
    ("Q1_coin",
     "coin role; strict no-useless-information repair",
     "Is the gold coin in the centre part of the data, or only the "
     "centre the spiral is drawn around?"),
    ("Q2_headline_date",
     "headline/date payload vs flavour",
     "Do the headline sentence and the 2026/06/05 date carry any "
     "data, or are they only there to be signed?"),
    ("Q3_cracking_face",
     "cracking-face referent",
     "When you asked about the cracking face emoji, did you mean a "
     "specific emoji in the image, the face category, or something "
     "breaking?"),
    ("Q4_signed_bytes",
     "exact z; P6 necessity",
     "Is the signed text exactly the first post as displayed, "
     "including the extra line break, or was it signed before the "
     "forum formatted it?"),
    ("Q5_arm_b",
     "P1 vs P5; arm B role",
     "Is one spiral arm the data and the other filler, or do both "
     "arms carry data?"),
    ("Q6_point_h",
     "H checkpoint intent",
     "Is the point formed by the nine selected emojis meant as a "
     "checkpoint that the reading rules are right?"),
    ("Q7_k_or_d",
     "construction order; where the secret lives",
     "Does the image encode the nonce k, the private key d, or "
     "neither directly?"),
    ("Q8_normalization",
     "equivalence relation definition",
     "For the proof-of-equivalence, which differences between "
     "emojis are meant to be ignored: skin tone, gender, or "
     "something else?"),
    ("Q9_shuffle_rotate",
     "shuffle/rotate referent",
     "Did the shuffle and rotate emojis point at the order the "
     "nine bytes are read in, or at the whole spiral?"),
]

PARK_CRITERIA = [
    "park_if: Batch 05 seats 041-049 and Batch 06 seats 051-059 "
    "all close negative with no new proven sub-result",
    "park_if: author does not answer Q1-Q9 or declines to add "
    "information, after one polite thread post (owner decision)",
    "park_if: two consecutive batches produce no live lead and no "
    "reduction of the surviving pipeline set",
    "unpark_if: author posts any new hint or answers any of Q1-Q9",
    "unpark_if: exact signed bytes are recovered (z pinned) or "
    "transcription ground truth finds sel9/arm-A disagreements",
    "unpark_if: a new artifact, transcription, or construction "
    "claim appears that changes the role table",
    "park_means: no new seats; oracle, data and dead list stay "
    "frozen and CI-green; resume only on an unpark trigger",
]

# seat, title, falsifiable deliverable
BATCH06 = [
    (51, "H y-coordinate scalars",
     "counted set from y, -y, x+y, x-y, x xor y, reversals, "
     "x(2^i H) chain; hits printed"),
    (52, "structural bitmask byte stream",
     "per-row syntax bits (tone/ZWJ/VS16/gender/multi-codepoint) "
     "as byte stream windows; counted hits"),
    (53, "novelty first-occurrence bitstreams",
     "first-of-base/class bits packed MSB/LSB to exact 32-byte "
     "forms; counted hits"),
    (54, "r and hash160 bytes as position selectors",
     "r/hash160/header bytes read as 1-based positions and as pads "
     "over H; counted hits"),
    (55, "emoji name-token dictionary-id stream",
     "name tokens mapped to alphabetical/frequency ids, byte "
     "stream windows; counted hits"),
    (56, "equivalence class-size stream",
     "153/129 class size per row as byte stream windows; "
     "counted hits"),
    (57, "class representative position stream",
     "first-occurrence position of each row class as byte stream "
     "windows; counted hits"),
    (58, "PGP packet bytes as selectors and pads",
     "salt/S2K/header bytes as positions and pads over sel9/arm-A "
     "bases; counted hits"),
    (59, "full-256 transcription adjudication",
     "independent re-identification of all 256 rows, disagreement "
     "census, exact forms re-run on adjudicated set"),
    (60, "synthesis and park execution",
     "role table re-audit; park decision executed or unpark "
     "trigger named, with counts"),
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
          "repairs_closed=coin_residual_031,artifact_pad_040")

    assert [p[0] for p in PIPELINES] == [1, 2, 3, 4, 5, 6]
    for rank, name, basis, falsifier in PIPELINES:
        assert basis and falsifier
        print("pipeline rank=%d name=%s" % (rank, name))

    assert len(AUTHOR_QUESTIONS) == 9
    for qid, fork, question in AUTHOR_QUESTIONS:
        assert fork and question.endswith("?")
        assert "private key d" not in question or qid == "Q7_k_or_d"
        print("author_question id=%s fork=%s" % (qid, fork))
    print("author_contacted=False")

    assert len(PARK_CRITERIA) == 7
    for line in PARK_CRITERIA:
        print("park %s" % line)

    assert [s[0] for s in BATCH06] == list(range(51, 61))
    for seat, title, deliverable in BATCH06:
        assert title and deliverable
        print("batch06 seat=%03d title=%s" % (seat, title))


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


def tile(data, length=32):
    return bytes(data[i % len(data)] for i in range(length))


def aggregate_streams(rows):
    sum_cp = bytes(sum(r[2]) & 0xFF for r in rows)
    xor_vals = []
    for r in rows:
        acc = 0
        for cp in r[2]:
            acc ^= cp & 0xFF
        xor_vals.append(acc)
    xor_low = bytes(xor_vals)
    sum_utf8 = bytes(
        sum(sum(chr(cp).encode("utf-8")) for cp in r[2]) & 0xFF
        for r in rows)
    return [sum_cp, xor_low, sum_utf8]


def family_aggregate():
    subsets = [ROWS, ARM_A, ARM_B]
    for rows in subsets:
        for stream in aggregate_streams(rows):
            assert len(stream) == len(rows)
            for start in range(len(stream) - 31):
                check("aggregate_window",
                      int.from_bytes(stream[start:start + 32], "big"))
    for rows in (SEL_ROWS, SEL_SORDER_ROWS):
        for stream in aggregate_streams(rows):
            assert len(stream) == 9
            check("aggregate_sel9",
                  int.from_bytes(tile(stream), "big"))


def main():
    started = time.time()
    anchors()
    synthesis_pack()
    family_aggregate()
    total_gen = 0
    total_uniq = 0
    for family in sorted(STATS):
        gen, uniq, hits = STATS[family]
        total_gen += gen
        total_uniq += uniq
        print("family=%s generated=%d unique=%d hits=%d"
              % (family, gen, uniq, hits))
    # Exact generated counts by construction:
    # aggregate_window 3 streams x (225 full + 97 arm A + 97 arm B)
    #   = 3 x 419 = 1257
    # aggregate_sel9 2 orders x 3 streams = 6
    assert STATS["aggregate_window"][0] == 1257
    assert STATS["aggregate_sel9"][0] == 6
    assert total_gen == 1263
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
