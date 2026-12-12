# Seat 139 — Image-channel gated residual / PNG cell-assignment v2

Status: **designed, CI-pending.** No local execution was performed
(CI-only law). Counts below are exact by construction; measured
statistics, p-values, gates and hits become final only when CI
prints them on the integrating commit. A hit prints `HIT` +
family + role only — never the scalar, never a stream, never a
WIF. Puzzle state entering this seat: unsolved, key hits 0.

Labels: **[PROVEN]** CI-checked in this repo or arithmetic ·
**[INFERENCE]** follows from labelled premises.

## Hypothesis

Seat 130 ranked this ninth for Batch 14: *"Scalar follow-up only
if 129 gates fired; else PNG cell-assignment v2 measurement with
pre-registered control. Survives: grey/coin/name lanes must not
spawn grinding without signal; measurement first, stated in
advance."*

Seat 129 closed **NO_SIGNAL_CERTIFICATE** **[PROVEN, ANALYSIS.md]**:
9 channels (4 grey + 4 name + coin), 24 tests, 15,992 permutation
shuffles, gated=0, generated=0; grey/coin/name measurement
retired-as-data at those gates. Geometry entering this seat is
proven (phyllo_sqrt, sign −1) with cells covered 252/256 at
area ≥ 20 in seat 129's extraction. So no 129 scalar lane is
owed, and this seat does not re-grind grey distinct/entropy/
density/normalized-entropy, name aggregates, or coin ticks.

What has never been audited is the quantity every extraction
seat since 016 assumes: **the cell-assignment rule itself**
(nearest predicted centre, coin disc excluded, 100 px cap,
stride-2 sampling, area ≥ 20 covered). Every per-cell quantity
in 016/031/046/063/117/129 — grey, centroid residual, area — is
conditional on that rule. Two questions, both measurement-first:

1. **Stability:** do covered count and per-cell centroids survive
   pre-registered perturbations of the rule (distance cap
   60/80/140, coin inclusion, ambiguity margin), or is the
   252/256 extraction an artifact of cap=100 exactly?
2. **Residual structure:** do assignment-derived per-cell
   residuals (area, residual magnitude/direction, assignment
   ambiguity, mean pixel distance) carry lag-1/arm/sel9 structure
   beyond permutation chance at seat 129's gate? These channels
   are new: 129 tested grey/name/coin quantities, and 063 tested
   dx/dy/dr/dt as direct byte windows (15,921 generated, dead)
   with a p < 0.01 census flag on lag/arm of dx/dy only — it
   never gated residual magnitude, ambiguity, area or mean
   distance, and never at p ≤ 0.001 with effect floors.

**[INFERENCE]** Prior expectation, stated honestly: assignment is
stable and no channel gates. Glyphs are well separated relative
to a 100 px cap, and 063/129 already found the residual/grey
world noise-like. The measurement plus a no-gate certificate is
the expected result; scalars exist in this seat only as the
pre-registered consequence of a fired gate.

## Method (`run.py`, CI only, pure stdlib, deterministic)

- **Anchors asserted (proven only):** header 39; `s` significant
  bytes `5b890b292ba1abd9b1`, all odd, sel9 = {11, 41, 43, 91,
  137, 161, 171, 177, 217} all arm A; transcription 256 rows,
  arms 128/128 alternating; sel9 codepoint low bytes == H body,
  H on-curve; `mul_jac(1) == G`; R = (r, even y) and Q target
  roundtrips for the c role; seat 129's certificate strings in
  ANALYSIS.md (the entering premise). Synthetic controls asserted:
  160 px-bucket nearest/ambiguity vs brute force on 400
  deterministic points (exact within caps, ties by distance),
  variant counts on synthetic records, OLS on an exact line,
  lag-1/arm statistics on alternating and constant series,
  shuffle is a deterministic permutation, residual-byte
  quantization, candidate-count identity. **No covered count,
  statistic, p-value or stability verdict is asserted** — all
  print. (Variant monotonicity identities are arithmetic and are
  asserted; see below.)
- **Extraction (016/063/129 route, copied in substance):**
  stdlib PNG decode of `assets/puzzle.png` (chunk walk + CRC,
  `zlib` inflate, SWAR unfilter, colour types 0/2/3/4/6, bit
  depths 8/16, Adam7; sha256 cross-checked against
  `data/puzzle.json`), stride-2 foreground mask, saturated-pixel
  coin locate, proven `phyllo_sqrt` refit (both signs in stage 1;
  sign −1 expected, printed), baseline assignment, centroid
  refit, then centres **frozen**. Covered at area ≥ 20 prints
  against the 252 expected from 129 — a divergence is a printed
  diagnostic, and gates force-close if sign ≠ −1 or covered
  < 200 (129's rule).
- **Assignment v2 (one detailed pass, six variants):** each
  sampled foreground pixel records nearest centre, nearest
  distance, second-nearest distance and coin-disc flag (160 px
  buckets, 3×3 search — exact for caps ≤ 140; a missed second
  centre is > 160 px away and cannot flip the 10 px ambiguity
  flag for a within-cap pixel). Variants derived from that single
  pass, so differences isolate the rule, not refit slack (variants
  are deliberately **not** refit individually):
  `cap60`, `cap80`, `cap100_base` (the 016/063/129 rule),
  `cap140` — nearest centre, coin excluded, cap in px;
  `coin_incl_cap100` — coin-disc pixels assigned (contamination
  control); `margin90_cap100` — assigned only if
  d_nearest ≤ 0.90 · d_second (ambiguity-filtered).
  Per variant: assigned/unassigned/coin-excluded pixels, covered
  cells at area thresholds 10/20/40, centroid-residual
  RMS/median/max vs frozen centres, and vs baseline covered
  gained/lost, common cells, centroid shift mean/max.
  Asserted identities: cap-ladder assigned and covered
  non-decreasing, margin90 assigned ≤ baseline, coin-included
  assigned ≥ baseline, baseline assigned + unassigned + coin =
  records.
- **Stability verdict, pre-registered here and in `run.py`:**
  STABLE iff cap80 and cap140 covered counts are each within
  **4 cells** of baseline, their mean centroid shift vs baseline
  is **≤ 2.0 px**, and margin90 loses **≤ 8** covered cells;
  otherwise UNSTABLE naming the failed clause(s). Printed, never
  asserted, and it neither opens nor closes the scalar gate —
  it is the assignment audit's verdict, not a signal test.
- **Gated channels (6, baseline-covered positions only):**
  `assign_log_area_resid` (log2 area, OLS vs log2(1+pred_r) —
  radius is the mechanical confound), `assign_res_mag_resid`
  (|centroid residual|, OLS vs log2 area), `assign_dr_resid` and
  `assign_dt_resid` (radial/tangential residual, demeaned;
  correlation with log-area printed), `assign_margin_frac`
  (fraction of the cell's baseline pixels with
  d_second − d_nearest < 10 px, demeaned),
  `assign_mean_dist_resid` (mean pixel-to-centre distance, OLS
  vs log2 area).
- **Gate, seat 129's unchanged:** per channel T1 lag-1
  autocorrelation in draw order, T2 arm A − arm B mean, T3 sel9
  mean − overall mean; **1,999** deterministic xorshift64*
  Fisher-Yates shuffles among covered positions (arm/sel9 slots
  fixed, fixed per-channel seeds, no `random` module), two-sided
  p = (1 + #{|perm| ≥ |obs|}) / 2000. A channel gates iff some
  test has **p ≤ 0.001** and its effect floor is met —
  |lag1| ≥ 0.20, |arm diff| ≥ 0.35 sd, |sel9 deviation| ≥ 0.50 sd.
  18 tests at 0.001 is a family-wise rate near 0.018. Gates
  force-close on geometry divergence (above).
- **Scalar lane, gated channels only, seat 129's exact form:**
  z-byte stream over all 256 positions,
  byte = clamp(round-half-up(128 + 32·resid/sd)); uncovered cells
  read neutral 128, positions retained, never reindexed. Forms:
  every 32-byte window stride 1 over draw (225), arm A (97) and
  arm B (97) subsequences, both endianesses; sel9 bytes ascending
  and in s order, tile/pad-right/pad-left, both endianesses;
  xor-fold and add-fold, both endianesses; whole-stream integer
  mod n, both endianesses. Every unique scalar checked as **k**
  (`x(kG) mod n == r`), **d** (compressed `dG` == target pubkey)
  and **c** (`c·R == Q`), exactly 2 oracle multiplications per
  unique valid scalar, duplicates counted not rechecked,
  out-of-range counted invalid.

## Counts

Exact by construction (asserted identities in code):

| Item | Count |
|---|---:|
| Assignment variants | **6** (4 caps incl. baseline, coin-incl, margin90) |
| Area thresholds per variant | 3 (10/20/40) |
| Channels tested | **6** (fewer only on printed diagnostic paths) |
| Statistic tests | 3 per channel = **18** at full extraction |
| Permutation shuffles | 1,999 per channel = **11,994**; 35,982 statistic evaluations |
| Scalar generated per gated channel | (225+97+97)×2 + 12 + 4 + 2 = **856** |
| **Maximum generated** | 6×856 = **5,136** (asserted bound) |
| **Expected generated** | **0** (no channel gates) |

Unique ≤ generated; oracle multiplications exactly 2 × unique
(asserted); planned generated asserted equal to realised.
Prefixes: `ANCHOR`, `PREMISE`, `SELFTEST`, `PNG`, `PIXEL`,
`MASK`, `COIN`, `GEOMETRY`, `MODEL`, `REFIT`, `ASSIGN`,
`ASSIGN_STABILITY`, `ASSIGN_CENSUS`, `ASSIGN_RESID`, `CHANNEL`,
`PERM`, `GATE`, `GATE_SUMMARY`, `CANDIDATES_PLANNED`, `FAMILY`,
`CANDIDATES`, `NO_GATE_CERTIFICATE`, `SUMMARY`. Budget: one 129
extraction (decode + fit + two assignment passes) + ~12k bounded
shuffles; elapsed prints in `GATE_SUMMARY`/`SUMMARY`; designed
< 60 s, exit 0 either way.

## Verdict (CI-pending)

Interpretation rules, fixed in advance:

- **STABLE + no channel gates** → the expected certificate:
  the 252/256-class extraction is not a cap=100 artifact
  (covered/centroids survive cap 80/140 and ambiguity filtering
  at the pre-registered tolerances), coin exclusion is doing
  measurable work only as printed in `coin_incl_cap100`, and
  assignment residuals carry no lag-1/arm/sel9 structure beyond
  permutation chance at p ≤ 0.001 with floors. Combined with
  063 (direct residual windows dead) and 129 (grey/name/coin
  retired-as-data), the image-measurement lane is closed as
  data: no scalar follow-up is owed on assignment quantities,
  and seat 140's role table should record cell assignment as
  audited-stable, not assumed.
- **UNSTABLE (any clause), gates or not** → the extraction
  conditional under every per-cell seat since 016 is weaker than
  believed, in exactly the named way (which cap/margin moves
  covered cells or centroids). That is a measurement result, not
  a lead: the follow-up it names is re-stating which prior
  negatives are assignment-sensitive, not new scalar forms. Do
  not widen caps/margins post hoc to hunt a stable-looking rule.
- **A channel gates, hits=0** → structure exists in that
  assignment residual at p ≤ 0.001 with a non-trivial effect, but
  the z-byte stream is dead as k/d/c in the named forms. The
  statistic (which test, effect size, p) is the result; it names
  exactly one bounded follow-up (lag-1 → adjacent-cell pairing,
  arm → arm-contrast encoding, sel9 → sel9-weighted assembly),
  and the printed predictor correlations must be checked before
  calling it author signal rather than leftover area/radius
  confounding or glyph-shape centroid bias (063's confound).
- **Hit (any family/role)** → the gated assignment residual
  carries the unknown in the named form; family + role print
  only, recovery is the owner's under the standing law (never
  commit a hitting WIF/privkey).
- **Diagnostic path** (geometry diverged, covered < 50, too few
  foreground pixels) → gates closed by construction, statistics
  are not evidence either way, and the summary counts print the
  reduced scope exactly, never implied.

Residual gaps, named so no future seat over-claims: assignment
rules other than nearest-centre (Voronoi with glyph-shape priors,
template matching per 106/113, connected-component assignment);
stride-1 or offset-stride sampling; caps/margins other than the
six variants; structure kinds other than lag-1/arm/sel9 (lag ≥ 2,
spectral, cross-channel assignment×grey correlation); residual
models other than OLS-on-log-area/log-radius/demeaning; byte
scales other than 128+32z. None is a lead unless this seat's
printed statistics show structure or instability.

## Next

Integrator: run CI, paste `MODEL`, all `ASSIGN` rows,
`ASSIGN_STABILITY`, `ASSIGN_CENSUS`, `CHANNEL`/`PERM`/`GATE`
lines, `GATE_SUMMARY`, `CANDIDATES` and `SUMMARY` here. If
STABLE + certificate prints, seat 140 records assignment as
audited and the image-measurement lane as closed-as-data. If
UNSTABLE, seat 140 names the assignment-sensitive prior
negatives. If a channel gates, the follow-up is the one named
by the passing test — not a general re-grind.

## Traps and honest limits

- **No local execution, build or test** (CI-only law); counts
  are by construction, measured values are CI's to print.
- **No guessed asserts:** covered cells, variant counts, every
  statistic and p-value, and the stability verdict print as
  diagnostics with exit 0; asserts cover proven anchors,
  synthetic controls and arithmetic identities only.
- **Gate cannot be reached by cherry-picking:** variants,
  channels, tests, thresholds, floors, seeds and the stability
  tolerances are fixed in `run.py` before CI; the stability
  verdict cannot open the gate; gates force-close on geometry
  divergence. Seat 129's channels are not recomputed here, so
  nothing in this seat can resurrect them.
- **Frozen centres:** variants share the baseline refit by
  design. A variant that would refit to different centres is
  measured as assignment-rule sensitivity only; refit-per-variant
  is a different (unnamed) measurement and is not claimed.
- **Centroid ≠ glyph anchor** (063's confound, unchanged):
  residuals mix placement with per-glyph shape offsets. The
  permutation null is exchangeability, not "author did nothing";
  a gate is a named lead, not a discovery, and margin/area
  channels can inherit glyph-class shape structure.
- **Multiple-testing honesty:** 18 tests at p ≤ 0.001 plus
  floors. A single marginal gate (p exactly 0.001, effect at the
  floor) should be read as weak until replicated by its named
  follow-up.
- **Transcription/extraction conditional:** sel9/arm slots
  inherit the single community transcription (rows 9/52/244
  suspect); all channels inherit stride-2 sampling and the
  baseline covered set. A negative is conditional on those,
  exactly as 063/129 were — quantifying the assignment part of
  that conditional is this seat's purpose.
- Keyword-argument trap grep over `run.py`: clean (no
  keyword-named kwargs; the Batch 04/06 SyntaxError class).
  No f-strings, no base64, no `random` module in `run.py`.
  Hitting scalar and raw streams are never printed.
