#!/usr/bin/env python3
"""Seat 022: sel9 error neighbourhood (Batch 03).

Seat 003 proved the inside-out point H: the 9 significant s bytes are
1-based positions (draw-ascending 11, 41, 43, 91, 137, 161, 171, 177,
217) into the in-out A,B transcription, each codepoint contributes its
low byte, the 32-byte body plus prefix 03 is the claimed point, exact
and on-curve. Seats 002/016 warn the transcription tones are the least
reliable field (~97% recoloring claim, tone-vs-grey chance-level), and
seat 015 found H carries no checksum-like redundancy (~50% on-curve
under perturbation).

This seat asks what a single transcription error in one of the 9
selected rows would do, and whether any 1-error neighbour is the real
scalar in disguise:

  1. Perturb exactly one selected row (other 8 fixed): tone swaps over
     states 0-5 (0 = default/no modifier, 1-5 = U+1F3FB..U+1F3FF;
     tone added after the base for the two modifier-less rows), gender
     sign flips, gendered-base swaps, gender/facing component add and
     remove, VS16 add (after base / appended) and remove, single
     modifier-codepoint removal (ZWJ, gender sign, facing arrow),
     neighbour-position substitutions (whole glyph from position
     +/-1, +/-2), and base codepoint +/-1 (glyph misidentification).
  2. Recompute the inside-out low-byte body for each perturbation:
     length, positional byte matches and prefix match vs the claimed
     H body, exact-body count, and on-curve status when the body is
     still 32 bytes (prefixes 02/03 share the same x, so one check).
     The baseline matches 32/32 by construction, so no perturbation
     can match better; the question is whether any also matches
     exactly, and whether the on-curve rate beats the ~50% coin flip.
  3. Assemble each perturbed sel9 stream (plus baseline) as a scalar
     8 ways: low-byte and UTF-8 streams, draw-ascending and s-byte
     order, big- and little-endian, whole stream mod n. One Jacobian
     mul per unique scalar serves both roles: d-hit iff the compressed
     point equals the target pubkey, k-hit iff x(k*G) mod n == r
     (z-free). A hit prints HIT + role + construction label only,
     never the value.

Pure stdlib, deterministic, no network, no hashing. Counts printed;
exit 0 on a clean negative.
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
FACING = 0x27A1
TONE_BASE = 0x1F3FB  # state 1; states 1..5 are TONE_BASE..TONE_BASE+4
CLAIMED_BODY = bytes.fromhex(
    "1dffd7ff0d400f0afcc3fdcefc0d400f0da10f3a390f77ff0d400f68fe0d080f")
GENDER_BASE_ALTS = {
    0x1F468: [0x1F469, 0x1F9D1],
    0x1F469: [0x1F468, 0x1F9D1],
    0x1F9D1: [0x1F468, 0x1F469],
}
GENERATOR_COMPRESSED = bytes.fromhex(
    "0279be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798")


def is_tone(cp):
    return TONE_BASE <= cp <= TONE_BASE + 4


def load_rows():
    path = os.path.join(
        HERE, "..", "002-emoji-transcription", "transcription.csv")
    rows = {}
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            idx = int(row["index"])
            cps = tuple(int(tok, 16) for tok in row["codepoints_hex"].split())
            rows[idx] = cps
    return rows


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


def body_stats(body):
    matches = 0
    for i in range(32):
        if i < len(body) and body[i] == CLAIMED_BODY[i]:
            matches += 1
    prefix = 0
    while (prefix < min(len(body), 32)
           and body[prefix] == CLAIMED_BODY[prefix]):
        prefix += 1
    curve = None
    if len(body) == 32:
        curve = on_curve_x(int.from_bytes(body, "big"))
    return matches, prefix, curve


def perturbations(rows, positions, base_rows):
    """Yield (family, label, new_rows_tuple) for 1-row perturbations."""
    for slot, pos in enumerate(positions):
        cps = list(base_rows[slot])
        tag = "pos" + str(pos)

        def emit(family, detail, new_cps):
            rows_copy = list(base_rows)
            rows_copy[slot] = tuple(new_cps)
            return (family, tag + ":" + detail, tuple(rows_copy))

        # Tone swaps, states 0..5 (0 = no modifier).
        tone_at = [i for i, cp in enumerate(cps) if is_tone(cp)]
        if tone_at:
            for i in tone_at:
                current = cps[i] - TONE_BASE + 1
                for state in range(6):
                    if state == current:
                        continue
                    if state == 0:
                        new = cps[:i] + cps[i + 1:]
                    else:
                        new = list(cps)
                        new[i] = TONE_BASE + state - 1
                    yield emit("tone_swap",
                               "tone" + str(current) + "to" + str(state),
                               new)
        else:
            for state in range(1, 6):
                new = cps[:1] + [TONE_BASE + state - 1] + cps[1:]
                yield emit("tone_add", "tone0to" + str(state), new)

        # Gender sign flips.
        for i, cp in enumerate(cps):
            if cp in (FEMALE, MALE):
                new = list(cps)
                new[i] = MALE if cp == FEMALE else FEMALE
                yield emit("gender_sign_flip", "at" + str(i), new)

        # Gendered-base swaps (man / woman / person).
        for i, cp in enumerate(cps):
            if cp in GENDER_BASE_ALTS:
                for alt in GENDER_BASE_ALTS[cp]:
                    new = list(cps)
                    new[i] = alt
                    yield emit("gender_base_swap",
                               "at" + str(i) + "to" + format(alt, "X"), new)

        # Gender component (ZWJ + sign + VS16) remove / add.
        has_gender = FEMALE in cps or MALE in cps
        for i in range(len(cps) - 2):
            if (cps[i] == ZWJ and cps[i + 1] in (FEMALE, MALE)
                    and cps[i + 2] == VS16):
                yield emit("gender_component_remove", "at" + str(i),
                           cps[:i] + cps[i + 3:])
        if not has_gender:
            for sign, name in ((FEMALE, "female"), (MALE, "male")):
                yield emit("gender_component_add", name,
                           cps + [ZWJ, sign, VS16])

        # VS16 remove (each occurrence) / add (after base, appended).
        for i, cp in enumerate(cps):
            if cp == VS16:
                yield emit("vs16_remove", "at" + str(i),
                           cps[:i] + cps[i + 1:])
        yield emit("vs16_add", "after_base", cps[:1] + [VS16] + cps[1:])
        yield emit("vs16_add", "appended", cps + [VS16])

        # Single modifier-codepoint removal: ZWJ / gender sign / facing.
        for i, cp in enumerate(cps):
            if cp in (ZWJ, FEMALE, MALE, FACING):
                yield emit("modifier_cp_remove",
                           "at" + str(i) + "cp" + format(cp, "X"),
                           cps[:i] + cps[i + 1:])

        # Facing-right component (ZWJ + U+27A1 + VS16) remove / add.
        for i in range(len(cps) - 2):
            if cps[i] == ZWJ and cps[i + 1] == FACING and cps[i + 2] == VS16:
                yield emit("facing_component_remove", "at" + str(i),
                           cps[:i] + cps[i + 3:])
        if FACING not in cps:
            yield emit("facing_component_add", "appended",
                       cps + [ZWJ, FACING, VS16])

        # Neighbour-position substitutions (whole glyph, +/-1, +/-2).
        for delta in (-2, -1, 1, 2):
            other = pos + delta
            if 1 <= other <= 256:
                yield emit("neighbour_sub",
                           "from_pos" + str(other), list(rows[other]))

        # Base codepoint +/-1 (glyph misidentification); modifier,
        # ZWJ, VS16 and gender-sign codepoints are covered above.
        for i, cp in enumerate(cps):
            if is_tone(cp) or cp in (ZWJ, VS16, FEMALE, MALE):
                continue
            for delta in (-1, 1):
                new = list(cps)
                new[i] = cp + delta
                yield emit("base_pm1",
                           "at" + str(i) + "delta" + str(delta), new)


def main():
    rows = load_rows()
    assert len(rows) == 256, "transcription must have 256 rows"
    header, r, s = oracle.decode_signature()
    s_bytes = list(s.to_bytes(32, "big").lstrip(b"\x00"))
    assert len(s_bytes) == 9, "expected 9 significant s bytes"
    positions = sorted(s_bytes)
    assert positions == [11, 41, 43, 91, 137, 161, 171, 177, 217]
    s_order_slots = [positions.index(b) for b in s_bytes]
    base_rows = tuple(rows[p] for p in positions)

    # Baseline: seat 003 headline must reproduce exactly.
    base_body = low_bytes(base_rows)
    assert base_body == CLAIMED_BODY, "baseline body drifted from seat 003"
    b_matches, b_prefix, b_curve = body_stats(base_body)
    assert b_matches == 32 and b_curve, "baseline H must be exact, on-curve"
    print("positions=" + str(positions))
    print("baseline_body_len=" + str(len(base_body))
          + " matches=" + str(b_matches) + "/32 on_curve=" + str(b_curve))

    # Control: scalar 1 is the generator, neither k nor d.
    assert oracle.compress(oracle.mul_jac(1)) == GENERATOR_COMPRESSED
    assert not oracle.is_hit(1)
    assert oracle.G[0] % oracle.N != r
    print("control_ok=True")

    # Perturbation census with dedup by full 9-row tuple.
    generated = 0
    dup_skipped = 0
    seen = {base_rows}
    unique = []  # (family, label, rows_tuple)
    family_gen = {}
    for family, label, new_rows in perturbations(rows, positions, base_rows):
        generated += 1
        family_gen[family] = family_gen.get(family, 0) + 1
        if new_rows in seen:
            dup_skipped += 1
            continue
        seen.add(new_rows)
        unique.append((family, label, new_rows))
    print("perturbations_generated=" + str(generated)
          + " dup_skipped=" + str(dup_skipped)
          + " unique=" + str(len(unique)))

    # H-body recomputation per unique perturbation.
    family_stats = {}
    exact_body = 0
    len32 = 0
    len32_on_curve = 0
    body_x_is_r = 0
    body_x_is_target = 0
    target_x = int.from_bytes(oracle.TARGET_PUBKEY[1:], "big")
    scored = []
    for family, label, new_rows in unique:
        body = low_bytes(new_rows)
        matches, prefix, curve = body_stats(body)
        st = family_stats.setdefault(
            family, {"n": 0, "len32": 0, "on_curve": 0, "max_matches": 0})
        st["n"] += 1
        st["max_matches"] = max(st["max_matches"], matches)
        if body == CLAIMED_BODY:
            exact_body += 1
        if curve is not None:
            len32 += 1
            st["len32"] += 1
            x = int.from_bytes(body, "big")
            if x == r:
                body_x_is_r += 1
            if x == target_x:
                body_x_is_target += 1
            if curve:
                len32_on_curve += 1
                st["on_curve"] += 1
        scored.append((matches, prefix, family, label, len(body), curve))
    for family in sorted(family_gen):
        st = family_stats.get(
            family, {"n": 0, "len32": 0, "on_curve": 0, "max_matches": 0})
        print("family " + family
              + " generated=" + str(family_gen[family])
              + " unique=" + str(st["n"])
              + " len32=" + str(st["len32"])
              + " on_curve=" + str(st["on_curve"])
              + " max_matches=" + str(st["max_matches"]) + "/32")
    print("exact_body_perturbations=" + str(exact_body))
    print("len32_perturbations=" + str(len32)
          + " on_curve=" + str(len32_on_curve))
    print("body_x_is_r=" + str(body_x_is_r)
          + " body_x_is_target=" + str(body_x_is_target))
    scored.sort(key=lambda t: (-t[0], -t[1], t[3]))
    for matches, prefix, family, label, blen, curve in scored[:5]:
        print("top_match " + family + " " + label
              + " matches=" + str(matches) + "/32"
              + " prefix=" + str(prefix)
              + " body_len=" + str(blen)
              + " on_curve=" + str(curve))

    # Scalar assemblies: baseline + every unique perturbation.
    assemblies = [("baseline", base_rows)]
    for family, label, new_rows in unique:
        assemblies.append((family + " " + label, new_rows))
    scalars = {}  # value -> first construction label
    scalars_generated = 0
    zero_skipped = 0
    for label, seq in assemblies:
        s_seq = tuple(seq[i] for i in s_order_slots)
        streams = (
            ("low_draw", low_bytes(seq)),
            ("low_sorder", low_bytes(s_seq)),
            ("utf8_draw", utf8_bytes(seq)),
            ("utf8_sorder", utf8_bytes(s_seq)),
        )
        for stream_name, stream in streams:
            for endian in ("big", "little"):
                scalars_generated += 1
                value = int.from_bytes(stream, endian) % oracle.N
                if value == 0:
                    zero_skipped += 1
                    continue
                if value not in scalars:
                    scalars[value] = label + " " + stream_name + "_" + endian
    print("assemblies=" + str(len(assemblies))
          + " scalars_generated=" + str(scalars_generated)
          + " scalars_unique=" + str(len(scalars))
          + " zero_skipped=" + str(zero_skipped))
    assert len(scalars) <= 1400, "mul budget exceeded"

    hits = 0
    muls = 0
    for value, label in scalars.items():
        point = oracle.mul_jac(value)
        muls += 1
        if point is None:
            continue
        if oracle.compress(point) == oracle.TARGET_PUBKEY:
            hits += 1
            print("HIT role=d construction=" + label)
        if point[0] % oracle.N == r:
            hits += 1
            print("HIT role=k construction=" + label)
    print("muls=" + str(muls) + " hits=" + str(hits))
    return 0


if __name__ == "__main__":
    sys.exit(main())
