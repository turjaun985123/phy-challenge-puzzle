# Seat 032 — Mirror-point algebra (arm-B neighbours of sel9)

Status: **designed, CI-pending.** No local execution was performed
(law). Counts below are exact by construction where marked;
assembly lengths, on-curve counts, unique counts and verdicts are
printed by CI on the integrated commit and are not asserted here.
A hit prints `HIT` + count only — never the scalar, never a mirror
body (a body is itself a scalar candidate), never its label.

## Hypothesis

Seat 003 proved the reading rules: the 9 significant `s` bytes are
1-based positions (11, 41, 43, 91, 137, 161, 171, 177, 217) into the
in-out A,B draw order, all odd (arm A); ascending draw order, one
low byte per codepoint, gives exactly the 32-byte body of H
(prefix `03`, on-curve). Seat 015 found no small relation among
H, Q, R, G and showed H is a fragile exact-length container, not a
checksum. Seat 030 ranked the arm-B mirror as a surviving channel
and tested it only as scalar exact forms; its Batch 04 ranking
item 2 asks for the mirror assembled **as a point** and tested
algebraically against H. If the author designed arm B as the
paired second channel ("no useless information", mirror pairing
is tone-robust), the neighbours of the selected 9 should assemble
under the same proven low-byte rule into a point M with a bounded
relation to H, Q, R or G, or an x-coordinate relation to `r`/`s`,
or the mirror body itself is `k`/`d`. If none of that holds over
the counted space below, the mirror-point reading is dead
conditional on the transcription, and arm B's role (if any) is
not a paired point.

## Method (`run.py`)

Pure stdlib, deterministic, exit 0 on a clean negative. Controls
asserted in-script (proven invariants only): 256 transcription
rows, arms alternating A/B, header 39, `s` bytes distinct/all-odd,
sel9 positions as above, low-byte body reproduces H byte-for-byte,
H decompresses on-curve, `mul_jac(1) == G`, `is_hit(1)` false.
No assembly length, on-curve outcome, or relation outcome is
asserted.

**Mirror assemblies**, ranked nearest-first (pure sides, then
exactly-one-neighbour choices, then s-order readings, then
arbitrary subsets, then the conditional expansion; within a tier:
9-glyph assemblies, full sel9 coverage, least displacement,
lexicographic positions). The unique neighbour positions are 17
(position 42 is shared by sel9 positions 41 and 43), all arm B:

| Tier | Assembly | Generated |
|---|---|---|
| 0 | Pure sides: all pos−1, all pos+1, sorted and s-order | 4 |
| 1 | Exactly one neighbour per selected (2^9 choices), sorted reading | 512 |
| 2 | Same 512 choices in s-byte order; both-neighbours (17 glyphs) sorted and paired in s order both ways | 515 |
| 3 | Every subset of the 17 neighbour positions whose low bytes total exactly 32 (subset-length DP over 2^17 = 131,072 subsets; bodies built only for length-32 subsets) | CI-printed |
| 4 | **Only if tiers 0–3 yield no length-32 on-curve body:** exactly one glyph per selected from pos−3, pos−1, pos+1, pos+3 (4^9 = 262,144 choices, length-filtered), sorted reading | conditional |

Bodies are deduplicated; CI prints per-tier unique / length-32 /
on-curve counts, the non-32 length histogram, and the 8 nearest
assemblies (positions, length, on-curve flag — never bodies).
Each distinct length-32 on-curve body defines M with canonical
prefix `03` (prefix `02` is −M; all coefficient ranges below are
symmetric, so both parities are covered). Deep algebra runs on
the 16 nearest such M, shallow algebra on up to 128.

**Algebra per M** (seat 015 notable format: identity-forced
combos excluded, every other target hit or `x(result) mod n == r`
prints a `notable_relation` line and increments the count):

1. Direct: M vs ±H, ±Q, ±R, ±G; `x_M mod n == r` (9 checks).
2. `a·H + b·M` vs {∞, ±G, ±Q, ±R, ±H, ±M} and `x mod n == r`:
   a, b ∈ −16..16 deep (1,089), −4..4 shallow (81). This covers
   H+M and H−M. Deep only: `a·M + b·Q`, `a·M + b·R`, `a·M + b·G`
   for a, b ∈ −8..8 (289 each), and triples `a·H + b·M + c·Q`,
   `a·H + b·M + c·R` for a, b, c ∈ −4..4 (729 each).
3. Small-shift lookups: H+M, H−M, M−H, 2M+H, 2M−H, H−2M, M+Q,
   M−Q, M+R, M−R against `c·base`, c ∈ −512..512, base ∈
   {G, Q, R, H} (40 lookups) plus `x mod n == r` per difference
   (10), via incremental-multiple tables.
4. Structured multiples (deep only): `c·M`, `c·(H+M)`, `c·(H−M)`
   for c ∈ ±{s, r, x_H, x_M, 2, 3, 9, 256, s⁻¹, r⁻¹, x_H⁻¹,
   x_M⁻¹, s/r, r/s} (≤28 scalars × 3 bases), same target set.
5. x-coordinate algebra vs `r`/`s`: `x_M` against 26 expressions
   in r, s, x_H (sums, differences, products, ratios, inverses,
   squares, doubles) modulo n and modulo p, plus 3 xor forms
   (55 checks); and primitive canonical linear relations
   `a·x_M + b·x_H + c·r + d·s ≡ 0 (mod n)`, a, b, c, d ∈ −4..4,
   a ≠ 0, gcd 1, first nonzero coefficient positive (count
   CI-printed; scalar multiples/sign flips of one relation are
   counted once).

**Mirror body as scalar.** The 512 nearest length-32 bodies
(on-curve or not) in 12 forms each (BE, LE, negation, inverse,
xor/add/sub against the H body integer both ways, ±s,
byte-interleave with H, halves swapped; ≤6,144 generated), the
128 nearest primary (tier 0–2) non-32 bodies in whole-BE/LE and
first-32/last-32/tiled forms, and y_M-derived scalars
(y_M, −y_M, x_M±y_M, x_M·y_M) for tested on-curve M. Scalars are
deduplicated globally; each unique scalar gets one `mul_jac`,
checked as k (`x mod n == r`, z-free) and as d (compressed point
equals target pubkey). A scalar landing on ±H or ±R counts as a
notable scalar relation (count only, no label). Overlap with seat
030's pure-side mirror exact forms is intentional and small; the
choice/subset bodies and point algebra are new.

Final lines print `relation_attempts`, `attempts` (relations +
unique scalars), `unique_scalars`/`unique`, `mul_count`,
`notable_relations`, `hits_k`, `hits_d`, `hits`, elapsed seconds.
Budget: ≤ ~7k scalar muls plus ≤ ~80k affine combo additions at
the caps — inside the 45 s seat limit by the seat 013/015
precedent (11,724 muls; 3,996 combos + ~370 muls).

## Verdict (CI-pending)

Three outcomes are distinguished by the printed counts, and none
is pre-judged here:

- **No length-32 on-curve mirror body even after the radius-3
  expansion** (`pool_on_curve=0`): the neighbours do not assemble
  into a point under the proven rules at radius 1 or 3 — the
  mirror-point reading is dead in this form, and the length
  histogram shows how far the pure sides land from 32.
- **M exists, `notable_relations=0`, `hits=0`** (expected): the
  mirror point, if assembled, has no bounded relation to H/Q/R/G,
  no small x-algebra against r/s, and its body is not k/d in the
  tested forms — mirror-as-point joins seat 015's negative, and
  arm B's channel (if any) is not algebraic pairing.
- **Any notable relation or HIT**: report the seat and count to
  the coordinator privately before extending any range; a k-hit
  still needs exact `z` to extract `d`, and a notable relation —
  not more searching — becomes the lead. Note the interpretation
  caveat printed by construction: if some M equals H exactly,
  many combo relations fire from that single fact and must be
  read as one discovery, not many.

## Next step

If negative: retire mirror-point algebra; the surviving arm-B
readings are non-point channels (lengths, gaps, walk extraction
through arm B — seat 030 ranking items 4 and 7), and the
error-robust canonicalization re-run (item 5), since every
exact-form death including this one is conditional on the
transcription. If the pure sides land at length 32 but off-curve,
that near-miss pattern (length fits, parity fails) is itself
evidence about author intent and should be reported as such
before any wider neighbour radius is tried.

Keyword-kwarg trap grep (`pass=`, `from=`, `class=`, `global=`,
`import=`, `return=`), f-string grep, and base64 grep: run before
handoff, results reported to the coordinator; `run.py` uses no
f-strings and no base64 by construction.
