# Seat 098 — Per-cell ink-coverage / dark-ink fraction streams

Status: **designed, CI-pending.** No local execution was performed
(CI-only law). Counts below are exact by construction; verdicts become
final only when CI prints them on the integrating commit. A hit prints
`HIT` + coarse family only — never the scalar, never a raw stream.

## Hypothesis

Coverage fraction is a different statistic from the grey readings
already dead: seat 078 read per-cell **mean** grey as bytes
(21,624 generated / 10,444 unique, hits=0), seat 046 read
modal/centre/median/min/max grey **values** (6,993 unique, hits=0),
seat 016 killed mean-vs-tone and seat 029 histogram-shape-vs-tone.
None of those reads **what fraction of a cell's ink is dark**. That
fraction is nonlinear in the luminance histogram (a threshold
count, not an average), so it is not a re-encoding of 078's mean
stream: two cells with the same mean can have very different
dark-pixel fractions, and vice versa. If the author planted a
deliberate per-cell ink level — a chosen dark-pixel proportion, or
a chosen glyph ink area — a solver recovers it as a fraction even
when the mean is unremarkable, and "carefully measuring" (signed
text) is the kind of pointer that fits. If a quantized coverage
stream (or a 32-byte window of it) is `k` or `d`, the z-free
r-match / d-oracle fires.

One series is a labelled control, not a new channel:
`ink_weighted = sum(255-lum)/(255*area) = 1 - mean/255` exactly,
an affine copy of 078's inverted mean. It runs so that a hit there
is recognised as the old mean channel, not mistaken for coverage.

## Method (`run.py`, CI only, pure stdlib, deterministic)

- **Extraction reused, not reinvented:** seat 078's proven pipeline
  copied — hand PNG decode (chunk walk + CRC, `zlib` inflate, SWAR
  unfilter, colour types 0/2/3/4/6, bit depths 8/16, Adam7; sha256
  cross-checked against `data/puzzle.json`; all 2048 scanlines are
  filter type 2 per 063/069, so decode takes the fast Up path),
  stride-2 foreground mask (016 rule), coin = saturated foreground,
  proven `phyllo_sqrt` family refit only (both winding signs, sign
  −1 expected; 18 configs × 360 θ₀ steps, density hill-climb,
  centroid refit as in 063/078), sampled foreground pixels assigned
  to the nearest predicted centre (coin disc excluded, >100 px
  unassigned). A sign flip or covered cells (area ≥ 20) below 200
  prints a divergence diagnostic — downstream numbers are then
  extraction-suspect, not evidence. Cell coverage count is printed
  (`CELLS covered_area>=20=…/256`, plus nonempty/empty/low-area
  positions and max area).
- **Eight raw fraction series** in [0, 1] from the exact 256-bin
  Rec.709 luminance histogram over assigned foreground pixels:
  dark-pixel fraction `count(lum <= T)/area` at thresholds
  T = 32, 64, 96, 128, 160, 192; ink-area coverage
  `area / max area` over nonempty cells; and the ink-weighted
  control above. Empty cells (area 0) read 0.0 by stated convention
  and are excluded from ranking and bit medians; low-area cells
  (< 20 sampled px) keep measured fractions and are listed.
- **Quantizations:** byte `round-half-up(f*255)` for all 8 series;
  rank scaled to 0..255 (ties by cell index, empty excluded → 0)
  for dark64 / dark128 / area_frac; nibble `round-half-up(f*15)`
  packed high-first for dark64 / dark128 / area_frac /
  ink_weighted; above-median bit (median over nonempty cells,
  printed with ones count) packed MSB- and LSB-first for
  dark64 / dark128 / area_frac.
- **Orders:** draw asc/desc (in-out / out-in), arm A asc, arm B
  asc, plus sel9 s-order/asc/desc (positions = s bytes − 1,
  asserted against the signature). Arm-desc and arm-concatenation
  (A+B / B+A) orders are deliberately omitted to keep the unique
  count bounded; that is the stated residual gap. Every contiguous
  32-byte window of the byte/rank/nibble streams in both
  endianesses; every sequence also gets exact forms: as-is, tiled
  to 32, right-padded to 32, complement, nibble-swap, xor with the
  9 significant s bytes (each BE/LE), and whole-sequence integer
  mod n (BE/LE). Bit streams get exact forms only (a 32-byte
  window of the draw bit stream is the whole sequence).
- **Oracle:** every unique scalar checked once with `mul_jac` as
  both `k` (`x mod n == r`, z-free) and `d` (compressed point vs
  target pubkey). A hit prints `HIT family=<coarse>` where the
  family is the first-seen coarse family of that scalar
  (`dark_threshold_*`, `area_coverage_*`,
  `ink_weighted_control_*` × byte/rank/nibble/bit) — nothing else.
  Controls asserted/printed: header 39, 9 significant s bytes,
  sel9 s-order derivation and all-arm-A, `mul_jac(1)` = generator,
  stream lengths/byte range, fraction range, dark-threshold
  monotonicity per cell, histogram-area identity, generated count,
  geometry coverage count + centroid residual median/p90/max,
  sel9 cells covered /9, H (community point) on-curve roundtrip.
  Every assert is construction-exact or a proven anchor; no
  coverage/entropy value is asserted.
- **Distribution census** (printed before candidates): per-series
  min/p25/median/p75/max/mean/sd over nonempty cells, distinct
  values at 4dp, **saturation counts** (cells at f=0 and f=1 —
  the capacity measure for a threshold), arm A vs arm B means,
  sel9 aggregate (n/mean/min/max — never the raw stream);
  per-byte-stream distinct values, entropy bits/byte, mean/min/max,
  zero/255 counts, top-8 values; byte agreement between adjacent
  thresholds and vs the ink-weighted/area streams; global
  assigned-foreground grey histogram top-10.

## Counts

Exact by construction (asserted in code): **18,054 generated**

| Family group | Construction | Generated |
|---|---|---|
| byte + rank | 11 streams × [windows (225+225+97+97) × 2 endianesses = 1,288 + 7 sequences × (12 exact + 2 whole) = 98] = 11 × 1,386 | 15,246 |
| nibble | 4 series × [windows (97+97+33+33) × 2 = 520 + 7 sequences × 14 = 98] = 4 × 618 | 2,472 |
| bit | 3 series × 4 orders × 2 packings × 14 | 336 |
| **Total** | | **18,054** |

Unique is therefore ≤ 18,054 `mul_jac` calls by construction —
below seat 078's 21,624 bound on the same extraction, so the
< 45 s CI budget is inherited, not re-guessed. Unique/invalid/
hits, coverage, saturation and all census numbers are printed by
CI (prefixes `SIG`, `PNG`, `PIXEL`, `MASK`, `COIN`, `GEOMETRY`,
`MODEL`, `REFIT`, `CONTROL`, `CELLS`, `DIST`, `CENSUS`, `AGREE`,
`BITS`, `FAMILY`, `CANDIDATES`, `SUMMARY`) and are **not yet
known** at writing time. `SUMMARY` prints cells covered/nonempty,
generated, unique, hits.

## Honest limits (cell-fill / denominator)

- **Dark fractions are conditional on assigned foreground.** The
  denominator is the cell's assigned foreground pixel count, not
  the cell's territory: background inside the glyph's Voronoi
  region, pixels >100 px from every centre, and coin-disc pixels
  are all excluded. A true territory-coverage fraction
  (dark px / territory px) is **not** measured by this seat; it
  would need a background-inclusive assignment pass, which is a
  different extraction and a named follow-up only if the census
  here shows structure.
- **Area coverage is relative, not nominal.** `area/max_area`
  confounds glyph identity (a wide glyph has more ink), spiral
  radius (outer cells have more room), and assignment spill
  between neighbours. Its rank stream is the same information
  without the max-area scaling. Neither is a fraction of a
  nominal cell box/disc.
- **Stride-2 sampling** (as 016/063/078): fractions are over
  sampled pixels; granularity is 1/area, so low-area cells
  (< 20 sampled px, listed by position) have fraction steps
  coarser than 0.05 and their byte/nibble values are noisy.
  Empty cells read 0.0 by convention — a planted value there, if
  any, is unreadable by construction and the empty count is
  printed so the size of that hole is known.
- **Threshold choice is pre-registered, not exhaustive:** six
  thresholds at 32-step spacing. A channel planted at, say,
  T=100 exactly, or as a mid-band fraction (e.g. 64<lum≤192),
  is only approximated by the neighbouring thresholds/ranks.
- Assignment fidelity is inherited from the 016 geometry refit;
  if CI prints sign ≠ −1 or covered < 200, this seat's numbers
  are extraction-suspect and must not be cited either way.

## Verdict

**Open pending CI.** Interpretation fixed in advance:

- `HIT family=dark_threshold_*` or `area_coverage_*` → a coverage
  exact form/window is `k` or `d`; report to the owner privately,
  never commit or print the scalar or the stream.
  `HIT family=ink_weighted_control_*` → the affine mean channel,
  i.e. seat 078's territory, not a coverage signal.
- No hit + mid thresholds (64/96/128) show real spread (sd well
  above 0, saturation counts small, byte entropy ≳ 4 bits/byte)
  → foreground-conditional dark-fraction and relative-area
  coverage are dead as direct byte/nibble/rank/bit streams in
  draw/arm/sel9 orders at stride-2 assignment fidelity,
  conditional on the geometry refit reproducing seat 016
  (sign −1, covered ≈ 240–252, both printed). Combined with
  016/029/046/063/078, per-cell grey/ink statistics are then
  closed in every tested reading: mean, modal, centre, median,
  min, max, shape, residual/centroid, and now coverage fraction.
- No hit + thresholds saturate (most cells at f=0 for low T or
  f=1 for high T, entropy ≲ 2 bits/byte) → those thresholds are
  dead **by capacity** regardless of intent; only the unsaturated
  thresholds and the rank streams (already in this grid) were
  ever capable of carrying a scalar, and they will have been
  checked.
- Residual gaps, stated not hidden: territory-denominator
  coverage, arm-desc / arm-concatenation orders, full-resolution
  (stride-1) assignment, off-grid thresholds and mid-band
  fractions, non-Rec.709 luminance (glyphs are grey, so channel
  choice should not matter). None is a lead unless the census
  shows structure (e.g. a threshold whose fractions cluster on
  exact k/256 or k/15 grid points, or a large arm A/B split).

## Next step

Integrator: run CI, paste the `MODEL`/`CONTROL`/`CELLS`/`DIST`/
`CENSUS`/`AGREE`/`BITS`/`FAMILY`/`CANDIDATES`/`SUMMARY` lines
here. If clean-negative with healthy mid-threshold entropy,
retire the per-cell ink-statistic line. If saturation kills most
thresholds but one survives with structure, or the arm split is
large, that surviving statistic — not more scalar families — is
the lead: territory-denominator coverage or an arm-differential
re-encoding becomes a named follow-up seat.
