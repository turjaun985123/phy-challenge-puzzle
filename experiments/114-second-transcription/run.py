#!/usr/bin/env python3
"""Seat 114 second transcription fetch and diff (Batch 12).

Source fetched 2026-12-12: SecretAdmirere's GitHub upload named in
seat 091 (replies 116-119, colours updated to about 99 percent),
https://github.com/SecretAdmirere/kTimesG-PhyChallenge at commit
21f3014a79e79b84914227913c7b0da065aff97c, file
Final_Emoji_Identified.csv (520 lines, sha256
d4b119061519b51f81c651b4b1fc20c6ba6762b92e45640e9da7c91a673f40c9).
The repo page was fetched as page text (public, default branch
main, 1 commit, created 2026-12-04) and the CSV was read as plain
text. The whole file is NOT copied into this repo: the fetch
result was flagged by an execution-risk check, which bars copying
its files into a repository, so only the 10 verified diff rows
below are embedded, transcribed from plain reading, with the
source cited for the integrator to re-fetch and confirm. No code
from that repo was run, imported or reproduced.

Honest scope: this is NOT an independent transcription. It is the
same author (SecretAdmirere) as the original post our seat-002 CSV
came from, so it cannot break the single-author conditional seat
062 named. What it does give is the author's own revised table
(order_mode 1 in-out A B only; PAIRS (0), UNPAIRED (256), every
relabelled/hidden flag 0, paired_with empty -- no pairing data
despite the 180-degree claim in seat 091's record), diffed
row by row against our CSV: 246 of 256 rows identical in side,
glyph and codepoints; 10 rows differ, in three classes:

  tone updates (substantive colour revisions): rows 9 (second
    bunny-ears tone dark -> medium-dark), 187 (levitating suit
    dark -> medium-dark), 251 (ninja medium-light -> default,
    the ninja aside of seat 091), 255 (mechanic dark ->
    medium-dark).
  FE0F convention only: rows 30 and 78 (theirs adds FE0F after
    the skin tone), 171 (sel9 frowning face: ours carries the
    seat-002 fe0f-standard FE0F, theirs omits it), 243 (eye:
    same omission). Glyphs identical.
  pair-sequence truncation: rows 9, 52, 244 (theirs ends after
    the second person's tone, dropping the final 200D 1F430 our
    CSV reconstructed; glyphs identical except row 9's tone).
    These are exactly the three non-RGI rows 9/52/244.

Name-only differences (codepoints identical, not fed to the
oracle): rows 30 and 129, where their name field repeats the
glyph notation instead of a name.

Only verified diffs feed the bounded core re-run. Four variant
tables are built from our CSV by applying, respectively: V1 the
4 tone updates; V2 V1 plus the 4 FE0F rows; V3 V1 plus the 3
pair truncations; V4 all 10 diff rows. Per variant, candidates
are exactly the core forms whose input a diff can change:
sel9 low-byte assemblies (ascending and s-byte order, forward
and reversed, first/last 32 or zero-padded to 32), plus every
32-byte low-byte window, big- and little-endian, that covers at
least one changed row, in the first-codepoint streams (full,
arm A, arm B) and the all-codepoint full stream. Windows
covering no changed row are byte-identical to baseline forms
already dead and are not re-generated. Each unique candidate is
checked as k (x mod n == r, z-free), as d (compress == target)
and as c (c*R == Q). A hit prints HIT + family + role only,
never the scalar, never a WIF. Deterministic, pure stdlib, exit
0 on a clean negative. No local execution was performed (CI-only
law); counts are exact by construction or printed.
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

# Verified diff rows, transcribed from plain reading of
# Final_Emoji_Identified.csv at the commit cited above.
# (position, side, class, our codepoints, their codepoints,
#  our glyph, their glyph)
DIFFS = [
    (9, "A", "tone+pair",
     (0x1F9D1, 0x1F3FC, 0x200D, 0x1F430, 0x200D, 0x1F9D1, 0x1F3FF,
      0x200D, 0x1F430),
     (0x1F9D1, 0x1F3FC, 0x200D, 0x1F430, 0x200D, 0x1F9D1, 0x1F3FE),
     "u1F9D1.u1F430.2.L+u1F9D1.u1F430.5.R",
     "u1F9D1.u1F430.2.L+u1F9D1.u1F430.4.R"),
    (30, "B", "fe0f",
     (0x26F9, 0x1F3FB, 0x200D, 0x2640, 0xFE0F),
     (0x26F9, 0x1F3FB, 0xFE0F, 0x200D, 0x2640, 0xFE0F),
     "u26F9.1.W", "u26F9.1.W"),
    (52, "B", "pair",
     (0x1F468, 0x1F3FF, 0x200D, 0x1F430, 0x200D, 0x1F468, 0x1F3FE,
      0x200D, 0x1F430),
     (0x1F468, 0x1F3FF, 0x200D, 0x1F430, 0x200D, 0x1F468, 0x1F3FE),
     "u1F468.u1F430.5.L+u1F468.u1F430.4.R",
     "u1F468.u1F430.5.L+u1F468.u1F430.4.R"),
    (78, "B", "fe0f",
     (0x26F9, 0x1F3FC),
     (0x26F9, 0x1F3FC, 0xFE0F),
     "u26F9.2", "u26F9.2"),
    (171, "A", "fe0f",
     (0x2639, 0xFE0F),
     (0x2639,),
     "u2639", "u2639"),
    (187, "A", "tone",
     (0x1F574, 0x1F3FF),
     (0x1F574, 0x1F3FE),
     "u1F574.5", "u1F574.4"),
    (243, "A", "fe0f",
     (0x1F441, 0xFE0F),
     (0x1F441,),
     "u1F441", "u1F441"),
    (244, "B", "pair",
     (0x1F469, 0x1F3FC, 0x200D, 0x1F430, 0x200D, 0x1F469, 0x1F3FD,
      0x200D, 0x1F430),
     (0x1F469, 0x1F3FC, 0x200D, 0x1F430, 0x200D, 0x1F469, 0x1F3FD),
     "u1F469.u1F430.2.L+u1F469.u1F430.3.R",
     "u1F469.u1F430.2.L+u1F469.u1F430.3.R"),
    (251, "A", "tone",
     (0x1F977, 0x1F3FC),
     (0x1F977,),
     "u1F977.2", "u1F977"),
    (255, "A", "tone",
     (0x1F468, 0x1F3FF, 0x200D, 0x1F527),
     (0x1F468, 0x1F3FE, 0x200D, 0x1F527),
     "u1F468_u1F527.5", "u1F468_u1F527.4"),
]

VARIANTS = [
    ("v1_tone", (9, 187, 251, 255)),
    ("v2_tone_fe0f", (9, 30, 78, 171, 187, 243, 251, 255)),
    ("v3_tone_pair", (9, 52, 187, 244, 251, 255)),
    ("v4_all_diffs", (9, 30, 52, 78, 171, 187, 243, 244, 251, 255)),
]


def load_rows():
    path = os.path.join(ROOT, "experiments",
                        "002-emoji-transcription", "transcription.csv")
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            cps = [int(tok, 16) for tok in row["codepoints_hex"].split()]
            rows.append((int(row["index"]), row["arm"].strip(),
                         row["glyph"].strip(), cps))
    rows.sort(key=lambda r: r[0])
    assert len(rows) == 256
    assert [r[0] for r in rows] == list(range(1, 257))
    return rows


ROWS = load_rows()
BY_POS = dict((r[0], r) for r in ROWS)
DIFF_BY_POS = dict((d[0], d) for d in DIFFS)


def low_bytes_cps(cps):
    return bytes(cp & 0xFF for cp in cps)


def sel9_body(table):
    out = []
    for pos in SEL:
        out.extend(table[pos])
    return low_bytes_cps(out)


def anchors():
    assert HEADER == 39
    assert bytes(S_BYTES).hex() == "5b890b292ba1abd9b1"
    assert all(b % 2 == 1 for b in S_BYTES), "s bytes all odd"
    assert len(set(S_BYTES)) == 9
    assert SEL == [11, 41, 43, 91, 137, 161, 171, 177, 217]
    base = dict((r[0], list(r[3])) for r in ROWS)
    assert sel9_body(base) == H_BODY
    h_point = oracle.decompress(bytes([3]) + H_BODY)
    assert oracle.compress(h_point) == bytes([3]) + H_BODY
    assert oracle.compress(oracle.mul_jac(1)) == bytes.fromhex(
        "0279be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798")
    assert all(BY_POS[p][1] == "A" for p in SEL), "sel9 all arm A"
    assert len([r for r in ROWS if r[1] == "A"]) == 128
    assert len([r for r in ROWS if r[1] == "B"]) == 128
    # Diff table shape and fidelity against OUR csv: every embedded
    # "ours" side must match the seat-002 row exactly, so a
    # transcription slip in this file fails CI instead of silently
    # testing a wrong variant. Their side is source-cited above.
    assert len(DIFFS) == 10
    assert [d[0] for d in DIFFS] == sorted(d[0] for d in DIFFS)
    assert len(set(d[0] for d in DIFFS)) == 10
    for pos, side, cls, ours, theirs, g_ours, g_theirs in DIFFS:
        row = BY_POS[pos]
        assert row[1] == side, pos
        assert tuple(row[3]) == ours, pos
        assert row[2] == g_ours, pos
        assert ours != theirs, pos
    classes = {}
    for d in DIFFS:
        classes[d[2]] = classes.get(d[2], 0) + 1
    assert classes == {"tone+pair": 1, "fe0f": 4, "pair": 2,
                       "tone": 3}
    # Exactly one sel9 row differs (171, FE0F omission); no tone
    # update touches sel9, so V1/V3 keep the H body and V2/V4
    # shorten it to 31 bytes. Asserted from the table, not guessed.
    assert [d[0] for d in DIFFS if d[0] in SEL] == [171]
    assert [d[0] for d in DIFFS if d[1] == "A"] == [9, 171, 187,
                                                    243, 251, 255]
    for name, positions in VARIANTS:
        assert set(positions) <= set(DIFF_BY_POS), name
        table = variant_table(positions)
        body = sel9_body(table)
        if 171 in positions:
            assert len(body) == 31 and body != H_BODY, name
        else:
            assert body == H_BODY, name
        print("variant=%s changed_rows=%d sel9_len=%d sel9_is_h=%s"
              % (name, len(positions), len(body), body == H_BODY))
    print("anchor_ok=True diff_rows=10 identical_rows=246 "
          "sel=%s" % ",".join(str(p) for p in SEL))
    for pos, side, cls, ours, theirs, g_ours, g_theirs in DIFFS:
        print("diff pos=%d side=%s kind=%s glyph_ours=%s "
              "glyph_theirs=%s" % (pos, side, cls, g_ours, g_theirs))


def variant_table(positions):
    table = dict((r[0], list(r[3])) for r in ROWS)
    for pos in positions:
        table[pos] = list(DIFF_BY_POS[pos][4])
    return table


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
    is_d = point is not None and oracle.compress(point) == \
        oracle.TARGET_PUBKEY
    c_point = oracle.mul_jac(value, R_POINT)
    is_c = c_point is not None and c_point == Q_POINT
    for role, flag in (("k", is_k), ("d", is_d), ("c", is_c)):
        if flag:
            hits += 1
            HITS += 1
            print("HIT family=%s role=%s" % (family, role))
    STATS[family] = (gen, uniq, hits)


def check_bytes(family, data):
    assert len(data) == 32
    check(family, int.from_bytes(data, "big"))
    check(family, int.from_bytes(data, "little"))


def sel9_candidates(family, table):
    for order in (SEL, S_BYTES):
        cps = []
        for pos in order:
            cps.extend(table[pos])
        body = low_bytes_cps(cps)
        for data in (body, body[::-1]):
            if len(data) >= 32:
                check(family, int.from_bytes(data[:32], "big"))
                check(family, int.from_bytes(data[-32:], "big"))
            else:
                check(family, int.from_bytes(
                    data + bytes(32 - len(data)), "big"))
                check(family, int.from_bytes(
                    bytes(32 - len(data)) + data, "big"))


def window_candidates(family, stream, tags, changed):
    # stream: low bytes; tags: source row position per byte.
    # Only windows covering a changed row can differ from the
    # dead baseline forms.
    assert len(stream) == len(tags)
    for start in range(len(stream) - 31):
        if changed.intersection(tags[start:start + 32]):
            check_bytes(family, stream[start:start + 32])


def family_variant(name, positions):
    table = variant_table(positions)
    changed = set(positions)
    sel9_candidates(name + "_sel9", table)
    orders = (
        ("full", list(range(1, 257))),
        ("armA", [r[0] for r in ROWS if r[1] == "A"]),
        ("armB", [r[0] for r in ROWS if r[1] == "B"]),
    )
    for order_name, order in orders:
        stream = bytes(table[pos][0] & 0xFF for pos in order)
        window_candidates(name + "_firstcp_" + order_name,
                          stream, order, changed)
    cps = []
    tags = []
    for pos in range(1, 257):
        for cp in table[pos]:
            cps.append(cp)
            tags.append(pos)
    window_candidates(name + "_allcp_full", low_bytes_cps(cps),
                      tags, changed)
    print("variant_done=%s total_cps=%d" % (name, len(cps)))


def main():
    global R_POINT, Q_POINT
    start = time.time()
    anchors()
    R_POINT = oracle.decompress(bytes([2]) + R_REAL.to_bytes(32, "big"))
    assert R_POINT[0] == R_REAL
    Q_POINT = oracle.decompress(oracle.TARGET_PUBKEY)
    assert oracle.compress(Q_POINT) == oracle.TARGET_PUBKEY
    for name, positions in VARIANTS:
        family_variant(name, positions)
    generated = 0
    unique = 0
    for family in sorted(STATS):
        gen, uniq, hits = STATS[family]
        generated += gen
        unique += uniq
        print("family=%s generated=%d unique=%d hits=%d"
              % (family, gen, uniq, hits))
    # Construction bound: per variant at most 8 sel9 checks, at
    # most (225 + 97 + 97) first-cp windows and at most one
    # all-cp window per start, each in 2 byte orders; the printed
    # total must sit far under the batch cap. The bound asserted
    # here is the cap itself, not a guessed exact count.
    assert generated <= 12000, generated
    assert unique <= generated
    assert MULS == 2 * unique
    print("summary generated=%d unique=%d muls=%d hits=%d "
          "elapsed=%.2fs" % (generated, unique, MULS, HITS,
                             time.time() - start))
    return 0


if __name__ == "__main__":
    sys.exit(main())
