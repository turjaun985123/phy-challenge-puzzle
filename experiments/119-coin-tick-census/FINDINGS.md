# Seat 119 — Coin tick alignment census

Status: **designed, CI-pending.** No local execution was performed
(CI-only law). Counts below are exact by construction; measured
values (tick count, angles, alignment, gate, hits) become final
only when CI prints them on the integrating commit. A hit prints
`HIT` + family + role only — never the scalar, never a stream,
never the nearest-emoji index sequence, never a WIF.

Labels: **[PROVEN]** CI-checked in this repo or arithmetic ·
**[CLAIM]** author/community statement · **[INFERENCE]** follows
from labelled premises.

## Hypothesis

Seat 110 ranked this ninth in Batch 12: *"119 — Coin tick
alignment census. Measure the 34 coin-rim ticks from the PNG,
print tick angles and nearest-emoji alignment against a rotation
control; scalars only if alignment beats control at a
pre-registered threshold. Survives: coin interior/colour dead but
tick geometry never measured in-repo; 17 = 34/2 is the one numeric
coin coincidence on record. Measurement first."*

The coin is UNASSIGNED_STRICT (seats 040–110); its interior
(064) and colour (085) channels are dead **[PROVEN, ANALYSIS.md]**,
but every prior pixel seat either excluded the rim annulus
(064 interior = `r ≤ 0.98R`) or never read angular rim structure.
The 34-tick count is a community claim **[CLAIM, seat 091 record]**,
never measured in-repo. Two falsifiable questions, in order:

1. **Census:** does the rim carry a countable, roughly periodic
   tick set at all, and is its count 34? A detector census across
   bands/signals/signs/thresholds answers this without asserting
   the claim — count ≠ 34 is a reported result, exit 0.
2. **Alignment:** if a primary tick set exists, do its angles
   point at emoji angles more closely than the same tick set
   rotated? Only a pre-registered, stringent gate (below) turns
   alignment into scalar candidates; otherwise the census is the
   whole result and no candidate is generated.

Prior expectation, stated honestly: a rendered coin's reeding is
decoration, and 256 emoji angles cover the circle densely, so
mean nearest distance is small under every rotation and the gate
is expected to fail. That negative is the useful outcome — it
retires the last numeric coin coincidence (17 = 34/2) with
measurement instead of numerology, or shows the count itself was
wrong.

## Method (`run.py`, CI only, pure stdlib, deterministic)

- **Anchors asserted (proven only):** header 39; 9 significant
  `s` bytes, all odd, sorted = sel9; transcription 256 rows,
  arms alternating A/B, sel9 all arm A, sel9 codepoint low bytes
  == H body; `mul_jac(1)` = generator; seat 110 ranking text for
  this seat; PNG SHA-256/dimensions vs `data/puzzle.json`.
  Synthetic controls asserted: the peak detector recovers exactly
  34 peaks (both signs) from a pure 34-cycle series, and
  nearest-angle distance wraps 0°/360° correctly. **No tick
  count, filled-cell count, or geometry value is asserted.**
- **PNG decode + coin location:** seat 064 route copied (chunk
  walk + CRC, `zlib` inflate, SWAR unfilter, colour types
  0/2/3/4/6, bit depths 8/16, Adam7). Coin = saturated pixels
  (alpha ≥ 128, channel spread > 40); centre = saturated bbox
  centre, `R` = mean half-extent, cross-checks printed (aspect,
  fill ratio, centroid offset). Failure to isolate a disc is a
  printed diagnostic, exit 0, attempts=0.
- **Rim angular census:** 720 bins (0.5°, image coordinates
  `atan2(dy, dx)`, 0° = +x, increasing clockwise on screen) ×
  4 radial bands (0.84–0.90, 0.90–0.95, 0.95–1.00, and
  1.00–1.05 R as an outside control band where glyph ink, not
  coin, should dominate) × 5 signals per bin (mean luminance
  Rec.709, mean channel spread, dark fraction lum<128, saturated
  fraction spread>40, mean alpha). Per-band pixel counts and
  per-signal mean/min/max print. Each series is detrended
  (circular 61-bin ≈ 30.5° moving average removed — about three
  claimed tick periods, so slow shading/gradient is removed and
  tick-scale periodicity survives) and 3-bin smoothed.
- **Peak detection:** local extrema of either sign at 3/4/5
  robust sigma (1.4826·MAD of the detrended series), non-maximum
  suppression at 4° minimum separation (claimed spacing
  ≈ 10.6°). All **40 detector rows** (4 bands × 5 signals ×
  2 signs) print count3/count4/count5 and median 4σ peak
  strength; the summary prints count4 min/median/max, how many
  rows give exactly 34, their labels, and how many fall in
  30–38. A tick feature that is real should appear as a count
  plateau across neighbouring bands/signals/thresholds, not as
  one cherry-picked row.
- **Primary detector (rule fixed in advance, does not target
  34):** among inner-band rows (first three bands; the outside
  control band is ineligible) at 4σ with 20–60 peaks, highest
  median peak strength in sigma units; ties break by
  band/signal/sign list order. Top-5 eligible rows print, so the
  choice is auditable. If none is eligible: diagnostic, exit 0.
  Primary tick angles are parabolic-refined and printed, with
  spacing mean/min/max/sd/CV/median and peak-strength stats.
  `ticks_found` and `count_matches_claim` print explicitly —
  **a count other than 34 is reported, never asserted away.**
- **Fourier census:** harmonic amplitudes m=8..64 of the
  detrended series for luminance in every band and for the
  primary signal; top-5 m, amplitude at m=34, and
  amp34 / median amp over m=24..44 (excluding 34) print. A true
  34-fold reeding should spike m=34 in inner bands and not in
  the outside control band; a spike at another m names the real
  periodicity whatever the peak count says.
- **Emoji angles, measured:** foreground mask, sqrt-spiral fit
  (sign +1 kept as stage-1 control, winner by density score,
  never asserted), nearest-centre assignment (coin disc
  excluded, >100 px unassigned), centroid refit, one
  reassignment — the seat 016/063/089 route adapted to
  full-resolution rows sampled at stride 2. Filled cells
  (area ≥ 20 sampled px) and missing positions print, never
  asserted; <100 filled or <1000 foreground px is a diagnostic,
  exit 0. Emoji angle = filled-cell centroid angle about the
  **coin** centre (common origin with tick angles; fitted-centre
  offset from coin centre prints as a cross-check).
- **Alignment + rotation control:** statistic
  S = mean over ticks of circular distance to the nearest emoji
  angle (degrees), with median/max and fractions within 1°/2°.
  Control: the same tick set rotated by 0.5° steps over the full
  circle, offsets within 2° of identity excluded (713 rotations);
  rotation mean/sd/5th-percentile/min print, plus
  p_rot = (1 + #{rotations with S ≤ S0}) / (1 + 713) and
  z = (mean_rot − S0) / sd_rot. Primary alignment is all filled
  measured emoji. Secondary exploratory alignments print for
  fitted-centre angles, arm A, arm B, sel9, and the inner
  quartile by centroid radius — **none of these can trigger
  scalars** (anti-cherry-picking, fixed in advance). Nearest-cell
  aggregates print (distinct cells, arm split, sel9 count, mean
  distance); the index sequence itself never prints.
- **Gate (pre-registered threshold; scalars only if it passes
  in full):** primary tick count in **30..38**, spacing
  **CV ≤ 0.20**, **p_rot ≤ 0.01**, and **z ≥ 2.5**, all on the
  primary detector against all filled measured emoji. Rationale:
  the count window admits measurement error around the claimed
  34 without admitting an unrelated feature; CV admits rendered
  reeding irregularity; p ≤ 0.01 with z ≥ 2.5 is deliberately
  stringent because 256 dense emoji angles make small mean
  distances automatic and a lax gate would manufacture scalar
  grinds from decoration. Gate checks print individually.
- **Scalar lane (only on gate pass):** six byte streams in
  tick-angular order — nearest-emoji cell index (0-based),
  reversed index, angle byte `floor(angle/360·256)`, spacing
  byte `round(spacing_deg·16)` capped 255, nearest-distance
  byte `round(dist_deg·100)` capped 255, nearest cell's first
  codepoint low byte. Each stream: every contiguous 32-byte
  window BE+LE (gate count ≤ 38 ⇒ ≤ 7 windows), first/last-32
  cores BE+LE, whole-stream integer mod n BE+LE. Every unique
  scalar checked as **k** (`x(kG) mod n == r`), **d**
  (compressed `kG` == target) and **c** (`c·R == Q`, seat 110
  standard oracle; R/Q controls asserted). Family
  generated/unique print; the scalar/stream/index sequence
  never print.

## Counts

Detector census by construction: 4 bands × 5 signals × 2 signs
= **40 rows**, each at 3 thresholds = 120 peak evaluations over
720 bins. Alignment: 6 alignment calls (1 primary + 5 secondary),
each 713 rotations. Emoji geometry: 18 stage-1 configs × 360
theta evaluations, top-3 hill-climbs, 2 assignments (seat 089
shape, CI-proven cost).

Scalar candidates, **only if the gate passes** (else exactly 0):

| Family | Construction | Generated |
|---|---|---:|
| each of 6 tick streams | ≤7 windows ×2 endian + 2 cores ×2 + whole ×2 | ≤ 20 |
| **Total** | asserted `attempts ≤ 144` (realised ≤ 120) | **≤ 120** |

Unique ≤ generated; oracle multiplications = 2 × unique (against
G for k/d, against R for c). Expected outcome: gate fails,
attempts=0, unique=0, hits=0, exit 0. Budget: PNG decode +
mask/fit is the seat 064/089 cost; rim scan is one bounded pass
over the 1.05R square; elapsed prints at each stage and in
SUMMARY. Prefixes: `SELFTEST`, `ANCHOR`, `PNG`, `COIN`, `RIM`,
`DETECTOR`, `FOURIER`, `TICKS`, `PIXEL`, `MASK`, `GEOMETRY`,
`MODEL`, `REFIT`, `CELLS`, `ALIGN`, `NEAREST`, `GATE`, `FAMILY`,
`CANDIDATES`, `SUMMARY`.

## Verdict (CI-pending)

Interpretation rules, fixed in advance:

- **No primary detector / geometry diagnostic** → extraction
  failure, not a coin verdict; the census rows still print and
  name where the pipeline diverged. Do not claim a negative.
- **Primary count far from 34, no m=34 Fourier spike in inner
  bands, count4 rows scattered** → the claimed 34 ticks are not
  reproduced by measurement; the 17 = 34/2 coincidence is dead
  as stated, and seat 120's role table should record the coin
  rim as measured-decoration with the realised count/spacing,
  whatever they print. (If a different m spikes cleanly, that
  periodicity is the real reeding count and replaces the claim.)
- **Count ≈ 34 (30–38) with regular spacing but gate fails on
  alignment** → ticks are real reeding, count claim confirmed,
  but tick angles do not point at emoji beyond rotation chance;
  coin stays UNASSIGNED_STRICT as decoration, now with the rim
  measured rather than assumed. No scalars were generated, by
  design — that is the gate working, not a missed grind.
- **Gate passes, hits=0** → alignment is anomalous at the
  pre-registered level but the six named tick streams are dead
  as k/d/c; the anomaly (not the streams) is the result and
  names one bounded follow-up (e.g. tick-to-emoji assignment
  under the secondary subsets, now justified). Do not widen the
  stream grid without that named reason.
- **Hit (any family/role)** → tick geometry carries the unknown
  in the named form; family + role print only, recovery is the
  owner's under the standing law (never commit a hitting
  WIF/privkey).

Residual not covered by any outcome, named so no future seat
over-claims: tick detection in bands inside 0.84R (coin-symbol
territory) or beyond 1.05R; signals other than the five named
(e.g. hue, radial-gradient magnitude, edge-radius profile);
detrend widths other than 61 bins and thresholds other than
3/4/5σ; alignment to glyph *anchors* rather than ink centroids;
alignment weighted by emoji radius (ticks pointing along a ray
to a specific ring); tick counts from a detector other than the
primary rule. A secondary-subset alignment anomaly alone
(sel9/inner-quartile) is exploratory and proves nothing without
its own pre-registered seat.

## Traps avoided

- No local execution, build, or test (CI-only law); counts are by
  construction, measured values are CI's to print.
- No asserted tick count, coin geometry, filled-cell count, or
  fit winner: every guessed quantity is a printed diagnostic
  with exit 0, so the seat cannot go red — or silently test the
  wrong feature — on the community's 34.
- Primary-detector selection cannot target 34 (strength rule,
  count window 20–60, top-5 printed); the scalar gate cannot be
  reached through secondary subsets, secondary detectors, or the
  outside control band.
- Keyword-argument trap: no keyword-argument-named-like-a-keyword
  anywhere in `run.py` (the Batch 04/06 SyntaxError class);
  no f-strings, no base64 in `run.py`.
- Hitting scalar, raw streams, and the nearest-emoji index
  sequence are never printed; tick angles print because the
  ranking explicitly orders the census, and family counts are
  aggregate generated/unique only.
- Candidate volume is zero unless the gate passes and ≤120 by
  construction if it does; the seat is a census, not a grind
  wearing a census costume.
