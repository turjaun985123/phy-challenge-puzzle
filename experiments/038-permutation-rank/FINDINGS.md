# Seat 038 — Permutation-rank completion

Status: **designed, CI-pending.** No local execution (law). Generated
counts are exact by construction (formula below); unique-checked,
duplicates and hits are printed by CI. A hit prints `HIT` + family +
role + count only, never the scalar.

## Hypothesis

The shuffle reading (reported 🔀🔄 hint, "no hashing", "no useless
information") has been tested as byte streams (seat 009: codepoint-sort
permutation windows at start/centre/end), as the sel9 s-order key
(seat 027, exhaustive for p), and as plain base-sort Lehmer rank over
arm/full/complement (seat 030). What remains is the rank itself as the
scalar under every other author-plausible ordering of the 256 glyphs:
if the author encoded k (or d) as "the permutation that sorts the
spiral by X", the factorial-number-system rank of that permutation —
or its Lehmer digits read as bytes/integers — is a one-construction,
~4 ms solve that no prior seat enumerated beyond base-sort. This seat
completes that space; it does not re-run seat 009 windows, seat 027
p-shuffles, or seat 030's exact base-sort rank forms except where they
fall out of a family and are deduplicated.

## Method

Orders (111 by construction; CI prints the count). Each order is a
draw-order list vs a sorted-order list over the same distinct items;
both the permutation and its inverse are used throughout.

| Family of orders | Construction | Orders |
|---|---|---:|
| sorted-by-key | subsets {full 256, arm A 128, arm B 128, complement 247} × keys {base, base desc, full cps, cps sum, cp-length+base, cp-length desc+base, tone+base, tone desc+base, name, name-length+name} | 40 |
| sel9 sorted | sel9 × {base, cp-length+base, tone+base, name} (s-order itself is seat 027) | 4 |
| equivalence-class | seat 005 normalizations {strip_tone_vs, full_equivalence, full_first, base_only, base_gender_neutral, zwj_components}: glyphs ordered by class under {sorted-key, first-occurrence, class-size} class orders (full subset; arm/complement for full_equivalence + base_gender_neutral, first two variants), plus the distinct-class permutation (first-occurrence vs sorted-key) per normalization | 36 |
| arm-interleave | arms sorted within-arm by {base, cp-length+base, tone+base, name}, then AB-interleave, BA-interleave, A-block+B-block, B-block+A-block | 16 |
| grey-proxy | subsets {full, arm A, arm B} × transcription-derived proxies {tone, modifier count, UTF-8 length, low-byte sum, name length}, labelled `proxy_grey_*` in code | 15 |

**Grey ranks are proxies, not PNG grey — labelled as such.** Deriving
per-cell grey ranks from `assets/puzzle.png` in stdlib is seat 016's
pipeline (PNG decode + blob finding + fitted phyllotaxis assignment,
240/256 cells covered, fitted parameters not published as constants);
re-running that fit here is neither bounded nor new, and seats 016/029
already showed tone-vs-grey is chance-level, so true grey-rank order
is a null-leaning channel whose honest test needs seat 016/029's
per-cell grey table as input, not a re-derivation. The proxies test
the transcription-side quantities a grey order would correlate with
if it carried data. A negative here does **not** close true PNG
grey-rank order; it closes the proxies.

Candidates per order (both permutation directions):

- `rank_int` (16/order): exact Lehmer rank, negation, complement
  (m! − 1 − rank), negated complement, digit-reversed factorial
  value, its negation, byte-reversed rank (mod 2^256), its negation.
- `digit_forms` (24/order for m ≥ 32, 16 for sel9): first-32 and
  last-32 Lehmer digits as bytes BE/LE, XOR-fold BE/LE, whole digit
  stream as a big/little-endian integer, first-9/last-9 and
  first-32/last-32 digits as factorial-weighted integers. Sel9 digit
  streams are tiled to 32 bytes instead of windowed.
- `lehmer_sliding` (core orders only: 4 subsets × {base,
  cp-length+base, tone+base} = 12 orders): **every** sliding 32-digit
  window — 225 (full) + 97 (arm A) + 97 (arm B) + 216 (complement)
  = 635 offsets per key, 1,905 offsets total — each as bytes and as
  a factorial-weighted integer: 3,810 generated.

Generated total by construction: 107 orders with m ≥ 32 × 40 +
4 sel9 orders × 32 + 3,810 sliding = **8,218** (if a normalization
collapsed below 32 classes the digit-form count for that order drops;
CI prints class counts and the exact generated total, and a 9,000 cap
is asserted in code either way). Scalars are deduplicated globally;
each unique scalar gets one `mul_jac`, checked as k (x mod n == r,
z-free) and as d (compress == target). Comparable mul count to seat
013's ~11.7k windows, so expected well under the 45 s seat limit;
CI prints elapsed.

Controls asserted in code (proven facts only): header 39, s bytes
all odd and distinct, sel9 low bytes == H body byte-for-byte, H
on-curve, `mul_jac(1)` == generator, Lehmer machinery on synthetic
permutations ([2,0,1] → digits [2,0,0], rank 4; identity rank 0;
reverse-4 rank 23), equivalence class counts full_equivalence = 153
and base_gender_neutral = 129 (ANALYSIS.md census). Any control
failure invalidates the run. All results are conditional on the
seat 002 transcription.

Keyword-kwarg trap grep over both files: see seat report (clean at
write time; re-grepped before integration).

## Verdict

CI-pending; expected **hits = 0** (every prior structured family has
returned 0, and rank scalars are a low-prior encoding: the author
would need the solver to guess the exact sort key, subset and rank
convention). If CI confirms 0, permutation-rank is dead in its
author-plausible forms — sorted-by-base/cp-length/tone/name,
equivalence-class, arm-interleave and grey-proxy orders, rank
integers with negations/complements/reversals, and Lehmer-digit
windows (sliding, first, last) as bytes and integers — conditional
on transcription fidelity. Combined with seats 009/027/030 that
retires the shuffle-as-rank reading; 🔀 then most plausibly describes
the sel9 selection itself (seat 003). A hit would identify k
(r-match) or d (oracle) directly, with the family naming the reading
class.

## Next

1. True PNG grey-rank order remains open by design: it needs seat
   016/029's per-cell grey values exported as data (mean/median grey
   per draw index), after which grey-sorted rank + Lehmer windows
   are a 1-order addendum to this seat's machinery. Do not re-derive
   grey from pixels inside a rank seat.
2. If hits = 0, do not widen the sort-key menu (more keys = weaker
   claim per candidate); the remaining order-adjacent space is
   seat 027's leftovers (p over complementary-247 chunks,
   transposition over text) and error-robust re-runs on a repaired
   transcription (Batch 04 seat 5 in seat 030's ranking), since
   every rank here is exact-form and tone/name keys are fragile to
   the ~3% recoloring disagreement.
3. Rank-of-rank / iterated sorting (sort by rank under one key, then
   re-rank under another) is deliberately excluded: no author hint
   supports composition, and it multiplies the key menu quadratically.
