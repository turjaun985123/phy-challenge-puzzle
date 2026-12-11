# Seat 031 — PNG residual channel: geometry-unmatched cells

Status: **designed, CI-pending.** No local execution was performed (law).
Counts marked "CI" are printed by `run.py` on the integrating commit;
the verdict becomes final only when CI prints it. A real hit prints
`HIT` + count only — never the scalar, never its construction label.

## Hypothesis

Seat 016 proved the spiral geometry (sqrt phyllotaxis, sign -1,
spearman(n, radius) = 0.9978) but covered only 240/256 cells at its
area>=20 sampled-pixel threshold. The ~16 residual cells are either
(a) a geometry artifact — inner glyphs crowding/occluded by the gold
coin, glyphs touching, or assignment loss — or (b) a deliberate
residual channel: the cells the clean geometry does *not* explain are
exactly where a steganographic payload (positions, grey ranks, LSBs)
would hide, in the spirit of "no loose ends". This seat tests (b)
falsifiably: if the residual set is indistinguishable from random
same-size subsets on pre-registered statistics *and* every exact-form
scalar built from it misses as both `k` and `d`, the residual-channel
reading is dead at this extraction fidelity. A structure flag or a hit
would revive it with a named statistic to chase.

## Method (`run.py`, CI only, pure stdlib, deterministic)

- **PNG decode** copied from seat 016 (chunk walk + CRC, `zlib`
  inflate, unfilter with SWAR Sub/Up; color types 0/2/3/4/6, bit
  depths 8/16, Adam7). File sha256 cross-checked against
  `data/puzzle.json` (printed). Asserts fire only on decode integrity
  and the proven 256-row transcription.
- **Mask** at stride 2 with seat 016's foreground rule (alpha>=128 if
  >20% transparent, else alpha>=128 and max channel distance from the
  modal background > 24), built with translate tables + big-int
  OR/AND instead of a per-pixel loop (identical result). Coin =
  saturated foreground (gold vs grey glyphs, saturation > 40);
  foreground luminance-LSB fraction printed.
- **Geometry refit, proven family only:** `phyllo_sqrt`
  (r ∝ sqrt((n+p1)/(255+p1)), golden angle), sign -1 expected, sign +1
  kept as a printed control. Stage 1: 18 configs (2 signs × 3 scales ×
  3 offsets) × 360 theta0 steps scored on every 4th center against a
  stride-4 integral image; top 3 hill-climbed (theta0, scale, center,
  p1) on full density; then refit to per-cell centroids (area>=20)
  and reassigned. Per-cell assignment follows 016 exactly: sampled
  foreground pixels to nearest predicted center, coin disc excluded,
  >100 px unassigned. Per cell: area, centroid, mean/median/p25 grey
  (Rec.709 luminance, 32-bin histogram), residual, radius, grey rank
  and area rank over all 256 cells (empty cells rank by mean grey 0.0,
  flagged by area; empty centroid = predicted center), transcription
  tone ordinal, codepoints.
- **Residual set** = cells with area < 20 (016's covered/filled
  threshold). Expected ~16 from 016's 240/256, but the count and
  positions are printed, never asserted; every family below adapts to
  whatever count CI finds. A secondary residual>60 px set is printed
  for comparison. Each residual cell is printed with position, arm,
  predicted center, area, mean/median grey, grey rank, area rank,
  residual, tone and glyph name.
- **Family 1 — residual byte/rank scalars.** Byte sequences over the
  residual cells in 8 orders (draw asc/desc, arm A-then-B, B-then-A,
  grey-rank asc, area asc/desc, residual desc) × 19 per-cell byte
  sources (position n, index n+1, grey rank, area rank, mean/median/
  p25 grey, area mod 256, tone ordinal, first-codepoint low byte,
  codepoint count, UTF-8 length, cyclic gap to next/prev residual
  cell, residual/radius mod 256, predicted x/y divided by 8, arm
  letter A/B). Plus concatenated codepoint-low-byte and UTF-8 streams
  of the residual glyphs (first/last 32 bytes and whole-stream integer
  mod n, 3 orders), and the lexicographic subset rank of the residual
  set. Each byte sequence is expanded to exact scalar forms: big- and
  little-endian, tiled to 32 bytes, right-padded to 32, complement,
  nibble-swap, xor with the 9 significant s bytes (each in both
  endianesses).
- **Family 2 — 256-bit per-cell bit planes.** 17 bit sources over all
  256 cells (unmatched indicator, mean/median/p25 grey LSB, area LSB,
  grey/area rank LSB, pixel-LSB majority and parity per cell,
  residual/centroid-x/centroid-y/tone LSB, arm bit, and bit-plane-1
  controls for mean/median grey and area) × 4 draw orders (asc, desc,
  arm A-then-B, B-then-A), packed MSB-first and LSB-first per byte,
  then the same byte-form expansion (covers inversion/reversal).
  Plus permutation-rank scalars (Lehmer rank mod n) of the grey-rank
  and area-rank orders and their reversals.
- **Family 3 — pixel LSB-plane exact paths.** LSBs of R, G, B, A and
  luminance (plus luminance bit 1) along 8 exact 256-pixel paths
  (raster first/last 256, center row/column segments, main/anti
  diagonal at step 8, predicted cell centers asc/desc) and the
  residual-cell centers; cell-center and residual-center luminance
  byte sequences included. Same packing/form expansion.
- **Oracle check:** every unique scalar is checked both as `k`
  (x(k·G) mod n == r, z-free) and as `d` (compressed d·G == target
  pubkey) with one Jacobian multiply via `tools/oracle.py`
  (`sys.path` ../../tools). Generated/unique/invalid counts and
  hits_k/hits_d are printed; a hit prints `HIT` + count only.
- **Falsifiable structure test.** Pre-registered primary statistics:
  arm-A count (exact two-sided binomial), sel9-position overlap
  (exact hypergeometric tail; sel9 = s bytes - 1, 0-based), adjacent
  pairs and mean area rank (seeded Monte Carlo, 20,000 random
  same-size subsets of 256, two-sided empirical p). Flag rule fixed
  in code before seeing data: structure flagged iff any primary
  p < 0.01. Mean position is printed but excluded from the flag —
  radial concentration is the expected geometry artifact (inner
  glyphs crowd the coin), not channel evidence; if the residual set
  lies inside the inner 128 cells, a second Monte Carlo control
  sampling only from the inner 128 is printed so arm/adjacency/area
  effects can be judged against the artifact-matched null. Secondary
  printed stats: step-2 pairs, mean tone, cell mean-grey LSB ones
  count (exact binomial).

## Counts (CI-pending)

Exact counts are printed by `run.py` in CI (prefixes `PNG`, `PIXEL`,
`MASK`, `COIN`, `LSB`, `GEOMETRY`, `MODEL`, `REFIT`, `RESIDUAL`,
`CELL`, `FAMILY`, `CANDIDATES`, `STRUCTURE`, `SUMMARY`) and are **not
yet known** at writing time — this seat executed nothing locally, per
repo law. Design-time arithmetic (estimates, to be replaced by the CI
log): if the residual set is non-empty, generated candidates =
residual sequences 8 orders × 19 sources × 12 forms = 1,824;
concatenated streams 156; subset rank 25; cell bit planes
4 orders × 17 sources × 2 packings × 12 forms = 1,632; permutation
ranks 4; pixel LSB paths 9 paths × 6 bit sources × 24 + 24 = 1,320.
Total generated ≈ 4,961, deduplicated to an estimated ~1.5–2.5k
unique scalars (R=G=B on grey glyphs, desc/reverse forms colliding
with endian forms, and arm-pattern planes collapse heavily). Runtime
budget < 45 s: PNG decode and stride-2 assignment dominate (seat 016
proved both in CI); candidate checking is one Jacobian multiply per
unique scalar; Monte Carlo is 20k–40k small draws.

## Verdict

**Open pending CI.** Interpretation rules fixed in advance:

- `HIT` printed → a residual/LSB exact form is `k` or `d`; report to
  the owner privately, never commit or print the scalar.
- No hit + `STRUCTURE_FLAG=False` → the residual cells are
  consistent with a geometry artifact and carry no exact-form scalar
  in the families above; the residual-channel hypothesis is dead at
  stride-2 / area>=20 extraction fidelity, conditional on the refit
  reproducing 016's geometry (sign -1, ~240 covered — both printed).
- No hit + `STRUCTURE_FLAG=True` → the residual set is non-random on
  a named primary statistic; that statistic (not the scalar families)
  is the lead, and the inner-128 control decides whether it survives
  the artifact-matched null.
- Residual count far from ~16, or best sign +1, or covered cells far
  from 240 → the refit diverged from seat 016; treat all downstream
  numbers as extraction failure, not evidence about the channel.

## Next step

Integrator: run CI, paste the `MODEL`/`RESIDUAL`/`FAMILY`/
`CANDIDATES`/`STRUCTURE`/`SUMMARY` lines here. If clean-negative with
no structure flag, retire the residual channel and spend the next seat
on channels that survive Batch 03 (mirror/gaps/lengths per seat 030).
If flagged, follow the flagged statistic: e.g. arm bias → arm-restricted
residual assemblies; adjacency → gap/cluster encodings; area-rank
extremity → area-ordered reads at full resolution (stride 1) before
any scalar claim.
