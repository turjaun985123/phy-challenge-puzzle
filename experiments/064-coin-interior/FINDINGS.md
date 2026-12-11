# Seat 064 — Coin-interior pixel channel: findings

Status: **designed, CI-pending.** No local execution was performed
(CI-only law). Counts below are exact by construction except where
they depend on the derived coin geometry (then the formula and the
bound are exact, and CI prints the values). Verdicts become final
only when CI prints them on the integrating commit. A hit prints
`HIT` + count only — never the scalar, never a raw stream, never
its construction label.

## Hypothesis

Seat 060 ranked this fourth in Batch 07. The coin is
UNASSIGNED_STRICT in the role table (seats 040/050/060: one of
4/15 elements with no assigned role), and every prior pixel seat
excluded the coin disc: seat 024 excluded it from glyph cells,
029 from tone histograms, 031 from the PNG residual channel, 046
from modal/centre grey. The coin interior is therefore the one
image region never read as data. Hypothesis: if the coin carries
the hidden quantity (`k`, most plausibly, under pipeline P1's
"`k` elsewhere" clause — or `d`), it does so in a form a solver
could extract by measuring the disc: radial/angular sector means,
colour-quantized cell bytes, or per-channel LSB planes in scan
order. Each stream is tested as exact 32-byte forms and as
32-byte windows against both oracles (`k`: `x(k·G) mod n == r`,
z-free; `d`: compressed point vs target pubkey). A clean negative
retires the coin completely as a data channel in these forms and
lets the role table mark it decoration with evidence; a
structured census without a hit reopens the role question but
proves nothing by itself (a rendered gold coin is structured
whether or not it encodes anything).

## Method (`run.py`, CI only, pure stdlib, deterministic)

- **PNG decode by hand** (seat-016 route, copied): chunk walk with
  CRC check, `zlib` inflate, SWAR unfilter for Sub/Up, per-byte
  Average/Paeth, colour types 0/2/3/4/6, bit depths 8/16 (16 keeps
  high bytes, so an LSB read would then be bit 8 — `bit_depth` is
  printed), Adam7. SHA-256 and dimensions are asserted against
  `data/puzzle.json` (proven anchors, not geometry guesses).
- **Coin location, derived from pixels, never asserted:**
  saturated pixels (alpha ≥ 128 and channel spread > 40; glyphs
  are greyscale, the coin is gold — seats 016/024/031/046) are
  found on a stride-4 scan of the whole image, then re-scanned at
  full resolution inside the rough bounding box expanded by 20 px
  (stride 2 if that box exceeds 900×900, bounding the scan even
  if stray saturated pixels widen it; the stride is printed).
  Primary centre = centre of the full-resolution saturated
  bounding box; primary radius `R` = mean of its half-width and
  half-height. Bounding-box geometry is primary because interior
  shading (coin symbol, highlights, dark outline) biases the
  saturated centroid and area radius but not the saturated
  extent. Cross-checks printed: rough bbox and median, a stricter
  spread > 70 bbox/centroid/area-radius (seat 024's threshold),
  bbox aspect, fill ratio `saturated_area / (πR²)`, centroid
  offset from bbox centre (absolute and as a fraction of `R`),
  area-radius as a fraction of `R`, and the saturated fraction in
  twelve 0.1R radial bands out to 1.2R. If saturation isolates
  fewer than 20 rough / 100 refined pixels, or `R < 16`, the run
  prints a diagnostic and exits 0 with hits=0 — no guessed coin
  geometry is asserted anywhere. **Interior = `r ≤ 0.98R`** (rim
  and anti-aliasing excluded); no pixel outside the interior
  contributes a candidate byte.
- **Sector-mean streams (24):** grids (rings × sectors) =
  8×32, 16×16, 32×8, equal-width rings over the interior radius,
  equal angle sectors from +x counter-clockwise
  (`atan2(-(y-cy), x-cx)`, image y down). Cell value = rounded
  mean over full-resolution interior pixels in the cell, channels
  luminance (Rec.709), saturation (channel spread), R, B; orders
  ring-major (inner→outer) and angle-major. 256 bytes each.
  Empty cells (possible in innermost rings) take the rounded
  mean of their ring's non-empty cells; empty counts and cell
  pixel-count range are printed per grid.
- **Colour-quantized streams (3):** Cartesian cell-mean colour
  over the disc bounding square `[cx-R, cx+R]²`, keeping cells
  whose centre lies inside the interior, in scan order
  (top→bottom, left→right): 32×32 grid quantized to 3-3-2 bits
  and to 2-2-2 bits, 16×16 grid quantized to 3-3-2. Kept-cell
  count (the stream length) depends on derived geometry and is
  printed; kept-but-empty cells take the global interior mean
  colour and are counted.
- **LSB-plane streams (11):** bit 0 of each channel over interior
  pixels in scan order — R, G, B, A row-major packed MSB-first
  and LSB-first (final partial byte zero-padded), plus R, G, B
  column-major MSB-first. A full disc packs to thousands of
  bytes per plane, so windows are taken at a deterministic
  stride that caps each stream at 256 windows (row) / 128
  (column), pre-registered here; the first/last exact cores and
  the whole-stream integer still cover both ends and the whole
  plane. Bit-1 and bit-2 ones-fractions are printed as controls
  but generate no candidates.
- **Exact forms + windows (every stream):** first-32 and last-32
  cores, each as-is, complemented, nibble-swapped, XORed with
  the 9 significant `s` bytes cycled, and reversed, big- and
  little-endian (20), plus the whole-stream integer mod `n` in
  both endiannesses (2) = **22 generated per stream**. Sector and
  colour streams additionally get every contiguous 32-byte
  window in both endiannesses; LSB streams get the capped
  strided windows above, both endiannesses.
- **Census, structured vs noise-like (printed before
  candidates):** geometry cross-checks above; interior pixel
  count, inner-0.85R count, disc-area fraction, distinct RGBA
  colours, distinct alpha values, grey (spread ≤ 8) and
  saturated fractions, per-channel mean/min/max and bit-0/1/2
  ones-fractions, top-5 colours and top share; 16-ring and
  16-sector luminance-mean and saturated-fraction profiles with
  counts; per-stream length/distinct/entropy/mean/min/max/
  top-share for all 38 streams; 16×16 luminance sector adjacency
  (mean |adjacent-sector difference| vs mean |opposite-sector
  difference|); per-plane LSB ones-fraction and run count vs the
  iid expectation at the same ones-fraction. Interpretation,
  fixed in advance: flat gold areas, gradients and a coin symbol
  make low entropy, long LSB runs, biased ones-fractions and
  smooth sector means the *natural* expectation — that census
  shape is structured-but-rendered, not encoding evidence.
  Noise-like would be near-8-bit packed entropy, ones-fraction
  ≈ 0.5, runs ratio ≈ 1, and adjacency ratio ≈ 1; that shape in
  bit 0 *but not* in the bit-1/bit-2 controls would be the
  anomaly worth a follow-up seat. Only an oracle hit is proof.
- **Oracle and controls:** every unique scalar checked once with
  `mul_jac` as both `k` and `d`. Asserted controls only:
  header 39, 9 significant `s` bytes, `mul_jac(1)` = generator,
  PNG SHA-256/dimensions vs `data/puzzle.json`, stream count 38
  and sector length 256 by construction, byte range, generated
  accounting and its bound. Raw streams are never printed (a
  stream could in principle be the key).

## Counts

Generated candidates, by construction (asserted in code;
unique/invalid/hits printed by CI):

| Family | Construction | Generated |
|---|---|---:|
| `sector_window` | 24 streams × 225 windows × 2 endian | 10,800 |
| `sector_exact` | 24 × 22 | 528 |
| `colour_window` | 2 cart32 streams (≤1,024 cells) + 1 cart16 (≤256): windows × 2 endian; exact value geometry-dependent, printed | ≤ 4,422 |
| `colour_exact` | 3 × 22 | 66 |
| `lsb_window` | 8 row streams × ≤256 + 3 column × ≤128 windows, × 2 endian | ≤ 4,864 |
| `lsb_exact` | 11 × 22 | 242 |
| **Total** | asserted `attempts ≤ 20,922` | **≤ 20,922** |

Typical size if the disc fills its bounding square as a disc
should: cart32 keeps ≈ π·0.98²/4 × 1,024 ≈ 773 cells and cart16
≈ 193, giving ≈ 19.8k generated — the same scale as seat 046's
19,110. One Jacobian multiply per unique scalar; PNG decode and
the bounded pixel passes are seat 016/046's proven cost. Budget
< 45 s; elapsed is printed. Prefixes: `SIG`, `PNG`, `COIN`,
`INTERIOR`, `PROFILE`, `SECTOR`, `CENSUS`, `COLOUR`, `FAMILY`,
`CANDIDATES`, `SUMMARY`.

## Verdict

**Open pending CI** (no local execution, per law). Interpretation
rules, fixed in advance:

- `HIT` printed → a coin-interior sector/colour/LSB form or
  window is `k` or `d`; the coin is assigned, P1's "`k`
  elsewhere" is located (or `d` is direct), and extraction of
  the other quantity becomes the programme (for `k`, exact `z`
  is still owed — seat 067's lane). The scalar is never printed;
  recovery is the owner's, from this seat's construction grid.
- Clean negative + rendered-looking census (smooth profiles,
  adjacency ratio ≪ 1, LSB structure matched by bit-1/bit-2
  controls) → coin interior is dead as a data channel in sector-
  mean, colour-quantized and LSB-plane forms; the coin joins the
  headline/date/cracking-face set as decoration-or-pointer with
  direct evidence, and seat 070's role table should say so.
- Clean negative + anomalous census (bit-0 noise-like against
  structured bit-1/bit-2 controls, or a radial/angular profile
  feature no rendering explains) → the tested forms are dead but
  the coin is not retired; the anomaly names the follow-up
  (e.g. every LSB window uncapped, or the anomalous band/sector
  read at full resolution).
- Geometry diagnostic (coin not isolated, aspect/fill/centroid
  cross-checks wildly off, radial saturation profile not
  disc-like) → downstream numbers are extraction-suspect, not a
  coin verdict; fix location first, do not claim the negative.

Residual not covered by a negative, named so no future seat
over-claims this closure: centroid-centred or area-radius disc
variants (only bbox geometry is primary; cross-checks bound how
far they could differ); the rim/outline annulus `0.98R < r`
(excluded by design); G-channel sector means (R, B, luminance,
saturation only — colour streams do read G); bit planes above 0
as candidates; every contiguous LSB window (capped strided
subset + exact cores + whole plane only); other angle origins,
equal-area rings, or Cartesian grid alignments; the coin
symbol's shape/OCR as a glyph; 16-bit-depth LSBs if `bit_depth`
prints 16.

## Next

- If negative with a rendered census: no further coin seat is
  justified without a new pointer; seat 070 marks the coin
  retired-as-data and the unassigned set stands at headline
  sentence / date / cracking face (coin removed from it by
  evidence, not by assignment).
- If the census is anomalous: one bounded follow-up on the
  anomaly only (uncapped LSB windows of the anomalous plane, or
  full-resolution read of the anomalous band), pre-registered
  the same way.
- Either way the `z` fork (seat 067) remains the highest-value
  independent lane: even a `k` found here needs exact signed
  bytes to reach `d`.

## Traps avoided

- No local execution, build, or test (CI-only law); counts are by
  construction and the generated bound is asserted, not measured.
- No asserted coin geometry: centre/radius are derived from
  saturated pixels by the stated bbox method, cross-checked four
  ways, and failure is a printed diagnostic with exit 0 — the
  seat cannot go red, or silently test the wrong disc, on a
  guessed centre.
- Keyword-argument trap: no keyword-argument-named-like-a-keyword
  anywhere in `run.py` (the Batch 04/06 SyntaxError class);
  no f-strings, no base64 in `run.py`.
- Hitting scalar, raw streams, and construction labels are never
  printed; family counts are aggregate generated/unique only.
- Candidate volume is capped by construction (LSB window caps,
  fixed grids) so the seat stays inside the ~45 s budget
  regardless of the derived disc size; the refinement scan is
  likewise stride-bounded if the rough saturated box is huge.
- Interior-only discipline: pixels outside `r ≤ 0.98R` feed no
  candidate stream, so this seat cannot accidentally re-test
  glyph/emoji channels already dead in seats 016–060.
