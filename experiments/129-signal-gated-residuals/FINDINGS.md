# Seat 129 — Grey/coin/name signal-gated residuals

Status: **designed, CI-pending.** No local execution was performed
(CI-only law). Counts below are exact by construction; measured
statistics, p-values, gates and hits become final only when CI
prints them on the integrating commit. A hit prints `HIT` +
family + role only — never the scalar, never a stream, never a
WIF. Puzzle state entering this seat: unsolved, key hits 0.

Labels: **[PROVEN]** CI-checked in this repo or arithmetic ·
**[INFERENCE]** follows from labelled premises.

## Hypothesis

Seat 120 ranked this ninth for Batch 13: *"Scalar follow-up
k/d/c only if 117/118/119 beat controls at pre-registered
thresholds; else no-signal certificate. Survives: measurement
seats must not spawn role hunting without signal."*

Batch 12 closed the three lanes negative **[PROVEN,
ANALYSIS.md]**: grey distinct/entropy streams 16,632 generated /
10,436 unique, cells 252/256, hits=0 (117); name token-length
streams 18,054 / 17,636, hits=0 (118); coin tick census **no
primary detector** under its pre-registered rule, gate fail,
attempts=0 (119). Those deaths close the *direct* readings. They
do not by themselves answer whether the underlying quantities
carry any **structure** — serial, arm, or sel9 — once the known
mechanical confound is removed:

- **Grey:** distinct count D and entropy H are mechanically
  capped by sampled area (`D <= area`, `H <= log2(area)`, seat
  117). The residual after regressing out `log2(area)` is the
  part an author could have planted without it being ink area
  in disguise; density `D/area` and normalized entropy
  `H/log2(D)` are the already-normalized controls.
- **Name:** token lengths with the skin-tone phrase stripped
  (`alpha_notone`, seat 118 tokenization) remove the mechanical
  tone suffix; per-row aggregates (count, sum, mean, max) are
  the residual shape of a name.
- **Coin:** the rim either carries tick structure that points
  at emoji beyond rotation chance (seat 119's gate) or it is
  decoration. Seat 119 measured no primary detector at all;
  this seat recomputes that census rather than trusting it.

If a channel's residuals show structure beyond permutation
chance at a stringent pre-registered level, exactly one bounded
scalar lane opens for that channel. If none does, the seat is a
**no-signal certificate** with exact counts — the measurement
lanes are then closed as data, not merely as direct streams,
and no future seat may re-grind them without new evidence.
**[INFERENCE]** Prior expectation, stated honestly: no channel
gates. Grey residuals are rendering noise, name aggregates are
dictionary shape, and the coin already failed to produce a
primary detector. The certificate is the expected result.

## Method (`run.py`, CI only, pure stdlib, deterministic)

- **Anchors asserted (proven only):** header 39; `s` significant
  bytes `5b890b292ba1abd9b1`, all odd, sel9 = {11, 41, 43, 91,
  137, 161, 171, 177, 217} all arm A; transcription 256 rows,
  arms 128/128 alternating; sel9 codepoint low bytes == H body,
  H on-curve; `mul_jac(1) == G`; R = (r, even y) and Q target
  roundtrips for the c role. Synthetic controls asserted:
  seat-118 tokenizer probe, OLS on an exact line, lag-1/arm
  statistics on alternating and constant series, shuffle is a
  deterministic permutation, detector recovers a pure 34-cycle
  (both signs, seat 119 control), Fourier amp34 of a pure
  34-cycle = 1, nearest-angle wrap, entropy anchors (one bin
  H=0, uniform four bins H=2), residual-byte quantization,
  candidate-count identity. **No census value, statistic,
  p-value, tick count or covered-cell count is asserted** —
  all print.
- **Headline recomputation, grey:** seat 117 pipeline copied —
  stdlib PNG decode of `assets/puzzle.png` (chunk walk + CRC,
  `zlib` inflate, SWAR unfilter, colour types 0/2/3/4/6, bit
  depths 8/16, Adam7; sha256 cross-checked against
  `data/puzzle.json`), stride-2 foreground mask, coin disc
  excluded, proven `phyllo_sqrt` refit (both signs), centroid
  refit, nearest-centre assignment within 100 px, exact
  256-bin Rec.709 luminance histogram per covered cell
  (area ≥ 20 sampled px; 252/256 expected from 117, printed
  not asserted). Census prints covered count, area/D/H
  means and sds, D/H correlations with area and log-area,
  sel9 covered count. Channels: `grey_distinct_resid` and
  `grey_entropy_resid` (OLS residuals vs `1 + log2(area)`,
  slope/intercept/corr printed), `grey_density_resid` and
  `grey_norm_entropy_resid` (demeaned; correlation with
  log-area printed so residual confounding is visible).
- **Headline recomputation, name:** seat 118 tokenizations over
  `experiments/002-emoji-transcription/transcription.csv`;
  census prints per variant (alpha raw / tone-stripped /
  tone+gender-stripped, space raw, space base) total tokens,
  arm split, empty rows, length min/max/distinct and the full
  length histogram. Channels are the four `alpha_notone`
  per-row aggregates above, demeaned, all 256 positions.
- **Headline recomputation, coin:** seat 119 pipeline copied —
  saturated-pixel coin locate, 720-bin rim census (4 bands ×
  5 signals), detrended/smoothed series, 40 detector rows at
  3/4/5 robust sigma with 4° minimum separation, primary
  detector by seat 119's strength rule (inner bands, 4σ,
  20–60 peaks; does not target 34), Fourier census m=8..64
  for luminance in every band. Emoji angles are covered-cell
  centroid angles about the coin centre from this seat's grey
  extraction (a coupling seat 119 did not have: if grey
  extraction fails, the coin gate cannot pass — stated, and
  conservative). Alignment statistic and 713-rotation control
  are seat 119's, primary subset only; no secondary subsets
  are computed, so nothing exploratory can trigger scalars.
- **Signal tests (grey/name, 3 per channel, 24 total):**
  T1 lag-1 autocorrelation in draw order; T2 arm A mean minus
  arm B mean; T3 sel9 mean minus overall mean. Permutation
  control: values shuffled among their own positions (grey:
  covered positions only, arm/sel9 slots fixed), **1,999**
  deterministic xorshift64* Fisher-Yates shuffles per channel
  (fixed per-channel seeds, no `random` module), all 3
  statistics recomputed per shuffle, two-sided
  p = (1 + #{|perm| ≥ |obs|}) / 2000.
- **Gate, pre-registered here and in `run.py`:** a grey/name
  channel gates iff some test has **p ≤ 0.001** (at most one
  exceedance in 1,999) **and** its effect floor is met —
  |lag1| ≥ 0.20, or |arm diff| ≥ 0.35 sd, or |sel9 deviation|
  ≥ 0.50 sd. Rationale: 24 tests at 0.001 is a family-wise
  rate near 0.024, and the floors (each roughly the effect a
  p ≤ 0.001 result implies at these n, stated so the gate is
  auditable) stop a tiny-but-significant effect from buying
  scalars. Grey gates are **forced closed** if geometry
  diverges from seat 016/117 (sign ≠ −1 or covered < 200):
  statistics still print, labelled extraction-suspect.
  The coin gate is seat 119's rule **unchanged**: primary
  exists, tick count 30..38, spacing CV ≤ 0.20, rotation
  p_rot ≤ 0.01, z ≥ 2.5. A Fourier m=34 bin-shuffle
  permutation (999 shuffles; inner band 0.95–1.00R luminance
  and the outside control band) prints as a diagnostic only —
  it can neither open nor close the gate, because adding a
  new gate after seat 119's negative would move the goalposts
  in whichever direction suited the result.
- **Scalar lane, gated channels only:** grey/name residual
  z-byte stream over all 256 positions,
  byte = clamp(round-half-up(128 + 32·resid/sd)); uncovered
  grey cells read neutral 128, positions retained, never
  reindexed. Forms: every 32-byte window stride 1 over draw
  (225), arm A (97) and arm B (97) subsequences, both
  endianesses; sel9 bytes ascending and in s order,
  tile/pad-right/pad-left, both endianesses; xor-fold and
  add-fold to 32 bytes, both endianesses; whole-stream integer
  mod n, both endianesses. Coin: seat 119's six tick streams
  (nearest index, reversed index, angle byte, spacing byte,
  nearest-distance byte, nearest first-codepoint low byte),
  windows/cores/whole as in 119. Every unique scalar checked
  as **k** (`x(kG) mod n == r`), **d** (compressed `dG` ==
  target pubkey) and **c** (`c·R == Q`), exactly 2 oracle
  multiplications per unique valid scalar, duplicates counted
  not rechecked, out-of-range counted invalid.

## Counts

Exact by construction (asserted identities in code):

| Item | Count |
|---|---:|
| Channels tested | 9 (4 grey + 4 name + 1 coin), fewer only on printed diagnostic paths |
| Grey/name statistic tests | 3 per channel = **24** at full extraction |
| Permutation shuffles | 1,999 per grey/name channel = **15,992**; 47,976 statistic evaluations |
| Coin detector evaluations | 40 rows × 3 thresholds = **120** peak evaluations over 720 bins |
| Coin rotations | **713** if a primary detector exists, else **0** |
| Fourier permutation shuffles | 999 × 2 bands = **1,998** (diagnostic) |
| Scalar generated per gated grey/name channel | (225+97+97)×2 + 12 + 4 + 2 = **856** |
| Scalar generated if coin gates | ≤ **120** (seat 119 construction) |
| **Maximum generated** | 8×856 + 120 = **6,968** (asserted bound) |
| **Expected generated** | **0** (no channel gates) |

Unique ≤ generated; oracle multiplications exactly 2 × unique
(asserted); planned generated asserted equal to realised.
Prefixes: `ANCHOR`, `SELFTEST`, `NAME_CENSUS`, `PNG`, `PIXEL`,
`MASK`, `COIN`, `GEOMETRY`, `MODEL`, `REFIT`, `GREY_CENSUS`,
`GREY_RESID`, `RIM`, `DETECTOR`, `FOURIER`,
`COIN_FOURIER_PERM`, `TICKS`, `ALIGN`, `CHANNEL`, `PERM`,
`GATE`, `GATE_SUMMARY`, `CANDIDATES_PLANNED`, `FAMILY`,
`CANDIDATES`, `NO_SIGNAL_CERTIFICATE`, `SUMMARY`. Budget: one
117 extraction + one 119 rim census + ~18k bounded shuffles;
elapsed prints in `GATE_SUMMARY`/`SUMMARY`; exit 0 either way.

## Verdict (CI-pending)

Interpretation rules, fixed in advance:

- **No channel gates** → no-signal certificate: grey residuals
  (area-regressed D/H, density, normalized entropy), name
  token-shape aggregates and coin tick alignment show no
  serial/arm/sel9/alignment structure beyond permutation or
  rotation chance at the pre-registered level. Combined with
  117/118/119, the three measurement lanes are closed **as
  data**, not only as direct streams: no scalar follow-up is
  owed on any of them, and seat 130's role table should record
  grey/name/coin measurement channels as retired. This does
  not prove the quantities are author-untouched in every
  conceivable reading (see residual gaps) — it proves these
  residuals carry no detectable structure of the three named
  kinds at n=256/252, which is the claim a future grind would
  have needed.
- **A grey/name channel gates, hits=0** → structure exists in
  that residual at p ≤ 0.001 with a non-trivial effect, but
  the z-byte stream is dead as k/d/c in the named forms. The
  statistic (which test, effect size, p) is the result; it
  names exactly one bounded follow-up (e.g. a lag-1 gate
  suggests adjacent-cell pairing, an arm gate suggests an
  arm-contrast encoding, a sel9 gate suggests sel9-weighted
  assembly). Do not widen the byte grid without that named
  reason, and check the printed predictor correlations before
  calling a grey gate a shape signal rather than leftover
  area confounding.
- **Coin gates, hits=0** → tick alignment is anomalous under
  seat 119's own rule on recomputation (contradicting 119's
  no-primary outcome, so first reconcile the extraction
  difference); the six tick streams are dead as k/d/c. The
  anomaly, not more streams, is the lead.
- **Hit (any family/role)** → the gated residual carries the
  unknown in the named form; family + role print only,
  recovery is the owner's under the standing law (never commit
  a hitting WIF/privkey).
- **Diagnostic path** (geometry diverged, covered < 50, coin
  not isolated, degenerate channel) → that channel's gate is
  closed by construction and its statistics are not evidence
  either way; the certificate counts print the reduced channel
  total so the scope of the negative is exact, never implied.

Residual gaps, named so no future seat over-claims: structure
kinds other than lag-1/arm/sel9 (lag ≥ 2, spectral, runs,
cross-channel grey×name correlation, correlation with tone or
radius beyond the log-area regression); residual models other
than OLS-on-log-area/demeaning (rank residuals, robust fits,
area-binned medians); byte scales other than 128+32z (128+16z,
sign-bit packing, raw residual rounding); name aggregates over
tokenizations other than `alpha_notone`; coin signals/bands/
detectors other than seat 119's census. None is a lead unless
this seat's printed statistics show structure.

## Next

Integrator: run CI, paste `GREY_CENSUS`, `NAME_CENSUS`,
`DETECTOR` summary, `COIN_FOURIER_PERM`, `CHANNEL`/`PERM`/
`GATE` lines, `GATE_SUMMARY`, `CANDIDATES` and `SUMMARY` here.
If the certificate prints, seat 130 records grey/coin/name
measurement as retired-as-data and Batch 14 does not reallocate
them. If a channel gates, the follow-up is the one named by
the passing test — not a general re-grind.

## Traps and honest limits

- **No local execution, build or test** (CI-only law); counts
  are by construction, measured values are CI's to print.
- **No guessed asserts:** covered cells, tick count, every
  statistic and p-value print as diagnostics with exit 0;
  asserts cover proven anchors, synthetic controls and
  arithmetic identities only.
- **Gate cannot be reached by cherry-picking:** channels,
  tests, thresholds, floors, seeds and the coin rule are fixed
  in `run.py` before CI; secondary coin subsets are not even
  computed; the Fourier permutation is diagnostic-only in both
  directions; grey gates force-close on geometry divergence.
- **Permutation null is exchangeability**, not "author did
  nothing": a channel with genuine spatial smoothness from
  rendering (neighbouring glyphs similar) can show lag-1
  structure that is real but author-irrelevant — which is why
  the effect floors and the hits=0 interpretation above treat
  a gate as a named lead, not a discovery.
- **Multiple-testing honesty:** 24 tests at p ≤ 0.001 plus
  floors; the coin gate keeps seat 119's stringent levels.
  A single marginal gate (p exactly 0.001, effect at the
  floor) should be read as weak until replicated by its named
  follow-up.
- **Transcription/extraction conditional:** name channels
  inherit the single community transcription (rows 9/52/244
  suspect); grey channels inherit stride-2 assignment fidelity
  and the 252/256 covered set; coin emoji angles come from
  this seat's grey extraction. A negative is conditional on
  those, exactly as 117/118/119 were.
- **Small-alphabet residuals:** name aggregates take few
  distinct values, so z-bytes repeat and duplicate windows are
  expected if a name channel ever gates; unique, not
  generated, is the coverage number (both print).
- Keyword-argument trap grep over `run.py`: clean (no
  keyword-named kwargs; the Batch 04/06 SyntaxError class).
  No f-strings, no base64, no `random` module in `run.py`.
  Hitting scalar and raw streams are never printed.
