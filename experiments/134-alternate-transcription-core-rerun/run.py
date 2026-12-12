#!/usr/bin/env python3
"""Seat 134 alternate-transcription core rerun (Batch 14).

Seat 130 ranked this seat: bounded core families (sel9/H,
arm-A assembly forms) on the seat-114 author-repo CSV rows
exactly as published, FE0F row 171 included. Seat 114 fetched
SecretAdmirere's Final_Emoji_Identified.csv (same author as the
seat-002 source, not an independent transcription) at commit
21f3014a79e79b84914227913c7b0da065aff97c, sha256
d4b119061519b51f81c651b4b1fc20c6ba6762b92e45640e9da7c91a673f40c9,
and diffed it against our seat-002 CSV: 246/256 rows identical,
10 diff rows. The author CSV itself is not in this repo (seat
114 recorded an execution-risk restriction on copying it), so
this seat embeds exactly those 10 verified diff rows and builds
ONE table: seat-002 rows with all 10 author diffs applied,
including row 171 as published -- bare 2639, no FE0F. That is
the as-published alternate whole. Name-only rows 30/129 carry
no codepoint change and cannot move any stream here.

Difference from seats 114/123, stated plainly: those seats ran
variant tables (114: 4 combined; 123: 17 single/combined) with
changed-row or novelty filters, so their negatives lean on
baseline forms already dead. This seat runs no variants and no
novelty filter: the bounded core families below are generated
whole on the single author table, so the certificate stands on
this table alone. Most generated forms therefore overlap forms
114/123 covered logically; the value is the standalone
as-published whole, not new form space. No wider grid: not the
full seat-023 arm-A grid, not seat-123 class/strided streams,
not arm B, not full-table windows.

Families (generated counts exact by construction):
  sel9_assembly: 4 row orders (ascending, s-byte order, and
    both reversed) x body/reversed x zero-pad right/left of
    the 31-byte author sel9 low-byte body = 16.
  arma_block32: 5 per-row arm-A streams (first, last, second
    codepoint low bytes; first tone index; codepoint count),
    each 128 bytes, non-overlapping 32-byte blocks forward and
    reversed = 40 assemblies, big/little = 80.
  arma_allcp_chunk32: arm-A all-codepoint low-byte stream in
    non-overlapping 32-byte chunks, forward and reversed;
    assemblies = 2 * floor(len/32), generated = 4*floor(len/32).
  arma_window32: every contiguous 32-byte window of the arm-A
    first-codepoint stream (97) and all-codepoint stream
    (len-31), big/little.
  arma_fold32: 6 arm-A streams (the 5 per-row plus allcp)
    wrap-folded to 32 bytes, xor and add, forward and
    reversed = 24 assemblies, big/little = 48.
  arma_stride32: first and allcp streams, strides 2/3/5, every
    start offset, 32 wrapping picks = 20 assemblies,
    big/little = 40.
  arma_sel9_anchored: first and last streams, 9 sel9 arm-A
    anchors, block start/centred/end placement wrapping =
    54 assemblies, big/little = 108.
Total generated = 486 + 4*floor(L/32) + 2*(L-31), where L is
the arm-A allcp stream length, printed and asserted in code.

H verdict by construction: row 171 is the only sel9 diff, and
as published it drops the FE0F low byte, so the author sel9
body is 31 bytes and is not H; re-inserting FE0F at row 171
alone restores the proven 32-byte H body exactly. Both facts
are asserted, so this seat prices the FE0F convention on the
author table itself: H rests on seat-002 standardisation at
row 171, not on the author's published row.

Each unique candidate is checked as k (x mod n == r), as d
(compressed point == target) and as c (c*R == Q), exactly 2
multiplications per unique, asserted. A hit prints HIT +
family + role only, never the scalar, never a WIF.
Deterministic, pure stdlib, exit 0 on a clean negative. No
local execution was performed (CI-only law).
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
TONES = (0x1F3FB, 0x1F3FC, 0x1F3FD, 0x1F3FE, 0x1F3FF)

# The 10 verified diff rows from seat 114, copied exactly:
# (position, side, class, our codepoints, author codepoints,
#  our glyph, author glyph). Our side is asserted against the
# seat-002 CSV below; the author side is seat 114's cited
# transcription of the commit named in the docstring.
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
DIFF_BY_POS = dict((d[0], d) for d in DIFFS)


def load_rows():
    path = os.path.join(ROOT, "experiments",
                        "002-emoji-transcription",
                        "transcription.csv")
    rows = []
    f = open(path, "r")
    for row in csv.DictReader(f):
        cps = [int(tok, 16) for tok in row["codepoints_hex"].split()]
        rows.append((int(row["index"]), row["arm"].strip(),
                     row["glyph"].strip(), cps))
    f.close()
    assert len(rows) == 256
    assert [r[0] for r in rows] == list(range(1, 257))
    return rows


ROWS = load_rows()
BY_POS = dict((r[0], r) for r in ROWS)
BASE_TABLE = dict((r[0], list(r[3])) for r in ROWS)
# The single author table: every diff applied, nothing else.
AUTHOR_TABLE = dict((r[0], list(r[3])) for r in ROWS)
for _pos in DIFF_BY_POS:
    AUTHOR_TABLE[_pos] = list(DIFF_BY_POS[_pos][4])
ARM_A = [r[0] for r in ROWS if r[1] == "A"]
ARM_B = [r[0] for r in ROWS if r[1] == "B"]


def low_bytes_cps(cps):
    return bytes(cp & 0xFF for cp in cps)


def sel9_body(table):
    out = []
    for pos in SEL:
        out.extend(table[pos])
    return low_bytes_cps(out)


def per_row_streams(table):
    first = []
    last = []
    second = []
    tone = []
    count = []
    for pos in ARM_A:
        cps = table[pos]
        first.append(cps[0] & 0xFF)
        last.append(cps[-1] & 0xFF)
        second.append(cps[1] & 0xFF if len(cps) > 1 else 0)
        tones = [cp - 0x1F3FA for cp in cps if cp in TONES]
        tone.append(tones[0] if tones else 0)
        count.append(len(cps))
    streams = [("first", bytes(first)), ("last", bytes(last)),
               ("second", bytes(second)), ("tone", bytes(tone)),
               ("cp_count", bytes(count))]
    for name, stream in streams:
        assert len(stream) == 128, name
    return streams


def allcp_stream(table):
    cps = []
    for pos in ARM_A:
        cps.extend(table[pos])
    return low_bytes_cps(cps)


AUTHOR_STREAMS = per_row_streams(AUTHOR_TABLE)
AUTHOR_ALLCP = allcp_stream(AUTHOR_TABLE)
BASE_ALLCP = allcp_stream(BASE_TABLE)


def anchors():
    assert HEADER == 39
    assert bytes(S_BYTES).hex() == "5b890b292ba1abd9b1"
    assert all(b % 2 == 1 for b in S_BYTES), "s bytes all odd"
    assert len(set(S_BYTES)) == 9
    assert SEL == [11, 41, 43, 91, 137, 161, 171, 177, 217]
    assert len(ARM_A) == 128 and len(ARM_B) == 128
    assert all(BY_POS[p][1] == "A" for p in SEL), "sel9 all arm A"
    assert sel9_body(BASE_TABLE) == H_BODY
    h_point = oracle.decompress(bytes([3]) + H_BODY)
    assert oracle.compress(h_point) == bytes([3]) + H_BODY
    assert oracle.compress(oracle.mul_jac(1)) == bytes.fromhex(
        "0279be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798")
    # Diff fidelity: our side byte-exact against the seat-002
    # CSV, so a slip in this file fails CI instead of testing a
    # wrong table. The author side is seat 114's transcription.
    assert len(DIFFS) == 10
    assert [d[0] for d in DIFFS] == sorted(d[0] for d in DIFFS)
    classes = {}
    for pos, side, cls, ours, theirs, g_ours, g_theirs in DIFFS:
        row = BY_POS[pos]
        assert row[1] == side, pos
        assert tuple(row[3]) == ours, pos
        assert row[2] == g_ours, pos
        assert ours != theirs, pos
        assert ours[0] == theirs[0], pos
        classes[cls] = classes.get(cls, 0) + 1
    assert classes == {"tone+pair": 1, "fe0f": 4, "pair": 2,
                       "tone": 3}
    assert [d[0] for d in DIFFS if d[0] in SEL] == [171]
    assert [d[0] for d in DIFFS if d[1] == "A"] == [9, 171, 187,
                                                    243, 251, 255]
    # The author table differs from base at exactly the 10 diff
    # rows and nowhere else: 246 identical rows by construction.
    differing = [p for p in range(1, 257)
                 if AUTHOR_TABLE[p] != BASE_TABLE[p]]
    assert differing == [d[0] for d in DIFFS]
    assert 256 - len(differing) == 246
    # Row 171 exactly as published: bare 2639, no FE0F anywhere
    # in the row. The author sel9 body is therefore 31 bytes,
    # is not H, and re-inserting FE0F at row 171 alone restores
    # H byte-for-byte -- H rests on that one convention.
    assert AUTHOR_TABLE[171] == [0x2639]
    assert 0xFE0F not in AUTHOR_TABLE[171]
    body = sel9_body(AUTHOR_TABLE)
    assert len(body) == 31 and body != H_BODY
    restored = dict(AUTHOR_TABLE)
    restored[171] = [0x2639, 0xFE0F]
    assert sel9_body(restored) == H_BODY
    prefix = 0
    while (prefix < len(body) and prefix < len(H_BODY)
           and body[prefix] == H_BODY[prefix]):
        prefix += 1
    # Every diff keeps its first codepoint, so the arm-A first
    # stream is invariant; the allcp stream is not (arm-A diffs
    # drop 2+1+1+1 = 5 codepoints: rows 9, 171, 243, 251).
    base_streams = per_row_streams(BASE_TABLE)
    assert AUTHOR_STREAMS[0][1] == base_streams[0][1]
    assert len(AUTHOR_ALLCP) == len(BASE_ALLCP) - 5
    assert AUTHOR_ALLCP != BASE_ALLCP
    # Stream controls on known diff rows (arm-A index of a
    # position p is (p-1)//2): row 187 tone 5 -> 4, row 251
    # tone 2 -> 0 and second byte tone -> 0, row 9 cp_count
    # 9 -> 7.
    tone_idx = 3
    second_idx = 2
    count_idx = 4
    assert base_streams[tone_idx][1][(187 - 1) // 2] == 5
    assert AUTHOR_STREAMS[tone_idx][1][(187 - 1) // 2] == 4
    assert base_streams[tone_idx][1][(251 - 1) // 2] == 2
    assert AUTHOR_STREAMS[tone_idx][1][(251 - 1) // 2] == 0
    assert AUTHOR_STREAMS[second_idx][1][(251 - 1) // 2] == 0
    assert base_streams[count_idx][1][(9 - 1) // 2] == 9
    assert AUTHOR_STREAMS[count_idx][1][(9 - 1) // 2] == 7
    print("anchor_ok=True diff_rows=10 identical_rows=246 "
          "sel9_len=31 sel9_is_h=False h_prefix_match=%d "
          "arma_allcp_len=%d base_arma_allcp_len=%d sel=%s"
          % (prefix, len(AUTHOR_ALLCP), len(BASE_ALLCP),
             ",".join(str(p) for p in SEL)))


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
    assert len(data) == 32, family
    check(family, int.from_bytes(data, "big"))
    check(family, int.from_bytes(data, "little"))


def sel9_family():
    orders = (SEL, S_BYTES, SEL[::-1], S_BYTES[::-1])
    for order in orders:
        cps = []
        for pos in order:
            cps.extend(AUTHOR_TABLE[pos])
        body = low_bytes_cps(cps)
        assert len(body) == 31
        for data in (body, body[::-1]):
            check("sel9_assembly",
                  int.from_bytes(data + bytes(1), "big"))
            check("sel9_assembly",
                  int.from_bytes(bytes(1) + data, "big"))


def block_family():
    for name, stream in AUTHOR_STREAMS:
        for directed in (stream, stream[::-1]):
            for i in range(0, 128, 32):
                check_bytes("arma_block32", directed[i:i + 32])


def chunk_family():
    length = len(AUTHOR_ALLCP)
    for directed in (AUTHOR_ALLCP, AUTHOR_ALLCP[::-1]):
        for i in range(0, length - 31, 32):
            check_bytes("arma_allcp_chunk32", directed[i:i + 32])


def window_family():
    first = AUTHOR_STREAMS[0][1]
    for i in range(len(first) - 31):
        check_bytes("arma_window32", first[i:i + 32])
    for i in range(len(AUTHOR_ALLCP) - 31):
        check_bytes("arma_window32", AUTHOR_ALLCP[i:i + 32])


def fold32(stream, op):
    out = [0] * 32
    for i in range(len(stream)):
        if op == "xor":
            out[i % 32] ^= stream[i]
        else:
            out[i % 32] = (out[i % 32] + stream[i]) % 256
    return bytes(out)


def fold_family():
    streams = [s for name, s in AUTHOR_STREAMS]
    streams.append(AUTHOR_ALLCP)
    assert len(streams) == 6
    for stream in streams:
        for directed in (stream, stream[::-1]):
            for op in ("xor", "add"):
                check_bytes("arma_fold32", fold32(directed, op))


def stride_family():
    streams = (AUTHOR_STREAMS[0][1], AUTHOR_ALLCP)
    for stream in streams:
        length = len(stream)
        for stride in (2, 3, 5):
            for start in range(stride):
                picks = bytes(stream[(start + stride * j) % length]
                              for j in range(32))
                check_bytes("arma_stride32", picks)


def anchored_family():
    streams = (AUTHOR_STREAMS[0][1], AUTHOR_STREAMS[1][1])
    anchors_idx = [(p - 1) // 2 for p in SEL]
    assert len(anchors_idx) == 9
    assert all(0 <= a < 128 for a in anchors_idx)
    for stream in streams:
        for anchor in anchors_idx:
            for offset in (0, -16, -31):
                start = anchor + offset
                picks = bytes(stream[(start + j) % 128]
                              for j in range(32))
                check_bytes("arma_sel9_anchored", picks)


def main():
    global R_POINT, Q_POINT
    start = time.time()
    anchors()
    R_POINT = oracle.decompress(bytes([2]) + R_REAL.to_bytes(32, "big"))
    assert R_POINT[0] == R_REAL
    Q_POINT = oracle.decompress(oracle.TARGET_PUBKEY)
    assert oracle.compress(Q_POINT) == oracle.TARGET_PUBKEY
    sel9_family()
    block_family()
    chunk_family()
    window_family()
    fold_family()
    stride_family()
    anchored_family()
    # Exact generated counts by construction.
    length = len(AUTHOR_ALLCP)
    expected = {
        "sel9_assembly": 16,
        "arma_block32": 80,
        "arma_allcp_chunk32": 4 * (length // 32),
        "arma_window32": 2 * 97 + 2 * (length - 31),
        "arma_fold32": 48,
        "arma_stride32": 40,
        "arma_sel9_anchored": 108,
    }
    generated = 0
    unique = 0
    for family in sorted(expected):
        gen, uniq, hits = STATS[family]
        assert gen == expected[family], (family, gen,
                                         expected[family])
        generated += gen
        unique += uniq
        print("family=%s generated=%d unique=%d hits=%d"
              % (family, gen, uniq, hits))
    assert generated == 486 + 4 * (length // 32) + 2 * (length - 31)
    assert unique <= generated
    assert MULS == 2 * unique
    print("summary generated=%d unique=%d muls=%d hits=%d "
          "elapsed=%.2fs" % (generated, unique, MULS, HITS,
                             time.time() - start))
    return 0


if __name__ == "__main__":
    sys.exit(main())
