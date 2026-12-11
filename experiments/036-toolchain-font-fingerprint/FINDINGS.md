# Seat 036 — Author toolchain / font fingerprint: findings

Status: **designed, CI-pending.** No local execution was performed
(repo law: CI only). Every number below is either a proven repo fact,
a count fixed by construction, or printed by `run.py` on the
integrating commit. **All font and encoder attributions are
hypotheses** until CI prints the fingerprint and model scores; no
font was downloaded and no rendered-glyph data is used anywhere.

## Hypothesis

Two linked claims about how the author built the image (seat 010
§2.2 step 5, Batch 04 seat 6 in seat 030's ranking):

1. **Container/pixel fingerprint.** The PNG's chunk inventory, IDAT
   chunking, zlib header, per-row filter choices, ancillary chunks
   and pixel traces (exact-grey fraction, alpha values, saturation)
   constrain the encoder/toolchain the author used. A text chunk
   naming software would be direct evidence; everything else only
   ranks encoder hypotheses.
2. **Per-glyph grey lookup.** Seats 016/029 killed whole-glyph mean
   grey and histogram shape as tone proxies, and seat 024's shape
   descriptors did not identify glyphs. None of those tested the
   author's hinted procedure (seat 010): *identify the glyph, then
   look up which tone's known rendered grey matches* — "precise
   normalization" instead of grey→tone by formula. If the author
   rendered colour emoji with one font and greyscaled them, then
   per-cell grey should be predictable from (glyph class, tone)
   under that font's palette + the greyscale conversion used, once
   skin-area fraction per glyph class is accounted for (a hand is
   mostly skin; a profession ZWJ glyph is mostly clothes/objects).
   That dilution is exactly what seat 016's raw mean-grey test did
   not model.

## Method (`run.py`, CI only, pure stdlib, deterministic)

- **PNG fingerprint (own parser):** chunk order/counts/offsets,
  CRC status per chunk, trailing bytes after IEND, IHDR fields,
  IDAT count/total/min/max/first/last/size histogram, ancillary
  payload decoding (`gAMA`, `pHYs`, `sRGB`, `tIME`, `tEXt`/`zTXt`/
  `iTXt` keyword + preview, `iCCP` name, `PLTE`, `sBIT`, `cHRM`),
  zlib header (window bits, FLEVEL, FDICT, header check),
  compression ratio, and per-row filter-type counts + transitions
  (non-interlaced case). Asset sha256 is asserted against
  `data/puzzle.json` (proven record). Encoder hypotheses
  (Pillow/PIL, libpng-based tool, browser canvas, Rust `image`/Go
  `image/png`, sharp/libvips) are scored by a transparent heuristic
  table in code — bare vs ancillary chunk sets, IDAT chunking,
  adaptive vs single filter — and printed as a **hypothesis ranking
  only**, with direct evidence flagged separately.
- **Pixel traces:** stride-2 foreground (seat 016 mask): exact
  R=G=B fraction, near-grey fraction, mean saturation, distinct
  alpha values, distinct exact-grey levels and their top levels.
  Interpretation rule fixed in advance: glyph pixels exactly grey
  while the coin is saturated ⇒ greyscale conversion of the glyph
  layer before compositing (hypothesis); glyph pixels merely
  near-grey ⇒ conversion after compositing or colour-management
  residue. CI numbers decide which.
- **Geometry/cells reused, not reinvented:** seat 029 is imported
  for the phyllo_sqrt fit (both signs; seat 016 proved sign −1,
  240/256 covered — a flipped sign in CI voids cell mapping and the
  run exits 0 with a diagnostic) and per-cell 256-bin grey
  histograms. Per-cell observed stats: mean, p25, p50, dark128
  fraction, area.
- **Glyph classes from transcription:** deterministic keyword/
  codepoint rules over seat-002 names and codepoints → `pair`
  (≥2 tone modifiers / people / holding hands), `profession`
  (judge/health/technologist/…), `hand`, `body_part`, `face`,
  `person`, `nonperson`. Skin-area fraction priors per class
  (hand 0.80, body 0.70, face 0.55, person/pair 0.30, profession
  0.22, nonperson 0.05; hair component ×0.88, ≥2 ZWJ ×0.92) and
  non-skin mean-grey priors per class are **hypothesis parameters**,
  fixed in code before any CI number exists.
- **Analytic lookup models (24):** 6 candidate-font hypotheses ×
  4 greyscale conversions. Fonts are parameterisations, not data:
  Noto (bitmap-strike, gradient shading), Apple (bitmap-strike,
  lighter), Segoe (COLR flat), Twemoji (SVG flat, bold outline),
  JoyPixels (glossy, light), OpenMoji (outline-heavy) — each an
  (palette offset, outline fraction, shading spread, skin-area
  scale) tuple. Conversions: Rec.709, PIL-style Rec.601 luma,
  channel average, desaturate (max+min)/2. Skin greys are derived
  analytically from an assumed Fitzpatrick-style palette RGB per
  tone (default = yellow), labelled hypothesis. A 3-component
  mixture (dark outline / other / skin) predicts each cell's mean
  grey, p25 grey and dark128 fraction. No external downloads, no
  rendered templates.
- **Tests:** Spearman ρ(pred, obs) for mean/p25/dark128 on
  skin-bearing filled cells (toned + default; `none` excluded),
  per-class tone-vs-grey ρ, and controls: cross-fit (even/odd
  index) class-only and tone-only group-mean predictors,
  reversed-tone version of the best model, seeded (36)
  class-shuffle null for the best model (200 reps), and a seeded
  tone-permutation null **within glyph class** (200 reps) that
  redoes best-of-24 model selection inside every permutation, so
  the p-value is honest about selection over 24 models.
- **Pre-registered gate:** signal only if best-model ρ(mean) ≥ 0.30
  **and** beats class-only control by ≥ 0.08 **and** beats its
  reversed-tone self by ≥ 0.05 **and** permutation p < 0.01.
- **Only if the gate passes:** affine-calibrate obs ~ a + b·pred,
  invert per toned cell (tone 1–5 minimising calibrated distance),
  print agreement + top-16 corrections by margin, and oracle-check
  tone-corrected streams (corr_all / top-8/16/32 × 4 orders,
  toned-compact ± reversed, sel-9 inside-out body with corrected
  modifiers) as `k` via z-free r-match and as `d` via target
  pubkey, one Jacobian multiply per unique scalar. A hit prints
  `HIT` + count only, never the scalar or its label. If the gate
  fails, **zero candidates are generated** — a clean negative, not
  an exploratory grind (that was seat 029's lane).
- **Output:** `toolchain_cells.csv` (per cell: class, tone, observed
  stats, best-model prediction, model tone if gate passes) written
  in CI, not pre-committed.

## Counts (by construction; CI prints authoritative numbers)

| Quantity | Value |
|---|---:|
| Theta evaluations (seat-029 fit: 18 configs × 360) | 6,480 |
| Lookup models (6 font hypotheses × 4 conversions) | 24 |
| Tone-permutation reps (best-of-24 redone each) | 200 (= 4,800 model evals) |
| Class-shuffle reps | 200 |
| Candidates if gate fails | 0 |
| Candidates if gate passes | ≤ 392 generated (240 tone-stream + ≤120 compact + 32 sel-9); muls ≤ unique ≤ generated |
| Attempts (SUMMARY) | theta + perm reps + candidates generated |

Runtime bound: seat-029 geometry/decode base plus ~5,000 model
evaluations over ≤256 cells and ≤392 Jacobian multiplies if the
gate passes — inside the ~45 s seat budget; elapsed is printed.
Asserts cover only proven facts (asset sha vs `puzzle.json`, s-bytes
odd/distinct, `mul_jac(1) == G`, PNG signature/chunk integrity,
256 transcription rows). Keyword-kwarg trap grep
(`pass=`/`from=`/`class=`/`global=`/`import=`/`return=`, word-boundary):
clean. No f-strings, no base64 in `run.py`.

## Verdict

**Open pending CI.** Interpretation is pre-registered:

- **Gate passes:** grey rank *is* predictable per glyph class/tone
  under an analytic lookup model — the first positive tone signal
  after seats 016/029 negatives, and evidence (not proof) for the
  winning font/conversion hypothesis family. The correction list
  and candidate results in the same run are then the deliverable;
  next step is a transcription v2 from model tones and re-running
  tone-dependent seats (013/018/021 lines) on it, plus narrowing
  the font hypothesis with real rendered templates if a font can
  be obtained legally in a later seat.
- **Best ρ positive but gate fails on delta/p:** class identity
  explains grey, tone adds nothing beyond it under any of the 24
  analytic palettes — either the palette/skin-fraction priors are
  wrong in a way rank statistics cannot forgive, the transcription
  tones are largely wrong (not ~3%), or the author's normalization
  is not grey-lookup at all. Do not tune priors post hoc to rescue
  it; that would need a new pre-registered seat.
- **Everything chance-level (best ρ within permutation null):**
  analytic per-glyph lookup joins mean-grey and histogram-shape as
  dead. Combined with seat 024, tone recovery from pixels then
  requires actual rendered-template matching against the true
  font — which makes the encoder/font fingerprint half of this
  seat the critical path, or tone is simply not the channel.
- **Encoder fingerprint:** whatever CI prints, only a software
  text chunk is identification. A bare IHDR/IDAT/IEND container
  with adaptive filters ranks Pillow/canvas/simple-encoder
  hypotheses above libpng-tool hypotheses; ancillary colour chunks
  reverse that. Either way it constrains, and does not prove, the
  author's toolchain — and says nothing by itself about the font.
- Any `HIT` / `K_X_MATCHES_R` line overrides all of the above;
  report seat 036 + count to the coordinator privately.

## Next step

Integrator: run CI, paste `PNGF`/`ENCODER`/`PIXTRACE`/`CLASS`/
`MODEL` (top rows)/`CONTROL`/`PERM`/`GATE`/`SUMMARY` lines here and
commit the generated `toolchain_cells.csv`. Then by verdict: gate
pass → transcription v2 + tone-seat re-runs; gate fail → close the
analytic-lookup line, spend the next seat on (a) rendered-template
matching if the fingerprint identifies a plausible font source, or
(b) the tone-robust channels seat 030 ranked (mirror/walk/lengths),
and record the encoder fingerprint in `ANALYSIS.md` as the
toolchain constraint for any future image seat.
