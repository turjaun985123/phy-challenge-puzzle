#!/usr/bin/env python3
"""Seat 137: arm-B correspondence closure certificate (Batch 14).

Seat 130 ranked this seat: if seat 126 closed negative, inventory
every arm correspondence tested and certify none named remains, else
exploit the signal. Seat 126 closed negative in Batch 13 CI
(ANALYSIS.md: cross-arm 153/129 class-key gated pass, 1,552/1,552,
hits=0), as did seat 112 meta-letter arm interleavings
(11,496/9,105) and seat 120 cross-arm nearest-equivalent offsets
under tone/gender keys (1,552/777). Arm B remains unproven: no
tested A<->B correspondence has produced a hit, and P5's arm-B
role has no named correspondence left untested except the bounded
residuals named in the required seats' FINDINGS, which this seat
runs:

1. Mirror pairing A_i / B_{129-i} relation bits (seat 043 residual,
   named in its Next step): the exact seat 043 grid (22 relation
   channels; single / concat-interleave / xor-add-sub / multibit)
   on the mirror pairing. 5,050 generated.
2. Sel9-weighted relation selection (seat 043 residual): forward
   and mirror pair lists reordered by proximity of the pair index
   to the nearest sel9 pair index (ties by pair index), then the
   seat 043 single + multibit families. 430 per pairing, 860 total.
   The proximity weighting is this seat's bounded definition; seat
   043 named the idea without a form.
3. Farthest-equivalent cross-arm offsets (seats 120/126 residual):
   for each row, the arm-step offset to the farthest equivalent
   row in the other arm (ties to the lower destination index),
   under all four named keys (tone-stripped, gender-neutral,
   full153, base129), both directions, signed and absolute
   encodings, every 32-byte window BE/LE. 3,104 generated.
4. All-equivalents summaries (seats 120/126 residual): per source
   row, the count of equivalents in the other arm (capped at 255)
   and the sum of arm-step offsets to all equivalents mod 256,
   same four keys and both directions, windows BE/LE.
   3,104 generated.
5. Geometric assignment correspondences (seat 086 residual):
   greedy one-to-one matching and optimal (Hungarian) assignment
   over seat 086 measured centroids, plus 2nd- and 3rd-nearest
   lists in both directions. Core channels idx_delta_mod and
   low_first_xor as window streams, tone_pair_code and dist_q1
   as exact forms. Generated is an exact formula of the printed
   pair-list lengths.

Named residuals that are NOT run, with the reason recorded in
FINDINGS.md: seat 112 interleave program variants (meta retired
as steps-exhausted at seat 121; seat 130 bars further meta seats),
anchor-based geometric pairing (template gate invalid, seats
081/106), distance-threshold graphs and k-nearest for k > 3 and
equivalence relations beyond the four named keys (no bounded
parameter named), and channel-encoding variants of tested
correspondences (not correspondences).

Inventory: run.py asserts exact closure strings in ANALYSIS.md
and in the FINDINGS of seats 014/037/043/086/112/120/126/130, so
the inventory table in FINDINGS.md cannot drift from the record.

Every unique candidate is checked as k (x(kG) mod n == r), d
(compress(kG) == target pubkey) and c (c*R == Q). A hit prints
HIT + family + role only, never the scalar, never a WIF.
Deterministic, pure stdlib, exit 0. No local execution (CI-only
law); prior seats 043/086/126 are imported as libraries for their
channel, centroid and key definitions (precedent seats
029/036/081), never edited.
"""
import importlib.util
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
sys.path.insert(0, os.path.join(ROOT, "tools"))
import oracle  # noqa: E402


def load_seat(name, rel):
    path = os.path.join(ROOT, rel)
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


S43 = load_seat("seat043", os.path.join(
    "experiments", "043-arm-pair-bitstream", "run.py"))
S86 = load_seat("seat086", os.path.join(
    "experiments", "086-geometric-arm-pairing", "run.py"))
S126 = load_seat("seat126", os.path.join(
    "experiments", "126-cross-arm-class-key-residual", "run.py"))

N = oracle.N
HEADER, R_REAL, S_REAL = oracle.decode_signature()
S_BYTES = list(S_REAL.to_bytes(9, "big"))
SEL = sorted(S_BYTES)
SEL9_PAIR_IDX = sorted((p + 1) // 2 for p in SEL)
H_BODY = bytes.fromhex(
    "1dffd7ff0d400f0afcc3fdcefc0d400"
    "f0da10f3a390f77ff0d400f68fe0d080f")
MASK128 = (1 << 128) - 1
MASK256 = (1 << 256) - 1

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
    is_d = point is not None and oracle.compress(point) == oracle.TARGET_PUBKEY
    c_point = oracle.mul_jac(value, R_POINT)
    is_c = c_point is not None and c_point == Q_POINT
    for role, flag in (("k", is_k), ("d", is_d), ("c", is_c)):
        if flag:
            hits += 1
            HITS += 1
            print("HIT family=%s role=%s" % (family, role))
    STATS[family] = (gen, uniq, hits)


def read_text(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return f.read()


INVENTORY_NEEDLES = (
    ("ANALYSIS.md", (
        "low-byte window/rotation of full/arm streams (11,724 unique)",
        "247 under shuffle/rotate families (9,401 attempts)",
        "equivalence/class-id/tone-rank streams (3,268 unique)",
        "arm-A assemblies 8,112 unique",
        "bodies, 417,680 relation attempts, notable=0, scalar unique 7,182",
        "20,880/10,518",
        "recurrence-gap (110: 7,728/4,945, k/d/c)",
        "Mirror point: no relation (032)",
        "Length/gap (037)",
        "Pair bits (043)",
        "(068: 7,900/5,255; 100 edges",
        "geometric arm pairing (086: 15,104/14,737; mutual 74/126,",
        "partner_other=126/126",
        "matrix transpose/anti-diagonal (094: 21,564/18,358)",
        "(104: 5,959 base/5,272, expanded 15,207 unique vs R)",
        "meta-letter arm interleavings (112: 11,496/9,105 k/d/c)",
        "offset (120: 1,552/777)",
        "Meta RETIRED as steps-exhausted (121)",
        "cross-arm 153/129 class-key gated pass",
        "(126: 1,552/1,552)",
    )),
    (os.path.join("experiments", "014-k-complementary-247",
                  "FINDINGS.md"), (
        "riffle of arms (AB, BA)",
    )),
    (os.path.join("experiments", "037-length-gap-channel",
                  "FINDINGS.md"), (
        "(armA vs armB)",
    )),
    (os.path.join("experiments", "043-arm-pair-bitstream",
                  "FINDINGS.md"), (
        "mirror pairing",
        "sel9-weighted relation",
        "10,100",
    )),
    (os.path.join("experiments", "086-geometric-arm-pairing",
                  "FINDINGS.md"), (
        "Greedy one-to-one matching and",
        "optimal (Hungarian) assignment are different correspondences,",
        "k-nearest lists for k",
        "distance-threshold graphs",
        "anchor-based geometric pairing",
    )),
    (os.path.join("experiments", "112-meta-arm-interleavings",
                  "FINDINGS.md"), (
        "equivalence-class arm streams are not interleaved here.",
        "raw-value runs and per-arm independent",
        "11,496",
    )),
    (os.path.join("experiments", "120-synthesis-batch13",
                  "FINDINGS.md"), (
        "Farthest-equivalent and",
        "all-equivalents forms are different streams, not covered.",
        "1,552",
    )),
    (os.path.join("experiments", "126-cross-arm-class-key-residual",
                  "FINDINGS.md"), (
        "Farthest-equivalent and all-equivalents forms are",
        "1,552",
    )),
    (os.path.join("experiments", "130-synthesis-batch14",
                  "FINDINGS.md"), (
        "Arm-B correspondence closure certificate",
        "Arm B unproven; 112/120 dead actual; 126 conditional",
        "126 negative leaves arm B with no named correspondence",
    )),
)


def anchors():
    assert HEADER == 39
    assert bytes(S_BYTES).hex() == "5b890b292ba1abd9b1"
    assert all(b % 2 == 1 for b in S_BYTES), "s bytes all odd"
    assert len(set(S_BYTES)) == 9
    assert SEL == [11, 41, 43, 91, 137, 161, 171, 177, 217]
    assert SEL9_PAIR_IDX == [6, 21, 22, 46, 69, 81, 86, 89, 109]
    rows = S126.ROWS
    by_pos = S126.BY_POS
    low = bytes(cp & 0xFF for p in SEL for cp in by_pos[p][2])
    assert low == H_BODY, "sel9 low bytes == H body"
    h_point = oracle.decompress(bytes([3]) + H_BODY)
    assert oracle.compress(h_point) == bytes([3]) + H_BODY
    assert 0 not in H_BODY
    assert len(rows) == 256
    assert len(S126.ARM_A) == 128 and len(S126.ARM_B) == 128
    assert all(by_pos[p][1] == "A" for p in SEL), "sel9 all arm A"
    assert oracle.mul_jac(1) == oracle.G
    r_point = oracle.decompress(bytes([2]) + R_REAL.to_bytes(32, "big"))
    assert r_point[0] == R_REAL
    q_point = oracle.decompress(oracle.TARGET_PUBKEY)
    assert oracle.compress(q_point) == oracle.TARGET_PUBKEY
    asserted = 0
    for rel, needles in INVENTORY_NEEDLES:
        text = read_text(rel)
        for needle in needles:
            assert needle in text, (rel, needle)
            asserted += 1
    print("anchor_ok=True sel=%s inventory_strings_asserted=%d"
          % (",".join(str(p) for p in SEL), asserted))
    return r_point, q_point


# --- seat 043 grid, family-parameterised -----------------------------------

def add_single(family, channels):
    # 22 channels x 5 forms x 3 expansions = 330.
    for _name, bits in channels:
        for value in S43.forms_of(bits):
            check(family, (value << 128) | value)
            check(family, value << 128)
            check(family, value)


def add_concat_interleave(family, channels):
    # Ordered distinct pairs 462 x 4 = 1,848.
    fwd = [S43.pack_msb(bits) for _name, bits in channels]
    rev = [S43.pack_msb(list(reversed(bits))) for _name, bits in channels]
    for i in range(22):
        for j in range(22):
            if i == j:
                continue
            check(family, (fwd[i] << 128) | fwd[j])
            check(family, (rev[i] << 128) | rev[j])
            check(family, S43.interleave128(fwd[i], fwd[j]))
            check(family, S43.interleave128(rev[i], rev[j]))


def add_xor_add_sub(family, channels):
    # Ordered distinct pairs 462 x 3 ops x 2 expansions = 2,772.
    fwd = [S43.pack_msb(bits) for _name, bits in channels]
    for i in range(22):
        for j in range(22):
            if i == j:
                continue
            combined = (fwd[i] ^ fwd[j],
                        (fwd[i] + fwd[j]) & MASK128,
                        (fwd[i] - fwd[j]) & MASK128)
            for z in combined:
                check(family, (z << 128) | z)
                check(family, (z << 128) | S43.bitrev128(z))


def add_multibit(family, pairs, channels):
    # Seat 043 multibit: 48 + 32 + 20 = 100.
    for codes in S43.relation_codes(pairs):
        for ordered in (codes, list(reversed(codes))):
            for rev_bits in (False, True):
                value = S43.pack_codes(ordered, 2, rev_bits)
                check(family, value)
                check(family, ((value & MASK128) << 128) | (value >> 128))
    by_name = dict(channels)
    flag_sets = [
        ["same_base_neutral", "tone_eq_first", "len_eq",
         "gender_class_eq"],
        ["same_first_cp", "both_toned", "zwj_presence_eq",
         "category_block_eq"],
    ]
    for flag_set in flag_sets:
        for names in (flag_set, list(reversed(flag_set))):
            nibbles = []
            for i in range(128):
                nibble = 0
                for name in names:
                    nibble = (nibble << 1) | by_name[name][i]
                nibbles.append(nibble)
            for ordered in (nibbles, list(reversed(nibbles))):
                value = S43.pack_codes(ordered, 4, False)
                check(family, value % N)
                check(family, (value >> 256) ^ (value & MASK256))
                check(family, value >> 256)
                check(family, value & MASK256)
    byte_flags = ["same_base_neutral", "tone_eq_first", "tone_a_gt_b",
                  "len_eq", "len_a_gt_b", "gender_class_eq",
                  "category_block_eq", "both_toned"]
    for names in (byte_flags, list(reversed(byte_flags))):
        octets = []
        for i in range(128):
            octet = 0
            for name in names:
                octet = (octet << 1) | by_name[name][i]
            octets.append(octet)
        for ordered in (octets, list(reversed(octets))):
            value = S43.pack_codes(ordered, 8, False)
            chunks = [(value >> (256 * k)) & MASK256 for k in range(4)]
            folded_xor = 0
            folded_add = 0
            for chunk in chunks:
                folded_xor ^= chunk
                folded_add = (folded_add + chunk) & MASK256
            check(family, folded_xor)
            check(family, folded_add)
            check(family, value >> 768)
            check(family, value & MASK256)
            check(family, value % N)


def forward_pairs():
    return [(S43.BY_POS[2 * i - 1], S43.BY_POS[2 * i])
            for i in range(1, 129)]


def mirror_pairs():
    # A_i with B_{129-i}: positions (2i-1, 2*(129-i)), i = 1..128.
    return [(S43.BY_POS[2 * i - 1], S43.BY_POS[2 * (129 - i)])
            for i in range(1, 129)]


def proximity_order(pairs):
    # Pair index i (1-based, by A member) ordered by distance to
    # the nearest sel9 pair index, ties by pair index.
    order = sorted(range(1, 129),
                   key=lambda i: (min(abs(i - s) for s in SEL9_PAIR_IDX), i))
    assert sorted(order) == list(range(1, 129))
    return [pairs[i - 1] for i in order]


def family_mirror_and_sel9():
    for name, pairs in (("forward", forward_pairs()),
                        ("mirror", mirror_pairs())):
        assert len(pairs) == 128
        seen = [r["index"] for pair in pairs for r in pair]
        assert sorted(seen) == list(range(1, 257)), name
    # Synthetic proximity control: sel9 pair indices come first.
    probe = proximity_order(forward_pairs())
    assert [p[0]["index"] for p in probe[:9]] == SEL
    mirror = mirror_pairs()
    channels = S43.channel_bits(mirror)
    popcounts = [sum(bits) for _name, bits in channels]
    print("mirror_census channels=22 popcount_min=%d popcount_max=%d"
          % (min(popcounts), max(popcounts)))
    add_single("mirror_single", channels)
    add_concat_interleave("mirror_concat_interleave", channels)
    add_xor_add_sub("mirror_xor_add_sub", channels)
    add_multibit("mirror_multibit", mirror, channels)
    for name, pairs in (("forward", forward_pairs()),
                        ("mirror", mirror)):
        ordered = proximity_order(pairs)
        ordered_channels = S43.channel_bits(ordered)
        family = "sel9prox_" + name
        add_single(family, ordered_channels)
        add_multibit(family, ordered, ordered_channels)


# --- cross-arm farthest / all-equivalents ----------------------------------

def equivalents(src_keys, dst_keys):
    dst_by_key = {}
    for j, dst_key in enumerate(dst_keys):
        dst_by_key.setdefault(dst_key, []).append(j)
    return [dst_by_key.get(src_key, []) for src_key in src_keys]


def farthest_offsets(src_keys, dst_keys):
    offsets = []
    matched = 0
    for i, cands in enumerate(equivalents(src_keys, dst_keys)):
        if cands:
            matched += 1
            j = min(cands, key=lambda t: (-abs(t - i), t))
            assert -127 <= j - i <= 127
            offsets.append(j - i)
        else:
            offsets.append(None)
    return offsets, matched


def encode_offsets(offsets, encoding):
    out = []
    for offset in offsets:
        if offset is None:
            out.append(0 if encoding == "signed" else 255)
        elif encoding == "signed":
            out.append(offset + 128)
        else:
            out.append(abs(offset))
    return bytes(out)


def windows128(family, stream):
    assert len(stream) == 128
    for start in range(97):
        body = stream[start:start + 32]
        check(family, int.from_bytes(body, "big"))
        check(family, int.from_bytes(body, "little"))


def cross_arm_controls():
    offsets, matched = farthest_offsets([10, 20, 30, 40],
                                        [99, 20, 10, 10])
    # 10 -> farthest j=3 offset +3; 20 -> j=1 offset 0; 30/40 none.
    assert offsets == [3, 0, None, None]
    assert matched == 2
    assert list(encode_offsets(offsets, "signed")) == [131, 128, 0, 0]
    assert list(encode_offsets(offsets, "abs")) == [3, 0, 255, 255]
    # Tie in distance resolves to the lower destination index.
    tie_offsets, tie_matched = farthest_offsets([7, 7], [7, 9, 7])
    assert tie_offsets == [2, -1]
    assert tie_matched == 2
    print("cross_arm_controls_ok=True")


def family_cross_arm():
    cross_arm_controls()
    key_forms = []
    for key_name, key_fn in (("tone_stripped", S126.key_tone_stripped),
                             ("gender_neutral", S126.key_gender_neutral)):
        per_pos = dict((r[0], key_fn(r)) for r in S126.ROWS)
        key_forms.append((key_name, per_pos))
    key_forms.append(("full153",
                      S126.class_ids(S126.full_equivalence, 153)))
    key_forms.append(("base129",
                      S126.class_ids(S126.base_gender_neutral, 129)))
    directions = (("AtoB", S126.ARM_A, S126.ARM_B),
                  ("BtoA", S126.ARM_B, S126.ARM_A))
    for key_name, per_pos in key_forms:
        for dir_name, src_rows, dst_rows in directions:
            src_keys = [per_pos[r[0]] for r in src_rows]
            dst_keys = [per_pos[r[0]] for r in dst_rows]
            offsets, matched = farthest_offsets(src_keys, dst_keys)
            equiv = equivalents(src_keys, dst_keys)
            total_equiv = sum(len(c) for c in equiv)
            print("xarm_census key=%s direction=%s matched=%d "
                  "total_equivalents=%d"
                  % (key_name, dir_name, matched, total_equiv))
            for encoding in ("signed", "abs"):
                family = "farthest_%s_%s_%s" % (key_name, dir_name,
                                                encoding)
                windows128(family, encode_offsets(offsets, encoding))
            count_stream = bytes(min(255, len(c)) for c in equiv)
            sum_stream = bytes(
                sum(j - i for j in c) % 256
                for i, c in enumerate(equiv))
            windows128("allequiv_%s_%s_count" % (key_name, dir_name),
                       count_stream)
            windows128("allequiv_%s_%s_sum" % (key_name, dir_name),
                       sum_stream)


# --- geometric assignment correspondences ----------------------------------

def hungarian(cost):
    """Min-cost assignment, rows <= cols. Returns col per row.

    Standard O(n^2 m) potentials algorithm; deterministic.
    """
    n = len(cost)
    m = len(cost[0])
    assert 1 <= n <= m
    u = [0] * (n + 1)
    v = [0] * (m + 1)
    p = [0] * (m + 1)
    way = [0] * (m + 1)
    for i in range(1, n + 1):
        p[0] = i
        j0 = 0
        minv = [float("inf")] * (m + 1)
        used = [False] * (m + 1)
        while True:
            used[j0] = True
            i0 = p[j0]
            delta = float("inf")
            j1 = 0
            for j in range(1, m + 1):
                if used[j]:
                    continue
                cur = cost[i0 - 1][j - 1] - u[i0] - v[j]
                if cur < minv[j]:
                    minv[j] = cur
                    way[j] = j0
                if minv[j] < delta:
                    delta = minv[j]
                    j1 = j
            for j in range(m + 1):
                if used[j]:
                    u[p[j]] += delta
                    v[j] -= delta
                else:
                    minv[j] -= delta
            j0 = j1
            if p[j0] == 0:
                break
        while j0:
            p[j0] = p[way[j0]]
            j0 = way[j0]
    assignment = [-1] * n
    for j in range(1, m + 1):
        if p[j]:
            assignment[p[j] - 1] = j - 1
    assert all(a >= 0 for a in assignment)
    assert len(set(assignment)) == n
    return assignment


def assignment_controls():
    # Known optimum: rows -> cols [1, 0, 2], total cost 1+2+2 = 5.
    cost = [[4, 1, 3], [2, 0, 5], [3, 2, 2]]
    assert hungarian(cost) == [1, 0, 2]
    # Rectangular: 2 rows, 4 cols.
    assert hungarian([[9, 1, 9, 9], [9, 9, 1, 9]]) == [1, 2]
    print("assignment_controls_ok=True")


def dist2(centroids, a, b):
    dx = centroids[b][0] - centroids[a][0]
    dy = centroids[b][1] - centroids[a][1]
    return dx * dx + dy * dy


def greedy_pairs(centroids, a_positions, b_positions):
    scored = sorted((dist2(centroids, a, b), a, b)
                    for a in a_positions for b in b_positions)
    used_a = set()
    used_b = set()
    pairs = []
    for d2, a, b in scored:
        if a in used_a or b in used_b:
            continue
        used_a.add(a)
        used_b.add(b)
        pairs.append({"a": a, "b": b, "dist": math.sqrt(d2)})
        if len(pairs) == min(len(a_positions), len(b_positions)):
            break
    return pairs


def hungarian_pairs(centroids, a_positions, b_positions):
    if len(a_positions) <= len(b_positions):
        cost = [[int(round(dist2(centroids, a, b) * 1000.0))
                 for b in b_positions] for a in a_positions]
        cols = hungarian(cost)
        pairs = [{"a": a, "b": b_positions[cols[i]],
                  "dist": math.sqrt(dist2(centroids, a,
                                          b_positions[cols[i]]))}
                 for i, a in enumerate(a_positions)]
    else:
        cost = [[int(round(dist2(centroids, a, b) * 1000.0))
                 for a in a_positions] for b in b_positions]
        cols = hungarian(cost)
        pairs = [{"a": a_positions[cols[i]], "b": b,
                  "dist": math.sqrt(dist2(centroids, a_positions[cols[i]],
                                          b))}
                 for i, b in enumerate(b_positions)]
    assert len(set(p["a"] for p in pairs)) == len(pairs)
    assert len(set(p["b"] for p in pairs)) == len(pairs)
    return pairs


def kth_nearest_pairs(centroids, src_positions, dst_positions,
                      k, src_is_a):
    pairs = []
    for src in src_positions:
        ranked = sorted(dst_positions,
                        key=lambda t: (dist2(centroids, src, t), t))
        if len(ranked) < k:
            continue
        dst = ranked[k - 1]
        if src_is_a:
            pairs.append({"a": src, "b": dst,
                          "dist": math.sqrt(dist2(centroids, src, dst))})
        else:
            pairs.append({"a": dst, "b": src,
                          "dist": math.sqrt(dist2(centroids, dst, src))})
    return pairs


def geo_list_candidates(family, pairs):
    # Core channels idx_delta_mod + low_first_xor: windows BE/LE
    # plus whole-stream exact BE/LE. Tone/dist exact forms only.
    by_pos = S126.BY_POS
    streams = (
        bytes((p["b"] - p["a"]) % 256 for p in pairs),
        bytes((by_pos[p["a"]][2][0] & 255) ^
              (by_pos[p["b"]][2][0] & 255) for p in pairs),
    )
    for stream in streams:
        assert len(stream) == len(pairs)
        for start in range(max(0, len(stream) - 31)):
            body = stream[start:start + 32]
            check(family, int.from_bytes(body, "big"))
            check(family, int.from_bytes(body, "little"))
        check(family, int.from_bytes(stream, "big") % N)
        check(family, int.from_bytes(stream, "little") % N)
    tone_stream = bytes(
        S86.first_tone(by_pos[p["a"]][2]) * 6 +
        S86.first_tone(by_pos[p["b"]][2]) for p in pairs)
    dist_stream = bytes(
        max(0, min(255, round(p["dist"]))) for p in pairs)
    for stream in (tone_stream, dist_stream):
        check(family, int.from_bytes(stream, "big") % N)
        check(family, int.from_bytes(stream, "little") % N)
    # Exact formula: 2 window channels x (2*max(0, L-31) + 2)
    # plus 4 tone/dist exact forms. For L >= 32 this is 4L - 116.
    return 2 * (2 * max(0, len(pairs) - 31) + 2) + 4


def measured_centroids():
    # Seat 086 centroid route, reused in substance via its module:
    # decode, mask, coin, spiral fit, centroid refit, reassignment.
    S86.anchors()
    sampled, width, height = S86.decode_png_sampled(S86.PNG_PATH)
    mask, mw, mh, fg = S86.build_mask(sampled, width, height)
    if len(fg) < 1000:
        return None
    coin_ok, cx0, cy0, coin_r, rmax = S86.coin_and_rmax(
        sampled, fg, mw, width, height)
    cfg = S86.fit_spiral(mask, mw, mh, cx0, cy0, rmax, width, height)
    centers = S86.centers_of(cfg, rmax)
    cells, _coin_px, _unassigned = S86.assign_cells(
        fg, mw, centers, coin_ok, cx0, cy0, coin_r)
    fixed = dict((c["n"], (c["area"], c["sumx"] / c["area"],
                           c["sumy"] / c["area"]))
                 for c in cells if c["area"] >= S86.AREA_MIN)

    def refit_objective(trial):
        trial_centers = S86.centers_of(trial, rmax)
        num = 0.0
        den = 0.0
        for n, (area, ccx, ccy) in fixed.items():
            dx = ccx - trial_centers[n][0]
            dy = ccy - trial_centers[n][1]
            num += area * (dx * dx + dy * dy)
            den += area
        return -math.sqrt(num / den) if den else -1e9

    if fixed:
        cfg = S86.hill_climb(cfg, refit_objective, width, height)
        centers = S86.centers_of(cfg, rmax)
        cells, _coin_px, _unassigned = S86.assign_cells(
            fg, mw, centers, coin_ok, cx0, cy0, coin_r)
    centroids = {}
    for cell in cells:
        if cell["area"] >= S86.AREA_MIN:
            centroids[cell["n"] + 1] = (cell["sumx"] / cell["area"],
                                        cell["sumy"] / cell["area"],
                                        cell["area"])
    return centroids


def family_geometric():
    assignment_controls()
    centroids = measured_centroids()
    if not centroids:
        print("DIAGNOSTIC no measured centroids; geometric attempts=0 "
              "claim=none")
        return 0
    a_positions = sorted(p for p in centroids if p % 2 == 1)
    b_positions = sorted(p for p in centroids if p % 2 == 0)
    print("geo_census filled=%d filled_a=%d filled_b=%d missing_a=%s "
          "missing_b=%s"
          % (len(centroids), len(a_positions), len(b_positions),
             [p for p in range(1, 257, 2) if p not in centroids],
             [p for p in range(2, 257, 2) if p not in centroids]))
    if not a_positions or not b_positions:
        print("DIAGNOSTIC an arm has no measured centroids; "
              "geometric attempts=0 claim=none")
        return 0
    greedy = greedy_pairs(centroids, a_positions, b_positions)
    optimal = hungarian_pairs(centroids, a_positions, b_positions)
    a2b, _b2a, _mutual = S86.build_pairs(centroids, a_positions,
                                         b_positions)
    greedy_set = set((p["a"], p["b"]) for p in greedy)
    optimal_set = set((p["a"], p["b"]) for p in optimal)
    nearest_set = set((p["a"], p["b"]) for p in a2b)
    print("geo_assignment greedy_pairs=%d hungarian_pairs=%d "
          "greedy_total_dist=%.1f hungarian_total_dist=%.1f "
          "greedy_eq_hungarian=%d greedy_in_nearest=%d "
          "hungarian_in_nearest=%d"
          % (len(greedy), len(optimal),
             sum(p["dist"] for p in greedy),
             sum(p["dist"] for p in optimal),
             len(greedy_set & optimal_set),
             len(greedy_set & nearest_set),
             len(optimal_set & nearest_set)))
    # Hungarian minimises summed squared distance (its cost), so
    # that is the quantity asserted against greedy, not summed dist.
    assert sum(p["dist"] ** 2 for p in optimal) <= \
        sum(p["dist"] ** 2 for p in greedy) + 1.0
    lists = []
    for name, pairs in (("greedy", greedy), ("hungarian", optimal)):
        lists.append(("geo_" + name + "_a_order",
                      sorted(pairs, key=lambda p: (p["a"], p["b"]))))
        lists.append(("geo_" + name + "_b_order",
                      sorted(pairs, key=lambda p: (p["b"], p["a"]))))
    for k in (2, 3):
        lists.append(("geo_a2b_k%d" % k,
                      kth_nearest_pairs(centroids, a_positions,
                                        b_positions, k, True)))
        lists.append(("geo_b2a_k%d" % k,
                      kth_nearest_pairs(centroids, b_positions,
                                        a_positions, k, False)))
    expected = 0
    for family, pairs in lists:
        print("geo_list family=%s pairs=%d mean_dist=%.1f"
              % (family, len(pairs),
                 sum(p["dist"] for p in pairs) / len(pairs)
                 if pairs else 0.0))
        expected += geo_list_candidates(family, pairs)
    return expected


def main():
    global R_POINT, Q_POINT
    started = time.time()
    R_POINT, Q_POINT = anchors()
    family_mirror_and_sel9()
    family_cross_arm()
    geo_expected = family_geometric()
    total_gen = 0
    total_uniq = 0
    for family in sorted(STATS):
        gen, uniq, hits = STATS[family]
        total_gen += gen
        total_uniq += uniq
        print("family=%s generated=%d unique=%d hits=%d"
              % (family, gen, uniq, hits))
    # Exact fixed counts: mirror 5,050 (330+1,848+2,772+100),
    # sel9prox 860 (2 x 430), farthest 3,104 (16 x 194),
    # all-equivalents 3,104 (16 x 194), geometric by formula.
    fixed = {
        "mirror_single": 330,
        "mirror_concat_interleave": 1848,
        "mirror_xor_add_sub": 2772,
        "mirror_multibit": 100,
        "sel9prox_forward": 430,
        "sel9prox_mirror": 430,
    }
    for family, expected_gen in fixed.items():
        assert STATS[family][0] == expected_gen, family
    farthest_gen = sum(gen for family, (gen, _u, _h) in STATS.items()
                       if family.startswith("farthest_"))
    allequiv_gen = sum(gen for family, (gen, _u, _h) in STATS.items()
                       if family.startswith("allequiv_"))
    geo_gen = sum(gen for family, (gen, _u, _h) in STATS.items()
                  if family.startswith("geo_"))
    assert farthest_gen == 3104, farthest_gen
    assert allequiv_gen == 3104, allequiv_gen
    assert geo_gen == geo_expected, (geo_gen, geo_expected)
    assert total_gen == 12118 + geo_expected, total_gen
    assert total_gen <= 15300, total_gen
    assert total_uniq <= total_gen
    assert MULS == 2 * total_uniq
    print("total_generated=%d total_unique=%d oracle_muls=%d hits=%d "
          "elapsed=%.2fs"
          % (total_gen, total_uniq, MULS, HITS, time.time() - started))
    if HITS:
        print("HIT")
    else:
        print("hits=0")
        if geo_expected:
            print("certificate="
                  "no_named_bounded_arm_correspondence_remains "
                  "scope=see_FINDINGS")
        else:
            print("certificate=incomplete_geometric_diagnostic "
                  "claim=none_for_geometric")
    return 0


if __name__ == "__main__":
    sys.exit(main())
