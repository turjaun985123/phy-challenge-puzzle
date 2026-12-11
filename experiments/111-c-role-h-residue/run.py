#!/usr/bin/env python3
"""Seat 111: c-role H-selector / H-bitmask residue (Batch 12).

Ranked first in seat 110's Batch 12 list: seats 070/079 selector
forms and 084 bitmask forms re-run checking c*R == Q, where
c = d/k, R is the nonce point (header 39, recid 0: x = r, even y)
and Q is the target pubkey point. Those forms are dead as k and d
(070: 4,440/1,218; 079: 20,400/9,928; 084: 19,452/17,132, all
hits=0 in ANALYSIS.md) and were never checked in the c role.

Constructions are replicated exactly, not widened:
  selector (070+079): per 32-byte selector source, 3 byte-to-
    position maps x 4 selector orders x 10 scalar forms = 120
    generated. 070 full-pool depth 1 (H body) and depth 2 (36 raw
    depth-1 single-stream bodies as sources); 079 full-pool
    depth 3 over the capped 64 evenly spaced distinct depth-2
    sources, arm-A/arm-B depth 1, depth 2 over every distinct
    depth-1 arm body, depth 3 over capped 16 evenly spaced
    distinct depth-2 arm bodies per arm. Arm pool index is seat
    070's position reduced mod 128, exactly as in 079.
  bitmask (084): H body, H y-coordinate and the labelled control
    sources r / s / left-padded hash160 as 256-bit integer masks
    over draw-order rows, MSB and LSB bit order, mask and
    complement, plus canonical H halves onto arms A/B; first /
    last / sum / all low-byte streams, bounded 32-byte windows
    (row-aligned starts for the all stream) and exact forms,
    both endians. All 28 selections, controls included and
    labelled, exactly as in 084.

Roles per unique candidate (global dedup, zero counted, never
rechecked): one mul_jac against R gives c (point == Q) and -c
(point == -Q; this also covers the recid-1 reading, since the
recid-1 point is -R) at no extra cost; one mul_jac against G
gives k (x mod n == r) and d (compressed == target) as a cheap
replication control, since k/d are already dead for these exact
forms. c^-1 is not run: it would need a third mul against Q and
seat 110 specified c only; it is named residual in FINDINGS.md.

Zero overlap with seats 103/104 by construction scope: 103 ran
contiguous windows, complementary-247, strided, delta, pair-bit,
metadata and tone streams; 104 ran sel9 transforms, arm-A
assemblies, H point/coordinate scalars, s/r/hash160-derived
scalars (including s/r/hash160 bytes as position selectors, a
different source and form from H-as-selector) and sel9
gaps/lengths. No family here reuses any of those constructions;
every candidate here is produced by H bytes selecting rows
(selector) or H/control bits selecting a subset (bitmask).
Scalar-value coincidence across seats is not subtracted and not
claimed either way; dedup is within this seat only.

Counts: selector generated is exact by formula over the censused
distinct/picked source counts and at most 24,840; bitmask
generated is exact from the popcount census and at most 22,644
(seat 084 bound); total generated at most 47,484, asserted.
Unique cannot exceed generated; oracle muls = 2 * unique plus
controls. A hit prints HIT + family + role + count only, never
the scalar. Deterministic, pure stdlib, exit 0 on a clean
negative. No local execution was performed (CI-only law).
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


def mask_sources():
    """Seat 084 mask sources, primary then labelled controls."""
    assert len(H_BODY) == 32
    h_point = oracle.decompress(bytes([3]) + H_BODY)
    assert oracle.compress(h_point) == bytes([3]) + H_BODY
    assert h_point[0] == int.from_bytes(H_BODY, "big")
    assert h_point[1] % 2 == 1, "prefix 03 means odd y"
    h_y = h_point[1].to_bytes(32, "big")
    hash160 = bytes.fromhex(oracle.PUZZLE["hash160"])
    assert len(hash160) == 20
    sources = [
        ("bit084_h_bitmask_full", "h_body", H_BODY),
        ("bit084_h_y_bitmask_full", "h_y", h_y),
        ("bit084_control_r_bitmask_full", "control_r",
         R_REAL.to_bytes(32, "big")),
        ("bit084_control_s_bitmask_full", "control_s",
         S_REAL.to_bytes(32, "big")),
        ("bit084_control_hash160_bitmask_full",
         "control_hash160_leftpad", bytes(12) + hash160),
    ]
    for family, label, source in sources:
        assert len(source) == 32, label
    return sources


def anchors(sources):
    """Proven anchors plus synthetic c-role control. Returns R, Q."""
    analysis = read_text("ANALYSIS.md")
    assert HEADER == 39
    assert HEADER - 39 == 0, "recid 0 only; recid 1 is -R, see -c"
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
    assert oracle.mul_jac(1) == oracle.G
    assert len(ARM_A) == 128 and len(ARM_B) == 128
    assert all(r[0] % 2 == 1 for r in ARM_A), "arm A rows are odd"
    assert all(r[0] % 2 == 0 for r in ARM_B), "arm B rows are even"
    assert all(BY_POS[p][1] == "A" for p in SEL), "sel9 all arm A"
    # Dead k/d forms replicated here, and the c lanes this seat
    # must not overlap, exact strings from ANALYSIS.md.
    for needle in ("H-selector iteration (070: 4,440/1,218)",
                   "arm depths (079: 20,400/9,928)",
                   "bitmask + controls (084: 19,452/17,132",
                   "(103: 9,316/8,118",
                   "(104: 5,959 base/5,272",
                   "111 c-role H-selector/bitmask"):
        assert needle in analysis, needle
    for family, label, source in sources:
        popcount = sum(bin(b).count("1") for b in source)
        assert 0 < popcount < 256, label
    # R: recid 0, compressed prefix 02, x exactly r, even y.
    r_point = oracle.decompress(bytes([2]) + R_REAL.to_bytes(32, "big"))
    assert r_point[0] == R_REAL and r_point[1] % 2 == 0
    q_point = oracle.decompress(oracle.TARGET_PUBKEY)
    assert oracle.compress(q_point) == oracle.TARGET_PUBKEY
    assert r_point != q_point
    assert (r_point[0], P - r_point[1]) != q_point
    # Synthetic c-role control at c0 = 7 against a synthetic Q':
    # c and -c comparisons fire exactly as the checker uses them.
    assert oracle.mul_jac(1, r_point) == r_point
    synth_q = oracle.mul_jac(7, r_point)
    assert oracle.mul_jac(7, r_point) == synth_q
    assert oracle.mul_jac(N - 7, r_point) == (synth_q[0],
                                              P - synth_q[1])
    assert synth_q != q_point
    print("anchor_ok=True sel=%s h_zero_bytes=0 arms=128/128 "
          "recid=0 selector_070_079_dead_kd=True "
          "bitmask_084_dead_kd=True c_lanes_103_104_disjoint=True"
          % ",".join(str(p) for p in SEL))
    return r_point, q_point


STATS = {}
SEEN = set()
HITS = 0
HITS_BY_ROLE = {"c": 0, "neg_c": 0, "k": 0, "d": 0}
MULS = 0
R_POINT = None
Q_POINT = None
NEG_Q = None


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
    MULS += 2
    point_r = oracle.mul_jac(value, R_POINT)
    point_g = oracle.mul_jac(value)
    roles = []
    if point_r == Q_POINT:
        roles.append("c")
    if point_r == NEG_Q:
        roles.append("neg_c")
    if point_g is not None and (point_g[0] % N) == R_REAL:
        roles.append("k")
    if point_g is not None and \
            oracle.compress(point_g) == oracle.TARGET_PUBKEY:
        roles.append("d")
    if roles:
        hits += 1
        HITS += 1
        for role in roles:
            HITS_BY_ROLE[role] += 1
        print("HIT family=%s role=%s count=%d"
              % (family, "+".join(roles), hits))
    STATS[family] = (gen, uniq, dup, hits)


# --- Selector construction (seats 070/079, unchanged) ---

def position_256(b, map_idx):
    return (b if b else 256, b + 1, 256 - b)[map_idx]


def pool_row(pool, pool_name, b, map_idx):
    pos = position_256(b, map_idx)
    if pool_name == "full":
        assert len(pool) == 256
        return pool[pos - 1]
    assert len(pool) == 128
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
    """120 generated per source; family None collects sources only."""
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
    if len(sources) <= cap:
        return list(sources), list(range(len(sources)))
    indices = [(i * len(sources)) // cap for i in range(cap)]
    assert len(set(indices)) == cap
    return [sources[i] for i in indices], indices


def zero_byte_sources(sources):
    return sum(1 for s in sources if 0 in s)


def build_chain(pool, pool_name):
    """Raw/distinct depth-1 and depth-2 bodies, seat 079 style.

    Depth-2 bodies are generated from distinct depth-1 bodies;
    seat 070's depth-2 candidates (36 raw sources) are checked
    separately from the raw list, so no 070 form is lost.
    """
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


# --- Bitmask construction (seat 084, unchanged) ---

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
    selections = []
    jobs = []
    for family, label, source in sources:
        jobs.append((family, label, "full", ROWS, source))
    jobs.append(("bit084_h_bitmask_arm_halves", "h_body_high_to_armA",
                 "armA", ARM_A, H_BODY[:16]))
    jobs.append(("bit084_h_bitmask_arm_halves", "h_body_low_to_armB",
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
    assert len(selections) == 28
    return selections


def census_bitmask(selections):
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
        check(family, int.from_bytes(data, "big"))
        check(family, int.from_bytes(data, "little"))
        if len(data) >= 32:
            check(family, int.from_bytes(data[:32], "big"))
            check(family, int.from_bytes(data[:32], "little"))
            check(family, int.from_bytes(data[-32:], "big"))
            check(family, int.from_bytes(data[-32:], "little"))


def main():
    global R_POINT, Q_POINT, NEG_Q
    started = time.time()
    sources = mask_sources()
    R_POINT, Q_POINT = anchors(sources)
    NEG_Q = (Q_POINT[0], P - Q_POINT[1])
    print("scope overlap_103_104=zero_by_construction "
          "roles=c,neg_c,k,d cinv=not_run recids=0,1_via_neg_c")

    # Census first: selector source sets and bitmask selections
    # are built and counted before any candidate is checked.
    full_raw1, full_d1, full_raw2, full_d2 = build_chain(ROWS, "full")
    full_picked, full_idx = pick_evenly(full_d2, FULL_CAP)
    arm = {}
    for pool, name in ((ARM_A, "A"), (ARM_B, "B")):
        raw1, distinct1, raw2, distinct2 = build_chain(pool, name)
        picked, indices = pick_evenly(distinct2, ARM_CAP)
        arm[name] = (pool, raw1, distinct1, raw2, distinct2,
                     picked, indices)
    print("census depth1_full raw_bodies=%d distinct_bodies=%d "
          "distinct_with_zero_byte=%d note=070_depth2_raw_sources"
          % (len(full_raw1), len(full_d1), zero_byte_sources(full_d1)))
    census_line("depth2_full_to_depth3", full_raw2, full_d2,
                FULL_CAP, full_picked, full_idx)
    for name in ("A", "B"):
        pool, raw1, distinct1, raw2, distinct2, picked, indices = \
            arm[name]
        print("census depth1_arm%s raw_bodies=%d distinct_bodies=%d "
              "distinct_with_zero_byte=%d note=complete_depth2_sources"
              % (name, len(raw1), len(distinct1),
                 zero_byte_sources(distinct1)))
        census_line("depth2_arm" + name + "_to_depth3", raw2,
                    distinct2, ARM_CAP, picked, indices)
    selections = build_selections(sources)
    census_bitmask(selections)

    # Selector families: 070 depth 1-2 complete, then 079 forms.
    apply_selector("sel070_depth1", H_BODY, ROWS, "full", None)
    for source in full_raw1:
        apply_selector("sel070_depth2", source, ROWS, "full", None)
    for source in full_picked:
        apply_selector("sel079_depth3_full", source, ROWS,
                       "full", None)
    for name in ("A", "B"):
        pool, raw1, distinct1, raw2, distinct2, picked, indices = \
            arm[name]
        apply_selector("sel079_arm" + name + "_depth1", H_BODY,
                       pool, name, None)
        for source in distinct1:
            apply_selector("sel079_arm" + name + "_depth2",
                           source, pool, name, None)
        for source in picked:
            apply_selector("sel079_arm" + name + "_depth3",
                           source, pool, name, None)

    # Bitmask families: all 28 seat 084 selections.
    for entry in selections:
        check_selection(entry)

    expected = {
        "sel070_depth1": PER_SOURCE,
        "sel070_depth2": PER_SOURCE * len(full_raw1),
        "sel079_depth3_full": PER_SOURCE * len(full_picked),
        "sel079_armA_depth1": PER_SOURCE,
        "sel079_armB_depth1": PER_SOURCE,
        "sel079_armA_depth2": PER_SOURCE * len(arm["A"][2]),
        "sel079_armB_depth2": PER_SOURCE * len(arm["B"][2]),
        "sel079_armA_depth3": PER_SOURCE * len(arm["A"][5]),
        "sel079_armB_depth3": PER_SOURCE * len(arm["B"][5]),
    }
    for entry in selections:
        expected[entry[0]] = expected.get(entry[0], 0) + entry[8]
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
    selector_gen = sum(gen for family, gen in expected.items()
                       if family.startswith("sel"))
    bitmask_gen = total_gen - selector_gen
    # Bounds by construction: selector 4,440 + 20,400 = 24,840;
    # bitmask 22,644 (seat 084); total at most 47,484.
    assert selector_gen <= 24840
    assert bitmask_gen <= 22644
    assert total_gen <= 47484
    assert total_uniq <= total_gen
    assert MULS == 2 * total_uniq
    print("total_generated=%d selector_generated=%d "
          "bitmask_generated=%d total_unique=%d oracle_muls=%d "
          "hits=%d hits_c=%d hits_neg_c=%d hits_k=%d hits_d=%d "
          "elapsed=%.2fs"
          % (total_gen, selector_gen, bitmask_gen, total_uniq, MULS,
             HITS, HITS_BY_ROLE["c"], HITS_BY_ROLE["neg_c"],
             HITS_BY_ROLE["k"], HITS_BY_ROLE["d"],
             time.time() - started))
    if HITS:
        print("HIT")
    else:
        print("hits=0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
