# Seat 018 — equivalence streams (Batch 02)

Status: **UNVERIFIED locally** (CI-only law; no local execution). Every
exact count below that is not an arithmetic identity is printed by
`run.py` in CI and must be pasted back here on green. Hits: unknown
until CI; `run.py` prints `hits=<n>`, `k_matches=<n>` and `HIT` + label
only, never a scalar.

## Hypothesis

Batch 01 (seat 005) proved two class structures over the 256-emoji
in-out A,B transcription: **full equivalence** (strip tone / VS /
gender sign + person-map / hair / direction, roles kept) = **153**
classes, and **base + gender-neutral** (first codepoint, person-mapped)
= **129** classes.

129 is suspicious: 129 = 128 + 1, and 256 − 129 = 127 repeat positions,
mean class size 256/129 ≈ 1.984 — almost exactly pairing. Three
readings, in order of interest:

1. **Pow2+1 / coin:** 128 real classes (7-bit ids, one per byte-value
   pair) plus one extra class — the gold coin at the spiral centre is
   the natural candidate for the "+1", or one glyph whose base was
   misread through grayscale (author: recoloring ~97% close).
2. **Pairing with defects:** the design is 128 pairs and the observed
   129 is pairing plus transcription error (a split pair + a merged
   pair, etc.). The class-size distribution decides how far from
   perfect pairing we are: `pair_deficit = Σ|size − 2|` is printed.
3. **Coincidence:** base codepoints of a hand-picked emoji set just
   happen to land near 128 distinct; 153 (= 128 + 25, mean size 1.673)
   is the control — it is not pow2+1, so a signal present for 129 and
   absent for 153 is evidence, and vice versa.

If a class structure is the encoding, the scalar (k first, per Batch 01
construction algebra; d checked in parallel) should assemble from
class-id streams, from tone-as-index within a class (each member's rank
among its class-mates sorted by tone — the free dimension equivalence
leaves open), from the class-major permutation, or from gender/modifier
bitstreams — without hashing (author: "no hashing").

## Method

- Data: `experiments/002-emoji-transcription/transcription.csv`
  (glyph token + `codepoints_hex`; community claim, not ground truth).
  Seat 005's normalizations reimplemented verbatim; `run.py` **asserts**
  distinct = 153 / 129 against the CSV codepoints, so CI red here means
  the CSV and seat 005's embedded sequence disagree — itself a finding.
- Structure report per normalization: size distribution, singletons
  (positions + tokens), pairs, size ≥ 3, duplicate groups with member
  positions/tones/genders, arm A/B distinct + shared/A-only/B-only,
  entropy vs log2(distinct), last-appearing group, the id-128 overflow
  group (first-appearance and sorted ids), within-group tone/gender/
  direction variation, `tone_rank == occ` agreement count.
- Pow2+1 forensics for 129: singleton-removal candidate count (each
  leaves 128 groups / 255 positions), merge-pair count (8256; each
  leaves 128 / 256), adjacent base codepoints (difference ≤ 2 — the
  pairs a wider person-map would fold), non-person-base singletons,
  and a compact table of all 129 groups (id, base, size, first pos).
- Streams (256 values each), for both normalizations:
  - core: `cid_first` (first-appearance id), `cid_sorted` (sorted-key
    id), `occ` (occurrence index in group), `tone_rank` (rank in group
    sorted by tone then position), `perm_rank` (rank of the position
    in class-major order — a permutation of 0..255), `class_major_pos`
    (its inverse);
  - secondary: tone, gender code, base low byte, codepoint length,
    modifier code (tone·3 + gender), cid+1, reversed id, group size,
    reversed occ / tone-rank, gender-then-tone rank, class-major
    position+1 (256 wraps to 0 as a byte), cid153 XOR cid129,
    cid XOR (tone_rank ≪ 5), cid + occ, perm_rank XOR position.
  - Assemblies: cyclic 32-byte windows (core every 4 offsets,
    secondary every 8; reversed stream every 8 / 32), arm A/B first-32,
    arm 16+16 both orders, XOR/sum fold 256→32, 9 s-byte selections
    (0-/1-based, reversed; s significant bytes `5b890b292ba1abd9b1`),
    and for core streams 32-byte windows starting at each s byte
    (0- and 1-based). BE everywhere, LE on window-0 / arm / s-selected.
- Bitstreams (30): tone present/stated/explicit-0/odd/≥3, gender
  M/W/any, direction, hair, ZWJ, VS, multi-person, arm, base-mapped,
  codepoint-length parity, and per normalization singleton / first-
  occurrence / repeat / size≥3 / tone-rank>0 / cid thresholds
  (129: cid = 128 overflow marker, cid ≥ 64; 153: cid ≥ 128, ≥ 64).
  Packed MSB/LSB, inverted, bit-reversed, arm-split both orders,
  byte rotations 1/8/16, bit rotations 1/7/64/128. Six interleaved
  bit pairs (512 bits) with windows.
- Fixed-width packing: 7-bit cid streams for 129 (mod-128, clamp-128,
  skip-128 positions, sorted-id mod-128) and 153 mod-128 — the direct
  pow2+1 probe, since id 128 does not fit in 7 bits; 3-bit tone-rank /
  occ / tone / size, 2-bit gender, 5-bit modifier code. Windows,
  reversed, arm A.
- Base-N digits: cid streams as base-129 / base-153 digits, tone
  base-6, gender base-3, tone-rank / occ at their natural base;
  all / reversed / arm A / arm B / first-64 / last-64 / s-selected.
  Mixed-radix (cid, occ) and (cid, tone_rank) in both orders.
- Every unique scalar: **one** `mul_jac` serves both checks —
  d (`compress(v·G)` vs target `02425afd…6650eb`) and k
  (`x(v·G) mod n == r`; on match, d = r⁻¹(sk − z) with z from
  `oracle.SIGNED_TEXT`, exact byte layout **unproven**, labelled).
  Deduped by scalar value; generated/unique/muls counted per family.
- Synthetic checks (labelled, asserted): bit/width packing vectors,
  cyclic window, rotation, `mul_jac` vs affine `mul`, and the two
  normalization collapse pairs (man/woman judge; man/woman base).

## Counts

Arithmetic identities (true before CI, from 256 positions):

| norm | distinct | distinct − 128 | repeats | mean size |
|---|---|---|---|---|
| full153 | 153 | +25 | 103 | 1.673 |
| base129 | 129 | +1 | 127 | 1.984 |

Candidate volume by construction (CI prints exact generated / unique /
muls; dedup only lowers it): core 12 streams × ~125 assemblies ≈ 1500,
secondary 24 × ~51 ≈ 1224, bitstreams 30 × 14 = 420, bit pairs 30,
width packing ≈ 110, base-N 80, mixed-radix 32 — **≈ 3400 generated,
unique ≤ generated, muls = unique (+1 per k-match)**, asserted < 9000.
That is a few seconds of Jacobian work, well inside the ~45 s budget.

Class-size distribution (exact values from CI `structure` lines; fill
on green — the reading frame is what matters):

| norm | size dist | singletons | pairs | ≥3 | dup groups | pair deficit | armA | armB | shared | entropy |
|---|---|---|---|---|---|---|---|---|---|---|
| full153 | CI | CI | CI | CI | CI | CI | CI | CI | CI | CI |
| base129 | CI | CI | CI | CI | CI | CI | CI | CI | CI | CI |

How to read the pow2+1 question off that table:

- **Strong pow2+1:** base129 singletons = 1 (or a small handful with
  one obviously special: non-person base, first/last position,
  last-appearing group, the id-128 overflow group being that same
  singleton) and pairs ≈ 127 with pair deficit in single digits.
  Then 128 pairs + 1 coin is the design and the singleton's identity
  is the next lead.
- **Pairing with defects:** pair deficit modest (say ≤ 20) but
  singletons and size-≥3 groups both present in comparable numbers —
  consistent with ~97% transcription fidelity splitting/merging a few
  pairs. The offending groups (printed in full) are where seat 002
  should re-read the image.
- **Coincidence:** pair deficit large, many singletons and many
  triples+, entropy far below log2(129) ≈ 7.011 — 129 is then just a
  count, and full153 vs base129 streams are equally (un)privileged.
- Tone-as-index is only a clean dimension if duplicate groups mostly
  have all-distinct tones (`dup_tone_all_distinct` vs `dup_groups`);
  if tones repeat inside groups, tone_rank ties break by position and
  the stream is part-arbitrary — a negative then refutes little.

## Verdict

Pending CI. Established without execution: the 129 structure is
arithmetically within 2 of perfect pairing (mean size 1.984, 127
repeats), which is close enough to demand the distribution before
dismissing pow2+1, and 153 is not pow2+1 at all, making it a clean
control. Candidate coverage is bounded and counted in the CI log
(`generated=… candidates_unique=… oracle_muls=… k_matches=… hits=…`);
a negative kills only the assemblies tried, not the equivalence idea.
No hit is claimed here.

## Next step

1. Coordinator: run CI, paste the two `structure` blocks, the
   `pow2plus1` lines and the final counts into the table above.
2. If base129 shows a special singleton / overflow group, that glyph
   (and its neighbours in the spiral) is the coin candidate — hand its
   position to the geometry seat and test streams with it removed
   (255-position, 128-class, pure 7-bit) beyond the skip-128 variant
   already here.
3. If pair deficit is small but nonzero, re-derive the defect groups'
   glyphs from the image (seat 002) before more stream grinding —
   a few corrected tones/bases could collapse 129 to exactly 128 pairs.
4. If both norms look like coincidence, drop class-id streams and put
   the weight on tone/gender bitstreams and the class-major
   permutation, which do not depend on the count being clean.
