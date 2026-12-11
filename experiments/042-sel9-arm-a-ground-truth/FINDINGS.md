# Seat 042 — Sel9 + arm-A transcription ground truth: findings

Status: **designed, CI-pending.** No local execution was performed
(CI-only law). Counts fixed by construction are stated as such;
pixel-derived counts become final only when CI prints them on the
integrating commit. A hit prints `HIT` + count only — never the
scalar, never a WIF.

This is Batch 05 ranking #2 from seat 040: transcription ground
truth for sel9 + arm A only. It is a **best-effort disagreement /
suspect census, not glyph re-identification.** Seat 024's glyph
shape re-ID pipeline was invalid (same-tier distance ratio ~0.99,
LOO NN accuracy 0.014–0.026, permutation control indistinguishable),
and tone-vs-grey is chance-level in both mean (seat 016:
concordance 0.493, quantile agreement 0.195) and histogram shape
(seat 029: pre-registered gate `no_signal`). Seat 036's analytic
per-glyph grey lookup also closed `no_signal`. Nothing in this seat
claims a corrected glyph identity beyond that evidence; pixel flags
are suspects with labelled confidence, and tone flags are explicitly
low-confidence.

## Hypothesis

Every exact-form death so far is conditional on the seat-002
transcription, which the author called ~97% on recoloring. If sel9
(11, 41, 43, 91, 137, 161, 171, 177, 217 — the s-byte positions,
all arm A) or arm-A rows contain transcription errors, they should
surface as one or more of: (a) sequence-grammar (RGI-shape)
inconsistencies inside the CSV itself; (b) duplicate / confusable
base collisions that make a row's identity fragile; (c) geometry
disagreement — the fitted spiral cell at that index is empty, weak,
merged-looking, or badly assigned; (d) tone implausibility against
the cell's full grey **distribution** (not mean alone) relative to
its tone group and to same-base mates. A clean census (no structural
flags, geometry consistent, only chance-level tone watches) would
raise confidence that sel9/arm-A exact forms died for algebraic
reasons, not transcription reasons. A short suspect list would
prioritise rows for enlarged-crop human/template checking and for
error-tolerant assembly (ranking #7).

## Method (`run.py`, CI only, pure stdlib, deterministic)

- **Anchors asserted (proven facts only):** 256 rows, indices
  1..256, arm A = 128 odd indices; signature header 39; sorted
  significant s-bytes equal sel9; sel9 all arm A; sel9 low-byte body
  length 32 and on-curve; `mul_jac(1)` equals the generator; PNG
  sha256 equals `data/puzzle.json`; PNG is 2048×2048. Any anchor
  failure invalidates the run. Geometry/tone outcomes never assert.
- **PNG decode by hand (stdlib):** chunk walk with CRC verification,
  `zlib` inflate, unfilter (None/Sub/Up/Average/Paeth; Sub/Up via
  big-int bytewise addition), colour types 0/2/3/4/6, bit depths
  1/2/4/8/16, Adam7 passes. Pixels are sampled at stride 2 into
  R/G/B/A planes; chunk and filter censuses are printed.
- **Foreground / coin:** alpha rule if >20% of sampled pixels are
  transparent, else max channel distance >24 from the modal
  background. Saturated pixels (channel spread >70; glyphs are
  grey, the coin is gold) give the coin centre/radius estimate,
  with image-centre fallback.
- **Geometry:** only the seat-016-proven family is fit —
  phyllotaxis sqrt spiral `r = scale·sqrt(n+off)`,
  `theta = theta0 + sign·n·golden_angle` — sign −1 over
  off ∈ {0.5,1,2,4} × scale factor ∈ {0.94,0.97,1.0,1.03}, sign +1
  as a reduced control (off ∈ {1,2} × factor ∈ {0.97,1.0}).
  Stage 1 scans theta0 in 1° steps scoring foreground density in
  ~32 px boxes at every 4th centre on a stride-4 integral image
  (20 configs × 360 = 7,200 theta evaluations); the top 6 configs
  are hill-climbed (theta, scale, centre) on full 256-centre
  density. Geometry is labelled trusted only if the winner has
  sign −1 and ≥200/256 centres covered (box density ≥5); if not,
  geometry flags are printed but **not scored** — a flipped sign
  voids cell mapping, per seat 024's rule.
- **Cell assignment + per-cell stats:** stride-2 foreground pixels
  (saturated and coin-disc pixels excluded) assigned to the nearest
  predicted centre (128 px buckets, >110 px = unassigned; second-
  nearest margin recorded). Per cell: area, centroid, residual vs
  predicted centre, centre box density, bbox/aspect/density,
  assignment-ambiguity fraction, and grey-distribution stats —
  mean, p10/p25/p50/p75/p90, modal grey, dark64/dark128/light192
  fractions, 32-bin entropy, full 16-bin histogram, exact-grey
  fraction, mean saturation. Sel9 rows are printed in full
  (`SEL9` lines); all 128 arm-A rows go to `arm_a_cells.csv`
  written in CI into this directory (not pre-committed).
- **RGI-shape consistency (CSV-internal):** tone-modifier count and
  values vs the `skin_tone` field; tone position (not after
  ZWJ/VS16/gender/tone); ZWJ not leading/trailing/doubled; gender
  signs only as ZWJ+sign+VS16; facing-right only as
  ZWJ+U+27A1+VS16; VS16 position; VS16 expected after
  U+2695/U+2696/U+2708/U+2764/U+2639/U+2620/U+26A0/U+1F441;
  BMP standalone base without VS16 flagged as VS16 ambiguity
  (e.g. a default writing hand), not as an error; name tone words
  vs tone field; glyph-notation tone digits vs tone field;
  codepoints unknown to the running Python `unicodedata` flagged
  as version suspects (Emoji-17 candidates), not errors.
- **Duplicate / confusable census:** exact codepoint-sequence
  duplicates; stripped-key collisions (tone, VS16, gender and
  facing removed — the equivalence view); first-codepoint groups.
  Collision membership is reported as fragility/confusability,
  **not** scored as an error: same-base rows are expected.
- **Tone plausibility via grey distribution (weak by design):**
  per tone group (default, 1–5; pair rows excluded) robust
  median/MAD of p10/p25/p50/modal/dark128/light192/entropy over
  filled cells; per-row outlier score = median |robust z| across
  those features. Same-stripped-base mates with a different single
  tone give a feature-concordance fraction (darker tone should
  lower p10/p25/p50/modal/light192 and raise dark128; 0.5 is
  chance). A tone **suspect** requires both outlier ≥2.5 and
  concordance ≤0.35 over ≥2 mates; either alone is a watch. Given
  seats 016/029/036, even suspects are low-confidence and the
  printed arm-A concordance is expected near 0.5 — if it is, tone
  flags carry no weight and only structural/geometry flags stand.
- **Suspect census with confidence:** arm-A score from
  transcription confidence (low +3, medium +2), RGI flags
  (structural +3, VS16-ambiguity/version +1), geometry (empty/low
  cell +3; low/high area vs arm-A median, residual >40 px, centre
  density <5: +2 each; residual watch, ambiguity >0.35, extreme
  bbox aspect: +1), tone suspect +2 / watch +1. Confidence labels:
  `medium_structural` (structural RGI flag), `medium` (score ≥3),
  `low_watch` (score 1), `none`. No label claims glyph identity.
  Counts printed for arm A (suspect ≥2 / watch =1 / clean) and for
  sel9 separately, plus a reason census and the top-32 suspect rows
  in full.
- **Repaired-row candidate assemblies (counted, HIT-only):** repair
  rows = sel9 ∪ top-32 arm-A suspects (score ≥2) ∪ arm-A
  low/medium-confidence rows (≤41 rows). Variants per row (≤9):
  primary tone swap to each other tone, tone removal (default
  repair), tone insertion for default rows, VS16 add/remove, gender
  swap/remove, facing-right removal, bunny-pair base swap
  (person→man/woman, row 9) and pair unjoin. Each variant is
  assembled as: sel9 inside-out low-byte body (only when the
  repaired row is in sel9 and the body stays 32 bytes), and arm-A
  low-byte stream first-32 / last-32 / window starting at the
  repaired row / window ending at the repaired row; every assembly
  contributes its big-endian and byte-reversed scalar. Unrepaired
  control assemblies are included. Unique scalars each get one
  Jacobian multiply checked as `d` (target pubkey) and as `k`
  (z-free `x mod n` vs `r`). Generated/unique/muls/r-matches/hits
  are printed; a hit prints `HIT` + count only.

## Counts (by construction; CI prints the authoritative numbers)

| Quantity | Value |
|---|---:|
| Transcription rows / arm-A rows / sel9 rows | 256 / 128 / 9 |
| Theta evaluations (stage 1) | 20 × 360 = 7,200 |
| Cells assigned | 256 (filled = area ≥20; ~240 expected, seat 016) |
| Repair rows | ≤41 (sel9 ∪ top-32 suspects ∪ low/medium arm A) |
| Repair variants | ≤9 per row, ≤369 total |
| Candidate assemblies generated | ≤6 per variant + 2 control, ≤2,216 |
| Unique scalars / muls | ≤2 per assembly, ≤4,432 |
| Attempts (SUMMARY) | theta evals + same-base feature checks + assemblies generated |

Runtime is bounded by the PNG decode, ~460k stage-1 box queries,
foreground assignment, and ≤4.4k Jacobian multiplies — inside the
~45 s seat budget; elapsed is printed. Keyword-kwarg trap grep
(the pass/from/class/global/import/return keyword patterns):
clean (verified by grep before delivery). No f-strings, no base64
in `run.py`.

Known arm-A rows to watch in the log (from the CSV, pre-CI):
row 9 (bunny-ears pair, low confidence, reconstructed sequence),
row 129 (man lifting weights, medium, default tone), row 141
(writing hand, default, BMP standalone — VS16 ambiguity), row 243
(eye, VS16 present). Sel9 rows are all high-confidence in the CSV;
any sel9 flag will come from geometry or the weak tone check, and
must be read at that confidence.

## Verdict

**Open pending CI.** Interpretation rules, fixed in advance:

- **Clean census** (no structural RGI flags on arm A, sel9 cells
  filled with small residuals, suspects only tone watches with
  concordance ≈0.5): transcription is internally and geometrically
  consistent at sel9/arm-A level. This does not prove glyph
  identities — seat 024 forbids that claim — but it removes the
  cheapest transcription-error explanation for exact-form deaths
  and pushes budget to algebra/assembly lanes.
- **Short suspect list** (structural flags, empty/merged cells, or
  high-residual cells concentrated in few rows): those rows, in
  score order, are the disagreement census deliverable. Next step
  is enlarged per-cell crops for exactly those rows (human or
  rendered-template check), not a re-run of descriptor matching.
  If a sel9 row is among them, every sel9/H-dependent conclusion
  inherits that row's uncertainty until it is settled.
- **Geometry untrusted** (sign +1 wins or coverage <200): cell
  mapping is void; only CSV-internal flags stand, and the geometry
  fit itself becomes the problem to fix before any pixel census.
- **Tone concordance clearly off chance** (say ≥0.65 or ≤0.35 over
  many checks): contradicts seats 016/029 and would need its own
  pre-registered follow-up; do not silently promote tone suspects.
- Any `HIT` / r-match line overrides all of the above; report
  seat 042 + count to the coordinator privately, never the scalar.

## Next step

Integrator: run CI, paste the `GEOMETRY` / `CELLS` / `CENSUS` /
`TONECHECK` / `SUSPECT` / `SEL9` / `CANDIDATES` / `SUMMARY` lines
here and commit the generated `arm_a_cells.csv`. Then: suspect rows
(if any) go to enlarged-crop checking and to the error-tolerant
assembly seat (ranking #7) as its low-confidence position set; a
clean census closes the transcription-error explanation for
sel9/arm-A exact forms at census confidence and should be recorded
in `ANALYSIS.md` as such — conditional, not glyph-level proof.
