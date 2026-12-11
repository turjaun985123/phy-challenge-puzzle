# Seat 094 — matrix transpose / anti-diagonal reads (Batch 10)

Status: written, **not locally executed** (CI-only law). Generated
counts below are exact by construction; unique / hits / elapsed are
printed by CI and must be read from the green run before any claim.

## Hypothesis

256 = 16×16 = 8×32 = 32×8. If the author laid the emojis out as a
rectangle (a natural generation or reading step for a 256-item set,
and the kind of "shuffle + rotate" reshaping the deleted 🔀🔄 post
gestures at), the scalar — `k` most plausibly (seats 001+010: author
fixed image-encoded `k` plus tiny `s`, solved for `d`), `d`
secondarily — may be a 32-byte window or block assembly of a 2-D
read of that rectangle: transpose (columns), anti-diagonals,
boustrophedon columns, or a spiral of the matrix itself.

## Method

Fills (row-major entry of draw-order rows into the rectangle):

- `draw` — 0..255; this is itself arm-interleaved (A,B,A,B,…).
- `arm_block` — all 128 arm-A rows, then all 128 arm-B rows.
- `arm_row` — rows alternate arms (row 0 = first C arm-A rows,
  row 1 = first C arm-B rows, …); every shape has an even row
  count, so each arm fills exactly half the rectangle.

Reads (each a true permutation, every cell exactly once, asserted):
`col_down`, `col_up` (transpose), `antidiag_rasc`, `antidiag_rdesc`
(r+c ascending), `boustro_down`, `boustro_up` (alternating column
direction), and 8 inward matrix spirals (4 corners × cw/ccw).
Reverse reads (columns right-to-left, anti-diagonals descending,
boustrophedon right-to-left, outward spirals) are not generated
separately: a reversed circular window read big-endian equals the
forward window read little-endian, and both byte orders are always
offered, so they are covered by symmetry.

Permutations: 3 shapes × 3 fills × 14 reads = **126**.

Byte streams (per emoji, by draw position): `low_first`
(first-codepoint low byte), `tone` (first skin-tone modifier 1–5,
0 if none), `class153` (full-equivalence class id by first
appearance, seat 005/018 normalization, 153 classes asserted), and
`allcp_low` (every codepoint low byte expanded in read order, the
full seat-003 encoding).

Families (generated counts exact by construction, asserted in code
from the construction parameters, not guessed literals):

| family | construction | generated |
|---|---|---|
| A_single_blocks | 126 perms × 3 single-byte streams × 8 disjoint 32 B blocks × BE/LE | 6,048 |
| B_allcp_blocks | 126 perms × 25 disjoint 32 B blocks of the 815-byte expanded stream × BE/LE | 6,300 |
| C_core_windows | 36 core perms (col_down, antidiag_rasc, boustro_down, spiral_tl_cw × 3 shapes × 3 fills) × {low_first, class153} × 64 circular windows (offsets 0,4,…,252) × BE/LE | 9,216 |
| **total** | | **21,564** |

Candidates are deduplicated by scalar before checking; one
`oracle.mul_jac` per unique candidate serves both roles (`k`-hit
iff `x mod n == r`, z-free; `d`-hit iff compressed point equals the
target pubkey, confirmed by `oracle.is_hit`). A hit prints `HIT`
plus the coarse family only — never the scalar, never permutation
metadata. Anchors asserted before generation: 256 rows, arms
128/128, sel9 low bytes reproduce the seat-003 headline body,
153 equivalence classes, `mul_jac(1) == G`, `is_hit(1)` false.

## Distinct from seats 026 / 034

- Seat 026 gathered at constant 1-D strides, Fibonacci/diagonal
  index steps and golden-ratio sequences, with wraparound revisits,
  on first/all-codepoint low-byte streams only. Seat 034 walked
  with cycling sel9-derived variable steps, revisiting cells,
  collect-then-step.
- Here every read is a permutation driven by 2-D rectangle
  geometry (column / anti-diagonal / spiral adjacency with boundary
  resets), over `arm_block` and `arm_row` fills neither seat used,
  and over `tone` / `class153` streams neither seat read in this
  form. Honest overlap: the 32×8 `col_down` blocks coincide with
  026's stride-8 emoji gathers, and C windows at block offsets
  coincide with A blocks; scalar dedupe absorbs both.

## Counts / verdict

- generated = 21,564 (A 6,048 + B 6,300 + C 9,216), by construction.
- unique, hits_k, hits_d, elapsed: **pending CI** — read from the
  run log; no local execution was performed.
- Verdict is conditional: if CI prints `hits=0`, matrix
  transpose / anti-diagonal / boustrophedon / spiral reads over
  these fills and streams are dead as `k` and as `d`, conditional
  on seat 002's transcription. If CI prints `HIT`, the value is
  withheld by design and recovery is a private owner re-run.

## Next

- If dead: remaining rectangle variants are column-major *fills*
  (entry by columns, read by rows — the inverse permutations),
  4×64 / 64×4 / 2×128 shapes, Hilbert-curve order, and windows at
  every offset (not just step 4) for the full 126 permutations on
  `low_first` — each a separate bounded seat, only if the batch
  ranking still favours reshaping reads over other channels.
- Transcription truth remains the standing caveat for every
  negative here, as for seats 013/026/034.
