# Seat 022 — sel9 error neighbourhood

## Hypothesis

Seat 003 proved the inside-out point H byte-for-byte from the
transcription: s-bytes as 1-based positions, draw-ascending
11, 41, 43, 91, 137, 161, 171, 177, 217, one low byte per codepoint,
32-byte body + prefix `03`, on-curve. But seats 002/016 warn the
transcription is a community claim whose skin tones are its least
reliable field (~97% recoloring claim; tone-vs-grey correlation
chance-level), and seat 015 found H has no checksum-like redundancy
(~50% on-curve under perturbation). Two readings therefore compete:

1. The sel9 rows are exactly right, H is as claimed, and its role is
   still to be found elsewhere (transform / arm-A assembly families).
2. One sel9 row is mis-transcribed (tone, gender, modifier, or glyph
   identity / position), the claimed H is the artefact of that error,
   and the true sel9 stream — one perturbation away — is the hidden
   scalar `k` (checkable z-free via `x(k·G) mod n == r`) or `d`
   directly (oracle vs target pubkey).

This seat enumerates the full 1-error neighbourhood of the sel9 rows
and tests both the H-body consequences and the scalar readings.
Note the asymmetry: the baseline body already matches the claimed H
32/32, so no perturbation can match it *better* — the H-side question
is whether any perturbation *also* matches exactly or stays on-curve
at a rate above the ~50% coin flip seat 015 predicts, which would
weaken "on-curve" as evidence that the sel9 transcription is exact.

## Method

Input: `../002-emoji-transcription/transcription.csv` (256 rows
asserted); sel9 positions re-derived from the signature's 9
significant `s` bytes and asserted equal to
[11, 41, 43, 91, 137, 161, 171, 177, 217]. Baseline body asserted
equal to the claimed H body and on-curve before any perturbation is
generated, so transcription drift fails loudly instead of silently
shifting the neighbourhood. Control: `mul_jac(1)` is the generator,
`is_hit(1)` false, `x(G) != r`.

Perturbations — exactly one selected row changed, other 8 fixed,
deduplicated by the full 9-row codepoint tuple:

- **Tone swaps 0–5:** state 0 = default (modifier removed), 1–5 =
  U+1F3FB..U+1F3FF. The 7 modifier-bearing rows (11, 41, 43, 91, 137,
  177, 217) swap to each of the other 5 states; the 2 modifier-less
  rows (161 grinning cat, 171 frowning face) gain each tone 1–5 after
  the base (non-RGI for those bases — included as byte perturbations,
  labelled `tone_add`).
- **Gender flips:** sign flip U+2640 ↔ U+2642 (rows 41, 137, 177);
  gendered-base swaps man/woman/person (row 217: U+1F468 → U+1F469,
  U+1F9D1); gender component (ZWJ + sign + VS16) removed where
  present, added (both signs) where absent.
- **VS16 add/remove:** each VS16 occurrence removed; VS16 inserted
  after the base and appended at the end, for every row.
- **Modifier removal:** each single ZWJ / gender-sign / facing-arrow
  codepoint removed; facing-right component (ZWJ + U+27A1 + VS16)
  removed from row 137 and appended to every row lacking it.
- **Neighbour-position substitutions:** whole glyph replaced by the
  transcription row at position ±1 and ±2 (tests off-by-one/two
  indexing or spiral-order slips; note 41+2 and 43−2 land on each
  other's rows).
- **Base ±1:** each non-modifier codepoint (facing arrow included)
  shifted by one — glyph misidentification to an adjacent codepoint.

Per unique perturbation the inside-out low-byte body is recomputed:
length, positional byte matches and common-prefix length vs the
claimed body, exact-body flag, and on-curve status when the body is
still 32 bytes (prefixes `02`/`03` are the two y-parities of one x,
so one residue check covers both; x ≥ p counted as off-curve).
Body x is also compared against `r` and the target pubkey x.

Scalar assembly: baseline plus every unique perturbation, 8
constructions each — low-byte and UTF-8 streams × draw-ascending and
s-byte order × big- and little-endian, whole stream mod n (no
hashing, per author constraint; length-changing perturbations still
assemble as whole-stream integers). Global dedup by scalar value;
one `oracle.mul_jac` per unique scalar serves both roles: d-hit iff
compressed point equals the target pubkey, k-hit iff
`x(k·G) mod n == r`. A hit prints `HIT` + role + construction label
only, never the value.

## Counts (by construction; CI prints the authoritative numbers)

| Family | Generated |
|---|---:|
| tone_swap (7 rows × 5 states) | 35 |
| tone_add (2 rows × 5 states) | 10 |
| gender_sign_flip | 3 |
| gender_base_swap | 2 |
| gender_component_remove / _add (6 rows × 2 signs) | 3 / 12 |
| vs16_remove / vs16_add (9 rows × 2 sites) | 6 / 18 |
| modifier_cp_remove (ZWJ 5 + gender 3 + facing 1) | 9 |
| facing_component_remove / _add | 1 / 8 |
| neighbour_sub (9 rows × 4 deltas) | 36 |
| base_pm1 (11 codepoints × 2) | 22 |
| **Total generated** | **165** |

Expected duplicates: 3 (VS16 after-base = appended on rows 161 and
171; row 217 base+1 = U+1F469 already produced by gender_base_swap),
so **162 unique perturbations** expected. Length-preserving (body
stays 32 bytes, on-curve check applies): tone replacements 28 +
gender sign flips 3 + gender-base swaps 2 + base ±1 22 + neighbour
substitutions with equal codepoint count 8 (11←12, 41←40, 91←89,
91←90, 161←162, 171←169, 217←215, 217←219) = 63 generated, **62
unique** after the row-217 duplicate; on-curve expectation ≈ half
(~31) if seat 015's coin-flip picture holds. Scalar side:
(162 + 1 baseline) × 8 = **1,304 generated**, unique ≤ that, muls
asserted ≤ 1,400 — a few seconds of CI, inside the ~45 s budget.
Exact-body perturbations expected: 0 (every family changes at least
one low byte or the length).

## Verdict

**UNVERIFIED until CI runs this exact file** (no local execution, per
law). Expected CI output: baseline 32/32 on-curve, `control_ok=True`,
per-family generated/unique/len32/on_curve/max_matches, the top-5
closest bodies, and either `hits=0` with exit 0 — excluding every
1-tone / 1-gender / 1-modifier / 1-glyph / neighbour-position error
in the sel9 rows as the hiding place of `k` or `d` under the 8
assemblies above, and (if the on-curve count lands near half of 62
with no exact-body perturbation) confirming that H's on-curve status
is ~1 bit of evidence, not a checksum — or a `HIT` line naming role
and construction (value never printed; the coordinator rebuilds it
privately from the label). A negative result does not touch 2-error
neighbourhoods, errors outside the sel9 rows, transform assemblies
of the unperturbed sel9 (Batch 03 sibling seat), or any construction
needing a hash or permutation.

## Next step

If negative: the sel9 transcription is either exact (H is real, role
open — push the transform/arm-A families) or wrong in ≥2 rows, which
the ~97% recoloring claim makes plausible for tones specifically
(~8 wrong rows in 256 ⇒ P(≥1 wrong in sel9) is substantial, but this
seat will have excluded the exactly-1 case for the scalar readings).
The bounded follow-up is a 2-tone-error sweep restricted to the 7
modifier-bearing sel9 rows (C(7,2) × 5 × 5 = 525 perturbations, same
assemblies, ~4,200 muls — coordinator approval, it borders the seat
budget), run only if the transform seat also comes back negative.
