# Seat 117 — Per-cell distinct-grey count + grey histogram entropy streams

Status: **designed, CI-pending.** No local execution was performed
(CI-only law). Counts below are exact by construction; verdicts become
final only when CI prints them on the integrating commit. A hit prints
`HIT family=<coarse> role=<k|d|c>` only — never the scalar, never a
raw stream, never a WIF.

## Hypothesis

Ranked seat 110 item 7 (displaced seat-100 proposal). The grey line
is dead as a *value* channel: seat 046 read modal/centre/median/
min/max grey values (6,993 unique, hits=0), seat 078 read per-cell
**mean** grey as bytes (21,624 generated / 10,444 unique, cells
252/256, hits=0), seat 085 killed colour, seat 098 killed
ink-coverage / dark-fraction streams (18,054 / 12,017, cells
252/256, hits=0), and seats 016/029/063 killed mean-vs-tone,
histogram-shape-vs-tone and centroid residuals. None of those reads
the **shape width** of a cell's grey histogram:

- **distinct-grey count D** — how many of the 256 luminance levels
  the cell's assigned foreground pixels actually use;
- **histogram entropy H** — Shannon entropy in bits of that
  histogram, i.e. how evenly pixels spread over the levels used.

Two cells with identical mean, median and dark fraction can differ
widely in D and H, so neither is a re-encoding of a dead stream.
Both are also **transcription-immune** (no emoji row is read), which
matters while rows 9/52/244 stay suspect. If the author planted a
deliberate per-cell grey richness — a chosen number of grey levels,
or a chosen spread — a solver recovers it by counting/measuring the
histogram ("carefully measuring", signed text) even when every
central-tendency statistic is unremarkable. If a quantized D/H
stream (or a 32-byte window of it) is `k`, `d` or `c`, the z-free
oracles fire.

Two series are labelled controls, not new channels: **density**
`D/area` and **normalized entropy** `H/log2(D)`. D and H are
mechanically capped by sampled area (`D <= area`,
`H <= log2(area)`), so both raw series partly re-read glyph ink
area — the quantity seat 098 already killed in relative form. The
controls strip that first-order area dependence; the census prints
the correlations so the size of the confound is measured, not
assumed. A hit only in a normalized control is a shape signal; a
hit in raw D/H with near-perfect area correlation would need the
area reading ruled out first.

## Method (`run.py`, CI only, pure stdlib, deterministic)

- **Extraction reused, not reinvented:** seat 078/098 pipeline copied
  — hand PNG decode (chunk walk + CRC, `zlib` inflate, SWAR
  unfilter, colour types 0/2/3/4/6, bit depths 8/16, Adam7; sha256
  cross-checked against `data/puzzle.json`; all 2048 scanlines are
  filter type 2 per 063/069, so decode takes the fast Up path),
  stride-2 foreground mask (016 rule), coin = saturated foreground,
  proven `phyllo_sqrt` family refit only (both winding signs, sign
  −1 expected; 18 configs × 360 θ₀ steps, density hill-climb,
  centroid refit), sampled foreground pixels assigned to the
  nearest predicted centre (coin disc excluded, >100 px
  unassigned). A sign flip or covered cells (area ≥ 20) below 200
  prints a divergence diagnostic — downstream numbers are then
  extraction-suspect, not evidence.
- **252/256 handling, stated:** covered cells (area ≥ 20 sampled px)
  are expected at **252/256**, as printed by seats 078 and 098; any
  other covered count prints a diagnostic. **All 256 positions are
  retained in every stream** — uncovered cells are never dropped or
  reindexed, so draw/arm positions and 32-byte windows keep their
  geometry. Empty cells (area 0) read D=0, H=0.0, density=0.0,
  normalized entropy=0.0 by stated convention (raw/scaled/rank/
  min-max read byte 0, inverted scales read 255) and are excluded
  from ranking and min-max ranges. Low-area cells (nonempty,
  area < 20) keep their measured D/H and are listed by position,
  with the mechanical cap (`D <= area`, `H <= log2(area)`) stated
  wherever they are used. No imputation. Census repeats every
  distribution over covered cells only, so the ≤4 uncovered cells
  cannot silently drive a capacity claim.
- **Raw series** from the exact 256-bin Rec.709 luminance histogram
  over assigned foreground pixels: D (nonzero bins), H in bits
  (precomputed efficiently via a count cache,
  `H = log2(area) − sum(c·log2(c))/area` over nonzero bins — one
  log per distinct bin count, not per bin per cell), density
  `D/area`, normalized entropy `H/log2(D)` (0 when D ≤ 1).
  Construction bounds asserted per cell: `1 <= D <= min(256, area)`,
  `0 <= H <= min(8, log2(area))`, `0 <= H/log2(D) <= 1`. Synthetic
  anchors asserted: one bin → D=1, H=0; uniform four bins → D=4,
  H=2; empty → D=0, H=0.
- **12 pre-registered byte scales:** `distinct_raw` (D clamped to
  255), `distinct_scaled` (round-half-up `D·255/256`),
  `distinct_rank` (rank over nonempty cells scaled 0..255, ties by
  cell index, empty → 0), `distinct_minmax` (min-max over nonempty
  cells, round-half-up, empty → 0), `distinct_inv` (255 − clamped
  D); `entropy_x32_round` / `entropy_x32_floor` (H × 32, clamped —
  the natural scale mapping 8 bits onto a byte), `entropy_rank`,
  `entropy_minmax`, `entropy_inv` (255 − x32 round);
  `density_rank`, `norm_entropy_rank`. Scales are fixed here,
  before CI; no scale is chosen from the census.
- **Orders:** draw asc/desc (in-out / out-in), arm A asc, arm B
  asc, plus sel9 s-order/asc/desc (positions = s bytes − 1,
  asserted against the signature). Arm-desc and arm-concatenation
  (A+B / B+A) orders are deliberately omitted to keep the unique
  count bounded, as in seat 098; that is the stated residual gap
  (draw-desc is the reversed interleaving, not a contiguous
  arm-desc stream). Every contiguous 32-byte window in both
  endianesses; every sequence also gets exact forms: as-is, tiled
  to 32, right-padded to 32, complement, nibble-swap, xor with the
  9 significant s bytes (each BE/LE), and whole-sequence integer
  mod n (BE/LE).
- **Oracle, k/d/c:** every unique scalar checked with exactly two
  Jacobian multiplications — against G for `k` (`x(kG) mod n == r`,
  z-free) and `d` (compressed `dG` == target pubkey), against
  R = (r, even y) for `c` (`c·R == Q`, Q = target point; anchors
  asserted: R x == r, R even y, Q roundtrip, `mul_jac(1, R) == R`,
  `mul_jac(1) == G`). A hit prints `HIT family=<coarse> role=<k|d|c>`
  where the family is the first-seen coarse family
  (`distinct_*`, `entropy_*`, `normalized_*` × window/exact/sel9) —
  nothing else. Controls asserted/printed: header 39, 9 significant
  s bytes, sel9 s-order derivation and all-arm-A, stream
  lengths/byte range, D/H bounds above, generated count, geometry
  coverage count + centroid residual median/p90/max, sel9 cells
  covered /9, H (community point) on-curve roundtrip. Every assert
  is construction-exact or a proven anchor; no census value is
  asserted.
- **Census first** (printed before any candidate is generated):
  per-series min/p25/median/p75/max/mean/sd, distinct values at
  3dp, arm A vs arm B means, sel9 aggregate (n/mean/min/max —
  never the raw stream), each over nonempty cells and again over
  covered cells only, for area/D/H/density/normalized-entropy;
  min-max ranges; **Pearson correlations** D–area, H–area, D–H,
  density–area, normalized-entropy–area (nonempty and covered);
  **saturation counts** (D=0, D≥255, D=area, H=0, H≥7.5, H<1,
  normalized entropy=0 — the capacity measure for a shape
  statistic); per-byte-stream distinct values, entropy bits/byte,
  mean/min/max, zero/255 counts, top-8 values; byte agreement
  between neighbouring scales; global assigned-foreground grey
  histogram top-10.

## Counts

Exact by construction (asserted in code): **16,632 generated**

| Family group | Construction | Generated |
|---|---|---|
| distinct (5 scales) | 5 × [windows (225+225+97+97) × 2 endianesses = 1,288 + 7 sequences × (12 exact + 2 whole) = 98] = 5 × 1,386 | 6,930 |
| entropy (5 scales) | 5 × 1,386 | 6,930 |
| normalized controls (2 scales) | 2 × 1,386 | 2,772 |
| **Total** | | **16,632** |

Unique is therefore ≤ 16,632 by construction — under the ~20k cap —
and oracle multiplications are exactly 2 × unique (asserted),
≤ 33,264. That is the same extraction and a smaller generated count
than seat 078 (21,624), with the c role adding the second
multiplication per unique scalar; the < ~60 s CI budget is
inherited from 078/098 on that basis, not re-guessed.
Unique/invalid/hits, coverage, correlations, saturation and all
census numbers are printed by CI (prefixes `SIG`, `PNG`, `PIXEL`,
`MASK`, `COIN`, `GEOMETRY`, `MODEL`, `REFIT`, `CONTROL`, `CELLS`,
`DIST`, `CORR`, `SATURATION`, `CENSUS`, `AGREE`, `FAMILY`,
`CANDIDATES`, `SUMMARY`) and are **not yet known** at writing time.
`SUMMARY` prints cells covered/nonempty, generated, unique, hits;
exit is 0 on a clean negative.

## Traps and honest limits

- **Area confound is the main trap.** D and H grow with sampled
  area mechanically (caps above), and area itself mixes glyph
  identity, spiral radius (outer cells have more room) and
  assignment spill. If `CORR distinct_vs_area` / `entropy_vs_area`
  come back near 1, raw D/H are mostly seat 098's area quantity in
  disguise and a negative there adds little; the normalized
  controls and the covered-only repeats are the honest read. The
  correlations are printed precisely so no future seat over-claims
  either way.
- **Stride-2 sampling:** D is the distinct count of *sampled*
  pixels (every 2nd pixel both axes, as 016/078/098), a lower bound
  on the full-resolution distinct count; H is the plug-in entropy
  of the sampled histogram, biased downward at small area (no
  Miller–Madow or other correction — pre-registered raw plug-in,
  stated so a correction is a different seat, not a silent fix).
  Low-area cells (< 20 sampled px, listed) have D ≤ area < 20 and
  H < 4.33 by construction.
- **Assignment spill inflates shape:** pixels from a neighbouring
  glyph assigned to this cell add grey levels, raising D and H;
  coin-disc and >100 px pixels are excluded. D/H are conditional
  on assigned foreground — background/territory pixels never enter
  the histogram, so a territory-denominator shape statistic is not
  measured here.
- **Rendering determines D:** antialiasing and the grey palette of
  the source render set how many luminance levels a glyph can use
  at all; Rec.709 integer luminance can also merge distinct RGB
  greys into one bin (glyphs are grey, so this should be minor —
  stated, not measured). A D channel planted at RGB level rather
  than luminance level is only approximated.
- **Scale choice is pre-registered, not exhaustive:** x32 is the
  natural entropy-to-byte scale and raw D is already byte-sized,
  but a channel planted at, say, H×16, D modulo something, or a
  nibble/bit packing of D/H is not in this grid. Rank/min-max
  scales are data-dependent (the author could not plant them
  without knowing the whole image's D/H range) — they run as
  capacity-complete readings, and a hit there would need that
  caveat attached. `distinct_scaled` differs from `distinct_raw`
  by at most 1 and only above D=128; it is kept as the exact
  256-level normalization, with agreement printed.
- **Empty/low cells are a hole of known size:** ≤4 uncovered cells
  at the expected 252/256; a planted value there reads as the
  convention byte (0, or 255 inverted), not the planted value.
  Positions are printed so the hole is located, not hidden.
- Assignment fidelity is inherited from the 016 geometry refit; if
  CI prints sign ≠ −1 or covered < 200, this seat's numbers are
  extraction-suspect and must not be cited either way. Covered
  ≠ 252 alone prints a diagnostic but does not invalidate —
  positions are retained regardless.

## Verdict

**Open pending CI.** Interpretation fixed in advance:

- `HIT family=distinct_*` or `entropy_*` → a distinct/entropy exact
  form/window is `k`, `d` or `c` (role printed); report to the
  owner privately, never commit or print the scalar or the stream.
  Check the area correlations before calling it a shape signal
  rather than an area signal. `HIT family=normalized_*` → the
  area-stripped shape statistic itself carries the scalar.
- No hit + D/H show real spread (sd well above 0, saturation counts
  small, byte entropy ≳ 4 bits/byte on rank/min-max scales) →
  per-cell distinct-grey and grey-entropy are dead as direct byte
  streams in draw/arm/sel9 orders at stride-2 assignment fidelity,
  checked in all three roles, conditional on the geometry refit
  reproducing seat 016 (sign −1, covered 252/256, both printed).
  Combined with 016/029/046/063/078/085/098, per-cell grey/ink
  statistics are then closed in every tested reading: mean, modal,
  centre, median, min, max, shape-vs-tone, residual/centroid,
  coverage fraction, and now histogram width/entropy.
- No hit + D/H saturate or collapse onto area (correlations ≳ 0.95,
  normalized controls near-flat, byte entropy ≲ 2 bits/byte) →
  D/H are dead **by capacity/confound** regardless of intent: the
  histogram width of these glyphs carries no per-cell information
  beyond ink area, and only the normalized controls were ever
  capable of carrying a scalar — they will have been checked.
- Residual gaps, stated not hidden: arm-desc / arm-concatenation
  orders, full-resolution (stride-1) assignment, bias-corrected
  entropy, off-grid scales (H×16, nibble/bit packings), RGB-level
  distinct count, territory-denominator histograms. None is a lead
  unless the census shows structure (e.g. D clustering on exact
  grid values, a large arm A/B split in normalized entropy, or
  sel9 cells sitting at a distribution extreme).

## Next step

Integrator: run CI, paste the `MODEL`/`CONTROL`/`CELLS`/`DIST`/
`CORR`/`SATURATION`/`CENSUS`/`AGREE`/`FAMILY`/`CANDIDATES`/
`SUMMARY` lines here. If clean-negative with healthy spread,
retire the per-cell grey-statistic line. If the area correlation
is near-perfect but a normalized control shows structure, that
control — not more scalar families — is the lead.
