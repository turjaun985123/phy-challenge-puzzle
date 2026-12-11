# Seat 037 (Batch 04) — Length/gap channel, exhaustive

Status: **designed, CI-pending.** No local execution (law). Counts
below are exact by construction; CI prints the measured unique/hit
counts. A hit prints `HIT` + count only — never the scalar, never
its family or parameters.

## Hypothesis

Seat 030's Batch 04 ranking item 7. Proven constraints: author
fixed image-encoded `k`, chose tiny `s`, solved for `d`
(seats 001/010), so candidate `k` is verifiable z-free via
`x(k·G) mod n == r`; all 9 `s` bytes odd, sel9 all arm A, sel9
low bytes = H body exactly, on-curve (seats 003/020); tone-vs-grey
is chance-level (seat 016), so transcribed tones are doubtful and
tone-dependent assemblies are fragile. Channels immune to tone
error — codepoint lengths, modifier counts, position gaps —
survive that null and were only sampled: seat 030 tested exact
forms of codepoint lengths (7 subsets, byte stream, base-8/9/10,
one 3-bit packing) and 7 sel9 gap sequences; seat 023 folded arm-A
`cp_count` as one stream among many; seat 021 used sel9 chunk
lengths only inside transforms. If `k` (or `d`) is assembled from
length/gap digits under a mixed-radix or interleaved reading, this
seat enumerates that space systematically. No hashing; one
assembly + one check, consistent with the ~4 ms claim.

## Method

Source: `experiments/002-emoji-transcription/transcription.csv`.
Controls assert proven invariants only: 256 rows in draw order
with arm parity, header 39, the 9 significant `s` bytes and sel9
positions 11, 41, 43, 91, 137, 161, 171, 177, 217 (all odd),
subset sizes, sel9 low bytes == H body byte-for-byte, H on-curve,
`mul_jac(1) == G`, scalar 1 not a hit. CI also prints measured
length min/max/total and nonzero-tone count (not asserted — not
proven facts). Every generated candidate is counted (including
zero/duplicate scalars), deduplicated globally by scalar value,
and each unique scalar is checked once with `oracle.mul_jac` in
both roles: **k** iff `point.x mod n == r`, **d** iff
`oracle.compress(point)` equals the target pubkey (the
`oracle.is_hit` predicate; affine `is_hit` run once on control
scalar 1). Exit 0 on a clean negative and on a hit.

Digit sequences per subset/order (30):

- **13 single channels:** codepoint length `L`, `L-1`, skin-tone
  count, skin-tone value (0 = none, else 1–5, first tone),
  modifier count (tone + ZWJ + VS16/gender/facing symbols), ZWJ
  count, symbol count, UTF-8 length, UTF-16 length, attached
  gap-to-next and gap-to-prev subset element (cyclic over the
  256 ring, computed in ascending draw order, travelling with
  the glyph under reordering), traversal gap to the next glyph
  in the current order (signed, mod 256), `L + tone_count`.
- **8 mixed-radix digits:** `(L-1)·6+tone`, `tone·8+(L-1)`,
  `L·4+tone_count`, `tone_count·9+L`, `L·6+modifier`,
  `modifier·9+L`, `(utf8-1)·6+tone`, `(L-1)·4+zwj`.
- **9 interleavings** of length/tone/gap-next: all 6 ordered
  pairs and 3 cyclic triples (LTG, TGL, GLT).

Packings per sequence (exactly 6): byte stream tiled to 32 bytes
read BE and LE; whole byte stream as base-256 integer mod `n`;
3-bit packing of digits mod 8, cyclically repeated to 256 bits,
MSB-first and LSB-first; base-radix integer with radix =
max digit + 1 (every digit a true digit of its radix), mod `n`.
Reversed readings enter through the descending order rather than
a separate reversed packing.

## Counts (exact by construction; CI prints realised unique)

| Family | Construction | Generated |
|---|---|---:|
| main | 7 subsets (full256, armA, armB, sel9, mirror+1, mirror−1, complement247) × 6 orders (asc, desc, even/odd, odd/even, halves-swap, sorted-by-base) × 30 sequences × 6 packings | 7,560 |
| s_order | sel9 + both mirrors × s-byte order and reverse × 30 × 6 | 1,080 |
| sel9_gaps | 12 gap sequences (gaps with ends, internal gaps, arm-index gaps, s-order diffs mod/abs, second diffs, complements, gaps−1, positions, s bytes, arm indices, adjacent gap products) × 4 transforms (identity, reversed, sorted asc/desc) × 6 | 288 |
| rotations | every cyclic start × 32-digit byte window BE, channels L / tone / `(L-1)·6+tone`, all 7 subsets: (256+128+128+9+9+9+247) × 3 | 2,358 |
| histograms | 7 subsets × 4 digit histograms (L, tone, modifier, mixed; bins = observed values ascending) × 6 | 168 |
| pairs | (armA vs armB) + (sel9 vs mirror+1) × 4 channels (L, tone, mixed, gap) × digitwise xor/add/sub × 6 | 144 |
| **Total** | asserted in code | **11,598** |

Oracle muls = unique scalars (≤ 11,598; trivial channels such as
full-set gaps deduplicate heavily), one `mul_jac` serving both
roles — within the seat 013 budget (11,724 unique inside ~45 s
CI). Overlap with seats 021/023/030 exact forms is intentional
superset completion; within-seat duplicates are removed exactly,
cross-seat duplicates are not tracked. Keyword-kwarg trap grep
and f-string grep on `run.py`: clean (one hex-string false
positive). No base64, no hashing, deterministic, stdlib only.

Explicitly not covered: nibble/4-bit and 2-bit packings,
reversed base-radix folds of non-descending orders, rotations in
LE or of channels beyond L/tone/mixed, gap channels defined on
sorted-base order (seat 039's lane), length digits weighted by
position beyond interleaving, and any assembly defeated by a
transcription error in glyph identity that changes a length or
modifier count (tone-value channels additionally die on tone
error; pure length/gap channels do not).

## Verdict

**UNVERIFIED until CI runs this exact file.** Expected
`control_ok=True`, `generated=11598`, `hits=0`, exit 0 — which
would close the length/gap digit channel as enumerated here
(all subsets/orders above, mixed-radix and interleaved digits,
byte/3-bit/base-radix packings, rotation windows, histograms,
pairwise digit ops) as both `k` and `d`, conditional on seat
002's transcription of codepoint counts. A negative does not
touch glyph-identity channels, sorted-set gaps, walk extraction,
or error-neighbourhood variants. If CI prints `HIT`, report seat
037 + count to the coordinator privately; a k-hit still needs
exact `z` to extract `d`.

## Next

1. If negative: length/gap digits join the dead list; remaining
   tone-robust channels are sorted-set gaps (039), walk
   extraction, mirror-point algebra, and the PNG residual
   channel (seat 030 ranking).
2. Re-run verbatim only if transcription ground truth changes
   codepoint counts (lengths are the robust part; a repaired
   transcription that only fixes tones leaves most of this seat
   unchanged, which is itself a check).
3. 4-bit/nibble packings and LE rotations only if a sibling seat
   produces positive evidence for digit channels — otherwise
   this enumeration is the closure.
