# Seat 069 — PNG scanline filter-type and IDAT byte streams

Status: **designed, CI-pending.** No local execution was performed
(CI-only law). Counts below are exact by construction (formulas,
instantiated at 2048 scanlines); the filter distribution, chunk
inventory and verdict become final only when CI prints them on the
integrating commit. A hit prints `HIT` + family only — never the
scalar, never an offset into a public stream (an offset would
reconstruct the scalar), never a WIF.

Labels: **[PROVEN]** CI-checked in this repo or PNG/zlib spec ·
**[CLAIM]** author/community statement · **[INFERENCE]** follows
from labelled premises.

## Hypothesis

Seat 060 ranked this ninth of Batch 07, weakest prior stated
honestly: the encoder's per-row filter choices are an
author-toolchain artifact no seat has read as a channel, and the
IDAT compressed bytes have only been touched at structured file
offsets. If the author hid `k` (or `d`) in the container rather
than the pixels — e.g. by forcing filter types per row, or by
padding/arranging IDAT chunking — then a window or exact form of
the filter-type stream (2048 values, each 0–4) or of the IDAT
stream is the scalar, checkable z-free as `k`
(`x(k·G) mod n == r`) and as `d` (target pubkey) with one
`mul_jac` per unique candidate **[PROVEN oracle, ANALYSIS.md]**.
A clean negative closes the container-stream reading at the
bounded fidelity below; the census additionally fingerprints the
encoder (filter heuristic shape, chunking, zlib header), which is
the deliverable even if hits=0.

## Why the dead list does not already kill it

- Seat 010 inventoried chunks (headers only) and checked
  structured-offset windows plus head windows of the first 20
  chunks and any text-chunk payload. It never decompressed IDAT,
  never extracted filter bytes, and never read IDAT windows past
  chunk heads. Overlap with this seat is limited to some
  chunk-boundary/exact windows; end/offset boundary forms, chunks
  past the first 20, strided/reversed/little-endian IDAT windows
  and the entire filter stream are new.
- Seats 016/031/046 decoded pixels. Seat 016's unfilter counted
  filter types internally, but no seat printed the distribution
  or read the filter sequence as data; pixel/grey/residual
  channels are different streams from the encoder's filter
  choices.
- Seat 036 gated font/toolchain models analytically, no signal,
  and derived zero candidates; it read no container bytes.
- Transcription-conditional deaths (Batches 01–06) do not apply:
  this seat needs no transcription, so it is immune to the
  97%-transcription uncertainty **[CLAIM]**.

## Method (`run.py`, CI only, pure stdlib, deterministic)

- **Parse:** read `assets/puzzle.png`; assert sha256 against
  `data/puzzle.json`, PNG signature, every chunk CRC, IHDR first,
  2048×2048 dimensions, compression/filter methods 0. Print the
  full chunk inventory (type counts; every non-IDAT chunk with
  offset/length), trailing bytes after IEND, IHDR fields, and IDAT
  chunk count/total/min/median/max. Colour type, bit depth,
  interlace and the inventory itself are printed, never asserted —
  they are what CI reveals.
- **Inflate + filter extraction:** concatenate IDAT payloads,
  `zlib.decompressobj`; assert end-of-stream reached and inflated
  length exactly equals the IHDR-implied length, computed with
  general rowbytes (`ceil(width · channels · bit_depth / 8)`) and
  Adam7 pass geometry, so the extraction is correct whether or
  not the file is interlaced. For a non-interlaced file this is
  2048 scanlines; interlaced, the stream is the 5632 pass-order
  scanline filter bytes and every formula below scales with the
  printed scanline count. Assert every filter byte ∈ 0..4
  **[PROVEN, PNG spec]**. Print channels, bits/pixel, rowbytes,
  pass list, inflated/expected lengths, zlib unused bytes,
  compression ratio, zlib CMF/FLG decode (CM, CINFO, FCHECK,
  FDICT, FLEVEL) and the Adler-32 tail vs Adler-32 of the
  inflated data. No unfiltering is needed — filter bytes sit at
  known stride in the inflated stream — so this seat is cheaper
  and less error-prone than a pixel decode.
- **Census (printed, not asserted):** filter distribution over
  types 0–4 (counts and percent), distinct types, Shannon
  entropy bits/row, first row of each type, run count / longest
  run / mean run length, full 5×5 transition matrix, same-type
  fraction at lags 1/8/256, distribution per 256-row block,
  dominant type fraction and absent types. Interpretation rule
  fixed in advance: a skewed distribution is *expected* under
  adaptive encoder filter heuristics (e.g. libpng-style per-row
  choice), so skew alone is not channel evidence and no
  uniform-null p-value is computed — that null would be wrong.
  The census is an encoder fingerprint; only a hit, or a
  distribution no standard heuristic produces (e.g. exactly
  balanced types, or a type absent that the pixel content would
  force), would reopen the channel reading, and the latter would
  need a re-encode comparison seat to establish.
- **Oracle:** every unique candidate (global dedup, value mod n,
  zero skipped) gets one `mul_jac`, checked as `k` and as `d`.
  Anchors asserted: header 39, 9 significant `s` bytes all odd,
  sel9 = 11, 41, 43, 91, 137, 161, 171, 177, 217,
  `mul_jac(1)` == generator.

## Candidate families and counts

`n` = scanline count (2048 non-interlaced), `L` = IDAT total
bytes, `C` = IDAT chunk count. Generated counts are asserted in
code against these formulas; unique counts and hits are printed
by CI. Little-endian windows of the filter stream are covered by
the reversed-stream windows, so they are not generated twice.

| Family | Construction | Generated (formula) | At n=2048 |
|---|---|---|---|
| `filter_window` | every 32-byte window of raw filter bytes | n−31 | 2,017 |
| `filter_window_rev` | every window of reversed stream (= little-endian forms) | n−31 | 2,017 |
| `filter_packed3_msb_window` | 3-bit MSB-first packing of filter values, every window | ceil(3n/8)−31 | 737 |
| `filter_packed3_lsb_window_s4` | 3-bit LSB-first packing, windows stride 4 | floor((ceil(3n/8)−32)/4)+1 | 185 |
| `filter_plane_window_s8` | 5 indicator planes (type t) + 3 bit planes, windows stride 8 | 8·(floor((ceil(n/8)−32)/8)+1) | 232 |
| `filter_diff_window_s8` | successive differences mod 5, windows stride 8 | floor((n−33)/8)+1 | 252 |
| `filter_ascii_window_s16` | filter value + 48 (`'0'`..`'4'`), windows stride 16 | floor((n−32)/16)+1 | 127 |
| `filter_rle_window_capped` | run-length pairs (type, run capped 255), windows at stride chosen so ≤256 | ≤256, exact printed | ≤256 |
| `filter_sel_window` | windows starting at s−1, s, 8(s−1) for the 9 s bytes | 27 | 27 |
| `filter_exact` | 26 blobs × 4 forms (big, little, complement, nibble-swap): head/mid/tail of raw, packed-MSB, packed-LSB; head/tail of all 8 planes; type-count vector tiled; sel9-row filter values (rows s−1 and s) tiled | 104 | 104 |
| `filter_whole` | whole-stream integers mod n: raw, reversed, packed MSB/LSB, diff, 8 planes | 13 | 13 |
| `idat_window_strided` | 32-byte windows at ≤1024 evenly spread offsets over IDAT | min(1024, L−31) | ≤1,024 |
| `idat_window_rev_strided` | same over reversed IDAT, ≤256 offsets | min(256, L−31) | ≤256 |
| `idat_window_le_subset` | little-endian forms of the first ≤256 strided windows | ≤256 | ≤256 |
| `idat_boundary` | ≤128 evenly chosen IDAT chunks × windows at chunk start, end−32, start−16, end−16 (IDAT-stream coordinates, in-range only) | ≤512, exact printed | ≤512 |
| `idat_exact` | 9 blobs × 4 forms: head/mid/tail, zlib header tiled, Adler tail tiled, chunk-length stream head/tail, chunk-offset stream head/tail (4-byte BE entries, tiled if short) | 36 | 36 |
| `idat_sel_offsets` | windows at (s·scale) mod (L−31), s = 9 s bytes, scale ∈ {1, 8, 64, 512, 4096} | 45 | 45 |
| `combined_exact` | filter⊕IDAT head/tail/packed/plane XORs and 16+16 concatenations, big-endian | 8 | 8 |

Total generated **≤ 8,104** at n=2048 (asserted ≤ 20,000 in code
so an interlaced file, n=5632, cannot trip the budget assert;
that case generates ≤ ~18.1k and is still bounded). Runtime:
one inflate of the IDAT stream, CRCs, and one `mul_jac` per
unique candidate (≤ generated) — well under the 45 s seat limit
by comparison with seat 013's ~10.7k multiplies. Exit 0 on a
clean negative.

## Verdict rules (fixed in advance)

- `HIT` printed → a filter/IDAT stream form is `k` or `d`;
  report to the owner privately, never commit or print the
  scalar or its offset. If it is `k`, `d` still needs exact `z`
  (the open signed-bytes fork, ANALYSIS.md) unless the hit is
  also `d`.
- No hit → filter-type stream and bounded IDAT windows/exact
  forms are dead as scalar channels at this fidelity,
  transcription-independently. The census stands as the encoder
  fingerprint for any future toolchain seat.
- Any anchor/CRC/sha256/inflated-length assert firing → the
  container does not match the recorded artifact or the spec
  assumptions; treat downstream numbers as extraction failure,
  not evidence. (Asserts cover only proven/spec facts, so a
  firing assert is itself a finding.)
- A filter distribution with an absent type or near-balance is
  *not* by itself a lead (see census rule); it only justifies a
  re-encode comparison, named below.

## Residual not covered

- Exhaustive IDAT windows (L−31 multiplies): grinding, not
  structure; excluded by the bounded law and the 4 ms constraint
  **[CLAIM]**. Same for exhaustive windows over the inflated
  filtered-pixel byte stream, which is a different channel
  (filtered bytes, not filter choices or compressed bytes).
- Per-row combinations (filter byte + first pixel bytes of the
  row), filter choices conditioned on row content, and
  re-encoding the decoded pixels under named encoders/levels to
  diff filter choices and IDAT bytes against the artifact — the
  proper encoder-fingerprint test, and the only way a census
  anomaly could become evidence. Needs a pixel decode (seat 016
  route exists) plus encoder models; a separate seat if the
  census looks anomalous.
- Ancillary-chunk payloads beyond inventory (this seat prints
  every non-IDAT chunk's type/offset/length; seat 010 already
  window-checked text-chunk payloads), PLTE/tRNS contents if
  present, and trailing bytes after IEND beyond their count.
- Compressed-stream internals: DEFLATE block boundaries, dynamic
  Huffman tables, match/literal choices. A payload hidden at
  that layer would survive this seat; it would also require the
  author to hand-craft DEFLATE, a much stronger claim than
  filter/chunk arrangement.

## Next step

Integrator: run CI, paste the `ihdr` / `idat_chunks` /
`filter_census` / `family=` / `total_generated` lines here. If
clean-negative with an ordinary heuristic-shaped distribution,
retire the container-stream channel and let seat 070 record it
in the Batch 08 ranking. If the census is anomalous (absent
type, near-balance, single-type dominance), the follow-up is
the re-encode comparison named above — not more windows.
