# Seat 159 — Dead-list registry v2 + revival audit

Status: **designed, CI-pending.** No local execution was
performed (CI-only law; write + grep + parse only). Counts
below are exact by construction; verdicts become final only
when CI prints them on the integrating commit. No scalar
candidates are generated: **generated=0, hits=0**. The
`registry_checks` count CI prints is in units of needle /
bullet / seat / discrepancy / audit checks, **not** scalar
attempts, and must never be added to attempt totals.

Mission source: seat 150 Batch 16 ranking item 9. Input:
`ANALYSIS.md` Batch 15 actuals (CI 48941992676 green, head
e410536, all 150 experiments ran, key hits=0). `ANALYSIS.md`
was **not edited**.

## Scope rule (the seat 149 lesson, applied)

Scope is **explicitly through Batch 15**: every ANALYSIS
check in `run.py` runs on the text before any
`## Batch 16 results` section. Appending Batch 16 results
therefore cannot break a count asserted here — no asserted
count depends on post-Batch-15 content, and this seat's own
closure bullet, when it lands in a Batch 16 section, is
excluded by construction. Batch 16 closures belong to a
future registry v3 scoped the same way. Needles are
**whitespace-normalized** on both sides
(`" ".join(text.split())`), so ANALYSIS line-wrap position
is not load-bearing; wording, punctuation, bold markers and
numbers still are.

## What was built

Seat 149's registry (131 entries, ids 1–131, through
Batch 14) extended with **entries 132–141** for the Batch 15
closures, actuals exactly as ANALYSIS states them:

| Id | Seat | Status | Family (ANALYSIS scope) | Revival |
|---|---|---|---|---|
| 132 | 142 | INVALID | independent-transcription gate: contract + diff engine executable, artifact absent, gates 3 pass/8 fail, truth NOT_ESTABLISHED, generated=0 | R-NEW-DATA |
| 133 | 143 | CERTIFIED | P1 elsewhere exhaustion: 19 named rows, 6 run residuals 11,670/9,620 hits=0, 13 certified; elsewhere only unnamed / Q7 / transcription diff | R-OUTSIDE |
| 134 | 144 | DEAD | joint arm-bit expansion 704/352 (gated expansion of entry 130) | R-OUTSIDE |
| 135 | 145 | DEAD | prior-puzzle transfer v2 text/z flanks 7,761/7,629; lane retires absent script retrieval | R-NEW-DATA |
| 136 | 146 | DEAD | complement checkpoint oracle: 151 candidates, on-curve 151/295 vs 147.5 null, 2,414 unique | R-OUTSIDE |
| 137 | 147 | DEAD | tone_vs_gender equivalence form 5,232/3,432, distinct=163 | R-OUTSIDE |
| 138 | 147 | CERTIFIED | equivalence sensitivity registry, 19 families, rules R1–R4 | R-GATE |
| 139 | 148 | CERTIFIED | flavour final, strict no-useless FALSIFIED by 2/15, unassigned_strict 0/15, generated=0 | R-AUTHOR |
| 140 | 149 | CERTIFIED | dead-list registry v1, 131 entries, 1,226 checks, X1–X11 | R-SUPERSEDED (this v2) |
| 141 | 150 | DEAD | known-quantity faro/bit-transpose permutations 120/88, transcription-free | R-OUTSIDE |

Seat 141 (author pack GO_POST_SHORT, 5 questions
Q10b/Q11/Q7/Q5/Q9, draft only, NOT posted) joins
`NON_DEAD_SEATS`. Machine checks, both directions, as v1:
all 141 needles normalized-substrings of scoped ANALYSIS,
unique, ids sequential; scoped ANALYSIS parses to **103
bullets** (96 + 7 Batch 15), `BULLET_MAP` claims every
bullet and every registry id exactly once; seats 001–150
covered, disjoint, directories on disk; discrepancies
X1–X14 pinned; exact status/revival histograms asserted;
revival audit rows evidence-pinned (below); anchors as v1.

Status counts: DEAD 109, SUPERSEDED 8, INVALID 8,
REFUTED 5, RETIRED 4, CERTIFIED 7. Revival counts:
R-TRANSCRIPTION 37, R-OUTSIDE 35, R-GATE 22,
R-SUPERSEDED 19, R-NEW-DATA 14, R-AUTHOR 8, R-NONE 6.
R-TRANSCRIPTION is still the largest route and still
blocked on the same missing artifact (entry 132).

## Revival-gate re-audit (Batch 15 actuals)

One row per revival code in `run.py` (`REVIVAL_AUDIT`),
each pinned to an evidence needle in scoped ANALYSIS:

- **R-TRANSCRIPTION — NOT fired.** 142 gate invalid,
  artifact absent, `transcription_truth=NOT_ESTABLISHED`;
  no diff exists, so none of the 37 conditional families
  revives. Seat 152's unblock route is the only path.
- **R-AUTHOR — NOT fired.** 141 recommends GO_POST_SHORT
  but the pack is draft only, NOT posted; Q7/Q9/Q10b/Q11
  all unspent. Owner posting decision (seat 151) is the
  only path.
- **R-GATE — NOT fired.** No signal gate fired in
  Batch 15: 146 on-curve 151/295 vs 147.5 expected null
  is null-consistent, not a checkpoint signal; 147/148/149
  are certificates; grey/coin/name/image gates (129/139)
  unchanged. Entry 138's R1–R4 rules are armed, none fired.
- **R-NEW-DATA — NOT fired.** 142 artifact absent; 145
  script not retrieved (lane retired absent retrieval).
  No named missing artifact arrived.
- **R-OUTSIDE — exercised legitimately, no revival.**
  Seats 144/150 ran forms named in advance outside prior
  scopes, hits=0, now registered (entries 134/141). No
  dead family was re-gridded. This is the gate working,
  not a gate firing.
- **R-SUPERSEDED — fired for registry v1 only**
  (entry 140 → this v2). No dead family was superseded
  in Batch 15.
- **R-NONE — unchanged.** 148 finalizes flavour
  (entry 139) without reviving coin/cracking-face
  grinding; strict no-useless stays FALSIFIED by 2/15.

Net: **revival_gates_fired=0.** Every dead family stays
dead on Batch 15 evidence; the two exercised routes were
pre-registered scope extensions and this registry's own
supersession.

## New discrepancies (X12–X14, pinned, not fixed)

X1–X11 from seat 149 remain pinned and unchanged (X10's
conditional is now spent by 148 actual, entry 139, but the
stale Batch 14 wording still stands in ANALYSIS).

- **X12** Seat 147 carries two closures in two Batch 15
  bullets (dead form entry 137, sensitivity registry
  entry 138); closure-counting by bullet double-counts
  it (X9 pattern).
- **X13** Batch 15 headline counts are approximate
  (~27,901 / ~23,535) unlike earlier exact headlines,
  with 146 subset trials 11,049 + controls 4,000 stated
  separate; batch totals cannot be summed exactly from
  ANALYSIS.
- **X14** Synthesis seat 150's dead family sits in the
  Batch 15 dead bullet, not its synthesis bullet (X9
  pattern again); registered as entry 141 under seat 150.

## Traps and honest limits

- **Scope is ANALYSIS-scope**, as v1: where ANALYSIS
  bundles (X4 worst case), the registry inherits that
  granularity. Batch 15 entries inherit ANALYSIS counts
  verbatim, including X13's approximations — entry scopes
  quote the per-seat numbers, which ANALYSIS states
  exactly, not the approximate headline.
- **INVALID is not DEAD:** entry 132 joins
  23/30/37/76/105/112/123 — no evidence either way on
  transcription truth; revival is the artifact arriving.
- **Entry 136's on-curve count is not a lead:** 151/295
  vs 147.5 null is stated in ANALYSIS itself; treating
  it as a gate firing would be exactly the re-grid this
  registry exists to prevent. Seat 154 may certify scope,
  gated forms only.
- **Entry 133 narrows P1, does not close it:** elsewhere
  survives unnamed, via Q7, or via transcription diff —
  all three routes are named in the entry, none fired.
- Expected CI: exit 0, `generated=0 hits=0`,
  `unmapped_bullets=0 unclaimed_entries=0`,
  `seats_covered=150`, 14 discrepancy pins,
  `revival_gates_fired=0`, well under 60 s.

Keyword-kwarg trap grep over `run.py`: clean (hits are
inside string literals only; verified by grep before
delivery; parse-checked only, no local execution).
No f-strings in `run.py`.

## Verdict / next

**Verdict: registry v2 complete through Batch 15; no
revival gate fired.** 141 entries, 103 bullets both
directions, seats 001–150 covered, X1–X14 pinned. The
programme's two live external routes are unchanged and
both owner/artifact-gated: post the pack (141 GO, seat
151) or produce the independent transcription (142
artifact, seat 152) — either firing revives named
families under this registry, neither has fired.

Next: seat 160 synthesis under seat 150's fixed (a)(b)(c)
park triggers; registry v3 only when Batch 16 closes,
scoped through Batch 16 with the same pre-section split,
adding Batch 16 closures (151–160) as entries 142+.
