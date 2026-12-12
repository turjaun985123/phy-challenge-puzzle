# Seat 146 — Sel9 complement checkpoint search, bounded

Status: **designed, CI-pending.** No local execution was performed
(CI-only law; write + grep + parse only). Counts below are exact by
construction where stated; measured counts (unique subsets, stage
rates, on-curve count, hits) are printed by CI and are not guessed
here. A hit prints `HIT` + role + pool + form + families only —
never the scalar, never a WIF.

Labels: **[PROVEN]** CI-checked in this repo or arithmetic ·
**[CLAIM]** author/community statement · **[INFERENCE]** follows
from labelled premises.

## Hypothesis

Seat 140 ranked this seat sixth in Batch 15: *"Arm-A complement and
arm-B sel9-mirrored rows: 9-row subsets under pre-registered rules
whose low bytes form an on-curve point with no zero byte. Survives:
a second checkpoint is the one P1 variant never certified absent."*

Proven core this builds on **[PROVEN, 003/015/020]**: the 9
significant `s` bytes `5b890b292ba1abd9b1` are 1-based positions
11, 41, 43, 91, 137, 161, 171, 177, 217 into the 256-emoji in-out
A,B draw order, all arm A; read in ascending draw order, their
codepoint low bytes are exactly 32 bytes
(`1dffd7ff…68fe0d080f`), no zero byte, on-curve with prefix `03`
(point H, the checkpoint). Exact `z` is known (116, uniqueness
certified in scope 124) and Batch 14 closed hits=0 at HEAD
`d669688`, including the arm-B correspondence closure (137).

Question: does a **second** subset of the same form — 9 rows,
exactly 32 codepoints, low-byte body with no zero byte, `x < p`,
on-curve, `x` distinct from `x_H`, `r`, `x_Q` — exist in the rows
H did not use, under rules an author could plausibly have used to
plant it? Pools:

- **Acomp**: arm-A complement, 128 − 9 = **119 rows** (sel9 removed).
- **B**: arm B, **128 rows**, containing the sel9 mirror rows
  `sel+1` = 12, 42, 44, 92, 138, 162, 172, 178, 218.

## Method (`run.py`)

Anchors asserted first: header 39; `s` bytes and sel9 as above;
arms 128/128; pools 119/128; mirror rows in B; sel9 itself passes
the checkpoint-form evaluator (positive control, body == H body);
on-curve test agrees with `oracle.decompress` on H, Q, G and an
off-curve small `x` is found by in-code search (outcome not
guessed); exact-`z` recovery via the seat-116 construction
(joins=1222); Batch 14 closure strings in ANALYSIS.md; seat 140's
ranking line for this seat in its FINDINGS.md.

### Pre-registered rule families

| Family | Construction | Generated |
|---|---|---|
| `stride_pool` | Circular strides in pool order: every start, steps {1,2,3,5,7,9,11,13,17,19,23,29,31} coprime to pool length (11 steps for 119=7·17, 12 for 128 (step 2 not coprime)), both directions, 9 rows | 119·11·2 + 128·12·2 = **5,690** |
| `byte_source` | Selector streams `r`, `z`, H body, Q-x, `r^z`, `r^H`, `z^H`, bytewise `r+z` (8) × windows (24 consecutive 9-byte + 8 stride-3 = 32) × mappings (pool index mod len; arm index mod 128; parity-forced direct position; scaled pool index) × 2 pools. Landings on sel9 / outside the pool are invalid, never repaired | 8·32·4·2 = **2,048** |
| `sel_transform` | Sel9 translations, xor masks, reflections (256 each, position 0 read as 256) and multiplications mod 257 (255), classified into Acomp / B / out-of-pool; sel9 itself excluded | **1,023** |
| `class_rules` | 28 row-class filters (codepoint length 1–8; tone presence and each of 5 tones; ZWJ/VS16/gender presence and absence; name-length parity/mod-3; first-low-byte parity; last-low-byte modifier/plain) × 6 picks (first 9, last 9, evenly spaced, step 2/3/5) × 2 pools, generated only where the class has ≥9 rows | **≤ 336** (printed) |
| `gap_walk` | Walks from every pool row, both directions: sel9 internal gaps (30,2,48,46,24,10,6,40) in position space and halved in pool-index space; `s` bytes as pool steps in `s` order and sorted order | 247·4·2 = **1,976** |

Rule-generated total **≤ 11,073** (asserted; exact printed).
Trials are deduplicated by (pool, sorted positions); multiplicity
and the set of generating families are kept per unique subset.

### Controls and the null

4,000 deterministic LCG subsets (2,000 per pool, fixed seed) are
run through the same stage evaluator — unique → exactly-32-
codepoints → no zero byte → `x < p` (eligible) → on-curve — to
measure the base rate. Controls are never candidates and never
oracle-checked.

**Null expectation [PROVEN arithmetic, 015]:** a random 32-byte
`x` is on secp256k1 with probability ≈ ½, so ≈ half of eligible
subsets are expected on-curve by chance, in controls and rules
alike. `run.py` prints eligible, on-curve, expected = eligible/2,
the ratio and a binomial z for the rule pool, plus the control
ratio. **Finding on-curve subsets is therefore not a discovery.**
Only an oracle hit, or a rate/multiplicity far outside the control
base rate, would be notable — and even then the subsets overlap
heavily (strides/translations share rows), so the binomial z is
descriptive, not a valid independence test; a large |z| flags an
audit, not a claim. The exactly-32-codepoints stage is the real
filter (its base rate is measured by the controls, not assumed);
the no-zero-byte stage is reported separately, including
`len32_zero_oncurve`, so its effect stays visible rather than
being baked in silently.

### Bounded oracle assemblies

Each candidate (eligible + on-curve + `x` not in {`x_H`, `r`,
`x_Q`}), in multiplicity-descending order, contributes 16 scalar
forms: body BE/LE, negation, inverse, body xor `r`/`z`/H, body
± `r`, body ± `z`, positions−1 packed BE/LE, arm indices packed,
first-low-byte and last-low-byte packs. Global dedup, cap **4,000
unique scalars**; candidates that would exceed the cap are counted
as truncated, never silently dropped. Each unique scalar is
checked as `k` (`x(vG) mod n == r`), `d` (`compress(vG)` == target)
and `c` (`vR == Q`) — exactly 2 multiplications per scalar,
asserted. The first 400 candidates also get 10 small-combination
point-relation checks each (`P±H`, `P±Q`, `P±R`, `H−P`, `Q−P`,
`R−P`, `2P` against {Q, R, H, G} and `x mod n == r`), counted as
`notable`.

## Overlap honesty

This is a checkpoint-**form** census over the complement/mirror
pools, not a claim that every generated subset or scalar is new:
complement windows (014), complement strides (026), filler
checksums (028), arm-B assemblies (033/137) and `r`/`z`/H selector
assemblies (130/133/140) are dead in their scopes, and individual
subsets/scalars here may coincide with theirs. What none of those
seats measured is the joint form statistic — 9 rows ∧ exactly 32
codepoints ∧ no zero byte ∧ on-curve — over these pools under
these rules, with multiplicity and a control base rate. Seat 137's
closure also binds the reading: P1's "elsewhere" cannot silently
mean arm B, so an on-curve B subset at the null rate revives
nothing; only a hit or a rate anomaly would.

## Traps and honest limits

- **On-curve is 1 bit.** At the null rate, on-curve candidates are
  expected in bulk and each is meaningless alone. The seat's
  deliverable is the measured rate vs ≈½ and vs controls, the
  multiplicity distribution, and the oracle verdict — not a list
  of "found checkpoints".
- **Absence is not certified.** The full subset space is
  C(119,9) / C(128,9), order ~10¹³ each **[INFERENCE, estimate]**;
  ≤11,073 rule trials cover only the pre-registered rules above.
  A negative closes a second checkpoint *under these rules* and
  nothing wider. Gap rotations, other selector streams/mappings,
  and class definitions outside the 28 filters remain untested by
  construction.
- **No repair, no post-hoc rules.** Invalid landings (sel9 rows,
  duplicates, out-of-pool) are counted invalid; mappings were
  fixed before any result. Adding a rule after seeing CI output
  would be a new seat, not a fix round.
- **Transcription conditional.** Sel9 rows are anchored by H
  itself; complement/B rows are not. A wrong glyph or tone in a
  candidate row changes its codepoint count and low bytes, so both
  a miss and a spurious form-pass are transcription-relative
  (131: transcription truth still not established).
- **Prefix parity carries no information.** Any on-curve `x`
  admits both `02` and `03`; H's `03` is not an extra filter and
  is not counted as one here.
- **Cap truncation is scoped.** If candidates exceed the oracle
  cap, `candidates_truncated` prints the overflow and the oracle
  verdict covers only the admitted multiplicity-first prefix;
  relation checks cover the first 400 candidates. The form census
  itself is never truncated.
- **Multiplicity is correlated.** Stride/translation families
  generate overlapping subsets by design; a high-multiplicity
  subset is descriptive, not independent confirmation.

## Expected result

`hits=0`, `notable=0`, on-curve ≈ eligible/2 in both rules and
controls, exit 0, well under the CI budget (≤11,073 rule trials +
4,000 controls, ≤8,000 oracle multiplications). If CI instead
prints a `HIT`, that family/role is the lead and goes to the
coordinator before any extension; if the on-curve rate deviates
far from controls, the deviation — audited for overlap artefacts
first — is the result, not any single subset.

Keyword-kwarg trap grep over `run.py`: clean (verified by grep
before delivery; parse-checked only, no local execution). No
f-strings in `run.py`.
