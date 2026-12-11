#!/usr/bin/env python3
"""Seat 079: H-selector depth 3 and arm-restricted forms (Batch 08).

Seat 070 closed H bytes as position selectors at depth 1-2 over the
full 256 rows: 4,440 generated / 1,218 unique, hits=0 (ANALYSIS.md,
Batch 07). Its named residual was depth 3 and arm-restricted
position maps; this seat owns that residual. Seat 054 killed
r / hash160 / pubkey-x bytes as selectors and seat 058 killed PGP
packet bytes as selectors; neither covers H itself, iterated, nor
arm-restricted pools.

Construction is seat 070's, unchanged: per 32-byte selector source,
3 byte-to-position maps (b with 0 mapped to 256; b+1; 256-b)
x 4 selector orders (given, ascending, descending, reversed)
x 10 scalar forms (first-cp / last-cp / codepoint-sum low bytes,
each BE+LE = 6; all-low-bytes concatenation first-32 / last-32,
each BE+LE = 4) = 120 generated per source. The next depth's
sources are the 36 single-stream output bodies per source
(3 maps x 4 orders x 3 streams), exactly as in seat 070; the
concatenation forms are checked as scalars but are not selector
sources, again as in seat 070.

Full-pool depth 3: depth-1 bodies from H are deduplicated, each
distinct depth-1 body yields its 36 depth-2 bodies, and those are
deduplicated into the complete distinct depth-2 source census.
Depth-1/2 full-pool candidates are NOT rechecked (dead in seat
070); only their bodies are regenerated as sources. Checking all
distinct depth-2 sources at depth 3 would exceed the seat budget,
so depth 3 checks a bounded subset: at most FULL_CAP=64 sources,
chosen evenly spaced over the deduplicated census in generation
order (indices (i*len)//cap), not a first-64 prefix. This is a
bounded subset, stated honestly: the remaining distinct depth-2
sources are residual, not closed by this seat.

Arm-restricted forms: the pool is the 128 arm-A rows or the 128
arm-B rows in draw order. The byte map is seat 070's 1..256
position reduced mod 128 into the arm, index ((pos-1) % 128) + 1,
i.e. the three byte variants b mod 128 (0 and 128 both landing on
128), (b mod 128) + 1, and 128 - (b mod 128). Orders and scalar
forms are seat 070's. Each arm chain stays in its own arm: depth 1
from H (complete), depth 2 from every distinct depth-1 arm body
(complete over distinct sources, at most 36 per arm), depth 3 from
a bounded evenly spaced subset of at most ARM_CAP=16 distinct
depth-2 arm bodies per arm. Cross-arm chains (arm-A output read
into the arm-B pool or vice versa) are residual, not covered.

The source census (raw bodies, distinct bodies, cap, picked count,
uncapped remainder, zero-byte source counts, picked indices) is
printed before any candidate is checked. Generated counts:
full depth 3 = 120 * picked_full (at most 7,680); arm depth 1 =
120 per arm; arm depth 2 = 120 * distinct arm depth-1 bodies per
arm (at most 4,320 per arm); arm depth 3 = 120 * picked_arm per
arm (at most 1,920 per arm). Total generated is therefore at most
20,400 by construction, and unique scalars (one mul_jac each,
checked as both k via x mod n == r and d via the target pubkey)
cannot exceed generated, so unique is under 25,000 by construction.
A hit prints HIT plus family only, never the scalar, never a WIF.
Deterministic, pure stdlib, exit 0 on a clean negative. No local
execution was performed (CI-only law); distinct counts are printed
by CI, not guessed here.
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
FULL_CAP = 64
ARM_CAP = 16
PER_SOURCE = 120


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
    assert all(r[0] % 2 == 1 for r in ARM_A), "arm A rows are odd"
    assert all(r[0] % 2 == 0 for r in ARM_B), "arm B rows are even"
    assert all(BY_POS[p][1] == "A" for p in SEL), "sel9 all arm A"
    # Dead-selector anchors, exact strings from ANALYSIS.md: seat
    # 070 depth 1-2 and the 054 / 058 selector deaths this seat
    # does not repeat.
    for needle in ("Batch 07 results", "48840305795",
                   "H-selector iteration (070: 4,440/1,218)",
                   "r/hash160/pubx selectors+pads (054: 5,538 raw/1,888 unique)",
                   "PGP packet selectors/pads (058: 11,428/6,359)"):
        assert needle in analysis, needle
    print("anchor_ok=True sel=%s h_zero_bytes=0 arms=128/128 "
          "seat070_depth1_2_dead=True selectors_054_058_dead=True"
          % ",".join(str(p) for p in SEL))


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


def position_256(b, map_idx):
    # Seat 070 maps, each landing in 1..256 for every byte b.
    return (b if b else 256, b + 1, 256 - b)[map_idx]


def pool_row(pool, pool_name, b, map_idx):
    pos = position_256(b, map_idx)
    if pool_name == "full":
        assert len(pool) == 256
        return pool[pos - 1]
    assert len(pool) == 128
    # Arm-restricted map: seat 070 position reduced mod 128 into
    # the arm, index ((pos - 1) % 128) + 1 in 1..128.
    row = pool[(pos - 1) % 128]
    assert row[1] == pool_name
    return row


def selector_orders(sel_bytes):
    return (list(sel_bytes), sorted(sel_bytes),
            sorted(sel_bytes, reverse=True),
            list(reversed(sel_bytes)))


def row_single_bytes(row):
    cps = row[2]
    return (cps[0] & 0xFF, cps[-1] & 0xFF, sum(cps) & 0xFF)


def apply_selector(family, source, pool, pool_name, collect):
    """Seat 070 construction for one 32-byte selector source.

    family None means source generation only: no candidate is
    checked (used to rebuild the dead depth-1/2 bodies as sources
    and to census arm bodies before checking). Otherwise the 120
    generated candidates are checked under that family name.
    collect, when a list, receives the 36 single-stream output
    bodies (3 maps x 4 orders x 3 streams).
    """
    assert len(source) == 32
    for map_idx in range(3):
        for ordered in selector_orders(source):
            rows = [pool_row(pool, pool_name, b, map_idx)
                    for b in ordered]
            assert len(rows) == 32
            for stream_idx in range(3):
                body = bytes(row_single_bytes(r)[stream_idx]
                             for r in rows)
                assert len(body) == 32
                if collect is not None:
                    collect.append(body)
                if family is not None:
                    check(family, int.from_bytes(body, "big"))
                    check(family, int.from_bytes(body, "little"))
            if family is not None:
                joined = low_bytes(rows)
                assert len(joined) >= 32
                for part in (joined[:32], joined[-32:]):
                    check(family, int.from_bytes(part, "big"))
                    check(family, int.from_bytes(part, "little"))


def dedupe(bodies):
    seen = set()
    out = []
    for body in bodies:
        assert len(body) == 32
        if body not in seen:
            seen.add(body)
            out.append(body)
    return out


def pick_evenly(sources, cap):
    """Bounded subset: all sources if within cap, else cap sources
    evenly spaced over the deduplicated census in generation
    order, indices (i * len) // cap. Returns (picked, indices)."""
    if len(sources) <= cap:
        return list(sources), list(range(len(sources)))
    indices = [(i * len(sources)) // cap for i in range(cap)]
    assert len(set(indices)) == cap
    return [sources[i] for i in indices], indices


def zero_byte_sources(sources):
    return sum(1 for s in sources if 0 in s)


def build_chain(pool, pool_name):
    """Depth-1 and depth-2 single-stream bodies for one pool,
    generated without checking any candidate. Returns raw and
    distinct body lists at both depths."""
    raw1 = []
    apply_selector(None, H_BODY, pool, pool_name, raw1)
    assert len(raw1) == 36
    distinct1 = dedupe(raw1)
    raw2 = []
    for source in distinct1:
        apply_selector(None, source, pool, pool_name, raw2)
    assert len(raw2) == 36 * len(distinct1)
    distinct2 = dedupe(raw2)
    return raw1, distinct1, raw2, distinct2


def census_line(label, raw, distinct, cap, picked, indices):
    print("census chain=%s raw_bodies=%d distinct_bodies=%d "
          "distinct_with_zero_byte=%d cap=%d picked=%d "
          "uncapped_remainder=%d picked_indices=%s"
          % (label, len(raw), len(distinct),
             zero_byte_sources(distinct), cap, len(picked),
             len(distinct) - len(picked),
             ",".join(str(i) for i in indices)))


def main():
    started = time.time()
    anchors()

    # Source census first: every source set is built and counted
    # before any candidate in this seat is checked.
    full_raw1, full_d1, full_raw2, full_d2 = build_chain(ROWS, "full")
    full_picked, full_idx = pick_evenly(full_d2, FULL_CAP)
    arm = {}
    for pool, name in ((ARM_A, "A"), (ARM_B, "B")):
        raw1, distinct1, raw2, distinct2 = build_chain(pool, name)
        picked, indices = pick_evenly(distinct2, ARM_CAP)
        arm[name] = (pool, raw1, distinct1, raw2, distinct2,
                     picked, indices)
    print("census depth1_full raw_bodies=%d distinct_bodies=%d "
          "distinct_with_zero_byte=%d note=dead_in_070_sources_only"
          % (len(full_raw1), len(full_d1), zero_byte_sources(full_d1)))
    census_line("depth2_full_to_depth3", full_raw2, full_d2,
                FULL_CAP, full_picked, full_idx)
    for name in ("A", "B"):
        pool, raw1, distinct1, raw2, distinct2, picked, indices = arm[name]
        print("census depth1_arm%s raw_bodies=%d distinct_bodies=%d "
              "distinct_with_zero_byte=%d note=complete_depth2_sources"
              % (name, len(raw1), len(distinct1),
                 zero_byte_sources(distinct1)))
        census_line("depth2_arm" + name + "_to_depth3", raw2,
                    distinct2, ARM_CAP, picked, indices)
    print("census caps full_depth3=%d arm_depth3_per_arm=%d "
          "bounded_subset=True evenly_spaced=True"
          % (FULL_CAP, ARM_CAP))

    # Checked families. Full depth 1-2 candidates are dead in seat
    # 070 and are not rechecked; arm depths 1-2 are new and
    # complete over distinct sources; both depth-3 families check
    # the capped subsets censused above.
    for source in full_picked:
        apply_selector("h_selector_depth3_full", source, ROWS,
                       "full", None)
    for name in ("A", "B"):
        pool, raw1, distinct1, raw2, distinct2, picked, indices = arm[name]
        apply_selector("h_selector_arm" + name + "_depth1", H_BODY,
                       pool, name, None)
        for source in distinct1:
            apply_selector("h_selector_arm" + name + "_depth2",
                           source, pool, name, None)
        for source in picked:
            apply_selector("h_selector_arm" + name + "_depth3",
                           source, pool, name, None)

    expected = {
        "h_selector_depth3_full": PER_SOURCE * len(full_picked),
        "h_selector_armA_depth1": PER_SOURCE,
        "h_selector_armB_depth1": PER_SOURCE,
        "h_selector_armA_depth2": PER_SOURCE * len(arm["A"][2]),
        "h_selector_armB_depth2": PER_SOURCE * len(arm["B"][2]),
        "h_selector_armA_depth3": PER_SOURCE * len(arm["A"][5]),
        "h_selector_armB_depth3": PER_SOURCE * len(arm["B"][5]),
    }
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
    # Generated bound by construction: 120 * (64 + 1 + 1 + 36 + 36
    # + 16 + 16) = 20,400 at the caps; unique cannot exceed it.
    assert total_gen <= 20400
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
