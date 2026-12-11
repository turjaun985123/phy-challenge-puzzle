#!/usr/bin/env python3
"""Seat 040 adversarial synthesis: role-assignment audit (Batch 04).

Mission: force every artifact element into an assigned role under the
surviving pipelines P1/P5/P6 (seat 030 definitions), or declare the
author's "no useless information" claim falsified in its strict form.

  P1 subset rejection: author samples 9 distinct arm-A positions until
     sel9 low bytes total 32 and land on-curve (H = reading-rules
     checkpoint); sampled order becomes s byte order; k elsewhere.
  P5 arm-A assembly: arm A is the data arm, H = checkpoint, arm B is
     filler or a second channel.
  P6 second channel: image/text also carries a d/z recovery path
     (needed if exact signed bytes are not recoverable from the post).

This script does three deterministic things:
  1. Anchors: recomputes the factual basis of every role assignment
     (separator count, date/headline presence, extra-LF variants, coin
     as 257th visual element, PGP plaintext claim, post-hoc elements
     present in HINTS.md but absent from the signed text, cracking
     face absent from the transcription, skin-tone modifiers
     load-bearing in H, 256 rows / 128+128 arms, sel9 all arm A,
     H byte-exact and on-curve, s unsorted with inversions).
  2. Role table: one row per mandated element with a role under each
     pipeline and a status. Statuses: ASSIGNED (load-bearing),
     POINTER (redundant instruction, no unique payload), Z_FODDER
     (inside signed bytes, wording/count free), EXPLAINED_TRACE
     (artifact of construction, carries no extra payload),
     UNASSIGNED_STRICT (no role found; falsifies the strict claim).
     The audit verdict is mechanical: if any element is
     UNASSIGNED_STRICT, strict "no useless information" is falsified
     conditional on the dead list; the weak form (every element is
     assigned, pointer, fodder, or trace) is reported separately.
  3. NEW candidate family, not in the dead list (see FINDINGS.md):
     (a) artifact-element pads: H body / sel9 s-order body / reversed
         H body / arm-A first-32 low bytes, byte-wise XOR/add/sub
         with tiled bytes of the unassigned/pointer elements
         (headline, date, separator, author name, title, hint
         sentence, cracking face, shuffle/rotate, PGP plaintext),
         plus scalar add/sub of element constants. Seat 021 pads
         were s-derived; seat 010 tested raw text windows; no seat
         used artifact-element bytes as pads over sel9/arm-A bases.
     (b) emoji-name metric streams: per-emoji name length and
         name word-count byte streams, every 32-byte window over
         full/arm-A/arm-B orders, plus sel9 tiled exact forms.
         Seat 009 tested name initials/word-initials/full names at
         three offsets only; name length / word count were never
         read as data by any seat.
     Every unique candidate: one mul_jac, checked as k (x mod n == r,
     z-free) and as d (compress == target). A hit prints HIT + count
     only, never the scalar. Deterministic, pure stdlib, exit 0 on a
     clean negative. No local execution was performed (CI only law).
"""
import csv
import json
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
CRACKING_FACE = 0x1FAEB
SHUFFLE = 0x1F500
ROTATE = 0x1F504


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
    hints = read_text("HINTS.md")
    with open(os.path.join(ROOT, "data", "puzzle.json"),
              encoding="utf-8") as f:
        puzzle = json.load(f)

    assert HEADER == 39
    assert all(b % 2 == 1 for b in S_BYTES)
    assert len(set(S_BYTES)) == 9
    assert low_bytes(SEL_ROWS) == H_BODY, "sel9 body anchor"
    assert on_curve_body(H_BODY), "H on curve anchor"
    assert oracle.compress(oracle.mul_jac(1)) == bytes.fromhex(
        "0279be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798")

    # Headline / date / separator anchors.
    assert "=================" in text
    assert "==================" not in text
    sep_count = 17
    assert "The kTimesG 2026/06/05" in text
    assert "Bitcoin has worst weekly fall since 2022" in text
    assert "no loose ends, no hashing" in text
    tail = text.split("2026/06/05", 1)[1].strip()
    headline_words = len(tail.split())

    # Extra LF: absent from the canonical transcription, present as a
    # documented variant; exact layout still unrecovered (>54k dead).
    assert "\n" not in text
    variant_names = [name for name, _ in oracle.text_variants()]
    assert any("lf" in name for name in variant_names)

    # Coin: 256 transcribed emojis + coin in the image note, so the
    # coin is a 257th visual element with no transcription row.
    assert puzzle["image"]["emoji_count_claim"] == 256
    assert "coin" in puzzle["image"]["note"]
    with open(os.path.join(ROOT, "assets", "puzzle.png"), "rb") as f:
        png_head = f.read(24)
    assert png_head[:8] == bytes([137, 80, 78, 71, 13, 10, 26, 10])
    png_w = int.from_bytes(png_head[16:20], "big")
    png_h = int.from_bytes(png_head[20:24], "big")
    assert (png_w, png_h) == (2048, 2048)

    # PGP plaintext claim (decryption itself proven by seat 007).
    assert puzzle["pgp_plaintext_claim"].startswith("2e0a")

    # Post-hoc elements: in HINTS.md, not in the signed text. They
    # therefore cannot carry unique payload if "everything required
    # is in the first post" holds; at most they point.
    assert "This is a hint." in hints
    assert "This is a hint." not in text
    assert "cracking face" in hints
    all_cps = set(cp for r in ROWS for cp in r[2])
    cracking_in_image = CRACKING_FACE in all_cps
    shuffle_in_image = SHUFFLE in all_cps
    rotate_in_image = ROTATE in all_cps
    assert not cracking_in_image

    # Skin tones load-bearing: stripping tone modifiers from sel9
    # changes the H body.
    stripped = bytes(cp & 0xFF for r in SEL_ROWS for cp in r[2]
                     if not (0x1F3FB <= cp <= 0x1F3FF))
    assert stripped != H_BODY
    tone_rows = sum(1 for r in ROWS
                    if any(0x1F3FB <= cp <= 0x1F3FF for cp in r[2]))

    # 256 count / arm structure / s order.
    assert len(ARM_A) == 128 and len(ARM_B) == 128
    assert all(BY_POS[p][1] == "A" for p in SEL)
    assert 256 not in S_BYTES and 0 not in S_BYTES
    inversions = 0
    for i in range(9):
        for j in range(i + 1, 9):
            if S_BYTES[i] > S_BYTES[j]:
                inversions += 1
    assert inversions > 0, "s is unsorted"

    print("anchor_ok=True sep_count=%d headline_words_after_date=%d "
          "png=%dx%d tone_rows=%d s_inversions=%d sel=%s "
          "cracking_in_image=%s shuffle_in_image=%s rotate_in_image=%s"
          % (sep_count, headline_words, png_w, png_h, tone_rows,
             inversions, ",".join(str(p) for p in SEL),
             cracking_in_image, shuffle_in_image, rotate_in_image))
    return headline_words


# element, status, role under P1, role under P5, role under P6
ROLE_TABLE = [
    ("headline_market_sentence", "UNASSIGNED_STRICT",
     "z-fodder only; any wording works, tail clause is the instruction",
     "same as P1",
     "same; no d/z payload identified in wording"),
    ("headline_tail_no_loose_ends_no_hashing", "POINTER",
     "instruction: excludes hash-as-puzzle constructions",
     "same as P1", "same as P1"),
    ("date_2026_06_05", "UNASSIGNED_STRICT",
     "z-fodder; post date already public, digits carry no proven role",
     "same as P1",
     "same; digit-parameter role tested this seat, not assumed"),
    ("separator_17_equals", "Z_FODDER",
     "boundary marker abstract|headline inside signed bytes; "
     "count 17 itself arbitrary (seat 006 searched counts 1..32 for z)",
     "same as P1", "same as P1"),
    ("extra_LF", "ASSIGNED",
     "z-layout discriminator; author says it cannot be removed, so "
     "it is load-bearing for exact signed bytes, not for k",
     "same as P1",
     "if z is truly unrecoverable, this is the element P6 must replace"),
    ("coin", "UNASSIGNED_STRICT",
     "spiral origin / thematic centre only; 257th visual element, "
     "no transcription row, 129-class coin theory dead (seat 018)",
     "same as P1; not arm data",
     "only surviving data role would be a pixel/residual channel "
     "(Batch 04 PNG-residual lane, conditional)"),
    ("pgp_period_LF", "POINTER",
     "points at period+LF layout in signed text; redundant with "
     "extra LF, carries no unique payload",
     "same as P1", "same as P1"),
    ("this_is_a_hint", "POINTER",
     "meta-pointer with no payload; post-hoc, absent from signed text",
     "same as P1", "same as P1"),
    ("cracking_face", "UNASSIGNED_STRICT",
     "post-hoc pointer; U+1FAEB absent from transcription, referent "
     "unidentified (face category? breakage? bait like meta-clue)",
     "same as P1", "same as P1"),
    ("shuffle_rotate", "POINTER",
     "instruction pointer to permutation/rotation reading; tested "
     "permutation families dead (seats 014/027), referent unidentified",
     "same as P1", "same as P1"),
    ("skin_tones", "ASSIGNED",
     "modifiers load-bearing in H body; normalization channel",
     "load-bearing in arm-A data and H",
     "same as P5"),
    ("count_256", "ASSIGNED",
     "byte-index capacity: one s byte selects one position; "
     "position 256 and byte 0 are dead slots (minor waste)",
     "128+128 arm capacity", "same as P5"),
    ("arm_structure", "ASSIGNED",
     "arm A = sampled pool for sel9; arm B role weak under pure P1",
     "arm A data arm, arm B filler/second channel",
     "arm B = candidate d/z second channel"),
    ("point_H", "ASSIGNED",
     "checkpoint proving reading rules (positions, order, low bytes, "
     "modifiers); not k/d/R (seats 015/021)",
     "same as P1", "same as P1"),
    ("s_byte_order", "EXPLAINED_TRACE",
     "sampling order trace under P1; explains unsorted s, carries "
     "no payload beyond the position set",
     "same as P1",
     "same; chunk-permutation payload reading dead (seat 027)"),
]


def role_audit():
    mandated = ["headline", "date", "separator", "extra_LF", "coin",
                "pgp", "this_is_a_hint", "cracking_face",
                "shuffle_rotate", "skin_tones", "count_256",
                "arm_structure", "point_H", "s_byte_order"]
    names = [row[0] for row in ROLE_TABLE]
    for token in mandated:
        assert any(token in name for name in names), token
    counts = {}
    for name, status, p1, p5, p6 in ROLE_TABLE:
        assert p1 and p5 and p6
        counts[status] = counts.get(status, 0) + 1
        print("role element=%s status=%s" % (name, status))
    unassigned = counts.get("UNASSIGNED_STRICT", 0)
    print("role_counts=%s elements=%d" % (sorted(counts.items()),
                                          len(ROLE_TABLE)))
    # Mechanical verdict: strict claim requires every element to be
    # load-bearing payload/instruction. POINTER/Z_FODDER/TRACE rows
    # already break the strictest reading; UNASSIGNED_STRICT rows
    # break even the charitable reading (assigned-or-pointer).
    if unassigned:
        print("verdict_strict_no_useless=FALSIFIED_CONDITIONAL "
              "unassigned=%d" % unassigned)
    else:
        print("verdict_strict_no_useless=NOT_FALSIFIED")
    weak_ok = all(row[1] != "UNASSIGNED_STRICT" for row in ROLE_TABLE)
    print("verdict_weak_assigned_or_pointer=%s" % weak_ok)
    return counts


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


def family_artifact_pads(headline_words):
    bases = [
        ("h_body", H_BODY),
        ("sel9_sorder", low_bytes(SEL_SORDER_ROWS)),
        ("h_body_rev", H_BODY[::-1]),
        ("armA_first32", low_bytes(ARM_A)[:32]),
    ]
    for _, base in bases:
        assert len(base) == 32
    pads = [
        b"Bitcoin has worst weekly fall since 2022 looks bad this "
        b"bearish cycle around and no end is in sight",
        b"The kTimesG 2026/06/05",
        b"2026/06/05",
        b"20260605",
        b"=" * 17,
        b"kTimesG",
        b"Phy Challenge",
        b"This is a hint.",
        b"no loose ends, no hashing",
        chr(CRACKING_FACE).encode("utf-8"),
        (chr(SHUFFLE) + chr(ROTATE)).encode("utf-8"),
        b".\n",
        b"Bitcoin",
        b"phylo-based proof-of-equivalence",
    ]
    assert len(pads) == 14
    for _, base in bases:
        for pad in pads:
            tiled = tile(pad)
            check("artifact_pad",
                  int.from_bytes(bytes(a ^ b for a, b in
                                       zip(base, tiled)), "big"))
            check("artifact_pad",
                  int.from_bytes(bytes((a + b) & 0xFF for a, b in
                                       zip(base, tiled)), "big"))
            check("artifact_pad",
                  int.from_bytes(bytes((a - b) & 0xFF for a, b in
                                       zip(base, tiled)), "big"))
    constants = [17, headline_words, 20260605, 800000, 256, 2048]
    assert len(constants) == 6
    for _, base in bases:
        base_int = int.from_bytes(base, "big")
        for const in constants:
            check("artifact_const", base_int + const)
            check("artifact_const", base_int - const)


def family_name_metrics():
    subsets = [ROWS, ARM_A, ARM_B]
    streams = []
    for rows in subsets:
        streams.append(bytes(len(r[3]) & 0xFF for r in rows))
        streams.append(bytes(len(r[3].split()) & 0xFF for r in rows))
    for stream in streams:
        for start in range(len(stream) - 31):
            check("name_metric_window",
                  int.from_bytes(stream[start:start + 32], "big"))
    for rows in (SEL_ROWS, SEL_SORDER_ROWS):
        check("name_metric_sel9",
              int.from_bytes(tile(bytes(len(r[3]) & 0xFF
                                         for r in rows)), "big"))
        check("name_metric_sel9",
              int.from_bytes(tile(bytes(len(r[3].split()) & 0xFF
                                         for r in rows)), "big"))


def main():
    started = time.time()
    headline_words = anchors()
    role_audit()
    family_artifact_pads(headline_words)
    family_name_metrics()
    total_gen = 0
    total_uniq = 0
    for family in sorted(STATS):
        gen, uniq, hits = STATS[family]
        total_gen += gen
        total_uniq += uniq
        print("family=%s generated=%d unique=%d hits=%d"
              % (family, gen, uniq, hits))
    # Exact generated counts by construction:
    # artifact_pad 4 bases x 14 pads x 3 ops = 168
    # artifact_const 4 bases x 6 constants x 2 ops = 48
    # name_metric_window (225+225+97+97+97+97) = 838
    # name_metric_sel9 2 orders x 2 metrics = 4
    assert STATS["artifact_pad"][0] == 168
    assert STATS["artifact_const"][0] == 48
    assert STATS["name_metric_window"][0] == 838
    assert STATS["name_metric_sel9"][0] == 4
    assert total_gen == 1058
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
