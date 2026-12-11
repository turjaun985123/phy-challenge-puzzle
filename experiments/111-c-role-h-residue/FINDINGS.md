# Seat 111 (Batch 12) — c-role H-selector / H-bitmask residue

Status: **designed, CI-pending.** No local execution was performed
(CI-only law). Generated counts are exact by construction (formulas
over censused source/popcount counts, asserted in `run.py`); unique
counts and the verdict become final only when CI prints them. A hit
prints `HIT` + family + role + count only — never the scalar (a `c`
hit is as private as `d`), never a WIF.

Labels: **[PROVEN]** CI-checked in this repo or arithmetic ·
**[CLAIM]** author statement · **[COMMUNITY]** other posters'
statements · **[INFERENCE]** follows from labelled premises.

## Hypothesis

Seat 091 recovered the context of the author's "This is a hint."
post: it immediately follows detechs' c-ratio reformulation
`c = d/k`, candidate test `c*R == Q` **[COMMUNITY, arithmetic
sound]**, where `R` is the nonce point (header 39 / recid 0, so
`R = (r, even y)`) and `Q` is the target pubkey decompressed.
Seat 110 ranked this seat first in Batch 12 and named it a
component of the c-retirement criterion: H-as-operation is dead
as `k`/`d` in selector (070, 079) and bitmask (084) forms, and
those exact forms are untested in the `c` role **[PROVEN,
ANALYSIS.md Batch 11]**. Prior, stated plainly: this re-runs
families that already closed negative in two roles, so the prior
is weak; it is run because it is the cheapest named c residue and
because retirement criteria should not be met by omission.

## Method

Constructions replicated exactly from seats 070/079/084, not
widened, over `experiments/002-emoji-transcription/transcription.csv`
(256 rows, arms 128/128 alternating, asserted). Census first:
selector source sets and all 28 bitmask selections are built and
printed before any candidate is checked.

**Selector forms (070 + 079).** Per 32-byte selector source:
3 byte-to-position maps (`b` with 0 mapped to 256; `b+1`; `256-b`)
× 4 selector orders (given, ascending, descending, reversed)
× 10 scalar forms (first-codepoint / last-codepoint /
codepoint-sum low bytes, each BE+LE; all-low-bytes concatenation
first-32 / last-32, each BE+LE) = **120 generated per source**.
Families: 070 full-pool depth 1 from the H body and depth 2 from
the 36 raw depth-1 single-stream bodies; 079 full-pool depth 3
over the capped 64 evenly spaced distinct depth-2 sources,
arm-A/arm-B depth 1 from H, depth 2 over every distinct depth-1
arm body, depth 3 over capped 16 evenly spaced distinct depth-2
arm bodies per arm (arm index = seat 070 position reduced mod
128, as in 079). The capped remainders stay residual exactly as
079 left them; this seat does not close uncapped depth 3 in any
role.

**Bitmask forms (084).** Mask sources H body and H y-coordinate
(primary) plus `r`, `s`, and left-padded hash160 (labelled
`control_` everywhere, identical reads, no hypothesis claim) as
256-bit integer masks over draw-order rows; MSB and LSB integer
bit order; mask and complement relative to the pool; canonical
H halves (high→arm A, low→arm B). Reads per selection:
first/last/sum/all low-byte streams, every 32-byte window offset
for single-byte streams, row-aligned starts only for the all
stream, exact whole/first-32/last-32 forms, both endians.

**Roles.** Candidates are reduced mod `n`, zero skipped and
counted, globally deduplicated within this seat (first generating
family kept for the HIT line). Each unique candidate gets two
`mul_jac` calls: against `R`, giving `c` (`cand·R == Q`) and
`-c` (`cand·R == -Q`, free comparison; this also covers the
recid-1 reading, since the recid-1 point is `-R` — recids 0/1
only, no other recid is constructed); against `G`, giving `k`
(`x mod n == r`, z-free) and `d` (compressed point equals the
target) as a cheap replication control, since `k`/`d` are already
dead for these exact forms and a `k`/`d` hit here would signal a
replication or transcription change, not a new channel. `c^-1`
is **not** run (third mul against `Q`; seat 110 specified `c`
only) and is named residual below.

**Zero overlap with seats 103/104, by construction scope.**
Seat 103 ran contiguous low-byte windows, complementary-247,
strided gathers, codepoint deltas, pair-relation bits, metadata
streams and a tone stream (9,316 generated). Seat 104 ran sel9
streams/body-ops/chunk-perms/weighted folds, arm-A assemblies,
H point/coordinate scalars, s/r/hash160-derived scalars and sel9
gaps/lengths (5,959 base generated). No family here reuses any of
those constructions: every candidate here is produced by H bytes
selecting rows with repetition and order (selector) or by
H/control bits selecting a subset without repetition (bitmask).
The nearest neighbours are distinct by source and form: 104's
s/r/hash160-bytes-as-positions selectors are not H-as-selector,
and 104's H coordinate scalars are not H selecting or masking
rows. Scalar-value coincidence across seats is not subtracted
from the unique count and is not claimed either way; dedup is
within this seat only, as in 070/079/084.

Controls asserted before the census: header 39 (recid 0); `s`
bytes all odd and distinct; sel9 positions 11, 41, 43, 91, 137,
161, 171, 177, 217, all arm A; sel9 low bytes byte-equal to the
H body; H on-curve, no zero byte, equal to the
`community_point_claim`; arms 128/128 with arm A on odd
positions; `R` even-y with `x = r`; `Q` round-trips the target
pubkey; `mul_jac(1) == G`, `mul_jac(1, R) == R`; synthetic c-role
control at `c0 = 7` against a synthetic `Q' = 7·R` (c and -c
comparisons fire as the checker uses them, `Q' != Q`); mask
source lengths guarded (H body and every mask source exactly
32 bytes, hash160 exactly 20 before left-padding; no base64 is
decoded in this seat — signature decoding stays in
`tools/oracle.py`, which guards its 65-byte length); ANALYSIS.md
anchors for the 070/079/084 k/d deaths, the 103/104 c lanes, and
this seat's Batch 12 ranking. Any control failure invalidates
the run.

## Counts by construction

| Family | Sources / selections | Generated |
|---|---|---:|
| `sel070_depth1` | H body, full pool | 120 |
| `sel070_depth2` | 36 raw depth-1 bodies, full pool | 4,320 |
| `sel079_depth3_full` | ≤64 picked distinct depth-2 bodies | 120 × picked ≤ 7,680 |
| `sel079_armA_depth1` / `armB_depth1` | H, arm pool | 120 each |
| `sel079_armA_depth2` / `armB_depth2` | all distinct depth-1 arm bodies (≤36/arm) | 120 × distinct ≤ 4,320 each |
| `sel079_armA_depth3` / `armB_depth3` | ≤16 picked distinct depth-2 arm bodies/arm | 120 × picked ≤ 1,920 each |
| `bit084_*` (6 families) | 28 selections, census-exact | ≤ 22,644 (084 bound) |

Selector generated ≤ 24,840; bitmask generated ≤ 22,644; **total
generated ≤ 47,484**, asserted in code, with per-family generated
asserted against the censused formulas. If replication is exact,
CI should print selector 24,840 (4,440 + 20,400) and bitmask
19,452, matching the ANALYSIS.md generated counts for 070/079/084
— the CI print, not this expectation, is the authority, and any
mismatch is a replication discrepancy to report, not to absorb.
Unique ≤ generated after global dedup (cross-family duplicates
absorbed, unlike the per-seat uniques in ANALYSIS.md, so unique
here is not expected to equal 1,218 + 9,928 + 17,132); oracle
muls = 2 × unique plus controls. CI prints census lines,
per-family generated/unique/duplicate-or-zero/hits, totals,
`hits_c / hits_neg_c / hits_k / hits_d`, and elapsed seconds.

## Verdict (conditional on CI)

- `hits=0` with controls green: H-selector forms (070 depth 1–2
  complete; 079 arm depths 1–2 complete over distinct sources,
  depth 3 over the capped evenly spaced subsets) and H-bitmask
  forms (084, controls included as labelled comparison reads) are
  dead in the `c` and `-c` roles as well as re-confirmed dead as
  `k`/`d`, conditional on transcription fidelity. Combined with
  seats 103/104, the named c-role residues then reduce to the
  residuals below; this seat alone does not retire `c` (seat 110
  criteria also require c checking as standard oracle in later
  stream families).
- A `HIT` line with role `c` or `neg_c`: the c-ratio reading is
  confirmed and that family is the channel; report seat + family
  + role + count to the coordinator privately, scalar withheld.
  A `k`/`d`-only hit contradicts the 070/079/084 closures and
  must be reported as a replication/transcription discrepancy
  first, not promoted.

## Residual (not covered, named so the closure is not overstated)

- `c^-1` / `-c^-1` for these selector/bitmask forms (needs a mul
  against `Q` per unique candidate; seats 103/104 covered ratio
  neighbours only for their own families).
- Uncapped depth-3 selector remainders (full-pool and per-arm),
  cross-arm selector chains, concatenation bodies as selector
  sources, depth 4+, exactly as seat 079 left them.
- Bitmask residuals from 084 unchanged: per-byte LSB-first and
  byte-reversed bit orders, reversed selected-row order, non
  draw-order pools, byte-offset all-stream windows, hash160
  right-padding/truncation, swapped arm halves, mask iteration,
  selected positions as a stream.
- Everything transcription-dependent remains conditional on the
  seat 002 community transcription, tones included.

## Next

1. If negative: do not widen caps or add `c^-1` on this family
   without a new prior; the c lead's remaining named work is
   standard c-role checking in Batch 12 stream families (seat 110
   retirement criterion) and the unposted author question Q11
   (does "This is a hint." endorse `c = d/k`).
2. If a sibling seat later wants the ratio-neighbour closure,
   `c^-1` over this seat's exact candidate set is one mul against
   `Q` per unique candidate and should reuse these constructions
   unchanged, with counts stated against this seat's CI unique.

Keyword-kwarg trap grep over `run.py` and this file: clean
(verified by grep before delivery). No f-strings in `run.py`.
