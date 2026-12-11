# Seat 004 — Phyllotaxis geometry

## Hypothesis

The spiral is a phyllotaxis construction: emoji *n* sits at angle
θₙ = n · golden angle (2π/φ², 137.5077640…°) and radius rₙ = c·√n, and the
hidden scalar (d, or the nonce k) is built from the fractional/modular
geometry of that construction — "modular values", "fractional",
"spacestamps … carefully measuring", "phylo-based proof-of-equivalence",
"minimal structure" — possibly with a shuffle (sort by fractional part)
and/or rotate step, per the deleted-post claim (🔀🔄, second-hand, labelled
a claim, not a fact). No image pixels are used this batch: geometry math
only. Pixel/centroid extraction is proposed for Batch 02 (below).

## Method (`run.py`, deterministic, stdlib only, no network)

Oracle via `sys.path` insert of `../../tools`; bulk checks use
`oracle.mul_jac` + `oracle.compress`. A hitting value is never printed —
only `HIT` + family + role + count.

**Family 1 — induced orderings.** Sort 0..255 and 0..127 by seven keys:
frac(n·φ), frac(n·φ²), frac(n/φ), frac(n/φ²) (= golden-angle turn
fraction), angle in degrees mod 360, radius √n, and frac(n·√2) as a
non-φ control. 14 orderings. For the φ/α orderings: fixed points, cycle
count/length, inversions, and where the 9 significant s-bytes
(`5b890b292ba1abd9b1`) land — their ranks, fractional values, and counts
in the bottom/top 9 and deciles — plus which indices sit at s-byte ranks.
Float-safety margins (distance of frac(n·φ)·256 to the nearest integer;
minimum gap between distinct fractional parts) are printed so byte/sort
decisions can be checked against double rounding.

**Family 2 — candidate scalars.** 10 byte generators × 17 index sequences
= 170 streams of 32 bytes:

- Generators: `floor(frac(n·φ)·256)`, `floor(frac(n/φ²)·256)`,
  `floor(frac(n·√2)·256)` (control), `(137n) mod 256`, `(138n) mod 256`
  (degree approximations), `(98n) mod 256` (98/256 ≈ α, the best turn-step
  with denominator 256), `(159n) mod 256` (159/256 ≈ 1/φ), `Fₙ mod 256`
  (Pisano), `floor(255·√(n/256))` (radius), `floor(frac(n·φ)·1000) mod 256`.
- Sequences: n = 0..31, 1..32, 224..255, 225..256, every 8th from 0 and
  from 7, even/odd arms low and high (two-arm splits), head/tail 32 of the
  shuffle orders (sorted by frac(n·φ) and by frac(n/φ²)), head/tail 32 of
  the 128-arm φ order, and the 9 s-bytes cycled as indices.

Each stream is tried as-is, reversed, and rotated by 9: 510 values. A full
32-rotation sweep of the four most author-plausible streams (frac_φ and
frac_α over n=0..31 and over the shuffle head) adds 128 values. 24 direct
scalars: six constants (φ−1, α, √5−2, golden-angle-radians−2, π−3, e−2,
last two as controls) scaled by 2^256 and 2^255; eight s-derived values
(s as integer, top-aligned, tiled to 32 bytes both directions,
⌊s·φ⌋, ⌊s·α⌋, s·233, s·144); F₁₂₈, F₂₅₆ mod n, Lucas₁₂₈, F₂₃₃ mod n.

Every value is checked three ways: **as d** (d·G vs target pubkey
`02425afd…6650eb`), **as k** (x(k·G) vs r — decisive, needs no message
layout, covers k and −k), and **as k deriving d** via d = (s·k − z)/r with
z from `oracle.message_z(oracle.SIGNED_TEXT)`. That third check is
conditional: the exact signed-text layout is unproven (ANALYSIS.md), so a
miss there proves nothing if the layout is wrong; the first two checks are
layout-independent.

**Family 3 — shuffle/rotate permutations.** 26 permutations of the
256-order: identity, reversal, 13 rotations (by 1, 9, 128, 255 and by each
s-byte), 8-bit reversal, riffle-out/riffle-in of the two 128 arms,
even/odd deinterleave, the three golden/control sorts, and multiplication
by 137/91/159/233 mod 257 (a true permutation of 0..255 via 1..256).
5 per-arm (128) permutations, plus the arm-B (128..255) φ-order head/tail.
Each reports fixed points, cycles, max cycle, inversions, the images of
the s-byte positions, and mean s-position displacement.

**Family 4 — continued fractions / Fibonacci.** α = [0; 2, 1, 1, 1, …],
convergents Fᵢ/Fᵢ₊₂ with errors; s-bytes tested for membership in
convergent parts, Fibonacci numbers, Lucas numbers; consecutive s-byte
ratios; log_φ(s); 256/128 vs Fibonacci numbers; s-bytes mod 32 (candidate
rotation amounts).

## Exact counts (by construction; CI prints the realised numbers)

| Family | Count |
|---|---|
| Orderings examined (7 keys × {256, 128}) | 14 |
| Byte streams (10 generators × 17 sequences) | 170 |
| Stream values (as-is + reversed + rotate-9) | 510 |
| Full-rotation values (4 streams × 32) | 128 |
| Direct scalars | 24 |
| **Candidate values total** | **662** |
| Oracle checks per value (d / k / k→d) | 3 |
| **Jacobian muls, maximum** | **1,986** |
| Permutations of 256 / of 128 | 26 / 5 |

Values that are 0 or ≥ curve order n, or derive d = 0, are skipped and
counted in the printed `skipped=`; duplicates across constructions (e.g. a
rotation coinciding with the as-is stream) are counted as attempts, so 662
is an attempt count, not a distinct-scalar count.

## Claims, labelled

**Proven by derivation (no CI needed):**

- frac(n·φ²) = frac(n·φ) and frac(n/φ) = frac(n·φ) exactly, since
  φ² = φ + 1 and 1/φ = φ − 1. Three of the seven sort keys are therefore
  the *same* ordering; "fractional" + "modular" clues cannot distinguish
  them. Likewise frac(n/φ²) = 1 − frac(n·φ) for n ≥ 1, so the golden-angle
  ordering is the φ ordering read backwards (up to n = 0). The geometry
  really offers only two orderings, φ and its reverse, plus radius
  (identity). Any author construction sorting by fractional parts is one
  of these.
- 256 = 2^8 and 128 = 2^7 are not Fibonacci numbers (F₁₂ = 144,
  F₁₃ = 233, F₁₄ = 377). If the author wanted a Fibonacci-count spiral
  they would have used 233 or 377 emojis; 256 points at byte values, not
  at a Fibonacci census. The golden angle still fits (it works for any
  count), but "256" itself is a byte clue, not a φ clue.
- s-bytes split 4 below 128 / 5 at-or-above 128, sum 1049 — no obvious
  arm imbalance. No s-byte is a Fibonacci number or a convergent
  numerator/denominator of α (parts are 1, 2, 3, 5, 8, 13, 21, 34, 55,
  89, 144, 233); exactly one, 11, is a Lucas number. So the 9 bytes do
  not read as continued-fraction data at face value.
- Best rational turn-steps with denominator 256 are 98/256 = 0.3828125
  (vs α = 0.381966) and 159/256 = 0.621094 (vs 1/φ = 0.618034): an author
  working in pure integer "modular values" would plausibly use steps 98
  or 159 mod 256 — both are in the generator set.

**Pending CI (this seat ran nothing locally, per law):** whether any of
the 662 values hits as d, k, or k→d; the realised `skipped=` count; the
permutation statistics and s-byte rank/extremality numbers; the float
margins. `run.py` prints all of these and ends with `hits=0` or
`HIT count=…`. Until that run is green on the integrated commit, the
verdict on Family 2 is **unverified**, not negative.

**Plausibility judgement (opinion, labelled):** a 3-day build with a
~4 ms solve fits "compute 32 geometry bytes, use as k (or d), sign
backwards to a tiny s" — that is exactly Family 2's shape, and it needs
no hashing, matching the author. It fits less well if the scalar needs
the *measured* pixel positions (that is measuring work for the solver,
but the author generating from formula would still be fast). The weakest
part of the pure-geometry hypothesis: it makes the emoji identities,
genders and skin tones pure decoration, while the author insists skin
tones matter and there is no useless information. Pure geometry is
therefore more plausible as the *ordering/selection* layer (which emoji,
in which order — shuffle/rotate) than as the whole scalar.

## Verdict

Geometry collapses to fewer distinct constructions than the clue words
suggest (two fractional orderings, not five), 256 is a byte count rather
than a Fibonacci count, and the s-bytes show no convergent/Fibonacci
structure. The 662-value candidate set above is the bounded, counted test
of "scalar = geometry bytes"; its hit verdict is whatever CI prints —
unverified at writing.

## Next step

1. Read the CI output for this seat: s-byte ranks (extremal ⇒ selection
   story; ordinary ⇒ s-bytes are probably not geometry-selected),
   permutation stats, `hits=`.
2. **Batch 02 — measure the image.** Extract emoji centroids from
   `assets/puzzle.png` (pure-stdlib PNG decode via zlib is possible but
   heavy; a CI-side decoder with connected-component labelling on the
   non-background mask is the safe route), fit centre, c, and the angular
   step, and test: is the step the golden angle, 98/256 turn, or
   something else? Which emoji is n = 0, and do the two arms alternate
   n parity or split inner/outer? That measurement settles whether
   "carefully measuring" is literal, and pins the index assignment every
   geometry/selection hypothesis depends on. Until then, index-base and
   arm-assignment ambiguity is the main untested degree of freedom in
   this seat's sequences.
