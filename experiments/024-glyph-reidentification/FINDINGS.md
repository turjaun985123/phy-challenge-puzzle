# Seat 024 — Glyph re-identification: findings

## Hypothesis

If the seat-002 transcription's glyph identities match the pixels,
cells whose identities agree after stripping skin tone / gender sign /
facing-right / VS16 (tier T1), and after additionally unifying the
man/woman/person bases (tier T2), must look alike: their shape
distance must sit far below the all-pairs baseline and below a
label-permutation control, and a cell's nearest shape neighbour
should usually be a tier-mate. Cells violating that (mate far away,
or a near-duplicate shape carrying a different T2 identity) are
transcription-error candidates. The suspect rows — 129/141/243
(seat-017 VS16/default-tone flags), low-confidence 9/52/244
(bunny-ears pairs), medium 30/196/232 — should be settleable where
shape mates exist (129 vs rows 10/63, 30 vs 78, bunny trio vs each
other) and shape-family-checked where they are singletons
(141 writing hand, 243 eye, 196 ballet dancer, 232 distorted face).

## Method (`run.py`, CI only, pure stdlib, deterministic)

- **PNG decode by hand** (seat-016 approach, rewritten): chunk walk
  with CRC check, `zlib` inflate, unfilter (SWAR bytewise addition
  for Sub/Up, per-byte Average/Paeth), colour types 0/2/3/4/6,
  bit depths 8/16, Adam7. Foreground at stride 2: alpha rule if
  >20% transparent, else max channel distance >24 from the modal
  background.
- **Coin/centre:** saturated pixels (channel spread >70; glyphs are
  greyscale, the coin is gold) give the coin centroid and radius
  estimate, with image-centre fallback if saturation does not
  isolate a plausible coin. Pixels inside the coin disc are excluded
  from cells.
- **Geometry:** seat 016 proved phyllotaxis sqrt-spiral, sign −1,
  240/256 cells covered, so only that family is refit (sign +1 kept
  as a control; if the log ever chooses +1, every downstream flag is
  void and geometry, not transcription, is the problem). Stage 1:
  24 configs (sign × scale {0.92,0.96,1.0} × offset p1
  {0.5,1,2,4}) × 360 θ₀ steps on every 4th centre, box-density
  scoring on a stride-4 integral image. Stage 2: coordinate-descent
  hill-climb (θ₀, scale, centre, p1) on full density for the best
  config per sign, then a centroid refit minimising area-weighted
  RMS to per-cell ink centroids (fixed assignment, as seat 016).
- **Cells:** foreground pixels Voronoi-assigned to the nearest of
  the 256 predicted centres (exact 3×3-block search with full-scan
  fallback; >110 px from every centre = unassigned). Cells with
  <20 sampled pixels are reported empty and excluded from pairing —
  seat 016's 240/256 coverage predicts ~16 such cells, presumably
  innermost/coin-overlapped; their indices are printed.
- **Descriptors per filled cell:** ink area, bbox w/h/aspect,
  density, centroid-in-bbox, normalised second moments, radial
  (6-ring) and angular (8-sector) ink profiles, row/column
  projections (8+8), 8-connected fragment count and largest-fragment
  share, grey mean/median/p25 and dark/light fractions, and 12×12
  bbox-normalised ink + dark-ink bitmaps.
- **Distance (pre-registered):**
  D = 0.55·ink-bitmap Hamming + 0.15·dark-bitmap Hamming
  + 0.30·min(shape-scalar distance/1.5, 1), where shape scalars
  (42 dims) are median/IQR-standardised. Grey level is excluded
  from D so skin tone cannot drive shape identity; component
  medians per tier are printed so the verdict does not hinge on
  the weights.
- **Tests:** all-pairs D distribution; same-tier (T1/T2/first-
  codepoint) D medians and ratio to all-pairs median; 20-rep
  fixed-seed label-permutation control for T2; leave-one-out
  nearest-neighbour tier accuracy; contradiction flags
  (same-T2 mate rank >30 or mate D > all-pairs median);
  close-but-different-T2 pairs (D < half the same-T2 median —
  possible duplicate/mislabelled glyphs); same-T2 tone-vs-grey
  concordance (secondary, seat-016 line); per-suspect descriptor
  percentiles, mate ranks/distances, top-5 neighbours with names,
  and keyword-family share of top-5 neighbours for the singletons
  (141 hand/finger, 243 eye, 196 dancer/person, 232 face), plus an
  explicit eye-shape check for 243 (aspect >1.25 and height
  <0.7× population median).
- **Outputs:** `cells.csv` (per-cell descriptors, NN, mate rank/D,
  flags) written in CI into this directory, not pre-committed.
- No key candidates: **hits=0 by construction.**

## Counts (by construction; CI prints the authoritative numbers)

| Quantity | Value |
|---|---:|
| Stage-1 θ₀ evaluations | 24 × 360 = 8,640 |
| Cells | 256 (filled = area ≥20; ~240 expected from seat 016) |
| Pairwise comparisons | ≤ C(256,2) = 32,640 |
| Attempts (θ evals + pairs) | ≤ 41,280 |
| Permutation control reps | 20 |
| Suspect rows detailed | 9 (9, 30, 52, 129, 141, 196, 232, 243, 244) |

Runtime is bounded by the PNG decode (as seat 016) plus ~33k pair
comparisons over 42-dim vectors and int-bitmap Hamming — well
inside the ~45 s seat budget; elapsed is printed.

## Verdict

**Open pending CI** (no local execution, per law). Interpretation
rules, fixed in advance:

- **Transcription shape-validated** if same-T2 median D is a small
  fraction of both the all-pairs median and the permutation-control
  median, and LOO T2 accuracy is high (≳0.7). Then contradiction
  rows and close-diff-T2 pairs are the shortlist of likely
  transcription errors (~8 rows expected if the author's "97%
  recoloring" is literal), and each flagged row's NN name is the
  candidate corrected identity to check by eye/template.
- **Shape pipeline invalid** (geometry, upright-glyph assumption,
  or descriptor choice) if same-T2 pairs are no closer than the
  permutation control — in that case no row-level flag means
  anything, and the fix is template matching against rendered
  emoji, not more descriptors. A chosen sign of +1, or filled
  cells ≪240, likewise voids row verdicts.
- **Suspects:** 129/30 settle as consistent if their mate rank is
  small (≲10) — that confirms the lifting-weights / bouncing-ball
  glyph, not the default-vs-tone or gender-sign details, which
  shape cannot see. The bunny trio (9/52/244, same T2) settles the
  pair-glyph identity if they are mutual near-neighbours; which
  person base and which tones remain open. Singletons 141/243/196/
  232 settle only to shape-family level: keyword share of top-5 NN
  plus descriptor percentiles (and the 243 aspect/height check)
  either corroborate hand/eye/person/face or flag a misread.
  VS16 presence (129/141) is not shape-visible at all and stays a
  sequence-grammar question (seat 017).

## Next step

Integrator: run CI, paste the `MODEL`/`CELLS`/`TIERDIST`/`CONTROL`/
`LOO`/`FLAG`/`SUSPECT`/`SUMMARY` lines here and commit the generated
`cells.csv`. If shape-validated: hand the contradiction +
close-diff shortlist to a template-matching seat (rendered-emoji
crops at the frozen geometry) to name corrected identities, then
re-run transcription-dependent grinds (013/017 lines) over the
corrected rows. If not validated: freeze this seat's geometry and
go straight to template matching; do not tune descriptor weights
post hoc to manufacture separation.
