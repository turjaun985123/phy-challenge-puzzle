# Seat 103 (Batch 11) — c = d/k role, core families

Status: **designed, CI-pending.** No local execution was performed
(CI-only law). Counts are exact by construction and asserted in
`run.py`; the verdict becomes final only when CI prints it on the
integrating commit. A hit prints `HIT` + family + role only — never
the scalar (a `c` hit is as private as `d`), never window/offset
metadata.

Labels: **[PROVEN]** CI-checked in this repo or arithmetic ·
**[CLAIM]** author statement · **[COMMUNITY]** other posters'
statements, unverified · **[INFERENCE]** follows from labelled
premises.

## Hypothesis

Seat 091 recovered the context of the author's 2026-09-23 post
"This is a hint." **[CLAIM]**: it immediately follows detechs'
c-ratio reformulation `c = d/k`, candidate test `c*R == Q`
**[COMMUNITY, arithmetic sound]**, where `R` is the nonce point
(header 39 / recid 0, so `R = (r, even y)`) and `Q` is the target
pubkey decompressed. Most plausible reading **[INFERENCE, seat
091]**: the post endorses the c-ratio framing — the unknown the
image encodes may be `c = d/k` (or an equivalent ratio), not `k`
or `d` directly.

Every dead family in `ANALYSIS.md` is dead **as `k` and as `d`**,
not as `c` **[PROVEN, ANALYSIS.md Batch 10]**: "c as encoded
unknown untested as role." Seat 091 tested only its own 210
candidates in the c role. This seat re-runs a **bounded
representative core** of the strongest dead k families in four
ratio roles:

| Role | Test | Cost |
|---|---|---|
| `c` | `cand·R == Q` | one `mul_jac` vs R |
| `−c` | `cand·R == −Q` | same mul, free comparison |
| `c⁻¹` (= k/d) | `cand·Q == R` | one `mul_jac` vs Q |
| `−c⁻¹` | `cand·Q == −R` | same mul, free comparison |

No `k`/`d` spot mul vs G: those are exactly the dead lanes being
re-run, so a third mul per candidate buys nothing here.

## Dead lanes re-run (citations)

All conditional on the seat 002 transcription, as in the originals.

- **Contiguous low-byte windows (013):** "k-stream windows dead
  (013+014+017+018): every contiguous 32-byte low-byte
  window/rotation of full/arm streams (11,724 unique) … none is k
  (r-match) or d (oracle)" **[PROVEN, ANALYSIS.md]**.
- **Complementary 247 (014):** same lane — "complementary 247
  under shuffle/rotate families (9,401 attempts)" dead as k/d
  **[PROVEN, ANALYSIS.md]**.
- **Strided reads (026):** "strided/diagonal/golden/prime/
  bit-plane/nibble 11,086 unique … all hits=0 as k and d"
  **[PROVEN, ANALYSIS.md Batch 03]**.
- **Codepoint deltas (071):** "codepoint deltas (071:
  29,492/15,868)" dead **[PROVEN, ANALYSIS.md Batch 08]**.
- **Pair-relation bits (043) / metadata channels (044):** dead as
  k/d in Batch 05 (arm-pair relation bitstream; emoji metadata
  channels) — re-run here only in basic form (below).
- **Grey/tone basics (046/078):** modal/centre grey streams and
  the per-cell mean-grey stream (078: 21,624/10,444) dead as k/d
  **[PROVEN, ANALYSIS.md Batch 08]**. This seat does **not**
  re-extract image grey; it runs only the CSV skin-tone field
  value stream as a tone/grey proxy basic. Image-grey streams in
  the c role remain open (named residual).

## Method (`run.py`, deterministic, pure stdlib, no network)

Source: `experiments/002-emoji-transcription/transcription.csv`
(256 rows, arms 128/128 alternating, asserted). Anchors asserted
before any candidate runs: header 39; `s` 9 bytes all odd/distinct,
sorted sel9 = 11, 41, 43, 91, 137, 161, 171, 177, 217, all arm A;
sel9 low bytes byte-equal to the proven H body, H on-curve;
stream lengths first_cp 256, all_cp full/armA/armB = 815/416/399;
complement 247 emojis (119 arm A + 128 arm B), complement all_cp
length 783. `R` asserted `x == r`, even y; `Q` asserted to
recompress to the target pubkey. Controls: `mul_jac(1, R) == R`,
`mul_jac(1, Q) == Q`, `mul_jac(2, R) == R+R`, and a synthetic
c-role algebra control (`7·R` as synthetic Q′ fires the c test,
`7⁻¹·Q′ == R` fires the c⁻¹ test, synthetic Q′ ≠ ±Q) — no puzzle
scalar is involved in the control.

Candidates are reduced mod n, zero skipped and counted, globally
deduplicated by scalar value (first generating family kept for the
HIT line). Each unique candidate gets exactly two `mul_jac` calls
(vs R, vs Q) covering all four roles.

| Family | Construction (core subset of the dead lane) | Generated |
|---|---|---:|
| `contig_lowbyte` | 013: 32-byte sliding low-byte windows, first_cp full/reversed/armA/armB + all_cp full/armA, both endians, + whole-stream BE/LE forms (6 streams) | 3,638 |
| `comp247` | 014 summary: complementary-247 all_cp boundary windows (start at every emoji, circular) in draw asc/desc + arm-block AB/BA orders, BE, plus LE for draw asc; first_cp draw-asc wrapping windows both endians | 1,729 |
| `strided` | 026 F1/F2: codepoint-strided gathers on all_cp full, strides 2,3,5,7,9, arm-A emoji-boundary starts (128), both endians (1,280); emoji-strided first_cp full, strides 2..9, residue + s-byte starts (116), both endians (232) | 1,512 |
| `delta` | 071: cyclic forward-delta streams; first_cp full/armA wrapping windows both endians (768); all_cp armA wrapping windows BE (416) | 1,184 |
| `pair_bits` | 043 basics: 8 relation channels (same first cp, shared cp, tone-field eq, length eq, length a>b, ZWJ-presence eq, VS16-presence eq, gender-sign-class eq) × 2 pairings (forward A_i/B_i, shifted B_i/A_{i+1} wrap); ordered channel pairs packed 128+128 bits + single-channel tiled | 128 |
| `metadata` | 044 basics: name-length / name-word-count / name-first-letter byte streams, full-order 32-byte windows BE | 675 |
| `tone_grey_basic` | skin-tone field value stream (default=0 … dark=5, other=6), full-order windows both endians | 450 |
| **Total** | asserted in code | **9,316** |

Unique ≤ 9,316 after dedup; oracle muls = 2·unique + 6 controls,
hard cap 20,000 asserted before the loop. CI prints per-family
generated, total generated/unique, skipped-zero, muls,
`hits_c / hits_cinv / hits_negc / hits_negcinv / hits`, elapsed
seconds.

## Honest scope limits (not exhaustive beyond this grid)

- 013's wrapping/rotation windows, pair-swapped and arm-block
  sequences, all_cp reversed and all_cp armB streams are **not**
  re-run; sliding windows + whole-stream forms only.
- 014's riffle/interleave/deinterleave/stride-shuffle orderings,
  literal rotations, nibble-swap and byte-stride gathers are not
  re-run; four orderings' boundary windows only.
- 026's diagonal/golden/prime/bit-plane/nibble families, arm
  streams, and F1 strides 4,6,8 / arm-B starts are not re-run.
- 071's absolute deltas, last-cp/sum values, reversed orders and
  all_cp full/armB flat deltas are not re-run.
- 043's full 22 channels, inverted/complemented packings and
  044's unicodedata/block/era/group/CLDR channels are not re-run;
  basics only, as tabled.
- Image grey (046/078 extraction) is not re-run in any role; only
  the CSV tone-field stream stands in as a proxy basic.
- A negative therefore closes **exactly this 9,316-generated
  grid** in the four ratio roles. It does not close "c role" in
  general, and no claim here says otherwise. The natural follow-up
  if this is negative: full-fidelity re-runs of 013/014/026 grids
  and the 078 mean-grey stream in the c role, each at roughly
  2× its original mul count.

## Verdict (CI-pending)

Expected printout on a clean negative: `generated=9316`,
`unique<=9316`, `hits_c=0`, `hits_cinv=0`, `hits=0`, exit 0.
The puzzle itself is not solved by this seat unless CI prints a
HIT line, in which case recovery is a private owner re-run.
