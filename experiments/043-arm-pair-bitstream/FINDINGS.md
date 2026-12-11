# Seat 043 — Arm-pair relation bitstream

Status: **designed, CI-pending.** No local execution was performed
(CI-only law). Counts below are exact by construction; the verdict
becomes final only when CI prints it on the integrating commit.
A hit prints `HIT` + count only — never the scalar, channel,
pairing or family, never a WIF.

## Hypothesis

Seat 040's Batch 05 ranking item 3: the 128 A/B pairs may carry
`k` (or `d`) in the *relations* between pair members rather than
in either arm as a stream. One relation bit per pair gives a
128-bit channel; two channels combined give a 256-bit scalar,
checkable z-free as `k` (`x(k·G) mod n == r`) and as `d` (target
pubkey). This is the one structure the arm-A-assembly pipeline
(P5) leaves unused: arm B as a *comparison* against arm A, not as
filler, stream, or mirror point.

Why the dead list does not already kill it: seat 014 riffled /
interleaved the complementary glyph stream (glyph bytes, not
relations); seat 032 assembled arm-B neighbours of sel9 as a
mirror point and tested point algebra (9 pairs, bodies, not
128-pair relation bits); seat 037 XOR/add/subtracted arm-A vs
arm-B length/tone/gap *digit sequences* bytewise and packed them
as digit streams — digitwise arithmetic on per-arm values is not
the same object as per-pair relation bits (equality / greater /
parity) packed as a bitstream; seat 026's bit planes were planes
of glyph byte streams. No seat packed pair relations.

## Pairing definition (explicit, from draw order)

Transcription index = in-out draw order; arm A on odd positions,
arm B on even positions, alternating (asserted in-script).

- **Forward (primary):** pair `i` = `(A_i, B_i)` = draw positions
  `(2i−1, 2i)`, `i = 1..128` — adjacent draw-order neighbours.
- **Shifted (off-by-one guard):** pair `i` = `(B_i, A_{i+1})` =
  positions `(2i, 2i+1)`, `i = 1..127`, plus wrap pair `(256, 1)`.

In both, the first-listed member is `a`, the second `b`;
directional bits follow that orientation. Each pairing is a
partition of all 256 positions (asserted).

## Method (`run.py`, deterministic, pure stdlib, no network)

**22 relation bit channels** per pairing, 128 bits each, in pair
order:

| Group | Channels |
|---|---|
| Base | `same_first_cp`, `same_base_stripped` (tones removed), `same_base_neutral` (tones + gender signs + VS16 removed, ZWJ kept), `shared_any_cp`, `shared_nonmodifier_cp` |
| Tone | `tone_eq_first` (first tone 1–5, 0 = none), `tone_a_gt_b`, `tone_diff_odd`, `both_toned`, `tone_count_eq`, `skin_tone_field_eq` (CSV field, distinguishes default vs none) |
| Length | `len_eq`, `len_a_gt_b`, `len_diff_odd` (codepoint count), `utf8len_eq` |
| Gender | `gender_explicit_eq` (♀/♂ sign class F/M/U), `gender_class_eq`, `gender_class_opposite` — class = explicit sign first, else exact name-token heuristic (woman/man/princess/…; token-exact so "woman" ≠ "man"), else U |
| Category / modifiers | `category_block_eq`, `category_block_a_gt_b` (coarse Unicode block of first codepoint), `zwj_presence_eq`, `vs16_presence_eq` |

CI prints per-pairing channel popcount range plus same-base /
tone-eq / gender-eq counts, so a degenerate (all-0/all-1) channel
is visible in the log rather than silently counted.

**Packing and combination** (per pairing):

| Family | Construction | Generated |
|---|---|---|
| `single` | 22 channels × 5 forms (pair-order MSB, reversed-pair-order MSB, pair-order LSB-first, complement, complement reversed) × 3 expansions to 256 bits (tile `x‖x`, high `x≪128`, low `x`) | 330 |
| `concat_interleave` | ordered distinct channel pairs (22·21 = 462) × 4: concat fwd, concat reversed-order, bit-interleave fwd, bit-interleave reversed-order | 1,848 |
| `xor_add_sub` | ordered distinct pairs (462) × 3 ops on the 128-bit halves (XOR, add, subtract mod 2¹²⁸; ordered pairs cover `b−a`) × 2 expansions (tile, mirror-tile `z‖bitrev(z)`) | 2,772 |
| `multibit` | 2-bit relation codes (tone / tone-count / length / UTF-8 length / category / gender; 0 = eq, 1 = a>b or F→M, 2 = a<b or M→F, 3 = gender-unknown) — 128 pairs = exactly 256 bits — × pair order × code-bit order × halves swap = 48; 4-bit flag nibbles (2 flag sets × flag order × pair order × 4 reductions: mod n, XOR halves, first/last 256) = 32; 8-bit relation bytes (flag order × pair order × 5 reductions: XOR-fold, add-fold, first/last 32 B, mod n) = 20 | 100 |
| **Per pairing** | | **5,050** |
| **Both pairings** | | **10,100** |

Generated count and per-family counts are asserted in-script
(`single` 660, `concat_interleave` 3,696, `xor_add_sub` 5,544,
`multibit` 200 across both pairings). Candidates are deduplicated
globally by scalar value (mod n, zero skipped and counted); each
unique scalar gets one `oracle.mul_jac`, checked as both `k`
(`x mod n == r`, which also covers `−k`) and `d` (compressed
point == target pubkey). Unique count, skipped-zero count, mul
count, `hits_k`, `hits_d`, `hits` and elapsed seconds are printed
by CI. Budget: ≤10,100 muls worst case, inside the 45 s seat
limit by the seat 013 precedent (11,724 unique muls).

Controls asserted (proven invariants only): 256 rows, indices
1–256, arms alternating A/B, header 39, `s` bytes
`5b890b292ba1abd9b1`, sel9 = [11, 41, 43, 91, 137, 161, 171, 177,
217] all arm A, sel9 low bytes reproduce the H body
byte-for-byte, `mul_jac(1) == G`, `is_hit(1)` false, both
pairings partition the 256 positions. Any control failure
invalidates the run.

Known limits, stated not hidden: first-tone collapses default
and absent to 0 (the `skin_tone_field_eq` channel partially
covers this); gender class for sign-less glyphs is a name-token
heuristic, so gender channels are only as good as that heuristic
plus the transcription; category is a coarse first-codepoint
block, not Unicode emoji category (that is seat 044's lane);
negated scalars are not separately generated (`−k` is covered
by the x-coordinate check; `−d` as a structured form is not
tested). All exact-form conclusions are conditional on the
transcription, as with every seat since 002.

## Verdict (CI-pending)

Expected: `hits=0`, exit 0. A negative closes pair-relation
bitstreams in the tested forms — both adjacencies, 22 relation
channels, concat/interleave/XOR/add/sub combination of 128-bit
halves, and 2/4/8-bit per-pair relation packing — conditional on
the transcription and the stated gender/category definitions.
It does not close relation channels defined on attributes not
tested here (grey values, geometry, emoji metadata — seats
044/046 lanes), pairings other than draw-order adjacency (e.g.
arm-A `i` with arm-B `129−i` mirror pairing), or relations
weighted/selected by sel9.

If `HIT`: owner-only private report per law; nothing about the
value, channel or pairing goes in this file or the CI log. A
`k`-hit still needs exact `z` to extract `d`.

## Next step

Read CI output: control line, per-pairing popcounts (degenerate
channels?), per-family generated/unique, `unique`,
`skipped_zero`, `hits_k`/`hits_d`/`hits`, elapsed. If negative
and a later batch revisits pairing, the untested pairing is the
mirror pairing `A_i`/`B_{129−i}` and sel9-weighted relation
selection; do not re-run adjacency relation bits in these forms.

Keyword-kwarg trap grep, f-string grep and base64 grep: run
before handoff, results reported to the coordinator; `run.py`
uses no f-strings and no base64 by construction.
