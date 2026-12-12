# Seat 132 — P1 simulation v3, exact `z` fixed first

Status: **designed, CI-pending.** No local execution was performed
(CI-only law; write + grep + AST parse only). Candidate counts are
exact by construction; every simulated rate and the candidate
verdict become final only when CI prints them on the integrating
commit. A hit prints `HIT` + family + role only — never a scalar,
never a WIF. Synthetic construction scalars are never printed.

Labels: **[PROVEN]** CI-checked in this repo or arithmetic ·
**[CLAIM]** author/community statement · **[INFERENCE]** follows
from labelled premises.

## Hypothesis

Seat 130 ranked this seat second in Batch 14: author scripts with
text/`z` fixed first, fingerprint rates for k-from-image vs
d-from-image orders, ranked script-plausible elsewhere locations.
Seat 116 recovered the exact signed text (`joins=1222 trail=0`:
single LF after `online`, blank lines after `minimal structure.`,
after the 17-`=` separator and after `since 2022`, no trailing
newline) **[PROVEN, ANALYSIS.md Batch 12]**, and Batch 13 closed
with meta retired as steps-exhausted (121), c retired as a lead
(120/130), P1 the lead pipeline: subset rejection, H = checkpoint,
`k` elsewhere **[PROVEN, ANALYSIS.md Batch 13]**. Seat 127 then
closed rest-of-arm-A circular windows in six streams
(2,278 generated / 2,156 unique, hits=0) and all-nine arm-A shifts
within ±16, naming its own residuals: rest fold/stride/tone forms
and larger shifts.

P1's script, restated with the text fixed first: the author fixes
the parody text (so `z` is a known constant before any key
algebra), samples 9 distinct arm-A positions until the selected
glyphs' codepoint low bytes total 32 and land on-curve (H,
prefix `03` observed), takes `k` from somewhere in the image the
script already holds, writes the sampled order as the 9-byte `s`,
and solves `d = (s·k − z)·r⁻¹ mod n`. Seat 020 established this
order as the only feasible one when `z` was still unknown; this
seat replays the order comparison with the exact `z` as a fixed
input and asks what fingerprints each order can and cannot leave,
then tests the elsewhere residuals seat 127 left standing.

## Method

`run.py` (deterministic, pure stdlib, seeded RNG only — seeds
132001–132005 printed; no unseeded randomness, no f-strings):

1. **Anchors.** Header 39; `s` bytes `5b890b292ba1abd9b1` all
   odd/distinct; sel9 `11, 41, 43, 91, 137, 161, 171, 177, 217`,
   all arm A; sel9 low bytes = H body, on-curve under `03`;
   generator control; exact-`z` text rebuilt from
   `oracle.SIGNED_TEXT` at seat 116's evidenced markers with
   `joins=1222` joiners, asserted to recover the target pubkey,
   `z` printed (hash of public text). Observed fingerprints
   printed beside the simulations: `s` 71 bits, header 39, `r`
   full width, Q prefix `02`, H prefix `03`.
2. **Subset collection.** Seeded arm-A rejection sampling to 150
   accepted subsets (9 distinct positions, exactly 32 codepoints,
   on-curve), cap 200,000 trials. Trials, acceptance rate,
   expected tries (H cost) and prefix-`03` rate printed, never
   asserted — they are simulated rates.
3. **Construction orders, exact `z` fixed first.**
   - **O1 k-first** (150 subsets × 2 sources): `k` from the
     subset's rest-of-arm-A all-low first 32 bytes (the script
     variable P1 names) and a uniform-`k` control; `s` = sample
     order; `d` solved. Printed per source: done/degenerate,
     algebra-verified (asserted equal to done — construction
     arithmetic, not a rate), header-39 rate, `r` ≥ 2²⁵⁵ rate,
     Q prefix-`03` rate, `d` bit-length mean, and `k` byte
     structure (distinct-byte and zero-byte means) so image-`k`
     vs uniform-`k` structure is measured, not assumed.
   - **O2 d-first** (150 pairs): `d` from the same rest stream,
     `k` uniform independent, `s = (z + r·d)/k` computed.
     Printed: `s` bit-length mean, count of `s < 2⁷²`, count
     matching the full observed shape (9 significant bytes, all
     odd, distinct). Analytic scale printed with it: size alone
     is ≈2⁻¹⁸⁴ per try (log₁₀ tries ≈ 55.4) before the
     odd/distinct factors **[PROVEN arithmetic]**.
   - **O3 d+s fixed point** (75 starts × 4 iterations): `d` from
     image, `s` from subset, iterate `k ← (z + x(k·G)·d)/s`.
     Printed: starts, steps, convergences. Each step is a
     2⁻²⁵⁶ fixed-point roll **[PROVEN arithmetic]**; the
     simulation exists so the circularity is measured in the
     same run as O1's one-step success, not just asserted.
   - **O4 text-last** (8,192 + 8,192): one O1 construction held
     fixed while `z` varies over all 8,192 `oracle.layout_variants`
     texts and 8,192 seeded synthetic `z` values, `s` recomputed
     each time. Printed: tiny-`s` and shape-match counts for both.
     This is the direct fingerprint of "text fixed first": moving
     the text after the solve destroys the 71-bit `s` shape at
     the O2 rate, so the exact text recovered at 116 must have
     been fixed before `d` was solved **[INFERENCE, measured]**.
4. **Elsewhere ranking + bounded extraction test** (below). Every
   unique candidate gets two oracle multiplications (`·G` decides
   `k` by `x mod n == r` and `d` by target pubkey; `·R` decides
   `c` by `c·R == Q`), asserted in the summary arithmetic.

Structural point, now with exact `z` **[INFERENCE]**: O2–O4 are
not merely unlikely scripts, they are infeasible at any plausible
author compute budget, while O1 succeeds in one step per subset.
So `d` was solved last, `k` and `s` and the text were fixed
before it, and the only unnamed quantity in the whole construction
is where `k` was read from. A solvable puzzle additionally
requires that location to be a deterministic function of published
data — rejection history and RNG state leave no trace (seat 127).
The ranking rule is therefore unchanged: recoverability, proximity
to variables the P1 script already holds (pool list, selected
list, H body, text), dead-list survival. It is a labelled
heuristic; the oracle decides the tested families exactly.

## Elsewhere ranking (printed by `run.py`, 10 rows asserted)

| Rank | Location | Script variable | Dead-list status |
|---:|---|---|---|
| 1 | Rest tone/second windows | pool remainder, streams seat 127 omitted | **Survives — tested here.** Seat 127's six rest streams excluded `tone_byte`/`second_low`; their circular windows were never generated |
| 2 | Rest fold/stride assemblies | pool remainder subsequence | **Survives — tested here.** Seat 127's named residual; seat 023 killed fold/stride over the full arm A, not over the 119-glyph remainder |
| 3 | Rest segment reorderings | segments between selected positions | **Survives — tested here.** No seat generated segment-permuted rest streams; the segment list is a variable a subset script naturally holds |
| 4 | Sel9 arm-A shifts ±18..±64 | selected list shifted in pool | **Survives, weaker — tested here.** Seat 127's named residual beyond ±16 |
| 5 | Rest circular windows, 6 streams | pool remainder | Dead 127 (2,278/2,156 with shifts) |
| 6 | Sel9 arm-A shifts within ±16 | selected list shifted | Dead 127 |
| 7 | Complement 247 / arm-B mirror | other glyphs | Dead 014/030/032 |
| 8 | Sel9/H transforms, full arm-A assemblies | H body, whole arm | Dead 021/013/023 |
| 9 | RNG state / rejected draws / next subset | rejection path | Unrecoverable from artifacts; artifact-seeded forms dead/no-signal 082 |
| 10 | Text / PNG / PGP / coin second channel | signed text, second channel | Text assigned as exact-`z` source (116); channel dead or gated in their lanes, P6 `z`-need dead |

## New candidate families tested

All over the 119 non-selected arm-A glyphs (rest subsequence) or
sel9 itself, both byte orders throughout. Stream lengths asserted:
`all_low` 384 (= 416 arm-A total − sel9's 32), the other seven
streams 119 each.

- **`rest_window_tone_byte`, `rest_window_second_low`** — every
  circular 32-byte window of the two omitted rest streams.
  Generated = `2 × 119 × 2 = 476`.
- **`rest_fold_block_*`, `rest_fold_lane_*`, `rest_fold_rotate`**
  — block fold (byte `i` into slot `i mod 32`) and lane fold
  (contiguous lanes of width `len//32`, slot capped at 31), ops
  xor/add/alt-subtract, all eight rest streams
  (`8 × 2 × 3 × 2 = 96`); plus rotations of the 16 canonical
  fold bases (all_low/base_low/tone_byte/second_low × both modes
  × xor/add) by the six `s`-derived amounts `{9, 11, 13, 17, 27,
  29}` (s bytes mod 32, 9, and sum(s) mod 32; set asserted)
  (`16 × 6 × 2 = 192`). Fold subtotal **288**.
- **`rest_stride_*`** — strided 32-byte picks over six rest
  streams (all_low/base_low/last_low/mid_byte/tone_byte/
  second_low), seat 023's stride grid `{2,3,4,5,7,8,9,11,13,15}`,
  starts at 0 and at the first rest glyph after each selected
  position (41 and 43 share theirs, so 9 distinct starts,
  asserted). Generated = `6 × 10 × 9 × 2 = 1,080`. Forward
  direction only; reversed-stream strides are a named residual.
- **`segment_*`** — rest glyphs split into the 10 segments
  between selected positions (one empty, between 41 and 43),
  segments reordered five ways (reversed, s-order of the
  following segment, reverse s-order, gap-size descending,
  gap-size ascending), five streams (all_low/base_low/last_low/
  tone_byte/second_low), four forms (first-32, last-32, xor block
  fold, add block fold). Generated = `5 × 5 × 4 × 2 = 200`.
- **`sel9_largeshift_*`** — all nine sel9 positions shifted by the
  same even offset, `18 ≤ |shift| ≤ 64` (48 shifts, wrapping the
  256 ring), ascending and s-order readings, two forms
  (all-low first-32 zero-padded, base-low tiled).
  Generated = `48 × 2 × 2 × 2 = 384`.

Total generated **2,428** (asserted as
476 + 288 + 1,080 + 200 + 384); unique ≤ generated after mod-`n`
dedup and zero-skip, printed by CI with per-family generated
counts, `oracle_muls = 2 × unique`, `hits`, subset count, elapsed.
Expected on a negative: `hits=0`, exit 0, well under the 60 s seat
bound (subset sampling to 150 accepted, ≈1,050 simulation
Jacobian muls, 16,384 text-last hash/algebra steps with a hoisted
inverse, ≤4,856 candidate muls).

Honest limits:

- **Transcription conditional.** Every stream form rests on the
  single community transcription (seat 114: same-author second
  copy, sel9/arm-A survive). A negative closes these exact forms
  conditional on it, nothing more.
- **Order simulation scope.** O1–O4 are the named script shapes.
  O2/O3/O4 negatives at these trial counts are consistency
  measurements beside the analytic 2⁻¹⁸⁴ / 2⁻²⁵⁶ scales, not
  independent proofs; the proof weight is the arithmetic.
  A hybrid script that grinds a free input until header 39 (one
  bit, seat 020) is indistinguishable here and remains possible
  under O1 — it changes no candidate family.
- **Residuals named, not claimed:** reversed-stream rest strides;
  rest bit-plane/poly/weighted forms (full-arm-A forms dead in
  seat 023, rest forms untested); segment windows (only
  first/last/fold forms tested); shifts beyond ±64 and the
  last-low/cp-count shift forms seat 127 used within ±16;
  fold rotations beyond the six `s`-derived amounts.
- **Ranking is a heuristic.** Ranks 1–4 are tested because they
  survive the dead list and sit in script variables, not because
  any fingerprint points at them; O1's `k` byte-structure means
  measure what image-`k` looks like, and no external quantity
  (`r`, Q, header) can fingerprint the source (seat 020).

Keyword-kwarg trap grep over `run.py`: clean (verified by grep and
AST keyword scan before delivery; zero f-string nodes by AST).

## Verdict (CI-pending)

Read the CI printout in three parts. (1) Orders: O1
`algebra_verified == done` for both sources with header-39 and
Q-prefix rates near one half, against O2 `s_bits_mean` near 256
with `s_shape_match=0`, O3 `converged=0`, and O4 shape matches 0
across 16,384 moved texts, jointly certify the text-first,
k-from-image, d-solved-last shape as the only surviving author
script — and therefore that `k` is a deterministic read from
published data, with the image the only unassigned source.
Any O2/O3/O4 shape match would be a startling falsification of
the analytic scales and must be reported before anything else.
(2) Fingerprints: subset acceptance/prefix-`03` rates beside
O1's header/`r`/Q rates decide whether any observed quantity
needs grinding beyond the H rejection itself; if all rates cover
the observed values at ordinary probability, no extra author
search is required to explain the artifacts. (3) Candidates: a
`HIT family=… role=…` line identifies the elsewhere location (a
`k` hit plus exact `z` yields `d` by the O1 algebra; report seat
+ family + role to the coordinator, nothing else). `hits=0` with
anchors clean closes seat 127's named residuals in the forms
above, conditional on the transcription — P1's elsewhere then
survives only in the named residuals of this seat, or outside
stream assembly over the rest subsequence altogether.
Coordinator: record the printed order table and
generated/unique/hits here after the CI run before any rate is
quoted as measured.

## Next step

If CI closes all five families negative: do not re-grid rest
assemblies. The surviving P1 elsewhere residuals, in order, are
(a) the author pack (seat 135's short pack; Q7 — where `k` lives
— is the single question P1 cannot answer from artifacts alone),
(b) transcription truth (seat 131), since every exact-form death
in seats 127/132 is conditional on one transcription, and
(c) only if a new named form appears, the residuals listed above
as one bounded seat. If any family hits, extraction is done:
derive `d` from `k` and exact `z` privately and stop.
