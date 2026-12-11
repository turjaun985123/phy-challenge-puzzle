# Seat 121 (Batch 13) — Meta operation-triple exhaustion certificate

Status: **designed, CI-pending.** No local execution was performed
(CI-only law; write + grep + parse only). Counts below are exact by
construction and asserted in `run.py`; unique/hits/elapsed become
final only when CI prints them on the integrating commit. A hit
prints `HIT` + generating label + role only — never the scalar,
never a WIF.

Labels: **[PROVEN]** CI-checked in this repo or arithmetic ·
**[CLAIM]** author/community statement · **[INFERENCE]** follows
from labelled premises.

## Hypothesis

Seat 110 pre-registered meta retirement as three conjuncts
**[PROVEN, experiments/110 FINDINGS]**: (1) conditional
step-enumeration and third-step lanes negative; (2) Batch 12
meta-letter arm interleaving (112) negative; (3) the enumerated
operation-triple space over the s→H pipeline printed with its size
and exhausted. Seat 120 applied the criteria: conjuncts 1–2 met
(101/102 negative actual, 112 then conditional, now negative
actual in Batch 12), conjunct 3 **unmet** — 101 tested operation
*pairs* (reversal × half/rot, 2,940 generated), 102 a typed
3-step grid (order × value × assembly, 1,868), 105 the phrase as
extraction parameters (14,214); none printed and exhausted an
enumerated op-triple space as a certificate **[PROVEN, seat 120]**.
Hypothesis under test: the phrase `gvonys fhelucrM kbZ` (6-8-3,
17 letters, capitals M/Z **[PROVEN]**) exhibits three steps
**[CLAIM, author via seat 091 quoted context: "The third one
helps as well"]**, and applying some triple of named operations
to the proven s→H pipeline surfaces yields the secret scalar in
role k, d, or c (`c*R == Q`). This seat is the conjunct-3
certificate: declare the operation set, print the triple-space
size, exhaust it in all three roles.

## Declared operation set (finite, explicit)

The set is the union of the named step readings in seats 101/102,
so the certificate covers every operation those seats named, in
compositions they did not run. 25 ops **[PROVEN by enumeration in
`run.py`, names printed by CI]**:

| Group | Ops (count) | Reading |
|---|---|---|
| Order | identity, reverse, within6, within8, within3, blocks6, blocks8, blocks3, centre_out, outside_in, evens_odds, odds_evens, riffle_shuffle (13) | reversal family (101 step 1; block sizes 6/8/3 from word lengths) + riffle shuffle (102; shuffle half of the deleted 🔀🔄 post **[CLAIM, second-hand]**) |
| Rotate/value | rot_pos13, rot_pos_minus13, rot_half, rot128, byte_add13, byte_sub13, byte_xor13, byte_atbash, alpha_rot13, rot13_mixed, atbash_mixed, xor_mz_mask (12) | half/rot family (101 step 2: M=13, Z=26, half-turn) + 102 value variants (rot13/atbash acting on non-alpha bytes, cycling M/Z xor mask from the capitals) |

Assemblies to 32 bytes (102 set, 5): first32, last32, centre32,
fractional_sample, equivalence_dedupe_tile (short streams tiled).

Named pipeline surfaces (8): `s_draw` (9 s bytes, draw order),
`sel9_sorted` (9 sorted positions), `H_body` (32 bytes),
`full_first` (256 first-codepoint low bytes), `armA_first` /
`armB_first` (128 each), `full_allcp` (all-codepoint low bytes,
length printed by CI), `meta_a1z26` (17 values). Anchors asserted:
header 39; s bytes `5b890b292ba1abd9b1` all odd/distinct; sel9
11, 41, 43, 91, 137, 161, 171, 177, 217 all arm A; sel9 rows'
all-codepoint low bytes == H body, on-curve, prefix `03`, no zero
byte; arms 128/128; phrase 6-8-3 / 17 distinct / capitals at
indices 13, 16; `mul_jac(1) == G`; R x == r even y; Q
decompress/recompress; synthetic op controls (permutation
property for all 13 order ops, known small-input outputs,
rot128 = identity on 32 bytes — a declared degeneracy of the H
triple space, counted in the space, not hidden).

## Method and counts (by construction; unique/hits printed by CI)

| Family | Construction | Generated |
|---|---|---|
| `triple_H_body` | all ordered triples **with repetition** from the 25-op set, applied left to right to the H body, read big-endian: 25³ | 15,625 |
| `typed_s_draw`, `typed_sel9_sorted`, `typed_H_body`, `typed_full_first`, `typed_armA_first`, `typed_armB_first`, `typed_full_allcp`, `typed_meta_a1z26` | typed triples order (13) × value (identity + 12 = 13) × assembly (5) per surface: 845 each | 6,760 |
| **Total** | | **22,385** |

`run.py` prints the certificate header before generating:
declared op names, `triple_space_H=15625`, `typed_per_stream=845`,
`typed_streams=8`, `typed_space=6760`, `total_generated=22385`,
`roles=k,d,c`. Per-family generated counts and the total are
asserted (arithmetic only); unique, duplicates, skipped-zero,
oracle muls (= 2 × unique, asserted), hits per role and elapsed
are printed, never guessed-asserted. Global dedup by scalar mod
n; first generating label owns hit attribution, and the label
names the exact op triple (or typed triple + surface), so a hit
identifies the three steps. Every unique scalar is checked via
`oracle.mul_jac` in three roles: k (`x(kG) mod n == r`), d
(compressed point == target pubkey, same multiplication), c
(`c*R == Q`). No candidate hashing. Deterministic, pure stdlib,
exit 0 on a clean negative; worst-case oracle work is
2 × 22,385 muls before dedup, in line with prior ~20k-unique
seats inside the CI budget **[INFERENCE from seats 105/111]**.

Why this is not already dead: 101 composed pairs, not triples,
and never riffle/102-value variants; 102 composed typed triples
but only 7 orders × 4 values × 5 assemblies over other streams,
never the 101 block/centre-out/deinterleave orders, the
rotate-position ops, or ordered triples in any order with
repetition (e.g. reverse∘byte_xor13∘reverse is in this space and
in neither predecessor); 105 tested parameters, not operations.
Overlap is honest: identity-containing triples re-cover some
101/102 candidates, which dedup absorbs; the certificate's value
is the printed, exhausted space, not novelty of every candidate.

## Verdict scope (conditional on CI)

- **If CI prints a HIT**: label + role name the exact triple and
  surface; meta is confirmed per seat 110 (enumerated triple hits
  in some role), the three steps are identified, coordinator
  escalates immediately, scalar never printed. Exact `z` is
  already recovered (seat 116), so a k hit also yields d by
  algebra — by the coordinator, not printed here.
- **If CI prints hits=0**: conjunct 3 is met and meta **retires
  as steps-exhausted** per seats 110/120 — explicitly *not*
  re-closed as bait (019), and no further meta seat without
  author input (Q10b). The scope of that retirement is exactly
  this certificate: **the declared 25-op set**, in ordered-triple
  form on the H body and typed-triple form on the 8 named
  surfaces, big-endian reads, the 5 named assemblies. It does
  **not** exhaust operations outside the declared set — keyed
  shuffles needing an unknown key, geometric spiral-angle/radius
  orderings, Caesar shifts other than 13, affine maps, strides,
  period-17 masks, parameter extraction (101/102/105 covered
  named subspaces of several of these, not their triple
  compositions), little-endian reads, signed-text or tone/grey
  streams as typed surfaces, or a step acting on image geometry
  rather than byte streams. A negative also remains conditional
  on the single community transcription (seat 114: sel9/arm-A
  survive the second transcription; H rests on the FE0F
  standardisation at row 171). Anyone reviving meta must name an
  operation outside the declared set or obtain author input;
  re-gridding inside it is closed.

## Next step

1. Coordinator: append CI generated/unique/duplicates/hits per
   role/elapsed here; on hits=0 record meta retired
   (steps-exhausted, declared-set scope) in ANALYSIS.md and
   strike meta from Batch 14 ranking per seat 120.
2. Q10b (which three steps) stays in the author pack: an author
   answer naming steps outside the declared set would reopen
   meta legitimately; naming steps inside it would contradict
   this certificate and indict the transcription or surfaces.
3. No follow-up seat is proposed from this one either way: a hit
   solves/escalates, a negative closes the lead.

Keyword-kwarg trap grep over `run.py` and this file: clean
(verified by grep before delivery). No f-strings in `run.py`.
