# Seat 045 — Point-algebra `k` derivation

Status: **designed, CI-pending.** No local execution was performed
(CI-only law). Counts below are exact by construction where marked;
dedup-dependent counts are printed by CI on the integrating commit.
A hit prints `HIT` + family + count only — never the scalar, never
the coefficients or structured scalar that produced it (either
would reveal `k`).

## Hypothesis

Seat 040's Batch 05 ranking item 5: `k` is derived from point
arithmetic on the proven points — `k = x(a·H + b·Q + c·R + d·G)`
(mod n, negations, y-coordinate variants), or `k = x(t·base)` for
base ∈ {H, Q, R} and a structured scalar `t`. This is the one
algebraic role for H not yet tested: H as an input to a derivation
of the nonce, rather than a checkpoint or a relation endpoint.
The author's ~4 ms smart approach fits exactly this shape — a
handful of point additions/multiplications and one coordinate read.

## Prior bounds, and how this seat exceeds them without repeating

| Prior seat | What was actually tested | This seat |
|---|---|---|
| 015 pairs | `a·H+b·Q/R/G`, a,b ∈ −16..16, combo point compared against {∞, ±G, ±Q, ±R, ±H} and `x(combo) mod n == r` (3,996 combos with triples) | Combo coordinates used **as the candidate scalar** — never done. F1 grid a,b,c ∈ −8..8 strictly contains 015's triple cube −4..4 |
| 015 triples | `a·H+b·Q+c·R`, a,b,c ∈ −4..4, relation test only | F1 extends to −8..8 (2,456 canonical combos vs 729) and reads x **and** y as `k`/`d` candidates |
| 015 small-shift | 8 difference points vs `c·base`, c ∈ −512..512, lookup relation test | F2 puts a structured `d·G` term **inside** the combo (`d` ∈ ±{1,2,3,4,8,9,16,17,32,64,128,256}, a,b,c ∈ −3..3, 4,116 canonical combos) and reads `x(P)` as `k` |
| 015 structured multiples | 22 scalars (s, r, inverses, ratios, x_H, y_H, 2, 3, 9, 256, z variants) × {H, Q, R}, resulting point compared against targets | F3: 166 raw structured scalars (small ints, powers of 2/3/5/9/17/256, s/r/x_H/y_H ratios and inverses, sel9 sum/product, 9!, 17!, artifact/date constants incl. 20260605 and 800000, Fibonacci F₂..F₃₁, phi and golden-angle decimal truncations) × {H, Q, R}, with `x(t·base)` and `y(t·base)` as candidates |
| 015 scalar candidates | 56 scalars from x_H/y_H transforms only | F4 coordinate algebra (x⁻¹, y⁻¹, x±y, x·y, x/y, y/x, (x+y)⁻¹ mod n) over 24 named structured points incl. H±Q, H±R, Q±R, H±Q±R, doubles, +G forms — 192 generated |
| 032 mirror algebra | Relation algebra for mirror points M (a·H+b·M −16..16 etc.) and mirror **body** as scalar | No mirror points here; H/Q/R/G combos only, coordinates as scalars. No overlap in candidate construction |

The inner −4..4 cube is inside F1's grid, but the test applied to
it is new (coordinate-as-scalar, not relation), so nothing is
re-run; every other family is outside the prior grids outright.

## Method (`run.py`)

Pure stdlib, deterministic, `oracle.mul_jac` counted, exit 0 on a
clean negative.

- **Points.** H from `data/puzzle.json` `community_point_claim`
  (proven reproduced, seat 003), Q = target pubkey, R from the
  signature (header 39 ⇒ recid 0 ⇒ x = r, even y), G generator.
- **Canonical halves.** Negating every coefficient negates the
  combo point: same x, negated y. F1/F2 iterate only combos whose
  first nonzero coefficient is positive (F1: (17³−1)/2 = 2,456;
  F2: 7³·24/2 = 4,116, exact since d ≠ 0), so no combo is built
  twice and both parities are covered.
- **Candidate pairs.** Each candidate scalar v is deduplicated on
  min(v mod n, n − v mod n) and tested as the pair {v, −v} with
  **one** multiplication: `x(v·G) mod n == r` is identical for −v
  (z-free k test), and the d oracle checks both v·G and −v·G
  against the target pubkey. Negations are therefore covered
  everywhere, including the y-variants. `x(P)` as a scalar is
  `x(P) mod n` by scalar reduction; raw x and x mod n are the
  same candidate, not two.
- **Families / generated counts (exact by construction).**
  F1 `triple_cube_x` + `triple_cube_y`: 2 × 2,456 = 4,912.
  F2 `quadruple_g_x`: 4,116.
  F3 `structured_mul_x` + `structured_mul_y`: 6 × (unique
  structured scalars) ≤ 6 × 166 = 996; raw/unique scalar counts
  printed by CI.
  F4 `coord_algebra`: 24 × 8 = 192.
  Total generated ≤ **10,216** (less 1–2 per infinity combo, if
  any); unique ≤ generated, printed by CI with per-family
  generated/new-unique counts. Total `mul_jac` calls ≤ unique +
  3·(unique structured scalars) + 7 controls ≤ ~10,721 — inside
  the ~45 s seat limit by the seat 026 precedent (11,456 unique).
- **Controls asserted in-script.** Header 39; s 9 bytes, distinct,
  all odd; sel9 positions (11, 41, 43, 91, 137, 161, 171, 177,
  217); H compresses byte-for-byte to the community claim; Q
  compresses to the target; R has x = r, even y; H ≠ ±R, H ≠ Q;
  `mul_jac(1) = G`, `mul_jac(2, ·)` agrees with affine doubling
  on G and H; combo builder agrees with direct affine addition
  (H+Q, H−Q+R, zero combo = ∞); canonical-key negation symmetry;
  Fibonacci/phi constant sanity (55 ∈ fibs, F₃₁ = 1346269,
  ⌊10φ⌋ = 16); and a synthetic positive control of the detection
  logic itself (scalar 7 and −7 both match their own r-value and
  pubkey; scalar 1 matches neither real target). Any control
  failure invalidates the run.
- **Infinity combos** (a combo landing on ∞ would itself be a
  notable relation beyond 015's bounds) are counted, not printed
  with coefficients; `infinity_combos > 0` must be reported to the
  coordinator before any range is extended.

## Verdict (CI-pending)

Expected: **`hits_k=0`, `hits_d=0`, `hits=0`, exit 0** — point
algebra over these grids does not derive `k` or `d`, and H's role
remains checkpoint-only. That negative is informative precisely
because the direction was untested: it closes the last structured
algebraic reading of H within coefficient bounds an author
working in ~4 ms would plausibly use, and wider coefficient grids
would be brute-force theatre against the author's own hint.

If CI prints a `HIT`: report seat, family and count to the
coordinator privately; do not print or commit the scalar or its
derivation. A k-hit still needs exact `z` to extract `d`.

## Next step

If negative: retire point-algebra k derivation at these bounds;
do not widen coefficient grids. Remaining live forks stay exact
signed bytes `z` (seat 041 lane), transcription ground truth
(042), and non-point channels — H is then format proof only, as
seat 015 already favoured.

Keyword-kwarg trap grep (`pass=`, `from=`, `class=`, `global=`,
`import=`, `return=`): clean. Base64 grep: clean. F-string grep:
only hit is the `%.2f` format spec in the elapsed-time print; no
f-strings are used. No shared files edited; nothing committed or
pushed by this seat.
