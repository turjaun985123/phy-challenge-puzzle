# Seat 096 — Equivalence-class representative glyph stream (Batch 10)

Status: **designed, CI-pending.** No local execution was performed
(CI-only law). Fixed generated counts below are exact by
construction; variable-length families are asserted in `run.py`
against their length formulas, and the unique count, actual
class counts, hits and elapsed time become final only when CI
prints them on the integrating commit. A hit prints `HIT` plus
family labels only — never the scalar, never a WIF. Puzzle state
entering this seat: unsolved, hits=0.

Labels: **[PROVEN]** CI-checked in this repo or arithmetic ·
**[CLAIM]** author/community statement · **[INFERENCE]** follows
from labelled premises.

## Hypothesis

The secret scalar (`k`, checked z-free via `x(k·G) mod n == r`,
or `d` directly against the target pubkey) is assembled from the
*glyph bytes of each equivalence class's representative member*:
replace every row by one canonical member of its class, then
read that member's codepoint low bytes — the same byte reading
that builds the sel9 H body **[PROVEN, seat 003]**. The
"proof-of-equivalence" framing **[CLAIM]** invites exactly this
canonicalization: if the author normalized the 256 grey emojis
to class representatives before assembling the scalar, the
per-row datum is the representative glyph itself, repeated for
every member of the class, or compressed to one entry per class
in first-occurrence order.

Distinction from the neighbouring class seats — this seat is
not a rerun of either:

| Seat | Per-row byte emitted | Status |
|---|---|---|
| 056 | class **size** (and size−1 / occurrence / remaining) | dead **[PROVEN, Batch 06]** |
| 057 | representative **position** (first/last occurrence, arm index, distance) | dead **[PROVEN, Batch 06]** |
| 096 (this) | representative **glyph** codepoint low bytes | new |

Position is never emitted as a standalone byte here. It only
(a) selects which member represents the class, (b) orders the
compressed class sequence, and (c) appears XOR-masked into one
glyph byte kind (`rep_first_low_xor_pos`), a combined
glyph+position form neither 056 nor 057 generated. Seat 018
read class-*id* streams **[PROVEN, Batch 02]**; identity, size
and position are dead, the representative's glyph bytes are
the remaining per-row class datum.

## Method

`run.py` (deterministic, pure stdlib, no hashing of candidates)
reads `experiments/002-emoji-transcription/transcription.csv`
(community claim, tones read through grayscale, author put
recoloring at ~97% **[CLAIM]**) and `tools/oracle.py`, then:

1. **H controls, asserted** — signature header 39; the 9 `s`
   bytes all odd and distinct; all 9 selected positions on arm
   A; sel9 codepoint low bytes equal the claimed H body
   byte-for-byte at length 32; H on-curve and
   decompress/recompress round-trips; `mul_jac(1)` equals the
   generator; scalar 1 is not a hit. These are the proven
   seat-003 anchors **[PROVEN]**, re-asserted, not re-derived.
   A labelled synthetic control checks the first/min/max
   selection logic on fake glyphs (not puzzle data).
2. **Normalizations** — the seat 005 / 018 / 057 definitions,
   reimplemented so the seat is self-contained: *full*
   equivalence (strip skin tone, variation selector, gender
   sign + person map, hair, facing direction) and *base* +
   gender-neutral (person-mapped first codepoint only). Prior
   seats measured **153** and **129** classes respectively
   **[PROVEN, seats 005/018/053/056/057]**; this seat **prints
   the actual distinct counts** (with size distribution)
   instead of asserting them, so drift shows in the log rather
   than failing the run.
3. **Representative choice**, per class, three ways: `first`
   (earliest member position), `min` (member whose codepoint
   tuple is lexicographically smallest, earliest position
   breaks ties), `max` (lexicographically largest, earliest
   breaks ties). CI prints, per configuration, how many classes
   have a min/max representative differing from the first
   member — that number measures how much of the min/max space
   is genuinely new versus a duplicate of `first`.
4. **Streams**, per normalization × choice (6 configurations):
   - Per-row byte kinds over the 256 rows: `rep_first_low`
     (low byte of the representative glyph's first codepoint),
     `rep_last_low` (last codepoint), `rep_sum_low` (sum of
     its codepoint low bytes mod 256) and
     `rep_first_low_xor_pos` (`rep_first_low` XOR
     representative-position−1).
   - Per-row glyph concatenation: **all** codepoint low bytes
     of the representative glyph, concatenated in transcription
     order (variable length, printed by CI).
   - Compressed class sequences: one entry per class, classes
     in **first-occurrence order** (ascending first member
     position), carrying the same four byte kinds, plus the
     all-low-bytes glyph concatenation over that class order.
     Sequence length is the distinct-class count, not 256.
5. **Assemblies**:
   - `row_window` — contiguous 32-byte windows of the two core
     kinds (`rep_first_low`, `rep_first_low_xor_pos`) over
     full / arm-A / arm-B scopes, both endians. Reversed scopes
     are not generated: a reversed window read big-endian is
     the forward window read little-endian **[PROVEN,
     arithmetic; seat 057 dedup identity]**, so they would add
     generated count and no unique scalars.
   - `row_sel9` / `row_fold` — all four kinds: the 9 stream
     bytes at the sel9 positions (ascending and `s`-byte order,
     tiled to 32 and as exact 9-byte integers) and cyclic
     XOR/additive folds of full/arm scopes to 32 bytes, both
     endians.
   - `glyph_concat_window` / `glyph_concat_extra` — windows
     over the per-row glyph concatenation; the representative
     glyphs at the sel9 positions concatenated (exact and
     tiled to 32, the H-reading analogue); folds of the
     concatenation.
   - `compressed_window` / `compressed_concat_window` /
     `compressed_extra` — windows over each compressed kind
     sequence and the compressed glyph concatenation;
     whole-sequence integers mod n and folds.
6. **Checks.** Candidates are deduplicated globally by scalar
   value (labels of every generating family are kept); scalars
   outside `1..n-1` are skipped and counted. Each unique scalar
   gets one `oracle.mul_jac`, checked as both `k` and `d`. On
   an r match, `d` is derived via `d = r⁻¹(sk − z)` with `z`
   from `oracle.SIGNED_TEXT` (exact byte layout unproven,
   labelled in code) and checked; `K_MATCH` prints family and
   count only. Per-family generated counts and the final
   `generated / unique / skipped / oracle_muls / k_matches /
   hits / elapsed` line are printed.

## Counts

Exact by construction where the length is fixed; the three
variable-length families are asserted in code against
`2 × (length − 31)` summed over configurations (window count
times both endians), with lengths printed by CI. Estimates for
those rows assume the prior distinct counts (153 / 129) and
roughly three codepoints per representative glyph; they are
labelled estimates, not results.

| Family | Construction | Generated |
|---|---|---:|
| `row_window` | 6 configs × 2 kinds × (225+97+97) windows × 2 endians | 10,056 exact |
| `row_sel9` | 6 configs × 4 kinds × 4 forms × 2 endians | 192 exact |
| `row_fold` | 6 configs × 4 kinds × 3 scopes × 2 modes × 2 endians | 288 exact |
| `glyph_concat_extra` | 6 configs × (sel9 exact/tiled + 2 folds) × 2 endians | 48 exact |
| `compressed_extra` | 6 configs × (4 kinds + concat) × (2 whole + 2 folds × 2 endians) | 180 exact |
| `glyph_concat_window` | 6 configs × 2 × (row_concat_len − 31) | formula; est. ~8,200 |
| `compressed_window` | 6 configs × 4 kinds × 2 × (distinct − 31) | formula; est. 5,280 at 153/129 |
| `compressed_concat_window` | 6 configs × 2 × (comp_concat_len − 31) | formula; est. ~4,400 |
| **Total** | | **est. ~28,600 generated** |

Unique ≤ generated; oracle muls = unique (+1 per k-match for
the derived-`d` check). Dedup is expected to cut materially:
singleton classes (89 of the 129 base+gender classes
**[PROVEN, seat 018]**) have first = min = max representative,
so the three choices coincide there, and `rep_first_low` equals
`rep_last_low` for every single-codepoint representative.
Runtime bound: seat 034 ran 26,964 unique muls inside the seat
limit **[PROVEN, prior seats, via seat 056 FINDINGS]**, and
this seat's unique count is expected at or below that scale,
inside the ~45 s budget; the CI-printed elapsed time is the
authority.

## Verdict (conditional on CI)

- **If CI prints `hits=0`:** the representative-glyph reading
  is dead in the forms enumerated here — first/min/max member
  glyph low bytes (first/last/sum/XOR-position kinds and the
  full all-low-bytes concatenation), per row and compressed to
  first-occurrence class order, as windows / sel9 / fold /
  whole-sequence assemblies in both endians, under both the
  full (153) and base+gender (129) normalizations, conditional
  on the transcription. Combined with seat 018 (class ids),
  056 (class sizes) and 057 (representative positions), the
  equivalence-class channel would then be closed in its
  identity, size, position and representative-glyph forms.
- **If CI prints `HIT`:** the family labels name the exact
  normalization, representative choice, kind and assembly; the
  scalar itself is never printed or committed. The integrator
  verifies the hit family out-of-band before any further step.

Residuals not covered, named so this family is not over-claimed:
representative defined by last / median occurrence or by
tone-rank-0 member; min/max by first codepoint only (here:
lexicographic codepoint tuple); the *normalized key* glyph's
low bytes instead of the raw member glyph's; arm-restricted
classes or arm scopes of the glyph concatenation; compressed
sequences in sorted-key or representative-position order rather
than first-occurrence order; strided, permuted or bit-packed
reads; any other normalization; and every exact-form death
here is conditional on the transcription, which the author
put at ~97% **[CLAIM]**.

## Next

1. Coordinator: run CI, paste the six `norm=… choice=…` census
   lines, per-family counts and the final
   `generated / unique / hits` line into the tables above. If
   printed distinct counts differ from 153 / 129, that drift is
   itself the finding and every equivalence-channel death needs
   re-reading against seats 005/018.
2. If negative as expected, record representative-glyph as dead
   alongside class-id (018), class-size (056) and
   representative-position (057); remaining equivalence ideas
   must name a new statistic or a new representative definition
   (the residuals above), not a new window step.
3. Re-run verbatim on any adjudicated transcription:
   representative choice is single-row-sensitive, so a
   corrected row can change a whole class's glyph bytes.
