# Seat 046 — Modal/centre grey stream

Status: **designed, CI-pending.** No local execution was performed
(CI-only law). Counts below are exact by construction; verdicts become
final only when CI prints them on the integrating commit. A hit prints
`HIT` + count only — never the scalar, never a raw stream, never its
construction label.

## Hypothesis

Seat 040's Batch 05 ranking #6. The grey line so far is dead only as a
*tone proxy*: seat 016 killed whole-glyph mean grey vs CSV skin tone
(same-base concordance 0.493, quantile agreement 0.195 ≈ chance) and
seat 029 killed grey-histogram shape vs tone (pre-registered gate
`no_signal`). Seat 031 killed the PNG residual/LSB channel; its only
centre-pixel test was the draw-ascending centre-luminance sequence
under 12 exact byte forms. Nobody has read a per-cell grey **value
sequence** as the data channel itself: the modal (most frequent) grey
of each glyph — the value an author rendering grey emojis with a
deliberate per-cell grey level would most plausibly plant — or the
centre-pixel grey, as a byte stream in draw/arm/sel9 order. If either
stream (or a 32-byte window of it) is `k` or `d`, the z-free r-match /
d-oracle fires. Median/min/max streams run as controls under identical
treatment, so a primary-only signal cannot be confused with "any grey
statistic would have done".

## Method (`run.py`, CI only, pure stdlib, deterministic)

- **Extraction reused, not reinvented:** seat 016/031 pipeline copied —
  hand PNG decode (chunk walk + CRC, `zlib` inflate, SWAR unfilter,
  colour types 0/2/3/4/6, bit depths 8/16, Adam7; sha256 cross-checked
  against `data/puzzle.json`), stride-2 foreground mask (016 rule),
  coin = saturated foreground, proven `phyllo_sqrt` family refit only
  (both winding signs, sign −1 expected; 18 configs × 360 θ₀ steps,
  density hill-climb, centroid refit), sampled foreground pixels
  assigned to the nearest predicted centre (coin disc excluded,
  >100 px unassigned). A sign flip or covered cells (area ≥ 20)
  below 200 prints a divergence diagnostic — downstream numbers are
  then extraction-suspect, not evidence.
- **Per-cell grey values** from an exact 256-bin Rec.709 luminance
  histogram over assigned foreground pixels (this seat's addition;
  016/031 used 32 bins): **modal grey** tie-low and tie-high (both
  streams kept, tie-cell count and modal share printed), **median**
  (lower), **min**, **max** as controls. Empty cells (area 0) take
  sentinel 0 for histogram statistics and are listed by position.
  **Centre-pixel grey** at the predicted centre and at the measured
  centroid, full-resolution pixels, raw luminance regardless of
  alpha/saturation (both counted in the census).
- **Streams and orders:** 7 sources (primary: modal_lo, modal_hi,
  centre_pred, centre_centroid; controls: median, min_grey, max_grey)
  × 8 long orders (draw asc/desc, arm A-then-B, B-then-A, arm A
  asc/desc, arm B asc/desc) × every contiguous 32-byte window, both
  endianesses; plus 3 sel9 orders (s-order, ascending, descending;
  positions = s bytes − 1, asserted against the signature) per source.
  Every sequence (long and sel9) also gets exact forms: as-is, tiled
  to 32, right-padded to 32, complement, nibble-swap, xor with the 9
  significant s bytes (each BE/LE), and whole-sequence integer mod n
  (BE/LE). Overlap with seat 031 is exactly one cell of this grid:
  centre_pred draw-asc exact forms.
- **Oracle:** every unique scalar checked once with `mul_jac` as both
  `k` (`x mod n == r`, z-free) and `d` (compressed point vs target
  pubkey). Controls asserted: header 39, 9 significant s bytes, sel9
  s-order derivation, `mul_jac(1)` = generator, stream lengths/byte
  range, generated count.
- **Grey census** (printed before candidates): per source distinct
  values, entropy bits/byte, mean/min/max, zero/255 counts, top-8
  values; global assigned-foreground grey histogram top-10; modal
  tie cells, mean/min modal share; centre alpha/saturation counts and
  centre/modal/median agreement counts. Raw streams are never printed
  (a stream could in principle be the key).

## Counts

Exact by construction (asserted in code): **19,110 generated**
= 7 sources × [windows (4×225 + 4×97) × 2 endianesses = 2,576
+ 11 sequences × (12 exact forms + 2 whole) = 154] = 7 × 2,730.
Unique/invalid/hits and all census numbers are printed by CI
(prefixes `PNG`, `PIXEL`, `MASK`, `COIN`, `GEOMETRY`, `MODEL`,
`REFIT`, `CELLS`, `MODAL`, `CENTRE`, `CENSUS`, `FAMILY`,
`CANDIDATES`, `SUMMARY`) and are **not yet known** at writing time.
Runtime budget < 45 s: extraction is seat 031's proven cost; candidate
checking is one Jacobian multiply per unique scalar (≤19,110, dedup
across sources/orders/endianesses — min/max/modal streams are expected
to collapse heavily if their censuses are low-entropy).

## Verdict

**Open pending CI.** Interpretation fixed in advance:

- `HIT` printed → a modal/centre (or control) grey exact form/window
  is `k` or `d`; report to the owner privately, never commit or print
  the scalar or the stream.
- No hit + primary censuses show real entropy (distinct values in the
  dozens+, entropy ≳ 4 bits/byte) → the modal/centre value-sequence
  channel is dead in draw/arm/sel9 orders at stride-2 assignment
  fidelity, conditional on the geometry refit reproducing seat 016
  (sign −1, covered ≈ 240–252, both printed). Combined with 016/029/
  031, per-cell grey statistics are then closed as a channel in every
  tested reading: mean, shape, residual/LSB, modal, centre, median,
  min, max.
- No hit + primary censuses are near-constant (e.g. modal grey takes
  a handful of values, entropy ≲ 2 bits/byte) → the negative is weak
  evidence about intent but strong evidence about capacity: a stream
  that low-entropy cannot carry a 256-bit scalar in 256 cells under
  any direct byte reading, so the channel is dead by capacity, and
  only a rank/quantile re-encoding (a different seat) could revive it.
- Control-only structure (e.g. min/max entropy ≫ modal entropy) is
  reported as census fact, not a lead, unless it hits.

## Next step

Integrator: run CI, paste the `MODEL`/`CELLS`/`MODAL`/`CENTRE`/
`CENSUS`/`FAMILY`/`CANDIDATES`/`SUMMARY` lines here. If clean-negative
with healthy entropy, retire the grey-value line and spend the seat on
040's surviving ranks (transcription ground truth, arm-pair relations,
metadata channels). If the census shows a surprisingly structured
modal value set (e.g. exactly 32 or 64 distinct values, or modal
shares near 1), that set — not the scalar families — is the lead:
quantized-level re-encodings become a named follow-up.
