# Seat 127 — P1 construction simulation v2, with known `z`

Status: **designed, CI-pending.** No local execution was performed
(CI-only law; write + grep + parse only). Trial and candidate counts
are exact by construction; every simulated rate and the candidate
verdict become final only when CI prints them on the integrating
commit. A hit prints `HIT` + family + role only — never a scalar,
never a WIF. Synthetic construction scalars are never printed.

Labels: **[PROVEN]** CI-checked in this repo or arithmetic ·
**[CLAIM]** author/community statement · **[INFERENCE]** follows
from labelled premises.

## Hypothesis

P1 (seat 030): the author samples 9 distinct arm-A positions until
the selected glyphs' codepoint low bytes total 32 and land on-curve
(H = reading-rules checkpoint), the sampled order becomes the `s`
byte order, `k` is assembled elsewhere, tiny `s` is chosen, and `d`
is solved from `k` and `z`. Seats 020/030 established the
fingerprints (all 9 `s` bytes odd, H cost ≈ 33 rejection tries,
`1/852` unrestricted successes all-odd); seat 040 left P1's
"elsewhere" as its least falsifiable clause; seat 049 added the
author-style prior (small contiguous chunk, 1-based, ascending,
one primary arm); seat 066 rejected ordered/sorted/library list
generation and left sample-then-shuffle consistent. Seat 116 then
recovered the exact signed text (`joins=1222 trail=0`: single LF
after `online`, blank lines after `minimal structure.`, after the
17-`=` separator and after `since 2022`, no trailing newline)
**[PROVEN, ANALYSIS.md Batch 12]**, so `z` is known exactly and
this simulation replays the full author algebra instead of treating
`z` as a free unknown. `c` is a standard checked role only (seat
120 retirement); no meta-clue form is tested here.

Two questions: (1) which subset-rejection script variants reproduce
the observed fingerprints — all-odd `s`, H cost, prefix `03`,
unsorted-but-how-unsorted `s` order, sel9 spacing — and which are
falsified by them; (2) where can "elsewhere" `k` script-plausibly
live, ranked by simulation structure plus dead-list survival, and
does the top surviving bounded family hit as `k`/`d`/`c`?

Observed fingerprints, recomputed and printed by `run.py` from the
proven bytes: sel9 `11, 41, 43, 91, 137, 161, 171, 177, 217`, all
arm A, low bytes = H body byte-for-byte, prefix `03`; `s` order
inversions, span, min/max internal gap printed as `obs_*` beside
every simulated variant so CI compares like with like. No simulated
rate is guessed or asserted in code.

## Method

`run.py` (deterministic, pure stdlib, seeded RNG only — seeds
127001–127006 printed; no unseeded randomness) does four things:

1. **Anchors.** Header 39; `s` bytes `5b890b292ba1abd9b1` all
   odd/distinct; sel9 as above; arm A = odd positions 1..255;
   sel9 low bytes = H body, on-curve under `03`; generator control;
   exact-`z` text rebuilt from `oracle.SIGNED_TEXT` at seat 116's
   evidenced markers with `joins=1222` joiners, asserted to recover
   the target pubkey, `z` printed (hash of public text).
2. **Subset-rejection simulation, 131,000 exact trials.**
   - Pools, 30,000 trials each: arm A (odd positions), `1..255`,
     `1..256` (position 256 has no `s` byte; its accepted rate is
     printed as `contains_256`); arm A with replacement, 20,000.
     Each trial draws 9 positions, reads ascending low bytes,
     records len-32 and len-32+on-curve (+prefix-03) acceptance.
   - Acceptance/order variants read off the same arm-A draws
     (paired design, no extra trials): len32-only (on-curve rate
     among len-32 is the H-cost discriminator), prefix-03-required
     (cost doubles if the author fixed the prefix in advance),
     `s` sorted, and bucket-stable partial sorts (stable sort by
     position bucket 32/64/128 — scripts that sort coarsely, e.g.
     by spiral quadrant, before writing `s`).
   - Local-repair script, 1,000 starts, cap 5,000 replacements:
     start from a random arm-A 9-set, replace one random position
     with a random unused arm-A position until acceptance; cost is
     replacements, final list order is `s` order.
   - Sequential length-budget script, 20,000 attempts, draw cap
     200: draw arm-A positions one by one, rejecting any draw that
     breaks the exact 32-codepoint budget at exactly 9 glyphs,
     then require on-curve; `s` order is draw order.
   - Per variant CI prints: trials, accepted, acceptance rate,
     expected tries (H cost), all-odd rate, distinct rate,
     prefix-03 rate, sorted rate, inversion mean and rate
     `<= obs_inversions`, span mean and rate `<= obs_span`, min-gap
     mean and rate `<= obs_min_gap`, max-gap mean and rate
     `>= obs_max_gap`. These are printed measurements, deliberately
     not asserted — asserting a simulated rate would be the
     guessed-assert trap.
3. **Construction replay with known `z`, up to 200 constructions.**
   For each of the first 200 accepted arm-A subsets: `k` from that
   subset's rest-of-arm-A all-low stream (first 32 bytes, the
   top-ranked elsewhere location below), `s` = sampled positions in
   sample order as a 9-byte integer, `R = k·G`, `r` from `R`,
   `d = (s·k − z)/r mod n` with the exact seat-116 `z`. CI prints
   constructions done, degenerate count, algebra-verified count
   (asserted equal to done — a construction count, not a simulated
   rate), header-39 rate (recid parity is a free 1-bit roll unless
   the author tweaked an input, seat 020) and full-width-`r` rate.
4. **Elsewhere ranking + bounded extraction test** (below). Every
   unique candidate gets two oracle multiplications (`·G` decides
   `k` by `x mod n == r` and `d` by target pubkey; `·R` decides
   `c` by `c·R == Q`), asserted in the summary arithmetic.

Structural point the simulation makes explicit **[INFERENCE]**:
the rejection path — how many subsets were drawn and discarded,
the RNG state, the next subset in the stream — leaves no trace in
the published artifacts. A solvable puzzle therefore cannot hide
`k` in rejection history or unseeded RNG output; `k` must be a
deterministic function of published data (image, text, signature).
That recoverability gate, plus proximity to variables the P1 script
already holds (pool list, selected list, H body, text) and
dead-list survival, is the ranking rule. It is a labelled
heuristic, not evidence; the oracle decides the tested families
exactly.

## Elsewhere ranking (printed by `run.py`, 10 rows asserted)

| Rank | Location | Script variable | Dead-list status |
|---:|---|---|---|
| 1 | Rest of arm A (119 non-selected glyphs) | pool list minus selected | **Survives — tested here.** Seat 013 killed contiguous windows of the full arm-A streams (sel9 included); seat 014 killed complement-247 orderings/windows; seat 023 killed non-contiguous full-arm-A assemblies. Windows over the arm-A remainder subsequence itself were never generated |
| 2 | Sel9 arm-A neighbour shifts (all nine shifted by one even offset) | selected list shifted inside the pool | **Survives — tested here.** Seat 030/032 killed arm-B neighbours (pos ±1); seat 022 killed one-at-a-time neighbour substitutions. All-nine same-offset arm-A shifts were never assembled |
| 3 | Complement 247 / arm-B mirror | other glyphs | Dead 014/030/032 |
| 4 | Sel9 / H transforms | H body | Dead 021 (and 047 error neighbourhood) |
| 5 | Full arm-A assemblies | whole data arm | Dead 013/023 |
| 6 | Gaps / lengths / permutation rank | positions, lengths | Dead 037/038/039 |
| 7 | Equivalence-class streams | class keys | Dead 018/053/057/096/110/120 |
| 8 | RNG state / rejected draws / next subset | rejection path | Unrecoverable from artifacts by the gate above; artifact-seeded forms dead/no-signal 082. Ranked low regardless of script plausibility |
| 9 | Text / date / headline parameters | signed text | Dead 040/065; text's role is now assigned as the exact `z` source (116), which also kills P6's second-channel-`z` necessity |
| 10 | PNG / PGP / coin second channel | second channel | Dead or gated in their lanes; P6 `z`-need dead via 116 |

Note on an indistinguishable variant: choosing 9 distinct odd
`s` bytes first and then checking H (seat 030's P2 restricted to
odd bytes) has exactly the arm-A pool distribution, since arm A is
precisely the odd positions **[PROVEN anchor]**. Simulation cannot
separate "sampled from arm A" from "sampled odd bytes"; only the
`s`-order and spacing fingerprints can separate order rules.

## New candidate families tested

**`rest_armA_*`** — the 119 non-selected arm-A glyphs in draw
order, six streams (`all_low` every-codepoint low bytes; per-glyph
`base_low`, `last_low`, `mid_byte`, `high_byte`, `cp_count`),
every circular 32-byte window, big- and little-endian. Reversed-
stream windows coincide with the little-endian set over circular
offsets, so there is no separate direction axis. Generated =
`2 × (len(all_low) + 5×119)`; nominally `all_low` is 384 bytes
(arm-A total 416 per seat 023, minus sel9's 32), giving
`2 × 979 = 1,958`. CI prints the realised stream lengths through
the generated counts; the total is asserted against the formula
over actual lengths, not against the nominal number.

**`sel9_shift_*`** — all nine sel9 positions shifted by the same
even offset in `−16..+16` excluding 0 (16 shifts, staying on arm A,
wrapping the 256 ring), ascending and `s`-order readings, five
forms (`all_low` first-32 / last-32, zero-padded if a shifted
subset totals under 32 codepoints; `base_low`, `last_low`,
`cp_count` tiled to 32), both byte orders.
Generated = `16 × 2 × 5 × 2 = 320` (asserted).

Total generated nominally **2,278** (asserted as
rest-formula + 320); unique ≤ generated after mod-`n` dedup and
zero-skip, printed by CI with per-family generated counts,
`oracle_muls = 2 × unique`, `hits`, `sim_trials=131000`, elapsed.
Expected on a negative: `hits=0`, exit 0, well under the 60 s seat
bound (simulation is sampling + ~9% on-curve checks; candidate
multiplications ≈ 4.6k Jacobian muls at most).

Honest limits:

- **Transcription conditional.** Every stream form rests on the
  single community transcription (seat 114: same-author second
  copy, sel9/arm-A survive). A negative closes these exact forms
  conditional on it, nothing more.
- **Stream choice.** `tone_byte` and `second_low` rest streams are
  not generated (their full-arm-A forms are dead in seat 023; the
  rest-subsequence forms are a named residual, not completeness).
  Fold/stride/bit forms over the rest subsequence likewise remain
  a residual if windows close negative — ranked below windows
  because seat 023's full-arm-A non-contiguous deaths lower their
  prior, not because they are covered.
- **Shift range.** ±16 covers near neighbours a script would
  plausibly use; larger even shifts are a different, weaker family
  and are not claimed.
- **Simulation scope.** Variants are the named script shapes only.
  A fingerprint match is consistency, not proof of the author's
  script; a mismatch falsifies only that variant shape (e.g.
  sorted-`s` is falsified by any unsorted observed `s`, bucket
  sorts live or die by the printed inversion rates).
- **Construction replay** uses rest-of-arm-A `k` by design (the
  ranked location); it proves the algebra closes with known `z`
  for any `k`, and measures header/`r` fingerprints — it does not
  evidence that the author used that `k` source.

Keyword-kwarg trap grep over `run.py`: clean (verified by grep
before delivery). No f-strings in `run.py`.

## Verdict (CI-pending)

Read the CI printout in three parts. (1) Fingerprints: the variant
rows whose all-odd rate, expected tries, prefix-03 rate, inversion
rates and spacing rates jointly cover the observed `obs_*` values
are the surviving author-script shapes; rows that cannot produce
the observed fingerprint (sorted-`s` against unsorted `s`;
unrestricted pools against all-odd `s` at their printed rate;
len32-only against on-curve H at its printed rate) are falsified
as script shapes, narrowing P1's first clause. In particular the
inversion comparison decides whether pure sample order explains
`s` order or a partial-sort/bucket script (or `s`-bytes-first) is
needed, and the spacing rates decide whether any min-gap/span
constraint beyond rejection is required. (2) Construction replay:
`algebra_verified == done` with header-39 rate near one half
confirms known-`z` P1 construction is unremarkable — no extra
grinding is needed to explain header 39 or full-width `r`.
(3) Candidates: a `HIT family=… role=…` line solves or identifies
the elsewhere location (a `k` hit plus exact `z` yields `d` by the
replayed algebra; report seat + family + role to the coordinator,
nothing else). `hits=0` with anchors clean closes rest-of-arm-A
circular windows in the six streams and all-nine arm-A shifts
±16 in the five forms, conditional on the transcription — P1's
elsewhere then survives only in the named residuals (rest
fold/stride/tone forms, larger shifts) or outside stream assembly
altogether, which is itself the ranking information seat 130
needs. Coordinator: record the printed variant table and
generated/unique/hits here after the CI run before any rate is
quoted as measured.

## Next step

If CI closes both families negative: do not re-grid rest windows.
The surviving P1 elsewhere residuals, in order, are (a) rest-of-
arm-A non-window assemblies (fold/stride/bit over the 119-glyph
subsequence, one bounded seat), (b) the script-shape consequence
of the inversion fingerprint — if pure sample order is falsified
by CI's rates, the bucket/partial-sort shape that survives names
its own extraction order for a follow-up; if sample order survives,
`s` order is a pure trace and no order-based extraction deserves
another seat — and (c) the author pack (seat 125 decision), since
Q7 (where `k` lives) is now the single question P1 cannot answer
from artifacts alone. If either family hits, extraction is done:
derive `d` from `k` and exact `z` privately and stop.
