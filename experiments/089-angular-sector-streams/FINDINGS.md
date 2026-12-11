# Seat 089 — Angular sector and turn-index streams

Status: **designed, CI-pending.** No local execution was performed
(CI-only law). Generated counts below are exact by construction and
asserted in `run.py`; unique counts, oracle muls, census values and
hits become final only when CI prints them on the integrating
commit. A hit prints `HIT` + family only — never the scalar, never
a WIF, never the candidate bytes.

Labels: **[PROVEN]** CI-checked in this repo or arithmetic ·
**[CLAIM]** author/community statement · **[INFERENCE]** follows
from labelled premises.

## Hypothesis

Seat 080 ranked this seat ninth in Batch 09: *"089 — Angular sector
and turn-index streams. Per-row angular sector (8 and 16 sectors)
and spiral turn index from measured centroids as byte streams in
draw/arm order, windows counted, sector census printed.
Falsifiable: census plus counted set. Survives: 060/074 (074
conditional) read formula coordinates, 063 centroid residuals, 004
fitted the spiral geometry; coarse sector/turn quantization of
measured positions was never read as a channel."* This seat executes
that lane, widened to 32 sectors, combined sector+turn bytes,
reverse orders, BE/LE windows and exact forms, and to three
position sources so the measured reading is checked against both
formula readings.

The signed text's pointer is "spacestamps … carefully measuring"
**[CLAIM, signed text]**, and the spiral is a phyllotaxis
construction **[PROVEN, seat 016: sqrt spiral, sign=-1, 240/256
cells covered, spearman(n, radius)=0.9978]**. If the author script
placed glyphs by polar coordinates and the scalar hides in the
coarse polar quantization — which compass sector each glyph sits in,
and which turn of the spiral it is on — then a per-cell sector/turn
byte stream in draw or arm order is where it would live. That
quantization is robust to glyph shape, skin-tone reading and exact
centroid placement in a way the dead finer channels were not: a
centroid would have to cross a sector boundary (45°/22.5°/11.25°
wide at 8/16/32 sectors) to change a byte.

Why the dead list does not already kill it:

- Seat 004 tested angle/radius byte generators
  (floor(frac(n·φ)·256) and kin) over 17 selected index sequences —
  fine angle quantization of the *formula*, never coarse sectors of
  *measured* positions, and never a turn index.
- Seats 060/074 quantized formula Cartesian coordinates at byte and
  16-bit scale **[PROVEN dead, ANALYSIS.md]** — a different quantity
  from polar sector/turn, and with no measured positions at all.
- Seat 063 quantized measured centroid *residuals* against the
  fitted spiral **[PROVEN dead]** — deviations from the spiral, not
  the absolute sector/turn of each cell. A channel carried by the
  absolute coarse position is invisible there, because the refit
  absorbs the global spiral and residuals are centred near zero.
- Seat 016 fitted the geometry and read per-cell grey; it never
  read sector or turn as data.

## Method (`run.py`, CI only, pure stdlib, deterministic)

**Position sources (3).** Cell `i` is 0-based draw order (position
`i+1`; even `i` = arm A, odd `i` = arm B, asserted against the
transcription).

- `measured` — stdlib PNG decode by the seat 016/063 route (chunk
  walk with CRC verification, sha256 asserted against
  `data/puzzle.json`, `zlib` inflate, SWAR unfilter for Sub/Up and
  per-byte Average/Paeth, stride-2 sampled rows retained),
  foreground mask and coin centre by the 016/063 rules, sqrt-spiral
  fit (18 stage-1 configs, sign +1 kept as a printed control, winner
  by density score, never asserted), nearest-centre assignment
  (coin disc excluded, >100 px unassigned, exact 3×3 bucket
  search), centroid refit, one reassignment. The measured angle is
  atan2 of the cell centroid about the fitted centre. Cells below
  the seat 016 area threshold (area < 20 sampled px) have no
  measured centroid: they **fall back to the fitted centre** for
  that cell, their 1-based positions are printed, and **no
  filled-cell count is asserted** — missing cells are graceful, not
  fatal. If the whole foreground is too small to fit (<1000 sampled
  px), measured/fitted sources are skipped with a printed
  diagnostic and the pure formula source still runs.
- `fitted` — the fitted spiral centres themselves: formula
  positions carrying the measured centre/rotation/scale/p1, i.e.
  the author's placement formula as recovered from pixels.
- `pure` — seat 060 formula positions: cell `i` at angle
  `-(i+1)·golden angle` (sign -1 **[PROVEN, seat 016]**), disc
  radius sqrt((i+1)/256). Only angle and turn are read, so the
  radius mode is inert here.

**Sector and turn.** Sector_S = floor(frac(angle/2π)·S) for
S ∈ {8, 16, 32}, angle = atan2(dy, dx) in image coordinates — the
generation angle of a script placing x = cx + r·cos t,
y = cy + r·sin t **[INFERENCE: author-script shape]**. Turn index,
with α = golden angle/2π = 1/phi² ≈ 0.381966 turns per cell:
`fitted` turn = floor(α·i); `pure` turn = floor(α·(i+1));
`measured` turn is radius-derived — invert
r = rmax·scale·sqrt((i+p1)/(255+p1)) on the measured centroid
radius to i_est, clamp i_est to [0, 255] (clamp count printed),
turn = floor(α·i_est); missing cells take the fitted turn. Turn
range is therefore 0..97, one byte.

**Combined sector+turn bytes.** pack_turn_S =
((turn mod (256/S)) << log2 S) | sector_S for S ∈ {8, 16, 32}
(turn in the high bits, sector in the low bits), plus
pack_sector_16 = (sector_16 << 4) | (turn mod 16). Also a
sector_16/turn interleaved stream, 2 bytes per cell, cell-aligned
windows.

**Orders, windows, exact forms.** Orders: draw, arm A, arm B, and
each reversed. Every 32-byte window of every stream is a candidate
(cell-aligned starts for the interleaved stream). Forward windows
are read big- and little-endian; reversed-order windows are read
big-endian only, because a reversed window read little-endian is
exactly the forward window read big-endian and reversed big-endian
is exactly forward little-endian **[PROVEN, arithmetic]** — every
distinct BE/LE/reverse value is generated, none twice by that
symmetry. Exact 32-byte forms per source (56): sel9 tilings of
sector_16 / turn / combined_16 (9 bytes) and of sector_16+turn
interleaved at sel9 (18 bytes), each tiled to 32 and read BE/LE
(8); arm-concatenated (A-then-B, B-then-A) first/last forms of
sector_16 and combined_16, BE/LE (16); stride-8 selections
(32 cells exactly) at offsets 0..7 of sector_16 and combined_16,
BE/LE (32).

**Sector census (printed, never asserted).** Per source and S:
sector counts, distinct sectors present, min/max count; sector_16
counts split by arm; turn min/max/distinct/max frequency; sel9
sector_16/turn/combined_16 values. Cross-source agreement:
measured-vs-fitted and pure-vs-fitted sector agreement at each S
and turn agreement, each as agree/256. Filled/missing cell census
with missing positions, measured-turn clamp count, fitted model
parameters and centroid RMS before/after refit. The census is the
interpretation aid: measured-vs-fitted agreement near 256/256 at
8/16 sectors would show the coarse quantization is stable under
glyph-shape centroid offsets; low agreement at 32 sectors would
bound how much of that stream is boundary noise.

**Oracle check.** Every unique candidate (global dedup, value 0
mod n skipped) gets exactly one `oracle.mul_jac`, checked as k
(`x mod n == r`, z-free, covers k and -k) and as d (compressed
point == target pubkey). Exit 0 on a clean negative.

**Anchors asserted (proven only):** header 39; s 9 significant
bytes, all odd, distinct, sorted = 11, 41, 43, 91, 137, 161, 171,
177, 217; transcription 256 rows, arms 128/128, even 0-based cells
all arm A and odd all arm B, sel9 all arm A, sel9 codepoint low
bytes == H body byte-for-byte, H on-curve; `mul_jac(1)` ==
generator; ANALYSIS.md anchors for the seat 016 geometry result,
the seat 063 centroid lane and the seat 074 coordinate lane; seat
080 FINDINGS anchors for this seat's ranking text. No coverage,
filled-count, sector-count or agreement value is asserted.

## Counts (exact by construction; CI prints realised unique/hits)

Per single-byte stream: forward starts 225 (draw) + 97 + 97 (arms)
= 419, read BE+LE = 838; reversed starts 419 read BE = 419; total
**1,257** generated, at most 838 unique by the BE/LE/reverse
symmetry. Interleaved (cell-aligned): forward starts 241 + 113 +
113 = 467 read BE+LE = 934; reversed 467 read BE; total **1,401**
generated, at most 934 unique.

| Family (per source) | Streams | Generated |
|---|---|---|
| `<source>_sector` | sector 8/16/32 | 3 × 1,257 = 3,771 |
| `<source>_turn` | turn index | 1,257 |
| `<source>_combined` | pack_turn 8/16/32 + pack_sector_16 | 4 × 1,257 = 5,028 |
| `<source>_interleave` | sector_16/turn interleaved | 1,401 |
| `<source>_exact` | sel9 tilings + arm-concat + stride-8 | 56 |
| **Per source** | | **11,513** |
| **Total, 3 sources** | measured + fitted + pure | **34,539** |

Generated counts are asserted per family and in total (total =
11,513 × sources run; 3 normally, 1 only if the foreground
diagnostic fires). Unique count is at most 7,694 per source
(8 single-byte streams × 838 + 934 + 56) and at most 23,082
overall **[PROVEN, arithmetic]**; realised unique will print well
below that, because sector/turn streams are low-entropy (sector
bytes < 32, turn bytes monotone) and measured/fitted streams agree
wherever no centroid crosses a sector boundary. Oracle muls =
unique candidates actually multiplied. Runtime shape: PNG
decode/fit is the same code path seats 016/063 ran in CI; oracle
work is bounded by the unique count above, in the range seats
063/074 already ran inside the seat budget. Elapsed time is
printed at every stage.

## Verdict (CI-pending)

- **Hit (any family):** the channel is found at coarse polar
  quantization; the family name identifies source and stream class
  only. Scalar is never printed; integrator handles recovery under
  the standing law (never commit a hitting WIF/privkey).
- **hits=0 (expected):** angular sector (8/16/32) and turn-index
  streams are dead as specified — measured-centroid, fitted-formula
  and pure-formula positions; sector, turn, packed combined and
  interleaved bytes; draw/arm/reverse orders; BE/LE windows plus
  the exact forms above. Combined with seats 004/060/063/074, the
  "carefully measuring" pointer would then have no surviving
  coordinate reading at fine Cartesian, residual, or coarse polar
  quantization. The printed census still stands as the measured
  sector/turn distribution and cross-source agreement record.
- **Low filled count or wrong-sign fit winner:** if filled cells
  come back far below the seat 016 shape (240/256) or sign +1 wins
  stage 1, the measurement pipeline has diverged from 016/063 and
  the measured-source results are not interpretable until the
  divergence is explained; fitted/pure results and the census
  prints remain readable. The run still exits 0 — no count is
  asserted precisely so this failure mode is visible, not fatal.

Until CI prints on the integrating commit, the verdict is
**unverified**, not negative.

## Residual (not covered, must not be claimed closed)

- Math-orientation sectors, atan2(-dy, dx) (mirror reading), and
  half-sector phase (sectors centred on the axes, +0.5 offset).
  Image-coordinate generation angle at phase 0 is the tested form.
- Other combined bytes: pack_sector at 8/32 sectors, sum/xor/
  product of sector and turn, sector+turn as a 16-bit integer
  beyond the interleaved stream, turn modulo other bases.
- Sentinel encoding of missing cells (e.g. byte 255) instead of
  fitted-centre fallback; windows spanning missing cells test the
  fallback convention, not a measurement. Their positions print.
- Arm-local turn index (turn counted within arm A/B alone),
  turn from draw index for the measured source (tested only via
  fitted/pure), and radius-derived turn under other p1/scale fits.
- Unaligned interleaved windows (odd byte offsets, turn-first
  starts), arm-concatenated windows beyond first/last exact forms,
  and windows over the complementary 247 positions.
- Pure-formula variants: sign +1 (mirror; excluded because seat
  016 proved sign -1 from pixels), theta0 rotation offsets other
  than the fitted one, n = 0..255 pure indexing (the fitted source
  carries the 0-based form), unit-radius mode (inert for angle/
  turn as defined here).
- Sector/turn of bbox corners or glyph anchors rather than ink
  centroids; centroid sector can differ from anchor sector near
  boundaries, which the agreement census bounds but does not
  eliminate.

## Traps avoided

Keyword-argument trap (the SyntaxError family that killed seats in
Batches 004/008): no keyword argument in `run.py` uses a Python
keyword as its name. No f-strings and no base64 module use in
`run.py`; trap grep over both files (word-boundary f-string pattern
and the keyword-argument pattern) is clean, verified by grep before
delivery — grep only, nothing was executed locally. No shared-file
edits, no commits by this seat; only
`experiments/089-angular-sector-streams/run.py` and this file were
written. Seat 016/063 decode/fit/assignment method is reused in
substance, read not edited; seat 060's formula definitions are
reimplemented for the pure source.
