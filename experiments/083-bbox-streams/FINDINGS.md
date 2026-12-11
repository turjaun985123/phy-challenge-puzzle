# Seat 083 — Bbox-corner residuals and bbox-dimension quantized streams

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

Seat 080 ranked this seat third in Batch 09: *"083 — Bbox-corner
and bbox-dimension quantized streams. Per-cell bounding-box corner
residuals and width/height/aspect quantized to bytes in draw/arm
order, windows and exact forms, counted, with a distribution
census. Falsifiable: counted set plus census. Survives: 063 named
bbox-corner residuals as explicitly not covered; 024 used bbox
descriptors for glyph identification, never as a scalar stream;
078 (conditional) reads mean grey, a different measured quantity.
Transcription-immune, like 060/063."*

Seat 078 has since closed negative **[PROVEN, ANALYSIS Batch 08]**:
mean-grey stream 21,624 generated / 10,444 unique, hits=0, cells
252/256. That strengthens the premise here only in the negative
sense: per-cell grey is dead, per-cell centroid residual is dead
(063: 15,921 unique, `structured_flag=False`, perm p ≥ 0.18
**[PROVEN, ANALYSIS Batch 07]**), and the bbox is the remaining
per-cell geometric summary no seat has read as data.

The signed text's pointer is "spacestamps … carefully measuring"
**[CLAIM, signed text]**. If the author placed glyphs with a
deliberate per-cell geometry channel, the ink bounding box is a
plausible carrier distinct from the centroid: corner residuals
against the formula spiral position record where the glyph's
extent sits, and width/height/aspect record the glyph's rendered
size, which a generation script controls directly (font size /
scale per glyph) even when placement is a plain spiral. If both
placement and glyph size were plain script output, corner
residuals and dimensions are glyph-shape quantities plus
rendering/sampling noise, the census should come back noise-like
under the permutation controls, and the oracle check hits=0.
Either outcome is a measured answer: a negative closes bbox
corner/dimension byte streams at the quantizations below; a
structured census with hits=0 would be a pixel-geometry lead
justifying one follow-up seat varying exactly one axis.

Why the dead list does not already kill it:

- Seat 016 **[PROVEN]** fitted the geometry (phyllotaxis sqrt
  spiral, sign=-1, 240/256 cells covered, spearman(n, radius) =
  0.9978) and measured per-cell bbox as part of its census, but
  never read bbox quantities as a candidate stream.
- Seat 063 read measured *centroid* residuals (dx/dy, dr/dt) as
  byte streams — dead — and explicitly listed bbox-corner
  residuals, reversed order and arm-concatenated order as **not
  covered**. This seat is that named gap, plus dimensions.
- Seat 024 used bbox descriptors for glyph *identification* (its
  pipeline was invalid for that purpose); it never window-read
  bbox quantities as scalars.
- Seat 078 read per-cell mean grey; seats 046/029 modal/centre
  grey and grey histograms; seat 031 unmatched residual cells.
  None read corner position or extent.
- Seat 060 quantized *formula* coordinates from draw index alone
  (no PNG, no measurement) — dead. This seat measures actual
  pixels, so author placement/size jitter, if any, is included.

## Pre-registered quantization (fixed before CI)

Per cell `n = 0..255` (draw order, in-out; even `n` = arm A, odd
`n` = arm B), from sampled foreground pixels assigned to the cell
(stride 2, full-resolution coordinates, as 016/063):

- `tl_dx = minx - pred_x`, `tl_dy = miny - pred_y`,
  `br_dx = maxx - pred_x`, `br_dy = maxy - pred_y`, where
  `(pred_x, pred_y)` is the refit formula spiral centre.
- `width = maxx - minx + 2`, `height = maxy - miny + 2` (extent
  covering the sampled pixels; STRIDE = 2), `aspect = width/height`.
- Cells with sampled area < 20 (seat 016 threshold) have no
  measured bbox: corner residuals **0**, width = height = **0**,
  aspect = **1** by convention in every stream, excluded from the
  census, count printed (seat 078 shape suggests ~4 such cells;
  the count is never asserted).

Encodings — exactly these, fixed here. Rounding is round-half-even
(Python `round`) throughout:

| Stream group | Byte | Streams |
|---|---|---|
| `corner_offset` | `clamp(round(128 + d*k), 0, 255)`, k ∈ {1, 2} px⁻¹ | tl_dx, tl_dy, br_dx, br_dy × 2 scales = 8 |
| `corner_wrap` | `round(d) mod 256` (two's-complement low byte) | 4 corner quantities = 4 |
| `dim` | `clamp(round(scale * extent), 0, 255)`, scale ∈ {1, 2} | width, height × 2 scales = 4 |
| `aspect` | `clamp(round(128 * aspect), 0, 255)`; `clamp(round(128 + 64*log2(aspect)), 0, 255)` | 2 |
| `interleave_wh` | (width, height) bytes at scale 1, interleaved per cell | 1 (2 B/cell) |
| `quad_corner` | (tl_dx, tl_dy, br_dx, br_dy) offset k=1, interleaved per cell | 1 (4 B/cell) |

Scale rationale: bbox corners are measured on the stride-2 grid,
so corner residuals carry no information below ~0.5 px and
k ∈ {1, 2} (1 and 0.5 px per LSB) spans the meaningful range
without the saturation seat 063's k=4 showed at ±31.75 px; offset
k=2 saturates only beyond ±63.5 px, outside any plausible glyph
half-extent, and saturation counts are printed per stream so this
is checkable. Width/height at scale 1 is the natural pixel byte;
scale 2 is the half-pixel reading. The two aspect encodings are
the linear and log-symmetric readings of the same ratio.

Orders: **draw, draw reversed, arm A, arm A reversed, arm B,
arm B reversed** for every stream's exact forms and for all
windows except `quad_corner`, whose windows use the three forward
orders only (reverse-order quad information still enters via its
exact forms; this is the one deliberate asymmetry, made to bound
oracle muls). Every contiguous 32-byte window is checked
big-endian and little-endian. Exact forms per ordered sequence:
whole sequence (mod n), first 32 bytes, last 32 bytes, each BE
and LE — for single-quantity streams the whole form is the exact
256-byte draw / 128-byte arm form. Every candidate is checked
once (global dedup) with `oracle.mul_jac` as both `k`
(`x mod n == r`, z-free) and `d` (compressed point == target
pubkey).

| Family | Construction | Generated |
|---|---|---|
| `corner_offset` | 8 streams × (225+225+97+97+97+97 windows × 2 endian) | 13,408 |
| `corner_wrap` | 4 streams × 1,676 | 6,704 |
| `dim` | 4 streams × 1,676 | 6,704 |
| `aspect` | 2 streams × 1,676 | 3,352 |
| `interleave_wh` | (481+481+225+225+225+225) × 2 | 3,724 |
| `quad_corner` | forward windows (993+481+481) × 2 | 3,910 |
| `*_exact` (6 families) | 20 streams × 6 orders × 3 forms × 2 endian | 720 |
| **Total** | | **38,522** |

Generated counts are asserted in code, per family. Unique count,
oracle muls (= unique candidates actually multiplied; value 0
mod n skipped) and hits are printed by CI. Muls are bounded by
construction: reversed-order single-quantity windows duplicate
forward windows endian-swapped, so unique muls ≤ 18×838
(single-quantity windows) + 3,724 + 3,910 + 720 = **23,438**,
and in practice less (cross-scale and cross-quantity collisions).
No other scales, encodings, orders or window sizes are tried in
this seat; anything else is a new seat with its own
pre-registration, not a tweak of this one.

## Method (`run.py`, CI only, pure stdlib, deterministic)

- **Anchors (proven only, asserted):** header 39; `s` 9
  significant bytes, all odd, distinct, sorted =
  11, 41, 43, 91, 137, 161, 171, 177, 217; transcription 256 rows,
  arms 128/128, sel9 all arm A, sel9 codepoint low bytes == H body
  byte-for-byte, H on-curve; `mul_jac(1)` == generator; ANALYSIS.md
  anchors for the seat 016 geometry result, the seat 063 centroid
  death and Batch 08. Any anchor failure invalidates the run.
- **PNG decode (seat 016/063 route):** chunk walk with CRC
  verification, sha256 asserted against `data/puzzle.json`,
  dimensions asserted 2048×2048 (PUZZLE.md), `zlib` inflate,
  unfilter with big-int SWAR bytewise addition for Sub/Up and
  per-byte Average/Paeth loops; color types 0/2/3/4/6, bit depths
  8/16, Adam7 all handled. Only rows with `y % 2 == 0` are
  retained after unfiltering, and all mask/bbox statistics are at
  **stride 2** exactly as seats 016/063/078. This bounds memory
  and every downstream loop without changing the measurement
  definition.
- **Foreground + coin (016/063 rules):** sampled colour census;
  foreground = alpha ≥ 128 if >20% transparent, else alpha ≥ 128
  and max channel distance from modal background > 24. Coin =
  saturated foreground (max−min channel > 40; gold vs grey
  glyphs), centroid + radius estimate printed; `rmax` = p99.5
  foreground radius from the coin centre.
- **Spiral fit (proven family only):** phyllotaxis sqrt spiral
  `r ∝ sqrt((n+p1)/(255+p1))`, `θ = sign·n·golden angle`. Stage 1:
  18 configs (sign ±1 × scale {0.95, 0.985, 1.02} × p1 {0.5, 1, 2})
  × θ₀ in 1° steps, scored by foreground density in ~28 px boxes
  at every 4th predicted centre (integral image, as 016). Sign +1
  is a printed control; the winner is chosen by score, never
  asserted (016 proved sign=-1). Stage 2: hill-climb θ₀, scale,
  centre, p1 on full density for the top 3 configs.
- **Assignment + refit (016/063, bbox added):** sampled foreground
  pixels to nearest predicted centre, coin disc excluded, >100 px
  unassigned, exact 3×3 bucket search (128 px buckets). Each cell
  accumulates area, coordinate sums and **min/max x/y**. Parameters
  are refit to per-cell centroids (area-weighted RMS, cells with
  area ≥ 20) by the same hill-climb, cells are reassigned once,
  and bbox quantities are measured against the refit centres. The
  refit absorbs any global translation/rotation/scale/offset
  error, so corner residuals are per-cell deviations, not fit
  slack. RMS before/after is printed.
- **Distribution census (structured vs noise):** over filled cells
  only — tl_dx/tl_dy/br_dx/br_dy/width/height/aspect distribution
  (mean, median, sd, p10/p90, min/max); per-arm means;
  Pearson/Spearman correlation of each quantity with n, predicted
  radius and area; width–height and corner-vs-centroid-residual
  correlations; sel9 cells printed individually;
  quantized-byte entropy / distinct count / max frequency /
  saturation count for all 18 single-quantity stream definitions.
  **Permutation controls:** 2,000 seeded shuffles (seed 83083) of
  quantity values among filled positions, adjacency pairs and arm
  labels fixed, for four primary statistics: lag-1 autocorrelation
  of width, of height and of aspect in draw order, and arm-mean
  difference magnitude |(meanA−meanB) of (width, height)|.
  **Pre-registered flag rule:** `structured_flag=True` iff any
  primary permutation p < 0.01. The flag is a census verdict only;
  it never gates the oracle check, which runs on the full counted
  set regardless.
- **Oracle check:** every unique candidate, one `mul_jac`, tested
  as `k` and as `d`. Exit 0 on a clean negative.

## Counts and runtime budget

- Generated: **38,522** (asserted per family; table above).
  Unique/muls/hits: CI-printed, unknown at writing time — this
  seat executed nothing locally, per repo law. Muls ≤ 23,438 by
  the dedup bound above.
- Runtime shape: PNG unfilter is the dominant fixed cost and is
  the same code path seats 016/063/078 ran in CI; stride-2 row
  retention halves downstream work vs 016. Stage 1 is
  18 × 360 = 6,480 density evaluations on 64 centres; assignment
  is two passes over sampled foreground with the exact bucket
  search (bbox min/max adds four comparisons per assigned pixel);
  permutation controls are 2,000 × ~256 operations; oracle work
  is ≤23,438 Jacobian muls (seat 063 ran 15,921 unique and seat
  078 21,624 generated through the same pipeline shape). Expected
  under the ~45 s seat limit; elapsed time is printed at every
  stage so CI shows the real number.

## Interpretation rules (fixed before CI)

- **Hit (any family):** the channel is found; family name in the
  log identifies the quantity/encoding class. Scalar is never
  printed; integrator handles recovery under the standing law
  (never commit a hitting WIF/privkey).
- **hits=0, structured_flag=False:** bbox corner residuals at
  1 / 0.5 px per LSB (offset and wrap), width/height at scales
  1/2, aspect linear and log, interleaved (w,h) and corner-quad
  forms, draw/arm/reverse orders, BE/LE windows and exact
  256/128 forms — dead as a byte channel, and the bbox quantity
  distribution is consistent with glyph-shape extents plus noise
  under the permutation controls. This closes seat 080's rank-3
  lane as specified; it does not close finer quantization,
  bbox-centre residuals, per-glyph anchor estimation via template
  matching, or full-resolution (stride-1) bbox measurement — each
  would need its own pre-registered seat and a reason to believe
  the author channel lives below the glyph-shape noise floor.
- **hits=0, structured_flag=True:** bbox quantities carry
  order/arm structure the permutation null does not explain, but
  not at these quantizations as a direct scalar. That is a lead,
  not a solution: next step is a follow-up seat varying exactly
  one axis (scale, encoding, or anchor definition) under new
  pre-registration, with the census statistic that fired as the
  target. Glyph-shape confounding (below) must be excluded first —
  e.g. structure driven by glyph classes whose extents cluster by
  position or arm.
- **Low filled count or wrong-sign winner:** if filled cells come
  back far below the seat 078 shape (252/256) or sign +1 wins
  stage 1, the measurement pipeline has diverged from 016/063/078
  and the census/candidate results are not interpretable until
  the divergence is explained. The run still exits 0 and prints
  everything needed to diagnose; no count is asserted precisely
  so this failure mode is visible instead of fatal.

## Limits and confounds (stated, not hidden)

- **Bbox ≠ glyph anchor, extent ≠ author size.** A glyph's ink
  bbox sits offset from its placement anchor and its extent
  depends on the glyph's shape (a wide glyph vs a narrow one at
  the same font size differ by tens of px). Corner residuals and
  dimensions therefore mix any author placement/size channel with
  per-glyph shape quantities (deterministic, but noise for this
  purpose). The census controls test order/arm structure, which
  shape quantities should not produce unless glyph classes cluster
  by position; the oracle check is exact regardless. A negative
  does not prove placement/size was jitter-free below the
  shape-quantity floor.
- **Stride 2 sampling** quantizes corners to the even-coordinate
  grid and width/height to even extents (+2 convention); a
  channel encoded at 1 px granularity in true ink extent is read
  here at 2 px granularity and could be missed. Full-resolution
  bbox is a different, heavier seat.
- **Assignment clipping:** pixels >100 px from every predicted
  centre are unassigned and pixels nearer a neighbouring centre
  belong to that cell, so a glyph whose ink crosses the midpoint
  to a neighbour has a clipped bbox. This is the 016/063 cell
  definition, kept for comparability; the census min/max lines
  show whether extents look clipped.
- **Saturation/wrap:** corner offset saturates beyond ±127/k px
  (±127, ±63.5 px for k=1, 2); dim scale 2 saturates beyond
  127.5 px extent; aspect128 saturates beyond aspect ≈ 1.99.
  Saturation counts are printed per stream. Wrap aliases residuals
  differing by 256 px, and absent saturation the wrap stream is
  the k=1 offset stream XOR 0x80 per byte — a distinct candidate
  set, included because a signed-byte reading is a plausible
  author encoding, not because it is independent evidence.
- **Unfilled cells** contribute conventional values (corner byte
  128 offset / 0 wrap, dim byte 0, aspect bytes 128/128) to every
  stream. Windows spanning them test that convention, not a
  measurement. Their positions are printed.
- **Refit absorption:** any channel encoded as a global spiral
  parameter shift (centre, rotation, scale, p1) is absorbed by
  the centroid refit and invisible here; seat 016's fitted
  parameters are the place to look for that, and they matched a
  plain script spiral.
- Only the stated scales/encodings/orders/window size are tested.
  Bbox-centre residuals, TR/BL corner streams as separate
  quantities (they are determined by tl/br + width/height, but a
  stream reading them directly is a different byte sequence),
  reverse-order quad windows, 16-bit quantization and
  sign/magnitude encodings are **not** covered and must not be
  claimed closed by this seat.

## Traps avoided

Keyword-argument trap (the `pass=` SyntaxError family that killed
seats in Batches 004/008): no keyword argument in `run.py` uses a
Python keyword as its name; checked by reading the file before
delivery. No f-strings, no base64 in `run.py` (the oracle module
handles signature decoding). No shared-file edits, no commits by
this seat; only `experiments/083-bbox-streams/run.py` and this
file were written. Seats 016/063/078 `run.py` were read, not
edited; their decode/fit/assignment method is reused in substance
with the bbox min/max accumulation and the candidate/census
sections stated above.
