# Seat 086 — Geometric nearest-neighbour arm pairing (Batch 09)

Status: **designed, CI-pending.** No local execution was performed
(CI-only law). Generated counts are exact formulas of the printed
pair-list lengths; filled-cell counts, mutual count, unique counts
and hits become final only when CI prints them on the integrating
commit. A hit prints `HIT` + family only — never the scalar,
channel, pairing or partner, never a WIF.

Labels: **[PROVEN]** CI-checked in this repo or arithmetic ·
**[CLAIM]** author/community statement · **[INFERENCE]** follows
from labelled premises.

## Hypothesis

Seat 080 ranked this lane sixth for Batch 09: *"086 — Geometric
nearest-neighbour arm pairing. Pair each arm-A row with its nearest
arm-B row by measured centroid; relation bytes (position delta,
low-byte xor and add, tone relation) as streams, windows counted,
pairing census printed. … Survives: 043 paired the arms by index,
068 built an equivalence graph, 063 read centroid residuals;
geometric pairing is a correspondence no seat has constructed, and
it is the first lane that would give arm B a data role under P5
without re-running a dead assembly form."*

The arms are interleaved along one spiral **[PROVEN, seat 016
geometry]**, so the glyph physically next to an arm-A glyph is
usually *not* its index neighbour: angular neighbours on adjacent
turns and the other arm's nearby arc compete with positions
`a−1`/`a+1`. If the author assembled `k` (or `d`) from A/B
relations, the natural pairing in a layout script is the geometric
one — or, equivalently, any relation channel keyed to "the B glyph
beside this A glyph" reads through this correspondence and no
other. The census is half the test: if the geometric partner turns
out to be `a+1` for nearly every row, this lane collapses into seat
043's dead adjacency pairing and a negative adds little; if the
partner is usually elsewhere, the correspondence is genuinely new
data and the counted candidate set is a real test of it. Either
way CI prints which world we are in before any candidate is
checked. Candidates are checked as `k` z-free (`x(k·G) mod n == r`,
which also covers `−k`) and as `d` (target pubkey), no hashing
**[CLAIM, author]**.

Why the dead list does not already kill it:

- Seat 043 **[PROVEN dead]** paired by index — forward `(A_i, B_i)`
  and shifted `(B_i, A_{i+1})` adjacencies — and read relation
  *bits*. It never measured a centroid; its own FINDINGS list
  geometry-defined relations and non-adjacency pairings as not
  covered.
- Seat 068 **[PROVEN dead]** built an equivalence graph (one
  modifier unit difference; 100 edges) and read degree/endpoint
  streams. Modifier adjacency is not spatial adjacency; most
  geometric partners presumably share no modifier relation at all,
  and the census tone-relation counts will show how unrelated the
  partners are.
- Seat 063 **[PROVEN dead]** read per-cell centroid *residuals*
  against the fitted spiral. Residuals are a per-cell quantity;
  nearest-neighbour correspondence between arms is a pairwise
  quantity that cannot be reconstructed from the residual streams
  as read there.
- Seats 013/014/023/037 read arm streams, riffles and digitwise
  arm arithmetic in index order — none reorders arm B by geometric
  partnership with arm A.

## Method (`run.py`, CI only, pure stdlib, deterministic)

**Anchors (proven only, asserted):** header 39; `s` 9 significant
bytes, all odd, distinct, sorted = 11, 41, 43, 91, 137, 161, 171,
177, 217; transcription 256 rows, arms alternating A/B 128/128,
sel9 all arm A, sel9 codepoint low bytes == H body byte-for-byte,
H on-curve; `mul_jac(1)` == generator; ANALYSIS.md anchors for the
seat 016 geometry result and Batch 08 closure. Synthetic
nearest-neighbour controls (known pairs, exact tie broken by
smallest position) are asserted before any image work. Any anchor
failure invalidates the run.

**Measured centroids (seat 016/063 route, reused in substance):**
chunk walk with CRC verification, sha256 asserted against
`data/puzzle.json`, dimensions asserted 2048×2048, `zlib` inflate,
unfilter with big-int SWAR bytewise addition for Sub/Up and
per-byte Average/Paeth loops; only rows with `y % 2 == 0` retained
(stride 2 exactly as seats 016/031/063). Foreground by the 016
rule; coin = saturated foreground, excluded as a disc; phyllotaxis
sqrt spiral `r ∝ sqrt((n+p1)/(255+p1))`, `θ = sign·n·golden angle`
fit by density (sign +1 kept as stage-1 control, winner chosen by
score, never asserted); sampled foreground assigned to nearest
predicted centre (>100 px unassigned, exact 3×3 bucket search);
parameters refit to per-cell centroids; cells reassigned once.
Final per-cell centroid = mean of assigned sampled foreground
pixels, in full-resolution coordinates.

**Missing cells, handled not asserted:** a cell with sampled area
< 20 (seat 016 threshold) has no measured centroid and is
*excluded from pairing entirely* — no predicted-centre
substitution, because a substituted centre would manufacture
geometric partners out of the fit rather than the image. Filled
counts per arm and the missing positions are printed; coverage is
never asserted (seat 016 covered 240/256, seat 078 read 252/256
cells by a related rule, so the count here is a CI result, not a
pre-registration). If either arm ends up with no measured
centroids the run prints a diagnostic and exits 0 with
attempts=0 — visible, not fatal, and not interpretable as a
negative.

**Pairing (exact nearest neighbour over filled centroids):**

| Pair set | Definition | Length |
|---|---|---|
| `a2b` | each filled A row → nearest filled B centroid | filled A |
| `b2a` | each filled B row → nearest filled A centroid | filled B |
| `mutual` | pairs that are each other's nearest neighbour | printed |

Ties break by smallest draw position; exact-tie count and the
second-nearest margin (second distance − nearest distance) are
recorded per pair, so pairings that centroid noise could flip are
visible (`margin_lt_2px`). Each pair set is read in **A-order**
(sorted by arm-A member, then arm-B) and **B-order** (sorted by
arm-B member, then arm-A): six ordered pair lists. Relation
orientation is canonical — `a` is always the arm-A member, `b` the
arm-B member — so `b2a` differs from `a2b` in which pairs are
selected and their order, never in sign convention.

**Pairing census (printed before candidates):** filled/missing
cells per arm; mutual count and fraction of each arm; per pair
set — distinct partners, partner-reuse histogram over the whole
opposite arm (how many B rows are chosen 0/1/2/… times),
distance distribution (min/p10/median/mean/p90/max), index-delta
(`b−a`) histogram in fixed buckets plus the 8 most common exact
deltas, partner-is-`a+1` / `a−1` / other counts (the collapse-to-
043 diagnostic), first-tone relation counts (eq / a>b / b>a),
margin p10/median, exact ties; and each sel9 row's nearest B
partner, distance and index delta (or `missing`).

**Relation byte channels (16 per pair, fixed before CI):**

| Group | Channels |
|---|---|
| Position | `idx_delta_mod` = `(b−a) mod 256`; `idx_delta_abs` = `min(255, \|b−a\|)`; `partner_b_minus1` = `b−1`; `partner_a_minus1` = `a−1` |
| Low byte, first codepoint | xor / add / sub (a−b) mod 256 of `cp & 255` |
| Low byte, whole glyph | xor / add / sub of per-row `sum(cp & 255) mod 256` |
| Tone | `tone_pair_code` = `tone_a·6 + tone_b` (first tone 0–5, 0 = none); `tone_diff_offset` = `128 + tone_a − tone_b` |
| Geometry | `dist_q1` = saturating `round(dist)` (1 px/LSB); `dist_q2` = saturating `round(dist/2)` (2 px/LSB); `dx_offset` / `dy_offset` = saturating `128 + round(centroid_b − centroid_a)` per axis |

**Candidates:** every contiguous 32-byte window of every channel
stream (6 ordered lists × 16 channels), read big- and
little-endian; exact forms per stream: whole stream mod n in both
endians, plus a tiled-to-32 form in both endians when a stream is
shorter than 32 bytes (so a short mutual list is still tested
rather than silently windowless). Global dedup by scalar value
(mod n, zero skipped); one `oracle.mul_jac` per unique scalar,
checked as both `k` and `d`. Families: `a2b_window`, `b2a_window`,
`mutual_window`, `exact_form`.

## Counts

Exact formulas of the printed list lengths `L` (asserted in code
against the generated counts; no coverage number is guessed):

| Family | Generated |
|---|---|
| each `*_window` | 2 orders × 16 channels × `max(0, L−31)` starts × 2 endians = `64·max(0, L−31)` |
| `exact_form` | per non-empty stream 2, plus 2 more if `L < 32`; ≤ 6 × 16 × 2 = 192 when all `L ≥ 32` |
| **Total** | asserted **≤ 18,816** (worst case all `L = 128`: 18,624 windows + 192 exact) |

Unique count, oracle muls (= unique) and hits are printed by CI.
Runtime shape: PNG decode/fit/assignment is the seat 063 code path
(15,921 unique candidates there, CI-green inside the seat budget);
this seat's candidate ceiling is the same order. Elapsed seconds
are printed at every stage so CI shows the real number against
the ~45 s seat limit.

## Verdict (CI-pending)

Expected: `hits=0`, exit 0. A negative closes geometric
nearest-neighbour arm pairing in the tested forms — A→B, B→A and
mutual correspondences over measured centroids, A-order and
B-order, the 16 relation channels above, 32-byte windows BE/LE
and whole-stream exact forms — conditional on the transcription
(for the glyph-derived channels) and on the centroid definition
below. The census verdict matters independently: partner-is-
`a+1` dominance would show the geometric correspondence mostly
*is* seat 043's adjacency (lane retired with little loss);
partner-other dominance with hits=0 closes a correspondence that
was genuinely new, and the mutual count / reuse histogram /
index-delta histogram become standing facts about the layout for
any later seat.

If `HIT`: owner-only private report per law; nothing about the
value, channel or pairing goes in this file or the CI log. A
`k`-hit still needs exact `z` to extract `d`.

## Residual / not covered

- **Centroid ≠ glyph anchor.** Ink centroids sit offset from
  placement anchors by glyph-shape amounts (seat 063's confound).
  Nearest-by-centroid can differ from nearest-by-anchor where
  spacing is tight (inner spiral) or margins are small — the
  margin census bounds how much of the pairing is fragile, but a
  negative does not close anchor-based geometric pairing
  (template-matched anchors, seat 081's lane, would be needed).
- **Assignment is many-to-one.** Greedy one-to-one matching and
  optimal (Hungarian) assignment are different correspondences,
  not tested. So are k-nearest lists for k ≥ 2 and
  distance-threshold graphs.
- **Missing cells are excluded**, so pairs involving an unfilled
  row do not exist here; if the channel needed those rows, this
  seat cannot see it. Their positions are printed for that reason.
- **Quantization is coarse and saturating:** distance at 1/2
  px-per-LSB saturates at 255/510 px; `dx/dy` offset bytes
  saturate beyond ±127 px. Finer scales, wrap encodings and
  16-bit geometry are not covered (seat 063's scales were for
  residuals, not pair geometry).
- **First tone only** (default and absent both 0); tone counts,
  second tones and tone multisets are not channels here.
- **No interleaved multi-byte tuples** (e.g. delta‖xor‖tone‖dist
  per pair as one stream), no reversed streams, no sel9-selected
  or sel9-ordered pair streams, no relation *bits* over geometric
  pairs (seat 043's bit channels under this pairing would be a
  follow-up only if the census shows the correspondence is both
  new and structured).
- Exact-form conclusions are conditional on the single community
  transcription, as with every seat since 002; the purely
  geometric channels (position, distance, dx/dy) are
  transcription-immune except through arm assignment by draw
  position.

## Traps avoided

Keyword-argument trap (the `pass=` SyntaxError family that killed
seats in Batches 04/008): grep over `run.py` clean before delivery
(remaining hits are format specs and hex literals). No f-strings,
no base64 in `run.py` (the oracle module handles signature
decoding). No guessed asserts: filled-cell counts, mutual count,
distance/delta distributions and unique counts are printed, never
asserted; asserts cover only proven anchors, synthetic pairing
controls, channel width, and generated-count formulas/bound. No
shared-file edits, no commits by this seat; only
`experiments/086-geometric-arm-pairing/run.py` and this file were
written. Seat 063's decode/fit/assignment code is reused in
substance; seat 063's file was read, not edited.

## Next step

Read CI output: `CENTROIDS` coverage, `mutual_count`, per-set
distance and index-delta histograms, partner-is-`a±1` vs other,
margin fragility, sel9 partners, then per-family
generated/unique and `hits`. If hits=0 and partner-other
dominates, retire the geometric-pairing lane and record the census
in ANALYSIS.md; if partner-`a+1` dominates, record that geometric
pairing collapses to index adjacency and do not re-propose it. If
margins are widely sub-2px, any revival must wait for
anchor-grade positions (seat 081), not more windows over these
centroids.
