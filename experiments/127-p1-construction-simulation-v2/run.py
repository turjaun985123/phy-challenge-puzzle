#!/usr/bin/env python3
"""Seat 127 (Batch 13): P1 construction simulation v2, known z.

P1 (seat 030): author samples 9 distinct arm-A positions until the
selected glyphs' codepoint low bytes total 32 and land on-curve
(H = checkpoint), sampled order becomes the s byte order, k is
assembled elsewhere, tiny s is chosen, d is solved from k and z.
Seat 116 recovered the exact signed text (joins=1222, trail=0), so
z is now known and the d-solve is replayed exactly here.

This seat simulates subset-rejection author scripts under seeded
RNG only, with exact trial counts: pool variants (arm A / 1..255 /
1..256 / arm A with replacement), acceptance variants (len32 only /
len32+on-curve / +prefix03), s-order rules applied to the same
accepted subsets (sample order / sorted / bucket-stable partial
sorts), a local-repair script (replace one position until accept)
and a sequential length-budget script. Fingerprints measured per
variant: acceptance cost (H cost), all-odd s rate, distinct rate,
prefix-03 rate, sorted rate, inversion count vs the observed s,
and sel9 spacing (span, min/max internal gap) vs observed.
Simulation outcomes are printed, never asserted; only construction
counts (trial totals, generated candidate counts, algebra checks)
are asserted.

Elsewhere ranking: the simulation's structural lesson is that the
rejection path and RNG state are invisible in the published
artifacts, so a solvable puzzle's k must be a deterministic
function of published data. Script-plausible elsewhere locations
are ranked by recoverability, in-script variable proximity and
dead-list survival. The top surviving location the simulation
names -- the non-selected remainder of the arm-A pool the author
sampled from (119 glyphs), plus all-nine arm-A neighbour shifts of
sel9 -- is tested here as bounded extraction families, each unique
candidate checked as k, d and c. A hit prints HIT + family + role
only, never a scalar, never a WIF. Deterministic, pure stdlib,
exit 0. No local execution was performed while writing this seat
(CI-only law).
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


def exact_z():
    # Seat 116 proven text: joins=1222 trail=0 over the four wap2
    # join sites (joiners space / LF / blank line / CRLF blank line,
    # indexed 0..3), so site joins are LF, blank, blank, blank and
    # there is no trailing character. Rebuilt from oracle.SIGNED_TEXT
    # at the same evidenced markers seat 116 used.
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


def inversions(seq):
    inv = 0
    for a in range(len(seq)):
        for b in range(a + 1, len(seq)):
            if seq[a] > seq[b]:
                inv += 1
    return inv


def spacing(seq_sorted):
    gaps = [seq_sorted[i + 1] - seq_sorted[i]
            for i in range(len(seq_sorted) - 1)]
    return (seq_sorted[-1] - seq_sorted[0], min(gaps), max(gaps))


OBS_INV = inversions(S_BYTES)
OBS_SPAN, OBS_MIN_GAP, OBS_MAX_GAP = spacing(SEL)


def anchors(z):
    assert HEADER == 39
    assert bytes(S_BYTES).hex() == "5b890b292ba1abd9b1"
    assert all(b % 2 == 1 for b in S_BYTES)
    assert len(set(S_BYTES)) == 9
    assert SEL == [11, 41, 43, 91, 137, 161, 171, 177, 217]
    assert ARM_A_POS == list(range(1, 256, 2))
    assert all(BY_POS[p][1] == "A" for p in SEL)
    assert low_bytes_of(SEL) == H_BODY
    h_point = oracle.decompress(bytes([3]) + H_BODY)
    assert oracle.compress(h_point) == bytes([3]) + H_BODY
    assert oracle.compress(oracle.mul_jac(1)) == bytes.fromhex(
        "0279be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815"
        "b16f81798")
    print("anchor_ok=True sel=" + ",".join(str(p) for p in SEL) +
          " obs_inversions=" + str(OBS_INV) +
          " obs_span=" + str(OBS_SPAN) +
          " obs_min_gap=" + str(OBS_MIN_GAP) +
          " obs_max_gap=" + str(OBS_MAX_GAP) +
          " z=" + format(z, "064x"))


def oncurve_prefix03(body):
    """(on_curve, prefix03) for a 32-byte body read as x."""
    x = int.from_bytes(body, "big")
    if x >= P:
        return (False, False)
    y2 = (pow(x, 3, P) + 7) % P
    if pow(y2, (P - 1) // 2, P) != 1:
        return (False, False)
    y = pow(y2, (P + 1) // 4, P)
    return (True, (y & 1) == 1)


def check_subset(positions):
    """(len32, on_curve, prefix03) reading ascending positions."""
    total = 0
    for pos in positions:
        total += CP_LEN[pos]
    if total != 32:
        return (False, False, False)
    on_curve, prefix03 = oncurve_prefix03(
        low_bytes_of(sorted(positions)))
    return (True, on_curve, prefix03)


def fingerprint(name, trials, records):
    """records: list of (s_order_tuple, prefix03_bool). Printed only."""
    acc = len(records)
    if acc == 0:
        print("sim variant=" + name + " trials=" + str(trials) +
              " accepted=0")
        return
    all_odd = 0
    distinct = 0
    prefix03 = 0
    sorted_ct = 0
    inv_le_obs = 0
    min_gap_le_obs = 0
    max_gap_ge_obs = 0
    span_le_obs = 0
    inv_sum = 0
    span_sum = 0
    min_gap_sum = 0
    max_gap_sum = 0
    contains_256 = 0
    for seq, p03 in records:
        if all(p % 2 == 1 for p in seq):
            all_odd += 1
        if len(set(seq)) == 9:
            distinct += 1
        if p03:
            prefix03 += 1
        if list(seq) == sorted(seq):
            sorted_ct += 1
        inv = inversions(seq)
        inv_sum += inv
        if inv <= OBS_INV:
            inv_le_obs += 1
        span, min_gap, max_gap = spacing(sorted(seq))
        span_sum += span
        min_gap_sum += min_gap
        max_gap_sum += max_gap
        if min_gap <= OBS_MIN_GAP:
            min_gap_le_obs += 1
        if max_gap >= OBS_MAX_GAP:
            max_gap_ge_obs += 1
        if span <= OBS_SPAN:
            span_le_obs += 1
        if 256 in seq:
            contains_256 += 1
    print("sim variant=" + name +
          " trials=" + str(trials) +
          " accepted=" + str(acc) +
          " accept_rate=" + format(acc / trials, ".5f") +
          " expected_tries=" + format(trials / acc, ".2f") +
          " all_odd_rate=" + format(all_odd / acc, ".4f") +
          " distinct_rate=" + format(distinct / acc, ".4f") +
          " prefix03_rate=" + format(prefix03 / acc, ".4f") +
          " sorted_rate=" + format(sorted_ct / acc, ".4f") +
          " inv_mean=" + format(inv_sum / acc, ".2f") +
          " inv_le_obs_rate=" + format(inv_le_obs / acc, ".4f") +
          " span_mean=" + format(span_sum / acc, ".1f") +
          " span_le_obs_rate=" + format(span_le_obs / acc, ".4f") +
          " min_gap_mean=" + format(min_gap_sum / acc, ".2f") +
          " min_gap_le_obs_rate=" +
          format(min_gap_le_obs / acc, ".4f") +
          " max_gap_mean=" + format(max_gap_sum / acc, ".1f") +
          " max_gap_ge_obs_rate=" +
          format(max_gap_ge_obs / acc, ".4f") +
          " contains_256=" + str(contains_256))


def simulate_pool(name, pool, trials, seed, with_replacement):
    rng = random.Random(seed)
    len32_records = []
    accepted = []
    for _ in range(trials):
        if with_replacement:
            sample = [rng.choice(pool) for _i in range(9)]
        else:
            sample = rng.sample(pool, 9)
        len32, on_curve, prefix03 = check_subset(sample)
        if len32:
            len32_records.append((tuple(sample), prefix03))
            if on_curve:
                accepted.append((tuple(sample), prefix03))
    print("sim_pool name=" + name + " seed=" + str(seed) +
          " trials=" + str(trials) +
          " len32=" + str(len(len32_records)) +
          " len32_rate=" + format(len(len32_records) / trials, ".5f") +
          " accepted=" + str(len(accepted)))
    return len32_records, accepted


def bucket_order(seq, bucket):
    out = []
    top = max(seq) // bucket + 1
    for b in range(top):
        for pos in seq:
            if pos // bucket == b:
                out.append(pos)
    return tuple(out)


def simulate_local_repair(starts, seed, cap):
    rng = random.Random(seed)
    completed = []
    total_replacements = 0
    capped = 0
    for _ in range(starts):
        state = rng.sample(ARM_A_POS, 9)
        replacements = 0
        while True:
            len32, on_curve, prefix03 = check_subset(state)
            if len32 and on_curve:
                completed.append((tuple(state), prefix03))
                break
            if replacements >= cap:
                capped += 1
                break
            idx = rng.randrange(9)
            rest = [p for p in ARM_A_POS if p not in state]
            state[idx] = rng.choice(rest)
            replacements += 1
        total_replacements += replacements
    print("sim_local_repair seed=" + str(seed) +
          " starts=" + str(starts) + " cap=" + str(cap) +
          " completed=" + str(len(completed)) +
          " capped=" + str(capped) +
          " replacements_total=" + str(total_replacements) +
          " replacements_mean=" +
          format(total_replacements / starts, ".2f"))
    return completed


def simulate_sequential(attempts, seed, draw_cap):
    rng = random.Random(seed)
    accepted = []
    len32_done = 0
    total_draws = 0
    capped = 0
    for _ in range(attempts):
        remaining = list(ARM_A_POS)
        chosen = []
        cum = 0
        draws = 0
        while len(chosen) < 9 and draws < draw_cap:
            pos = rng.choice(remaining)
            draws += 1
            need = CP_LEN[pos]
            if cum + need > 32:
                continue
            if cum + need == 32 and len(chosen) < 8:
                continue
            if cum + need < 32 and len(chosen) == 8:
                continue
            chosen.append(pos)
            remaining.remove(pos)
            cum += need
        total_draws += draws
        if len(chosen) < 9:
            capped += 1
            continue
        len32_done += 1
        _len32, on_curve, prefix03 = check_subset(chosen)
        if on_curve:
            accepted.append((tuple(chosen), prefix03))
    print("sim_sequential seed=" + str(seed) +
          " attempts=" + str(attempts) + " draw_cap=" + str(draw_cap) +
          " draws_total=" + str(total_draws) +
          " capped=" + str(capped) +
          " len32_done=" + str(len32_done) +
          " accepted=" + str(len(accepted)))
    return accepted


def constructions(accepted, z, limit):
    """Replay author algebra with known z on simulated subsets.

    k is taken from the simulated subset's rest-of-arm-A all-low
    stream (first 32 bytes), s from the sampled positions in sample
    order, d solved as (s*k - z) / r. Synthetic scalars are never
    printed; only rates and verification counts.
    """
    done = 0
    verified = 0
    header39 = 0
    r_full_width = 0
    degenerate = 0
    for seq, _p03 in accepted[:limit]:
        rest = [p for p in ARM_A_POS if p not in seq]
        k = int.from_bytes(low_bytes_of(rest)[:32], "big") % N
        s_int = int.from_bytes(bytes(seq), "big")
        if k == 0 or s_int % N == 0:
            degenerate += 1
            continue
        r_point = oracle.mul_jac(k)
        r_sim = r_point[0] % N
        if r_sim == 0:
            degenerate += 1
            continue
        d = (s_int * k - z) * oracle.inv(r_sim, N) % N
        done += 1
        if (r_point[1] & 1) == 0:
            header39 += 1
        if r_sim.bit_length() >= 255:
            r_full_width += 1
        if d != 0 and (z + r_sim * d) % N == s_int * k % N:
            q_point = oracle.mul_jac(d)
            if q_point is not None:
                verified += 1
    print("constructions limit=" + str(limit) +
          " done=" + str(done) +
          " degenerate=" + str(degenerate) +
          " algebra_verified=" + str(verified) +
          " header39_rate=" +
          (format(header39 / done, ".4f") if done else "na") +
          " r_full_width_rate=" +
          (format(r_full_width / done, ".4f") if done else "na"))
    assert verified == done
    return done


RANKING = [
    (1, "rest_of_armA_119", "pool list minus selected",
     "recoverable", "survives_dead_list", "tested_this_seat"),
    (2, "sel9_armA_neighbour_shifts", "selected list shifted in pool",
     "recoverable", "survives_dead_list", "tested_this_seat"),
    (3, "complement247_armB_mirror", "other glyphs",
     "recoverable", "dead_014_030_032", "not_retested"),
    (4, "sel9_H_transforms", "H body",
     "recoverable", "dead_021", "not_retested"),
    (5, "armA_full_assemblies", "whole data arm",
     "recoverable", "dead_013_023", "not_retested"),
    (6, "gaps_lengths_rank", "positions and lengths",
     "recoverable", "dead_037_038_039", "not_retested"),
    (7, "equivalence_class_streams", "class keys",
     "recoverable", "dead_018_053_057_096_110_120", "not_retested"),
    (8, "rng_state_rejected_draws_next_subset", "rejection path",
     "unrecoverable_from_artifacts", "seed_forms_dead_082",
     "ranked_low_by_recoverability"),
    (9, "text_date_headline_params", "signed text",
     "recoverable", "dead_040_065_z_now_known_116", "not_retested"),
    (10, "png_pgp_coin_second_channel", "second channel",
     "recoverable", "dead_or_gated_P6_z_need_dead_116",
     "not_retested"),
]


def rest_streams():
    rest = [p for p in ARM_A_POS if p not in SEL]
    assert len(rest) == 119
    streams = []
    streams.append(("all_low", low_bytes_of(rest)))
    streams.append(("base_low", bytes(
        BY_POS[p][2][0] & 0xFF for p in rest)))
    streams.append(("last_low", bytes(
        BY_POS[p][2][-1] & 0xFF for p in rest)))
    streams.append(("mid_byte", bytes(
        (BY_POS[p][2][0] >> 8) & 0xFF for p in rest)))
    streams.append(("high_byte", bytes(
        (BY_POS[p][2][0] >> 16) & 0xFF for p in rest)))
    streams.append(("cp_count", bytes(CP_LEN[p] for p in rest)))
    return streams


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
    offer(family, int.from_bytes(data, "big"))
    offer(family, int.from_bytes(data, "little"))


def family_rest_of_arm_a():
    # Every circular 32-byte window of each rest-of-arm-A stream,
    # both byte orders. Reversed-stream windows coincide with the
    # little-endian set over circular offsets, so no direction axis.
    for stream_name, stream in rest_streams():
        family = "rest_armA_" + stream_name
        doubled = stream + stream[:31]
        for start in range(len(stream)):
            offer_bytes(family, doubled[start:start + 32])


def family_sel9_shifts():
    # All nine selected positions shifted by the same even offset
    # (staying on arm A, wrapping the 256 ring), ascending and
    # s-order readings, five stream forms, both byte orders.
    shifts = [s for s in range(-16, 17, 2) if s != 0]
    assert len(shifts) == 16
    for shift in shifts:
        for order_name, base_order in (("asc", SEL),
                                       ("sorder", S_BYTES)):
            positions = [((p + shift - 1) % 256) + 1
                         for p in base_order]
            all_low = low_bytes_of(positions)
            forms = [
                ("all_low_first32", all_low[:32].ljust(32, b"\x00")),
                ("all_low_last32", all_low[-32:].rjust(32, b"\x00")),
                ("base_tiled", tile32(bytes(
                    BY_POS[p][2][0] & 0xFF for p in positions))),
                ("last_tiled", tile32(bytes(
                    BY_POS[p][2][-1] & 0xFF for p in positions))),
                ("cp_count_tiled", tile32(bytes(
                    CP_LEN[p] for p in positions))),
            ]
            for form_name, data in forms:
                family = ("sel9_shift_" + order_name + "_" + form_name)
                offer_bytes(family, data)


def main():
    started = time.time()
    z = exact_z()
    anchors(z)

    trials_arm_a = 30000
    trials_all_255 = 30000
    trials_all_256 = 30000
    trials_with_repl = 20000
    repair_starts = 1000
    sequential_attempts = 20000
    sim_trials_total = (trials_arm_a + trials_all_255 +
                        trials_all_256 + trials_with_repl +
                        repair_starts + sequential_attempts)
    assert sim_trials_total == 131000
    print("sim_trials_total=" + str(sim_trials_total) +
          " seeds=127001,127002,127003,127004,127005,127006")

    len32_a, accepted_a = simulate_pool(
        "armA", ARM_A_POS, trials_arm_a, 127001, False)
    fingerprint("armA_sample_order", trials_arm_a, accepted_a)
    fingerprint("armA_len32_only", trials_arm_a, len32_a)
    fingerprint("armA_prefix03", trials_arm_a,
                [rec for rec in accepted_a if rec[1]])
    fingerprint("armA_sorted_s", trials_arm_a,
                [(tuple(sorted(seq)), p03) for seq, p03 in accepted_a])
    for bucket in (32, 64, 128):
        fingerprint("armA_bucket" + str(bucket) + "_s", trials_arm_a,
                    [(bucket_order(seq, bucket), p03)
                     for seq, p03 in accepted_a])

    _len32_255, accepted_255 = simulate_pool(
        "all255", list(range(1, 256)), trials_all_255, 127002, False)
    fingerprint("all255_sample_order", trials_all_255, accepted_255)
    _len32_256, accepted_256 = simulate_pool(
        "all256", list(range(1, 257)), trials_all_256, 127003, False)
    fingerprint("all256_sample_order", trials_all_256, accepted_256)
    _len32_wr, accepted_wr = simulate_pool(
        "armA_with_replacement", ARM_A_POS, trials_with_repl,
        127004, True)
    fingerprint("armA_with_replacement", trials_with_repl, accepted_wr)

    repair_done = simulate_local_repair(repair_starts, 127005, 5000)
    fingerprint("armA_local_repair", repair_starts, repair_done)
    sequential_done = simulate_sequential(
        sequential_attempts, 127006, 200)
    fingerprint("armA_sequential_budget", sequential_attempts,
                sequential_done)

    constructions(accepted_a, z, 200)

    for rank, place, variable, recoverable, dead_status, action \
            in RANKING:
        print("elsewhere_rank=" + str(rank) + " place=" + place +
              " script_variable=" + variable +
              " recoverability=" + recoverable +
              " dead_list=" + dead_status + " action=" + action)
    assert len(RANKING) == 10

    family_rest_of_arm_a()
    family_sel9_shifts()

    rest_generated = 2 * sum(len(stream)
                             for _name, stream in rest_streams())
    shift_generated = 16 * 2 * 5 * 2
    generated_total = sum(GENERATED.values())
    assert generated_total == rest_generated + shift_generated
    assert shift_generated == 320
    for family in sorted(GENERATED):
        print("family=" + family +
              " generated=" + str(GENERATED[family]))
    print("generated=" + str(generated_total) +
          " rest_generated=" + str(rest_generated) +
          " shift_generated=" + str(shift_generated) +
          " unique=" + str(len(SEEN)) +
          " oracle_muls=" + str(2 * len(SEEN)) +
          " hits=" + str(len(HITS)) +
          " sim_trials=" + str(sim_trials_total) +
          " elapsed_s=" + format(time.time() - started, ".2f"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
