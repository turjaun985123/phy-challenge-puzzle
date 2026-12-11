# Seat 034 (Batch 04) — variable-step walk extraction, exhaustive starts

Status: **designed, CI-pending.** No local execution was performed
(law). Counts marked CI are printed by `run.py` on the integrating
commit; the verdict becomes final only when CI prints it. A real hit
prints `HIT` + aggregate counts only — never the scalar, never the
pool/start/step/collect metadata that would reconstruct it.

## Hypothesis

The scalar — `k` most plausibly (seats 001+010: author fixed
image-encoded `k` + tiny `s`, solved for `d`, so candidate `k` is
verifiable z-free via `x(k·G) mod n == r`), `d` secondarily — is
read by a **stepping-stone walk** through the spiral: start at some
emoji, repeatedly advance by a cycling variable step sequence
derived from the proven `s`-selection (seat 003: `s` bytes as
1-based positions, codepoint low bytes, modifiers load-bearing,
sel9 body = the 32-byte inside-out point body), collect bytes from
each visited emoji until 32 bytes, read big- or little-endian.
This is the literal 🔀🔄 shuffle/rotate reading and seat 030's
Batch-04 rank #4. Seat 030 tested the walk shape at only 4
author-plausible starts with 4 step sequences (384 generated);
seat 026 closed constant strides; contiguous windows (013/014/
017/018) do not touch variable-step non-contiguous reads. Arm A
emphasis is built into the step sequences themselves: every
`s`-byte is odd (seat 020 fingerprint, p=2⁻⁹ if uniform), so all
selected positions, gaps (even), and arm indices are arm-A objects.

## Method (`run.py`, deterministic, pure stdlib, no network)

Source: `experiments/002-emoji-transcription/transcription.csv`
(256 rows, arms 128/128 alternating, asserted; seat-003 headline
body re-derived and asserted, `03‖body` decompressed on-curve;
header 39, `s` bytes, all-odd and distinct asserted — proven
invariants only, no guessed count asserts).

Nominal cross product: **all 256 starts × 7 named step sequences ×
4 pools × 3 collect modes × 2 byte orders = 43,008**, with two
exact collapses applied before generation:

- **Starts:** a start is an original position 1..256 projected to
  the first pool element at or after it (wrapping). Distinct
  (pool, start) pairs: full 256 + armA 128 + armB 128 +
  complement 247 = **759**; every pool element is itself a start,
  so no distinct walk start is lost.
- **Step sequences** (each length 9, cycled, collect-then-step):
  `s_bytes` (published order), `sorted_s`, `cyclic_gaps` (diffs of
  sorted selected positions including the wrap gap; sum 256 —
  differs from seat 030's gap-from-0 sequence), `arm_indices`
  ((pos+1)//2 in `s` order), `tone_counts_plus1` (skin-tone
  codepoints per selected row in `s` order, +1 so no zero step
  stalls the walk), `modifier_counts_plus1` (non-base codepoints
  + 1), `cp_lengths`. The last two are **identical by definition**
  (modifier count = cp length − 1), so 6 distinct sequences are
  generated and the duplicate is printed as such.
- **Pools:** full 256, arm A, arm B, complement of sel9 (247).
  Steps are taken modulo pool size.
- **Collect modes** to exactly 32 bytes (truncate the last emoji
  in `all_cp`): `first_cp` (first-codepoint low byte per visit),
  `all_cp` (every codepoint low byte per visit — the seat-003
  encoding), `position` (original 1-based position byte, 256→0).
- **Orders:** big- and little-endian, reduced mod `n`, zero
  skipped and counted, **globally deduplicated in a set before any
  multiplication**.

Multiplication: every check is fixed-base scalar·G, so candidates
use a **byte comb** — tables[j][b] = b·256^j·G affine (built once
with the oracle's affine add: 32 `mul_jac` bases + 8,160 affine
adds), at most 32 Jacobian/affine mixed adds per candidate, no
final inversion (k-test `x mod n == r` and d-test `x == target_x`
checked as `X == c·Z² mod p`; any x-match confirmed with oracle
`mul_jac`/`is_hit` before counting). Comb correctness is
control-asserted against `oracle.mul_jac` on 10 fixed scalars
(1, 2, 3, 255, 256, 65535, 2¹²⁸+12345, n−1, r, s) plus the
mixed-add H=0 edges (doubling, inverse → identity, via oracle
affine fallback), so a formula error fails CI loudly rather than
yielding a false negative.

## Counts (exact by construction; CI prints realised unique/hits)

| Quantity | Count |
|---|---:|
| Nominal cross product (256 × 7 × 4 × 3 × 2) | 43,008 |
| Generated after exact collapses (759 × 6 × 3 × 2) | 27,324 |
| Unique scalars after dedupe | ≤ 27,324 (CI prints; cap asserted) |
| Group ops | ≤ 32 mixed adds / unique + one-time table build |

Unique count sits above the nominal ~20k seat guideline; the
multiplication cost does not — the comb replaces ~384 Jacobian
doublings/adds per candidate with ≤32 mixed adds, roughly an
order of magnitude fewer group operations than 20k plain
`mul_jac` checks, keeping the leg well under ~45 s. CI prints
per-pool sizes/distinct starts, step sequences, generated/unique/
duplicates/skipped-zero, per-pool/step-seq/collect generated and
first-seen new-unique aggregates, checked, hits_k/hits_d/hits,
elapsed seconds. Aggregate attribution is first-seen in iteration
order (pool → step seq → start → collect → order) and does not
identify any hit.

## Verdict (CI-pending)

Expected: `control_ok=True`, `headline_body_match=True`,
`generated=27324`, `unique<=27324`, and either `hits=0` (exit 0) —
excluding every collect-then-step variable-step walk above, at
every distinct start, in every pool, under all three collect
modes and both byte orders, as both `k` and `d`, conditional on
seat 002's transcription — or `HIT` (value and construction
withheld; a `k`-hit then needs exact `z` to extract
`d = (s·k − z)/r mod n`). A negative does **not** touch:
step-then-collect walks (phase-shifted, not covered by all
starts), step sequences in sorted rather than `s` order for the
profile sequences (arm indices / tone / cp lengths), reversed
(step-negated) walks — little-endian covers byte reversal, not
walk reversal — walks that skip or revisit-filter visited emojis,
step sequences derived from non-sel9 rows, or any reading defeated
by a transcription error in the sampled positions (~97%
recoloring claim).

## Next step

1. Read CI output: `unique`, per-dimension aggregates, `hits=`,
   `elapsed_s` (comb timing is itself a reusable result for later
   seats: if it lands in seconds, future exhaustive seats can
   budget ~27k uniques at this cost).
2. If negative: the cheap completions are (a) phase rotations of
   the 6 step sequences (×9, or equivalently step-then-collect,
   budgeted by dropping `position` collect on arm pools);
   (b) sorted-order profile sequences; (c) negated-step walks.
   Otherwise variable-step walks join constant strides and
   contiguous windows as closed, and Batch 04's mirror-algebra /
   length-gap / sorted-set seats carry the weight.
3. If `HIT`: owner-only private report per law; nothing about the
   value or its location goes in this file or the CI log.

Keyword-kwarg trap grep (`pass=`, `from=`, `class=`, `global=`,
`import=`, `return=`) and f-string grep: clean (verified by grep
before handoff, no local execution).
