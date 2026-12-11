# Seat 065 (Batch 07) — Headline/date numbers as extraction parameters

Status: **designed, CI-pending.** No local execution was performed
(CI-only law). The grid below was fixed in this file before any CI
run, as seat 060 required for this lane ("grid must be
pre-registered in the seat's FINDINGS before CI, or it is
grinding"). Counts are exact by construction; the verdict becomes
final only when CI prints it on the integrating commit. A hit
prints `HIT` + family only — never the scalar, never the
parameters that would reconstruct it, never a WIF.

Labels: **[PROVEN]** CI-checked in this repo or arithmetic ·
**[CLAIM]** author/community statement · **[INFERENCE]** follows
from labelled premises.

## Hypothesis

The headline market sentence and the date are two of the four
elements still `UNASSIGNED_STRICT` after Batch 06 (seats
040/050/060) **[PROVEN, ANALYSIS.md]**. Seat 040 tested them as
byte pads and scalar constants and closed that role. The surviving
repair seat 060 ranked fifth for Batch 07 is different: the
numbers in the headline/date are *parameters* — start, step,
count, rotation — of the proven low-byte extraction (seat 003:
codepoint low bytes, modifiers load-bearing, sel9 body = the
inside-out point body byte-for-byte **[PROVEN]**). The scalar is
`k` most plausibly (seats 001/010 construction algebra: author
fixed image-encoded `k` + tiny `s`, solved for `d`, so candidate
`k` is verifiable z-free via `x(k·G) mod n == r`), `d`
secondarily; every candidate is checked in both roles with one
`oracle.mul_jac`.

## Number provenance (as actually in PUZZLE.md)

| Number | Source in PUZZLE.md | Provenance |
|---|---|---|
| 2026, 06, 05 | signed text `The kTimesG 2026/06/05` | signed headline/date |
| 2022 | signed text `worst weekly fall since 2022` | signed headline |
| 17 | separator of 17 `=` before the headline | signed text; count proven at seats 040/060 |
| 2 | signed text `purely P2P version` | signed text, secondary |
| 256 | `256 grey emojis in a spiral` | image section; also 256 bits = 32 bytes |
| 19, 15, 46 | first post `2026-06-05 19:15:46` | post metadata, **not** signed text — secondary, used only because PUZZLE.md prints it |

`run.py` asserts each source string is present in PUZZLE.md, so a
parameter cannot silently come from outside the artifact. The
leading zeros of 06/05 are lost in integer parameters (6, 5) and
preserved only in the digit-walk family, where 0 is a literal
zero step.

## Pre-registered grid (fixed before results)

Streams, draw order, codepoint low bytes with modifiers included:
`full_first` (first codepoint per emoji, 256 bytes),
`armA_first` (128), `full_all` (every codepoint, 815),
`armA_all` (416) — lengths are the seat 026 census **[PROVEN]**,
asserted in code. Arm A is included alongside full because all 9
`s` bytes are odd, so every s-selected emoji sits on arm A
(seat 020 fingerprint) **[PROVEN]**; arm B is excluded by design
(residual below).

**Family `param_grid`** — full cross product, no pruning, no
post-hoc levels:

- starts (raw, taken mod stream length):
  5, 6, 15, 17, 19, 46, 256, 2022, 2026 — 9 levels, asserted
  pairwise distinct mod every stream length;
- steps (raw): 2, 5, 6, 15, 17, 19, 46 — 7 levels, each taken
  with both signs (forward/backward walk);
- counts (bytes picked, wrapping): 17 (separator), 32
  (256 bits), 46 (seconds) — 3 levels;
- rotations: bit-rotate-left of the picked integer within
  `8·count` bits by 0 (labelled no-rotation control level, not a
  headline number), 5, 6, 17, 46 — 5 levels; scalar is the
  rotated value mod `n`.

Picks are collect-then-step: byte `i` is at
`(start + sign·step·i) mod stream_length`, read big-endian.
Generated: 4 × 9 × 7 × 2 × 3 × 5 = **7,560**.

**Family `digit_walk`** — the date/headline digits themselves as
a cycling variable-step sequence, collect-then-step, 32 bytes
picked, big-endian:

- digit sequences: `20260605`, `2022`, `0605`, `191546` — 4;
- offset +0 (literal digits; a 0 step repeats the current byte)
  or +1 (no stall, seat 034 precedent) — 2;
- same 4 streams, same 9 starts, both signs;
- rotations 0 and 17 bits within 256 bits — 2.

Generated: 4 × 9 × 2 × 4 × 2 × 2 = **1,152**.

**Grid size, total: 8,712 generated**, asserted in code before
the loops run, with a hard oracle-mul cap of 9,000 (unique
scalars ≤ generated; seat 013 ran ~10.7k muls inside the seat
budget, so this leg is bounded well under ~45 s). Global dedup
by scalar; zero scalars skipped and counted; one `mul_jac` per
unique candidate, checked as both `k` and `d`. Controls asserted:
header 39; `s` bytes all odd and distinct; sel9 positions
11, 41, 43, 91, 137, 161, 171, 177, 217, all arm A; sel9 low
bytes == H body byte-for-byte; H on-curve; `mul_jac(1)` ==
generator; arms 128/128; stream lengths; start distinctness;
PUZZLE.md provenance strings; seat 060 ranking line present.
Any control failure invalidates the run.

## Why this is not already dead

- Seat 040: headline/date as pads/constants — a different role
  from extraction parameters; that death does not touch this grid.
- Seat 013: contiguous 32-byte windows/rotations — no step,
  count, or bit-rotation dimension.
- Seat 026: constant strides 2–9 at emoji-boundary/residue/sel9
  starts, diagonal steps {13, 21, 34, 55, 89, 144, 233, 98, 159,
  137, 91, 65}, count fixed at 32, no rotation. Steps 15, 17, 19,
  46, starts 256/2022/2026 mod stream length, counts 17/46, and
  bit rotations are outside it.
- Seat 023: arm-A strides {2,3,4,5,7,8,9,11,13,15} at starts
  {0, 1, sel9 anchors}, byte rotations of folded bases — not
  headline starts, not bit rotation, not full streams.
- Seat 034: variable-step walks from sel9-derived step sequences
  at all starts — digit sequences from the date/headline are a
  different step source, at headline starts only.

Honest overlap: the sub-grid with count 32, rotation 0, forward
sign, and step 2/5/6 partly re-checks candidates seats 023/026
already killed (roughly 1–2% of the grid, depending on start
alignment). That overlap is the price of a clean full cross
product with a no-rotation control level; it is not claimed as
new. The new content is the conjunction: headline start ×
headline step × headline count × headline bit-rotation, plus the
digit walks.

## Verdict (CI-pending)

Expected: `anchor_ok=True`, `grid_total=8712`,
`param_grid generated=7560`, `digit_walk generated=1152`,
`total_unique<=8712`, `oracle_muls=total_unique`, exit 0, and
either `hits=0` — excluding every candidate in the grid above as
both `k` and `d`, conditional on seat 002's transcription, and
retiring the headline/date-as-parameters repair in this bounded
form — or `HIT` (value and parameters withheld; a `k`-hit then
needs exact `z` to extract `d = (s·k − z)/r mod n`, tying into
the signed-text seats). A negative does **not** touch:
little-endian reads; 1-based start offsets (`start_raw − 1`);
byte rotation instead of bit rotation; arm-B or last-codepoint
streams; 256/2022/2026 as step or rotation; count 256 bytes;
step-then-collect phase; rotations by 19; or any reading
defeated by a transcription error in the picked positions
(~97% recoloring claim **[CLAIM]**). Those residuals are named
here so no future seat claims this grid closed more than it did;
expanding into them would need its own pre-registered grid, not
a silent extension of this one.

## Next step

1. Read CI output: per-family generated/unique/hits,
   `skipped_zero`, `elapsed` seconds.
2. If negative: headline/date join the coin-interior lane
   (seat 064) as the last bounded repairs to the falsified
   strict "no useless information" claim; if 064 also closes
   negative, retire the claim as rhetoric (seat 060
   recommendation) and stop spending seat budget on
   element-role hunting for the market sentence/date.
3. If `HIT`: owner-only private report per law; nothing about
   the value or its parameters goes in this file or the CI log.

Keyword-kwarg trap grep and f-string grep over `run.py` and this
file: clean (verified by grep before delivery, no local
execution). No hashing anywhere in the construction, consistent
with the signed tail "no loose ends, no hashing" **[CLAIM]**.
