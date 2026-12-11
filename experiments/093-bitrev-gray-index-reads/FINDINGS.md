# Seat 093 — Bit-reversed / Gray-code index reads

Status: **designed, CI-pending.** No local execution was performed
(CI-only law). Generated counts below are exact by construction and
asserted in `run.py`; unique count and hits become final only when
CI prints them on the integrating commit. A hit prints `HIT` +
family only — never the scalar, never a WIF, never the order/start
metadata that would reconstruct it.

Labels: **[PROVEN]** CI-checked in this repo or arithmetic ·
**[CLAIM]** author/community statement · **[INFERENCE]** follows
from labelled premises.

## Hypothesis

The scalar (k most plausibly, d secondarily — construction algebra
in ANALYSIS.md) is read from the 256 emoji rows in an order made by
permuting the row **index bits**: 8-bit reversal, Gray-code
encode/decode order, nibble swap, bit rotations of the index, and
kin. 256 = 2^8 rows **[PROVEN, seat 002 census]** is exactly the
size where one bitwise expression in a generation script permutes
the whole spiral, and each arm is 128 = 2^7 rows, admitting the
7-bit analogues — arm A being where all 9 s-selected emojis sit
**[PROVEN, seats 003/020]**. The deleted author post reported
second-hand as shuffle + rotate/repeat applied to the small-s
observation **[CLAIM, ANALYSIS.md leads]** points at the same
operation class: a deterministic reordering, not a search.

**Distinction from the dead lanes.** Seat 026 closed
arithmetic-progression gathers (constant stride, diagonal, golden,
prime steps) and bit-planes of the *data* bytes; seat 034 closed
variable-step walks through the spiral **[PROVEN dead,
ANALYSIS.md]**. Neither permuted the row order by a function of the
index bits. Bit-reversal order starts 0, 128, 64, 192, 32, … and
Gray order visits indices whose consecutive values differ in one
bit; neither is an arithmetic progression nor a walk with a step
sequence, so those negatives do not cover this family. Seat 062's
alternate reading orders (draw/arm/reverse class) likewise never
touched index-bit permutations.

## Method (`run.py`, CI only, pure stdlib, deterministic)

**Orders.** Every order is asserted in code to be a permutation of
its index range before use.

- Full 256, 24 orders. Core 8: `bitrev8`, `gray_enc`
  (i xor i>>1), `gray_dec` (its inverse, roundtrip asserted over
  all 256 values), `nibble_swap`, `rev_bits_in_nibbles`,
  `swap_adjacent_bits`, `swap_bit_pairs`, `morton_interleave`
  (low nibble bits to even positions, high nibble to odd).
  Extra 12: `rotl8` by 1..7, `xor_ff` (index complement),
  bitrev-then-Gray-encode, Gray-encode-then-bitrev,
  bitrev-then-Gray-decode, Gray-decode-then-bitrev.
  One-based 4: bitrev8 / gray_enc / gray_dec / nibble_swap applied
  to the 1-based position modulo 256, minus 1 — the author
  indexing rows 1..256 inside an 8-bit register.
- Arm-local 128, 16 orders applied to arm A and arm B separately:
  `bitrev7`, `gray_enc7`, `gray_dec7`, `rotl7` by 1..6,
  `rev_bits_in_3_4_fields`, `morton_deinterleave7` (even bits to
  the low field, odd bits to the high field),
  `swap_adjacent_bits7` and `swap_bit_pairs7` (bit 6 fixed),
  `xor_7f`, bitrev7-then-Gray-encode, Gray-encode-then-bitrev7.

**Streams** read in permuted row order: first-codepoint low byte;
all-codepoint low bytes (the seat 003 encoding, modifiers
load-bearing **[PROVEN]**); full UTF-8 of every codepoint;
skin-tone value byte (default/none=0, light=1, medium-light=2,
medium=3, medium-dark=4, dark=5, first component of a pair value;
raw tone census printed, unknown values map to 6 and would show in
the census); tone values 3-bit packed MSB-first (96 bytes full,
48 bytes per arm).

**Assemblies.** Core full orders and all arm orders get *every*
32-byte window of the first-low stream (225 / 97 starts) and of
the packed-tone stream (65 / 17 starts), big- and little-endian.
All 24 full orders additionally get 8 structured starts (block
starts 0..224 step 32 on 256-byte streams; 0, 32, …, 192 plus the
last window on the long all-low/UTF-8 streams; 0, 8, …, 64 on
packed tone) over all 5 streams, BE+LE; arm orders get the same
structured treatment on the arm all-low stream. Sel9 assemblies:
rows selected by the 9 s-bytes through each full permutation and
through its inverse (and, on arm A, through each arm permutation
and its inverse at arm-local positions (s−1)/2), all-low bytes
tiled/truncated to 32, BE+LE — the seat 003 reading rules applied
after an index-bit permutation of the selection.

**Oracle check.** Candidates are deduplicated globally (first
family kept for reporting; value 0 mod n skipped and counted).
Each unique candidate gets exactly one `oracle.mul_jac`, checked
as k (`x mod n == r`, z-free, covers k and −k) and as d
(compressed point == target pubkey, confirmed by
`oracle.is_hit`). Controls asserted: header 39, sorted s-bytes
11, 41, 43, 91, 137, 161, 171, 177, 217, `mul_jac(1)` ==
generator, `is_hit(1)` false, Gray/bitrev roundtrips; the
headline H body match is printed, not asserted.

## Counts (exact by construction; CI prints realised unique/hits)

| Family | Construction | Generated |
|---|---|---|
| `A_full_core_first` | 8 orders × 225 windows × BE/LE | 3,600 |
| `A_full_core_tonepack` | 8 × 65 × BE/LE | 1,040 |
| `B_full_structured` | 24 orders × 5 streams × 8 starts × BE/LE | 1,920 |
| `B_full_sel9` | 24 × 2 mappings × BE/LE | 96 |
| `C_arm_first` | 16 orders × 2 arms × 97 windows × BE/LE | 6,208 |
| `C_arm_tonepack` | 16 × 2 × 17 × BE/LE | 1,088 |
| `C_arm_alllow_structured` | 16 × 2 × 8 starts × BE/LE | 512 |
| `C_arm_sel9` | 16 arm-A orders × 2 mappings × BE/LE | 32 |
| **Total** | | **14,528** |

Unique ≤ generated **[PROVEN, arithmetic]**; oracle muls =
unique + 2 controls, hard cap 15,000 asserted before the loop.
That is inside the range earlier seats ran in one CI leg (seat 026
capped at 12,000; seats 083/089 ran ~23k unique), so the leg stays
within the ~45 s seat budget shape. Elapsed time is printed.

## Verdict (CI-pending)

- **Hit (any family):** the channel is an index-bit-permuted read;
  the family name identifies the lane only. Scalar is never
  printed; integrator handles recovery under the standing law
  (never commit a hitting WIF/privkey).
- **hits=0 (expected):** bit-reversed / Gray-code / nibble-swap /
  index-rotation reads are dead as specified — 24 full-256 and
  16×2 arm-local index-bit permutations over first-low, all-low,
  full UTF-8, tone-byte and packed-tone streams, every window on
  the core/arm first-low and packed-tone streams, structured
  starts elsewhere, sel9 through permutation and inverse, BE+LE,
  as both k and d, conditional on seat 002's transcription. The
  shuffle/rotate hint would then not be an index-bit permutation
  of the row order in any of these forms.

Until CI prints on the integrating commit, the verdict is
**unverified**, not negative.

## Residual (not covered, must not be claimed closed)

- Non-core full orders (rotations, compositions, one-based) at
  non-structured window starts on first-low/tone streams; arm
  all-low and any arm UTF-8/tone-byte stream at non-structured
  starts; arm UTF-8 stream entirely.
- Index-bit permutations composed with arm interleaving
  (permuted A and B re-interleaved, or concatenated A-then-B as a
  256 order), and permutations of the complementary 247 rows.
- Other bit permutations of the index (arbitrary 8! bit-position
  permutations beyond the named swaps/reversals/rotations/Morton),
  Gray code with reflected variants per arm phase, and
  bit-reversal at other widths applied to the full 256 (e.g.
  9-bit reversal folded mod 256, which is not a permutation).
- Last-codepoint low-byte stream, tone pair values (second
  component), tone packed LSB-first or 2-bit, and sel9 assemblies
  read in permuted-position order rather than ascending s order.
- Permuting codepoints (not rows) by index bits over the 815
  all-low stream, and permuting within each row's codepoints.

## Next

If hits=0, the index-permutation lane is closed in its natural
forms; remaining reorder readings would need a stated generator
(author answer or a new hint) rather than more permutation
families. Fold the result into the Batch 10 synthesis dead list
alongside seats 026/034 as "reordering reads: stride/walk/
index-bit all dead", which strengthens the case that the scalar
is not a reordered contiguous read of the transcribed streams at
all.

## Traps avoided

Keyword-argument trap (the SyntaxError family that killed seats in
Batches 004/008): no keyword argument in `run.py` uses a Python
keyword as its name. No f-strings in either file; no count,
length, or census value is asserted that is not either proven in
ANALYSIS.md or exact by construction above (stream lengths
256/128/96/48 follow from the row counts; all-low/UTF-8 lengths
are never asserted). No shared-file edits, no commits by this
seat; only `experiments/093-bitrev-gray-index-reads/run.py` and
this file were written, and nothing was executed locally.
