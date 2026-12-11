# Seat 026 (Batch 03) — strided / non-contiguous reads

## Hypothesis

The scalar — `k` most plausibly (seats 001+010: author fixed
image-encoded `k` + tiny `s`, solved for `d`), `d` secondarily — is a
**non-contiguous** read of the proven low-byte encoding (seat 003:
codepoint low bytes, modifiers load-bearing, 9 `s`-selected emojis
reproduce the inside-out point byte-for-byte). Seat 013 closed every
contiguous 32-byte window/rotation of full/arm streams; seat 014
closed the complementary-247 stream under shuffle/rotate, including
stride-9/32 gathers **on that complement only**. Neither touched
strided reads of the full or per-arm streams. Arm A gets emphasis
throughout: all 9 `s`-bytes are odd (seat 020 fingerprint, p=2⁻⁹ if
uniform), so every `s`-selected emoji sits on arm A. A strided read
is also the natural completion of the phyllotaxis geometry (seat
004/016): constant angular step = constant index step, and
golden-ratio step sequences are the fractional/modular reading of
the spiral. Bit-planes are the other exact fit: bit *b* of each of
the 256 first-codepoint low bytes is exactly 256 bits = 32 bytes.

## Method (`run.py`, deterministic, pure stdlib, no network)

Source: `experiments/002-emoji-transcription/transcription.csv`
(256 rows, arms 128/128 alternating, asserted; seat-003 headline
body re-derived and its match printed, not asserted). Six streams:
`first_cp` (first-codepoint low byte per emoji: full 256, armA 128,
armB 128) and `all_cp` (low byte of every codepoint: full 815,
armA 416, armB 399). Every candidate is 32 bytes, assembled
big-endian and little-endian where stated (little-endian of a
forward read equals big-endian of the backward/out-in read of the
same positions, so both directions are covered and reversed streams
would be redundant), reduced mod `n`, globally deduplicated, and
checked with **one `oracle.mul_jac` per unique scalar in both
roles**: as `k` (`x mod n == r`, z-free) and as `d` (compressed
point equals target pubkey, the `oracle.is_hit` predicate, with
affine `is_hit` confirming any `d`-hit). Controls assert `mul_jac`
agrees with affine `mul` on scalars 1–3. A hit prints `HIT` +
counts only — never the scalar or the family/start/step metadata
that would reconstruct it. Exit 0 on a clean negative.

Families:

- **F1 codepoint-strided** (primary): every 2nd/3rd/…/9th codepoint
  low byte of the `all_cp` full/armA/armB streams, circular gather
  of 32 bytes starting at **every emoji boundary** (512 boundaries),
  both byte orders.
- **F2 emoji-strided**: every 2nd…9th emoji of the `first_cp`
  full/armA/armB streams, residue starts `0..stride-1` plus the 9
  `s`-byte starts, circular, both byte orders.
- **F3 diagonal spiral**: constant index step 13, 21, 34, 55, 89,
  144, 233 (Fibonacci), 98, 159 (best denominator-256 turn steps,
  seat 004), 137, 91, 65; structured starts
  {0,1,2,9,32,127,128,255} on `first_cp`, boundary starts
  {0,1,8,32,127,128,255} on `all_cp`; both byte orders.
- **F4 golden-ratio steps**: 10 index generators × 6 streams ×
  offsets {0,1} × both byte orders — Beatty `floor(j·φ)`,
  `ceil(j·φ)`, `floor(j·φ²)`, fractional reads
  `floor(frac(j·α)·L)` (α = 1/φ², golden-angle turn),
  `floor(frac(j·φ)·L)`, reverse-α, cumulative Fibonacci steps
  (repeating 1…34 and growing), alternating 34/55 and 89/144 steps.
- **F5 prime-index**: windows of 32 consecutive primes as indices
  (16 windows, all 6 streams; plus 1-based prime positions on
  `first_cp` full/armA), and prime steps 11/13 from starts
  {0,1,9,32} on all 6 streams.
- **F6 bit-planes**: all 8 bit-planes of the 256 `first_cp` low
  bytes (MSB/LSB packing, inverted, byte-reversed); armA/armB
  planes tiled ×2; A+B and B+A plane concatenations; A/B
  bit-interleaved planes; planes of the first/last 256 `all_cp`
  codepoints.
- **F7 nibble streams**: high-nibble-only and low-nibble-only
  packed streams — every wrapping 32-byte window on full,
  structured starts {0,1,9,32} on arms — plus strided gathers
  (stride 3,5,7,9,11,13, residue starts, 64 nibbles packed) over
  the interleaved hi/lo nibble stream. (Seat 014's nibble-*swap*
  at 13 offsets on the complement is a different construction and
  is not repeated.)

## Counts (exact by construction, asserted in code; CI prints realised unique/hits)

| Family | Generated |
|---|---:|
| F1 codepoint-strided (512 boundaries × 8 strides × 2 orders) | 8,192 |
| F2 emoji-strided (3 streams × Σ_{s=2..9}(s+9) starts × 2) | 696 |
| F3 diagonal (3×12×8×2 first_cp + 3×12×7×2 all_cp) | 1,080 |
| F4 golden (10 generators × 6 streams × 2 offsets × 2) | 240 |
| F5 prime (16×6×2 + 16×2×2 + 6×2×4×2) | 352 |
| F6 bit-plane (64 full + 64 arm-tiled + 64 A±B + 32 all_cp + 32 interleaved) | 256 |
| F7 nibble (512 full windows + 64 arm + 96 strided) | 672 |
| **Total generated** | **11,488** |

Unique scalars ≤ 11,488 after global dedup (duplicates across
families, e.g. diagonal step 137 ≡ 9 on a 128-arm, are counted as
generated, checked once). Oracle muls = unique + 3 controls,
**hard cap 12,000 asserted before the loop** — seat 013's budget,
keeping this CI leg well under ~45 s at pure-Python Jacobian speed.
CI prints per-stream lengths, per-family generated/new-unique,
total generated/unique, skipped-zero, muls, attempts,
hits_k/hits_d/hits, elapsed seconds.

## Verdict

**UNVERIFIED until CI runs this exact file** (no local execution,
per law). Expected: `control_ok=True`,
`headline_body_match=True`, `generated=11488`, `unique<=11488`,
`oracle_muls<=11491`, and either `hits=0` — excluding every
codepoint-strided (2–9, any emoji-boundary start), emoji-strided,
diagonal, golden-step, prime-index, bit-plane and nibble-stream
read above as both `k` and `d`, conditional on seat 002's
transcription — or `HIT` (value withheld; a `k`-hit then needs
exact `z` to extract `d = (s·k − z)/r mod n`). A negative does
**not** touch: strided reads starting mid-emoji in `all_cp`,
emoji-strided reads at arbitrary starts beyond residue/`s`-byte
starts, strides ≥10 other than the diagonal/prime steps listed,
bit-planes of equivalence-normalised codepoints, or any reading
defeated by a transcription error in the sampled positions
(~97% recoloring claim).

## Next step

1. Read CI output: `headline_body_match`, per-family
   generated/new-unique, `unique`, `hits=`, `elapsed_s`.
2. If negative: the cheap completions are (a) F1 with mid-emoji
   (every codepoint) starts, budgeted by dropping F3/F7 breadth;
   (b) emoji-strided at all starts on armA only (128 starts × 8
   strides × 2 = 2,048); (c) bit-planes over tone/equivalence
   streams (seat 018 lane). Otherwise strided reads join contiguous
   windows as closed, and Batch 03's sel9-transform / arm-A
   assembly / glyph re-identification seats carry the weight.
3. If `HIT`: owner-only private report per law; nothing about the
   value or its location goes in this file or the CI log.
