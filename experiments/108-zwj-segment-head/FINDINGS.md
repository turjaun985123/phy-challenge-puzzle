# Seat 108 (Batch 11) — ZWJ segment-head/tail streams

Status: **designed, CI-pending.** No local execution (law). Counts
below are exact by construction and asserted in `run.py`; CI prints
the measured census, unique and hit counts. A hit prints `HIT` +
family + role only — never the scalar, never a WIF.

## Hypothesis

Proven constraints: author fixed image-encoded `k`, chose tiny
`s`, solved for `d` (seats 001/010), so candidate `k` is verifiable
z-free via `x(k·G) mod n == r`; all 9 `s` bytes odd, sel9 all arm
A, sel9 low bytes = H body exactly, on-curve (seats 003/020); the
c-ratio role `c = d/k`, testable as `c·R == Q`, is the seat 091
lead ("This is a hint." following the c-ratio post) and no dead
family is dead in that role. This seat tests the identity of the
head and tail codepoint of **every** ZWJ segment of each glyph,
flattened across rows: head low bytes, tail low bytes, head/tail
interleavings, per-row segment count prefixed/suffixed to those
bytes, head/tail mid bytes, and head/tail UTF-8 bytes,
concatenated in draw order and read as 32-byte windows BE/LE or
as a whole-stream integer BE/LE. No hashing; one assembly + one
check, consistent with the ~4 ms claim.

Distinct from seat 097 (ZWJ segment lengths, dead): 097 read only
segment *lengths*, UTF-8 lengths and modifier counts — identity
blind, so two segments of equal length were indistinguishable.
Here segment length is never read except as the per-row segment
count in the count-prefixed/suffixed forms; the data is *which*
codepoint heads and which tails each segment. Distinct from seat
076 (modifier position / component streams, dead): 076 read one
byte per row — second-segment head, last-segment head, second /
last codepoint low byte — so middle segments and every segment
tail were invisible. Here every segment contributes its head and
its tail to a flattened concatenated stream whose length is the
total segment count, not the row count, and count+head /
count+tail forms keep row boundaries explicit inside the stream.

## Method

Source: `experiments/002-emoji-transcription/transcription.csv`;
the header is read and asserted (`index`, `arm`, and the
codepoints column, whose actual name is `codepoints_hex`), rows
1–256 in draw order. Segments are ZWJ-separated (U+200D belongs
to no segment; a leading, trailing or double ZWJ would yield an
empty segment, kept with head = tail = 0 sentinel and counted in
the census rather than assumed away). Per segment: head codepoint
(first) and tail codepoint (last; identical for a one-codepoint
segment). Per row: segment count.

Controls assert proven invariants only: 256 rows in draw order
with arm parity, header 39, the 9 significant `s` bytes and sel9
positions 11, 41, 43, 91, 137, 161, 171, 177, 217 (all odd),
subset sizes 256/128/128/9/247, sel9 low bytes == H body
byte-for-byte, H on-curve, `mul_jac(1) == G`, scalar 1 not a hit,
and the c-role anchors `R` (header 39 / recid 0, prefix 02,
`R.x == r`) and `Q` decompressing to the target pubkey. CI also
prints a census (total segments, empty segments, head==tail
segments, distinct heads/tails, segment-count histogram, the 16
full-ascending stream lengths) — printed, not asserted, since
segment head/tail structure is measured, not proven.

Byte streams per subset/order (16), flattened across rows:

- **4 per-segment low-byte forms:** head low, tail low,
  head-tail interleaved, tail-head interleaved.
- **6 segment-count forms:** count prefixed before head lows,
  head lows with count suffixed, count before tail lows, tail
  lows with count suffixed, count before head-tail interleaving,
  head-tail interleaving with count suffixed (one count byte per
  row; counts are small, taken mod 256).
- **2 mid-byte forms:** head `(cp >> 8) & 0xFF`, tail mid byte.
- **3 UTF-8 forms:** head codepoint UTF-8 bytes concatenated,
  tail UTF-8, head-then-tail UTF-8 per segment (a one-codepoint
  segment contributes its bytes twice in the last form).
- **1 row-ends form:** per row, first segment's head low byte
  then last segment's tail low byte (the row's first/last
  codepoint low bytes, kept as the boundary control).

Packings per stream (exactly 6): first 32 bytes read cyclically
BE and LE; last 32 bytes (cyclic window ending at the stream
end) BE and LE; whole stream as one integer BE and LE, mod `n`.
Reversed readings enter through the descending row order, the
reversed s-byte order, and the LE packings.

Every generated candidate is counted (including zero/duplicate
scalars), deduplicated globally by scalar value, and each unique
scalar is checked in three roles: **k** iff `x(scalar·G) mod n
== r`, **d** iff `compress(scalar·G)` equals the target pubkey
(one `oracle.mul_jac` serves both), **c** iff `scalar·R == Q`
(second `mul_jac`, seat 091 construction). Exit 0 on a clean
negative and on a hit.

## Counts (exact by construction; CI prints realised unique)

| Family | Construction | Generated |
|---|---|---:|
| main | 5 subsets (full256, armA, armB, sel9, complement247) × 2 orders (asc, desc) × 16 streams × 6 packings | 960 |
| s_order | sel9 in s-byte order and reverse × 16 × 6 | 192 |
| windows | full/A/B × asc/desc × 6 streams (head low, tail low, head-tail, tail-head, count+head, count+tail) × 192 cyclic starts × 32-byte window BE/LE | 13,824 |
| **Total** | asserted in code | **14,976** |

Unique scalars ≤ 14,976 (inside the ~20k cap by construction);
oracle muls = 2 × unique (k/d share one, c takes the second),
≤ 29,952. Within-seat duplicates are removed exactly; cross-seat
duplicates are not tracked. No f-strings, no keyword-argument
traps, no base64, no hashing, deterministic, stdlib only.

Explicitly not covered: window starts ≥ 192 and windows over the
other 10 streams or the sel9/complement subsets; head/tail high
byte (`cp >> 16`, near-constant for astral emoji) and full
3-byte BE/LE codepoint encodings beyond UTF-8; head/tail of
segments with head==tail deduplicated within a segment;
segment-position-weighted or arm-interleaved (deinterleave /
halves-swap) orders; mirror±1 subsets; and any assembly defeated
by a transcription error that changes a segment head/tail or a
ZWJ boundary (a tone-value error moves tail streams only where
the tone is a segment tail, and never moves head streams unless
the head itself is mistranscribed).

## Verdict

**UNVERIFIED until CI runs this exact file.** Expected
`control_ok=True`, `generated=14976`, `hits=0`, exit 0 — which
would close the flattened ZWJ segment-head/tail channel as
enumerated here (all subsets/orders above, head/tail low/mid/
UTF-8 identity, segment-count boundary forms, window and
whole-stream BE/LE packings) as `k`, as `d`, and as `c = d/k`,
conditional on seat 002's transcription of segment heads, tails
and ZWJ boundaries. Together with 097 (lengths) and 076
(per-row component bytes) that would close the per-glyph ZWJ
syntax family at this granularity. A negative does not touch
glyph-identity channels beyond segment ends, geometry, or
error-neighbourhood variants. If CI prints `HIT`, report seat
108 + family + role + count to the coordinator privately; a
k-hit still needs exact `z` to extract `d`, a c-hit gives
`k = e·(s − r·c)^-1 mod n` only once `z` (hence `e`) is exact.

## Next

1. If negative: segment-head/tail identity joins 097/076 on the
   dead list; remaining ZWJ-syntax variants (starts ≥ 192, high
   byte, deinterleaved orders) only if a sibling seat produces
   positive evidence for segment channels — otherwise this
   enumeration is the closure.
2. Re-run verbatim only if transcription ground truth changes a
   segment head, tail, or ZWJ boundary; a repair touching only
   interior codepoints leaves every stream here unchanged —
   which is itself a check.
3. The c-role result here is the reusable part: any future
   stream seat should keep the three-role check, since dead as
   `k`/`d` no longer means dead as `c`.
