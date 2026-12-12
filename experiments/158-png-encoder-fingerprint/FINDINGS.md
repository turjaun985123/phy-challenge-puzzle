# Seat 158 — PNG encoder fingerprint re-encode test

Status: **designed, CI-pending.** No local execution was performed
(CI-only law; write + grep only). Counts below are exact by
construction; every census number and the fingerprint verdict
become final only when CI prints them on the integrating commit.
A hit prints `HIT` + family + role only — never the scalar, never
a WIF. Puzzle state entering this seat: unsolved, key hits 0.

Labels: **[PROVEN]** CI-checked in this repo or PNG/zlib spec ·
**[CLAIM]** author/community statement · **[INFERENCE]** follows
from labelled premises.

## Hypothesis

Seat 150 ranked this eighth of Batch 16, on the route seat 069
named as its own residual: *"re-encoding the decoded pixels under
named encoders/levels to diff filter choices and IDAT bytes
against the artifact — the proper encoder-fingerprint test."*
Seat 069's census is fingerprint only **[PROVEN, ANALYSIS.md]**:
IHDR 2048×2048 RGBA8 non-interlaced; chunks = IHDR + 412 IDAT +
IEND only, no ancillary chunks; every one of 2048 scanlines uses
filter type 2 (Up), entropy 0; its bounded filter/IDAT window
families (7,844 generated / 2,140 unique) are dead as scalar
channels. Seat 036's toolchain gate was analytic, no signal, zero
candidates. What has never been tested is whether any standard
encoder parameterization *reproduces* this container from the
decoded pixels. Three questions, measurement-first:

1. **Filter policy.** Is constant-Up what an adaptive per-row
   heuristic (MSAD / minimum-sum / entropy over all five filter
   types) would choose on these pixels, or is it a forced-filter
   writer? The excess score of the actual choice over the
   per-row optimum, and adaptive agreement counts, quantify this.
   **[INFERENCE]** Prior, stated honestly: forced-Up is expected —
   an adaptive heuristic choosing Up on literally every row,
   including row 0 where Up degenerates to None, would be
   surprising — but the seat measures it instead of assuming it.
2. **DEFLATE stream.** Does stdlib zlib, at any level 0–9,
   strategy (default/FILTERED/HUFFMAN_ONLY/RLE/FIXED), memLevel
   8/9, or named flush cadence, reproduce the actual IDAT
   concatenated stream byte-for-byte from the actual filtered
   scanlines? An exact match identifies the encoder's parameter
   equivalence class; the zlib header census (CMF/FLG, CINFO,
   FLEVEL, FDICT) and per-model length/diff/prefix metrics bound
   how close the grid gets if none matches.
3. **Chunking.** Is the 412-chunk IDAT size sequence reproduced
   by a fixed-size split of the compressed stream or by a
   flush-cadence writer emitting each flush output as one chunk?
   Chunking mismatch alone is writer buffering, not a channel
   (069 already window-checked chunk-length forms, dead).

This seat is transcription-independent: it reads no emoji rows,
so the transcription-truth conditional (131/142) does not apply.

## Method (`run.py`, CI only, pure stdlib, deterministic)

- **Anchors asserted (proven only):** header 39; `s` significant
  bytes `5b890b292ba1abd9b1`, all odd, sel9 = {11, 41, 43, 91,
  137, 161, 171, 177, 217}; `mul_jac(1) == G`; R = (r, even y)
  and Q target decompress roundtrips (for the gated c role).
  Synthetic controls asserted: SWAR Avg/Paeth predictors vs naive
  loops on deterministic rows with 0/255 edges at bpp 1/3/4,
  filter→unfilter roundtrip for all five filter types (including
  zero-prev first row), MSAD/unsigned/entropy scores on known
  rows, stream-diff prefix/suffix/diff on known strings, chunk
  split arithmetic, zlib header decode, and the gate predicate on
  its boundary cases (diff 0/64/65, length-equal or not).
- **Parse + census (printed, verified, not brittle-asserted):**
  sha256 vs `data/puzzle.json`, PNG signature, every chunk CRC,
  IHDR first, dimensions vs `puzzle.json`, compression/filter
  methods 0 are asserted **[PROVEN/spec]**; the 069 structure
  (IHDR + 412 IDAT + IEND) is *verified and printed* as
  `structure_matches_069`, not asserted, and the decode is
  general over colour type / bit depth / Adam7 interlace, all
  printed from the file. Printed census: chunk type counts, every
  non-IDAT chunk, trailing bytes after IEND, IHDR fields, IDAT
  chunk count/total/min/median/max, distinct sizes, size gcd,
  all-but-last-equal, top sizes, first/last sizes, size-sequence
  sha256, zlib header fields + first 16 bytes, inflated vs
  IHDR-implied length, unused bytes after the zlib stream,
  Adler-32 tail check (asserted, spec), filter distribution /
  distinct / first filter / constant-filter / all-Up match.
  A preset-dictionary (FDICT) stream would print
  `decode_blocked_fdict` and stop at generated=0 rather than
  crash — bounded scope, stated in advance.
- **Decode:** stdlib inflate + unfilter (SWAR bytewise rows after
  seat 016; Avg/Paeth via 16-bit-lane predictors, asserted
  against naive loops on synthetic rows and on sampled actual
  rows — first 8 and every 256th — before their output is
  trusted). The actual-filter stream rebuilt from decoded pixels
  is asserted byte-identical to the inflated stream: the
  re-encode input is proven, not assumed.
- **Filter policies (8, each compressed at zlib level 6, default
  strategy, memLevel 8, wbits 15):** `fixed0`–`fixed4` forced
  filter per row; `adaptive_msad` (minimum sum of absolute signed
  filtered bytes — the libpng-style heuristic),
  `adaptive_minsum` (minimum unsigned byte sum),
  `adaptive_entropy` (minimum order-0 entropy bits/byte), each
  choosing per row over all five types, ties to the lowest type.
  Per policy printed: filter distribution, agreement with actual
  rows, total MSAD/unsigned/entropy scores; plus the actual
  choice's totals and its excess over the per-row optimum
  (rows worse than best, total excess, per score).
- **DEFLATE grid on the actual-filter stream:** levels 0–9;
  strategies FILTERED / HUFFMAN_ONLY / RLE / FIXED at level 6;
  memLevel 9 at level 6; streaming flush models at level 6
  (`Z_SYNC_FLUSH` every 1/8/32 scanlines, `Z_FULL_FLUSH` every
  32). Identical parameterizations are deduplicated by stream
  hash (e.g. `actual_filter_z6` reuses `policy_fixed2_z6` iff the
  actual filters are constant-2). Per model printed: length and
  length diff, zlib header bytes + FLEVEL, exact-match flag,
  differing bytes in overlap, common prefix/suffix lengths,
  Adler-tail equality, first 8 bytes. At most 27 compressions
  of the ~16.8 MB inflated stream (8 policy + ≤10 level +
  4 strategy + 1 memLevel + 4 flush); elapsed printed per phase
  against the 45 s seat budget, never asserted.
- **Chunking models:** fixed-size IDAT splits of the actual
  compressed stream at 1024/2048/4096/4088/8192/16384/32768/
  65536 bytes (4088 included because 412 chunks over the known
  file size puts the mean chunk near it — arithmetic, printed
  either way) and each flush model's nonempty output-piece size
  sequence; each compared to the actual IDAT size sequence for
  chunk count and exact sequence equality.

## Scalar gate (pre-registered)

`residual_channel_gate` fires **iff** either:

- **(a)** bytes exist that no encoder model explains: trailing
  bytes after IEND, unused bytes after the zlib stream, or an
  ancillary chunk; or
- **(b)** a model whose filter stream is exactly the actual
  inflated stream reproduces the actual compressed *length* with
  **1–64 differing bytes** — a bounded DEFLATE residual.

Explicit non-fires, fixed in advance: an **exact** compressed
match (0 differing bytes) — the encoder is reproduced, there is
no residual channel; a **large** divergence or length mismatch —
encoder-implementation noise (different zlib/miniz/libdeflate
version, or parameters outside the grid), not a bounded channel;
**chunk-boundary mismatch alone** — writer buffering, and seat
069's chunk-length forms are already dead. If the gate fires,
the residual blob (trailing + unused + ancillary payloads +
near-exact XOR-diff bytes, in that order) yields exactly **6**
candidate forms — tile32, sha256, head32-padded, each big- and
little-endian — oracle-checked as k (`x(k·G) mod n == r`), d
(target pubkey) and c (`c·R == Q`), one `mul_jac` pair per
unique candidate. Otherwise **generated=0, hits=0** by
construction. Expected: the gate does not fire — entering facts
already exclude (a) **[PROVEN, 069]**, and (b) requires a
near-exact DEFLATE coincidence no prior seat suggests.

## Verdict rules (fixed in advance)

Printed as `fingerprint_verdict`, exactly one of:

- `EXACT_ZLIB_REPRODUCED_BY_<models>` — a named parameterization
  reproduces the compressed stream byte-for-byte. The encoder's
  parameter equivalence class is identified (not a brand: any
  encoder emitting that stream is indistinguishable); the
  chunking census then decides whether writer buffering is also
  reproduced. Container channel closed unless the gate fired.
- `FORCED_FILTER_<f>_DEFLATE_NOT_REPRODUCED_IN_GRID` — actual
  filters constant (`<f>` printed; 2 on entering facts), every
  adaptive policy disagrees on ≥1 row,
  no exact DEFLATE match: a forced-Up writer whose DEFLATE
  implementation/parameters sit outside the stdlib-zlib grid
  (another implementation or version, or ungridded parameters).
  The filter census + excess scores are the fingerprint; this is
  a toolchain fact about the author, not a scalar channel.
- `ADAPTIVE_FILTER_MATCH_DEFLATE_NOT_REPRODUCED_IN_GRID` — an
  adaptive policy reproduces every filter choice but DEFLATE
  still diverges: heuristic identified, compressor outside grid.
- `NO_MODEL_MATCHES_FILTER_OR_DEFLATE` — none of the above; the
  census stands and the encoder model space needs a named new
  hypothesis before any further container seat.

Any anchor/CRC/sha256/inflated-length/roundtrip assert firing →
the container does not match the recorded artifact or the spec
assumptions; treat downstream numbers as extraction failure, not
evidence. (Asserts cover only proven/spec facts, so a firing
assert is itself a finding.)

## Residual not covered

- Non-zlib DEFLATE implementations (miniz/miniz_oxide, libdeflate,
  zopfli, Go `compress/flate`, browser Skia) and zlib versions
  other than the CI runtime's (printed): stdlib-only law bounds
  this seat to parameterizations of the CI zlib. A no-match
  verdict therefore bounds, but does not identify, the author's
  encoder; naming a specific external encoder would need its own
  seat with a stated reproduction route, not more grid points.
- Ungridded zlib parameters: wbits < 15 (the printed CINFO
  bounds the window the author used), memLevel < 8, flush
  cadences other than 1/8/32 rows, `Z_PARTIAL_FLUSH`/`Z_BLOCK`,
  preset dictionaries beyond the FDICT stop above.
- Filter heuristics beyond the three named (weighted MSAD,
  libpng's exact heuristic variants, per-channel or
  palette-aware rules) and encoders that change colour type /
  bit depth before filtering — the re-encode preserves the
  actual IHDR format, since the artifact's format is the thing
  being fingerprinted.
- DEFLATE internals of the actual stream (block boundaries,
  Huffman tables, match choices) beyond header/length/diff
  census, and exhaustive IDAT windows — grinding, excluded by
  the bounded law and already dead at 069's fidelity.

## Next step

Integrator: run CI, paste the `structure_matches_069` /
`idat_chunks` / `zlib_header` / `filter_census` /
`actual_filter_scores` / `policy=` / `model=` / `chunk_model=` /
`exact_models` / `gate=` / `generated=` / `fingerprint_verdict`
lines here. If exact-reproduced, record the encoder parameter
class in ANALYSIS.md and retire the container lane. If
forced-filter with DEFLATE outside the grid, record the
fingerprint (constant-Up + excess scores + header + chunking
shape) as author-toolchain evidence for seat 160's synthesis and
do not re-grid: a successor container seat needs a named
external-encoder hypothesis or a fired gate, per seat 150's
no-grinding-without-signal rule. If the gate fires, the 6
residual candidates are already oracle-checked in the same run;
report any `HIT` to the owner privately, never commit the
scalar.

Keyword-kwarg trap grep over `run.py`: clean (verified by grep
before delivery; no local execution, not even parse). No
f-strings in `run.py`.
