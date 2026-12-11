# Seat 016 — Image re-extraction: findings

## Hypothesis

The image itself can settle three things the community transcription
(seat 002) cannot: (1) the spiral's geometric family and parameters —
golden-angle phyllotaxis vs two explicit Archimedean arms vs a single
Archimedean spiral, including winding direction; (2) the draw-order
anchor — which physical cell is innermost (n=0, arm A in in-out A,B
order) and whether arms strictly alternate with radius; (3) whether
per-cell grey level carries the skin-tone signal the transcription
claims (darker tone → darker grey), and under which order mapping that
signal is strongest. Expectation: 256 emoji cells + 1 gold coin; raw
connected-component ("blob") count will differ from 257 because glyphs
have disconnected parts (eyes, profession symbols, hearts) and inner
glyphs may touch.

## Method (`run.py`, CI only, pure stdlib, deterministic)

- **PNG decode by hand:** chunk walk with CRC verification, `zlib`
  inflate, unfilter (None/Sub/Up/Average/Paeth). Sub and Up use
  big-int SWAR bytewise addition (Sub by stride-doubling) so the
  2048×2048 RGBA decode stays fast in pure Python; Average/Paeth use
  tight per-byte loops. Color types 0/2/3/4/6, bit depths 8/16 and
  Adam7 interlace are all handled; asserts fire only on decode
  integrity (signature, CRC, inflated length, filter type). The file
  sha256 is cross-checked against `data/puzzle.json` (printed).
- **Foreground:** sampled color/alpha census first. If >20% of sampled
  pixels are transparent, foreground = alpha ≥ 128; otherwise
  foreground = alpha ≥ 128 and max channel distance from the modal
  background color > 24. Mask, blob and pixel statistics are sampled
  at **stride 2** (every 2nd pixel both axes, stated in output) to
  bound CI runtime; centroids are accurate to ~1 px at that stride.
- **Blobs:** 8-connected components on the sampled mask with area,
  centroid, bbox, mean grey (Rec.709 luminance), mean saturation and
  a 32-bin grey histogram per blob. The coin is identified as the
  most saturated large blob (gold vs grey glyphs); fragments within
  its estimated radius are counted as coin fragments, the rest
  (area ≥ 6 sampled px) are emoji fragments. Blob count ≠ 257 is a
  printed diagnostic, never a failure (exit 0).
- **Spiral fit:** five model families × both winding signs × scale
  grid (150 configs): `phyllo_sqrt` / `phyllo_linear` (golden angle,
  r ∝ √(n+off) or n+off), `twoarm_linear` / `twoarm_sqrt` (arms
  offset π, interleaved n even/odd, turns and inner-radius/offset
  searched), `single_linear`. Stage 1 scans θ₀ in 1° steps scoring
  foreground density in ~28 px boxes at every 4th predicted center
  (integral image); stage 2 hill-climbs θ₀, scale, center and shape
  parameters on full density for the best config per family plus the
  overall top 6. Models are compared by covered cells (of 256),
  fraction of fragment area within 60 px of a predicted center, and
  area-weighted blob-centroid RMS. The winner is refit to per-cell
  centroids; arm-swap (θ₀+π) and ±golden-angle shift variants are
  scored to test whether geometry distinguishes the n=0 arm.
- **Per-cell grey in draw order:** sampled foreground pixels are
  assigned to the nearest predicted center (spatial grid; coin disc
  and >100 px outliers excluded), giving per-cell area, centroid,
  radius, angle, residual, fragment count, mean/median/p25 grey and
  mean RGB/saturation for n=0..255. Radius monotonicity in n
  (inversions, Spearman) tests the in-out ordering directly.
- **Transcription diff:** seat-002 tones (ordinal light=1 … dark=5;
  default/none excluded, pair rows by primary tone) vs per-cell grey
  under six mappings — in-out A,B; in-out B,A (pair swap); out-in
  A,B; out-in B,A; arms A-then-B; arms B-then-A — reporting Spearman
  correlation for mean/median/p25 grey. Plus per-tone-group grey
  stats, same-base-glyph pairwise concordance (same first codepoint,
  different tone: darker tone should be darker grey; 0.5 = chance),
  and quantile-classification agreement (grey rank → tone class;
  chance ≈ 0.20). Whole-glyph mean grey is a weak tone proxy
  (hair/clothes/objects dilute skin), so same-base concordance is the
  sharper test; median/p25 grey are reported alongside.
- **Outputs:** `geometry.csv` (one row per cell n=0..255: predicted
  and measured geometry, grey stats, transcription row) and
  `blobs.csv` (every blob) are written by `run.py` into this
  directory at CI runtime. They are not pre-committed: the no-local-
  execution law means the first real numbers come from the CI log,
  and the integrator should commit the generated CSVs (or paste the
  SUMMARY/MODEL/TONE lines here) after the integrating run.
- No key candidates are generated: **hits=0 by construction**;
  attempts = stage-1 θ₀ evaluations (150 configs × 360 = 54,000),
  printed in the SUMMARY line with elapsed time (budget < ~45 s).

## Counts

Exact counts are printed by `run.py` in CI (prefixes `PNG`, `PIXEL`,
`MASK`, `BLOBS`, `COIN`, `GEOMETRY`, `MODEL`, `VARIANT`, `REFIT`,
`CELLS`, `ORDER`, `TONE`, `CELL`, `SUMMARY`) and are **not yet known**
at writing time — this seat executed nothing locally, per repo law.
Expected shape, to be confirmed or refuted by that log:

- Blobs: total components > 257 (disconnected glyph parts) minus
  merges where glyphs touch; emoji fragments (area ≥ 6) of the same
  order; 1 coin blob + a few coin fragments; merged-suspect fragments
  (area > 3× median) near zero if glyphs are separated.
- Fit: one family should dominate covered cells (→256/256),
  within-60 px fraction (→~1) and centroid RMS (→ glyph-centroid
  scatter, tens of px at most). If two families tie, the spiral
  family is not settled by geometry alone and both parameter sets in
  the log are the deliverable.
- Order: radius inversions in n near 0 and Spearman(n, radius) ≈ 1
  confirm in-out draw order; the innermost cell (n=0) printed with
  its angle/radius anchors arm A, and a clearly worse arm-swap
  variant score settles which arm starts. If arm-swap scores within
  noise, geometry cannot label A vs B (the label is then pure
  convention anchored at the innermost cell) — the log says which.
- Tone: Spearman(tone, grey) negative and strongest under the true
  mapping; same-base concordance > 0.5 and quantile agreement > 0.20
  quantify how much tone signal survives in whole-glyph grey. A
  near-zero correlation under every mapping would mean whole-glyph
  grey is too diluted (skin-region segmentation needed), not that
  tones are absent — the author's "precise normalization" hint
  (seat 002/010) points at per-glyph lookup, which this seat's
  geometry enables but does not itself perform.

## Verdict

**Open pending CI.** The deliverable of this seat is the extraction
instrument plus its interpretation rules above: hand-decoded pixels →
blobs → fitted spiral (family, sign, center, θ₀, scale, shape) →
per-cell grey in draw order → tone-sequence agreement per mapping.
Whatever the log prints, three questions get a measured answer:
spiral family/direction, n=0/arm anchor (or a proof geometry cannot
label the arms), and tone-signal strength per order mapping. No
private-key material is produced or printed.

## Next step

Integrator: run CI, paste the `MODEL`/`VARIANT`/`TONE`/`SUMMARY`
lines into this file, commit the generated `geometry.csv`/`blobs.csv`.
Then: (1) if a family wins cleanly, freeze its parameters as the
canonical cell geometry for template-matching seats (per-cell crop →
glyph/tone identification against rendered emoji, the author's
hinted normalization); (2) if tone correlation is weak in whole-glyph
grey, segment skin-like regions per cell (grey-level clustering
within the cell) before re-testing; (3) feed the settled draw order
and per-cell grey ranks into k-from-image assembly (seat 013 line)
as an independent check of the transcription-based streams.
