# Seat 014 — k in the complementary 247 emojis

## Hypothesis

Seat 003 proved (CI): the 9 significant `s` bytes are 1-based positions
into the in-out A,B draw order, and those 9 emojis read in ascending
draw order (11, 41, 43, 91, 137, 161, 171, 177, 217), one low byte per
codepoint, give the 32-byte inside-out point body. If the 9 are a
selection, the complement — the other **247 emojis** — is the obvious
place for the payload. Construction order (seats 001+010) says the
author fixed image-encoded `k` and tiny `s`, then solved for `d`; so
`k` should be structured and is checkable z-free via
`x(k·G) mod n == r` (also covers `−k`). The deleted author post
(shuffle + rotate emojis, second-hand claim) is taken literally:
riffles, interleaves, deinterleaves, stride shuffles and rotations
are applied to the complementary stream before windowing. Modifiers
stay in (skin tones are load-bearing in the proven selection).

Null expectation: if the complement is filler, every window misses
both roles and this seat is a counted negative that closes the
"payload is simply the rest of the stream" reading.

## Method (`run.py`, deterministic, pure stdlib, no network)

Transcription: `../002-emoji-transcription/transcription.csv`
(`index`, `arm`, `codepoints_hex`). Sanity anchor printed first: the
9 selected positions' low bytes must reproduce the known body
`1dff…080f` (`selected_body_matches_known`), and the complementary
stream length `L` in low bytes is printed. Every 32-byte window is
assembled big-endian (little-endian where stated), reduced mod `n`
(zero skipped and counted), deduplicated globally, and checked with
**one `oracle.mul_jac` per unique scalar in both roles**: as `k`
(x-coordinate mod `n` equals `r`) and as `d` (compressed point equals
the target pubkey — the `oracle.is_hit` predicate, evaluated via
Jacobian mul instead of the affine reference). A hit prints
`HIT` + role counts only: never the value, window, or location.
Control: `mul_jac(1) == G` printed.

Families:

- **A. Boundary windows.** Start at every emoji, take the next 32 low
  bytes circularly (wrap at stream end). 27 complementary orderings:
  draw asc/desc; arm A-then-B, B-then-A, and both arm-reversed;
  riffle of arms (AB, BA); riffle of halves (out, in, out iterated
  twice); even/odd and odd/even deinterleave; halves swap;
  inside-out halves (reversed second half + reversed first);
  center-out; outside-in; sort by first codepoint; per-emoji
  codepoint rotate-left-1; per-emoji codepoint reverse; emoji
  stride-9 and stride-32 shuffles (both coprime to 247); plus
  first-byte-per-emoji streams (draw asc/desc, arm A/B both ways)
  and last-byte-per-emoji (draw asc). Two full-256 controls
  (draw asc/desc, selected 9 reinserted).
- **B. Literal rotations.** Emoji list and byte stream each rotated
  by every `s` byte, by 9, 32, 247 (identity on 247 emojis — counted,
  deduplicated), −9 and −32: 14 amounts × 2 levels. Windows at byte
  offsets {0, 9, 32, L−32} ∪ {s bytes}, plus little-endian head.
- **C. All byte offsets.** Every non-circular 32-byte window of the
  draw-asc complementary stream and of its byte reversal.
- **D. Little-endian** draw-asc boundary windows.
- **E. Byte-stride gathers** (stride 9 and 32, 32 starts each,
  circular) and **nibble-swapped** stream windows at the B offsets.

Also a mul-free census: unique big-endian windows whose value is an
on-curve x-coordinate, and any window equal to `r`, target x,
inside-out x, or `s`.

## Counts (by construction; CI prints the realised numbers)

| Family | Attempts |
|---|---|
| A complementary boundary (27 × 247) | 6,669 |
| A full-256 controls (2 × 256) | 512 |
| B rotations (14 amounts × 2 levels × (13 offsets + 1 LE head)) | 392 |
| C all offsets (2 × (L − 31), L = complementary low bytes) | 2L − 62 |
| D little-endian boundary | 247 |
| E stride gathers (2 × 32) + nibble (13) | 77 |
| **Total attempts** | **7,835 + 2L** |

Attempts count every generated window, duplicates included. Oracle
muls = unique scalars after global dedup (+1 control), hard-capped
at 7,000 queued scalars; anything beyond the cap is counted as
`capped=` in the output, never silently dropped. Skipped zero
scalars are counted as `skipped_zero=`. Per-family attempt counts,
unique count, mul count and `hits=` are all printed by CI. This seat
ran nothing locally (CI-only law), so realised counts and the hit
verdict are **unverified at writing** — CI is the judge.

## Verdict

Pending CI. What is already settled by construction: this covers the
complementary stream under every literal shuffle/rotate reading in
scope, at emoji-boundary and (for draw asc / byte-reversed) every
byte offset, in both scalar roles, with the proven encoding
(low byte per codepoint, modifiers intact). A negative closes
"complement as plain windowed payload" for these orderings; it does
not close complement readings that need a different byte extraction
(e.g. equivalence-normalised codepoints, seat 005's territory),
selection of a subset of the 247 by a second index rule, or
algebraic use of the inside-out point itself.

## Next step

1. Read CI output: `selected_body_matches_known` (transcription
   anchor), `L`, per-family attempts, `unique_scalars`, `capped`,
   on-curve census, `hits=`.
2. If negative: pair this with the algebra seats — test the
   complementary stream's windows against the inside-out point
   (e.g. window scalar × point, point ± window·G) rather than only
   against `r` and the target; and try a second-stage selection
   inside the 247 (s bytes again, or positions of the 9 as gaps).
3. If `HIT`: owner-only private report per law; nothing about the
   value or its location goes in this file or the CI log.
