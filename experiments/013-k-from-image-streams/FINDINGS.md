# Seat 013 (Batch 02) — k from image low-byte streams

## Hypothesis

Batch 01 algebra (seats 001+010): the only feasible construction is
author fixed `k` (image-encoded) + chose tiny `s` + fixed text, solved
for `d`. So `d` is unstructured and `k` hides in the image. Seat 003
proved the encoding layer: codepoint **low bytes** (`cp & 0xFF`),
modifiers (skin tones, ZWJ+♀+VS16, facing-right) load-bearing — the
9 `s`-byte-selected emojis reproduce the claimed inside-out point
byte-for-byte. This seat tests the most direct completion: `k` (or,
secondarily, `d`) is a contiguous 32-byte read of a low-byte stream —
some draw order, some starting offset/rotation, either byte order.
No hashing, one construction + one check, consistent with the
author's ~4 ms claim. Seat 009 sampled this family at 13 structured
offsets over a reconstructed transcription; this seat is exhaustive
over offsets/rotations over seat 002's canonical `codepoints_hex`.

## Method

- Source: `experiments/002-emoji-transcription/transcription.csv`
  (256 rows, arms 128/128 alternating, asserted in CI). Community
  claim — author said recoloring ~97% close — so every result is
  conditional on the transcription, tones included.
- Streams (24): 12 emoji sequences × 2 variants.
  - Sequences: full-256 `inout_AB`, `inout_BA` (pair-swapped),
    `outin_AB`, `outin_BA`, `arms_AB` (A block then B block),
    `arms_BA`, `arms_AB_rev`, `arms_BA_rev` (arms-then-reverse;
    since reverse(A+B)=revB+revA and reverse(B+A)=revA+revB,
    per-arm-reversed concatenations are the same streams);
    arm-128 `armA_in`, `armA_out`, `armB_in`, `armB_out`.
  - Variants: `all_cp` = low byte of every codepoint (lengths:
    full 815, armA 416, armB 399); `first_cp` = low byte of the
    first codepoint only (full 256, arm 128).
- Candidates per stream: every sliding 32-byte window (all offsets),
  every rotation's first 32 bytes (wrapping windows, all offsets —
  a superset of the sliding set, generated and counted separately,
  then deduplicated), plus the whole stream as one integer mod `n`.
  Each assembled big-endian and little-endian, taken mod `n`,
  globally deduplicated by scalar value.
- Checks: one `oracle.mul_jac` per unique candidate serves both
  roles — `k`-hit iff `point.x mod n == r` (`r` from
  `oracle.decode_signature()`, z-free, independent of the open
  signed-text layout); `d`-hit iff `oracle.compress(point)` equals
  the target pubkey, which is exactly `oracle.is_hit`'s predicate
  (`is_hit` itself, affine, runs as confirmation on any `d`-hit and
  on the control scalar 1). Controls assert `mul_jac` agrees with
  affine `mul` on scalars 1–3 and `mul_jac(1)` compresses to the
  known generator. The seat-003 headline body is re-derived from
  this CSV and its match printed (not asserted — a mismatch would
  indict the CSV, not this seat).
- A hit prints `HIT` + counts only: never the scalar, never the
  stream/offset metadata that would reconstruct it. Recovery is a
  private re-run by the owner. Exit 0 on a clean negative.

## Counts (exact by construction; CI prints the realised values)

| Stream group | Streams | Length | Generated/stream | Generated |
|---|---:|---:|---:|---:|
| all_cp full-256 | 8 | 815 | 3,200 | 25,600 |
| all_cp armA | 2 | 416 | 1,604 | 3,208 |
| all_cp armB | 2 | 399 | 1,536 | 3,072 |
| first_cp full-256 | 8 | 256 | 964 | 7,712 |
| first_cp arm-128 | 4 | 128 | 452 | 1,808 |
| **Total** | **24** | | | **41,400** |

Generated/stream = 2·(L−31) sliding + 2·L rotations + 2 whole-stream.

Unique scalars ≤ **10,734**: the 24 streams form 12 reverse pairs,
and a reversed stream's window set under both endians equals the
original's (a reverse-stream window big-endian is the corresponding
original window little-endian; same for whole-stream), leaving 12
representative streams with 4,075 (all_cp) + 1,280 (first_cp) =
5,355 wrapping offsets × 2 endians = 10,710 window scalars, plus
≤24 whole-stream scalars. Oracle muls = unique + 3 Jacobian
controls (+1 affine `is_hit` control), **hard cap 12,000 asserted
in code before the loop** — bounded so this seat's CI leg stays
well under ~45 s at pure-Python Jacobian speed. CI prints
per-stream generated/new-unique, total generated/unique,
skipped-zero, muls, attempts, hits_k/hits_d/hits, elapsed seconds.

## Verdict

**UNVERIFIED until CI runs this exact file** (no local execution,
per law). Expected: `control_ok=True`, `headline_body_match=True`,
`generated=41400`, `unique<=10734`, `oracle_muls<=10737`, and either
`hits=0` — excluding every contiguous 32-byte low-byte
window/rotation of all 24 streams as both `k` and `d`, conditional
on seat 002's transcription — or `HIT` (value withheld; a `k`-hit
then needs exact `z` to extract `d = (s·k − z)/r mod n`, tying into
the signed-text seats). A negative here does **not** touch
non-contiguous readings: strided/interleaved byte picks, per-emoji
byte selection other than first/all codepoints, equivalence-class
or geometry-ordered streams, or a transcription error in the
relevant window (~97% recoloring claim).

## Next step

If negative, in author-plausibility order: (1) strided reads of the
same streams (every 2nd/3rd low byte, arm-interleave at byte level)
— still contiguous constructions, cheap; (2) low-byte streams of
the complementary 247 emojis (s-selected removed) and of the
9 selected emojis tiled, extending seat 003's point to a scalar;
(3) equivalence-normalised codepoint streams (seat 005 lane) through
this same window machinery; (4) re-run verbatim once Batch 02's
image-side transcription diff lands, since a single wrong tone in
the true window defeats every window containing it.
