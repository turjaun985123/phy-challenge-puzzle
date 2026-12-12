#!/usr/bin/env python3
"""Seat 132 (Batch 14): P1 simulation v3, exact z fixed first.

Seat 130 ranked this seat: author scripts with the signed text and
its exact z (seat 116, joins=1222 trail=0) fixed FIRST, fingerprint
rates for k-from-image vs d-from-image construction orders, a
script-plausible elsewhere ranking updated after seat 127, and
bounded candidate families implied by the surviving script shapes.
Meta and c are retired as leads (seats 121/120); c remains a
standard checked role only.

Construction orders simulated under seeded RNG only, all with the
exact seat-116 z as a fixed input, never a free unknown:

  O1 k-first:  k from image (rest-of-arm-A stream of an accepted
     sel9-style subset, plus a uniform control), s from the subset
     sample order, d solved as (s*k - z)/r. The only order seat 020
     found feasible; replayed here with exact z.
  O2 d-first:  d from image and k chosen, s computed as
     (z + r*d)/k. Fingerprint: s bit length and the rate at which
     s matches the observed shape (9 significant bytes, all odd,
     distinct) -- analytically about 2^-184 for the size alone.
  O3 d+s:      d from image, s from subset, k by fixed-point
     iteration k <- (z + x(k*G)*d)/s. Fingerprint: convergence
     rate of the circular solve.
  O4 text-last: one O1 construction held fixed while z varies over
     all 8192 oracle layout variants and 8192 seeded synthetic z
     values; s recomputed each time. Fingerprint: how often the
     tiny-s shape survives moving the text after the solve.

Elsewhere ranking is updated for seat 127's actual negatives
(rest-of-arm-A circular windows in six streams and all-nine arm-A
shifts within +-16 are dead). The surviving named residuals from
seat 127 -- rest tone_byte/second_low windows (streams seat 127
omitted), rest fold/stride assemblies, segment reorderings of the
rest subsequence, and larger all-nine shifts -- are tested here as
bounded families, each unique candidate checked as k, d and c.
A hit prints HIT + family + role only, never a scalar, never a
WIF. Synthetic construction scalars are never printed.
Deterministic, pure stdlib, exit 0. No local execution was
performed while writing this seat (CI-only law); simulated rates
are printed, never asserted.
"""
import csv
import os
import random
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
SEP = "=" * 17
REST_POS = [p for p in range(1, 256, 2) if p not in SEL]


def load_rows():
    path = os.path.join(ROOT, "experiments",
                        "002-emoji-transcription", "transcription.csv")
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            cps = [int(tok, 16) for tok in row["codepoints_hex"].split()]
            rows.append((int(row["index"]), row["arm"].strip(), cps,
                         row["name"]))
    rows.sort()
    assert len(rows) == 256
    assert [r[0] for r in rows] == list(range(1, 257))
    return rows


ROWS = load_rows()
BY_POS = dict((r[0], r) for r in ROWS)
ARM_A_POS = [r[0] for r in ROWS if r[1] == "A"]
CP_LEN = dict((r[0], len(r[2])) for r in ROWS)


def low_bytes_of(positions):
    out = []
    for pos in positions:
        for cp in BY_POS[pos][2]:
            out.append(cp & 0xFF)
    return bytes(out)


def tone_of(cps):
    for cp in cps:
        if 0x1F3FB <= cp <= 0x1F3FF:
            return cp - 0x1F3FA
    return 0


def exact_z():
    # Seat 116 proven text: joins=1222 trail=0 over the four wap2
    # join sites, rebuilt from oracle.SIGNED_TEXT at the same
    # evidenced markers seats 116/127/130 used, asserted to recover
    # the target pubkey. The text is fixed before any simulation.
    base = oracle.SIGNED_TEXT
    assert base.count("would allow online ") == 1
    i = base.index("would allow online ")
    p0 = base[:i + len("would allow online")]
    rest = base[i + len("would allow online "):]
    assert rest.count("minimal structure. ") == 1
    j = rest.index("minimal structure. ")
    p1 = rest[:j + len("minimal structure.")]
    rest2 = rest[j + len("minimal structure. "):]
    assert rest2.startswith(SEP + " ")
    rest3 = rest2[len(SEP) + 1:]
    assert rest3.count("since 2022 ") == 1
    k = rest3.index("since 2022 ")
    head = rest3[:k + len("since 2022")]
    tail = rest3[k + len("since 2022 "):]
    text = p0 + "\n" + p1 + "\n\n" + SEP + "\n\n" + head + "\n\n" + tail
    assert " ".join(text.split()) == base
    assert oracle.recover_pubkey(text) == oracle.TARGET_PUBKEY
    return oracle.message_z(text)


def anchors(z):
    assert HEADER == 39
    assert bytes(S_BYTES).hex() == "5b890b292ba1abd9b1"
    assert all(b % 2 == 1 for b in S_BYTES)
    assert len(set(S_BYTES)) == 9
    assert SEL == [11, 41, 43, 91, 137, 161, 171, 177, 217]
    assert ARM_A_POS == list(range(1, 256, 2))
    assert len(REST_POS) == 119
    assert all(BY_POS[p][1] == "A" for p in SEL)
    assert low_bytes_of(SEL) == H_BODY
    h_point = oracle.decompress(bytes([3]) + H_BODY)
    assert oracle.compress(h_point) == bytes([3]) + H_BODY
    assert oracle.compress(oracle.mul_jac(1)) == bytes.fromhex(
        "0279be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815"
        "b16f81798")
    print("anchor_ok=True sel=" + ",".join(str(p) for p in SEL) +
          " obs_s_bits=" + str(S_REAL.bit_length()) +
          " obs_header=" + str(HEADER) +
          " obs_r_bits=" + str(R_REAL.bit_length()) +
          " obs_q_prefix=" + format(oracle.TARGET_PUBKEY[0], "02x") +
          " obs_h_prefix=03 z=" + format(z, "064x"))


def oncurve_prefix03(body):
    x = int.from_bytes(body, "big")
    if x >= P:
        return (False, False)
    y2 = (pow(x, 3, P) + 7) % P
    if pow(y2, (P - 1) // 2, P) != 1:
        return (False, False)
    y = pow(y2, (P + 1) // 4, P)
    return (True, (y & 1) == 1)


def check_subset(positions):
    total = 0
    for pos in positions:
        total += CP_LEN[pos]
    if total != 32:
        return (False, False, False)
    on_curve, prefix03 = oncurve_prefix03(
        low_bytes_of(sorted(positions)))
    return (True, on_curve, prefix03)


def s_shape_match(value):
    """Observed s shape: 9 significant bytes, all odd, distinct."""
    if value.bit_length() <= 64 or value.bit_length() > 72:
        return False
    raw = value.to_bytes(9, "big")
    return all(b % 2 == 1 for b in raw) and len(set(raw)) == 9


def collect_subsets(target, cap, seed):
    """Accepted arm-A subsets: 9 distinct positions, len32, on-curve.

    Returns (trials, [(sample_order_tuple, prefix03)]). Realised
    counts are printed by the caller, never asserted: acceptance is
    a simulated rate, not a construction invariant.
    """
    rng = random.Random(seed)
    accepted = []
    trials = 0
    while len(accepted) < target and trials < cap:
        trials += 1
        sample = rng.sample(ARM_A_POS, 9)
        len32, on_curve, prefix03 = check_subset(sample)
        if len32 and on_curve:
            accepted.append((tuple(sample), prefix03))
    return trials, accepted


def rest_first32(sample):
    rest = [p for p in ARM_A_POS if p not in sample]
    return int.from_bytes(low_bytes_of(rest)[:32], "big") % N


def order_o1_k_first(accepted, z, seed):
    """k from image (or uniform control), s from subset, solve d."""
    rng = random.Random(seed)
    first = None
    for source in ("rest_first32", "uniform"):
        done = 0
        degenerate = 0
        verified = 0
        header39 = 0
        r_wide = 0
        q_prefix03 = 0
        d_bits = 0
        k_distinct = 0
        k_zero_bytes = 0
        for sample, _p03 in accepted:
            if source == "rest_first32":
                k = rest_first32(sample)
            else:
                k = rng.getrandbits(256) % (N - 1) + 1
            s_int = int.from_bytes(bytes(sample), "big")
            if k == 0:
                degenerate += 1
                continue
            r_point = oracle.mul_jac(k)
            r_sim = r_point[0] % N
            if r_sim == 0:
                degenerate += 1
                continue
            d = (s_int * k - z) * oracle.inv(r_sim, N) % N
            if d == 0:
                degenerate += 1
                continue
            done += 1
            if (z + r_sim * d) % N == s_int * k % N:
                verified += 1
            if (r_point[1] & 1) == 0 and r_point[0] < N:
                header39 += 1
            if r_sim.bit_length() >= 255:
                r_wide += 1
            q_point = oracle.mul_jac(d)
            if q_point is not None and (q_point[1] & 1) == 1:
                q_prefix03 += 1
            d_bits += d.bit_length()
            k_raw = k.to_bytes(32, "big")
            k_distinct += len(set(k_raw))
            k_zero_bytes += k_raw.count(0)
            if first is None and source == "rest_first32":
                first = (k, s_int, r_sim, d)
        assert verified == done
        print("order=O1_k_first source=" + source +
              " attempts=" + str(len(accepted)) +
              " done=" + str(done) +
              " degenerate=" + str(degenerate) +
              " algebra_verified=" + str(verified) +
              " header39_rate=" +
              (format(header39 / done, ".4f") if done else "na") +
              " r_wide_rate=" +
              (format(r_wide / done, ".4f") if done else "na") +
              " q_prefix03_rate=" +
              (format(q_prefix03 / done, ".4f") if done else "na") +
              " d_bits_mean=" +
              (format(d_bits / done, ".1f") if done else "na") +
              " k_distinct_bytes_mean=" +
              (format(k_distinct / done, ".2f") if done else "na") +
              " k_zero_bytes_mean=" +
              (format(k_zero_bytes / done, ".3f") if done else "na"))
    return first


def order_o2_d_first(accepted, z, seed):
    """d from image, k chosen independently, s computed."""
    rng = random.Random(seed)
    done = 0
    tiny72 = 0
    shape = 0
    s_bits = 0
    for sample, _p03 in accepted:
        d = rest_first32(sample)
        k = rng.getrandbits(256) % (N - 1) + 1
        if d == 0:
            continue
        r_sim = oracle.mul_jac(k)[0] % N
        s_int = (z + r_sim * d) * oracle.inv(k, N) % N
        done += 1
        s_bits += s_int.bit_length()
        if s_int < (1 << 72):
            tiny72 += 1
        if s_shape_match(s_int):
            shape += 1
    print("order=O2_d_first attempts=" + str(len(accepted)) +
          " done=" + str(done) +
          " s_bits_mean=" +
          (format(s_bits / done, ".1f") if done else "na") +
          " s_tiny72=" + str(tiny72) +
          " s_shape_match=" + str(shape) +
          " analytic_log10_tries_tiny72=55.4" +
          " analytic_note=size_alone_2^-184_before_odd_distinct")


def order_o3_d_s_fixed_point(accepted, z, seed, iterations):
    """d from image, s from subset, k by circular fixed-point."""
    rng = random.Random(seed)
    starts = 0
    converged = 0
    steps = 0
    for sample, _p03 in accepted:
        d = rest_first32(sample)
        s_int = int.from_bytes(bytes(sample), "big")
        if d == 0:
            continue
        starts += 1
        k = rng.getrandbits(256) % (N - 1) + 1
        prev_r = None
        for _step in range(iterations):
            steps += 1
            r_sim = oracle.mul_jac(k)[0] % N
            if prev_r is not None and r_sim == prev_r:
                converged += 1
                break
            prev_r = r_sim
            k = (z + r_sim * d) * oracle.inv(s_int, N) % N
            if k == 0:
                break
    print("order=O3_d_s_fixed_point starts=" + str(starts) +
          " iterations_cap=" + str(iterations) +
          " steps=" + str(steps) +
          " converged=" + str(converged) +
          " analytic_note=each_step_is_a_2^-256_fixed_point_roll")


def order_o4_text_last(first, z, seed):
    """Hold one O1 construction fixed, vary z, recompute s."""
    if first is None:
        print("order=O4_text_last skipped=no_o1_construction")
        return
    k, _s_int, r_sim, d = first
    inv_k = oracle.inv(k, N)
    rd = r_sim * d % N
    layout_total = 0
    layout_tiny = 0
    layout_shape = 0
    for _name, text in oracle.layout_variants():
        z_var = oracle.message_z(text)
        s_var = (z_var + rd) * inv_k % N
        layout_total += 1
        if s_var < (1 << 72):
            layout_tiny += 1
        if s_shape_match(s_var):
            layout_shape += 1
    assert layout_total == 8192
    rng = random.Random(seed)
    synth_total = 8192
    synth_tiny = 0
    synth_shape = 0
    for _i in range(synth_total):
        z_var = rng.getrandbits(256) % N
        s_var = (z_var + rd) * inv_k % N
        if s_var < (1 << 72):
            synth_tiny += 1
        if s_shape_match(s_var):
            synth_shape += 1
    print("order=O4_text_last layout_variants=" + str(layout_total) +
          " layout_s_tiny72=" + str(layout_tiny) +
          " layout_s_shape_match=" + str(layout_shape) +
          " synthetic_z=" + str(synth_total) +
          " synthetic_s_tiny72=" + str(synth_tiny) +
          " synthetic_s_shape_match=" + str(synth_shape) +
          " exact_z_fixed_first=True")


RANKING = [
    (1, "rest_tone_second_windows", "pool remainder, omitted streams",
     "recoverable", "survives_127_omitted_tone_second",
     "tested_this_seat"),
    (2, "rest_fold_stride_assemblies", "pool remainder subsequence",
     "recoverable", "survives_127_named_residual",
     "tested_this_seat"),
    (3, "rest_segment_reorderings", "segments between selected",
     "recoverable", "survives_no_seat_generated",
     "tested_this_seat"),
    (4, "sel9_armA_shifts_18_to_64", "selected list shifted in pool",
     "recoverable", "survives_127_named_residual_weaker",
     "tested_this_seat"),
    (5, "rest_circular_windows_6_streams", "pool remainder",
     "recoverable", "dead_127", "not_retested"),
    (6, "sel9_armA_shifts_within_16", "selected list shifted",
     "recoverable", "dead_127", "not_retested"),
    (7, "complement247_armB_mirror", "other glyphs",
     "recoverable", "dead_014_030_032", "not_retested"),
    (8, "sel9_H_transforms_full_armA", "H body and whole arm",
     "recoverable", "dead_021_013_023", "not_retested"),
    (9, "rng_state_rejected_draws", "rejection path",
     "unrecoverable_from_artifacts", "seed_forms_dead_082",
     "ranked_low_by_recoverability"),
    (10, "text_second_channel", "signed text, png, pgp, coin",
     "recoverable", "text_assigned_exact_z_116_channel_gated",
     "not_retested"),
]


def rest_streams():
    streams = []
    streams.append(("all_low", low_bytes_of(REST_POS)))
    streams.append(("base_low", bytes(
        BY_POS[p][2][0] & 0xFF for p in REST_POS)))
    streams.append(("last_low", bytes(
        BY_POS[p][2][-1] & 0xFF for p in REST_POS)))
    streams.append(("mid_byte", bytes(
        (BY_POS[p][2][0] >> 8) & 0xFF for p in REST_POS)))
    streams.append(("high_byte", bytes(
        (BY_POS[p][2][0] >> 16) & 0xFF for p in REST_POS)))
    streams.append(("cp_count", bytes(CP_LEN[p] for p in REST_POS)))
    streams.append(("tone_byte", bytes(
        tone_of(BY_POS[p][2]) for p in REST_POS)))
    streams.append(("second_low", bytes(
        (BY_POS[p][2][1] & 0xFF) if len(BY_POS[p][2]) > 1 else 0
        for p in REST_POS)))
    assert len(streams[0][1]) == 384
    for _name, stream in streams[1:]:
        assert len(stream) == 119
    return streams


def fold32(stream, op):
    # Block fold: contiguous 32-byte blocks folded slot-wise,
    # byte i into slot i % 32.
    acc = [0] * 32
    seen = [False] * 32
    for i, b in enumerate(stream):
        slot = i % 32
        block = i // 32
        if op == "xor":
            acc[slot] ^= b
        elif op == "add":
            acc[slot] = (acc[slot] + b) & 0xFF
        else:
            if not seen[slot]:
                acc[slot] = b
                seen[slot] = True
            elif block % 2 == 1:
                acc[slot] = (acc[slot] - b) & 0xFF
            else:
                acc[slot] = (acc[slot] + b) & 0xFF
    return bytes(acc)


def fold32_stride(stream, op):
    # Stride fold: byte i folds into slot i//ceil(len/32) is not
    # used; instead the stream is read in 32 interleaved lanes
    # lane j = stream[j::32] folded per lane. That is exactly the
    # block fold above, so the distinct second mode folds lanes
    # of width len//32: slot = i // lane_width capped at 31.
    lane = max(1, len(stream) // 32)
    acc = [0] * 32
    seen = [False] * 32
    for i, b in enumerate(stream):
        slot = min(31, i // lane)
        if op == "xor":
            acc[slot] ^= b
        elif op == "add":
            acc[slot] = (acc[slot] + b) & 0xFF
        else:
            if not seen[slot]:
                acc[slot] = b
                seen[slot] = True
            else:
                acc[slot] = (acc[slot] - b) & 0xFF
    return bytes(acc)


def tile32(data):
    out = bytearray()
    while len(out) < 32:
        out.extend(data)
    return bytes(out[:32])


GENERATED = {}
SEEN = set()
HITS = []
R_POINT = oracle.decompress(bytes([2]) + R_REAL.to_bytes(32, "big"))
Q_POINT = oracle.decompress(oracle.TARGET_PUBKEY)


def offer(family, scalar):
    GENERATED[family] = GENERATED.get(family, 0) + 1
    value = scalar % N
    if value == 0 or value in SEEN:
        return
    SEEN.add(value)
    point_g = oracle.mul_jac(value)
    if point_g is not None and point_g[0] % N == R_REAL:
        HITS.append((family, "k"))
        print("HIT family=" + family + " role=k")
    if point_g is not None and \
            oracle.compress(point_g) == oracle.TARGET_PUBKEY:
        HITS.append((family, "d"))
        print("HIT family=" + family + " role=d")
    point_r = oracle.mul_jac(value, R_POINT)
    if point_r == Q_POINT:
        HITS.append((family, "c"))
        print("HIT family=" + family + " role=c")


def offer_bytes(family, data):
    assert len(data) == 32
    offer(family, int.from_bytes(data, "big"))
    offer(family, int.from_bytes(data, "little"))


def family_tone_second_windows(streams):
    # Circular 32-byte windows of the two rest streams seat 127
    # omitted. Generated = 2 streams x 119 starts x 2 byte orders.
    for name, stream in streams:
        if name not in ("tone_byte", "second_low"):
            continue
        doubled = stream + stream[:31]
        for start in range(len(stream)):
            offer_bytes("rest_window_" + name,
                        doubled[start:start + 32])


def family_rest_fold(streams):
    # Block and lane folds, xor/add/alt_sub, all eight rest
    # streams. Generated = 8 x 2 modes x 3 ops x 2 byte orders.
    # Plus s-derived rotations of the canonical fold bases
    # (all_low/base_low/tone_byte/second_low, both modes, xor/add):
    # 16 bases x 6 rotations x 2 byte orders.
    rotations = sorted(set([b % 32 for b in S_BYTES] +
                           [9, sum(S_BYTES) % 32]))
    assert rotations == [9, 11, 13, 17, 27, 29]
    for name, stream in streams:
        for op in ("xor", "add", "alt_sub"):
            offer_bytes("rest_fold_block_" + op,
                        fold32(stream, op))
            offer_bytes("rest_fold_lane_" + op,
                        fold32_stride(stream, op))
        if name in ("all_low", "base_low", "tone_byte",
                    "second_low"):
            for op in ("xor", "add"):
                for base in (fold32(stream, op),
                             fold32_stride(stream, op)):
                    doubled = base + base
                    for rot in rotations:
                        offer_bytes("rest_fold_rotate",
                                    doubled[rot:rot + 32])


def family_rest_stride(streams):
    # Strided picks over the rest subsequence: six streams, the
    # seat-023 stride grid, starts at 0 and at the first rest glyph
    # after each selected position (41 and 43 share theirs, so 9
    # distinct starts). Generated = 6 x 10 x 9 x 2 byte orders.
    starts = [0]
    for pos in SEL:
        nxt = pos + 2
        while nxt in SEL:
            nxt += 2
        starts.append(REST_POS.index(nxt))
    starts = sorted(set(starts))
    assert len(starts) == 9
    strides = [2, 3, 4, 5, 7, 8, 9, 11, 13, 15]
    for name, stream in streams:
        if name in ("high_byte", "cp_count"):
            continue
        length = len(stream)
        for stride in strides:
            for start in starts:
                data = bytes(stream[(start + t * stride) % length]
                             for t in range(32))
                offer_bytes("rest_stride_" + name, data)


def family_segment_reorder(streams):
    # Rest glyphs split into the 10 segments between selected
    # positions, segments reordered five script-plausible ways,
    # five streams, first/last-32 and xor/add block folds.
    # Generated = 5 orderings x 5 streams x 4 forms x 2 orders.
    segments = []
    current = []
    for pos in ARM_A_POS:
        if pos in SEL:
            segments.append(current)
            current = []
        else:
            current.append(pos)
    segments.append(current)
    assert len(segments) == 10
    assert sum(len(seg) for seg in segments) == 119
    s_order = [0] + [SEL.index(b) + 1 for b in S_BYTES]
    orderings = [
        ("reverse_segments", list(range(9, -1, -1))),
        ("s_order_segments", s_order),
        ("reverse_s_order_segments",
         [0] + [SEL.index(b) + 1 for b in reversed(S_BYTES)]),
        ("gap_desc", sorted(range(10),
                            key=lambda i: -len(segments[i]))),
        ("gap_asc", sorted(range(10),
                           key=lambda i: len(segments[i]))),
    ]
    stream_map = dict(streams)
    for order_name, order in orderings:
        assert sorted(order) == list(range(10))
        positions = []
        for idx in order:
            positions.extend(segments[idx])
        assert len(positions) == 119
        seg_streams = [
            ("all_low", low_bytes_of(positions)),
            ("base_low", bytes(BY_POS[p][2][0] & 0xFF
                               for p in positions)),
            ("last_low", bytes(BY_POS[p][2][-1] & 0xFF
                               for p in positions)),
            ("tone_byte", bytes(tone_of(BY_POS[p][2])
                                for p in positions)),
            ("second_low", bytes(
                (BY_POS[p][2][1] & 0xFF)
                if len(BY_POS[p][2]) > 1 else 0
                for p in positions)),
        ]
        assert stream_map["all_low"] is not None
        for stream_name, stream in seg_streams:
            forms = [
                ("first32", stream[:32].ljust(32, b"\x00")),
                ("last32", stream[-32:].rjust(32, b"\x00")),
                ("fold_xor", fold32(stream, "xor")),
                ("fold_add", fold32(stream, "add")),
            ]
            for form_name, data in forms:
                offer_bytes("segment_" + order_name + "_" +
                            stream_name + "_" + form_name, data)


def family_large_shifts():
    # All-nine arm-A shifts beyond seat 127's +-16, to +-64:
    # 48 shifts x 2 readings x 2 forms x 2 byte orders.
    shifts = [s for s in range(-64, 65, 2) if abs(s) > 16]
    assert len(shifts) == 48
    for shift in shifts:
        for order_name, base_order in (("asc", SEL),
                                       ("sorder", S_BYTES)):
            positions = [((p + shift - 1) % 256) + 1
                         for p in base_order]
            all_low = low_bytes_of(positions)
            forms = [
                ("all_low_first32",
                 all_low[:32].ljust(32, b"\x00")),
                ("base_tiled", tile32(bytes(
                    BY_POS[p][2][0] & 0xFF for p in positions))),
            ]
            for form_name, data in forms:
                offer_bytes("sel9_largeshift_" + order_name + "_" +
                            form_name, data)


def main():
    started = time.time()
    z = exact_z()
    anchors(z)
    print("seeds=132001,132002,132003,132004,132005")

    trials, accepted = collect_subsets(150, 200000, 132001)
    prefix03 = sum(1 for _s, p03 in accepted if p03)
    print("subsets trials=" + str(trials) +
          " accepted=" + str(len(accepted)) +
          " accept_rate=" +
          (format(len(accepted) / trials, ".5f") if trials else "na") +
          " expected_tries=" +
          (format(trials / len(accepted), ".2f")
           if accepted else "na") +
          " prefix03_rate=" +
          (format(prefix03 / len(accepted), ".4f")
           if accepted else "na"))

    first = order_o1_k_first(accepted, z, 132002)
    order_o2_d_first(accepted, z, 132003)
    order_o3_d_s_fixed_point(accepted[:75], z, 132004, 4)
    order_o4_text_last(first, z, 132005)

    for rank, place, variable, recoverable, dead_status, action \
            in RANKING:
        print("elsewhere_rank=" + str(rank) + " place=" + place +
              " script_variable=" + variable +
              " recoverability=" + recoverable +
              " dead_list=" + dead_status + " action=" + action)
    assert len(RANKING) == 10

    streams = rest_streams()
    family_tone_second_windows(streams)
    family_rest_fold(streams)
    family_rest_stride(streams)
    family_segment_reorder(streams)
    family_large_shifts()

    window_generated = 2 * 119 * 2
    fold_generated = 8 * 2 * 3 * 2 + 16 * 6 * 2
    stride_generated = 6 * 10 * 9 * 2
    segment_generated = 5 * 5 * 4 * 2
    shift_generated = 48 * 2 * 2 * 2
    generated_total = sum(GENERATED.values())
    assert generated_total == (window_generated + fold_generated +
                               stride_generated + segment_generated +
                               shift_generated)
    assert generated_total == 2428
    for family in sorted(GENERATED):
        print("family=" + family +
              " generated=" + str(GENERATED[family]))
    print("generated=" + str(generated_total) +
          " window_generated=" + str(window_generated) +
          " fold_generated=" + str(fold_generated) +
          " stride_generated=" + str(stride_generated) +
          " segment_generated=" + str(segment_generated) +
          " shift_generated=" + str(shift_generated) +
          " unique=" + str(len(SEEN)) +
          " oracle_muls=" + str(2 * len(SEEN)) +
          " hits=" + str(len(HITS)) +
          " sim_subsets=" + str(len(accepted)) +
          " elapsed_s=" + format(time.time() - started, ".2f"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
