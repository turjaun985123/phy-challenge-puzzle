#!/usr/bin/env python3
"""Seat 153 (Batch 16): P1 simulation v4, fingerprint fit.

Seat 150 ranked this seat third in Batch 16: generative author-script
simulation scored against the observed fingerprints (9 odd distinct
s bytes, sel9 all arm A, H body no zero byte, arms 128/128, H length
32 on-curve), elsewhere locations ranked by fingerprint likelihood,
generated=0 scalars. Seat 132 simulated construction ORDERS with
exact z fixed first; seat 143 exhausted the 19 named elsewhere
locations (11,670/9,620, hits=0). This seat simulates competing
generative SCRIPTS for the subset/image itself and asks which
fingerprints actually discriminate between scripts, then ranks
elsewhere locations (143 rows collapsed, plus successor locations)
by a transparent component score.

Scoring rule, fixed before any simulated rate is read: each script
declares its intended rejection set R (what the author loops until).
Fingerprints inside R are design goals, not evidence. Evidence is
the observed fingerprints OUTSIDE R, scored as
log10 P(non-intended observed | accepted), beside the author cost
log10(expected tries) = -log10 P(accepted). The sum is a
description-length style total; cheap fingerprints (prefix 03,
no zero byte, on-curve) are expected to be near-invariant between
"rejected for it" and "got lucky", and the printout shows that
decomposition instead of hiding it in one number.

No oracle candidate grind: generated_scalars=0 and
oracle_candidate_checks=0 by construction. Simulated draws are
counted as sim_trials, separately. Simulated bodies are never
compared with r, Q or the target pubkey, and no simulated byte
string or scalar is printed. The only oracle calls are the proven
anchors (H decompression, generator control, exact-z recovery from
seat 116). Deterministic, pure stdlib, seeded RNG only, no
f-strings. No local execution was performed while writing this seat
(CI-only law); simulated rates are printed, never asserted. Asserts
cover proven invariants and arithmetic identities only.
"""
import csv
import math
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
# Low bytes of the structural codepoints a glyph sequence carries:
# ZWJ U+200D, VS16 U+FE0F, gender signs U+2640/U+2642, skin-tone
# modifiers U+1F3FB..U+1F3FF. A body spelled by glyphs is rich in
# these; a uniform random 32-byte body is not.
STRUCTURAL = set([0x0D, 0x0F, 0x40, 0x42,
                  0xFB, 0xFC, 0xFD, 0xFE, 0xFF])
OBS_STRUCTURAL = sum(1 for b in H_BODY if b in STRUCTURAL)
OBS_RANGE = SEL[-1] - SEL[0]
OBS_MAX = SEL[-1]
GENERATED_SCALARS = 0
ORACLE_CANDIDATE_CHECKS = 0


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
ARM_B_POS = [r[0] for r in ROWS if r[1] == "B"]
ALL_POS = list(range(1, 257))
CP_LEN = dict((r[0], len(r[2])) for r in ROWS)
REST_POS = [p for p in ARM_A_POS if p not in SEL]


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
    # Seat 116 proven text (joins=1222 trail=0), rebuilt from
    # oracle.SIGNED_TEXT at the evidenced markers seats 116/132
    # used, asserted to recover the target pubkey. Anchor only.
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
    assert S_BYTES != SEL
    assert len(ARM_A_POS) == 128 and len(ARM_B_POS) == 128
    assert ARM_A_POS == list(range(1, 256, 2))
    assert ARM_B_POS == list(range(2, 257, 2))
    assert all(BY_POS[p][1] == "A" for p in SEL)
    assert len(REST_POS) == 119
    assert len(H_BODY) == 32
    assert 0 not in H_BODY
    assert low_bytes_of(SEL) == H_BODY
    assert sum(CP_LEN[p] for p in SEL) == 32
    h_point = oracle.decompress(bytes([3]) + H_BODY)
    assert oracle.compress(h_point) == bytes([3]) + H_BODY
    assert oracle.compress(oracle.mul_jac(1)) == bytes.fromhex(
        "0279be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815"
        "b16f81798")
    inversions = 0
    for a in range(9):
        for b in range(a + 1, 9):
            if S_BYTES[a] > S_BYTES[b]:
                inversions += 1
    gaps = [SEL[i + 1] - SEL[i] for i in range(8)]
    print("anchor_ok=True sel=" + ",".join(str(p) for p in SEL) +
          " s_order=" + ",".join(str(p) for p in S_BYTES) +
          " s_inversions=" + str(inversions) +
          " sel_gaps=" + ",".join(str(g) for g in gaps) +
          " obs_range=" + str(OBS_RANGE) +
          " obs_max=" + str(OBS_MAX) +
          " obs_structural_bytes=" + str(OBS_STRUCTURAL) +
          " obs_h_nozero=True obs_h_len=32 obs_h_prefix=03" +
          " arms=128/128 alternating=True z=" + format(z, "064x"))


def pool_stats():
    # Printed actuals only: pool composition is transcription-
    # conditional (seat 131/142 truth not established).
    for label, pool in (("armA", ARM_A_POS), ("armB", ARM_B_POS),
                        ("all", ALL_POS)):
        total_cp = sum(CP_LEN[p] for p in pool)
        body = low_bytes_of(pool)
        structural = sum(1 for b in body if b in STRUCTURAL)
        print("pool=" + label + " glyphs=" + str(len(pool)) +
              " total_codepoints=" + str(total_cp) +
              " mean_cp_len=" + format(total_cp / len(pool), ".4f") +
              " low_bytes=" + str(len(body)) +
              " zero_low_bytes=" + str(body.count(0)) +
              " structural_low_bytes=" + str(structural) +
              " structural_frac=" +
              format(structural / len(body), ".4f"))
    tone_counts = [0] * 6
    for p in ARM_A_POS:
        tone_counts[tone_of(BY_POS[p][2])] += 1
    print("pool=armA tone_counts_0_to_5=" +
          ",".join(str(c) for c in tone_counts))
    return tone_counts


def oncurve_prefix03(body):
    x = int.from_bytes(body, "big")
    if x >= P:
        return (False, False)
    y2 = (pow(x, 3, P) + 7) % P
    if pow(y2, (P - 1) // 2, P) != 1:
        return (False, False)
    y = pow(y2, (P + 1) // 4, P)
    return (True, (y & 1) == 1)


COUNTER_KEYS = [
    "trials", "distinct", "all_arm_a", "all_odd", "unsorted",
    "len32", "len32_oncurve", "len32_oncurve_prefix03",
    "len32_oncurve_nozero", "len32_oncurve_all_arm_a",
    "len32_oncurve_unsorted",
    "accepted_nonintended", "len32_nonintended",
    "accepted_structural_sum", "accepted_structural_ge_obs",
    "accepted_range_ge_obs", "accepted_max_ge_obs",
    "accepted_min_gap_le_2",
]


def new_counter():
    return dict((key, 0) for key in COUNTER_KEYS)


def evaluate(counter, sample, store):
    """Score one simulated 9-draw against the fingerprint vector.

    sample is in sample order (the would-be s byte order). Nothing
    here is compared with r, Q or the target; bodies exist only
    long enough to test length/on-curve/zero/structural counts.
    """
    counter["trials"] += 1
    ordered = sorted(sample)
    distinct = len(set(sample)) == 9
    all_arm_a = all(p % 2 == 1 for p in sample)
    unsorted = list(sample) != ordered
    if distinct:
        counter["distinct"] += 1
    if all_arm_a:
        counter["all_arm_a"] += 1
        counter["all_odd"] += 1
    if unsorted:
        counter["unsorted"] += 1
    total_cp = 0
    for p in sample:
        total_cp += CP_LEN[p]
    if total_cp != 32 or not distinct:
        return
    counter["len32"] += 1
    body = low_bytes_of(ordered)
    assert len(body) == 32
    on_curve, prefix03 = oncurve_prefix03(body)
    nozero = 0 not in body
    if on_curve and prefix03 and nozero and unsorted:
        counter["len32_nonintended"] += 1
    if not on_curve:
        return
    counter["len32_oncurve"] += 1
    if prefix03:
        counter["len32_oncurve_prefix03"] += 1
    if nozero:
        counter["len32_oncurve_nozero"] += 1
    if all_arm_a:
        counter["len32_oncurve_all_arm_a"] += 1
    if unsorted:
        counter["len32_oncurve_unsorted"] += 1
    if prefix03 and nozero and unsorted:
        counter["accepted_nonintended"] += 1
    structural = sum(1 for b in body if b in STRUCTURAL)
    counter["accepted_structural_sum"] += structural
    if structural >= OBS_STRUCTURAL:
        counter["accepted_structural_ge_obs"] += 1
    if ordered[-1] - ordered[0] >= OBS_RANGE:
        counter["accepted_range_ge_obs"] += 1
    if ordered[-1] >= OBS_MAX:
        counter["accepted_max_ge_obs"] += 1
    min_gap = min(ordered[i + 1] - ordered[i] for i in range(8))
    if min_gap <= 2:
        counter["accepted_min_gap_le_2"] += 1
    if store is not None and len(store) < 600:
        store.append(tuple(sample))


def fmt_rate(count, total):
    if total == 0:
        return "na"
    return format(count / total, ".5f")


def log10_rate(count, total):
    if total == 0 or count == 0:
        return None
    return math.log10(count / total)


def fmt_log10(value):
    if value is None:
        return "neg_inf_or_unseen"
    return format(value, ".3f")


def print_dataset(name, counter):
    accepted = counter["len32_oncurve"]
    print("dataset=" + name +
          " sim_trials=" + str(counter["trials"]) +
          " distinct_rate=" + fmt_rate(counter["distinct"],
                                       counter["trials"]) +
          " all_arm_a_rate=" + fmt_rate(counter["all_arm_a"],
                                        counter["trials"]) +
          " unsorted_rate=" + fmt_rate(counter["unsorted"],
                                       counter["trials"]) +
          " len32_rate=" + fmt_rate(counter["len32"],
                                    counter["trials"]) +
          " accept_len32_oncurve_rate=" + fmt_rate(accepted,
                                                   counter["trials"]) +
          " expected_tries=" +
          (format(counter["trials"] / accepted, ".2f")
           if accepted else "na") +
          " cond_prefix03_rate=" +
          fmt_rate(counter["len32_oncurve_prefix03"], accepted) +
          " cond_nozero_rate=" +
          fmt_rate(counter["len32_oncurve_nozero"], accepted) +
          " cond_all_arm_a_rate=" +
          fmt_rate(counter["len32_oncurve_all_arm_a"], accepted) +
          " cond_unsorted_rate=" +
          fmt_rate(counter["len32_oncurve_unsorted"], accepted) +
          " cond_structural_mean=" +
          (format(counter["accepted_structural_sum"] / accepted,
                  ".2f") if accepted else "na") +
          " cond_structural_ge_obs_rate=" +
          fmt_rate(counter["accepted_structural_ge_obs"], accepted) +
          " cond_range_ge_obs_rate=" +
          fmt_rate(counter["accepted_range_ge_obs"], accepted) +
          " cond_max_ge_obs_rate=" +
          fmt_rate(counter["accepted_max_ge_obs"], accepted) +
          " cond_min_gap_le_2_rate=" +
          fmt_rate(counter["accepted_min_gap_le_2"], accepted))


def analytic_lines():
    # Exact arithmetic fingerprints, independent of simulation.
    log_all_arm_a = sum(math.log10((128 - i) / (256 - i))
                        for i in range(9))
    log_uniform_odd = sum(math.log10((128 - i) / (255 - i))
                          for i in range(9))
    log_distinct_repl = sum(math.log10((128 - i) / 128)
                            for i in range(9))
    log_sorted_order = -math.log10(math.factorial(9))
    p_struct = len(STRUCTURAL) / 256
    tail = 0.0
    for i in range(OBS_STRUCTURAL, 33):
        tail += (math.comb(32, i) * (p_struct ** i) *
                 ((1 - p_struct) ** (32 - i)))
    log_struct_tail = math.log10(tail) if tail > 0 else None
    log_comb_256_128 = ((math.lgamma(257) - math.lgamma(129) -
                         math.lgamma(129)) / math.log(10))
    log_exact_128_iid = log_comb_256_128 - 256 * math.log10(2)
    log_alternation_iid = math.log10(2) - 256 * math.log10(2)
    log_alternation_balanced = math.log10(2) - log_comb_256_128
    print("analytic log10_p_all_arm_a_from_256=" +
          format(log_all_arm_a, ".3f") +
          " log10_p_all_odd_uniform_bytes_1_255=" +
          format(log_uniform_odd, ".3f") +
          " log10_p_distinct_with_replacement_128=" +
          format(log_distinct_repl, ".3f") +
          " log10_p_sample_order_equals_sorted=" +
          format(log_sorted_order, ".3f") +
          " structural_set_size=" + str(len(STRUCTURAL)) +
          " log10_p_uniform_body_structural_ge_obs=" +
          fmt_log10(log_struct_tail) +
          " log10_p_uniform_body_nozero=" +
          format(32 * math.log10(255 / 256), ".3f"))
    print("arm_model=iid_coin_per_glyph log10_p_exactly_128_128=" +
          format(log_exact_128_iid, ".3f") +
          " log10_p_perfect_alternation=" +
          format(log_alternation_iid, ".3f"))
    print("arm_model=balanced_random_shuffle" +
          " log10_p_exactly_128_128=0.000" +
          " log10_p_perfect_alternation=" +
          format(log_alternation_balanced, ".3f"))
    print("arm_model=deterministic_interleaved_arms" +
          " log10_p_exactly_128_128=0.000" +
          " log10_p_perfect_alternation=0.000")
    return {
        "all_arm_a": log_all_arm_a,
        "uniform_odd": log_uniform_odd,
        "distinct_repl": log_distinct_repl,
        "structural_tail": log_struct_tail,
    }


def script_scores(counters, analytic):
    """Rank generative scripts by the fixed scoring rule.

    nonintended = log10 P(observed fingerprints outside the
    script's rejection set | accepted); tries = log10 expected
    author tries under the rejection set; total = nonintended -
    tries. Hybrid rows multiply a simulated conditional rate by an
    exact analytic factor where the simulated conjunction is too
    rare to count directly; the assumption (arm/parity roughly
    independent of length/on-curve) is printed with the row and
    checked against the pool256 dataset's own counters.
    """
    a = counters["pool128"]
    b = counters["pool256"]
    f = counters["uniform_bytes"]
    g = counters["with_replacement"]
    cond_a = log10_rate(a["accepted_nonintended"],
                        a["len32_oncurve"])
    tries_a = -log10_rate(a["len32_oncurve"], a["trials"])
    rows = []

    def add(name, intended, nonintended_desc, nonintended, tries,
            basis):
        total = None
        if nonintended is not None and tries is not None:
            total = nonintended - tries
        rows.append((name, intended, nonintended_desc, nonintended,
                     tries, total, basis))

    add("A_canonical_P1_pool128", "len32+oncurve",
        "prefix03+nozero+unsorted", cond_a, tries_a,
        "sim_pool128_conditional")
    add("B_pool256_no_arm_condition", "len32+oncurve",
        "all_arm_a+prefix03+nozero+unsorted",
        (analytic["all_arm_a"] + cond_a
         if cond_a is not None else None),
        -log10_rate(b["len32_oncurve"], b["trials"]),
        "analytic_all_arm_a_x_sim_conditional_independence_assumed")
    add("C_pool256_arm_rejected_for", "len32+oncurve+all_arm_a",
        "prefix03+nozero+unsorted", cond_a,
        (tries_a - analytic["all_arm_a"]
         if tries_a is not None else None),
        "sim_tries_divided_by_analytic_all_arm_a")
    add("D_pool128_len_only", "len32",
        "oncurve+prefix03+nozero+unsorted",
        log10_rate(a["len32_nonintended"], a["len32"]),
        -log10_rate(a["len32"], a["trials"]),
        "sim_pool128_conditional_on_len32")
    len32_log = log10_rate(a["len32"], a["trials"])
    add("E_pool128_pad_or_truncate", "oncurve_of_padded_body",
        "len_exactly32+prefix03+nozero+unsorted",
        (len32_log + cond_a
         if len32_log is not None and cond_a is not None else None),
        math.log10(2),
        "sim_len32_rate_x_sim_conditional;oncurve_tries_analytic_2")
    add("F_uniform_s_bytes_1_255", "len32+oncurve",
        "all_odd+prefix03+nozero+unsorted",
        (analytic["uniform_odd"] + cond_a
         if cond_a is not None else None),
        -log10_rate(f["len32_oncurve"], f["trials"]),
        "analytic_all_odd_x_sim_conditional_independence_assumed")
    add("G_pool128_with_replacement", "len32+oncurve",
        "distinct+prefix03+nozero+unsorted",
        (analytic["distinct_repl"] + cond_a
         if cond_a is not None else None),
        -log10_rate(g["len32_oncurve"], g["trials"]),
        "analytic_distinct_x_sim_conditional")
    add("H_sorted_s_output", "len32+oncurve+sorted_s",
        "unsorted_observed", None, tries_a,
        "deterministic_mismatch_probability_0")
    add("I_contiguous_armA_block", "len32+oncurve",
        "range_ge_obs", None,
        -log10_rate(counters["contiguous"]["len32_oncurve"],
                    counters["contiguous"]["trials"]),
        "deterministic_mismatch_block_range_16")
    add("J_H_random_point_first", "oncurve+prefix03",
        "structural_ge_obs+nozero+spelled_by_9_glyphs",
        (analytic["structural_tail"] +
         32 * math.log10(255 / 256)
         if analytic["structural_tail"] is not None else None),
        math.log10(4),
        "analytic_binomial_tail_x_nozero;spelling_search_not_costed")
    for name, intended, desc, nonintended, tries, total, basis \
            in rows:
        print("script=" + name + " intended_rejection=" + intended +
              " nonintended_observed=" + desc +
              " log10_nonintended=" + fmt_log10(nonintended) +
              " log10_expected_tries=" + fmt_log10(tries) +
              " score_total=" + fmt_log10(total) +
              " basis=" + basis)
    ranked = sorted(
        [r for r in rows if r[5] is not None],
        key=lambda r: -r[5])
    print("script_ranking_by_score=" +
          ">".join(r[0] for r in ranked) +
          " deterministic_mismatch=H_sorted_s_output," +
          "I_contiguous_armA_block")
    return rows


def capacity_lines(tone_counts):
    # Author-controllable capacity upper bounds (independence
    # assumed, labelled): a location whose whole variation space
    # is far below 2^256 cannot carry an unconstrained k, whatever
    # its script proximity. Pool-fixed locations are constants
    # once the image is fixed; capacity is about design freedom
    # before fixing, not entropy available to the solver.
    total = sum(tone_counts)
    entropy = 0.0
    for c in tone_counts:
        if c:
            p = c / total
            entropy -= p * math.log2(p)
    print("capacity armA_tone_entropy_bits_per_glyph=" +
          format(entropy, ".3f") +
          " armA_tone_sequence_upper_bits=" +
          format(entropy * 128, ".1f") +
          " sel9_tone_max_bits=" + format(9 * math.log2(6), ".1f") +
          " sel9_gap_sequence_max_bits=" +
          format(8 * math.log2(256), ".1f") +
          " rest_glyphs=119 H_body_bits=256" +
          " basis=independence_upper_bound_labelled")


def elsewhere_overlay(accepted_samples, tone_counts):
    # Degeneracy overlay on SIMULATED accepted subsets only: would
    # reading k from each location force extra rejection beyond
    # the H loop? Representative byte strings are inspected for
    # zero bytes / length only, never printed, never converted to
    # a scalar, never checked against the oracle.
    rest_zero = 0
    rest_short = 0
    used = 0
    for sample in accepted_samples:
        rest = [p for p in ARM_A_POS if p not in sample]
        stream = low_bytes_of(rest)
        used += 1
        if len(stream) < 32:
            rest_short += 1
        elif 0 in stream[:32]:
            rest_zero += 1
    print("overlay simulated_accepted_used=" + str(used) +
          " rest_first32_contains_zero_rate=" +
          fmt_rate(rest_zero, used) +
          " rest_stream_short_rate=" + fmt_rate(rest_short, used) +
          " note=k_with_zero_byte_is_valid;degeneracy_only_k0_or_ge_n" +
          ";extra_rejection_negligible_for_32byte_locations")
    capacity_lines(tone_counts)


# Elsewhere locations: seat 143's 19 rows collapsed to location
# classes, plus successor locations seat 150's ranking allows this
# seat to name. Components are a labelled heuristic, printed in
# full so the ranking can be re-weighted by the reader:
#   gate        1 recoverable from published data, 0 not (ranked
#               last regardless of score: unsolvable by design)
#   proximity   3 variable held by the subset script (rest, H,
#               sel9), 2 pool/image metadata, 1 separate published
#               artifact, 0 external/unpublished
#   capacity    2 at least 256 author-controllable bits, 1 partial,
#               0 far below 256 (constrained/brute-forceable)
#   dead        0 unnamed successor form, -2 named forms dead but
#               location class open, -4 closed/gated/flavour/
#               retired by a cited seat
#   fingerprint 0 no extra condition, -1 extra rejection/cross-arm/
#               separate encoding step, -2 second planted
#               structure required
ELSEWHERE = [
    # name, gate, proximity, capacity, dead, fingerprint, basis
    ("rest_armA_unnamed_assembly", 1, 3, 2, -2, 0,
     "143_rows1-6_named_forms_dead;pool_remainder_held_by_script"),
    ("H_point_arithmetic_unnamed", 1, 3, 1, -2, 0,
     "051_045_named_forms_dead;H_held;capacity_via_subset_choice"),
    ("whole_armA_metadata_unnamed", 1, 2, 2, -2, 0,
     "tone_class_name_grey_named_forms_dead;pool_metadata_held"),
    ("second_checkpoint_complement", 1, 3, 2, -2, -2,
     "146_candidates_at_null_rate_oracle_dead;second_structure"),
    ("sel9_metadata_only", 1, 3, 0, -2, 0,
     "capacity_far_below_256;sel9_held"),
    ("armB_complement", 1, 2, 2, -4, -1,
     "137_closure;sel9_armA_only_fingerprint"),
    ("png_pixel_grey_channel", 1, 2, 2, -4, -1,
     "129_no_signal_139_no_gate;separate_encoding_step"),
    ("text_headline_date_params", 1, 1, 0, -4, 0,
     "text_assigned_exact_z_116;065_dead;capacity_low"),
    ("pgp_coin_meta_channel", 1, 1, 0, -4, 0,
     "136_flavour_121_meta_retired_139_gated;capacity_low"),
    ("prior_puzzle_constant", 1, 0, 2, -4, -1,
     "145_lane_retired_absent_script_retrieval"),
    ("rng_state_rejected_draws", 0, 3, 2, -4, 0,
     "143_row15_infeasible;no_trace_in_artifacts"),
    ("uniform_k_nowhere_encoded", 0, 0, 2, 0, 0,
     "unsolvable_by_design;recoverability_gate_fails"),
]


def elsewhere_ranking():
    def score(row, w_dead, w_prox):
        name, gate, prox, cap, dead, finger, basis = row
        if gate == 0:
            return None
        return w_prox * prox + cap + w_dead * dead + finger

    for label, w_dead, w_prox in (("base", 1, 1),
                                  ("dead_heavy", 2, 1),
                                  ("proximity_heavy", 1, 2)):
        scored = []
        for row in ELSEWHERE:
            value = score(row, w_dead, w_prox)
            scored.append((row[0], value))
        live = sorted([s for s in scored if s[1] is not None],
                      key=lambda s: -s[1])
        gated = [s[0] for s in scored if s[1] is None]
        print("elsewhere_ranking weighting=" + label +
              " order=" + ">".join(
                  s[0] + "(" + str(s[1]) + ")" for s in live) +
              " gate_failed_last=" + ",".join(gated))
    for row in ELSEWHERE:
        name, gate, prox, cap, dead, finger, basis = row
        print("elsewhere location=" + name +
              " gate=" + str(gate) +
              " proximity=" + str(prox) +
              " capacity=" + str(cap) +
              " dead_penalty=" + str(dead) +
              " fingerprint_cost=" + str(finger) +
              " basis=" + basis)
    assert len(ELSEWHERE) == 12
    assert sum(1 for r in ELSEWHERE if r[1] == 0) == 2


def main():
    started = time.time()
    z = exact_z()
    anchors(z)
    tone_counts = pool_stats()
    print("seeds=153001,153002,153003,153004,153005,153006")
    analytic = analytic_lines()

    counters = {}
    accepted_samples = []

    rng = random.Random(153001)
    counter = new_counter()
    for _i in range(40000):
        evaluate(counter, rng.sample(ARM_A_POS, 9),
                 accepted_samples)
    counters["pool128"] = counter
    print_dataset("pool128_distinct", counter)

    rng = random.Random(153002)
    counter = new_counter()
    for _i in range(40000):
        evaluate(counter, rng.sample(ALL_POS, 9), None)
    counters["pool256"] = counter
    print_dataset("pool256_distinct", counter)

    rng = random.Random(153003)
    counter = new_counter()
    for _i in range(20000):
        evaluate(counter, rng.sample(range(1, 256), 9), None)
    counters["uniform_bytes"] = counter
    print_dataset("uniform_s_bytes_1_255", counter)

    rng = random.Random(153004)
    counter = new_counter()
    for _i in range(20000):
        sample = [rng.choice(ARM_A_POS) for _j in range(9)]
        evaluate(counter, sample, None)
    counters["with_replacement"] = counter
    print_dataset("pool128_with_replacement", counter)

    rng = random.Random(153005)
    counter = new_counter()
    for _i in range(20000):
        start = rng.randrange(0, 120)
        block = ARM_A_POS[start:start + 9]
        assert len(block) == 9
        assert block[-1] - block[0] == 16
        evaluate(counter, block, None)
    counters["contiguous"] = counter
    print_dataset("contiguous_armA_block", counter)

    # Uniform-body control for the structural fingerprint.
    rng = random.Random(153006)
    trials = 20000
    structural_sum = 0
    structural_max = 0
    structural_ge = 0
    nozero = 0
    for _i in range(trials):
        body = rng.getrandbits(256).to_bytes(32, "big")
        count = sum(1 for b in body if b in STRUCTURAL)
        structural_sum += count
        if count > structural_max:
            structural_max = count
        if count >= OBS_STRUCTURAL:
            structural_ge += 1
        if 0 not in body:
            nozero += 1
    print("dataset=uniform_32byte_body sim_trials=" + str(trials) +
          " structural_mean=" + format(structural_sum / trials,
                                       ".3f") +
          " structural_max=" + str(structural_max) +
          " structural_ge_obs_count=" + str(structural_ge) +
          " nozero_rate=" + fmt_rate(nozero, trials))

    script_scores(counters, analytic)
    elsewhere_overlay(accepted_samples, tone_counts)
    elsewhere_ranking()

    sim_trials = sum(c["trials"] for c in counters.values()) + trials
    assert GENERATED_SCALARS == 0
    assert ORACLE_CANDIDATE_CHECKS == 0
    print("generated=" + str(GENERATED_SCALARS) +
          " oracle_candidate_checks=" +
          str(ORACLE_CANDIDATE_CHECKS) +
          " hits=0" +
          " sim_trials=" + str(sim_trials) +
          " sim_datasets=6 scripts_scored=10" +
          " elsewhere_locations=" + str(len(ELSEWHERE)) +
          " elapsed_s=" + format(time.time() - started, ".2f"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
