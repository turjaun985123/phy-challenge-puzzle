# Seat 097 (Batch 10) — Concatenated ZWJ segment-length stream

Status: **designed, CI-pending.** No local execution (law). Counts
below are exact by construction and asserted in `run.py`; CI prints
the measured census, unique and hit counts. A hit prints `HIT` +
family only — never the scalar, never a WIF.

## Hypothesis

Proven constraints: author fixed image-encoded `k`, chose tiny
`s`, solved for `d` (seats 001/010), so candidate `k` is verifiable
z-free via `x(k·G) mod n == r`; all 9 `s` bytes odd, sel9 all arm
A, sel9 low bytes = H body exactly, on-curve (seats 003/020);
tone-vs-grey is chance-level (seat 016), so tone-value assemblies
are fragile while structure-only channels survive that null. This
seat tests the internal ZWJ segment structure of each glyph,
flattened across rows: per-segment codepoint lengths, per-segment
UTF-8 lengths, per-segment modifier counts (presence only, never
which tone), and per-row segment counts, concatenated in draw
order and packed as nibbles, BCD digits or mixed-radix digits.
No hashing; one assembly + one check, consistent with the ~4 ms
claim.

Distinct from seat 037 (length/gap, dead): 037 read **one digit
per glyph** — total codepoint length, total UTF-8/16 length,
total modifier count, position gaps — so segment boundaries
inside a glyph were invisible and two glyphs with equal totals
were indistinguishable. Here per-segment sequences have length
equal to the subset's **total segment count**, not its row count,
and the ordered tuple of segment lengths per row (plus explicit
boundary-marker variants) is the data. Distinct from seat 076
(modifier position, dead): 076 read **one byte per row** —
first-occurrence position of each modifier class, segment count,
and a capped 2-bit-per-segment pattern byte covering only the
first four segments, read as byte windows. Here **every** segment
contributes its own uncapped digit(s) to a flattened concatenated
stream, packed at nibble / BCD / mixed-radix granularity rather
than one byte per row; modifier *position* is never read, only
per-segment modifier *count*.

## Method

Source: `experiments/002-emoji-transcription/transcription.csv`,
`codepoints_hex` per row, rows 1–256 in draw order. Segments are
ZWJ-separated (U+200D belongs to no segment; a leading, trailing
or double ZWJ would yield an empty length-0 segment, kept and
counted in the census rather than assumed away). Per segment:
codepoint length, UTF-8 byte length, modifier count (skin tones
U+1F3FB–U+1F3FF plus VS16/gender/facing symbols U+FE0F, U+2640,
U+2642, U+27A1; ZWJ excluded as separator), split into tone count
and symbol count. Per row: segment count.

Controls assert proven invariants only: 256 rows in draw order
with arm parity, header 39, the 9 significant `s` bytes and sel9
positions 11, 41, 43, 91, 137, 161, 171, 177, 217 (all odd),
subset sizes 256/128/128/9/9/9/247, sel9 low bytes == H body
byte-for-byte, H on-curve, `mul_jac(1) == G`, scalar 1 not a hit.
CI also prints a segment census (total segments, multi-segment
rows, empty segments, max segment length, distinct per-row
length patterns, segment-count / segment-length / segment-UTF-8
histograms) — printed, not asserted, since segment structure is
measured, not proven.

Digit sequences per subset/order (20), flattened across rows:

- **8 single channels:** segment length, segment length + 1,
  segment UTF-8 length, segment UTF-8 − length (extra bytes),
  segment modifier count, per-row segment count, segment tone
  count, segment symbol count.
- **6 interleavings** per segment: (length, UTF-8), (UTF-8,
  length), (length, modifier), (modifier, length), (length,
  UTF-8, modifier), (modifier, UTF-8, length).
- **5 boundary/structure forms:** segment count prefixed before
  each row's segment lengths; segment lengths with segment count
  suffixed; segment count prefixed before segment UTF-8 lengths;
  segment lengths with a 0 separator after each row; segment
  lengths reversed within each row.
- **1 combined digit:** `length·16 + UTF-8` per segment (exact in
  byte/mixed-radix packings; reduced mod 16/10 in nibble/BCD).

Packings per sequence (exactly 12): byte stream tiled to 32
bytes read BE and LE; nibble packing (digits mod 16, 64 digits
cyclically repeated, two per byte) hi-first BE, lo-first BE,
hi-first LE, and digit+1 hi-first BE; BCD packing (digits
mod 10, same geometry) hi-first BE, hi-first LE, lo-first BE;
decimal fold (whole stream as a base-10 number, digits mod 10,
mod `n`); mixed-radix fold with radix = max digit + 1 (every
digit a true digit), forward and reversed. Reversed readings
enter through the descending row order and the reversed
mixed-radix fold.

Every generated candidate is counted (including zero/duplicate
scalars), deduplicated globally by scalar value, and each unique
scalar is checked once with `oracle.mul_jac` in both roles:
**k** iff `point.x mod n == r`, **d** iff
`oracle.compress(point)` equals the target pubkey. Exit 0 on a
clean negative and on a hit.

## Counts (exact by construction; CI prints realised unique)

| Family | Construction | Generated |
|---|---|---:|
| main | 7 subsets (full256, armA, armB, sel9, mirror+1, mirror−1, complement247) × 4 orders (asc, desc, even/odd deinterleave, halves-swap) × 20 sequences × 12 packings | 6,720 |
| s_order | sel9 + both mirrors × s-byte order and reverse × 20 × 12 | 1,440 |
| windows | 4 sequences (segment length, segment UTF-8, segment modifier, count-prefixed lengths) × 4 subsets (full/A/B/complement, asc) × 128 even cyclic starts × 64-digit window × 2 packings (nibble hi BE, BCD hi BE) | 4,096 |
| histograms | 7 subsets × 4 digit histograms (segment length, segment UTF-8, segment modifier, segment count; bins = observed values ascending) × 12 | 336 |
| **Total** | asserted in code | **12,592** |

Oracle muls = unique scalars (≤ 12,592), one `mul_jac` serving
both roles — inside the seat 037/076 budget (11,598 / 13,669
unique within ~45 s CI). Within-seat duplicates are removed
exactly; cross-seat duplicates are not tracked. No f-strings, no
keyword-argument traps, no base64, no hashing, deterministic,
stdlib only.

Explicitly not covered: odd-start windows and LE/lo-first window
packings; windows over sequences beyond the four named; 2-bit /
3-bit packings of segment digits (076's capped pattern byte is
the dead 2-bit form); mixed-radix with digit+1 offset (radix
max+2); segment digits weighted by row position; per-segment
head/tail codepoint identity (076's component lane); and any
assembly defeated by a transcription error that changes segment
boundaries or lengths (tone-value error alone cannot move these
streams, except tone/symbol count channels die on modifier
presence error).

## Verdict

**UNVERIFIED until CI runs this exact file.** Expected
`control_ok=True`, `generated=12592`, `hits=0`, exit 0 — which
would close the concatenated ZWJ segment-length channel as
enumerated here (all subsets/orders above, flattened
length/UTF-8/modifier/segment-count digits, boundary-marker
forms, nibble/BCD/decimal/mixed-radix/byte packings, even-start
windows, histograms) as both `k` and `d`, conditional on seat
002's transcription of segment structure. A negative does not
touch glyph-identity channels or error-neighbourhood variants.
If CI prints `HIT`, report seat 097 + family + count to the
coordinator privately; a k-hit still needs exact `z` to extract
`d`.

## Next

1. If negative: segment-structure digits join 037/076 on the
   dead list; the whole per-glyph syntax family (totals,
   positions, flattened segments) is then closed at this
   granularity, and remaining channels are glyph identity,
   geometry, and transcription ground truth.
2. Re-run verbatim only if transcription ground truth changes
   segment boundaries or lengths; a repair that only fixes tone
   values (not modifier presence) leaves every sequence here
   unchanged — which is itself a check.
3. Odd-start windows or 2/3-bit segment packings only if a
   sibling seat produces positive evidence for digit channels —
   otherwise this enumeration is the closure.
