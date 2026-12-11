#!/usr/bin/env python3
"""Seat 035: error-robust canonicalization re-run (Batch 04).

Every exact-form death so far is conditional on a community transcription
the author called ~97% close on recoloring (seats 002/016/024), with a
medium-tone deficit (23 primary rows vs 35-41 for other tone states,
seat 002) and known suspect rows (seat 017 RGI flags 129/141 plus
suspects 9/30/52/196/232/244; seat 024 adds 243). Seat 030 ranked this
re-run #5 for Batch 04. This seat:

  1. Collapses the transcription to seat 005's equivalence-canonical
     glyphs (full_equivalence, base_gender_neutral, strip_tone_vs, plus
     a tone-kept canonical form) and prints the class census and the
     disagreement vs seat 005's proven 153 / 129 class counts (those
     were derived from glyph notation; this seat reads the CSV
     codepoints, so any delta is itself a disagreement measurement,
     printed, not asserted).
  2. Builds bounded deterministic repair variants of the whole
     transcription: RGI VS16 repair (seat 017 rule), suspect-row
     canonicalization / tone-strip, bunny-ears person unification,
     four tone-deficit policies (default / medium-light / medium-dark /
     both neighbours -> medium), and each suspect row canonicalized
     individually. No per-row guessing beyond the named suspect set;
     the tone policies are labelled extremes, not row-level claims.
  3. Re-runs the dead exact families in lite form on every variant
     (baseline included as control): sel9 low-byte/UTF-8 assemblies
     with the H check (length, exact body, on-curve, byte matches),
     arm-B mirror, s-step walk-lite, codepoint-length channel, and
     arm/full stream windows-lite. Each unique scalar is checked once
     with oracle.mul_jac as k (x mod n == r, z-free) and as d
     (compress == target pubkey). A hit prints HIT + role + family +
     variant only, never the scalar.

Deterministic, pure stdlib, no network, exit 0 on a clean negative.
Generated candidates <= 22 variants x 164 = 3608 by construction;
unique muls asserted <= 4000.
"""
import csv
import os
import sys
import time
from collections import Counter

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "tools"))
import oracle  # noqa: E402

P, N = oracle.P, oracle.N
HEADER, R_REAL, S_REAL = oracle.decode_signature()
S_BYTES = list(S_REAL.to_bytes(9, "big"))
SEL = sorted(S_BYTES)
H_BODY = bytes.fromhex(
    "1dffd7ff0d400f0afcc3fdcefc0d400"
    "f0da10f3a390f77ff0d400f68fe0d080f")

ZWJ = 0x200D
VS = (0xFE0E, 0xFE0F)
TONES = range(0x1F3FB, 0x1F400)
MEDIUM = 0x1F3FD
MEDLIGHT = 0x1F3FC
MEDDARK = 0x1F3FE
HAIR = (0x1F9B0, 0x1F9B1, 0x1F9B2, 0x1F9B3)
GENDER_SIGNS = (0x2640, 0x2642)
DIRECTION = 0x27A1
# Seat 005 person-equivalence map, copied verbatim.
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
# Seat 017 text-presentation bases whose unmodified RGI form carries VS16.
VS16_REQUIRED = (0x261D, 0x2620, 0x2639, 0x2695, 0x2696, 0x26A0, 0x26F9,
                 0x2708, 0x270C, 0x270D, 0x2764, 0x27A1, 0x1F3CB, 0x1F3CC,
                 0x1F575, 0x1F3F3)
# Seat 017 suspects + RGI flag 141 + seat 024 suspect 243.
SUSPECTS = [9, 30, 52, 129, 141, 196, 232, 243, 244]
BUNNY = [9, 52, 244]


def load_rows():
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..",
                        "002-emoji-transcription", "transcription.csv")
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            cps = tuple(int(tok, 16)
                        for tok in row["codepoints_hex"].split())
            rows.append({"index": int(row["index"]),
                         "arm": row["arm"].strip(),
                         "cps": cps,
                         "skin_tone": row["skin_tone"].strip(),
                         "confidence": row["confidence"].strip()})
    rows.sort(key=lambda r: r["index"])
    assert len(rows) == 256
    assert [r["index"] for r in rows] == list(range(1, 257))
    assert all(r["arm"] == ("A" if r["index"] % 2 == 1 else "B")
               for r in rows)
    return rows


ROWS = load_rows()
BASE = [r["cps"] for r in ROWS]          # position p -> BASE[p - 1]
SKIN = [r["skin_tone"] for r in ROWS]
CONF = [r["confidence"] for r in ROWS]


# --- seat 005 canonicalizations, copied in substance -------------------

def strip_tone(cps):
    return tuple(c for c in cps if c not in TONES)


def strip_vs(cps):
    return tuple(c for c in cps if c not in VS)


def strip_gender(cps):
    out = []
    for c in cps:
        if c in GENDER_SIGNS:
            if out and out[-1] == ZWJ:
                out.pop()
            continue
        out.append(PERSON_MAP.get(c, c))
    return tuple(out)


def strip_hair(cps):
    out = []
    for c in cps:
        if c in HAIR:
            if out and out[-1] == ZWJ:
                out.pop()
            continue
        out.append(c)
    return tuple(out)


def strip_direction(cps):
    out = []
    for c in cps:
        if c == DIRECTION:
            if out and out[-1] == ZWJ:
                out.pop()
            continue
        out.append(c)
    return tuple(out)


def canon_full(cps):
    return strip_direction(strip_hair(strip_gender(
        strip_vs(strip_tone(cps)))))


def canon_base(cps):
    return (PERSON_MAP.get(cps[0], cps[0]),)


def canon_strip_tone_vs(cps):
    return strip_vs(strip_tone(cps))


def canon_tone_kept(cps):
    return strip_direction(strip_hair(strip_gender(strip_vs(cps))))


# --- repair policies ----------------------------------------------------

def repair_rgi_vs16(cps):
    out = []
    for i, c in enumerate(cps):
        out.append(c)
        if c in VS16_REQUIRED:
            nxt = cps[i + 1] if i + 1 < len(cps) else None
            if nxt not in VS and nxt not in TONES:
                out.append(0xFE0F)
    return tuple(out)


def tone_replace(cps, mapping):
    return tuple(mapping.get(c, c) for c in cps)


def default_to_medium(pos, cps):
    if SKIN[pos - 1] == "default" and not any(c in TONES for c in cps):
        return (cps[0], MEDIUM) + cps[1:]
    return cps


def person_unify(cps):
    return tuple(PERSON_MAP.get(c, c) for c in cps)


def build_variants():
    """Ordered (name, rows) list; rows[p - 1] is the cps tuple at p."""
    variants = [("baseline", list(BASE))]
    variants.append(("canon_full", [canon_full(c) for c in BASE]))
    variants.append(("canon_base_gender_neutral",
                     [canon_base(c) for c in BASE]))
    variants.append(("canon_strip_tone_vs",
                     [canon_strip_tone_vs(c) for c in BASE]))
    variants.append(("canon_tone_kept",
                     [canon_tone_kept(c) for c in BASE]))
    variants.append(("rgi_vs16_repair",
                     [repair_rgi_vs16(c) for c in BASE]))

    def only(positions, fn):
        rows = list(BASE)
        for p in positions:
            rows[p - 1] = fn(BASE[p - 1])
        return rows

    variants.append(("suspect_canon_full", only(SUSPECTS, canon_full)))
    variants.append(("suspect_tone_strip", only(SUSPECTS, strip_tone)))
    variants.append(("bunny_person_unify", only(BUNNY, person_unify)))
    variants.append(("tone_default_to_medium",
                     [default_to_medium(p, BASE[p - 1])
                      for p in range(1, 257)]))
    variants.append(("tone_medlight_to_medium",
                     [tone_replace(c, {MEDLIGHT: MEDIUM}) for c in BASE]))
    variants.append(("tone_meddark_to_medium",
                     [tone_replace(c, {MEDDARK: MEDIUM}) for c in BASE]))
    variants.append(("tone_neighbours_to_medium",
                     [tone_replace(c, {MEDLIGHT: MEDIUM, MEDDARK: MEDIUM})
                      for c in BASE]))
    for p in SUSPECTS:
        variants.append(("single_suspect_canon_" + str(p),
                         only([p], canon_full)))
    return variants


# --- candidate bookkeeping ----------------------------------------------

CANDIDATES = {}          # scalar -> (family, variant) first seen
GENERATED = Counter()    # family -> generated count
NEW_UNIQUE = Counter()   # family -> first-seen unique count


def add(family, variant, scalar):
    scalar %= N
    GENERATED[family] += 1
    if scalar == 0:
        return
    if scalar not in CANDIDATES:
        CANDIDATES[scalar] = (family, variant)
        NEW_UNIQUE[family] += 1


def add_bytes(family, variant, data):
    if not data:
        return
    add(family, variant, int.from_bytes(data, "big"))
    add(family, variant, int.from_bytes(data, "little"))


def low_bytes(rows):
    return bytes(cp & 0xFF for cps in rows for cp in cps)


def utf8_bytes(rows):
    return b"".join(chr(cp).encode("utf-8") for cps in rows for cp in cps)


def on_curve_body(body):
    if len(body) != 32:
        return False
    x = int.from_bytes(body, "big")
    if x >= P:
        return False
    y2 = (pow(x, 3, P) + 7) % P
    y = pow(y2, (P + 1) // 4, P)
    return (y * y) % P == y2


# --- lite families, run per variant -------------------------------------

def family_sel9(variant, rows):
    fam = "sel9"
    for positions in (SEL, S_BYTES):
        sel_rows = [rows[p - 1] for p in positions]
        add_bytes(fam, variant, low_bytes(sel_rows))
        add_bytes(fam, variant, utf8_bytes(sel_rows))


def family_mirror(variant, rows):
    fam = "mirror_armB"
    for delta in (1, -1):
        for positions in (SEL, S_BYTES):
            m_rows = [rows[p + delta - 1] for p in positions
                      if 1 <= p + delta <= 256]
            stream = low_bytes(m_rows)
            add_bytes(fam, variant, stream[:32])
            add_bytes(fam, variant, stream)
            if len(stream) >= 32:
                add_bytes(fam, variant, bytes(
                    H_BODY[i] ^ stream[i] for i in range(32)))


def family_walk(variant, rows):
    fam = "walk_lite"
    gaps = []
    prev = 0
    for p in SEL:
        gaps.append(p - prev)
        prev = p
    pools = [list(range(1, 257)), list(range(1, 256, 2)),
             list(range(2, 257, 2))]
    for pool in pools:
        for steps in (S_BYTES, gaps):
            for mode in ("first_cp", "all_cp"):
                out = bytearray()
                idx = 0
                turn = 0
                while len(out) < 32 and turn < 512:
                    cps = rows[pool[idx] - 1]
                    if mode == "first_cp":
                        out.append(cps[0] & 0xFF)
                    else:
                        out.extend(cp & 0xFF for cp in cps)
                    idx = (idx + steps[turn % len(steps)]) % len(pool)
                    turn += 1
                add_bytes(fam, variant, bytes(out[:32]))


def family_lengths(variant, rows):
    fam = "cp_lengths"
    subsets = [rows,
               [rows[p - 1] for p in range(1, 256, 2)],
               [rows[p - 1] for p in range(2, 257, 2)],
               [rows[p - 1] for p in SEL],
               [rows[p] for p in SEL]]  # mirror +1 rows (p+1 -> index p)
    for subset in subsets:
        counts = [len(cps) for cps in subset]
        if len(counts) >= 32:
            add_bytes(fam, variant, bytes(counts[:32]))
        add_bytes(fam, variant, bytes(counts))
        for seq in (counts, list(reversed(counts))):
            value = 0
            for c in seq:
                value = (value * 9 + c) % N
            add(fam, variant, value)
        packed = bytearray(32)
        bits = []
        for c in counts:
            for shift in (2, 1, 0):
                bits.append((c >> shift) & 1)
        for i, bit in enumerate(bits[:256]):
            if bit:
                packed[i // 8] |= 1 << (7 - i % 8)
        add_bytes(fam, variant, bytes(packed))


def family_windows(variant, rows):
    fam = "arm_windows_lite"
    streams = [low_bytes(rows),
               low_bytes([rows[p - 1] for p in range(1, 256, 2)]),
               low_bytes([rows[p - 1] for p in range(2, 257, 2)]),
               low_bytes([rows[p - 1] for p in range(1, 256, 2)]) +
               low_bytes([rows[p - 1] for p in range(2, 257, 2)])]
    for stream in streams:
        for offset in (0, 32, 64, 96, 128, 160, 192, 224):
            window = bytes(stream[(offset + i) % len(stream)]
                           for i in range(32))
            add_bytes(fam, variant, window)
    for stream in (utf8_bytes(rows),
                   utf8_bytes([rows[p - 1] for p in range(1, 256, 2)])):
        add_bytes(fam, variant, stream[:32])
        add_bytes(fam, variant, stream[-32:])


# --- census / disagreement reporting ------------------------------------

def census(name, fn, proven_distinct):
    keys = [fn(c) for c in BASE]
    classes = Counter(keys)
    sizes = Counter(classes.values())
    changed = sum(1 for i in range(256) if keys[i] != BASE[i])
    in_collisions = sum(v for v in classes.values() if v > 1)
    delta = ""
    if proven_distinct is not None:
        delta = " delta_vs_005=" + str(len(classes) - proven_distinct)
    print("census canon=" + name + " distinct=" + str(len(classes)) +
          delta + " singletons=" + str(sizes.get(1, 0)) +
          " max_size=" + str(max(classes.values())) +
          " rows_in_collision_classes=" + str(in_collisions) +
          " rows_changed_vs_raw=" + str(changed))


def main():
    start = time.time()
    # Proven anchors only (ANALYSIS.md / seats 001-003).
    assert HEADER == 39
    assert S_BYTES == [0x5B, 0x89, 0x0B, 0x29, 0x2B, 0xA1, 0xAB, 0xD9, 0xB1]
    assert SEL == [11, 41, 43, 91, 137, 161, 171, 177, 217]
    assert all(b % 2 == 1 for b in S_BYTES)
    assert low_bytes([BASE[p - 1] for p in SEL]) == H_BODY
    assert on_curve_body(H_BODY)
    control = oracle.mul_jac(1)
    assert oracle.compress(control) == bytes.fromhex(
        "0279be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798")
    assert control[0] % N != R_REAL
    print("control_ok=True sel_positions=" +
          ",".join(str(p) for p in SEL))

    # Synthetic machinery checks (labelled synthetic, not puzzle data).
    assert canon_full((0x1F44D, 0x1F3FB)) == canon_full((0x1F44D, 0x1F3FF))
    assert canon_full((0x1F468, ZWJ, 0x2696, 0xFE0F)) == \
        canon_full((0x1F469, ZWJ, 0x2696, 0xFE0F))
    assert canon_tone_kept((0x1F44D, 0x1F3FB)) != \
        canon_tone_kept((0x1F44D, 0x1F3FF))
    assert repair_rgi_vs16((0x270D,)) == (0x270D, 0xFE0F)
    assert repair_rgi_vs16((0x270C, 0x1F3FB)) == (0x270C, 0x1F3FB)
    print("synthetic_checks_ok=True")

    print("confidence_counts=" + str(sorted(Counter(CONF).items())))
    print("skin_tone_column_counts=" + str(sorted(Counter(SKIN).items())))
    tone_tokens = Counter(cp for cps in BASE for cp in cps if cp in TONES)
    print("tone_token_counts=" +
          str(sorted((hex(k), v) for k, v in tone_tokens.items())) +
          " medium_token_deficit_vs_neighbours=" +
          str(min(tone_tokens[MEDLIGHT], tone_tokens[MEDDARK]) -
              tone_tokens[MEDIUM]))
    print("suspects=" + ",".join(str(p) for p in SUSPECTS) +
          " suspect_confidence=" +
          ",".join(str(p) + ":" + CONF[p - 1] for p in SUSPECTS))

    census("full_equivalence", canon_full, 153)
    census("base_gender_neutral", canon_base, 129)
    census("strip_tone_vs", canon_strip_tone_vs, None)
    census("tone_kept", canon_tone_kept, None)

    variants = build_variants()
    assert len(variants) == 22
    h_exact = []
    h_on_curve_only = []
    for name, rows in variants:
        rows_changed = sum(1 for i in range(256) if rows[i] != BASE[i])
        changed_positions = [i + 1 for i in range(256)
                             if rows[i] != BASE[i]]
        sel9_changed = [p for p in SEL if rows[p - 1] != BASE[p - 1]]
        body = low_bytes([rows[p - 1] for p in SEL])
        matches = sum(1 for i in range(min(len(body), 32))
                      if body[i] == H_BODY[i])
        exact = body == H_BODY
        on_curve = on_curve_body(body)
        if exact:
            h_exact.append(name)
        elif on_curve:
            h_on_curve_only.append(name)
        print("variant=" + name +
              " rows_changed=" + str(rows_changed) +
              " changed_positions=" +
              (",".join(str(p) for p in changed_positions[:40]) +
               ("...+" + str(len(changed_positions) - 40)
                if len(changed_positions) > 40 else "")) +
              " sel9_changed=" +
              (",".join(str(p) for p in sel9_changed) or "none") +
              " sel9_len=" + str(len(body)) +
              " H_exact=" + str(exact) +
              " H_on_curve=" + str(on_curve) +
              " H_byte_matches=" + str(matches) + "/32")
        family_sel9(name, rows)
        family_mirror(name, rows)
        family_walk(name, rows)
        family_lengths(name, rows)
        family_windows(name, rows)

    generated_total = sum(GENERATED.values())
    print("variants=" + str(len(variants)) +
          " generated=" + str(generated_total) +
          " unique=" + str(len(CANDIDATES)) +
          " duplicates_removed=" + str(generated_total - len(CANDIDATES)))
    for fam in sorted(GENERATED):
        print("family=" + fam + " generated=" + str(GENERATED[fam]) +
              " new_unique=" + str(NEW_UNIQUE[fam]))
    print("H_survives_exact_variants=" + str(len(h_exact)) + "/" +
          str(len(variants)) + " " + ",".join(h_exact))
    print("H_on_curve_but_not_exact_variants=" +
          str(len(h_on_curve_only)) + " " + ",".join(h_on_curve_only))
    assert generated_total <= 22 * 164
    assert len(CANDIDATES) <= 4000

    hits = 0
    muls = 0
    for scalar, (fam, variant) in CANDIDATES.items():
        point = oracle.mul_jac(scalar)
        muls += 1
        if point is None:
            continue
        if oracle.compress(point) == oracle.TARGET_PUBKEY:
            hits += 1
            print("HIT role=d family=" + fam + " variant=" + variant)
        if point[0] % N == R_REAL:
            hits += 1
            print("HIT role=k family=" + fam + " variant=" + variant)
    print("oracle_muls=" + str(muls) + " hits=" + str(hits) +
          " elapsed_s=" + ("%.2f" % (time.time() - start)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
