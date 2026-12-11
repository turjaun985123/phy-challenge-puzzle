# Seat 084 — H-bitmask subset selection

Status: **designed, CI-pending.** No local execution was performed
(CI-only law). Popcounts, exact generated counts per family, unique
counts and hits are printed by CI on the integrating commit;
generated counts below are formulas over the censused popcounts and
stream lengths, with a proven upper bound asserted in `run.py`.
A hit prints `HIT` plus family only — never the scalar, never a WIF.

Labels: **[PROVEN]** CI-checked in this repo or arithmetic ·
**[CLAIM]** author/community statement · **[INFERENCE]** follows
from labelled premises.

## Hypothesis

H is proven (seat 003): the 9 significant `s` bytes
`5b890b292ba1abd9b1`, as sorted 1-based positions
(11, 41, 43, 91, 137, 161, 171, 177, 217, all arm A), select rows
whose codepoint low bytes form the 32-byte body of
`031dffd7ff0d400f0afcc3fdcefc0d400f0da10f3a390f77ff0d400f68fe0d080f`
byte-for-byte, on-curve, no zero byte **[PROVEN]**.

This seat reads that body as a **256-bit set mask** over the 256
draw-order rows: bit set means the row is in the subset, and the
selected rows' low bytes are read as candidate `k` / `d`
**[INFERENCE — the lane seat 080 ranked fourth for Batch 09]**.
Why it survives the dead list: seats 070/079 used H's bytes as
*position selectors*, with repetition and selector order
(070: 4,440/1,218; 079 depth 3 and arm forms: 20,400/9,928, both
hits=0) — a bitmask is set selection without repetition, a
different operation. Seat 052's masks were structural syntax
properties of each row read as a byte stream (5,878/4,572,
hits=0), not H bits selecting rows. Seat 051 read H's
y-coordinate as scalars; here the y-coordinate bits select rows,
also a different operation. Against, stated plainly: H already
looks like a reading-rules checkpoint (seats 020/030/070), so a
second use of its bits has a weak prior; this seat closes the
bounded form below cheaply rather than arguing the prior up.

## Method

Mask sources, each a 32-byte big-endian integer:

| Family | Source | Role |
|---|---|---|
| `h_bitmask_full` | H body | primary |
| `h_y_bitmask_full` | y of `decompress(03 \|\| H body)`, 32 bytes | primary |
| `control_r_bitmask_full` | signature `r`, 32 bytes | control/comparison |
| `control_s_bitmask_full` | signature `s`, full 32 bytes | control/comparison |
| `control_hash160_bitmask_full` | hash160 zero-extended on the left to 32 bytes | control/comparison |
| `h_bitmask_arm_halves` | H body 128-bit halves onto the arms | primary, arm-restricted |

Control families are labelled `control_` everywhere and given
identical reads to the primary families; they are comparison
families, not hypothesis, and no closure claim is made for them
beyond the reads actually run. The hash160 left zero-extension is
the integer alignment every other source already has; right-padding
and 160-row truncation are residual. The `s` mask keeps its 23
leading zero bytes: under MSB order its first 184 rows are
unselected by construction, which the census makes visible.

Bit orders, pool row `i` 0-based: **msb** — row `i` takes bit
`pool_len-1-i` of the integer, i.e. `(source[i//8] >> (7-i%8)) & 1`;
**lsb** — row `i` takes bit `i` of the integer, i.e.
`(source[len-1-i//8] >> (i%8)) & 1`. Each mask is read as mask and
as complement relative to its pool. Selected rows keep draw order
within the pool.

Arm-restricted forms: canonical halves of the H body only — high
128 bits (first 16 bytes) mask the 128 arm-A rows, low 128 bits
(last 16 bytes) mask the 128 arm-B rows, both bit orders, both
polarities. That is the arm assignment the sel9-on-arm-A
fingerprint motivates; swapped halves are residual.

Reads per selection over the selected rows: first-codepoint,
last-codepoint and codepoint-sum low-byte streams (one byte per
selected row) and the all-codepoint low-byte concatenation.
Bounded 32-byte windows, big- and little-endian: every offset for
the three single-byte streams; for the all-byte stream only
**row-aligned** offsets (a window starting at a selected row's
first low byte), bounding that stream's windows by the
selected-row count. Exact forms per stream, big- and
little-endian: the whole stream as one integer (reduced mod `n`
by the checker), plus first-32 and last-32 when the stream has at
least 32 bytes. Every unique candidate is checked once with
`mul_jac` as `k` (`x mod n == r`, z-free) and as `d` (compressed
point equals the target pubkey) **[PROVEN algebra]**; duplicates
across families and the zero scalar are counted, never rechecked.

**Popcount census first.** All 28 selections (5 full sources ×
2 orders × 2 polarities = 20, plus 2 arm half/arm combos ×
2 orders × 2 polarities = 8) are built and printed — family,
source, pool, bit order, polarity, popcount, selected count,
first/all stream lengths, expected generated — before any
candidate is checked. Popcounts are CI-printed, never guessed
here; only relations are asserted: mask plus complement selected
counts sum to the pool, msb and lsb popcounts of one source agree,
and `0 < popcount < 256` for every full-pool source.

Controls asserted before the census: header 39; `s` bytes all odd
and distinct; sel9 positions exact and all arm A; sel9 low bytes
equal the H body byte-for-byte; H on-curve with no zero byte and
equal to the `community_point_claim` in `data/puzzle.json`;
decompress/compress round-trip with odd y; `r` matches
`signature_r`; `s` has 23 leading zero bytes; `mul_jac(1)` equals
the generator; arms 128/128 with arm A on odd positions; and the
ANALYSIS.md anchors for the seat 052 / 070 / 079 / 054 deaths this
seat does not repeat. Any control failure invalidates the run.

## Counts

Per selection with selected count `p` and all-stream length `a`:
generated = `2·(3·max(p-31,0) + row_aligned_windows(a)) + exact`,
where `exact` is 8 if every stream is under 32 bytes and at most
24 (4 streams × whole/first-32/last-32 × 2 endian) otherwise.
Exact per-family generated counts are computed from the census in
code and asserted against the checked counts; CI prints them.

Upper bound by construction, per mask/complement pair
(`w(L) = max(L-31,0)`, and `w(p)+w(256-p) ≤ 225`,
`w(p)+w(128-p) ≤ 97`):

| Family group | Pairs | Bound per pair | Generated bound |
|---|---:|---:|---:|
| primary full (`h_`, `h_y_`) | 2 sources × 2 orders = 4 | 3·225·2 + 256·2 + 48 = 1,910 | ≤ 7,640 |
| control full (`control_r/s/hash160`) | 3 sources × 2 orders = 6 | 1,910 | ≤ 11,460 |
| `h_bitmask_arm_halves` | 2 combos × 2 orders = 4 | 3·97·2 + 128·2 + 48 = 886 | ≤ 3,544 |

Total generated **≤ 22,644** (asserted in code); unique scalars
and oracle muls (= unique, one `mul_jac` each) cannot exceed
generated, so both are under 25,000. Expected runtime well under
the 45 s seat limit by the seat 079 precedent (20,400 generated).
CI prints generated / unique / duplicate-or-zero / hits per
family, totals and elapsed seconds.

## Verdict (conditional on CI)

- `hits=0` with controls green: H-bitmask subset selection is
  dead in the bounded form above — H body and H y-coordinate as
  256-bit integer masks over draw-order rows, MSB and LSB bit
  order, mask and complement, canonical 128-bit halves onto
  arms A/B, read as first/last/sum/all low-byte streams with
  bounded windows and exact forms, in both `k` and `d` roles,
  conditional on transcription fidelity. The control families
  (`r`, `s`, left-padded hash160) close only as comparison reads
  in the same form. Combined with seats 070/079, H then has no
  surviving selector-or-mask reading in its named forms.
- A `HIT` family line: that family is the channel; if it is a
  `control_` family the result is reported exactly as labelled,
  not promoted to an H claim. The scalar stays withheld pending
  the owner's handling, per the no-scalar law.

## Residual (not covered, named so the closure is not overstated)

- Per-byte LSB-first bit order (bit-reverse each byte, byte order
  kept) and byte-reversed MSB order; only integer MSB/LSB run here.
- Reversed selected-row order, and pools other than draw order
  (out-in, arm-then-arm, sorted rows).
- Byte-offset windows inside a row in the all-byte stream; only
  row-aligned starts run here.
- Hash160 right-padding and 160-row truncation; `s` significant
  bytes tiled or padded otherwise; the H prefix byte `03` as part
  of a mask; negated-y (`-y`) bits as a mask source.
- Swapped arm halves (high→B, low→A), h_y and control arm halves,
  and restricting the full 256-bit mask to one arm's positions.
- Iteration: a selected subset's output body read as the next
  mask; selected row positions themselves as a byte stream;
  UTF-8 / tone / class streams over the selected rows.

## Traps

- Complement is relative to the pool (256 full, 128 per arm), not
  to the source's set bits; the census pair-sum assert pins this.
- LSB here is integer bit order, which also reverses byte order;
  it is not per-byte bit reversal. The two must not be conflated
  when citing this seat.
- Exact whole-stream forms longer than 32 bytes are reduced
  mod `n` by the checker; they are one scalar per stream, not a
  window family, and duplicates against windows are absorbed by
  dedup and counted.
- Dedup is within this seat only; overlap with candidates checked
  by earlier seats is not subtracted from the unique count.
- Everything transcription-dependent is conditional on the
  seat 002 community transcription, tones included.

Keyword-kwarg trap grep over `run.py` and this file: clean
(verified by grep before delivery). No f-strings in `run.py`.
