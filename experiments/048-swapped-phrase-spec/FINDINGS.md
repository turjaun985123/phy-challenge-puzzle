# Seat 048 — Swapped-phrase spec literalism

Status: **designed, CI-pending.** No local execution was performed
(CI-only law). Counts below are exact by construction; verdicts become
final only when CI prints them on the integrating commit. A hit prints
`HIT` + count only — never the scalar, never its parameters.

Labels: **[PROVEN]** CI-checked in this repo or arithmetic ·
**[CLAIM]** author/community statement · **[INFERENCE]** follows from
labelled premises.

## Hypothesis

Seat 040 Batch 05 ranking item 8: the whitepaper-parody swaps are not
flavour but an ordered spec. Executed literally, in the order they
occur in the signed text, they compose into one pipeline whose output
scalar is `k` (z-free check `x(k·G) mod n == r`) or `d`
(`compress(d·G)` == target pubkey). "Swapped phrases are load-bearing
until proven otherwise" (PUZZLE.md); the author says there is no
useless information and the smart approach takes ~4 ms **[CLAIM]** —
a composed reading of six phrases is exactly that shape: no search,
one deterministic assembly per reading.

**Composition is the novelty.** Every candidate passes through all six
operations in text order. This seat does not re-run seat 004 geometry
streams, seat 005/018 equivalence-class streams, or seat 037
length/gap streams standalone — those are dead **[PROVEN, ANALYSIS.md
Batch 01/02/04]** and no candidate here equals one of them, because
each stage's output is the next stage's input and the final assembly
is a polynomial fold mod `n`, not a byte tiling. The phrases were
previously used as pointers to single channels; nobody has executed
them as an ordered spec **[INFERENCE from the dead list]**.

## The spec, mechanically

Phrase order is asserted against `oracle.SIGNED_TEXT` in controls
(offsets printed by CI): `modular values` < `fractional` <
`spacestamps` < `carefully measuring` <
`phylo-based proof-of-equivalence` < `proof that it serves the chain`
< `minimal structure`. Note the chain sentence precedes minimal
structure in the text, so iteration is stage 5 and the length channel
is stage 6, applied last.

| # | Phrase | Operation (exact) |
|---|---|---|
| 1 | modular values | Arithmetic domain is Z_n (secp256k1 order). Every combine and the final polynomial fold are mod `n` — not truncation, not mod 2^256 (that reading is a labelled deviation). Per-glyph seed value: low bytes of its codepoints as a big-endian integer mod `n` (the sel9/H low-byte reading **[PROVEN anchor]** extended per glyph). |
| 2 | fractional | Index sequence into the pool from phi multiples, 4 formula readings: `floor(frac(m·φ)·M)`, `floor(frac(m/φ²)·M)`, Beatty `floor(m·φ) mod M`, Beatty `floor(m/φ) mod M`. `frac(m·φ) = frac(m/φ)` for integer `m` **[PROVEN arithmetic, control-asserted]**, so that pair is one reading, not two — counting both would double-count a dead axis. |
| 3 | spacestamps … carefully measuring | Selected positions are phyllotaxis points (radius `√pos`, angle `2π·frac(pos/φ²)`; in-out geometry **[PROVEN, seat 016]**). Measured quantity: chord length to the previous stamp (cyclic), quantized `floor(dist·scale)`, added mod `n`. Geometry order = the fractional selection order (angle/radius re-ordering are deviations). |
| 4 | phylo-based proof-of-equivalence | Each glyph's equivalence-class id under a normalization (seat 005/018 definitions) is added mod `n`: full equivalence (153 classes), base+gender-neutral (129), tone+VS strip (count printed, not asserted). Class ids by first occurrence in draw order. |
| 5 | chain … serves the chain | Iterated chaining: `v_i := v_i + v_{i-1}(new) mod n`, output sequence re-enters as the next pass's input, `prev` carried across passes. T = 2 or 3 in the main grid; T = 1 is excluded because a single pass does not serve itself. |
| 6 | minimal structure | Length channel last: `v_i := v_i + L_i mod n`, `L_i` = codepoint count. Only the minimal structural quantity is added after all identity-bearing stages. |

Assembly (stage 1's domain): polynomial fold of the final sequence
mod `n`, base 256/257, BE/LE. Each pipeline also emits its negation
mod `n` (a distinct `d` candidate; the `k` x-check already covers
both signs). "prevent private key recovery" is the outcome statement,
not an operation: it is what the r-match + oracle test.

## Candidate set (counted, falsifiable)

Main grid — full cross product of definitional ambiguities:
pool 3 (all256, armA, armB) × index formula 4 × multiplier start 2
(m = 0.. / 1..) × count 2 (32, 64) × measure scale 2 (16, 64) ×
normalization 3 × chain passes 2 (2, 3) × fold 4 (base 256/257 ×
BE/LE) = 2,304 pipelines × 2 (negation) = **4,608 generated**.

Deviation set — one fixed choice changed at a time over the reduced
grid pool 3 × formula 4 × normalization 3 = 36 (other axes canonical:
start 1, count 32, scale 16, passes 2, fold BE base 256):
23 deviations × 36 × 2 = **1,656 generated**. Deviations: seed value
LE / sum / first-low-byte; fractional rounding; multipliers = `s`
bytes (9) / sorted sel9 positions (9); count 9; geometry angle order
/ radius order / first stamp measured from the coin origin /
multiplicative combine / angle instead of chord; equivalence sorted
ids / multiplicative combine / class size instead of id; chain seed
= `s` / recurrence `v·257+prev` / `v+256·prev` / 4 passes; minimal
UTF-8 length / multiplicative length / modifier count; final fold
mod 2^256 instead of mod `n`.

**Total generated 6,264** (asserted in code), deduplicated by scalar
value; one `mul_jac` per unique candidate serves both the `k`
r-match and the `d` oracle, so muls = unique ≤ 6,264 — inside the
45 s seat bound (seat 037 ran 10,145 unique). Deterministic, pure
stdlib, no network, no hashing of candidates ("no hashing"
**[CLAIM]** honoured literally).

Controls asserted before any candidate is checked: phrase offsets
strictly increasing in `SIGNED_TEXT`; 256 rows, arms 128/128; header
39; `s` bytes and sel9 = [11, 41, 43, 91, 137, 161, 171, 177, 217],
all arm A; sel9 low bytes == H body byte-for-byte and H on-curve;
class counts 153/129 reproduced; `frac(m·φ) = frac(m/φ)` to <1e-9
for m ≤ 300; `mul_jac(1)` == generator; `is_hit(1)` false. Controls
also count how many of the 23 one-operation deviations change the
canonical scalar (gate ≥ 21/23 — a quantized coincidence at one
point, e.g. the origin-measured first chord equalling the cyclic
chord, would not make an operation dead across the grid); CI prints
the exact count, which is the load-bearing evidence for composition.

## Verdict

**UNVERIFIED until CI runs this exact file.** Expected
`control_ok=True`, `generated=6264`, `hits_k=0 hits_d=0`, exit 0 —
which would close the swapped phrases as an ordered spec under every
reading enumerated here (4 fractional formulas × 3 pools × 3
normalizations × chain/fold variants, plus 23 one-operation
deviations), conditional on seat 002's transcription. A negative
does not touch: readings where a stage replaces rather than combines
(excluded by design — replacement erases earlier stages and collapses
toward the dead standalone families), multiplier sources other than
range/`s`/sel9, chord quantization scales other than 16/64, or any
pipeline defeated by transcription error in glyph identity (the
author's ~97% **[CLAIM]**). If CI prints `HIT`, report seat 048 +
count to the coordinator privately; a `k`-hit still needs exact `z`
to extract `d`.

## Next

1. If negative: phrase-spec literalism joins the dead list as
   enumerated; the swaps revert to pointers, and Batch 05 budget
   should not re-spend on single-channel readings of them.
2. Only if a sibling seat produces positive evidence for one stage
   (e.g. a measured-distance or class-id signal) is a wider cross
   product of that stage's readings justified — otherwise this
   enumeration is the closure.
3. Re-run verbatim only if transcription ground truth changes.
