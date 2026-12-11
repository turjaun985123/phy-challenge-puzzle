# Seat 027 — s-permutation: the order of the s bytes as data

Status: **designed, CI-pending.** No local execution (law). Counts are
exact by construction in terms of the deduplicated permutation count
U (CI prints it); a hit prints `HIT` + label + count only, never the
scalar.

## Hypothesis

Seat 003 proved the s bytes as a **set**: 1-based positions
{11, 41, 43, 91, 137, 161, 171, 177, 217}, read in ascending draw
order, codepoint low bytes = the 32-byte body of point H. Seat 020
flagged the residue: s itself is **not sorted** — if the author had
picked 9 positions as a set, ascending order is the natural way to
write them into s. The unsorted order is therefore either payload
(a permutation instruction, fitting the reported 🔀🔄 shuffle/rotate
hint and "no useless information") or an artefact of generating the
bytes before deriving positions. This seat exhausts the
author-plausible readings of the order. It does not re-run seat 013
contiguous windows, seat 014 complementary-247 shuffles, or seat 020
exact sel9 forms (s-order chunks, body rotations by sum(s)/s₀/9,
tiled s) except where they fall out of a family and are deduplicated.

## The permutation, exactly

s = [91, 137, 11, 41, 43, 161, 171, 217, 177]; sorted =
[11, 41, 43, 91, 137, 161, 171, 177, 217].

- Rank order **p = [3, 4, 0, 1, 2, 5, 6, 8, 7]** (p[i] = rank of
  s[i] among sorted s). Inverse p⁻¹ = [2, 3, 4, 0, 1, 5, 6, 8, 7].
  Both directions are tested throughout, since "sorted-order
  mapping" is ambiguous about which side the author applied.
- **Lehmer code [3, 3, 0, 0, 0, 0, 0, 1, 0]**; factorial rank
  **136081** of 362880 (rank of p⁻¹: 92161).
- **Inversions 7 (odd permutation)**; left-greater inversion vector
  [0, 0, 2, 2, 2, 0, 0, 0, 1].
- **Cycles (0 3 1 4 2)(5)(6)(7 8)**, order 10. Structure worth
  noting: the first five s bytes are the five smallest positions
  rotated (91, 137, then 11, 41, 43), positions 5–6 (161, 171) are
  already in place, and the last two (217, 177) are swapped. The
  disorder is concentrated, not uniform — consistent with a small
  deliberate shuffle, and equally consistent with chance (7
  inversions is unremarkable for a random 9-permutation; mean 18,
  so if anything s is *closer* to sorted than random).
- Displacement s[i] − sorted[i] = [80, 96, −32, −50, −94, 0, 0, 40, −40].

`run.py` asserts these descriptors (Lehmer reconstruction, unrank
roundtrip, cycle lengths [1,1,2,5], rank, inversion count, p¹⁰ = id)
and that the sel9 body equals the claimed H body, so a transcription
or arithmetic slip fails CI loudly instead of silently testing the
wrong family.

## Method

Permutation key set (labelled, deduplicated by value, U ≈ 18 unique
expected): powers p¹…p⁹, identity (control), p⁻¹, reverse,
p∘reverse, reverse∘p, argsort of s descending / displacement /
Lehmer code, and factorial unrankings of rank, its complement,
the Lehmer digits at low factorial weights, and the inversion
vector read as a factorial number. Several labels coincide by
algebra (p⁹ = p⁻¹; unrank(rank) = p; unrank(complement) =
reverse∘p) — deduplication is by value, CI prints U.

Streams: sel9 body (32 B), arm-A low, arm-B low (control), full
low, arm-A base, full base — low byte per codepoint / first
codepoint low byte, from seat 002's `transcription.csv`.

Families (generated counts; U = unique perms):

| Family | Construction | Generated |
|---|---|---|
| sel9 chunk permute | 9 emoji chunks (sorted-order and s-order chunk lists) permuted by each key, plus whole-stream reverse | 4U |
| stream shuffle | each key applied to each of 6 streams in 3 geometries — groups of 9 bytes, 9 contiguous blocks, residue classes mod 9 — extracting first32 / last32 / XOR-fold | 54U |
| glyph shuffle | arm-A and full glyph lists permuted in groups of 9 glyphs, then low stream, same extracts | 6U |
| derived scalars | 12 descriptor numbers (rank, rank⁻¹, 9!−rank, Lehmer/p/p⁻¹/inversion vectors in base 9, sum/xor/product of s, s and sorted-s as integers) direct, negated, inverted mod n | 36 |
| derived offsets | those 12 as add / subtract / XOR / multiply offsets on 6 bases (body BE/LE, s, sorted-s, arm-A and full XOR-folds) | 288 |
| shuffled windows | arm-A/full low streams shuffled by p/p⁻¹ (groups9, blocks9), 32-byte windows at 5 rank-derived offsets | 40 |
| body rotations | 16 amounts (the 9 s bytes + rank mod 256/32, sum(s) mod 256, Lehmer/p base-9 mod 256, inversions, cycle order): body byte-rotate L/R, 256-bit scalar rotate L/R | 64 |
| chunk rotations | each sel9 chunk byte-rotated by its per-position amount (sorted-s, s-order, p, Lehmer sequences; both directions) | 8 |
| per-byte bit rotations | amount sequence (s-order, sorted-s, p, p⁻¹, Lehmer, inversion vector) tiled over sel9 body / arm-A low / full low; amount mod 8 L/R and (mod 7)+1 L; extracts for the long streams | 126 |
| vector tiles | p, p⁻¹, Lehmer, inversion, displacement mod 256 tiled to 32 B, forward/reverse, plus ASCII-digit tiles for p and Lehmer | 12 |

Total generated = 64U + 574 ≈ **1,726** at U = 18. Scalars are
deduplicated globally (identity-key shuffles and fold invariants
collapse); each unique scalar gets **one** Jacobian multiplication,
checked as k (x mod n == r, z-free) and as d (compress == target).
Pure stdlib, deterministic, no candidate hashing. Expected runtime
well under 45 s (~1.7k muls, comparable to seat 020's ~1,250).
Exit 0 on a clean negative; per-family generated counts, unique
checked, duplicates, invalid, hits and elapsed are printed.

Deliberately excluded: rank as a plain window offset into
*unshuffled* streams (seat 013's window space), s bytes tiled as a
scalar (seat 020), and any search over all 9! permutations — the
author-plausible key set above is the hypothesis; a blind 362,880
× stream grind would be a different, much weaker claim.

## Verdict

CI-pending; expected **hits = 0** (every prior structured family has
returned 0, and the permutation's near-sorted shape gives no strong
prior that order is payload). If CI confirms 0, the s-order-as-data
reading is dead in its author-plausible forms: chunk/block/group/
residue shuffles under p and its derived keys, rank-derived scalars
and offsets, and s-bytes-as-rotation-amounts, over sel9/arm-A/full
streams, conditional on transcription fidelity. That would push
the explanation toward seat 020's alternative — bytes generated
first, positions derived — and retire 🔀🔄 as a chunk-shuffle
instruction (it may still describe the selection itself, seat 003).
A hit would instead identify k (r-match) or d (oracle) directly;
the label printed would name the exact reading.

## Next

1. If hits = 0: fold this into the Batch 03 synthesis as the
   s-order closure; do not re-grind 9! without new evidence.
2. Remaining order-adjacent readings not covered here, in rough
   plausibility order: p applied to the *complementary 247* chunk
   order (seat 014 territory, needs coordination), p as a
   transposition cipher over the signed text / meta-clue, and
   Lehmer digits as per-chunk *bit* rotations (only byte rotation
   per chunk is tested here; per-byte bit rotation is tested on the
   concatenated body).
3. The near-sorted shape (7 inversions vs mean 18) is itself weak
   evidence about construction: worth one line in the synthesis —
   either the author shuffled lightly, or s was sorted-then-tweaked
   (e.g. parity/header grinding, seat 020), which would explain
   both the rotation of the first five and the final swap.
