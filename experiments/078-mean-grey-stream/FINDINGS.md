# Seat 078 — Per-cell mean grey byte stream

Status: **designed, CI-pending.** No local execution was performed
(CI-only law). Counts below are exact by construction; verdicts become
final only when CI prints them on the integrating commit. A hit prints
`HIT` + count only — never the scalar, never a raw stream, never its
construction label.

## Hypothesis

The grey line is dead as a *tone proxy* and as several *value*
channels, but one obvious reading was never tested: seat 016 killed
whole-glyph mean grey vs CSV skin tone (same-base concordance 0.493,
quantile agreement 0.195 ≈ chance), seat 029 killed grey-histogram
shape vs tone (pre-registered gate `no_signal`), seat 063 killed
centroid residuals (`structured_flag=False`, perm p ≥ 0.18), and seat
046 read modal/centre/median/min/max grey value streams as data
(6,993 unique, hits=0). Seat 046 never read the per-cell **mean**
itself as a byte stream. Mean is the statistic an author planting a
deliberate per-cell grey level — then rendering a glyph over it —
would most plausibly expect a solver to recover by averaging, and it
is the one central-tendency stream missing from 046's grid. If a
quantized mean stream (or a 32-byte window of it) is `k` or `d`, the
z-free r-match / d-oracle fires. Trimmed mean runs as the robust
variant and lower median as a control (median overlaps 046 exactly),
so a mean-only signal cannot be confused with "any grey statistic
would have done".

## Method (`run.py`, CI only, pure stdlib, deterministic)

- **Extraction reused, not reinvented:** seat 016/046 pipeline
  reimplemented — hand PNG decode (chunk walk + CRC, `zlib` inflate,
  SWAR unfilter, colour types 0/2/3/4/6, bit depths 8/16, Adam7;
  sha256 cross-checked against `data/puzzle.json`; all 2048
  scanlines are filter type 2 per 063/069, so decode takes the fast
  Up path and pure-Python decode stays cheap), stride-2 foreground
  mask (016 rule), coin = saturated foreground, proven `phyllo_sqrt`
  family refit only (both winding signs, sign −1 expected; 18
  configs × 360 θ₀ steps, density hill-climb, centroid refit),
  sampled foreground pixels assigned to the nearest predicted centre
  (coin disc excluded, >100 px unassigned). A sign flip or covered
  cells (area ≥ 20) below 200 prints a divergence diagnostic —
  downstream numbers are then extraction-suspect, not evidence.
- **Per-cell grey statistics** from an exact 256-bin Rec.709
  luminance histogram over assigned foreground pixels: **mean**
  (sum of integer per-pixel luminance / area), **trimmed mean**
  (floor(10% of area) pixels dropped from each tail by count;
  count-symmetric form of seat 029's band `trim_mean`), **lower
  median** (control). Empty cells (area 0) read raw 0.0/0.0/0 by
  stated convention (so inverted mean reads 255, scaled/rank read
  0 and are excluded from ranges/ranking) and are listed by
  position; low-area cells (< 20) keep measured values, also listed.
- **12 quantized byte sources:** mean floor, mean round-half-up,
  mean ceil, mean min-max-scaled to 0..255 (floor and round; range
  over nonempty cells, printed), mean rank scaled to 0..255 (ties
  broken by cell index), inverted mean (255 − round), mean
  fractional part × 256 floor, trimmed-mean floor, trimmed-mean
  round, trimmed-mean min-max-scaled round, lower median.
- **Orders:** draw asc/desc (in-out / out-in), arm A asc/desc, arm B
  asc/desc, plus sel9 s-order/asc/desc (positions = s bytes − 1,
  asserted against the signature). Arm-concatenation orders (A+B,
  B+A) are deliberately omitted to keep the unique count bounded;
  that is the stated residual gap vs 046's order grid. Every
  contiguous 32-byte window in both endianesses; every sequence
  (long and sel9) also gets exact forms: as-is, tiled to 32,
  right-padded to 32, complement, nibble-swap, xor with the 9
  significant s bytes (each BE/LE), and whole-sequence integer
  mod n (BE/LE).
- **Oracle:** every unique scalar checked once with `mul_jac` as both
  `k` (`x mod n == r`, z-free) and `d` (compressed point vs target
  pubkey). Controls asserted/printed: header 39, 9 significant s
  bytes, sel9 s-order derivation and all-arm-A, `mul_jac(1)` =
  generator, stream lengths/byte range, generated count, geometry
  coverage count + centroid residual median/p90/max, sel9 cells
  covered /9, H (community point) decompress/compress roundtrip
  on-curve.
- **Distribution census** (printed before candidates): raw mean and
  trimmed-mean min/p25/median/p75/max/mean/sd, distinct values at
  2dp, arm A vs arm B means, sel9 aggregate (n/mean/min/max — never
  the raw stream), scaled ranges; per-source distinct values,
  entropy bits/byte, mean/min/max, zero/255 counts, top-8 values;
  quantization agreement counts (floor↔round, round↔ceil,
  round↔trim, round↔median, scaled floor↔round); global
  assigned-foreground grey histogram top-10.

## Counts

Exact by construction (asserted in code): **21,624 generated**
= 12 sources × [windows (2×225 + 4×97) × 2 endianesses = 1,676
+ 9 sequences × (12 exact forms + 2 whole) = 126] = 12 × 1,802.
Unique is therefore ≤ 21,624 < 25,000 `mul_jac` calls by
construction. Unique/invalid/hits, coverage, and all census numbers
are printed by CI (prefixes `SIG`, `PNG`, `PIXEL`, `MASK`, `COIN`,
`GEOMETRY`, `MODEL`, `REFIT`, `CONTROL`, `CELLS`, `DIST`, `CENSUS`,
`AGREE`, `FAMILY`, `CANDIDATES`, `SUMMARY`) and are **not yet known**
at writing time. `SUMMARY` prints cells covered/nonempty, generated,
unique, hits. Runtime budget < 45 s: extraction is 046's proven
cost; candidate checking is one Jacobian multiply per unique scalar
(≤ 21,624; floor/round/ceil/trim streams are near-duplicates byte-
wise but their windows are mostly distinct scalars, so expect
unique close to generated, unlike 046's low-entropy collapse to
6,993).

## Verdict

**Open pending CI.** Interpretation fixed in advance:

- `HIT` printed → a mean/trimmed (or median-control) grey exact
  form/window is `k` or `d`; report to the owner privately, never
  commit or print the scalar or the stream.
- No hit + mean censuses show real entropy (distinct values in the
  dozens+, entropy ≳ 4 bits/byte) → the per-cell mean value-sequence
  channel is dead in draw/arm/sel9 orders at stride-2 assignment
  fidelity, conditional on the geometry refit reproducing seat 016
  (sign −1, covered ≈ 240–252, both printed). Combined with
  016/029/046/063, per-cell grey statistics are then closed as a
  channel in every tested reading: mean (this seat, incl. scaled /
  rank / inverted / fractional quantizations), modal, centre,
  median, min, max, shape, residual/centroid.
- No hit + mean censuses are near-constant (handful of distinct
  values, entropy ≲ 2 bits/byte) → weak evidence about intent,
  strong evidence about capacity: that stream cannot carry a
  256-bit scalar in 256 cells under any direct byte reading, so the
  channel is dead by capacity; only the scaled/rank sources (already
  in this grid) could have revived it, and they will have been
  checked.
- Residual gaps, stated not hidden: arm-concatenation orders
  (A+B / B+A), full-resolution (stride-1) assignment, non-Rec.709
  luminance (glyphs are grey, so channel choice should not matter),
  and mean over the full cell box including background pixels
  (foreground-only mean is what is tested here). None is a lead
  unless the census shows structure (e.g. exactly 32/64 distinct
  mean values, or arm A/B means far apart).

## Next step

Integrator: run CI, paste the `MODEL`/`CONTROL`/`CELLS`/`DIST`/
`CENSUS`/`AGREE`/`FAMILY`/`CANDIDATES`/`SUMMARY` lines here. If
clean-negative with healthy entropy, retire the grey-value line
entirely. If the census shows a surprisingly structured mean value
set or a large arm split, that set — not the scalar families — is
the lead: quantized-level / arm-differential re-encodings become a
named follow-up.
