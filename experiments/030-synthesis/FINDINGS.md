# Seat 030 — Synthesis: fresh-angle audit under Batch 02 constraints

Status: **designed, CI-pending.** No local execution was performed (law).
Counts marked "CI" are printed by `run.py` on the integrating commit;
verdicts become final only when CI prints them. A real hit prints
`HIT` + count only — never the scalar, never its construction label.

## Hypothesis

Batch 02 did not just add negatives; it changed the shape of the
remaining space. Re-simulating the author's construction under **all**
proven facts simultaneously leaves a small set of parameter choices,
and several of them point at channels no seat has tested yet:
arm-B mirror of the selected 9, s-as-stepping-instruction (walk),
codepoint-length and gap channels, permutation rank, and weighted
aggregation. This seat enumerates the parameter space, hard-filters
it against the dead list, and oracle-tests those new families.

## Proven constraints used as filters

1. **k-first backward construction** (001/010): author fixed `k`,
   chose tiny `s`, fixed text/`z`, solved `d = r^-1(sk - z)`. `d` is
   unstructured; `k` is image-encoded; candidate `k` is verifiable
   z-free via `x(k*G) mod n == r`.
2. **All 9 `s` bytes odd** (020): selected positions
   11, 41, 43, 91, 137, 161, 171, 217 are all arm A. P = 2^-9 if
   uniform. `s` is also distinct, nonzero, and **unsorted**
   (inversions printed by CI).
3. **H assembly exact** (003): sel9 codepoint low bytes, ascending
   draw order, modifiers load-bearing, exactly 32 bytes, on-curve,
   prefix `03`. Cost to arrange ≈ 33 rejection tries (020/ANALYSIS).
4. **H has no small relation and is not a checksum** (015): zero
   redundancy, byte-local errors, ~50% on-curve under perturbation.
5. **Geometry exact, tone-grey null** (016): sqrt phyllotaxis,
   sign -1, 240/256 cells, spearman(n, radius) = 0.9978 — draw order
   confirmed from pixels. Mean grey vs transcribed tone is
   chance-level under all 6 order mappings.
6. **`z` unrecovered after >36k variants** (006/011/012): layout and
   digest space is dead; word-level difference or non-text `z` is
   likelier than another layout.
7. **Dead families** (do not repeat): contiguous low-byte/RGI/
   equivalence stream windows (013/017/018), complementary-247
   shuffle/rotate windows (014), 129-class pow2 (018), meta-clue
   (019, closed as bait), Kangaroo/interval DLP, hash grinding,
   tiled-`s` pads and stream folds in exact form (005/020).

## Construction pipelines consistent with all constraints

| # | Pipeline | Explains all-odd `s`? | Explains unsorted `s`? | Explains H? | Tension |
|---|---|---|---|---|---|
| P1 | **Subset rejection**: author samples 9 distinct arm-A positions until low bytes total 32 and land on-curve (~33 tries); sampled order becomes `s` byte order; `k` assembled elsewhere (arm A / walk / mirror) | Yes — pool restriction | **Yes — sampling order** | Yes — checkpoint proving reading rules | 247 glyphs need a role ("no useless information") |
| P2 | **Glyph rejection at fixed `s`**: `s` chosen first, glyphs at those positions chosen/tweaked until H fits | Only if `s` sampled odd deliberately | No — order arbitrary | Yes | Why would `s` be odd-only before glyphs exist? |
| P3 | **Tone-tweak rejection**: glyphs fixed, one tone/gender modifier tweaked until on-curve; length 32 must pre-fit | No | No | Partly | Length fit unexplained; tones then load-bearing but tone-grey null makes solver recovery fragile |
| P4 | **`k` = sel9 transform**: H body is `k` under a transform not yet tried | Yes | Maybe (chunk order) | Yes — H is the container | Exact body refuted; transform space is Batch 03's lane |
| P5 | **`k` = arm-A assembly, H = checkpoint**: arm A is the data arm, arm B filler/second channel | Yes | Yes under P1 sampling | Yes | Arm-A contiguous windows/folds already dead; needs non-window extraction (walk, rank, weighted, lengths) |
| P6 | **Second channel encodes `d` or `z`**: image carries both `k` and a `d`/`z` recovery path | Neutral | Neutral | Neutral | Needed only if exact signed text is truly not in the post (see below) |

Two deductions the audit adds:

- **Geometry carries no data beyond index.** An exact sqrt-spiral fit
  means cell position is a deterministic function of draw index; the
  only geometric information is the order itself (already used) plus
  the 16 unmatched cells (016) — either noise or a residual channel
  nobody has read. "Carefully measuring" is therefore about order,
  not about extracting numbers from coordinates.
- **The `z` problem forces a fork.** If `k` is found, `d` still needs
  exact `z`. The author validated the puzzle end-to-end, so either
  (a) the exact signed bytes *are* recoverable from the first post in
  a form outside the >36k dead variants — word-level difference is
  the surviving candidate — or (b) the image/text carries a second
  channel for `d` or `z` (P6). A construction where `z` is simply
  lost would be a broken puzzle, so "non-text `z`" alone is not a
  complete theory; it must pair with P6.
- **Tone-grey null favours tone-robust channels.** If transcribed
  tones are largely wrong, any exact assembly depending on tones at
  many positions would fail the author's own validation unless the
  "precise normalization" recovers tone from glyph identity + grey
  jointly (per-glyph lookup, not mean-grey — 016 only killed the
  mean). Channels immune to tone error — codepoint lengths, gaps,
  base identity, positions, mirror pairing — survive either way and
  were mostly untested. That is where this seat's candidates live.

## Method

`run.py` (deterministic, pure stdlib, seeded) does three things:

1. **Rejection re-simulation** (30,000 samples each): sample 9
   distinct positions from the arm-A pool and from all 256, using the
   real transcription's codepoint counts; measure P(len = 32),
   P(on-curve | len 32), expected tries, prefix-03 rate, and — for
   the unrestricted pool — how often a successful sample is all-odd
   by chance. This tests whether all-odd `s` needs a pool restriction
   (P1) or could be a selection effect of H-fitting alone.
2. **Parameter grid**: subset (6) × channel (7) × extraction (7) ×
   s-role (4) = 1,176 combos, hard-filtered by the dead list and
   proven facts (window/fold/equivalence/tone-stream/pad combos
   removed), survivors ranked by an explicit heuristic score
   (explains all-odd +2, explains H +2, tone-robust +1,
   no-useless-info +1, tone channel -2, s-role coherent +1).
   The score is a labelled heuristic, not evidence; CI prints the
   survivor count and top 15.
3. **New scalar families** (below), each unique candidate checked
   once with `mul_jac` as both `k` (r-match, z-free) and `d`
   (target pubkey).

## New families tested (none repeats a dead family)

| Family | Construction | Why it survives the dead list |
|---|---|---|
| `mirror_armB` | Arm-B neighbours of sel9 (pos ±1), sorted and s-order: low-byte stream exact forms, XOR/add/sub vs H body, H/mirror byte interleave | Complement windows (014) are contiguous reads; the mirror is a *paired subsequence* — arm B as second channel was proposed (020) but never assembled this way |
| `walk_s_steps` | Stepping-stone extraction: start at {0, 1, sel0, s0}, step through pool (full/armA/armB/complement) by cycling `s` bytes / sorted `s` / gaps / arm indices, collect first-cp / all-cp / position bytes to 32 | Strided reads were proposed, never run; literal 🔀🔄 shuffle/rotate reading; non-contiguous, so window deaths don't touch it |
| `cp_lengths` | Codepoint-count sequence per emoji (subsets × orders): byte forms, base-8/9/10 integer, 3-bit packing MSB/LSB | Length channel is tone-robust and untested; "minimal structure" reading |
| `sel9_gaps` | Sorted-position gaps incl. ends, s-order diffs, second diffs, arm-A index gaps: tiled/base forms, product, weighted sums | Positions-as-data beyond selection; gaps were only suggested as a second-stage index (014 next step), never as a scalar |
| `perm_rank` | Lehmer-code rank integer (and negation, digit stream) of arm/full/complement glyphs sorted by base codepoint and inverse orders (sel9 s-order rank is seat 027's lane, not repeated) | 009 tested sort-permutation *byte windows*; factorial-number-system rank is a different scalar (🔀 shuffle as a number) |
| `weighted_sum` | Sel9/mirror/arm-B/complement subsets (arm-A/full weighted sums are seat 023's lane) × per-emoji values (base cp, low-byte integer, cp sum, position) × weights (1, i, i², alternating), sum of squares, XOR of values, product of base cps | Aggregation is order-aware (unlike dead folds) and tone-robust in base/position variants; 020 tested only sel9 sum/product and stream folds |
| `high_bytes` | Codepoint bits 8-15 and 16-23 streams, exact first/last-32 and whole-integer forms, sel9 XOR vs H | 009 explicitly listed high bytes as not covered; low-byte window deaths don't apply |
| `text_word_lengths` | Word-length sequence of signed text and headline: byte forms, base-10/12/16 integer | 006 used swap-phrase numerics, not the full length stream; text channel under "no useless information" |
| `second_stage` | `s` bytes as 1-based indices into arm-A / arm-B / complement / full lists (mod pool, mod 128): low-byte exact forms, XOR vs H | Suggested in 014's next step, never run; recursion of the proven selection rule |

## Counts

- Rejection simulation: 2 pools × 30,000 samples (CI prints len32,
  success, expected tries, all-odd and prefix-03 counts).
- Parameter grid: 1,176 combos; survivors and top 15 printed by CI.
- Candidates: ~950 generated by construction across 9 families
  (walk is the largest at 384 generated); unique count, per-family
  unique counts, oracle muls (= unique), and hits printed by CI.
  Budget is far under the 45 s seat limit (013 ran ~10.7k muls).
- Controls asserted in-code: header 39, `s` all-odd/distinct, sel9
  low bytes == H body byte-for-byte, H on-curve, `mul_jac(1)` ==
  generator. Any control failure invalidates the run.

## Verdict (CI-pending)

Expected: `hits=0` (exit 0), which would close the nine exact-form
families above conditional on the transcription, and leave P1/P5
with a non-window extraction, P4 (Batch 03 transform lane), and the
`z` fork (word-level text vs P6 second channel) as the live space.
The rejection simulation's all-odd rate in the unrestricted pool is
the audit's key measurement: if successful unrestricted samples are
rarely all-odd, the arm-A pool restriction (P1) is design, not
selection effect, and arm A / mirror / walk seats deserve priority.
If CI instead prints `HIT`, report seat 030 + count to the
coordinator privately; nothing else goes in the log or this file.

Keyword-kwarg trap grep (`pass=`, `from=`, `class=`, `global=`,
`import=`, `return=`): clean. No f-strings, no base64 in `run.py`.

## Next: Batch 04 ranking (10 seats)

Ranked by expected information gain assuming Batch 03 closes negative
on its lanes; each seat has a falsifiable test and states why the
dead list does not already kill it.

1. **PNG residual channel.** The 16 geometry-unmatched cells (016):
   their positions, grey ranks, and per-cell grey-rank sequence as
   byte/rank scalars; LSB plane exact forms. *Falsifiable:* residual
   positions are structured (e.g. arm-A-biased) or noise-like, with
   counted scalar tests. *Survives:* geometry was used for order,
   never read as a residual signal; seat 024 re-identifies glyphs,
   it does not read residuals as data.
2. **Mirror-point algebra.** Assemble the arm-B mirror point (pos ±1
   sel9 neighbours, if len/on-curve allows; otherwise nearest
   length-32 neighbour subsets) and test bounded relations H ± M,
   small multiples, x-coordinate algebra vs `r`/`s`. *Falsifiable:*
   notable-relation count in seat 015's format. *Survives:* 015
   bounded relations among H/Q/R/G only; a second assembled point
   is new input, and seat 030 tests mirror only as a scalar.
3. **Second-channel `d`/`z` hunt (pipeline P6).** If word-level `z`
   (seat 025) also closes negative, test complement/mirror/arm-B
   assemblies as `d` directly and as `z` substitutes in
   `d = r^-1(sk - z)` for the leading `k` candidates. *Falsifiable:*
   counted set, target-pubkey check. *Survives:* the `z` fork above —
   a lost `z` with no second channel would be a broken puzzle.
4. **Walk extraction, exhaustive parameters.** All 256 starts × step
   sequences (s, gaps, arm indices, tone counts) × pools, counted.
   *Falsifiable:* r-match or clean negative. *Survives:* seat 030
   tests only author-plausible starts; non-contiguous reads are
   untouched by window deaths.
5. **Error-robust canonicalization re-run.** Collapse transcription
   to equivalence-canonical glyphs (seat 005 classes), repair the
   ~3% recoloring disagreements seat 024 reports, then re-run the
   exact-form families (sel9, mirror, walk, lengths) once on the
   repaired transcription. *Falsifiable:* disagreement count and
   hits on the repaired set. *Survives:* every exact-form death so
   far is conditional on a transcription the author called 97%.
6. **Author toolchain fingerprint.** PNG encoder/font identification
   from chunk inventory and glyph raster shapes; render the matched
   font's emoji+tone set and build the per-glyph grey lookup the
   normalization hint implies. *Falsifiable:* font/encoder identified
   or ruled out over a counted candidate set. *Survives:* 010/016
   inventoried chunks and geometry; nobody has matched the rasterizer.
7. **Length/gap channel, exhaustive.** Codepoint-length and modifier
   -count sequences under all orders/subsets with mixed-radix
   (length, tone-count) digits. *Falsifiable:* counted r-match set.
   *Survives:* seat 030 tests exact forms only; channel is
   tone-robust, matching the tone-grey null.
8. **Permutation-rank completion.** Lehmer digits as windows,
   equivalence-class order rank, arm-interleave rank, rank of
   grey-rank order (needs seat 6 data). *Falsifiable:* counted set.
   *Survives:* 009 killed permutation byte windows, not rank scalars.
9. **Sorted-set gap channel.** Sort distinct base codepoints; gaps
   between successive bases (and arm-wise) as byte/base-integer
   scalars, plus presence-bitset over the spanned codepoint range in
   blocks. *Falsifiable:* counted r-match set. *Survives:* every
   stream seat read glyphs in draw/arm order; the sorted set and its
   gaps — what the author *chose to include* — were never read as data.
10. **Adversarial synthesis + role-assignment audit.** Force every
    artifact element (headline, date, separator, extra LF, coin,
    PGP `.\n`, "This is a hint.", cracking face) into an assigned
    role under the surviving pipeline, or declare "no useless
    information" falsified; rank Batch 05. *Falsifiable:* role table
    with no unassigned element, or explicit falsification.
    *Survives:* meta-clue is closed as bait (019), so this audits
    the remaining elements against P1/P5/P6, not the bait.

Explicitly not proposed: Kangaroo/interval DLP, hash grinding,
contiguous window re-runs, meta-clue revival, tone-mean re-tests.
