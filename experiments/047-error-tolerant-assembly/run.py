#!/usr/bin/env python3
"""Seat 047: error-tolerant assembly search (Batch 05).

Seat 022 excluded exactly-one transcription error in the sel9 rows
under 8 assemblies; seat 035 re-ran exact families under whole-
transcription repair policies. Neither searched simultaneous
multi-error neighbourhoods. The author put the community recoloring
at ~97% (seat 002), so if the leading sel9 / arm-A exact forms are
right in shape but the transcription carries several tone/gender
errors at once, every exact-form seat misses by construction.

This seat searches the multi-error neighbourhood directly, with a
meet-in-the-middle (MITM) split that makes the product neighbourhood
cheap:

  For a fixed-length stream assembly, the scalar value is linear in
  the stream bytes. A length-preserving substitution in one row
  therefore changes the scalar by an exact additive delta, and
  simultaneous substitutions in disjoint rows add: scalar(combo) =
  baseline + sum of per-row deltas. Splitting the varying rows into
  two halves, enumerating each half's partial delta points
  (delta * G), and matching left_point == target - baseline_point -
  right_point searches the full product neighbourhood with only
  sum-of-halves point additions. Targets are the d-role point Q
  (target pubkey) and the k-role points with x == r (mod n), i.e.
  the r-match oracle, z-free.

Neighbourhoods (pre-registered in FINDINGS.md; caps asserted):
  - sel9 assemblies (low-byte draw BE/LE, low-byte s-order BE,
    UTF-8 draw/s-order BE): every simultaneous combination of
    tone-state (1-5) and gender-sign / gender-base alternatives in
    the 9 selected rows. 1,875,000 combos per assembly.
  - arm-A / arm-B / full-256 whole-stream assemblies (all-codepoint
    low-byte and UTF-8, BE): simultaneous single-component
    substitutions over the low-confidence / suspect rows only
    (002 confidence below high, plus 017 RGI row 141 and 035 row
    243): tone swaps, gender flips, gender-base swaps, and base
    codepoint +/-1 at named suspect components.

Length-changing errors (tone removal/addition, VS16 or gender
component add/remove, neighbour substitution) are excluded: they
break byte-position linearity and seat 022 already covered them at
exactly-one error. XOR/add fold assemblies (seat 023) are excluded
for the same non-linearity reason.

A direct <=2-error enumeration of the sel9 low-byte draw assembly
adds near-miss scoring vs H (body matches, on-curve) and vs r /
target x (shared x-prefix bytes), with pre-registered noise
expectations. A hit prints HIT + family + role + count only, never
the scalar, the options, or a WIF. Pure stdlib, deterministic, no
network, no hashing. Exit 0 on a clean negative (and on a hit).
"""
import csv
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
import oracle  # noqa: E402

ZWJ = 0x200D
VS16 = 0xFE0F
FEMALE = 0x2640
MALE = 0x2642
TONE_BASE = 0x1F3FB  # states 1..5 are TONE_BASE..TONE_BASE+4
CLAIMED_BODY = bytes.fromhex(
    "1dffd7ff0d400f0afcc3fdcefc0d400f0da10f3a390f77ff0d400f68fe0d080f")
GENDER_BASES = (0x1F468, 0x1F469, 0x1F9D1)
# Named suspect components where base +/-1 is a plausible
# misidentification (017/035 suspect rows only).
ALT_COMPONENTS = {
    0x1F3CB: (0x1F3CA, 0x1F3CC),   # row 129 lifting weights
    0x270D: (0x270C, 0x270E),      # row 141 writing hand
    0x1FA70: (0x1FA6F, 0x1FA71),   # row 196 ballet component
    0x1FAEA: (0x1FAED, 0x1FAEB),   # row 232 distorted face
    0x1F441: (0x1F440, 0x1F442),   # row 243 eye
}
SEL9_OPTION_COUNTS = {11: 5, 41: 10, 43: 5, 91: 5, 137: 10,
                      161: 1, 171: 1, 177: 10, 217: 15}
SUSPECT_POSITIONS = [9, 30, 52, 129, 141, 196, 232, 243, 244]
SUSPECT_OPTION_COUNTS = {9: 13, 30: 6, 52: 13, 129: 4, 141: 3,
                         196: 9, 232: 3, 243: 3, 244: 13}
GENERATOR_COMPRESSED = bytes.fromhex(
    "0279be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798")

# Pre-registered budget caps (FINDINGS.md). Exceeding any cap is a
# design error and must fail loudly, not grind.
MAX_TOTAL_COMBOS = 36000000
MAX_MULS = 800
MAX_ADDS = 150000

COUNTERS = {"muls": 0, "adds": 0}


def counted_mul(scalar):
    COUNTERS["muls"] += 1
    return oracle.mul_jac(scalar)


def counted_add(p1, p2):
    COUNTERS["adds"] += 1
    return oracle.add(p1, p2)


def neg(point):
    if point is None:
        return None
    return (point[0], (-point[1]) % oracle.P)


def is_tone(cp):
    return TONE_BASE <= cp <= TONE_BASE + 4


def load_rows():
    path = os.path.join(
        HERE, "..", "002-emoji-transcription", "transcription.csv")
    rows = {}
    confidence = {}
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            idx = int(row["index"])
            rows[idx] = tuple(
                int(tok, 16) for tok in row["codepoints_hex"].split())
            confidence[idx] = row["confidence"]
    return rows, confidence


def low_bytes(seq_of_rows):
    out = bytearray()
    for cps in seq_of_rows:
        for cp in cps:
            out.append(cp & 0xFF)
    return bytes(out)


def utf8_bytes(seq_of_rows):
    out = bytearray()
    for cps in seq_of_rows:
        for cp in cps:
            out += chr(cp).encode("utf-8")
    return bytes(out)


def on_curve_x(x):
    if x >= oracle.P:
        return False
    y2 = (pow(x, 3, oracle.P) + 7) % oracle.P
    y = pow(y2, (oracle.P + 1) // 4, oracle.P)
    return y * y % oracle.P == y2


def sel9_options(cps):
    """All simultaneous tone x gender alternatives for one sel9 row.

    Tone states 1-5 where a modifier is present (removal would
    change length and is excluded), both gender signs where a sign
    is present, man/woman/person where the first codepoint is a
    gendered base. Baseline is always among the options.
    """
    tone_at = [i for i, cp in enumerate(cps) if is_tone(cp)]
    sign_at = [i for i, cp in enumerate(cps) if cp in (FEMALE, MALE)]
    assert len(tone_at) <= 1 and len(sign_at) <= 1
    tone_states = [None]
    if tone_at:
        tone_states = [TONE_BASE + state - 1 for state in range(1, 6)]
    signs = [None]
    if sign_at:
        signs = [FEMALE, MALE]
    bases = [None]
    if cps[0] in GENDER_BASES:
        bases = list(GENDER_BASES)
    options = []
    seen = set()
    for base in bases:
        for tone in tone_states:
            for sign in signs:
                new = list(cps)
                if base is not None:
                    new[0] = base
                if tone is not None:
                    new[tone_at[0]] = tone
                if sign is not None:
                    new[sign_at[0]] = sign
                tup = tuple(new)
                if tup not in seen:
                    seen.add(tup)
                    options.append(tup)
    assert tuple(cps) in seen
    return options


def suspect_options(cps):
    """Baseline plus every single-component deviation of a suspect row.

    One component changes per row (tone, gender sign, gendered base,
    or a named suspect component +/-1); multi-error structure comes
    from combining rows in the MITM product.
    """
    options = [tuple(cps)]
    seen = {tuple(cps)}
    for i, cp in enumerate(cps):
        alts = []
        if is_tone(cp):
            alts = [TONE_BASE + state - 1 for state in range(1, 6)
                    if TONE_BASE + state - 1 != cp]
        elif cp in (FEMALE, MALE):
            alts = [MALE if cp == FEMALE else FEMALE]
        elif cp in GENDER_BASES:
            alts = [b for b in GENDER_BASES if b != cp]
        elif cp in ALT_COMPONENTS:
            alts = list(ALT_COMPONENTS[cp])
        for alt in alts:
            new = list(cps)
            new[i] = alt
            tup = tuple(new)
            if tup not in seen:
                seen.add(tup)
                options.append(tup)
    return options


def enumerate_partials(slot_delta_points):
    """All partial delta points for one MITM half.

    slot_delta_points: list per slot of option points (None for the
    baseline option). Returns dict point -> combo count. Recursion
    adds one slot at a time, so additions are bounded by the number
    of partial prefixes, not by combos times slots.
    """
    results = {}

    def walk(slot, point):
        if slot == len(slot_delta_points):
            results[point] = results.get(point, 0) + 1
            return
        for opt_point in slot_delta_points[slot]:
            if opt_point is None:
                walk(slot + 1, point)
            elif point is None:
                walk(slot + 1, opt_point)
            else:
                walk(slot + 1, counted_add(point, opt_point))

    walk(0, None)
    return results


def mitm_search(slot_delta_points, baseline_point, targets):
    """Search the full product neighbourhood against target points.

    targets: list of (role, point). Returns (hits_by_role, left_size,
    right_size, combos). A combo hits iff baseline_point + sum of
    chosen delta points equals a target point.
    """
    counts = [len(opts) for opts in slot_delta_points]
    total = 1
    for c in counts:
        total *= c
    # Contiguous prefix split minimising the larger half.
    best_split = 0
    best_max = None
    prefix = 1
    for split in range(len(counts) + 1):
        if split > 0:
            prefix *= counts[split - 1]
        rest = total // prefix
        larger = max(prefix, rest)
        if best_max is None or larger < best_max:
            best_max = larger
            best_split = split
    left = enumerate_partials(slot_delta_points[:best_split])
    right = enumerate_partials(slot_delta_points[best_split:])
    left_combos = sum(left.values())
    right_combos = sum(right.values())
    assert left_combos * right_combos == total
    hits = {}
    for role, target in targets:
        need_base = counted_add(target, neg(baseline_point))
        role_hits = 0
        for right_point, right_count in right.items():
            need = counted_add(need_base, neg(right_point))
            role_hits += left.get(need, 0) * right_count
        hits[role] = hits.get(role, 0) + role_hits
    return hits, left_combos, right_combos, total


def run_assembly(name, positions, options_by_pos, encode, endian,
                 rows, targets):
    """Build deltas for one assembly and MITM-search its neighbourhood."""
    base_seq = [rows[p] for p in positions]
    base_stream = encode(base_seq)
    base_value = int.from_bytes(base_stream, endian)
    slot_delta_points = []
    slot_deltas = []
    varying = []
    for slot, pos in enumerate(positions):
        options = options_by_pos.get(pos)
        if options is None:
            continue
        varying.append(pos)
        deltas = []
        points = []
        for option in options:
            seq = list(base_seq)
            seq[slot] = option
            stream = encode(seq)
            assert len(stream) == len(base_stream), (
                "length-changing option leaked into MITM: " + name)
            delta = int.from_bytes(stream, endian) - base_value
            deltas.append(delta)
            if delta % oracle.N == 0:
                points.append(None)
            else:
                points.append(counted_mul(delta))
        assert 0 in deltas, "baseline option missing: " + name
        slot_deltas.append(deltas)
        slot_delta_points.append(points)
    # Delta-linearity control: one deterministic multi-error combo
    # (first non-baseline option of every varying slot) must satisfy
    # value(combo) - value(baseline) == sum of per-slot deltas,
    # exactly, before any modular reduction.
    combo_seq = list(base_seq)
    delta_sum = 0
    for j, pos in enumerate(varying):
        slot = positions.index(pos)
        for k, delta in enumerate(slot_deltas[j]):
            if delta != 0:
                combo_seq[slot] = options_by_pos[pos][k]
                delta_sum += delta
                break
    combo_value = int.from_bytes(encode(combo_seq), endian)
    assert combo_value - base_value == delta_sum, (
        "delta linearity failed: " + name)
    baseline_point = counted_mul(base_value)
    hits, left_size, right_size, combos = mitm_search(
        slot_delta_points, baseline_point, targets)
    print("assembly " + name
          + " varying_rows=" + str(len(varying))
          + " combos_searched=" + str(combos)
          + " mitm_left=" + str(left_size)
          + " mitm_right=" + str(right_size)
          + " hits_k=" + str(hits.get("k", 0))
          + " hits_d=" + str(hits.get("d", 0)))
    for role in ("k", "d"):
        if hits.get(role, 0) > 0:
            print("HIT family=" + name + " role=" + role
                  + " hits=" + str(hits[role]))
    return combos, hits


def near_miss_sel9(positions, options_by_pos, rows, r, target_x):
    """Direct <=2-error enumeration: near-miss scoring vs H and r."""
    base_seq = [rows[p] for p in positions]
    base_body = low_bytes(base_seq)
    base_value = int.from_bytes(base_body, "big")
    baseline_point = counted_mul(base_value)
    # Per-row alternative chunks and delta points.
    alt_chunks = []   # per slot: list of (chunk_bytes, delta_point)
    for slot, pos in enumerate(positions):
        alts = []
        for option in options_by_pos[pos]:
            if option == rows[pos]:
                continue
            seq = list(base_seq)
            seq[slot] = option
            body = low_bytes(seq)
            assert len(body) == 32
            delta = int.from_bytes(body, "big") - base_value
            alts.append((option, counted_mul(delta)))
        alt_chunks.append(alts)
    r_bytes = r.to_bytes(32, "big")
    target_bytes = target_x.to_bytes(32, "big")

    def score(body, point, stats):
        stats["n"] += 1
        matches = 0
        for i in range(32):
            if body[i] == CLAIMED_BODY[i]:
                matches += 1
        stats["max_matches"] = max(stats["max_matches"], matches)
        if body == CLAIMED_BODY:
            stats["exact_h"] += 1
        if on_curve_x(int.from_bytes(body, "big")):
            stats["on_curve"] += 1
        if point is None:
            return
        x_bytes = point[0].to_bytes(32, "big")
        for label, ref in (("r", r_bytes), ("target", target_bytes)):
            prefix = 0
            while prefix < 32 and x_bytes[prefix] == ref[prefix]:
                prefix += 1
            stats[label + "_max_prefix"] = max(
                stats[label + "_max_prefix"], prefix)
            if prefix >= 1:
                stats[label + "_prefix_ge1"] += 1
            if prefix >= 2:
                stats[label + "_prefix_ge2"] += 1

    def fresh_stats():
        return {"n": 0, "max_matches": 0, "exact_h": 0, "on_curve": 0,
                "r_max_prefix": 0, "r_prefix_ge1": 0, "r_prefix_ge2": 0,
                "target_max_prefix": 0, "target_prefix_ge1": 0,
                "target_prefix_ge2": 0}

    stats0 = fresh_stats()
    score(base_body, baseline_point, stats0)
    stats1 = fresh_stats()
    singles = []  # (slot, option, point)
    for slot, alts in enumerate(alt_chunks):
        for option, delta_point in alts:
            seq = list(base_seq)
            seq[slot] = option
            point = counted_add(baseline_point, delta_point)
            singles.append((slot, option, point))
            score(low_bytes(seq), point, stats1)
    stats2 = fresh_stats()
    for a in range(len(singles)):
        slot_a, option_a, point_a = singles[a]
        for b in range(a + 1, len(singles)):
            slot_b, option_b, point_b = singles[b]
            if slot_a == slot_b:
                continue
            seq = list(base_seq)
            seq[slot_a] = option_a
            seq[slot_b] = option_b
            # point_b already includes the baseline; recover the
            # second delta point from the stored alternative list.
            delta_b = None
            for option, delta_point in alt_chunks[slot_b]:
                if option == option_b:
                    delta_b = delta_point
                    break
            assert delta_b is not None
            point = counted_add(point_a, delta_b)
            score(low_bytes(seq), point, stats2)
    for label, stats in (("errors0", stats0), ("errors1", stats1),
                         ("errors2", stats2)):
        print("near_miss " + label
              + " n=" + str(stats["n"])
              + " max_h_matches=" + str(stats["max_matches"]) + "/32"
              + " exact_h=" + str(stats["exact_h"])
              + " on_curve=" + str(stats["on_curve"])
              + " r_prefix_ge1=" + str(stats["r_prefix_ge1"])
              + " r_prefix_ge2=" + str(stats["r_prefix_ge2"])
              + " r_max_prefix=" + str(stats["r_max_prefix"])
              + " target_prefix_ge1=" + str(stats["target_prefix_ge1"])
              + " target_prefix_ge2=" + str(stats["target_prefix_ge2"])
              + " target_max_prefix=" + str(stats["target_max_prefix"]))
    return stats0["n"] + stats1["n"] + stats2["n"]


def main():
    rows, confidence = load_rows()
    assert len(rows) == 256, "transcription must have 256 rows"
    header, r, s = oracle.decode_signature()
    assert header == 39
    s_bytes = list(s.to_bytes(32, "big").lstrip(b"\x00"))
    assert len(s_bytes) == 9, "expected 9 significant s bytes"
    assert all(b % 2 == 1 for b in s_bytes), "s bytes must be all odd"
    positions = sorted(s_bytes)
    assert positions == [11, 41, 43, 91, 137, 161, 171, 177, 217]
    s_order = list(s_bytes)
    print("sel9_positions=" + str(positions))
    print("sel9_s_order=" + str(s_order))

    # Baseline anchor: seat 003 headline must reproduce exactly.
    base_body = low_bytes([rows[p] for p in positions])
    assert base_body == CLAIMED_BODY, "baseline body drifted from seat 003"
    assert on_curve_x(int.from_bytes(base_body, "big"))
    print("baseline_h_exact=True on_curve=True")

    # Controls: generator, oracle predicate, affine/Jacobian agreement.
    assert oracle.compress(counted_mul(1)) == GENERATOR_COMPRESSED
    assert not oracle.is_hit(1)
    assert oracle.G[0] % oracle.N != r
    assert counted_add(counted_mul(2), counted_mul(3)) == counted_mul(5)
    print("control_ok=True")

    # MITM self-test on a synthetic neighbourhood with known answer:
    # baseline 10, slot deltas {0,2} x {0,3}; target 15G hits once,
    # target 16G hits zero times. Guards the split/match logic itself.
    toy_slots = [[None, counted_mul(2)], [None, counted_mul(3)]]
    toy_hits, toy_left, toy_right, toy_combos = mitm_search(
        toy_slots, counted_mul(10),
        [("k", counted_mul(15)), ("d", counted_mul(16))])
    assert toy_combos == 4 and toy_hits == {"k": 1, "d": 0}, toy_hits
    print("mitm_selftest_ok=True left=" + str(toy_left)
          + " right=" + str(toy_right))

    # Targets: Q for the d role; points with x == r (mod n) for k.
    target_q = oracle.decompress(oracle.TARGET_PUBKEY)
    target_x = target_q[0]
    targets = [("d", target_q)]
    k_target_xs = []
    for x in (r, r + oracle.N):
        if x < oracle.P and on_curve_x(x):
            y2 = (pow(x, 3, oracle.P) + 7) % oracle.P
            y = pow(y2, (oracle.P + 1) // 4, oracle.P)
            targets.append(("k", (x, y)))
            targets.append(("k", (x, oracle.P - y)))
            k_target_xs.append(x)
    assert k_target_xs, "no k-role target point constructed"
    print("k_target_x_count=" + str(len(k_target_xs))
          + " targets=" + str(len(targets)))

    # Option sets, with exact per-row counts asserted against the
    # pre-registered alphabet so transcription drift fails loudly.
    sel9_opts = {}
    for pos in positions:
        sel9_opts[pos] = sel9_options(rows[pos])
        assert len(sel9_opts[pos]) == SEL9_OPTION_COUNTS[pos], pos
    low_conf = sorted(p for p in rows if confidence[p] != "high")
    print("low_confidence_rows=" + str(low_conf))
    assert set(low_conf) <= set(SUSPECT_POSITIONS)
    suspect_opts = {}
    for pos in SUSPECT_POSITIONS:
        suspect_opts[pos] = suspect_options(rows[pos])
        assert len(suspect_opts[pos]) == SUSPECT_OPTION_COUNTS[pos], pos
    print("suspect_rows=" + str(SUSPECT_POSITIONS))

    arm_a = [p for p in range(1, 257) if p % 2 == 1]
    arm_b = [p for p in range(1, 257) if p % 2 == 0]
    full = list(range(1, 257))
    arm_a_opts = dict((p, suspect_opts[p]) for p in SUSPECT_POSITIONS
                      if p in arm_a)
    arm_b_opts = dict((p, suspect_opts[p]) for p in SUSPECT_POSITIONS
                      if p in arm_b)
    print("arm_a_suspects=" + str(sorted(arm_a_opts))
          + " arm_b_suspects=" + str(sorted(arm_b_opts)))

    assemblies = [
        ("sel9_low_draw_be", positions, sel9_opts, low_bytes, "big"),
        ("sel9_low_sorder_be", s_order, sel9_opts, low_bytes, "big"),
        ("sel9_low_draw_le", positions, sel9_opts, low_bytes, "little"),
        ("sel9_utf8_draw_be", positions, sel9_opts, utf8_bytes, "big"),
        ("sel9_utf8_sorder_be", s_order, sel9_opts, utf8_bytes, "big"),
        ("armA_alllow_whole_be", arm_a, arm_a_opts, low_bytes, "big"),
        ("armA_utf8_whole_be", arm_a, arm_a_opts, utf8_bytes, "big"),
        ("armB_alllow_whole_be", arm_b, arm_b_opts, low_bytes, "big"),
        ("armB_utf8_whole_be", arm_b, arm_b_opts, utf8_bytes, "big"),
        ("full_alllow_whole_be", full, suspect_opts, low_bytes, "big"),
        ("full_utf8_whole_be", full, suspect_opts, utf8_bytes, "big"),
    ]
    total_combos = 0
    total_hits_k = 0
    total_hits_d = 0
    for name, seq_positions, opts, encode, endian in assemblies:
        combos, hits = run_assembly(
            name, seq_positions, opts, encode, endian, rows, targets)
        total_combos += combos
        total_hits_k += hits.get("k", 0)
        total_hits_d += hits.get("d", 0)
        assert total_combos <= MAX_TOTAL_COMBOS, "combo budget exceeded"

    near_n = near_miss_sel9(positions, sel9_opts, rows, r, target_x)
    print("near_miss_total=" + str(near_n))

    assert COUNTERS["muls"] <= MAX_MULS, COUNTERS
    assert COUNTERS["adds"] <= MAX_ADDS, COUNTERS
    print("total_combos_searched=" + str(total_combos)
          + " muls=" + str(COUNTERS["muls"])
          + " adds=" + str(COUNTERS["adds"])
          + " hits_k=" + str(total_hits_k)
          + " hits_d=" + str(total_hits_d)
          + " hits=" + str(total_hits_k + total_hits_d))
    return 0


if __name__ == "__main__":
    sys.exit(main())
