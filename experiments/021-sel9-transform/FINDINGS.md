# Seat 021 — sel9 transform family, completed

Status: **designed, CI-pending.** No local execution (law). Counts
below are exact by construction where marked, otherwise estimates;
CI prints the measured generated/unique/hit counts. A hit prints
`HIT` + count only — never the scalar, never a WIF.

## Hypothesis

Seat 003 proved the reading: the 9 significant `s` bytes
`5b 89 0b 29 2b a1 ab d9 b1` are 1-based positions into the in-out
A,B draw order; all 9 are odd, so all 9 selected glyphs sit on arm A
(positions 11, 41, 43, 91, 137, 161, 171, 177, 217). In ascending
draw order, one low byte per codepoint, they give exactly the
32-byte body of the inside-out point H (`03 || body`). Seat 020's
construction simulation ranked the sel9 family most consistent with
all published constraints (s explained as pointer, H as checkpoint,
tones load-bearing, robust to the author's ~3% recoloring error,
no-hashing/4 ms compatible) — but the exact body as `k` is already
refuted (seats 001/009, and 020's 46 exact forms), conditional on
the 9 glyphs being transcribed exactly. So if sel9 is the author's
path, `k` (or `d`) is a **transform** of the 9 selected glyphs.
This seat enumerates that transform space systematically, completing
the family seat 020 left surviving.

## Method

`run.py` loads seat 002's `transcription.csv`, asserts the 9 selected
glyphs are arm A and codepoint-identical to seat 003's table, asserts
the low-byte body reproduces H byte-for-byte, then generates
candidates in six families. Every candidate is reduced mod `n`,
deduplicated globally by scalar value, and checked once with
`oracle.mul_jac`: **k-role** iff `point.x mod n == r` (z-free),
**d-role** iff `oracle.compress(point)` equals the target pubkey —
exactly `oracle.is_hit`'s predicate, with affine `is_hit` run as
confirmation on any d-hit and once on control scalar 1 (per-candidate
affine `is_hit` would blow the time budget for no extra information;
same pattern as seat 013).

1. **Streams** — orders {ascending, descending, s-byte order,
   reversed s order} × filters {full, base only, skin stripped,
   ZWJ/VS16 stripped, skin+ZWJ+VS16+gender stripped, base+skin} ×
   encodings {low byte, UTF-8, UTF-16BE/LE}, plus full-filter
   codepoint 16/24/32-bit BE/LE, minimal BE/LE, middle/high bytes,
   nibble-swap, bit-reversed and complemented low bytes, per-emoji
   codepoint reversal, BOM prefixes, hex/base64 ASCII of the body.
   Reductions per stream: whole-stream BE/LE integer mod n,
   first/last 32 bytes, tiling repeats to 32 bytes (forward and
   reversed), zero- and s-padded readings.
2. **Rotations** — every byte rotation of the canonical streams
   (low-byte in all 4 orders, UTF-8/UTF-16BE/LE in ascending and
   s order, base-only, s bytes, positions) read to 32 bytes by
   window or tiling, BE (and LE for low-byte); all 255 nontrivial
   256-bit rotations of the ascending, s-order and reversed bodies;
   shifts by 1–32, 64, 96, 128, 192.
3. **Chunk permutations** — the 9 per-glyph low-byte chunks under
   structured permutations of the ascending and s orders: identity,
   reversal, even/odd deinterleaves, dihedral rotations/reflections,
   all 36 pairwise swaps, all 72 single-chunk relocations; each also
   with every chunk byte-reversed, BE and LE. Plus sort-by-key chunk
   orders (chunk length, base codepoint, chunk lex order, codepoint
   sum, skin tone; both directions) and their 9 rotations/reflections.
4. **Body ops** — bytewise XOR/add/sub of tiled pads (s bytes and
   reversed, positions ascending and s order, chunk lengths, skin
   tones, index ramps) on all 4 order bodies; reversal, sorted bytes,
   deinterleaves, half-interleave, 4×8/8×4/2×16/16×2 transposes,
   16/8/4-byte XOR and sum folds tiled to 32; all 256 XOR constants
   and all 256 add constants on the ascending body (subtraction is
   addition of 256−c); scalar arithmetic on the body integer:
   ±/XOR with s, positions, `r`, target x; XOR/add/sub of s and
   position integers shifted by every byte offset; small multiples
   `a·body`, `a⁻¹·body`, `a·body + b` for a = 2..32,
   b ∈ {±1, ±s}; body inverse, square, negation.
5. **Folds and weighted sums** — XOR/sum/alternating folds of the
   canonical streams to 32/16/8/4/2/1 bytes (tiled and raw),
   polynomial rolling folds (bases 2, 31, 37, 131, 257, both
   directions); per-glyph integer readings (chunk BE/LE, codepoint
   sum, base codepoint, low-byte sum, UTF-8 integer) combined by
   sum/product/XOR and by weights {1, index, index+1, position,
   s byte, chunk length, 256^i, 256^(8−i)} in ascending and s order;
   fixed 8-byte padded chunk concatenation; codepoint-level
   position/s-byte/index-weighted sums; decimal and hex string
   readings; tone/length/position/s sequences as byte streams with
   rotations.
6. **H-derived scalars** — Hx, Hy, negations, sum/difference/product/
   squares/inverses, ±/XOR s, ±1, prefix-byte readings
   (`03||body`, `02||body`, `body||03`, `body||02`); x/y/−x of
   `m·H` and `m·(−H)` for m ∈ {1..32, positions, s bytes, s, r};
   x/y of `H ± G`, `H ± Q`, `H ± R`.

Explicitly **not** covered, by design: all 9! = 362,880 chunk
permutations (only the structured subset in family 3 — the full set
is ~60× this seat's candidate count and needs a native EC check, not
pure Python inside 45 s); single-glyph substitution neighbourhoods
at the 9 positions (the error-neighbourhood seat); hash-of-stream
readings (author: "no hashing" — polynomial folds are included as
folds, not as a hash grind); arbitrary affine `a·body + b` beyond
the bounded set in family 4.

## Counts

Generated candidates by family (CI prints measured values):

| Family | Generated |
|---|---|
| streams | ~1,070 (estimate; window vs tiling branch depends on stream length) |
| rotations | 1,887 (exact: 834 canonical byte rotations + 72 short-sequence + 765 bit rotations + 216 shifts) |
| chunk_perms | ~1,200 (estimate; permutation set deduplicated in code, sort-order part exactly 360) |
| body_ops | 1,133 (exact) |
| folds | 512 (exact) |
| weighted | ~470 (estimate) |
| h_derived | 290 (exact, assuming no `m·H` is the point at infinity) |
| **total** | **~6,550 generated, unique printed by CI** |

Unique scalars are deduplicated globally before checking (first-seen
family attribution printed per family); one `mul_jac` per unique
scalar serves both roles, so attempts = unique count with 2 role
checks each. A guard asserts unique < 20,000 (seat 013 checked
11,724 unique inside the same CI budget). Overlap with seat 020's 46
exact forms is intentional — this seat is the completion superset;
within-seat duplicates are removed exactly, cross-seat duplicates
are not tracked. Exit 0 on a clean negative.

## Verdict

**CI-pending; expected `hits_k = 0, hits_d = 0`.** If CI confirms
hits = 0, the sel9 transform family **as enumerated here** is dead
conditional on the 9 selected glyphs being transcribed exactly
(arm A, modifiers load-bearing, per seat 003): no documented
encoding, order, reversal, rotation, tiling, fold, XOR/add combo,
H-derived scalar, or position-weighted sum of the 9 glyphs is `k`
or `d`. That would leave exactly three sel9-shaped survivors:
(a) a full 9! chunk permutation outside the structured subset,
(b) ≥1 of the 9 glyphs among the author's ~3% recoloring errors
(error neighbourhood), or (c) an unenumerated transform class
(hash-of-stream against the author's word, wide affine, or a
transform keyed by data outside the 9 glyphs). A hit in either role
prints `HIT` + count only and is reported privately to the
coordinator; a k-hit still needs exact `z` to extract `d`.

## Next

1. If hits = 0: the error-neighbourhood seat (single-glyph
   substitutions at the 9 positions — tone ±1, gender flip,
   VS16/ZWJ variants) becomes the highest-value sel9 test, since
   this seat closes the exact-transcription transform space.
2. Full 9! chunk-permutation sweep only with a native/fast EC
   r-match check (362,880 muls is trivial natively, infeasible in
   pure-Python CI); chunk-permutation structure here (swaps,
   relocations, dihedral) is the author-plausible subset meanwhile.
3. Arm-A-only assemblies (seat 020 ranking #2) if both sel9 seats
   close negative — all-odd `s` still says arm A is special even
   if the 9-glyph reading is only a checkpoint.
