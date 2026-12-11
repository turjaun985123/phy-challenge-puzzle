# Seat 085 — Per-channel colour mean streams

Status: **designed, CI-pending.** No local execution was performed
(CI-only law). Counts below are exact by construction; verdicts become
final only when CI prints them on the integrating commit. A hit prints
`HIT` + count only — never the scalar, never a raw stream, never its
construction label.

## Hypothesis

Batch 09, seat 080 ranking #5. The grey lanes are dead in every tested
reading — seat 016 killed whole-glyph mean grey vs CSV skin tone
(same-base concordance 0.493, quantile agreement 0.195 ≈ chance), seat
046 read modal/centre/median/min/max grey value streams as data
(6,993 unique, hits=0), seat 078 read the per-cell mean grey luminance
stream (21,624 generated / 10,444 unique, hits=0) — but **colour
itself was never window-read as data**. Seat 016 measured per-cell mean
RGB and mean saturation as a census only; no seat has read per-cell
R, G, B or A channel means, saturation, or hue as candidate byte
streams. Colour channels are a distinct measured quantity from every
grey lane: if the glyphs are not perfectly grey, the channel split
(or the alpha channel, or hue) is exactly where a planted byte could
hide while every luminance reading stays clean, and it is also where
an author rendering coloured-then-greyed glyphs would leave a
recoverable residue. If a quantized colour stream (or a 32-byte
window of it) is `k` or `d`, the z-free r-match / d-oracle fires.
Saturation/hue run under identical treatment so a channel-mean-only
signal cannot be confused with "any colour statistic would have done".

## Method (`run.py`, CI only, pure stdlib, deterministic)

- **Alpha + channel census printed first.** Immediately after PNG
  decode, before mask, spiral fit, or any candidate: exact
  full-resolution counters over all pixels for each channel
  (`ALPHA_CENSUS`: distinct values, mean/min/max, zero / <128 /
  128–254 / 255 counts, top-10 values; `CHANNEL_CENSUS` per R/G/B/A:
  distinct, mean/min/max, zero/255 counts, top-5) plus the exact
  count/fraction of pixels with R=G=B (big-int XOR zero-byte count
  per row). The capacity question — is alpha constant? are the glyphs
  exactly grey outside the coin? — is answered before a single scalar
  exists.
- **Extraction reused, not reinvented:** seat 016/046/078 pipeline —
  hand PNG decode (chunk walk + CRC, `zlib` inflate, SWAR unfilter,
  colour types 0/2/3/4/6, bit depths 8/16, Adam7; sha256
  cross-checked against `data/puzzle.json`; all 2048 scanlines are
  filter type 2 per 063/069, so decode takes the fast Up path),
  stride-2 foreground mask (016 rule), coin = saturated foreground,
  proven `phyllo_sqrt` family refit only (both winding signs, sign −1
  expected; 18 configs × 360 θ₀ steps, density hill-climb, centroid
  refit), sampled foreground pixels assigned to the nearest predicted
  centre (coin disc excluded, >100 px unassigned). A sign flip or
  covered cells (area ≥ 20) below 200 prints a divergence diagnostic —
  downstream numbers are then extraction-suspect, not evidence.
- **Per-cell colour quantities** over assigned foreground pixels:
  mean **R**, **G**, **B**, **A**; mean per-pixel saturation
  (max−min of RGB); saturation of the mean colour (max−min of mean
  RGB); **hue of the mean colour** (degrees, undefined at exact grey);
  mean per-pixel HSV saturation (255·(max−min)/max, integer per
  pixel). Empty cells (area 0) read raw 0.0 by stated convention
  (floor/round/hue read 0; scaled sources read 0 and are excluded
  from the min–max range) and are listed by position; low-area cells
  (< 20) keep measured values, also listed.
- **16 quantized byte sources:** each channel mean **floor**,
  **round-half-up**, and **min–max-scaled round** (range over
  nonempty cells, printed; 12 sources), plus scaled per-pixel
  saturation, scaled saturation-of-mean, hue byte
  `floor(deg·256/360) mod 256` (exact-grey cells read 0), and scaled
  HSV saturation (4 sources). Quantization variants are counted in
  the generated total below and deduplicated before any multiply.
- **Orders:** draw asc/desc (in-out / out-in, i.e. reverse), arm A
  asc/desc, arm B asc/desc, plus sel9 s-order/asc/desc (positions =
  s bytes − 1, asserted against the signature). Arm-concatenation
  orders (A+B / B+A) are deliberately omitted to keep the unique
  count bounded; that is a stated residual gap vs 046's order grid.
  Every contiguous 32-byte window in both endianesses; every sequence
  (long and sel9) also gets exact forms: as-is, tiled to 32,
  right-padded to 32, complement, nibble-swap, xor with the 9
  significant s bytes (each BE/LE), and whole-sequence integer mod n
  (BE/LE).
- **Oracle:** every unique scalar checked once with `mul_jac` as both
  `k` (`x mod n == r`, z-free) and `d` (compressed point vs target
  pubkey), in sorted order. Controls asserted/printed: header 39,
  9 significant s bytes, sel9 s-order derivation and all-arm-A,
  `mul_jac(1)` = generator, stream lengths/byte range, generated
  count and unique bound, geometry coverage + centroid residual
  median/p90/max, sel9 cells covered /9, H (community point)
  decompress/compress roundtrip on-curve.
- **Distribution/channel censuses** (printed before candidates): raw
  quantity (meanR/G/B/A, sat_px, sat_of_mean, hsv_sat_px, hue_deg)
  min/p25/median/p75/max/mean/sd, distinct values at 2dp, arm A vs
  arm B means, sel9 aggregate (n/mean/min/max — never the raw stream);
  scaled ranges; `COLOUR_CENSUS` cell counts by saturation-of-mean
  threshold (=0, <0.5, <1, <2, ≥10), hue-byte distinct count, and
  mean/mean-absolute channel differences (R−G, G−B, R−B);
  per-source distinct values, entropy bits/byte, mean/min/max,
  zero/255 counts, top-8 values; agreement counts (R↔G↔B round,
  floor↔round per channel, scaled R↔G↔B).

## Counts

Exact by construction (asserted in code): **28,832 generated**
= 16 sources × [windows (2×225 + 4×97) × 2 endianesses = 1,676
+ 9 sequences × (12 exact forms + 2 whole) = 126] = 16 × 1,802.
By family: `channel_floor`, `channel_round`, `channel_scaled` and
`sat_hue` each contribute 4 sources × 1,802 = 7,208 generated
(windows 6,704 + exact 336 + sel9 168 per family group).

Unique (the `mul_jac` count) is **≤ 15,424 by construction**, before
any floor/round/scaled overlap: every reverse-order window is a
forward window byte-reversed, so its BE/LE scalars duplicate the
forward window's LE/BE, bounding distinct window scalars per source
at (225 + 97 + 97) × 2 = 838, plus at most 126 exact-form scalars;
16 × 964 = 15,424. Deduplication happens before multiplying, so no
scalar is multiplied twice however many quantization variants or
orders generate it. Unique/invalid/hits, coverage, and all census
numbers are printed by CI (prefixes `PNG`, `ALPHA_CENSUS`,
`CHANNEL_CENSUS`, `SIG`, `PIXEL`, `MASK`, `COIN`, `GEOMETRY`,
`MODEL`, `REFIT`, `CONTROL`, `CELLS`, `DIST`, `COLOUR_CENSUS`,
`CENSUS`, `AGREE`, `FAMILY`, `CANDIDATES`, `SUMMARY`) and are **not
yet known** at writing time. `SUMMARY` prints cells covered/nonempty,
generated, unique, hits. Runtime budget < 45 s: extraction is 078's
proven cost plus one full-resolution census pass (C-loop counters
over channel slices); candidate checking is one Jacobian multiply per
unique scalar (≤ 15,424, vs 078's 10,444 unique on the same
extraction).

## Verdict

**Open pending CI.** Interpretation fixed in advance:

- `HIT` printed → a colour-channel/saturation/hue exact form or
  window is `k` or `d`; report to the owner privately, never commit
  or print the scalar or the stream.
- No hit + channel censuses show real spread (channel means with
  dozens of distinct values, R/G/B agreement well under 256/256,
  saturation-of-mean ≥ 1 in most cells) → the per-cell colour-mean
  value-sequence channel is dead in draw/arm/reverse/sel9 orders at
  stride-2 assignment fidelity, conditional on the geometry refit
  reproducing seat 016 (sign −1, covered ≈ 240–252, both printed).
  Combined with 016/046/078, per-cell pixel statistics are then
  closed as a channel in every tested reading: grey mean/modal/
  centre/median/min/max and colour channel means/saturation/hue.
- No hit + censuses show near-grey collapse (R=G=B on ~all non-coin
  pixels, channel agreement ≈ 256/256, saturation-of-mean < 0.5 in
  most cells, alpha near-constant) → weak evidence about intent,
  strong evidence about capacity: the colour split cannot carry a
  256-bit scalar in 256 cells under any direct byte reading beyond
  what the scaled sources (already in this grid) amplify, and hue in
  particular is then noise on a near-zero saturation, not a channel.
  The lane is dead by capacity, and the census numbers are the
  deliverable.
- Either way the alpha census settles a fact no seat has printed:
  whether the alpha channel has any structure at all (distinct
  values beyond {0, 255}, mid-alpha mass) or is a pure mask.

## Residual gaps and traps (stated, not hidden)

- **Alpha truncation:** per-cell meanA is over assigned foreground
  pixels only, so the foreground rule (alpha ≥ 128, plus the
  background-distance rule when it applies) truncates it; edge/
  antialiasing fraction is part of what meanA measures. The global
  `ALPHA_CENSUS` is the untruncated reference. A channel planted in
  transparent-pixel RGB, or in background pixels, is **not** tested.
- **Hue definition:** hue of the mean colour, not a circular mean of
  per-pixel hues (undefined for the near-grey pixels that dominate).
  Where saturation-of-mean is tiny, hue is quantisation noise; the
  `COLOUR_CENSUS` thresholds say how many cells that is. Hue byte
  wraps (255 adjacent to 0); scaled/rank hue forms were deliberately
  not generated, since min–max scaling destroys the wrap.
- **Quantization:** floor/round/scaled bracket the mean, but ceil,
  rank-scaled, inverted and fractional-part forms (078's grey grid)
  are not generated for colour; nor are per-channel median/modal/
  trimmed means. None is a lead unless a census shows structure
  (e.g. exactly 32/64 distinct channel-mean values, or a large
  arm A/B channel split).
- **Orders/assignment:** arm-concatenation orders (A+B / B+A),
  full-resolution (stride-1) assignment, and mean over the full cell
  box including background pixels are not tested; foreground-only
  stride-2 means are what is tested, matching 016/046/078 so the
  lanes are comparable.
- **Colour management:** values are raw PNG bytes. Seat 069 found no
  ancillary chunks (no ICC/gamma), so no colour-profile transform is
  being skipped; if CI's chunk census ever disagrees, the channel
  means are profile-relative, not absolute.
- **Coin exclusion:** the saturated coin disc is excluded by the
  016 rule; colour inside the coin is seat 064's lane, not this one,
  and coin-edge pixels assigned to inner cells would inflate their
  saturation — the sat_of_mean ≥ 10 cell count is the tell.

## Next step

Integrator: run CI, paste the `ALPHA_CENSUS` / `CHANNEL_CENSUS` /
`MODEL` / `CONTROL` / `CELLS` / `DIST` / `COLOUR_CENSUS` / `CENSUS` /
`AGREE` / `FAMILY` / `CANDIDATES` / `SUMMARY` lines here. If
clean-negative with healthy channel spread, retire the colour-mean
line with the grey line. If the censuses show a structured value set
(exactly 32/64 distinct means, a bimodal alpha, a large arm split),
that set — not the scalar families — is the lead: quantized-level /
arm-differential re-encodings become a named follow-up.
