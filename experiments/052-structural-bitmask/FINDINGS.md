# Seat 052 — Structural bitmask byte stream

Status: **designed, CI-pending.** No local execution was performed
(CI-only law). Generated counts below are exact by construction and
asserted in `run.py`; unique counts and hits are printed by CI on
the integrating commit. A hit prints `HIT` + family only — never
the scalar, never a WIF.

Labels: **[PROVEN]** CI-checked in this repo or arithmetic ·
**[CLAIM]** author/community statement · **[INFERENCE]** follows
from labelled premises.

## Hypothesis

One byte per emoji row built from sequence-syntax bits forms a
256-byte stream whose 32-byte windows, folds, or sel9 tilings
contain `k` or `d` **[INFERENCE — the lane seat 050 proposed]**.
Why it survives the dead list: prior streams read codepoint values
(low bytes 013, UTF-8/16/32 017, class ids / tone rank 018, arm-A
streams 023, name metrics 040, per-row aggregates 050) or emoji
metadata (044 lane); the *syntax* of the transcribed sequences —
which optional components each sequence carries — was never read
as data. The count 256 gives exactly one byte per row, and syntax
bits are recoverable from the image without identifying the exact
glyph, which fits a solver-side reading rule. Against: syntax is
largely determined by glyph identity, so this channel carries
little information beyond the glyphs themselves; and under the
subset-rejection pipeline (P1) `k` may not be a contiguous stream
at all. This seat closes the bounded form below, not every syntax
encoding.

## Method

Canonical byte per row, bit `i` = feature `i` (LSB first):

| Bit | Feature |
|---|---|
| 0 | has skin-tone modifier U+1F3FB–U+1F3FF |
| 1 | has ZWJ U+200D |
| 2 | has VS16 U+FE0F |
| 3 | has gender sign U+2640 or U+2642 |
| 4 | multi-codepoint sequence |
| 5 | has facing-right U+27A1 (present in the transcription; census printed by CI, asserted nonzero) |
| 6 | has a person base (heuristic ranges U+1F466–U+1F487, U+1F9D1–U+1F9DD plus an explicit singles list in `run.py`; documented heuristic, not ground truth) |
| 7 | arm A |

Assignments (16): canonical; inverted (`~byte`); 10 bounded
bit-position permutations of canonical (byte rotations 1–7, bit
reversal = MSB-first reading, swaps of bit pairs (0,7) and (3,4));
4 tone-value variants with tone value 0 = none, 1–5 =
U+1F3FB–U+1F3FF (value in low 3 bits, in high 3 bits, Gray-coded
in low 3 bits — each with zwj/vs16/gender/multi/facing in the
remaining 5 bits — and tone split into present/parity/high bits
above the same 5 features). Full 8! permutation space is
deliberately not run; the bounded set covers rotations, reversal,
and two swaps.

Streams and reads: canonical over full / arm A / arm B, each
forward and reversed, every 32-byte window as BE and LE scalars;
inverted over full and reversed likewise; permutations and tone
variants over the full stream, BE windows; XOR-fold and add-fold
(byte-wise mod 256, position `i mod 32`) of all 22 streams above
to 32 bytes, BE+LE; sel9 bytes under all 16 assignments, ascending
and s-order, tiled 9→32, BE+LE. Every unique candidate is checked
once with `mul_jac` as `k` (`x mod n == r`, z-free) and as `d`
(compressed point == target pubkey) **[PROVEN algebra]**.

Controls asserted before any candidate: header 39; sel9 positions
exactly 11, 41, 43, 91, 137, 161, 171, 177, 217, all arm A, `s`
bytes all-odd and distinct; sel9 low bytes == H body
byte-for-byte and H on-curve **[PROVEN, seat 003]**; arms 128/128;
`mul_jac(1)` == generator; every feature census strictly between
0 and 256 rows (no dead or constant bit). Any control failure
invalidates the run.

## Counts

| Family | Construction | Generated |
|---|---|---|
| `canonical_window` | 2 endian × 2 directions × (225 full + 97 arm A + 97 arm B windows) | 1,676 |
| `inverted_window` | 2 endian × 2 directions × 225 | 900 |
| `perm_window` | 10 permutations × 225 BE windows | 2,250 |
| `tone_window` | 4 tone variants × 225 BE windows | 900 |
| `fold` | 22 streams × 2 folds (XOR, add) × 2 endian | 88 |
| `sel9_tiled` | 16 assignments × 2 orders × 2 endian | 64 |

Total generated **5,878** (asserted in code). Unique candidates
(after global dedup, zero excluded) and oracle muls are the same
number, ≤ 5,878, printed by CI; expected runtime well under the
45 s seat limit at ~5.9k Jacobian muls. Hits printed by CI;
expected `hits=0`, exit 0.

## Verdict

CI-pending. If CI prints `hits=0`: the structural-bitmask reading
is dead in the bounded form above — canonical/inverted syntax
bytes in all stream orders and both endians, 10 bit permutations
and 4 tone encodings in full-stream BE windows, folds, and sel9
tilings — conditional on the transcription. Residuals explicitly
not covered, so no future seat should claim more: arm/reversed/LE
windows for permutation and tone assignments; the remaining
8! − 11 bit permutations; alternative person-base definitions;
gender-sign *value* (♀ vs ♂) and facing *direction* variants as
separate bits; per-component-count bytes (e.g. codepoint count
itself). If CI prints `HIT`, the family name is the deliverable
and the scalar is never printed.

## Next

- If negative: syntax-as-data joins the dead list in this form;
  do not re-run with more permutations without a named reason —
  the residual permutation space is the same unnamed-transform
  trap as P4. The gender-value bit is the only residual with a
  distinct mechanism (♀/♂ is a value, not a presence) and could
  ride along in a later synthesis seat at near-zero cost.
- Batch 06 siblings (051 H y-coordinate, 053 novelty bitstreams,
  054 r/hash160 selectors) are independent of this result; a hit
  in any of them pre-empts this lane's residuals.
