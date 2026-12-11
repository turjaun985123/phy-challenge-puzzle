#!/usr/bin/env python3
"""Seat 094 (Batch 10): matrix transpose / anti-diagonal reads.

Hypothesis: the 256 emojis were laid out (or are meant to be read)
as a rectangle, and the scalar -- k most plausibly (seats 001+010:
author fixed image-encoded k plus tiny s, solved for d), d
secondarily -- is a 32-byte window or block assembly of a 2-D read
of that rectangle: a transpose (column) read, an anti-diagonal
read, a boustrophedon-column read, or a spiral-of-the-matrix read.
256 = 16x16 = 8x32 = 32x8, so all three shapes are tested.

Fills (how draw-order rows enter the rectangle, row-major):
  draw        0,1,2,...,255 (this is itself arm-interleaved:
              A,B,A,B,... because arms alternate in draw order)
  arm_block   all 128 arm-A rows, then all 128 arm-B rows
  arm_row     rows alternate arms: row 0 = first C arm-A rows,
              row 1 = first C arm-B rows, row 2 = next C arm-A, ...
              (arm-interleaved at row granularity; every shape has
              an even row count, so each arm fills exactly half)

Reads (each is a permutation of the 256 cells, every cell once):
  col_down / col_up          transpose reads, columns left-to-right
  antidiag_rasc / _rdesc     r+c ascending, r ascending/descending
  boustro_down / boustro_up  columns left-to-right, direction
                             alternating, starting down / up
  spiral_<corner>_<cw|ccw>   inward matrix spiral, 4 corners x 2
                             turn directions (8 reads)
Reverse reads are not generated separately: a reversed circular
window read big-endian equals the forward window read little-endian
(and vice versa), and both byte orders are always offered, so
col right-to-left, anti-diagonals descending, boustrophedon
right-to-left and outward spirals are covered by that symmetry.

Permutations: 3 shapes x 3 fills x 14 reads = 126.

Byte streams (one byte per emoji, indexed by draw position):
  low_first  first-codepoint low byte (seat 003 encoding, first cp)
  tone       first skin-tone modifier value 1..5, 0 if none
  class153   full-equivalence class id by first appearance
             (seat 005/018 normalization, 153 classes asserted)
  allcp_low  every codepoint low byte, expanded in read order
             (seat 003 encoding in full; variable-length stream)

Families:
  A_single_blocks  every permutation x {low_first, tone, class153}
                   x 8 disjoint 32-byte blocks x {big, little}
  B_allcp_blocks   every permutation x disjoint 32-byte blocks of
                   the expanded allcp_low stream x {big, little}
  C_core_windows   core reads {col_down, antidiag_rasc,
                   boustro_down, spiral_tl_cw} x 3 shapes x 3 fills
                   x {low_first, class153} x circular 32-byte
                   windows at offsets 0,4,...,252 x {big, little}

Distinct from seat 026 (strided) and seat 034 (walks): 026 gathered
at constant 1-D strides / Fibonacci / golden steps with wraparound
revisits; 034 walked with cycling sel9-derived variable steps,
revisiting cells, collect-then-step. Here every read is a true
permutation driven by 2-D rectangle geometry (column, anti-diagonal
and spiral adjacency, boundary resets), over arm-block and
arm-row fills 026/034 never used, and over tone/class153 streams
they never read. Honest overlap: the 32x8 col_down blocks coincide
with 026's stride-8 emoji gathers, and C windows at block offsets
coincide with A blocks; dedupe absorbs both, the rest is new.

Checks: one oracle.mul_jac per unique candidate serving both
roles -- k-hit iff point.x mod n == r (z-free), d-hit iff the
compressed point equals the target pubkey, confirmed by
oracle.is_hit. A hit prints HIT plus the coarse family only, never
the scalar and never permutation metadata that would reconstruct
it. Deterministic, pure stdlib, no network, exit 0 on a clean
negative. No local execution was performed (CI-only law);
generated counts are exact by construction, unique/hits printed
by CI. Results are conditional on seat 002's transcription.
"""
import csv
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "tools"))
import oracle  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(HERE, "..", "002-emoji-transcription",
                        "transcription.csv")
SEL = [11, 41, 43, 91, 137, 161, 171, 177, 217]  # sorted s bytes
HEADLINE_BODY = bytes.fromhex(
    "1dffd7ff0d400f0afcc3fdcefc0d400"
    "f0da10f3a390f77ff0d400f68fe0d080f")
SHAPES = [(16, 16), (8, 32), (32, 8)]
CORE_READS = ("col_down", "antidiag_rasc", "boustro_down",
              "spiral_tl_cw")

ZWJ = 0x200D
VS = (0xFE0E, 0xFE0F)
TONES = range(0x1F3FB, 0x1F400)
HAIR = (0x1F9B0, 0x1F9B1, 0x1F9B2, 0x1F9B3)
GENDER_SIGNS = (0x2640, 0x2642)
DIRECTION = 0x27A1
PERSON_MAP = {
    0x1F468: 0x1F9D1, 0x1F469: 0x1F9D1,
    0x1F474: 0x1F9D3, 0x1F475: 0x1F9D3,
    0x1F466: 0x1F9D2, 0x1F467: 0x1F9D2,
    0x1F934: 0x1FAC5, 0x1F478: 0x1FAC5,
    0x1F471: 0x1F9D1,
    0x1F9D4: 0x1F9D1,
    0x1F483: 0x1F57A,
    0x1F930: 0x1FAC4, 0x1FAC3: 0x1FAC4,
    0x1F385: 0x1F9D1, 0x1F936: 0x1F9D1,
    0x1F470: 0x1F9D1, 0x1F935: 0x1F9D1,
}


def load_rows():
    with open(CSV_PATH, newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    rows.sort(key=lambda row: int(row["index"]))
    assert len(rows) == 256, "expected 256 transcription rows"
    parsed = []
    for pos, row in enumerate(rows, start=1):
        assert int(row["index"]) == pos, "indices must be 1..256"
        arm = row["arm"].strip()
        assert arm == ("A" if pos % 2 == 1 else "B"), "arm parity"
        cps = [int(tok, 16) for tok in row["codepoints_hex"].split()]
        assert cps, "row without codepoints"
        parsed.append((pos, arm, cps))
    assert sum(1 for item in parsed if item[1] == "A") == 128
    assert sum(1 for item in parsed if item[1] == "B") == 128
    return parsed


def strip_tone(cps):
    return tuple(cp for cp in cps if cp not in TONES)


def strip_vs(cps):
    return tuple(cp for cp in cps if cp not in VS)


def strip_gender(cps):
    out = []
    for cp in cps:
        if cp in GENDER_SIGNS:
            if out and out[-1] == ZWJ:
                out.pop()
            continue
        out.append(PERSON_MAP.get(cp, cp))
    return tuple(out)


def strip_hair(cps):
    out = []
    for cp in cps:
        if cp in HAIR:
            if out and out[-1] == ZWJ:
                out.pop()
            continue
        out.append(cp)
    return tuple(out)


def strip_direction(cps):
    out = []
    for cp in cps:
        if cp == DIRECTION:
            if out and out[-1] == ZWJ:
                out.pop()
            continue
        out.append(cp)
    return tuple(out)


def full_equivalence(cps):
    return strip_direction(strip_hair(strip_gender(
        strip_vs(strip_tone(cps)))))


def build_streams(rows):
    """Per-draw-position byte streams plus expanded allcp bytes."""
    low_first = bytes(cps[0] & 0xFF for _pos, _arm, cps in rows)
    tone = bytearray()
    for _pos, _arm, cps in rows:
        value = 0
        for cp in cps:
            if cp in TONES:
                value = cp - 0x1F3FB + 1
                break
        tone.append(value)
    class_ids = {}
    class153 = bytearray()
    for _pos, _arm, cps in rows:
        key = full_equivalence(cps)
        if key not in class_ids:
            class_ids[key] = len(class_ids)
        class153.append(class_ids[key])
    allcp = [bytes(cp & 0xFF for cp in cps)
             for _pos, _arm, cps in rows]
    return low_first, bytes(tone), bytes(class153), allcp, len(class_ids)


def fills(rows_count, cols):
    """The three row-major fills as lists of draw indices 0..255."""
    draw = list(range(256))
    arm_a = list(range(0, 256, 2))
    arm_b = list(range(1, 256, 2))
    arm_block = arm_a + arm_b
    arm_row = []
    next_a = 0
    next_b = 0
    for row in range(rows_count):
        if row % 2 == 0:
            arm_row.extend(arm_a[next_a:next_a + cols])
            next_a += cols
        else:
            arm_row.extend(arm_b[next_b:next_b + cols])
            next_b += cols
    assert next_a == 128 and next_b == 128
    result = [("draw", draw), ("arm_block", arm_block),
              ("arm_row", arm_row)]
    for _name, fill in result:
        assert sorted(fill) == draw
    return result


def spiral_cells(rows_count, cols, corner, clockwise):
    """Inward spiral cell order from a corner, cw or ccw."""
    starts = {"tl": (0, 0), "tr": (0, cols - 1),
              "br": (rows_count - 1, cols - 1), "bl": (rows_count - 1, 0)}
    if clockwise:
        headings = {"tl": (0, 1), "tr": (1, 0),
                    "br": (0, -1), "bl": (-1, 0)}
    else:
        headings = {"tl": (1, 0), "bl": (0, 1),
                    "br": (-1, 0), "tr": (0, -1)}
    r, c = starts[corner]
    dr, dc = headings[corner]
    visited = set()
    cells = []
    for _step in range(256):
        cells.append((r, c))
        visited.add((r, c))
        nr, nc = r + dr, c + dc
        if (nr < 0 or nr >= rows_count or nc < 0 or nc >= cols
                or (nr, nc) in visited):
            if clockwise:
                dr, dc = dc, -dr
            else:
                dr, dc = -dc, dr
            nr, nc = r + dr, c + dc
        r, c = nr, nc
    assert len(set(cells)) == 256, "spiral must visit every cell once"
    return cells


def read_cells(rows_count, cols):
    """Named read orders as (r, c) cell lists, each a permutation."""
    reads = []
    reads.append(("col_down",
                  [(r, c) for c in range(cols)
                   for r in range(rows_count)]))
    reads.append(("col_up",
                  [(r, c) for c in range(cols)
                   for r in range(rows_count - 1, -1, -1)]))
    for name, r_desc in (("antidiag_rasc", False),
                         ("antidiag_rdesc", True)):
        cells = []
        for total in range(rows_count + cols - 1):
            diag = [(r, total - r) for r in range(rows_count)
                    if 0 <= total - r < cols]
            if r_desc:
                diag.reverse()
            cells.extend(diag)
        reads.append((name, cells))
    for name, down_first in (("boustro_down", True),
                             ("boustro_up", False)):
        cells = []
        for c in range(cols):
            down = (c % 2 == 0) == down_first
            if down:
                cells.extend((r, c) for r in range(rows_count))
            else:
                cells.extend((r, c)
                             for r in range(rows_count - 1, -1, -1))
        reads.append((name, cells))
    for corner in ("tl", "tr", "br", "bl"):
        for clockwise in (True, False):
            name = "spiral_" + corner + ("_cw" if clockwise else "_ccw")
            reads.append((name, spiral_cells(rows_count, cols,
                                             corner, clockwise)))
    for _name, cells in reads:
        assert len(cells) == 256 and len(set(cells)) == 256
    return reads


def main():
    started = time.monotonic()
    rows = load_rows()
    header, r_value, s_value = oracle.decode_signature()
    s_bytes = list(s_value.to_bytes(9, "big"))
    assert header == 39
    assert sorted(s_bytes) == SEL
    assert all(byte % 2 == 1 for byte in s_bytes)
    by_pos = dict((row[0], row) for row in rows)
    body = bytes(cp & 0xFF for pos in SEL for cp in by_pos[pos][2])
    assert body == HEADLINE_BODY, "sel9 body must reproduce seat 003"
    assert oracle.mul_jac(1) == oracle.G
    assert not oracle.is_hit(1)
    print("anchor_ok=True rows=256 armA=128 armB=128 sel9_body_match=True")

    low_first, tone, class153, allcp, class_count = build_streams(rows)
    assert class_count == 153, "full-equivalence classes (seat 005/018)"
    tone_hist = [tone.count(value) for value in range(6)]
    allcp_len = sum(len(chunk) for chunk in allcp)
    print("streams low_first_distinct=" + str(len(set(low_first)))
          + " tone_hist=" + str(tone_hist)
          + " class153_distinct=" + str(class_count)
          + " allcp_total_len=" + str(allcp_len))
    single_streams = [low_first, tone, class153]
    for stream in single_streams:
        assert len(stream) == 256

    # All 126 permutations: (shape, fill name, read name, perm).
    permutations = []
    for rows_count, cols in SHAPES:
        for fill_name, fill in fills(rows_count, cols):
            matrix = [fill[r * cols:(r + 1) * cols]
                      for r in range(rows_count)]
            for read_name, cells in read_cells(rows_count, cols):
                perm = [matrix[r][c] for r, c in cells]
                assert sorted(perm) == list(range(256))
                permutations.append((rows_count, cols, fill_name,
                                     read_name, perm))
    assert len(permutations) == 126
    core = [item for item in permutations if item[3] in CORE_READS]
    assert len(core) == 36
    print("permutations=" + str(len(permutations))
          + " core_permutations=" + str(len(core)))

    # Expected generated counts, derived from the construction
    # parameters above (never guessed literals).
    allcp_blocks = allcp_len // 32
    expected = {
        "A_single_blocks": len(permutations) * len(single_streams) * 8 * 2,
        "B_allcp_blocks": len(permutations) * allcp_blocks * 2,
        "C_core_windows": len(core) * 2 * len(range(0, 256, 4)) * 2,
    }

    candidates = {}  # scalar -> first generating family (for HIT line)
    family_generated = {}
    family_new = {}
    skipped_zero = 0

    def offer(data, family):
        nonlocal skipped_zero
        assert len(data) == 32
        for order in ("big", "little"):
            family_generated[family] = family_generated.get(family, 0) + 1
            scalar = int.from_bytes(data, order) % oracle.N
            if scalar == 0:
                skipped_zero += 1
            elif scalar not in candidates:
                candidates[scalar] = family
                family_new[family] = family_new.get(family, 0) + 1

    # A: disjoint blocks of every single-byte stream, every perm.
    for _rc, _cols, _fill, _read, perm in permutations:
        for stream in single_streams:
            read_stream = bytes(stream[i] for i in perm)
            for block in range(8):
                offer(read_stream[block * 32:(block + 1) * 32],
                      "A_single_blocks")

    # B: disjoint blocks of the expanded all-codepoint stream.
    for _rc, _cols, _fill, _read, perm in permutations:
        expanded = b"".join(allcp[i] for i in perm)
        assert len(expanded) == allcp_len
        for block in range(allcp_blocks):
            offer(expanded[block * 32:(block + 1) * 32],
                  "B_allcp_blocks")

    # C: circular windows, core reads, low_first + class153.
    for _rc, _cols, _fill, _read, perm in core:
        for stream in (low_first, class153):
            read_stream = bytes(stream[i] for i in perm)
            doubled = read_stream + read_stream
            for offset in range(0, 256, 4):
                offer(doubled[offset:offset + 32], "C_core_windows")

    total_generated = 0
    for family in sorted(expected):
        got = family_generated.get(family, 0)
        assert got == expected[family], "count mismatch in " + family
        total_generated += got
        print("family " + family + " generated=" + str(got)
              + " new_unique=" + str(family_new.get(family, 0)))
    unique = len(candidates)
    print("generated=" + str(total_generated)
          + " unique=" + str(unique)
          + " skipped_zero=" + str(skipped_zero)
          + " oracle_muls=" + str(unique))

    hits_k = 0
    hits_d = 0
    for scalar, family in candidates.items():
        point = oracle.mul_jac(scalar)
        if point is not None and point[0] % oracle.N == r_value:
            hits_k += 1
            print("HIT family=" + family + " as_k=True")
        if (point is not None
                and oracle.compress(point) == oracle.TARGET_PUBKEY
                and oracle.is_hit(scalar)):
            hits_d += 1
            print("HIT family=" + family + " as_d=True")
    hits = hits_k + hits_d
    elapsed = time.monotonic() - started
    print("attempts=" + str(unique) + " hits_k=" + str(hits_k)
          + " hits_d=" + str(hits_d) + " hits=" + str(hits))
    print("elapsed_s=" + format(elapsed, ".1f"))
    if hits == 0:
        print("verdict=clean_negative: no tested matrix transpose / "
              "anti-diagonal / boustrophedon / spiral read is k or d")
    else:
        print("verdict=HIT reported privately to owner; value withheld")
    return 0


if __name__ == "__main__":
    sys.exit(main())
