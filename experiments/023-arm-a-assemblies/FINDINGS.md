# Seat 023 (Batch 03) — Arm-A-only assemblies

## Hypothesis

Seat 020's construction fingerprint: all 9 significant `s` bytes are
odd, so all 9 s-selected emojis sit on **arm A** (draw positions 11,
41, 43, 91, 137, 161, 171, 177, 217; arm indices 5, 20, 21, 45, 68,
80, 85, 88, 108) — p = 2^-9 if the bytes were uniform. Arm A (128
glyphs) may be the data arm, with arm B filler, decoy, or a second
channel, and `k` (Batch 01 algebra: author fixed image-encoded `k` +
tiny `s` + text, solved for `d`) may be assembled from arm A alone by
a non-contiguous rule. Seat 013 already excluded every contiguous
32-byte low-byte window/rotation of the arm-A streams, so this seat
tests only assemblies that are **not** contiguous reads: strides,
folds, XOR/add halves, interleavings, rotations, reversals,
position-weighted and polynomial assemblies, bit-plane/tone packings,
and sel9-anchored blocks/selectors. No hashing; one assembly + one
check, consistent with the author's ~4 ms claim. Each candidate is
checked as `k` (z-free: `x(scalar·G) mod n == r`) and as `d`
(compressed point == target pubkey, i.e. the `oracle.is_hit`
predicate, run as confirmation on any d-hit).

## Method

- Source: `experiments/002-emoji-transcription/transcription.csv`,
  arm-A rows only (asserted 128 glyphs at odd positions; sel9 all-odd
  asserted). Conditional on that transcription, tones included —
  fold/bit families are the most fragile to the ~3% recoloring error
  the author implies (seat 020 sensitivity).
- 14 arm-A streams in draw order: per-glyph 128-byte streams
  `base_low` (first-codepoint low byte, the seat-003 encoding layer),
  `last_low`, `mid_byte`, `high_byte`, `tone_byte` (skin-tone
  modifier 1–5, else 0), `second_low`, `cp_count`; all-codepoint
  `all_low` / `all_mid` (416 bytes each — exactly 13×32);
  codepoint-width `base3be` / `base3le` (384) and `all3be` (1248);
  `utf8` and `utf16le` encodings of the arm-A glyph strings.
- Byte assemblies offered big- and little-endian, taken mod `n`,
  globally deduplicated by scalar. Scalar assemblies (polynomial,
  weighted-sum, codepoint-sum, staged halves) offered once per
  construction. Controls assert Jacobian/affine agreement on scalars
  1–3 and that scalar 1 is neither a k- nor d-hit.
- A hit prints `HIT` + counts only: never the scalar, never the
  family/parameters that would reconstruct it. Exit 0 on a clean
  negative (and on a hit).

## Counts (exact by construction; CI prints the realised values)

| Family | Construction | Generated |
|---|---|---:|
| fold_permuted | 14 streams × 6 perms (identity, reversed, even/odd, odd/even, mod-4, halves-swap) × 3 fold ops (xor, add, alt-sub) wrap-folded to 32 × 2 endian | 504 |
| stride32 | 7 streams (5×128 + all_low/all_mid) × 2 directions × 10 strides (2,3,4,5,7,8,9,11,13,15) × 11 starts (0, 1, nine sel9 anchors) × 32 wrapping picks × 2 | 3,080 |
| stride64_fold | 7 × 2 dir × 4 strides (2,3,5,7) × 11 starts × 64 picks folded by halves (xor, add) × 2 | 2,464 |
| rotations_final | 8 canonical folded bases (base_low/all_low/tone_byte/utf8, xor+add) × 32 byte rotations × 2 | 512 |
| byte_bit | 8 bases × 9 per-byte transforms (rol 1–7, nibble-swap, bit-reverse) × 2 | 144 |
| sel9_anchored | 9 anchors × 3 placements (start/centred/end) × 6 block perms (even/odd, odd/even, halves-swap, quarter-rot 1/2, reverse-quarters) × 4 byte variants (base/last/mid/tone) × 2 | 1,296 |
| sel9_selector | 3 index formulas over sel9 arm indices × 10 steps × 4 variants × 2 | 240 |
| weighted_fold | 7 streams × 2 dir × 4 position weightings (xor i, add i, ×(i+1), xor tiled s) × fold xor/add × 2 | 224 |
| poly_scalar | 14 streams × 2 dir × 4 multipliers (33, 37, 131, 257) × combine add/xor, mod n | 224 |
| weighted_sum | 7 × 2 dir × 3 weights (i+1, (i+1)², 2i+1) | 42 |
| cp_scalar | codepoint sums / weighted sums / squares / product | 6 |
| bit_planes | 10 glyph features (tone, dark tone, ZWJ, VS16, ♀, ♂, ≥4 cps, base odd, base-low ≥128, modifier-second) × MSB/LSB pack × 4 tilings to 32 × 2 | 160 |
| tone_pack | nibble pack (tone, tone+1, tone^5; both orders; halves xor/add/sub) 36 + 3-bit pack (MSB/LSB, fold xor/add) 8 | 44 |
| staged_halves | 7 streams × 2 dir × xor/add halves staged 128→64→32 (5 streams) and 416→208→104→52→26 (2 streams), each stage BE+LE scalar | 144 |
| interleavings | 8 arm-A stream pairs (incl. base/reversed-base, all_low/reversed) × 2 orders × 4 reductions (fold xor/add, first-32, last-32 of the interleaving) × 2 | 128 |
| fold_geometry_128 | 7×128-byte streams × 3 geometries (halves, even/odd, mod-4 classes) × xor/add/sub down to 32 × 2 | 126 |
| **Total** | | **9,338** |

Unique scalars ≤ 9,338 (asserted generated == 9,338 in code);
oracle muls = unique + 3 controls, hard cap 10,000 asserted before
the loop — bounded to stay well under ~45 s in CI at pure-Python
Jacobian speed, per seat 013's budget. Overlap with earlier seats is
deliberately small: no contiguous windows (013), no complementary-247
readings (014), no equivalence-class streams (018); a handful of
exact forms (arm folds, one stride-4 offset set) coincide with seat
020's 46 real candidates and simply deduplicate within this seat's
count. Arm B is excluded entirely by design — A⊕B / A+B second-channel
assemblies are a different seat.

## Verdict

**UNVERIFIED until CI runs this exact file** (no local execution, per
law). Expected: `control_ok=True`, `generated=9338`, `unique<=9338`,
`oracle_muls<=9341`, and either `hits=0` — excluding every tested
non-contiguous arm-A assembly above as both `k` and `d`, conditional
on seat 002's arm-A transcription — or `HIT` (value withheld; a k-hit
then needs exact `z` to extract `d = (s·k − z)/r mod n`, tying into
the signed-text seats). A negative does **not** touch: arm-B or
A⊕B assemblies, sel9-body transforms / selected-glyph error
neighbourhoods (sibling Batch 03 seats), strided reads with starts
outside {0, 1, sel9 anchors}, or any assembly defeated by a
transcription error in arm A (folds and bit-planes die on a single
wrong glyph; stride/anchored families survive errors outside their
picked set).

## Next step

If negative, in author-plausibility order: (1) arm-B-as-second-channel
combinations the mission excluded here (k = armA fold ⊕ armB fold,
A/B interleaved folds) — the all-odd-s fingerprint says A is special,
not that B is empty; (2) exhaustive-start strided reads (all 128/416
starts at the most plausible strides 2, 3, 4) if CI budget allows —
this seat anchored starts at 0/1/sel9 only; (3) re-run verbatim once
arm-A transcription ground truth improves (grey-value normalization),
since fold/bit families are single-error-fragile; (4) sel9-anchored
assemblies in the all-codepoint stream at codepoint granularity
beyond the stride starts used here.
