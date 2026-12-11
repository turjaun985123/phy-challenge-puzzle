# Seat 057 — Class representative position stream

Status: **designed, CI-pending.** No local execution was performed
(CI-only law). Generated counts below are exact by construction;
the unique count, hit count and elapsed time are printed by CI on
the integrating commit, and the verdict becomes final only then.
A hit prints `HIT` plus its family labels only — never the scalar,
never a WIF. Puzzle state entering this seat: unsolved, hits=0.

Labels: **[PROVEN]** CI-checked in this repo or arithmetic ·
**[CLAIM]** author/community statement · **[INFERENCE]** follows
from labelled premises.

## Hypothesis

The secret scalar (`k`, checked z-free via `x(k·G) mod n == r`, or
`d` directly against the target pubkey) is assembled from *where
each row's equivalence class is represented* in the 256-emoji
spiral, not from the class identity itself. The "proof-of-
equivalence" framing **[CLAIM]** invites an equivalence relation
over the emojis; if the author built the scalar from that
relation, the natural per-row datum is the class representative:
the position where the class first (or last) occurs. Every row
then carries one byte pointing at its representative — exactly
the one-byte-per-emoji capacity the count 256 advertises.

Why this survives the dead list: seat 018 read class-*id*,
occurrence-index and tone-rank streams (identity, not
representative position) **[PROVEN, seat 018]**; seat 039 read
gaps inside sorted sets (differences, not absolute representative
positions) **[PROVEN, seat 039]**; seat 056, running in parallel
in Batch 06, reads class *size* per row. Representative position,
representative arm-relative index and distance-to-representative
are none of those streams.

## Method

`run.py` (deterministic, pure stdlib, no hashing of candidates)
reads `experiments/002-emoji-transcription/transcription.csv` and
`tools/oracle.py`, then:

1. **H controls, asserted** — signature header 39; the 9 `s` bytes
   all odd and distinct; all 9 selected positions on arm A; sel9
   codepoint low bytes equal the claimed H body byte-for-byte at
   length 32; H on-curve and decompress/recompress round-trips;
   `mul_jac(1)` equals the generator; scalar 1 is not a hit. Any
   control failure invalidates the run. These are the proven
   seat-003 anchors **[PROVEN]**, re-asserted, not re-derived.
2. **Normalizations** — the seat 005 / 018 definitions,
   reimplemented so the seat is self-contained: *full* equivalence
   (strip skin tone, variation selector, gender sign + person map,
   hair, facing direction) and *base* + gender-neutral
   (person-mapped first codepoint only). Prior seats measured 153
   and 129 classes respectively; this seat **prints the actual
   distinct counts** (with size distribution) instead of asserting
   them, so CI reports what this transcription really gives under
   these definitions.
3. **Representative streams.** For the row at 1-based position
   `p` whose class occurs at ascending positions with first
   occurrence `first` and last occurrence `last`, one byte per
   row, 256 bytes per stream. Six **core** kinds:
   `first_minus1` (`first - 1`), `first_mod256` (`first mod 256`,
   so a representative at position 256 wraps to byte 0 — the two
   byte conventions for a 1-based position are both covered),
   `last_minus1`, `last_mod256`, `rep_arm_idx0`
   (`(first - 1) // 2`, the representative's 0-based index within
   its own arm, since arm A holds odd and arm B even positions),
   and `dist_to_first` (`p - first`). Six **extra** kinds join for
   the sel9 and fold forms only: `rep_arm_idx1`,
   `last_rep_arm_idx0`, `last_rep_arm_idx1`, `dist_to_last`
   (`last - p`), `signed_dist_first_mod256` and
   `signed_dist_last_mod256`. Class partition of positions
   1..256, `first <= p <= last`, representative rows carrying the
   same class key, and byte ranges are asserted in code.
4. **Candidate forms**, per normalization:
   - *Windows* (core kinds): every contiguous 32-byte window over
     the full (225), arm-A (97), arm-B (97) and the three reversed
     scopes, each window read big- and little-endian.
   - *Sel9 forms* (core + extra kinds): the 9 stream bytes at the
     selected positions, ascending and in `s`-byte order, tiled to
     32 bytes and as exact 9-byte integers, both endians.
   - *Folds* (core + extra kinds): XOR and additive column folds
     of each scope (lengths 256/128 are exact multiples of 32)
     down to 32 bytes, both endians.
5. **Checks.** Candidates are deduplicated globally by scalar
   value (labels of every generating family are kept); scalars
   outside `1..n-1` are skipped and counted. Each unique scalar
   gets one `oracle.mul_jac`, checked as both `k` and `d`. Counts
   per family, total generated, total unique, skipped, oracle
   muls, hits and elapsed seconds are printed.

Dedup note **[PROVEN, arithmetic, asserted in code on one
stream]**: a reversed-scope window is a forward window
byte-reversed, so reversed windows read big-endian are exactly
the forward windows read little-endian and vice versa; the same
holds for the XOR/additive folds. Reversed scopes are generated
for explicit coverage but collapse under dedup, which is why the
unique bound below is far under the generated count.

## Counts

| Family | Construction | Generated | New unique at most |
|---|---|---:|---:|
| `window` | 2 norms × 6 core kinds × (225+97+97) windows × 2 (forward+reversed) × 2 endians | 20,112 | 10,056 |
| `sel9` | 2 norms × 12 kinds × 4 forms × 2 endians | 192 | 192 |
| `fold` | 2 norms × 12 kinds × 6 scopes × 2 modes × 2 endians | 576 | 288 |
| **Total** | | **20,880** | **10,536** |

Generated counts are asserted in code; the true unique count
(after cross-stream/cross-normalization dedup and out-of-range
skips) is printed by CI. Runtime is bounded by ≤10,536 Jacobian
muls, inside the ~45 s seat budget by the seat 013 precedent
(11,724 unique inside 45 s) **[PROVEN, prior seats]**.

## Verdict (conditional on CI)

- **If CI prints `hits=0`:** the class-representative-position
  reading is dead in the forms enumerated here — first/last
  representative position under both byte conventions,
  representative arm-relative index, and distance to the first
  representative, as contiguous windows over full/arm/reversed
  scopes in both endians, plus sel9 and fold forms of those and
  the six extra variants — under both the full and base
  normalizations, conditional on the transcription. Combined with
  seat 018 (class ids) and seat 056 (class sizes, if it also
  closes negative), the equivalence-class channel would then be
  closed in its identity, size and representative-position forms,
  leaving only non-window extractions (strides, permutations,
  bit-packings) of class-derived streams.
- **If CI prints `HIT`:** the family labels name the exact
  normalization, kind, scope and endian; the scalar itself is
  never printed or committed. The integrator verifies the hit
  family out-of-band before any further step.

Residuals not covered, named so this family is not over-claimed:
representative defined by median/mode occurrence or by tone-sorted
first member; extra kinds as windows (sel9/fold only); strided,
permuted or bit-packed reads of representative streams; any other
normalization; and every exact-form death here is conditional on
the transcription, which the author put at ~97% **[CLAIM]**.

## Next

1. If negative: representative variants worth one further seat are
   the median-occurrence representative and the tone-rank-0 member
   as representative, windowed the same way; otherwise fold this
   closure into the Batch 06 synthesis / park decision (seat 060).
2. If the printed distinct counts differ from the prior 153/129,
   that is itself a finding about the transcription or the
   normalization definitions and should be reconciled against
   seat 018 before any class-channel seat is trusted.
3. Re-run verbatim on any adjudicated transcription (seat 059
   lane): representative positions are single-row-sensitive, so a
   corrected row can move a whole class's representative byte.

Keyword-kwarg trap grep over `run.py` and this file: clean
(verified by grep before delivery). No f-strings in `run.py`.
