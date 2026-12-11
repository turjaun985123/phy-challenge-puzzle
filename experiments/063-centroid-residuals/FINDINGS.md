# Seat 063 — Measured centroid residuals vs fitted sqrt spiral

Status: **designed, CI-pending.** No local execution was performed
(CI-only law). Generated counts below are exact by construction;
unique counts, oracle muls, census values and hits become final
only when CI prints them on the integrating commit. A hit prints
`HIT` + family only — never the scalar, never a WIF, never the
candidate bytes.

Labels: **[PROVEN]** CI-checked in this repo or arithmetic ·
**[CLAIM]** author/community statement · **[INFERENCE]** follows
from labelled premises.

## Hypothesis

Seat 060 ranked this seat third in Batch 07: *"063 — Measured
centroid coordinate quantization. Stdlib PNG decode (seat 016 route
exists); per-cell centroid residual dx/dy against the fitted sqrt
spiral, quantized to bytes at pre-registered scales, windows in
draw/arm order. Falsifiable: counted set plus residual-distribution
census (structured vs noise-like). Survives: 031 read residual
cells as scalars and 046 read grey values; measured coordinate
residuals as a byte stream are unread. Distinct from seat 060's
formula coordinates: 063 reads where glyphs actually are,
including author placement jitter, if any."*

The signed text's pointer is "spacestamps … carefully measuring"
**[CLAIM, signed text]**. If the author placed glyphs with a
deliberate per-cell offset channel, the offset of each glyph's
measured centroid from the fitted spiral centre is where it would
live. If placement was a plain script spiral, residuals are glyph-
shape centroid offsets plus rendering/sampling noise, and both the
census and the oracle check should come back noise-like / hits=0.
Either outcome is a measured answer: a negative closes measured
centroid residuals at the scales below; a structured census with
hits=0 would be the first pixel-geometry lead in the programme and
would justify a follow-up seat at finer scales.

Why the dead list does not already kill it:

- Seat 016 **[PROVEN]** fitted the geometry (phyllotaxis sqrt
  spiral, sign=-1, 240/256 cells covered, spearman(n, radius) =
  0.9978) but read per-cell *grey*, never centroid residuals as
  data.
- Seat 031 read the *unmatched* residual cells (area below
  threshold) as scalars/bit planes; it did not quantize the
  dx/dy residuals of the matched cells.
- Seat 046 read modal/centre grey values; seat 024 glyph-shape
  descriptors (pipeline invalid); seat 029 grey histograms.
- Seat 060 quantized *formula* coordinates from draw index alone
  (no PNG, no measurement) — dead. This seat measures the actual
  pixels, so author placement jitter, if any exists, is included
  here and was invisible there.
- Seat 004 tested angle/radius byte generators over selected index
  sequences, not measured Cartesian residuals.

## Pre-registered quantization (fixed before CI)

Residual per cell `n = 0..255` (draw order, in-out A,B; even `n` =
arm A, odd `n` = arm B):

- `dx = centroid_x - predicted_x`, `dy = centroid_y - predicted_y`
  in full-resolution pixels, after the centroid refit (below).
- `dr`, `dt`: (dx, dy) decomposed along the predicted radial
  direction (spiral centre → predicted centre) and its CCW tangent.
- Cells with sampled area < 20 (seat 016 threshold) have no
  measured centroid: residual is **0 by convention** in every
  stream, excluded from the census, count printed (seat 016/031
  shape suggests ~4–16 such cells; the count is never asserted).

Scales — exactly three, fixed here: **k ∈ {1, 2, 4} per pixel**,
i.e. 1 LSB = 1 px, 0.5 px, 0.25 px. Rounding is round-half-even
(Python `round`). Encodings:

| Encoding | Byte | Applies to |
|---|---|---|
| offset | `clamp(round(128 + d*k), 0, 255)` (saturates at d ≈ ±127/k px) | dx/dy and dr/dt, all 3 scales |
| wrap | `round(d*k) mod 256` (two's-complement low byte) | dx/dy only, all 3 scales |

Streams per (scale, encoding) config: first-coordinate bytes,
second-coordinate bytes, and the two interleaved cell by cell —
each in three orders: **draw** (256 cells), **arm A** (128 cells),
**arm B** (128 cells). Every contiguous 32-byte window of every
stream is one candidate, checked once (global dedup) with
`oracle.mul_jac` as both `k` (`x mod n == r`, z-free) and `d`
(compressed point == target pubkey).

| Family | Construction | Generated |
|---|---|---|
| `cart_window` | dx/dy: 3 scales × 2 encodings × (draw 225+225+481 + armA 97+97+225 + armB 97+97+225 = 1769) | 10,614 |
| `polar_window` | dr/dt: 3 scales × offset only × 1769 | 5,307 |
| **Total** | | **15,921** |

Generated counts are asserted in code. Unique count, oracle muls
(= unique candidates actually multiplied; value 0 mod n skipped)
and hits are printed by CI. No other scales, encodings, orders or
window sizes are tried in this seat; anything else is a new seat
with its own pre-registration, not a tweak of this one.

## Method (`run.py`, CI only, pure stdlib, deterministic)

- **Anchors (proven only, asserted):** header 39; `s` 9
  significant bytes, all odd, distinct, sorted =
  11, 41, 43, 91, 137, 161, 171, 177, 217; transcription 256 rows,
  arms 128/128, sel9 all arm A, sel9 codepoint low bytes == H body
  byte-for-byte, H on-curve; `mul_jac(1)` == generator; ANALYSIS.md
  anchors for the seat 016 geometry result. Any anchor failure
  invalidates the run.
- **PNG decode (seat 016 route):** chunk walk with CRC
  verification, sha256 asserted against `data/puzzle.json`,
  dimensions asserted 2048×2048 (PUZZLE.md), `zlib` inflate,
  unfilter with big-int SWAR bytewise addition for Sub/Up and
  per-byte Average/Paeth loops; color types 0/2/3/4/6, bit depths
  8/16, Adam7 all handled. **Downsampling:** unfilter must see
  every row (filters chain), but only rows with `y % 2 == 0` are
  retained, and all mask/centroid statistics are at **stride 2**
  exactly as seats 016/031 (centroids accurate to ~1 px at that
  stride). This bounds memory and every downstream loop without
  changing the measurement definition.
- **Foreground + coin (016/031 rules):** sampled colour census;
  foreground = alpha ≥ 128 if >20% transparent, else alpha ≥ 128
  and max channel distance from modal background > 24 (built with
  translate tables + big-int OR/AND, identical result to 016's
  per-pixel loop). Coin = saturated foreground (max−min channel
  > 40; gold vs grey glyphs), centroid + radius estimate printed;
  `rmax` = p99.5 foreground radius from the coin centre.
- **Spiral fit (proven family only):** phyllotaxis sqrt spiral
  `r ∝ sqrt((n+p1)/(255+p1))`, `θ = sign·n·golden angle`. Stage 1:
  18 configs (sign ±1 × scale {0.95, 0.985, 1.02} × p1 {0.5, 1, 2})
  × θ₀ in 1° steps, scored by foreground density in ~28 px boxes
  at every 4th predicted centre (integral image, as 016). Sign +1
  is a printed control; the winner is chosen by score, never
  asserted (016 proved sign=-1). Stage 2: hill-climb θ₀, scale,
  centre, p1 on full density for the top 3 configs.
- **Assignment + refit (016/031):** sampled foreground pixels to
  nearest predicted centre, coin disc excluded, >100 px
  unassigned. The 3×3 bucket search (128 px buckets) is exact for
  the ≤100 px acceptance rule: any centre within 100 px lies in
  the same or an adjacent bucket. Parameters are then refit to
  per-cell centroids (area-weighted RMS, cells with area ≥ 20) by
  the same hill-climb, cells are reassigned once, and residuals
  are measured against the refit centres. The refit absorbs any
  global translation/rotation/scale/offset-parameter error, so
  residuals are per-cell deviations, not fit slack. RMS before/
  after is printed.
- **Residual census (structured vs noise):** over filled cells
  only — dx/dy/dr/dt/residual distribution (mean, median, sd,
  p10/p90, min/max); sign and quadrant balance; per-arm means;
  Pearson/Spearman correlation of dx/dy/residual with n, predicted
  radius and area; dx–dy and dr–dt correlation; sel9 residuals
  printed individually; quantized-byte entropy / distinct count /
  max frequency / saturation count at each pre-registered scale
  (offset encoding). **Permutation controls:** 2,000 seeded
  shuffles (seed 63063) of residual values among filled positions,
  adjacency pairs and arm labels fixed, for three primary
  statistics: lag-1 autocorrelation of dx in draw order, lag-1
  autocorrelation of dy, and arm-mean-difference magnitude
  |(meanA−meanB) of (dx, dy)|. **Pre-registered flag rule:**
  `structured_flag=True` iff any primary permutation p < 0.01.
  The flag is a census verdict only; it never gates the oracle
  check, which runs on the full counted set regardless.
- **Oracle check:** every unique candidate, one `mul_jac`, tested
  as `k` and as `d`. Exit 0 on a clean negative.

## Counts and runtime budget

- Generated: **15,921** (asserted; table above). Unique/muls/hits:
  CI-printed, unknown at writing time — this seat executed nothing
  locally, per repo law.
- Runtime shape: PNG unfilter is the dominant fixed cost and is
  the same code path seats 016/031 ran in CI; retaining only
  stride-2 rows halves downstream work vs 016. Stage 1 is
  18 × 360 = 6,480 density evaluations on 64 centres; assignment
  is two passes over sampled foreground with the exact 3×3 bucket
  search (cheaper than 016's ring search); permutation controls
  are 2,000 × ~256 operations; oracle work is ≤15,921 Jacobian
  muls (seat 013 ran ~10.7k, seat 060 ~5.3k, both inside the seat
  budget). Expected well under the ~45 s seat limit; elapsed time
  is printed at every stage so CI shows the real number.

## Interpretation rules (fixed before CI)

- **Hit (any family):** the channel is found; family name in the
  log identifies scale/encoding class only to family granularity
  (`cart_window` vs `polar_window`). Scalar is never printed;
  integrator handles recovery under the standing law (never commit
  a hitting WIF/privkey).
- **hits=0, structured_flag=False:** measured centroid residuals
  at 1 / 0.5 / 0.25 px per LSB, offset and wrap encodings, draw
  and arm orders, Cartesian and polar — dead as a byte channel,
  and the residual distribution is consistent with glyph-shape
  offsets plus noise under the permutation controls. This closes
  seat 060's rank-3 lane as specified; it does not close finer
  quantization, bbox-corner (rather than centroid) residuals, or
  per-glyph anchor estimation via template matching — each would
  need its own pre-registered seat and a reason to believe the
  author channel lives below the glyph-shape noise floor.
- **hits=0, structured_flag=True:** residuals carry order/arm
  structure the permutation null does not explain, but not at
  these scales/encodings as a direct scalar. That is a lead, not
  a solution: next step is a follow-up seat varying exactly one
  axis (scale, encoding, or anchor definition) under new
  pre-registration, with the census statistic that fired as the
  target. Glyph-shape confounding (below) must be excluded first
  — e.g. structure driven by a few glyph classes whose centroids
  sit systematically off-anchor.
- **Low filled count or wrong-sign winner:** if filled cells come
  back far below the seat 016 shape (240/256) or sign +1 wins
  stage 1, the measurement pipeline has diverged from 016/031 and
  the census/candidate results are not interpretable until the
  divergence is explained. The run still exits 0 and prints
  everything needed to diagnose; no count is asserted precisely
  so this failure mode is visible instead of fatal.

## Limits and confounds (stated, not hidden)

- **Centroid ≠ glyph anchor.** A glyph's ink centroid sits offset
  from its placement anchor by an amount that depends on the
  glyph's shape (tens of px is plausible). Residuals therefore
  mix author placement (the hypothesized channel) with per-glyph
  shape offsets (noise for this purpose, but deterministic). The
  census controls test order/arm structure, which shape offsets
  should not produce unless glyph classes cluster by position;
  the oracle check is exact regardless. A negative does not prove
  placement was jitter-free below the shape-offset floor.
- **Stride 2 sampling** quantizes centroids to ~1 px accuracy;
  the k=4 scale (0.25 px/LSB) therefore reads partly sampling
  noise. It is included because it was pre-registered as the fine
  end of the scale ladder, and its byte-entropy/saturation census
  lines show how much signal it can carry.
- **Saturation/wrap:** offset encoding saturates beyond
  ±127/k px (±127, ±63.5, ±31.75 px for k=1, 2, 4); saturation
  counts are printed per scale. Wrap encoding aliases residuals
  differing by 256/k px. If most residuals saturate at k=4, that
  config's windows are mostly 0/255 bytes and its negative is
  weak evidence — the census lines make this checkable.
- **Unfilled cells** contribute residual 0 (byte 128 offset /
  0 wrap) to every stream. Windows spanning them test that
  convention, not a measurement. Their positions are printed.
- **Refit absorption:** any channel encoded as a global spiral
  parameter shift (centre, rotation, scale, p1) is absorbed by
  the refit and invisible here; seat 016's fitted parameters are
  the place to look for that, and they matched a plain script
  spiral.
- Only the stated scales/encodings/orders/window size are tested.
  Reversed order, arm-concatenated order, 16-bit quantization,
  sign/magnitude encodings and bbox residuals are **not** covered
  and must not be claimed closed by this seat.

## Traps avoided

Keyword-argument trap (the `pass=` SyntaxError family that killed
seats in Batches 004/008): no keyword argument in `run.py` uses a
Python keyword as its name; checked by reading the file before
delivery. No f-strings, no base64 in `run.py` (the oracle module
handles signature decoding). No shared-file edits, no commits by
this seat; only `experiments/063-centroid-residuals/run.py` and
this file were written. Seat 016's `run.py` was read, not edited;
its decode/fit/assignment method is reused in substance with the
stride-2 row-retention and exact bucket-search changes stated
above.
