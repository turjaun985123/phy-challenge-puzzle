#!/usr/bin/env python3
"""Seat 073 (Batch 08, rescoped): repair the three non-RGI rows.

Seat 061 proved rows 9/52/244 as transcribed are not RGI in Emoji
17.0: each is a bunny-ears pair sequence with a trailing ZWJ +
rabbit-face tail, matching their reconstructed-unverified notes.
The nearest RGI form drops that tail. Seat 069 proved the PNG has
no ancillary chunks, so the original seat 073 idea is dropped and
this seat instead asks: if one (or all) of these three rows was
reconstructed wrong, does any plausible repaired transcription
carry k or d through the core families that died on the raw
transcription?

Repair set per row (bounded, deduplicated by codepoint tuple;
one axis at a time off the tail-dropped canonical form, plus the
named structural alternatives):
  - canonical tail-drop, all 9 ordered base pairs
    (person/man/woman x person/man/woman, mixed included)
  - tone variants: each tone +-1 grid, tone drops (one/both),
    tone swap, both-tones-equal 1..5
  - component-order swaps: swapped halves with tail, rabbit
    first (one/two rabbits), pair-then-rabbit, ZWJ drops
    (all/first/second), rabbit dropped, single-half forms
  - rabbit replaced: U+1F407 rabbit, U+1F46F people with bunny
    ears, U+1F442 ear, in canonical and (first two) tailed forms
  - legacy whole-row U+1F46F forms: plain, +VS16, gender-sign
    ZWJ forms, +tone
  - VS16 insertions on canonical components and tailed end
  - gender-sign ZWJ suffix on canonical
  - the as-transcribed original (control, known non-RGI)

Transcriptions tested: every single-row repair with the other
two rows canonical, plus a capped cross product of 6 core forms
per row (canonical, original, gender-alternate canonical,
tones-none canonical, VS16-after-rabbit canonical, legacy
U+1F46F form) = 216, deduplicated against the single tier.
All-canonical and all-original are included as controls.

Per repaired transcription, core families re-run:
  - sel9/H reproduction: rows 9/52/244 are not sel9 rows, so the
    H body must stay byte-exact and on-curve; asserted every time
  - contiguous 32-byte low-byte windows (all-codepoint and
    first-codepoint streams, full order and each arm, BE+LE)
    that touch at least one repaired row span. Windows touching
    no repaired row are substrings of the original streams and
    already died in seat 013, so they are not re-generated.
  - arm assemblies: XOR/add wrap-folds to 32 bytes of full,
    arm A and arm B all-codepoint streams, XOR folds of arm
    first-codepoint streams, and the sel9 body; BE+LE
  - class counts: seat 005/018 full-equivalence and
    base+gender-neutral class counts per transcription, plus
    XOR/add folds of both class-id streams as candidates
Every unique scalar gets one mul_jac, checked as k (x mod n
against r, z-free) and as d (compressed point vs target).
Unique scalars are capped below 25000, asserted before the
oracle loop. A hit prints HIT plus role only, never the scalar.

RGI-ness is classified in code by pattern only. This repo holds
no emoji-test 17.0 table (seat 061 checked the five supplement
rows against it externally), so the classifier can label the
known-non-RGI originals, the tail-dropped bunny-pair pattern
(verified RGI for row 9's tone pair by seat 061; other
tone/gender combos are pattern-consistent, not table-verified
here), and legacy U+1F46F patterns. Everything else is
"no-known-pattern", which is not a proof of non-RGI status.
Deterministic, pure stdlib, no network, no local execution.
"""
import csv
import os
import sys
import time
from collections import Counter

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "tools"))
import oracle  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(HERE, "..", "002-emoji-transcription",
                        "transcription.csv")
WINDOW = 32
UNIQUE_CAP = 25000
H_BODY = bytes.fromhex(
    "1dffd7ff0d400f0afcc3fdcefc0d400f0da10f3a390f77ff0d400f68fe0d080f")
SEL9 = [11, 41, 43, 91, 137, 161, 171, 177, 217]
REPAIR_ROWS = [9, 52, 244]

ZWJ = 0x200D
VS16 = 0xFE0F
RABBIT_FACE = 0x1F430
RABBIT = 0x1F407
BUNNY_PEOPLE = 0x1F46F
EAR = 0x1F442
PERSON = 0x1F9D1
MAN = 0x1F468
WOMAN = 0x1F469
BASES = [PERSON, MAN, WOMAN]
FEMALE_SIGN = 0x2640
MALE_SIGN = 0x2642

# Seat 005/018 normalization constants, copied in substance.
VS_ALL = (0xFE0E, 0xFE0F)
TONES = range(0x1F3FB, 0x1F400)
HAIR = (0x1F9B0, 0x1F9B1, 0x1F9B2, 0x1F9B3)
GENDER_SIGNS = (0x2640, 0x2642)
DIRECTION = 0x27A1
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

# As-transcribed rows (seat 002 CSV; asserted against the file).
ORIGINALS = {
    9: (PERSON, 0x1F3FC, ZWJ, RABBIT_FACE, ZWJ, PERSON, 0x1F3FF,
        ZWJ, RABBIT_FACE),
    52: (MAN, 0x1F3FF, ZWJ, RABBIT_FACE, ZWJ, MAN, 0x1F3FE,
         ZWJ, RABBIT_FACE),
    244: (WOMAN, 0x1F3FC, ZWJ, RABBIT_FACE, ZWJ, WOMAN, 0x1F3FD,
          ZWJ, RABBIT_FACE),
}
# Per row: (base, tone1 value 1..5, tone2 value 1..5).
ROW_PARAMS = {9: (PERSON, 2, 5), 52: (MAN, 5, 4), 244: (WOMAN, 2, 3)}


def tone_cp(value):
    return 0x1F3FA + value


def half(base, tone_value):
    if tone_value == 0:
        return [base]
    return [base, tone_cp(tone_value)]


def canonical(base1, base2, tone1, tone2, rabbit):
    return tuple(half(base1, tone1) + [ZWJ, rabbit, ZWJ]
                 + half(base2, tone2))


def load_rows():
    with open(CSV_PATH, newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    rows.sort(key=lambda row: int(row["index"]))
    assert len(rows) == 256, "expected 256 transcription rows"
    parsed = []
    for pos, row in enumerate(rows, start=1):
        assert int(row["index"]) == pos, "indices must be 1..256"
        arm = row["arm"].strip()
        assert arm == ("A" if pos % 2 == 1 else "B"), "arm parity"
        cps = tuple(int(tok, 16) for tok in row["codepoints_hex"].split())
        assert cps, "row without codepoints"
        parsed.append((pos, arm, cps))
    assert sum(1 for item in parsed if item[1] == "A") == 128
    assert sum(1 for item in parsed if item[1] == "B") == 128
    by_pos = dict((pos, cps) for pos, arm, cps in parsed)
    for pos in REPAIR_ROWS:
        assert by_pos[pos] == ORIGINALS[pos], "original row mismatch"
        assert pos not in SEL9, "repair row must not be a sel9 row"
    return parsed


def repair_forms(pos):
    """List of (label, codepoint tuple), deduplicated by tuple."""
    base, tone1, tone2 = ROW_PARAMS[pos]
    forms = []
    seen = set()

    def add(label, cps):
        cps = tuple(cps)
        if cps not in seen:
            seen.add(cps)
            forms.append((label, cps))

    canon = canonical(base, base, tone1, tone2, RABBIT_FACE)
    original = ORIGINALS[pos]
    add("canonical_tail_drop", canon)
    add("original_as_transcribed", original)
    # All ordered base pairs, transcribed tones.
    for base1 in BASES:
        for base2 in BASES:
            add("base_pair", canonical(base1, base2, tone1, tone2,
                                       RABBIT_FACE))
    # Tone grid: each tone within one step of transcribed.
    near1 = [v for v in (tone1 - 1, tone1, tone1 + 1) if 1 <= v <= 5]
    near2 = [v for v in (tone2 - 1, tone2, tone2 + 1) if 1 <= v <= 5]
    for value1 in near1:
        for value2 in near2:
            add("tone_near_grid",
                canonical(base, base, value1, value2, RABBIT_FACE))
    # Tone drops, swap, both-equal.
    add("tone_drop_first", canonical(base, base, 0, tone2, RABBIT_FACE))
    add("tone_drop_second", canonical(base, base, tone1, 0, RABBIT_FACE))
    add("tone_drop_both", canonical(base, base, 0, 0, RABBIT_FACE))
    add("tone_swap", canonical(base, base, tone2, tone1, RABBIT_FACE))
    for value in range(1, 6):
        add("tone_both_equal",
            canonical(base, base, value, value, RABBIT_FACE))
    # Component-order swaps and structural drops.
    add("swapped_halves_with_tail",
        canonical(base, base, tone2, tone1, RABBIT_FACE)
        + (ZWJ, RABBIT_FACE))
    add("rabbit_first", [RABBIT_FACE, ZWJ] + half(base, tone1)
        + [ZWJ] + half(base, tone2))
    add("rabbit_first_double", [RABBIT_FACE, ZWJ] + half(base, tone1)
        + [ZWJ, RABBIT_FACE, ZWJ] + half(base, tone2))
    add("pair_then_rabbit", half(base, tone1) + [ZWJ]
        + half(base, tone2) + [ZWJ, RABBIT_FACE])
    add("zwj_drop_all", half(base, tone1) + [RABBIT_FACE]
        + half(base, tone2))
    add("zwj_drop_first", half(base, tone1) + [RABBIT_FACE, ZWJ]
        + half(base, tone2))
    add("zwj_drop_second", half(base, tone1) + [ZWJ, RABBIT_FACE]
        + half(base, tone2))
    add("rabbit_dropped", half(base, tone1) + [ZWJ] + half(base, tone2))
    add("single_half_first", half(base, tone1) + [ZWJ, RABBIT_FACE])
    add("single_half_second", half(base, tone2) + [ZWJ, RABBIT_FACE])
    # Rabbit replaced by plausible alternatives.
    for alt in (RABBIT, BUNNY_PEOPLE, EAR):
        add("rabbit_replaced", canonical(base, base, tone1, tone2, alt))
    for alt in (RABBIT, BUNNY_PEOPLE):
        add("rabbit_replaced_tailed",
            canonical(base, base, tone1, tone2, alt) + (ZWJ, alt))
    # Legacy whole-row bunny-people forms.
    add("legacy_plain", [BUNNY_PEOPLE])
    add("legacy_vs16", [BUNNY_PEOPLE, VS16])
    add("legacy_female", [BUNNY_PEOPLE, ZWJ, FEMALE_SIGN, VS16])
    add("legacy_male", [BUNNY_PEOPLE, ZWJ, MALE_SIGN, VS16])
    add("legacy_tone", [BUNNY_PEOPLE, tone_cp(tone1)])
    # VS16 insertions: after each canonical component, tailed end.
    for cut in (1, 2, 4, 6, 7):
        add("vs16_insert", canon[:cut] + (VS16,) + canon[cut:])
    add("vs16_tailed_end", original + (VS16,))
    # Gender-sign suffix on canonical.
    add("gender_suffix_female", canon + (ZWJ, FEMALE_SIGN, VS16))
    add("gender_suffix_male", canon + (ZWJ, MALE_SIGN, VS16))
    return forms


def core_forms(pos, forms):
    """The 6 cross-product forms for one row, all in the full set."""
    base, tone1, tone2 = ROW_PARAMS[pos]
    canon = canonical(base, base, tone1, tone2, RABBIT_FACE)
    alternate = PERSON if base != PERSON else WOMAN
    legacy = [BUNNY_PEOPLE]
    if base == MAN:
        legacy = [BUNNY_PEOPLE, ZWJ, MALE_SIGN, VS16]
    elif base == WOMAN:
        legacy = [BUNNY_PEOPLE, ZWJ, FEMALE_SIGN, VS16]
    core = [
        canon,
        ORIGINALS[pos],
        canonical(alternate, alternate, tone1, tone2, RABBIT_FACE),
        canonical(base, base, 0, 0, RABBIT_FACE),
        canon[:4] + (VS16,) + canon[4:],
        tuple(legacy),
    ]
    assert len(set(core)) == 6, "core forms must be distinct"
    known = set(cps for label, cps in forms)
    for cps in core:
        assert cps in known, "core form outside the repair set"
    return core


def classify_rgi(pos, cps):
    """Pattern-only RGI-ness label; see module docstring for limits."""
    if cps == ORIGINALS[pos]:
        return "known_non_rgi_original"
    if cps in ((BUNNY_PEOPLE,), (BUNNY_PEOPLE, VS16),
               (BUNNY_PEOPLE, ZWJ, FEMALE_SIGN, VS16),
               (BUNNY_PEOPLE, ZWJ, MALE_SIGN, VS16)):
        return "legacy_bunny_people_pattern"
    # Tail-dropped bunny pair: base tone ZWJ rabbit-face ZWJ base tone.
    if (len(cps) == 7 and cps[0] in BASES and cps[1] in TONES
            and cps[2] == ZWJ and cps[3] == RABBIT_FACE
            and cps[4] == ZWJ and cps[5] in BASES and cps[6] in TONES):
        return "bunny_pair_pattern_both_tones"
    if (len(cps) in (5, 6) and cps[0] in BASES
            and RABBIT_FACE in cps and cps.count(ZWJ) == 2):
        return "bunny_pair_pattern_tone_missing"
    return "no_known_pattern"


def strip_tone(cps):
    return tuple(cp for cp in cps if cp not in TONES)


def strip_vs(cps):
    return tuple(cp for cp in cps if cp not in VS_ALL)


def strip_gender(cps):
    out = []
    for cp in cps:
        if cp in GENDER_SIGNS:
            if out and out[-1] == ZWJ:
                out.pop()
            continue
        out.append(PERSON_MAP.get(cp, cp))
    return tuple(out)


def strip_hair(cps):
    out = []
    for cp in cps:
        if cp in HAIR:
            if out and out[-1] == ZWJ:
                out.pop()
            continue
        out.append(cp)
    return tuple(out)


def strip_direction(cps):
    out = []
    for cp in cps:
        if cp == DIRECTION:
            if out and out[-1] == ZWJ:
                out.pop()
            continue
        out.append(cp)
    return tuple(out)


def full_equivalence(cps):
    return strip_direction(strip_hair(strip_gender(
        strip_vs(strip_tone(cps)))))


def base_gender_neutral(cps):
    return (PERSON_MAP.get(cps[0], cps[0]),)


def class_data(glyphs, key_fn):
    keys = [key_fn(cps) for cps in glyphs]
    ids = {}
    stream = []
    for key in keys:
        if key not in ids:
            ids[key] = len(ids)
        stream.append(ids[key])
    return len(ids), bytes(stream)


def fold32(stream, op):
    out = bytearray(WINDOW)
    for index, value in enumerate(stream):
        slot = index % WINDOW
        if op == "xor":
            out[slot] ^= value
        else:
            out[slot] = (out[slot] + value) & 0xFF
    return bytes(out)


def low_stream(glyphs, variant):
    out = bytearray()
    spans = []
    for cps in glyphs:
        start = len(out)
        if variant == "all_cp":
            for cp in cps:
                out.append(cp & 0xFF)
        else:
            out.append(cps[0] & 0xFF)
        spans.append((start, len(out)))
    return bytes(out), spans


def main():
    start_time = time.monotonic()
    rows = load_rows()
    header, r_value, s_value = oracle.decode_signature()
    s_sig = list(s_value.to_bytes((s_value.bit_length() + 7) // 8, "big"))
    assert header == 39, "signature header anchor"
    assert s_sig == [0x5B, 0x89, 0x0B, 0x29, 0x2B, 0xA1, 0xAB, 0xD9, 0xB1]
    assert sorted(s_sig) == SEL9, "sel9 anchor"
    print("rows=256 armA=128 armB=128 header=" + str(header))
    print("sel9=" + ",".join(str(pos) for pos in SEL9))

    gen = oracle.mul_jac(1)
    assert gen == oracle.G
    assert oracle.mul_jac(2) == oracle.mul(2)
    assert gen[0] % oracle.N != r_value
    assert not oracle.is_hit(1)
    oracle.decompress(bytes([0x03]) + H_BODY)
    print("control_ok=True h_on_curve=True")

    by_pos = dict((pos, cps) for pos, arm, cps in rows)
    arm_of = dict((pos, arm) for pos, arm, cps in rows)
    base_glyphs = [by_pos[pos] for pos in range(1, 257)]

    def h_body(glyphs):
        body = bytearray()
        for pos in SEL9:
            for cp in glyphs[pos - 1]:
                body.append(cp & 0xFF)
        return bytes(body)

    assert h_body(base_glyphs) == H_BODY, "baseline H reproduction"
    print("baseline_h_exact=True")

    # Class-count control on the raw transcription (seat 018 anchors).
    full_count, _stream = class_data(base_glyphs, full_equivalence)
    base_count, _stream = class_data(base_glyphs, base_gender_neutral)
    assert full_count == 153, "full-equivalence class anchor"
    assert base_count == 129, "base class anchor"
    print("baseline_classes full=" + str(full_count)
          + " base=" + str(base_count))

    # Repair forms per row plus pattern census.
    forms_by_row = {}
    core_by_row = {}
    canon_by_row = {}
    for pos in REPAIR_ROWS:
        forms = repair_forms(pos)
        forms_by_row[pos] = forms
        core_by_row[pos] = core_forms(pos, forms)
        canon_by_row[pos] = [cps for label, cps in forms
                             if label == "canonical_tail_drop"][0]
        census = Counter(classify_rgi(pos, cps) for label, cps in forms)
        labels = Counter(label for label, cps in forms)
        print("row=" + str(pos) + " arm=" + arm_of[pos]
              + " forms=" + str(len(forms))
              + " core=" + str(len(core_by_row[pos])))
        for name in sorted(census):
            print("  rgi_pattern " + name + "=" + str(census[name]))
        for name in sorted(labels):
            print("  form_label " + name + "=" + str(labels[name]))
        assert classify_rgi(pos, ORIGINALS[pos]) == "known_non_rgi_original"
        assert classify_rgi(pos, canon_by_row[pos]) == \
            "bunny_pair_pattern_both_tones"

    # Distinct repaired transcriptions: single tier + capped cross.
    transcriptions = {}
    for pos in REPAIR_ROWS:
        for label, cps in forms_by_row[pos]:
            choice = tuple(cps if row == pos else canon_by_row[row]
                           for row in REPAIR_ROWS)
            transcriptions[choice] = "single"
    single_count = len(transcriptions)
    cross_generated = 0
    for form9 in core_by_row[9]:
        for form52 in core_by_row[52]:
            for form244 in core_by_row[244]:
                cross_generated += 1
                choice = (form9, form52, form244)
                if choice not in transcriptions:
                    transcriptions[choice] = "cross"
    assert cross_generated == 216, "cross product cap 6^3"
    all_canon = tuple(canon_by_row[pos] for pos in REPAIR_ROWS)
    all_original = tuple(ORIGINALS[pos] for pos in REPAIR_ROWS)
    assert all_canon in transcriptions, "all-canonical control present"
    assert all_original in transcriptions, "all-original control present"
    print("transcriptions single_tier=" + str(single_count)
          + " cross_generated=" + str(cross_generated)
          + " distinct=" + str(len(transcriptions)))

    candidates = set()
    family_gen = Counter()
    family_new = Counter()
    skipped_zero = [0]

    def offer_scalar(value, family):
        family_gen[family] += 1
        value %= oracle.N
        if value == 0:
            skipped_zero[0] += 1
        elif value not in candidates:
            candidates.add(value)
            family_new[family] += 1

    def offer_bytes(data, family):
        assert len(data) == WINDOW, family + " assembly must be 32 bytes"
        offer_scalar(int.from_bytes(data, "big"), family)
        offer_scalar(int.from_bytes(data, "little"), family)

    class_counts = Counter()
    h_exact = 0
    canon_classes = None
    for choice in transcriptions:
        glyphs = list(base_glyphs)
        for pos, cps in zip(REPAIR_ROWS, choice):
            glyphs[pos - 1] = cps
        # H anchor: repair rows are outside sel9, body cannot move.
        assert h_body(glyphs) == H_BODY, "H moved under repair"
        h_exact += 1

        # Class counts plus class-id stream folds.
        full_n, full_ids = class_data(glyphs, full_equivalence)
        base_n, base_ids = class_data(glyphs, base_gender_neutral)
        class_counts[(full_n, base_n)] += 1
        if choice == all_canon:
            canon_classes = (full_n, base_n)
        for ids in (full_ids, base_ids):
            offer_bytes(fold32(ids, "xor"), "class_id_fold")
            offer_bytes(fold32(ids, "add"), "class_id_fold")

        # Contiguous low-byte windows touching a repaired span.
        arm_glyphs = {
            "A": [glyphs[pos - 1] for pos in range(1, 257, 2)],
            "B": [glyphs[pos - 1] for pos in range(2, 257, 2)],
        }
        arm_index = dict((pos, (pos - 1) // 2) for pos in REPAIR_ROWS)
        for variant in ("all_cp", "first_cp"):
            family = "windows_" + variant
            stream, spans = low_stream(glyphs, variant)
            offsets = set()
            for pos in REPAIR_ROWS:
                span_start, span_end = spans[pos - 1]
                low = max(0, span_start - WINDOW + 1)
                high = min(span_end - 1, len(stream) - WINDOW)
                for offset in range(low, high + 1):
                    offsets.add(offset)
            for offset in sorted(offsets):
                offer_bytes(stream[offset:offset + WINDOW], family)
            for arm in ("A", "B"):
                stream, spans = low_stream(arm_glyphs[arm], variant)
                offsets = set()
                for pos in REPAIR_ROWS:
                    if arm_of[pos] != arm:
                        continue
                    span_start, span_end = spans[arm_index[pos]]
                    low = max(0, span_start - WINDOW + 1)
                    high = min(span_end - 1, len(stream) - WINDOW)
                    for offset in range(low, high + 1):
                        offsets.add(offset)
                for offset in sorted(offsets):
                    offer_bytes(stream[offset:offset + WINDOW], family)

        # Arm assemblies: wrap-folds of full/arm streams, sel9 body.
        full_stream, _spans = low_stream(glyphs, "all_cp")
        offer_bytes(fold32(full_stream, "xor"), "arm_assemblies")
        offer_bytes(fold32(full_stream, "add"), "arm_assemblies")
        for arm in ("A", "B"):
            stream, _spans = low_stream(arm_glyphs[arm], "all_cp")
            offer_bytes(fold32(stream, "xor"), "arm_assemblies")
            offer_bytes(fold32(stream, "add"), "arm_assemblies")
            stream, _spans = low_stream(arm_glyphs[arm], "first_cp")
            offer_bytes(fold32(stream, "xor"), "arm_assemblies")
        offer_bytes(H_BODY, "arm_assemblies")

    assert h_exact == len(transcriptions), "H exact on every repair"
    print("h_exact=" + str(h_exact) + "/" + str(len(transcriptions)))
    print("all_canonical_classes full=" + str(canon_classes[0])
          + " base=" + str(canon_classes[1]))
    for pair in sorted(class_counts):
        print("class_counts full=" + str(pair[0]) + " base=" + str(pair[1])
              + " transcriptions=" + str(class_counts[pair]))

    generated = sum(family_gen.values())
    unique = len(candidates)
    for family in sorted(family_gen):
        print("family " + family + " generated=" + str(family_gen[family])
              + " new_unique=" + str(family_new[family]))
    print("generated=" + str(generated) + " unique=" + str(unique)
          + " skipped_zero=" + str(skipped_zero[0])
          + " unique_cap=" + str(UNIQUE_CAP))
    assert unique < UNIQUE_CAP, "unique scalar cap exceeded"

    hits_k = 0
    hits_d = 0
    for scalar in candidates:
        point = oracle.mul_jac(scalar)
        if point is not None and point[0] % oracle.N == r_value:
            hits_k += 1
            print("HIT role=k")
        if point is not None and \
                oracle.compress(point) == oracle.TARGET_PUBKEY:
            if oracle.is_hit(scalar):
                hits_d += 1
                print("HIT role=d")
    hits = hits_k + hits_d
    elapsed = time.monotonic() - start_time
    print("summary repairs=" + str(sum(len(forms_by_row[pos])
                                       for pos in REPAIR_ROWS))
          + " transcriptions=" + str(len(transcriptions))
          + " generated=" + str(generated)
          + " unique=" + str(unique)
          + " hits=" + str(hits)
          + " hits_k=" + str(hits_k)
          + " hits_d=" + str(hits_d)
          + " elapsed_s=" + format(elapsed, ".1f"))


if __name__ == "__main__":
    main()
