#!/usr/bin/env python3
"""Seat 002: validate the 256-emoji transcription CSV and print stats.

Source (community claim, not trusted): SecretAdmirere, Bitcointalk
topic 5584952 page 2, 2026-08-22, draw order "1 - in-out A,B".
The glyph column preserves that post's notation verbatim
(e.g. u1F468_u2696.2); codepoints_hex is the reconstructed Unicode
sequence (tone digit 1-5 -> U+1F3FB..U+1F3FF, .0 -> default/no
modifier, .W/.M -> ZWJ U+2640/U+2642 U+FE0F, .u27A1 -> ZWJ U+27A1
U+FE0F, underscore -> ZWJ profession/hair component).

No candidate keys are generated here; this seat only validates data.
"""
import csv
import os
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(HERE, "transcription.csv")

TONE_BY_CODEPOINT = {
    0x1F3FB: "light",
    0x1F3FC: "medium-light",
    0x1F3FD: "medium",
    0x1F3FE: "medium-dark",
    0x1F3FF: "dark",
}
# Components removed for the tone/gender/direction-stripped
# "equivalence" view: skin-tone modifiers, VS16, gender signs,
# facing-right arrow, and the ZWJ joiners themselves.
STRIP_CODEPOINTS = set(TONE_BY_CODEPOINT) | {0xFE0F, 0x2640, 0x2642,
                                              0x27A1, 0x200D}


def duplicate_groups(values):
    counts = Counter(values)
    return {value: n for value, n in sorted(counts.items()) if n > 1}


def main():
    with open(CSV_PATH, newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))

    attempts = len(rows)
    print(f"rows={attempts}")

    indices = [int(row["index"]) for row in rows]
    contiguous = indices == list(range(1, len(rows) + 1))
    print(f"indices_contiguous_1_to_{len(rows)}={contiguous}")
    assert contiguous, "indices are not contiguous from 1"
    assert attempts == 256, "expected exactly 256 transcription rows"

    arm_counts = Counter(row["arm"] for row in rows)
    print(f"arm_counts={dict(sorted(arm_counts.items()))}")
    assert arm_counts == {"A": 128, "B": 128}, "expected 128 per arm"
    alternating = all(
        row["arm"] == ("A" if int(row["index"]) % 2 == 1 else "B")
        for row in rows
    )
    print(f"arm_alternates_with_index_parity={alternating}")
    assert alternating, "arm does not alternate A/B with index parity"

    confidence_counts = Counter(row["confidence"] for row in rows)
    print(f"confidence_counts={dict(sorted(confidence_counts.items()))}")
    assert set(confidence_counts) <= {"high", "medium", "low"}

    skin_row_counts = Counter(row["skin_tone"] for row in rows)
    print(f"skin_tone_row_counts={dict(sorted(skin_row_counts.items()))}")
    tone_tokens = Counter()
    for row in rows:
        if row["skin_tone"] not in ("none", "default"):
            tone_tokens.update(row["skin_tone"].split("+"))
    print(f"skin_tone_token_counts={dict(sorted(tone_tokens.items()))}")
    print(f"skin_tone_tokens_total={sum(tone_tokens.values())}")

    glyphs = [row["glyph"] for row in rows]
    names = [row["name"] for row in rows]
    sequences = []
    for row in rows:
        seq = tuple(int(part, 16) for part in row["codepoints_hex"].split())
        assert seq, "empty codepoints_hex"
        assert all(0 < cp <= 0x10FFFF for cp in seq), "codepoint out of range"
        sequences.append(seq)

    # Cross-check: tone modifiers inside codepoints_hex must match the
    # skin_tone column token-for-token (default/none -> no modifier).
    tone_mismatches = []
    for row, seq in zip(rows, sequences):
        in_seq = [TONE_BY_CODEPOINT[cp] for cp in seq
                  if cp in TONE_BY_CODEPOINT]
        if row["skin_tone"] in ("none", "default"):
            expected = []
        else:
            expected = row["skin_tone"].split("+")
        if in_seq != expected:
            tone_mismatches.append(int(row["index"]))
    print(f"tone_column_vs_codepoints_mismatches={tone_mismatches}")
    assert not tone_mismatches, "skin_tone column disagrees with codepoints"

    cp_len_counts = Counter(len(seq) for seq in sequences)
    print(f"codepoint_length_counts={dict(sorted(cp_len_counts.items()))}")
    utf8_len_counts = Counter(
        len("".join(chr(cp) for cp in seq).encode("utf-8"))
        for seq in sequences
    )
    print(f"utf8_byte_length_counts={dict(sorted(utf8_len_counts.items()))}")
    total_utf8 = sum(
        len("".join(chr(cp) for cp in seq).encode("utf-8"))
        for seq in sequences
    )
    print(f"total_utf8_bytes_all_rows={total_utf8}")

    glyph_dups = duplicate_groups(glyphs)
    seq_dups = duplicate_groups(sequences)
    name_dups = duplicate_groups(names)
    print(f"unique_glyphs={len(set(glyphs))} duplicate_glyph_groups={glyph_dups}")
    print(f"unique_codepoint_sequences={len(set(sequences))} "
          f"duplicate_sequence_groups={len(seq_dups)}")
    print(f"unique_names={len(set(names))} duplicate_name_groups={name_dups}")

    first_cp = [seq[0] for seq in sequences]
    first_dups = duplicate_groups(first_cp)
    print(f"unique_first_codepoints={len(set(first_cp))} "
          f"duplicate_first_codepoint_groups={len(first_dups)}")
    biggest = sorted(first_dups.items(), key=lambda item: -item[1])[:10]
    print("largest_first_codepoint_groups="
          + ",".join(f"{cp:04X}x{n}" for cp, n in biggest))

    normalized = [
        tuple(cp for cp in seq if cp not in STRIP_CODEPOINTS)
        for seq in sequences
    ]
    norm_dups = duplicate_groups(normalized)
    print(f"unique_normalized_sequences={len(set(normalized))} "
          f"duplicate_normalized_groups={len(norm_dups)}")
    print("normalized_collapsed_rows="
          f"{sum(n - 1 for n in norm_dups.values())}")

    # Byte-encoding question: 256 rows can carry bytes 0-255 by index
    # trivially; by glyph identity only if every glyph is unique; by
    # normalized (tone/gender-stripped) identity only if that view is
    # also collision-free.
    print(f"byte_by_index_possible={attempts == 256}")
    print(f"byte_by_glyph_identity_possible={len(set(glyphs)) == 256}")
    print(f"byte_by_normalized_identity_possible={len(set(normalized)) == 256}")

    missing = [row["index"] for row in rows
               if row["glyph"].strip().lower() == "missing"]
    print(f"missing_rows={missing}")
    print(f"attempts={attempts} hits=0")


if __name__ == "__main__":
    main()
