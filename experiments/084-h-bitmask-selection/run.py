#!/usr/bin/env python3
"""Seat 084: H-bitmask subset selection (Batch 09).

H = 031dffd7...0d080f is proven (seat 003): the 9 significant s
bytes as sorted 1-based positions (11, 41, 43, 91, 137, 161, 171,
177, 217, all arm A) select rows whose codepoint low bytes form
the 32-byte H body byte-for-byte, on-curve under prefix 03.
Seats 070/079 read H bytes as position selectors, with repetition
and order, and closed negative. Seat 052 read structural syntax
bits of each row as a byte stream. This seat runs a different
operation: a 256-bit integer used as a set mask over the 256
draw-order rows, selecting a subset without repetition.

Primary mask sources, each a 32-byte big-endian integer:
  h_body  the H body itself;
  h_y     the y-coordinate of decompress(03 || h_body), 32 bytes.
Control / comparison mask sources, labelled as controls in every
family name and given identical reads, never cited as hypothesis:
  control_r          signature r, 32 bytes;
  control_s          signature s, full 32 bytes (23 leading zero
                     bytes are part of the mask, not trimmed);
  control_hash160    hash160 zero-extended on the left to 32
                     bytes, i.e. the integer alignment shared by
                     every other source. Right-padding and
                     160-row truncation are residual, not run.

Bit orders, for pool row i (0-based) of a pool of 8*len(source):
  msb  row i takes bit (pool_len-1-i) of the integer, i.e.
       (source[i//8] >> (7 - i%8)) & 1;
  lsb  row i takes bit i of the integer, i.e.
       (source[len(source)-1 - i//8] >> (i%8)) & 1.
Per-byte LSB-first with byte order kept is a third reading and is
residual, not run. Each mask is read as mask and as complement
relative to its pool. Selected rows keep draw order within the
pool; reversed selected order is residual.

Arm-restricted forms: the canonical 128-bit halves of h_body
only. The high half (first 16 bytes) masks the 128 arm-A rows,
the low half (last 16 bytes) masks the 128 arm-B rows, each in
both bit orders and both polarities. Swapped halves, h_y and
control halves, and restricting the full 256-bit mask to one
arm's positions are residual, not run.

Reads per selection, over the selected rows in pool order:
first-codepoint, last-codepoint and codepoint-sum low-byte
streams (one byte per selected row) and the all-codepoint
low-byte concatenation. Bounded 32-byte windows, big- and
little-endian: every offset for the three single-byte streams;
for the all-byte stream only row-aligned offsets (a window
starting at a selected row's first low byte), which bounds that
stream's windows by the selected-row count. Byte-offset windows
inside a row are residual. Exact forms per stream, big- and
little-endian: the whole stream as one integer (reduced mod n
by the checker), plus first-32 and last-32 when the stream has
at least 32 bytes. Every unique candidate is checked once with
mul_jac as k (x mod n == r, z-free) and as d (compressed point
equals the target pubkey); duplicates and the zero scalar are
counted, never rechecked.

Popcount census first: every selection is built and its source,
pool, bit order, polarity, popcount, selected count and stream
lengths are printed before any candidate is checked. Popcounts
are printed by CI, never guessed here; only relations are
asserted (mask plus complement selected counts sum to the pool,
msb and lsb popcounts of one source agree, 0 < popcount < pool
for every full-pool source).

Generated bound by construction, per mask/complement pair:
single-byte windows (w(p)+w(256-p)) <= 225 per stream, where
w(L) = max(L-31, 0), so 3 streams x 225 x 2 endian = 1,350;
row-aligned all-byte windows <= 256 starts x 2 = 512; exact
forms <= 2 selections x 4 streams x 6 = 48; pair <= 1,910.
Primary full: 2 sources x 2 orders = 4 pairs <= 7,640.
Control full: 3 sources x 2 orders = 6 pairs <= 11,460.
Arm halves: pair bound 3 x 97 x 2 + 128 x 2 + 48 = 886, over
2 half/arm combos x 2 orders = 4 pairs <= 3,544. Total
generated <= 22,644, asserted in code; unique scalars and
oracle muls cannot exceed generated. A hit prints HIT plus
family only, never the scalar, never a WIF. Deterministic,
pure stdlib, exit 0 on a clean negative. No local execution
was performed (CI-only law).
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


def mask_sources():
    """Primary then control 32-byte mask sources, in fixed order.

    Returns a list of (family, label, source_bytes). Control
    families carry the control_ prefix everywhere they appear.
    """
    h_point = oracle.decompress(bytes([3]) + H_BODY)
    assert oracle.compress(h_point) == bytes([3]) + H_BODY
    assert h_point[0] == int.from_bytes(H_BODY, "big")
    assert h_point[1] % 2 == 1, "prefix 03 means odd y"
    h_y = h_point[1].to_bytes(32, "big")
    hash160 = bytes.fromhex(oracle.PUZZLE["hash160"])
    assert len(hash160) == 20
    sources = [
        ("h_bitmask_full", "h_body", H_BODY),
        ("h_y_bitmask_full", "h_y", h_y),
        ("control_r_bitmask_full", "control_r",
         R_REAL.to_bytes(32, "big")),
        ("control_s_bitmask_full", "control_s",
         S_REAL.to_bytes(32, "big")),
        ("control_hash160_bitmask_full", "control_hash160_leftpad",
         bytes(12) + hash160),
    ]
    for family, label, source in sources:
        assert len(source) == 32, label
    return sources


def anchors(sources):
    analysis = read_text("ANALYSIS.md")
    assert HEADER == 39
    assert all(b % 2 == 1 for b in S_BYTES), "s bytes all odd"
    assert len(set(S_BYTES)) == 9
    assert SEL == [11, 41, 43, 91, 137, 161, 171, 177, 217]
    assert low_bytes([BY_POS[p] for p in SEL]) == H_BODY
    assert on_curve_body(H_BODY), "H on curve"
    assert 0 not in H_BODY, "H has no zero byte"
    assert oracle.PUZZLE["community_point_claim"] == \
        "03" + H_BODY.hex()
    assert oracle.PUZZLE["signature_r"] == "%064x" % R_REAL
    assert S_REAL.to_bytes(32, "big")[:23] == bytes(23)
    assert oracle.compress(oracle.mul_jac(1)) == bytes.fromhex(
        "0279be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798")
    assert len(ARM_A) == 128 and len(ARM_B) == 128
    assert all(r[0] % 2 == 1 for r in ARM_A), "arm A rows are odd"
    assert all(r[0] % 2 == 0 for r in ARM_B), "arm B rows are even"
    assert all(BY_POS[p][1] == "A" for p in SEL), "sel9 all arm A"
    # Dead neighbours this seat does not repeat: structural
    # syntax-bit streams (052), H bytes as position selectors at
    # depth 1-2 (070) and depth 3 / arm forms (079), r/hash160
    # bytes as position selectors (054).
    for needle in ("structural bitmask (052: 5,878/4,572)",
                   "H-selector iteration (070: 4,440/1,218)",
                   "arm depths (079: 20,400/9,928)",
                   "r/hash160/pubx selectors+pads (054: 5,538 raw/1,888 unique)"):
        assert needle in analysis, needle
    for family, label, source in sources:
        popcount = sum(bin(b).count("1") for b in source)
        assert 0 < popcount < 256, label


def mask_bits(source, order, pool_len):
    assert pool_len == 8 * len(source)
    bits = []
    for i in range(pool_len):
        if order == "msb":
            bit = (source[i // 8] >> (7 - (i % 8))) & 1
        else:
            assert order == "lsb"
            bit = (source[len(source) - 1 - (i // 8)] >> (i % 8)) & 1
        bits.append(bit)
    return bits


def streams_for(selected):
    """(name, data, row_offsets) per stream; offsets only for all."""
    first = bytes(r[2][0] & 0xFF for r in selected)
    last = bytes(r[2][-1] & 0xFF for r in selected)
    summed = bytes(sum(r[2]) & 0xFF for r in selected)
    joined = low_bytes(selected)
    offsets = []
    pos = 0
    for r in selected:
        offsets.append(pos)
        pos += len(r[2])
    assert pos == len(joined)
    assert len(first) == len(last) == len(summed) == len(selected)
    return [("first", first, None), ("last", last, None),
            ("sum", summed, None), ("all", joined, offsets)]


def expected_for(streams):
    total = 0
    for name, data, offsets in streams:
        if offsets is None:
            windows = max(len(data) - 31, 0)
        else:
            windows = sum(1 for o in offsets if o + 32 <= len(data))
        total += windows * 2 + 2 + (4 if len(data) >= 32 else 0)
    return total


def build_selections(sources):
    """Every selection, built before any candidate is checked.

    Each entry: (family, label, pool_name, order, polarity,
    popcount, selected_rows, streams, expected_generated).
    """
    selections = []
    jobs = []
    for family, label, source in sources:
        jobs.append((family, label, "full", ROWS, source))
    jobs.append(("h_bitmask_arm_halves", "h_body_high_to_armA",
                 "armA", ARM_A, H_BODY[:16]))
    jobs.append(("h_bitmask_arm_halves", "h_body_low_to_armB",
                 "armB", ARM_B, H_BODY[16:]))
    for family, label, pool_name, pool, source in jobs:
        for order in ("msb", "lsb"):
            bits = mask_bits(source, order, len(pool))
            popcount = sum(bits)
            for polarity in ("mask", "complement"):
                want = 1 if polarity == "mask" else 0
                selected = [row for row, bit in zip(pool, bits)
                            if bit == want]
                if polarity == "mask":
                    assert len(selected) == popcount, label
                else:
                    assert len(selected) == len(pool) - popcount, label
                streams = streams_for(selected)
                selections.append(
                    (family, label, pool_name, order, polarity,
                     popcount, selected, streams,
                     expected_for(streams)))
    # 5 full sources x 2 orders x 2 polarities = 20, plus
    # 2 arm half/arm combos x 2 orders x 2 polarities = 8.
    assert len(selections) == 28
    return selections


def census(selections):
    """Popcount census, printed before any candidate is checked."""
    pair_counts = {}
    popcounts = {}
    for entry in selections:
        (family, label, pool_name, order, polarity, popcount,
         selected, streams, expected) = entry
        pool_len = 256 if pool_name == "full" else 128
        key = (family, label, pool_name, order)
        pair_counts.setdefault(key, []).append(len(selected))
        pop_key = (label, pool_name)
        if pop_key in popcounts:
            assert popcounts[pop_key] == popcount, label
        else:
            popcounts[pop_key] = popcount
        print("census family=%s source=%s pool=%s pool_len=%d "
              "bit_order=%s polarity=%s popcount=%d selected=%d "
              "first_len=%d all_len=%d expected_generated=%d"
              % (family, label, pool_name, pool_len, order,
                 polarity, popcount, len(selected),
                 len(streams[0][1]), len(streams[3][1]), expected))
    for key, counts in pair_counts.items():
        pool_len = 256 if key[2] == "full" else 128
        assert len(counts) == 2, key
        assert counts[0] + counts[1] == pool_len, key
    print("census selections=%d popcounts_printed_first=True"
          % len(selections))


STATS = {}
SEEN = set()
HITS = 0
MULS = 0


def check(family, value):
    global HITS, MULS
    gen, uniq, dup, hits = STATS.get(family, (0, 0, 0, 0))
    gen += 1
    value %= N
    if value == 0 or value in SEEN:
        dup += 1
        STATS[family] = (gen, uniq, dup, hits)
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
    STATS[family] = (gen, uniq, dup, hits)


def check_selection(entry):
    (family, label, pool_name, order, polarity, popcount,
     selected, streams, expected) = entry
    for name, data, offsets in streams:
        if offsets is None:
            starts = range(max(len(data) - 31, 0))
        else:
            starts = [o for o in offsets if o + 32 <= len(data)]
        for start in starts:
            window = data[start:start + 32]
            assert len(window) == 32
            check(family, int.from_bytes(window, "big"))
            check(family, int.from_bytes(window, "little"))
        # Exact forms: whole stream, plus first-32 / last-32.
        check(family, int.from_bytes(data, "big"))
        check(family, int.from_bytes(data, "little"))
        if len(data) >= 32:
            check(family, int.from_bytes(data[:32], "big"))
            check(family, int.from_bytes(data[:32], "little"))
            check(family, int.from_bytes(data[-32:], "big"))
            check(family, int.from_bytes(data[-32:], "little"))


def main():
    started = time.time()
    sources = mask_sources()
    anchors(sources)
    selections = build_selections(sources)
    census(selections)
    print("anchor_ok=True sel=%s h_zero_bytes=0 arms=128/128 "
          "structural_052_dead=True h_selector_070_079_dead=True "
          "control_selectors_054_dead=True"
          % ",".join(str(p) for p in SEL))

    expected = {}
    for entry in selections:
        expected[entry[0]] = expected.get(entry[0], 0) + entry[8]
    for entry in selections:
        check_selection(entry)

    total_gen = 0
    total_uniq = 0
    for family in sorted(STATS):
        gen, uniq, dup, hits = STATS[family]
        assert gen == expected[family], family
        total_gen += gen
        total_uniq += uniq
        print("family=%s generated=%d unique=%d duplicate_or_zero=%d "
              "hits=%d" % (family, gen, uniq, dup, hits))
    assert set(STATS) == set(expected)
    # Bound by construction, derived in the module docstring:
    # primary 7,640 + control 11,460 + arm halves 3,544.
    assert total_gen <= 22644
    assert total_uniq <= total_gen < 25000
    assert MULS == total_uniq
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
