# Seat 029 — Tone histograms: findings

## Hypothesis

Seat 016 killed whole-glyph **mean** grey as a skin-tone proxy
(same-base concordance 0.493, quantile agreement 0.195 ≈ chance).
That does not kill the pixels: skin is a sub-population inside each
glyph, diluted in the mean by hair, clothes, outlines and objects.
Darker skin should instead move the per-cell grey histogram's
**shape**: more dark-pixel mass, a dark shoulder/mode at a lower grey
level, band mass near the canonical skin grey levels shifting from
light bands to dark bands, lower low-percentiles, changed spread /
skew / bimodality (skin mode vs clothing/background modes), and a
lower Otsu dark-class mean — even when the overall mean barely moves.
If shape carries tone, the CSV tones (seat 002, medium-deficit and
all) can be audited cell by cell and suspect tones corrected; if
shape is also chance-level, grey pixels at cell level do not encode
tone recoverably and the author's "precise normalization" must be
glyph identity/template based, not grey based.

## Method (`run.py`, CI only, pure stdlib, deterministic)

- **Geometry reused, not reinvented:** seat 016's `run.py` is imported
  as a module for PNG decode (hand unfilter), stride-2 foreground
  mask, blob segmentation, density scoring, hill-climb and blob
  assignment. Only the proven family is refit — `phyllo_sqrt`, both
  winding signs as control (seat 016: sign −1, 240/256 covered,
  spearman(n, radius) 0.9978) — scale ∈ {0.95, 0.985, 1.02},
  offset p1 ∈ {0.5, 1, 2}, θ₀ scanned in 1° steps
  (18 configs × 360 = 6,480 theta evaluations), hill-climbed on
  density, then refit to per-cell blob centroids exactly as seat 016.
- **Per-cell histograms:** stride-2 foreground pixels (coin disc
  excluded) assigned to the nearest fitted center within 100 px
  (128 px bucket grid, exact for that radius), giving a 256-bin
  Rec.709 grey histogram per cell n=0..255 (transcription index n+1,
  in-out A,B).
- **46 features per cell:** percentiles p05–p95, IQR, p90−p10, mean,
  sd, skew, excess kurtosis, 32-bin entropy, dark fractions
  (<32/64/96/128), light fractions (>192/224), mid fraction,
  trimmed and half means, tail asymmetry, Sarle bimodality
  coefficient, Otsu threshold / η / dark fraction / dark and light
  class means, smoothed 16-bin dark peak, light peak, peak
  separation and valley ratio, and band mass within ±14 and ±7 grey
  levels of the approximate canonical skin greys 224/203/172/124/78
  (light→dark; labelled approximate, the test is empirical), plus a
  band-mass-weighted tone score and band argmax.
- **Association tests vs CSV tone** (primary tone 1–5; default/none
  excluded from tone tests, kept as control groups): Spearman ρ,
  η² by tone group, same-base-glyph pairwise concordance (darker
  tone should have the higher feature value; direction pre-registered
  per feature in code, 0.5 = chance), same-base **demeaned** pooled
  correlation (removes glyph-identity confound), and partial
  Spearman controlling cell radius and area (inner cells are crowded,
  glyph area varies). Band mass is also scored by AUC against the
  exact-tone indicator, and band argmax as a direct tone predictor.
- **Classification, honestly cross-fit:** nearest-centroid in
  standardized feature space, even-index train / odd-index test and
  swapped, for fixed subsets (level, percentiles, fractions,
  shape-only, bands, Otsu, all 46) and for top-10 features selected
  **inside each training half only**. Permutation nulls (seed 29):
  2,000 tone shuffles for best-feature |ρ| (flagged optimistic:
  best-of-46 selection) and 300 shuffles for the top-10 cross-fit
  accuracy with selection redone per shuffle.
- **Pre-registered gate:** shape is declared to carry tone only if
  top-10 cross-fit accuracy ≥ 0.32 **and** balanced accuracy ≥ 0.30
  **and** permutation p < 0.01. (Chance accuracy ≈ largest tone
  share, ~0.23; balanced chance = 0.20.)
- **Suspects and corrections:** a full-data top-10 centroid model
  ranks every toned cell whose predicted tone differs from the CSV by
  margin (distance to CSV-tone centroid minus distance to predicted
  centroid); top 32 printed with index/arm/base/CSV tone/predicted
  tone. Predicted tone distribution vs CSV distribution tests the
  seat-002 medium deficit (23 medium vs 35–41 other tones): a real
  signal should predict more mediums, sourced from default-adjacent
  misreads. Suspect ranking is exploratory if the gate fails.
- **Candidate assembly (counted, HIT-only printing):** tone streams
  for variants {original, all-predicted, top-4/8/16/32 corrections}
  × orders {in-out, reversed, arm A-then-B, arm B-then-A} plus
  toned-only compact streams, encoded as 3-bit packed windows,
  raw-byte windows and base-6 integers (both directions); sel-9
  inside-out low-byte bodies (s-byte positions, ascending) with
  corrected primary tone modifiers, identity/per-emoji-reversed and
  stream-reversed, big/little-endian; and full codepoint low-byte
  stream windows covering top-16 corrected cells. Every unique scalar
  gets one Jacobian multiply serving both checks: d-oracle
  (compress(d·G) vs target pubkey) and z-free k check
  (x(k·G) mod n == r, then k→d via the unproven-layout z, labelled).
  Estimated ~1,000 generated candidates; exact counts printed.
- **Output:** `tone_histograms.csv` (per cell: index, arm, base, CSV
  tone, predicted tone, margin, area, radius, all 46 features) is
  written at CI runtime, not pre-committed.

## Counts

Not yet known at writing time — this seat executed nothing locally,
per repo law. The CI log prints `GEOM` / `CELLS` / `DATA` /
`FEATURE` (all 46, sorted by |ρ|) / `BAND` / `GROUP` / `CLASSIFY` /
`PERM` / `GATE` / `MODEL` / `SUSPECT` (top 32) / `SEL9` /
`CANDIDATES` / `SUMMARY` lines with exact counts: theta evaluations
6,480 by construction, permutation trials 2,300, candidate
generated/unique/muls, k-matches, hits, and elapsed time
(budget < ~45 s; stride-2 sampling and ~1k Jacobian multiplies bound
it). Attempts in `SUMMARY` = theta evaluations + permutation trials
+ candidates generated.

## Verdict

**Open pending CI.** Interpretation is pre-registered:

- **Gate passes:** histogram shape carries tone where the mean did
  not. The suspect list is then a correction list, ordered by
  margin; corrected-stream candidates above are the first oracle
  test, and the predicted-vs-CSV tone distribution says whether the
  medium deficit was grayscale misreading.
- **Gate fails but a single feature family stands out** (e.g. band
  AUCs or same-base demeaned r clearly off chance while overall
  classification is weak): tone signal exists but is glyph-confounded;
  corrections are not trustworthy cell-by-cell, and the next step is
  same-base-only or template-normalized features.
- **Everything chance-level** (best |ρ| within permutation null,
  concordances ≈ 0.5, cross-fit ≈ 0.23): per-cell grey histogram
  shape does not encode CSV tone either — combined with seat 016,
  either the CSV tones are largely wrong (not just ~3%) or tone is
  not recoverable from cell-level grey at all. That would push the
  programme to glyph re-identification / the author's normalization
  hint and away from grey statistics.
- Any `HIT` or `K_X_MATCHES_R` line overrides all of the above;
  the scalar itself is never printed.

## Next step

Integrator: run CI, paste `FEATURE` top lines, `CLASSIFY`, `PERM`,
`GATE`, `MODEL`, `SUSPECT` and `SUMMARY` into this file, commit the
generated `tone_histograms.csv`. Then, by verdict: gate pass →
apply top corrections to a transcription v2 and re-run the
tone-dependent seats (013/018 streams, sel-9) on it; partial signal
→ same-base-restricted correction for glyph families with ≥3 tone
variants; clean negative → close the grey-statistics line (mean and
shape both dead) and spend the seat on template glyph re-ID.
