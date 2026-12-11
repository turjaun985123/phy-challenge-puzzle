# Seat 051 — H y-coordinate scalars

Status: **designed, CI-pending.** No local execution was performed
(CI-only law); hits are unknown until CI runs this seat. Counts
below are exact by construction where marked; the unique count is
dedup-dependent and printed by CI. A hit prints `HIT` + family
only — never the scalar, never the coefficient/index behind it,
never a WIF.

## Hypothesis

H = `031dffd7…0d080f` is proven (seat 003): the s bytes
`5b890b292ba1abd9b1` as sorted 1-based positions
(11, 41, 43, 91, 137, 161, 171, 177, 217, all arm A) select
emojis whose codepoint low bytes form H's body, and H is
on-curve. Batches 01–05 closed hits = 0, with H's role still
open (checkpoint vs derivation input).

This seat tests the derivation reading in its cheapest form:
the author decompressed H, applied a handful of point
operations (doubling, small multiple, ±Q, ±R), and read a
coordinate — above all the **y-coordinate**, the half of H that
the compressed form hides behind one parity bit — possibly
after a byte transform (reversal, XOR with x, 128-bit halves)
or a field transform (x±y, x·y, ratios, inverses, squares),
mod n or mod p. That shape matches the author's "~4 ms, smart
approach, no hashing" hints. Each candidate scalar is checked
both as k (`x(v·G) mod n == r`, z-free) and as d
(`compress(±v·G) == target`) with one multiplication.

## Overlap with prior seats (stated plainly)

Seat 045 already tested plain x/y of t·H for t ∈ 2..24 and
powers of two, x/y of a·H+b·Q+c·R for a,b,c ∈ −8..8, and
8 coordinate-algebra transforms over 24 named points. Plain
x/y registrations here partly re-cover that ground; they are
kept because the transform closure is applied uniformly and
dedup is within-seat only. The new ground is:

- the 31 non-plain transforms per point (byte reversals of
  x, y, x⊕y, x±y, x·y; x⊕y itself; mod-p variants of x±y,
  x·y, ratios, inverses; y², x²; high/low 128-bit halves;
  swapped halves), applied to every point below — 045's
  algebra covered only 24 points and 8 transforms;
- x/y (and all transforms) of i·H for i ∈ 25..64 non-powers
  of two — beyond 045's t ≤ 24 small range;
- combos a·H+b·Q+c·R with a ∈ {16, 32, 64}, b,c ∈ −2..2
  under all transforms — a beyond 045's triple cube;
- R with odd y in the sum/difference family (its sums
  duplicate R_even differences as points, absorbed by dedup;
  included so the parity choice is explicitly covered).

## Method (`run.py`)

Pure stdlib, deterministic, `oracle.mul_jac` counted, exit 0 on
a clean negative.

- **Points (182 instances by construction).** Base H (1);
  doublings 2^i·H, i = 1..16, iterated (16); small multiples
  i·H, i = 2..64, iterated addition (63); H±Q, H±R_even,
  H±R_odd (6); combos a·H+b·Q+c·R_even with
  a ∈ {1,16,32,64}, b,c ∈ −2..2, excluding (1,0,0) = H and
  the three pure multiples (a,0,0) — 4·5·5 − 4 = 96.
  Q = decompress(target), R_even/R_odd = x = r at both
  parities. A combo landing on infinity is counted
  (`infinity_points`) and skipped, not asserted away.
- **Transforms (33 per point).** x, y, −y, x+y / x−y /
  x·y / y/x / x/y / 1/y / 1/x in mod-n and mod-p forms where
  both are meaningful, x⊕y, byte-reversed (little-endian
  reading of the 32-byte big-endian form) x, y, x⊕y, x+y,
  x−y, x·y (mod-p forms), y² mod p, y² mod n, x² mod p,
  high/low 128-bit halves of x and y, and swapped halves
  of x and y.
- **Counts by construction.** Registrations = 182 × 33 =
  **6,006** (base 33, doubling 528, small_multiple 2,079,
  sumdiff 198, combo 3,168; each transform 182), assuming no
  infinity combo. Dedup is on the canonical representative
  min(v mod n, n − v mod n), so one multiplication serves
  both signs for the k test and both parities for the d
  test. Known duplicate classes (neg_y vs y: 182; doublings
  inside small multiples; R_odd sums; combo corners vs
  sumdiff) are absorbed by dedup. Unique ≤ 6,006 and the
  exact unique/duplicate/zero counts are printed by CI, not
  asserted. Total `mul_jac` calls ≤ unique + 17 controls and
  table builds — well inside the ~45 s seat budget by the
  seat 045/026 precedent (~11k unique).
- **Controls asserted in-script.** Header 39; s bytes and
  sel9 positions exactly as proven; all sel9 rows arm A;
  sel9 low bytes == H body byte-for-byte; H on-curve and
  compress/decompress round-trip; Q round-trip; R parities
  (R_odd = −R_even, x = r); `mul_jac(1) == G`;
  `mul_jac(2, H)` agrees with affine doubling; synthetic
  positive control (scalar 1 hits its own r-value/pubkey,
  not the target). Any control failure invalidates the run.

## Verdict (conditional on CI)

Expected: **`hits_k=0`, `hits_d=0`, `hits=0`, exit 0** — no
y-coordinate (or x-coordinate) scalar in this transform
closure over H, its doublings, multiples to 64, ±Q/±R sums
and the bounded combos is k or d. That would close the
"read a coordinate off a cheap H-derived point" family at
author-plausible bounds, on top of seat 045's grids, and
push H's role further toward checkpoint/format-proof only.

If CI prints a `HIT`: report seat and family to the
coordinator privately; do not print or commit the scalar or
its derivation. A k-hit still needs exact z to extract d.

## Next step

If negative: do not widen multiples/coefficient bounds —
that is brute-force theatre against the author's own hint.
Remaining live forks stay exact signed bytes z, transcription
ground truth, and non-point channels; H then stands as
format proof, and any further H algebra needs a new author
hint or a structurally different transform class (e.g.
coordinate bytes interleaved with sel9 bytes), not bigger
grids.

Keyword-kwarg trap grep and f-string grep: run before handoff
(see seat report); the script uses `%` formatting only. No
shared files edited; nothing committed or pushed by this seat.
