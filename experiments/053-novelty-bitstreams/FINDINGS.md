# Seat 053 — Novelty / first-occurrence bitstreams

Status: **designed, CI-pending.** No local execution was performed
(CI-only law). Counts below are exact by construction; the verdict
becomes final only when CI prints it on the integrating commit.
A hit prints `HIT` + count only — never the scalar, channel or
family, never a WIF.

## Hypothesis

The spiral may carry `k` (or `d`) in *where glyphs are new* rather
than in what they are. One novelty bit per draw-order position is
exactly 256 bits = 32 bytes — an exact-form scalar needing no
hashing, padding or truncation choices, matching the author's "no
hashing" and the inside-out draw order already proven load-bearing
(sel9). The base+gender-neutral level has ~129 classes over 256
positions (mean size ≈ 1.984), so its first-occurrence stream is
near half ones — the right density for a scalar bitstream — while
the 153-class full equivalence is the non-pow2 control level.

Why the dead list does not already kill it: seat 018 packed
class-*id* streams and tone/gender streams, seat 026 took bit
planes of glyph byte streams, seat 043 packed pair-*relation*
bits. None packed the first/last-occurrence pattern itself, its
arm halves, or occurrence-parity bits.

## Equivalence levels (normalization, explicit)

Keys per position from `transcription.csv` codepoints. Class
counts are **printed by CI, not asserted** (only 256 rows and
alternating A/B arms are asserted); expected values from seats
005/018 are noted where they exist.

| Level | Key definition | Expected classes |
|---|---|---|
| `exact_raw` | full codepoint tuple as transcribed | — |
| `tone_vs_stripped` | skin-tone modifiers (U+1F3FB–U+1F3FF) and VS15/VS16 (U+FE0E/U+FE0F) removed | — |
| `neutral_zwj_gender` | tones + VS removed; gender signs U+2640/U+2642 removed together with a directly preceding ZWJ U+200D (no dangling joiner) | — |
| `full_equivalence` | seat 005/018: tone+VS stripped, gender sign + preceding ZWJ removed, person map applied (man/woman→person, old man/woman→older person, boy/girl→child, prince/princess→crown, blond/bearded person→person, woman dancing→man dancing, pregnant man/woman→pregnant person, Santa/Mrs Claus→person, veil/tuxedo→person), hair components U+1F9B0–U+1F9B3 + preceding ZWJ removed, facing-right U+27A1 + preceding ZWJ removed | 153 |
| `base_raw` | first codepoint only | — |
| `base_gender_neutral` | first codepoint through the person map | 129 |

If CI prints counts differing from 153/129, the transcription or
this reimplementation has drifted and every exact-form conclusion
is conditional on the printed counts, as with every seat since 002.

## Method (`run.py`, deterministic, pure stdlib, no network)

**18 bit channels per level** (108 total), each 256 bits in draw
order: `first`, `last`, `singleton`, `in_repeat_class`,
`occ_parity` (0-based occurrence index odd), `size_parity` (class
size odd), `second_occ`, `occ_ge2`, `penultimate`,
`prev_same_adjacent` (repeat-of-previous), `prev_same_arm` (same
key two positions back), `next_same_adjacent`, `first_in_arm`,
`seen_other_arm_before`, `distinct_parity_sofar` (parity of
distinct classes seen up to and including here),
`repeat_parity_sofar`, `first_or_last`, `middle_occurrence`.
Complements (`repeat` = ¬`first`, `seen_same_arm_before` =
¬`first_in_arm`) are covered by the inverted packing forms. CI
prints per-level class count and channel popcount range, so a
degenerate channel is visible rather than silently counted.
Construction tautologies asserted: popcount(`first`) =
popcount(`last`) = class count, per level.

| Family | Construction | Generated |
|---|---|---|
| `exact_forms` | 108 channels × 6: MSB pack (bit i → 2^(255−i)), LSB pack (bit i → 2^i; identical to reversed order packed MSB), inverted MSB, inverted LSB, byte-order-reversed MSB, per-byte bit-reversed MSB | 648 |
| `rotations` | 108 × 17 constants × {MSB, inverted MSB}, rotated left within 256 bits. Constants: sel9/s-byte values {11, 41, 43, 91, 137, 161, 171, 177, 217}, date constants {5, 6, 26, 2026 mod 256 = 234, (2026+6+5) mod 256 = 241, 20260605 mod 256 = 253}, {1, 128} | 3,672 |
| `arm_halves` | 108 × 9: `A‖B`, `B‖A`, inv(`A‖B`), inv(`B‖A`), (`A` XOR `B`) tiled, (`A` AND `B`) tiled, (`A` OR `B`) tiled, `A` tiled, `B` tiled — A/B are the 128-bit MSB packs of odd/even position bits. Interleaving A/B reproduces the full MSB pack, so it is not a separate form | 972 |
| `cross_logic` | primary channels (`first`/`last`/`occ_parity` × 6 levels = 18), unordered pairs × {XOR, AND, OR} on full 256-bit MSB packs | 459 |
| `cross_halves` | ordered primary pairs: A-half of X ‖ B-half of Y | 306 |
| **Total** | | **6,057** |

Generated and per-family counts are asserted in-script.
Candidates are deduplicated globally by scalar value mod n (zero
skipped and counted); each unique scalar gets one
`oracle.mul_jac`, checked as both `k` (`x mod n == r`, which also
covers `−k`) and `d` (compressed point == target pubkey, or
prefix-flipped == target, which covers `−d` at no extra mul).
Unique count, skipped-zero count, mul count, `hits_k`, `hits_d`,
`hits` and elapsed seconds are printed by CI. Budget: ≤ 6,057
muls worst case, inside the 45 s seat limit by the seat 013
precedent (11,724 unique muls).

Controls asserted (proven invariants only): 256 rows, indices
1–256, arms alternating A/B, header 39, `s` bytes
`5b890b292ba1abd9b1`, sel9 = [11, 41, 43, 91, 137, 161, 171, 177,
217] all arm A, sel9 low bytes reproduce the H body byte-for-byte,
`mul_jac(1) == G`, `is_hit(1)` false. Class counts are printed,
not asserted. Any control failure invalidates the run.

Known limits, stated not hidden: novelty is defined on the
transcription, so a misread tone/base flips first/last bits at
two positions (error-tolerant novelty neighbourhoods are not
searched); rotations are applied to MSB/inverted-MSB only, not to
LSB or arm-half forms; cross-channel logic is restricted to the
18 primary channels; novelty relative to a *rotated or reversed
scan* is only covered through `last` and the LSB/reversed pack.

## Verdict (CI-pending)

Expected: `hits=0`, exit 0. A negative closes novelty-bitstream
exact forms in the tested shapes — 18 channels × 6 equivalence
levels, MSB/LSB/inverted/byte-reversed packs, sel9/date rotations,
arm-half concatenation and XOR/AND/OR tiling, and primary-channel
cross logic — conditional on the transcription and the stated
normalizations. It does not close novelty bits weighted or
selected by sel9, novelty under other equivalence definitions
(e.g. grey-value classes), or error-tolerant variants.

If `HIT`: owner-only private report per law; nothing about the
value, channel or family goes in this file or the CI log. A
`k`-hit still needs exact `z` to extract `d`.

## Next step

Read CI output: control line, per-level class counts (153/129
reproduced?), popcount ranges (degenerate channels?), per-family
generated/unique, `unique`, `skipped_zero`, `hits_k`/`hits_d`/
`hits`, elapsed. If negative, do not re-run novelty packs in these
forms; the untested novelty-adjacent space is sel9-selected
novelty positions and grey-class novelty.
