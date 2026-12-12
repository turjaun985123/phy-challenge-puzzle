# Seat 137 — Arm-B correspondence closure certificate

Status: **designed, CI-pending.** No local execution was performed
(CI-only law). Counts below are exact by construction (geometric
counts by exact formula of the printed pair-list lengths); census,
unique and hit counts become final only when CI prints them on the
integrating commit. A hit prints `HIT` + family + role only — never
the scalar, never a WIF.

Labels: **[PROVEN]** CI-checked in this repo · **[INFERENCE]**
follows from labelled premises.

## Mandate

Seat 130 ranked this seat seventh for Batch 14: "Arm-B
correspondence closure certificate. If 126 negative, inventory
every arm correspondence tested and certify none named remains;
else exploit the signal." Seat 126 closed negative in Batch 13 CI
**[PROVEN, ANALYSIS.md]**: cross-arm 153/129 class-key gated pass,
1,552 generated / 1,552 unique, hits=0. Seats 112 (meta-letter arm
interleavings, 11,496/9,105 k/d/c) and 120 (cross-arm
nearest-equivalent offsets, tone/gender keys, 1,552/777) are
likewise dead actual. Arm B is unproven: no tested A↔B
correspondence has produced a hit, and under P5 (arm-A assembly,
arm B filler/second) arm B has no surviving named correspondence.
This seat inventories the tested correspondences, runs the named
bounded residuals, and certifies the remainder.

Scope definition, stated so the certificate cannot overclaim: a
*correspondence* is a named mapping, pairing, ordering or relation
between arm A and arm B (or an arm-defined extraction locus).
Channel encodings of an already-tested correspondence (tuple
interleaves, reversed streams, finer quantization, extra byte
types under a retired program) are not correspondences; they are
listed as non-correspondence residuals below, not certified dead.

## Inventory — every arm correspondence tested

Counts are CI actuals from ANALYSIS.md unless a FINDINGS
construction count is named. `run.py` asserts exact closure
strings for these rows in ANALYSIS.md and in the FINDINGS of seats
014/037/043/086/112/120/126/130, so this table cannot drift from
the record without CI failing.

| Seat | Correspondence | Count | Verdict |
|---|---|---|---|
| 013 | Full / arm-A / arm-B contiguous low-byte windows and rotations, both directions | 11,724 unique (full/arm) | dead k/d |
| 014 | Complementary-247 under riffle of arms (AB, BA), A-then-B / B-then-A, arm-reversed, shuffle/rotate | 9,401 attempts | dead k/d |
| 018 | Equivalence / class-id / tone-rank streams over arms | 3,268 unique | dead k/d |
| 023 | Arm-A assemblies (P5 locus; arm B absent) | 8,112 unique | dead k/d |
| 032 | Mirror neighbours of sel9 (pos±1 bodies, neighbour subsets, point algebra) | 7,182 scalar unique; 417,680 relation attempts | dead, notable=0 |
| 037 | Digitwise arm-A vs arm-B length/tone/gap arithmetic (pairs subfamily) | 144 generated within 10,145 seat unique | dead k/d |
| 043 | Index-adjacency pair relation bits: forward `(A_i,B_i)` and shifted `(B_i,A_{i+1})`, 22 channels, concat/interleave/xor/add/sub/multibit | 10,100 generated / 6,590 unique | dead k/d |
| 057 | Class-representative position streams (first/last occurrence across arms) | 20,880 / 10,518 | dead k/d |
| 068 | Equivalence graph (one-modifier-difference edges, degree/endpoint streams) | 7,900 / 5,255; 100 edges | dead k/d |
| 086 | Geometric nearest-neighbour pairing over measured centroids: A→B, B→A, mutual; A/B order; 16 relation channels | 15,104 / 14,737; mutual 74/126, partner_other=126/126 | dead k/d; correspondence genuinely new, not adjacency |
| 094 | Matrix transpose / anti-diagonal reads over arm-block and arm-row fills | 21,564 / 18,358 | dead k/d |
| 104 | C-role sel9 / arm-A / H assemblies | 5,959 base / 5,272; expanded 15,207 unique vs R | dead c (and k/d base) |
| 110 | Equivalence recurrence gaps (previous equivalent, same order) | 7,728 / 4,945 | dead k/d/c |
| 112 | Meta-letter-programmed arm interleavings (two-pointer A/B merge under phrase selectors) | 11,496 / 9,105 | dead k/d/c |
| 120 | Cross-arm nearest-equivalent offsets, tone-stripped and gender-neutral keys, both directions, signed/abs | 1,552 / 777 | dead k/d/c |
| 126 | Cross-arm nearest-equivalent offsets, full153 and base129 class keys, gated pass all four combinations | 1,552 / 1,552 | dead k/d/c |

Reading of the inventory **[INFERENCE]**: every natural way arm B
could correspond to arm A — by index, by adjacency, by mirror
position, by equivalence class, by geometry, by matrix reshape,
by phrase program — has been constructed and oracle-checked, in
k/d and, where the seat postdates the c-role, in c. The only
named correspondences never constructed are the bounded residuals
in the required seats' own residual lists, run below.

## Residual families run by this seat

| Family | Named source | Construction | Generated |
|---|---|---|---|
| `mirror_single`, `mirror_concat_interleave`, `mirror_xor_add_sub`, `mirror_multibit` | 043 Next step: mirror pairing `A_i`/`B_{129-i}` | Exact seat 043 grid (22 relation channels; single 330 + concat/interleave 1,848 + xor/add/sub 2,772 + multibit 100) on mirror pairs `(2i-1, 2(129-i))`, a partition of 1..256 asserted | 5,050 |
| `sel9prox_forward`, `sel9prox_mirror` | 043 Next step: sel9-weighted relation selection | Forward and mirror pair lists reordered by distance of pair index to nearest sel9 pair index {6,21,22,46,69,81,86,89,109}, ties by index; seat 043 single + multibit per pairing | 860 (2 × 430) |
| `farthest_{tone_stripped,gender_neutral,full153,base129}_{AtoB,BtoA}_{signed,abs}` | 120/126 residual: farthest-equivalent forms not covered | Offset to farthest equivalent in other arm (ties to lower destination), all four named keys, both directions, signed (`offset+128`, sentinel 0) and absolute (sentinel 255), 97 windows × BE/LE | 3,104 (16 × 194) |
| `allequiv_{4 keys}_{AtoB,BtoA}_{count,sum}` | 120/126 residual: all-equivalents forms not covered | Per source row: count of equivalents in other arm (capped 255) and sum of offsets to all equivalents mod 256; windows × BE/LE. Census prints matched and total equivalents per key/direction | 3,104 (16 × 194) |
| `geo_greedy_{a,b}_order`, `geo_hungarian_{a,b}_order`, `geo_{a2b,b2a}_k{2,3}` | 086 residual: greedy one-to-one, optimal (Hungarian), k-nearest k ≥ 2 | Seat 086 measured centroids (imported route); greedy by ascending distance, Hungarian min summed squared distance (synthetic controls asserted), 2nd/3rd-nearest lists both directions. Channels `idx_delta_mod` + `low_first_xor` windows/exact, `tone_pair_code` + `dist_q1` exact only | formula: per list `2·(2·max(0,L-31)+2)+4`; 3,104 at L=126 for all 8 lists |

Total generated = **12,118 + geometric formula** (15,222 at the
seat 086 filled length L=126; asserted ≤ 15,300). Unique ≤
generated, printed by CI; oracle multiplications exactly
2 × unique (G for k/d, R for c), asserted. Every unique candidate
checked as k, d and c. Anchors asserted: header 39; `s` bytes
`5b890b292ba1abd9b1` all odd/distinct; sel9 all arm A, low bytes
== H body, on-curve; arms 128/128; generator/R/Q controls;
inventory strings; synthetic controls for proximity order,
farthest tie-break, encodings, Hungarian optimum (square and
rectangular). Geometric census printed: filled/missing per arm,
greedy vs Hungarian pair counts and total distances, overlaps
with each other and with seat 086 nearest pairing, per-list
lengths and mean distances. Expected: `hits=0`, exit 0, inside
the seat budget (candidate unique below seat 086's 14,737, whose
centroid route this seat reuses; elapsed printed).

## Certificate

Conditional on CI printing `hits=0` for the families above:

**No named bounded arm correspondence remains untested.** Every
A↔B correspondence named in ANALYSIS.md or in the FINDINGS of
seats 043/086/112/120/126/130 is in exactly one of these states:

1. **Tested dead** — the inventory table (seats 013–126).
2. **Run by this seat** — mirror pairing, sel9-weighted relation
   selection, farthest-equivalent and all-equivalents cross-arm
   forms under all four named keys, greedy and Hungarian
   one-to-one geometric assignment, 2nd/3rd-nearest geometric
   lists.
3. **Retired by ruling** — seat 112's interleave program variants
   (tone/name/grey/equivalence-class arm streams, raw-value runs,
   independent per-arm offsets, every-window merged reads): these
   are meta-program forms, meta retired as steps-exhausted at
   seat 121 **[PROVEN, ANALYSIS.md]**, and seat 130 bars further
   meta seats without author input. Revival needs Q10b, not a
   re-grid.
4. **Blocked, not bounded** — anchor-based geometric pairing
   (seat 086): needs template-matched glyph anchors; the template
   gate is invalid (seats 081/106, templates.json empty, no
   derivation under seat constraints). It remains a measurement
   blocker (seat 131's lane), not an untested bounded family.
5. **No bounded parameter named** — distance-threshold graphs
   (no threshold named), k-nearest for k > 3 (no bound named),
   equivalence relations beyond the four named keys (author's
   relation is Q8, unanswered), farthest/all-equivalents under
   unnamed keys. Naming a parameter would create a new family;
   none is named in the record, so none is certified or owed.

Consequence for the pipelines **[INFERENCE]**: P5's falsifier as
seat 130 stated it — "126 negative leaves arm B with no named
correspondence; P5 then survives only as P1 with arm-A elsewhere"
— is now discharged in full, not only for seat 126's
construction. Arm B has no named data correspondence left; any
future arm-B claim must name a new correspondence (or a Q8/Q10b
author answer) before it earns a seat, and P1's "elsewhere"
cannot silently mean "arm B" any more.

## Verdict (CI-pending)

1. **Any `HIT` line** — solved in that family/role; scalar never
   printed, handled under the never-commit-a-key law. A k-hit now
   completes the solve by algebra with exact `z` (seat 116).
2. **`hits=0`** — certificate above stands as scoped. Integrator
   records generated/unique/hits and the geometric census in
   ANALYSIS.md; no further arm-correspondence seat without a new
   named correspondence.
3. **Geometric diagnostic** (no measured centroids) — geometric
   families contribute 0 attempts with `claim=none`; the
   certificate then covers only the non-geometric residuals and
   the greedy/Hungarian/k-nearest lane reopens. Seat 086's census
   (filled 126/arm, mutual 74/126) makes this outcome unexpected.

Traps and honest limits:

- **Correspondence ≠ encoding.** Seat 086's encoding residuals
  (interleaved multi-byte tuples, reversed streams, sel9-ordered
  pair streams, relation bits over geometric pairs, finer
  quantization, second tones) and seat 043's attribute residuals
  (grey/geometry/metadata relation channels under adjacency) are
  channel forms over tested correspondences. This seat does not
  run or certify them; its geometric families read two window
  channels plus two exact channels, not seat 086's sixteen. A
  negative closes the named mappings in these channel forms.
- **Sel9 weighting is this seat's definition.** Seat 043 named
  "sel9-weighted relation selection" without a form; proximity
  ordering is one bounded reading. Other weightings (repetition,
  top-32 selection, rotation) are unnamed forms, not covered.
- **All-equivalents summaries are two aggregates.** Count and
  offset-sum are the bounded summary streams; a flattened
  all-equivalents offset list is length-unbounded under the large
  person class and was not run. Count 0 and sum 0 coincide for
  unmatched rows (sentinel collision, visible in the census).
- **Hungarian cost is squared distance**, rounded to integer
  milli-units; tie-breaking among equal-cost optima is
  deterministic but arbitrary. Greedy is global ascending
  distance. Other assignment costs (sum of distances, bottleneck)
  are unnamed variants.
- **Centroid ≠ anchor** (seat 086's confound, inherited):
  assignment over ink centroids can differ from assignment over
  placement anchors where margins are small; missing cells are
  excluded, so pairs involving unfilled rows do not exist here.
- **Transcription conditional.** All exact-form negatives are
  conditional on the single community transcription (seat 114
  same-author diffs noted); geometric position channels are
  transcription-immune except through arm assignment.
- **Key choice.** Four named equivalence keys, not the author's
  relation (Q8). Farthest/all-equivalents negatives close these
  keys in these forms only.

Keyword-kwarg trap grep over `run.py` and this file: clean
(verified by grep before delivery). No f-strings in `run.py`.
Only `experiments/137-arm-b-correspondence-closure/run.py` and
this file were written; no commits, no shared-file edits.
