# Seat 071 — Consecutive codepoint delta streams (Batch 08)

Status: **designed, CI-pending.** No local execution was performed
(CI-only law). Counts below are exact by construction; the verdict
becomes final only when CI prints it on the integrating commit.
A hit prints `HIT` + family only — never the scalar, never a WIF,
never stream/offset metadata that would reconstruct it.

Labels: **[PROVEN]** CI-checked in this repo or arithmetic ·
**[CLAIM]** author/community statement · **[INFERENCE]** follows
from labelled premises.

## Hypothesis

The nonce `k` (or, secondarily, `d`) is a contiguous 32-byte read
of a **differentially encoded** codepoint stream: per-row values
differenced consecutively, in draw or arm order. Differential
encoding is a natural reading of the signed text's "modular
values" **[INFERENCE]**, and the lane is genuinely untested:
seat 009 listed codepoint sums/differences as explicitly not
covered **[PROVEN, seat 009 FINDINGS]**; seat 013 read low-byte
*values*, seat 037 byte-length gaps, seat 039 sorted-set gaps —
draw-order consecutive differences were never read **[PROVEN,
ANALYSIS.md]**. Seat 070 ranked this first for Batch 08.

Construction order background is unchanged: author fixed `k` +
chose tiny `s` + fixed text, solved for `d` **[INFERENCE, seats
001/010]**, so candidates are checked as `k` z-free via
`x(k·G) mod n == r` and as `d` via the target pubkey, one
`mul_jac` serving both.

## Method

Value sequences (bytes, from `experiments/002-*/transcription.csv`):

- Per-row values: first-codepoint low byte, last-codepoint low
  byte, codepoint-sum low byte.
- Flattened: all-codepoint low bytes concatenated in row order.
  Lengths full/armA/armB = 815/416/399 **[PROVEN, seat 013
  census]**, re-asserted as anchors in `run.py`.

Orders: full (256), arm A (128), arm B (128), and exact sequence
reversals of each. Delta modes: forward difference mod 256
(per-row + flattened) and absolute difference (per-row only).
Each delta stream is built non-cyclic (length m−1) and cyclic
(length m, wrap delta last→first). Per stream: every 32-byte
window (wrap-around starts for cyclic streams) plus whole-stream
exact forms, each big- and little-endian.

Equivalences used to bound the space without losing coverage
**[PROVEN, arithmetic]**:

- Full-codepoint delta mod 256 = low-byte delta mod 256;
  codepoint-sum delta mod 256 = sum-low-byte delta. No separate
  full-width byte family exists.
- Reverse difference `v[i] − v[i+1]` needs no family: forward
  deltas of a reversed sequence are the negated forward deltas in
  reverse order, so under BE+LE its window scalar set equals the
  reverse-difference stream's. Reversed orders cover it.
- Signed two's-complement byte difference is exactly forward
  difference mod 256. Offset-binary (+128) is not covered —
  named residual below.
- Absolute-difference reversed orders are omitted by exact
  equivalence: abs deltas of a reversed sequence are the reversed
  abs-delta stream, same BE/LE scalar set under opposite endians.
- Non-cyclic windows are a subset of the same sequence's cyclic
  wrap windows (cyclic starts 0..m−33 reproduce them); they are
  generated and counted, and deduplication absorbs them.

Controls asserted in code (proven invariants only): header 39;
`s` 9 bytes all odd and distinct; sel9 positions
11, 41, 43, 91, 137, 161, 171, 177, 217 all on arm A; sel9
low bytes == H body byte-for-byte, H on-curve; arms 128/128;
flattened lengths 815/416/399; `mul_jac(1)` = generator;
Batch 07 closure strings in ANALYSIS.md; telescoping checks on
every forward-delta stream (cyclic deltas sum to 0 mod 256,
non-cyclic sum = last − first mod 256). Any control failure
invalidates the run.

## Counts (exact by construction; CI prints realised unique/hits)

Per (value, order) pair of sequence length m: windows
(m−32) non-cyclic + m cyclic, ×2 endians, + 4 exact forms
(2 streams × BE/LE) = 4m−60 generated.

| Family | Construction | Generated | Unique ≤ |
|---|---|---:|---:|
| `delta_fwd_row` | 3 values × 6 orders, m-sum/value 1024 | 11,208 | 6,216 |
| `delta_abs_row` | 3 values × 3 orders, m-sum/value 512 | 5,604 | 3,108 |
| `delta_fwd_flat` | flattened × 6 orders, m-sum 3260 | 12,680 | 6,544 |
| **Total** | | **29,492** | **15,868** |

Unique bound = cyclic windows ×2 endians + exact forms
(non-cyclic windows add none, per the subset argument); asserted
in code. Oracle muls = unique ≤ 15,868, inside the seat budget.
`run.py` prints per-family and total `generated / unique /
hits_k / hits_d` and elapsed time; exit 0 on a clean negative.

## Verdict (conditional on CI)

Expected: `hits_k=0 hits_d=0`, exit 0. **If CI prints that,**
consecutive-delta reads are dead in the forms above: forward and
absolute per-row deltas (first/last/sum low bytes) and forward
flattened deltas, over full/arm/reversed orders, cyclic and
non-cyclic, every window and whole-stream exact form, BE and LE,
as both `k` and `d` — conditional on transcription fidelity.
That conditional matters more here than in value-stream seats
**[INFERENCE]**: one wrong row value corrupts two deltas and
every window covering them, so a delta-encoded `k` is unusually
fragile to the known transcription uncertainty (suspects arm
A=2, arm B=5 **[PROVEN, seat 059]**). A negative therefore
closes the exact-transcription delta lane, not delta encoding
under a repaired transcription.

## Residual / next

Not covered, in rough prior order:

1. **Flattened absolute deltas** (omitted for budget; within-row
   codepoint jumps make abs low-byte differences a weaker
   reading than per-row abs) **[INFERENCE]**.
2. **Offset-binary signed deltas** (+128 per byte): a per-byte
   top-bit flip of the forward stream; distinct scalar set.
3. **Second differences** (delta of delta), per-row and
   flattened.
4. **Stride > 1 differences** (`v[i+2] − v[i]`, arm-step
   differences inside the full order beyond what arm orders
   already give).
5. **Wider delta encodings**: signed 16-bit BE/LE delta pairs
   from full codepoint values (not mod 256) — a genuinely
   different stream, not an equivalence.
6. **Delta over equivalence-normalised rows** (tone/gender
   stripped, seat 005 classes) and delta with the initial value
   prepended as a stream head.
7. **Error-tolerant delta**: windows under the seat 059 suspect
   rows' repair neighbourhoods, if a future seat revives delta
   encoding with a reason; unnamed grinding does not justify it.

Keyword-kwarg trap grep over `run.py` and this file: clean
(verified by grep before delivery). No f-strings, no base64 in
`run.py`.
