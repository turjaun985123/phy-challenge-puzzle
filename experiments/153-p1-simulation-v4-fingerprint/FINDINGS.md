# Seat 153 — P1 simulation v4, fingerprint fit

Status: **designed, CI-pending.** No local execution was performed
(CI-only law; write + grep + AST parse only). Simulated rates become
final only when CI prints them on the integrating commit; no rate
below is quoted as measured. Analytic values are arithmetic and are
labelled as such. **generated=0 scalars, oracle_candidate_checks=0**
— this seat grinds nothing; simulation trials (160,000 by
construction across 6 datasets) are counted separately in the CI
printout as `sim_trials`. No simulated byte string or scalar is
printed, and nothing simulated is compared with `r`, `Q` or the
target pubkey. A key is never printed or committed; there is no hit
line in this seat because there are no candidates.

Labels: **[PROVEN]** CI-checked in this repo or arithmetic ·
**[CLAIM]** author/community statement · **[INFERENCE]** follows
from labelled premises.

## Mandate and state

Seat 150 ranked this seat third in Batch 16: "Generative
author-script simulation scored against observed fingerprints (9 odd
distinct `s` bytes, sel9 all arm A, H no zero byte, arms 128/128);
rank elsewhere locations by fingerprint likelihood, generated=0
scalars." State: unsolved, key hits=0 through Batch 15 (CI
48941992676 green, head e410536) **[PROVEN, ANALYSIS.md]**; exact
unique `z` (116/124); P1 the sole surviving construction pipeline
(subset rejection, H = checkpoint, `k` elsewhere, arm-A or
off-image — P5 collapsed into P1 at 137, arm-B elsewhere closed);
seat 143 exhausted all 19 named elsewhere locations (6 residual
families 11,670/9,620 hits=0, 13 certified), so elsewhere survives
only as an unnamed location, author Q7, or a transcription diff.
Seat 132 simulated construction *orders* (k-first vs d-first vs
fixed-point vs text-last) and tested rest residuals; seat 020
replayed assembly rules. Neither scored competing *generative
scripts for the subset and image themselves* against the full
fingerprint vector, nor ranked elsewhere locations after 143's
exhaustion. That is this seat.

## Method

`run.py` (deterministic, pure stdlib, seeds 153001–153006 printed,
no f-strings):

1. **Anchors, asserted** (proven invariants only): header 39; `s`
   bytes `5b890b292ba1abd9b1` all odd/distinct, sample order
   unsorted; sel9 11, 41, 43, 91, 137, 161, 171, 177, 217 all arm
   A; arms 128/128 perfectly alternating; sel9 codepoint total 32,
   low bytes == H body, H no zero byte, on-curve under prefix `03`;
   generator control; exact-`z` recovery via the seat-116
   construction. Pool composition, tone counts, observed structural
   byte count, gaps, inversions are **printed actuals**, not
   asserted.
2. **Fingerprint vector.** The five mandated fingerprints plus
   three the same artifacts carry: `s` order unsorted, sel9 spread
   (range/max/min-gap), and H structural-byte count — bytes in
   {0D, 0F, 40, 42, FB, FC, FD, FE, FF}, the low bytes of ZWJ, VS16,
   gender signs and skin-tone modifiers. A glyph-spelled body is
   rich in these; a uniform random body is not. This is the
   fingerprint that separates "H spelled by glyphs" from "H chosen
   as a point first".
3. **Six simulated datasets** (seeded): 40,000 distinct 9-draws
   from arm A (pool128), 40,000 from all 256 (pool256), 20,000
   uniform distinct `s` bytes 1–255, 20,000 pool128 draws with
   replacement, 20,000 contiguous 9-blocks of arm A, 20,000 uniform
   32-byte bodies. Each draw is scored on distinct / all-arm-A /
   unsorted / length-32 / on-curve / prefix-03 / no-zero /
   structural count / range / max / min-gap. On-curve is tested
   only for length-32 draws, keeping the seat far inside its time
   bound; CI prints `elapsed_s`.
4. **Script scoring, rule fixed in advance.** Each of 10 scripts
   declares its intended rejection set R (what the author loops
   until). Fingerprints inside R are design goals, not evidence.
   Evidence is `log10 P(observed fingerprints outside R |
   accepted)`, printed beside author cost `log10(expected tries)`;
   the total is their difference, a description-length score, not
   a posterior (no priors over author scripts are claimed). Hybrid
   rows multiply a simulated conditional rate by an exact analytic
   factor where the conjunction is too rare to count directly
   (all-arm-A, all-odd, distinct-with-replacement), under a printed
   independence assumption the pool256 counters let CI check.
5. **Elsewhere overlay + ranking.** On simulated accepted subsets
   only, representative location byte strings are inspected for
   length/zero-byte degeneracy (never printed, never converted to
   a scalar, never oracle-checked); capacity upper bounds are
   computed from pool tone entropy etc. under a labelled
   independence assumption. Twelve location classes (143's rows
   collapsed, plus successors) are scored by a printed component
   rubric under three weightings (base, dead-heavy,
   proximity-heavy), so the ranking's sensitivity is in the
   printout, not asserted.

## Which fingerprints discriminate (analytic part)

- **All arm A / all odd — strong.** Sampling 9 distinct positions
  from all 256 lands all-arm-A with probability
  C(128,9)/C(256,9), log10 ≈ −2.77 **[PROVEN arithmetic; CI prints
  exact]**. Uniform `s` bytes 1–255 are all odd at a similar rate.
  This is the fingerprint that forces a pool restriction (or an
  explicit arm rejection costing the same factor): script A beats
  B/C/F by roughly this many orders in total score, by
  construction of the scoring rule. B (surprising output) and C
  (costly rejection) tie each other — the same evidence priced two
  ways **[INFERENCE]**.
- **Arms 128/128 alternating — decisive for image generation.**
  IID arm assignment gives perfect alternation at log10 ≈ −76.7,
  a balanced random shuffle at ≈ −75.5, deterministic interleaved
  arms at 0 **[PROVEN arithmetic]**. The image was built as two
  interleaved arms (or an equivalent alternating draw), not
  assembled then labelled. Any elsewhere location that needs arm B
  to be the data arm must explain why the checkpoint subset sits
  entirely in the other arm — on top of 137's closure.
- **H structural bytes — decisive against H-first.** A uniform
  32-byte body reaches the observed structural count with
  binomial-tail probability roughly twenty-plus orders below 1
  (exact value printed by CI from the observed count)
  **[PROVEN arithmetic given the printed count]**, before costing
  the search for 9 glyphs spelling a chosen point at all. H was
  spelled by glyphs, not chosen as a point and then encoded.
- **Unsorted `s`, sel9 spread — deterministic against two script
  shapes.** Sorted-output `s` cannot produce the observed order
  (a random sample order equals sorted with probability 1/9!,
  log10 ≈ −5.56, and the observed order is not sorted)
  **[PROVEN]**; a contiguous arm-A block has range 16 against the
  observed spread (asserted in code, observed range printed).
  Sample order was preserved as data, and the subset was drawn
  from across the arm, not scanned off the top.
- **No zero byte, prefix 03, on-curve, distinct — weak, by
  design of the measurement.** A uniform body has no zero byte
  with probability (255/256)^32 ≈ 0.88 **[PROVEN arithmetic]**,
  and pool low bytes contain few zeros (printed), so the
  conditional no-zero rate under script A is expected to be high:
  H's clean body needs no zero-rejection to explain it. Prefix 03
  and on-curve are one bit each; distinctness under
  with-replacement sampling is log10 ≈ −0.13. Scripts D (reject
  length only, luck into on-curve) and E (pad/truncate) are
  therefore expected to score near A in total — the
  description-length invariance for cheap fingerprints. If CI
  instead prints a low conditional no-zero rate under A, that
  pre-registered branch re-prices no-zero as a real rejection
  condition the author coded; likewise a near-zero
  `cond_structural_ge_obs_rate` under A would mean glyph choice
  was biased toward modifier-rich glyphs beyond length-32
  conditioning. Either surprise must be reported before the
  ranking below is quoted.
- **Length 32 + on-curve — the intended checkpoint.** Its cost is
  the simulated expected tries under A (printed); it is the one
  rejection loop P1 already posits, and every surviving script
  pays it or its equivalent.

## Elsewhere ranking (rubric exact by construction; weights heuristic)

Components: gate (recoverable from published data; 0 = ranked
last regardless), proximity to variables the subset script holds
(3 rest/H/sel9, 2 pool/image metadata, 1 separate artifact, 0
external), capacity (2 ≥256 author-controllable bits, 0 far
below), dead penalty (0 unnamed successor form, −2 named forms
dead, −4 closed/gated/flavour/retired), fingerprint cost (extra
rejection / cross-arm / second planted structure). Base score =
proximity + capacity + dead + fingerprint. The overlay's expected
finding, stated in advance: for any 32-byte location, extra
rejection beyond the H loop is negligible (a `k` with a zero byte
is valid; only `k`=0 or `k`≥n is degenerate), so fingerprints do
**not** separate the top locations — recoverability, capacity,
dead-list status and script proximity do **[INFERENCE]**.

| Rank (base) | Location | Score | Basis |
|---:|---|---:|---|
| 1 | Rest-of-arm-A, unnamed assembly form | 3 | 143 rows 1–6 named forms dead; pool remainder is the variable the script already holds; capacity ample |
| 2= | H point arithmetic, unnamed form | 2 | 051/045 named forms dead; H held; capacity only via subset choice |
| 2= | Whole-arm-A metadata, unnamed encoding | 2 | Tone/class/name/grey named forms dead; pool metadata held; tone-sequence capacity printed |
| 4= | Second checkpoint in complement | 1 | 146 candidates at null rate, oracle-dead; requires a second planted structure (fingerprint cost −2) |
| 4= | Sel9 metadata only | 1 | Held, but capacity far below 256 bits — a constrained/brute-forceable space |
| 6= | Arm-B complement | −1 | 137 closure + sel9-arm-A-only fingerprint |
| 6= | PNG pixel/grey channel | −1 | 129 no-signal, 139 no-gate; separate encoding step |
| 8= | Text/headline/date parameters | −3 | Text assigned as exact-`z` source (116); 065 dead; capacity low |
| 8= | PGP/coin/meta channel | −3 | 136 flavour, 121 meta retired, 139 gated; capacity low |
| 8= | Prior-puzzle constant | −3 | 145 lane retired absent script retrieval |
| gate-failed | RNG state / rejected draws | — | 143 row 15 infeasible: no trace in artifacts |
| gate-failed | Uniform `k` nowhere encoded | — | Unsolvable by design |

Sensitivity (printed by CI, exact from the rubric): rest-of-arm-A
unnamed assembly stays top under all three weightings; H-arithmetic
and whole-arm-A metadata swap or tie beneath it; second checkpoint
rises only under proximity-heavy weighting and never reaches the
top cluster. The honest reading is a **top cluster, not a winner**:
fingerprint likelihood cannot separate rest / H / metadata
locations, because all three are read off variables the canonical
script already holds at zero extra fingerprint cost. What separates
them is only which *named forms* are already dead — and 143 showed
the named forms of the top location are dead in every form anyone
has named so far.

## Traps and honest limits

- **Transcription conditional.** Every pool statistic and
  simulated rate rests on the single community transcription
  (131/142: truth not established). Analytic rows (all-arm-A,
  alternation, sorted order, uniform-body tails) do not.
- **Score is not a posterior.** No prior over author scripts is
  defensible from artifacts; totals compare description lengths
  under the stated rule. Near-ties (expected for A/D/E) mean
  "indistinguishable by these fingerprints", not "equally likely
  scripts" in any stronger sense.
- **Hybrid-row independence** (arm/parity vs length/on-curve) is
  an assumption, printed per row; the pool256 dataset's own
  conditional counters are the check, at low count.
- **With-replacement acceptance** is counted distinct-only in
  `evaluate`, so script G's expected tries are an upper bound;
  its distinctness factor is analytic and weak either way.
- **Uniform `s` bytes** are drawn 1–255 (byte 0 and position 256
  unreachable in that script shape); labelled in the printout.
- **Capacity bounds** assume independence (tone entropy × 128);
  they are upper bounds on design freedom before the image was
  fixed, not entropy available to a solver. Pool-fixed locations
  are constants once published — which is exactly why a named
  form, once tested, is dead for good, and why the top-ranked
  location is a *class* awaiting a named form, not a lead.
- **Rubric weights are judgement.** They are printed in full and
  re-weighted two ways; a reader who weights differently gets a
  different order below the top cluster. The gate-failed rows are
  not weight-sensitive: unrecoverable `k` locations contradict a
  solvable puzzle **[INFERENCE from 143 row 15]**.
- **Fingerprint set is not exhaustive.** Grey values, glyph names
  as a sequence, and pixel geometry are not scored here (129/139
  govern those channels); a script differing only there is
  invisible to this seat.

Keyword-kwarg trap grep over `run.py`: clean (verified by grep and
AST parse before delivery; zero f-strings). Only
`experiments/153-p1-simulation-v4-fingerprint/run.py` and this file
were written; no commits, no shared-file edits.

## Verdict (CI-pending)

1. **Expected branch** — script A top by roughly the all-arm-A
   factor over B/C/F, D/E near A, H/I deterministic mismatches,
   J buried by the structural tail, conditional no-zero and
   structural rates under A unremarkable: the canonical P1 script
   (two interleaved arms, 9 distinct arm-A glyphs rejection-sampled
   to length-32 on-curve H, sample order written as `s`, `k` read
   from a variable that script already holds) is the only
   fingerprint-consistent generative shape, and elsewhere is the
   top cluster above. Coordinator records the printed script table
   and elsewhere order in ANALYSIS.md; no rate is quoted as
   measured before that printout exists.
2. **Surprise branch** — any conditional rate under A far from the
   weak-fingerprint expectation (no-zero, structural, range,
   min-gap): the author coded an extra rejection or selection bias
   beyond length+on-curve, which is itself a named, bounded lead
   (the biased variable is a candidate `k` carrier) and pre-empts
   the ranking until priced.
3. **Anchor failure** — the transcription or exact-`z` anchor
   moved; stop and report, do not re-grid.

## Next step

Do not re-grid rest assemblies. In order: (a) author pack Q7 —
where `k` lives — remains the single question fingerprints cannot
answer, since the top cluster is fingerprint-degenerate; (b) any
future extraction seat on the top cluster must first *name its
form* and clear it against the dead-list registry (seat 159's
lane), with a script-variable story for the order it reads (e.g.
the order the author held the pool list in, generation order vs
draw order — posed here as a question for that seat to check
against the registry, not claimed as an unnamed form); (c) seat
154's gated second-checkpoint certificate, since rank 4 is the
one top-cluster-adjacent location with a certifiable absence
scope; (d) transcription truth (seat 152), on which every
pool-conditional rate here rests.
