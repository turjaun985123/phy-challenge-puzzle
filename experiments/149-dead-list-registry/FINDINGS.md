# Seat 149 — Dead-list audit + revival-gate registry

Status: **designed, CI-pending.** No local execution was
performed (CI-only law; write + grep + parse only). Counts
below are exact by construction; verdicts become final only
when CI prints them on the integrating commit. No scalar
candidates are generated: **generated=0, hits=0**. The
`registry_checks` count CI prints is in units of needle /
bullet / seat / discrepancy checks, **not** scalar attempts,
and must never be added to attempt totals.

Mission source: seat 140 Batch 15 ranking item 9. Input:
`ANALYSIS.md` at HEAD `d669688` (Batch 14 closed, 140
experiments, key hits=0). `ANALYSIS.md` was **not edited**.

## What was built

`run.py` holds the registry as data: **131 entries** (ids
1–131), one per dead/retired/refuted/invalid/superseded/
certified family or closure in `ANALYSIS.md`, each with
seats, status, exact scope as ANALYSIS states it (counts,
roles, conditionals), a named revival condition
(`REGISTRY.md` defines the 7 codes), and a needle copied
exact from `ANALYSIS.md` (grep-verified fragment by fragment
before delivery, bold markers and line wraps included; two
wrap errors found by grep and fixed: entries 57 and 70).

Machine checks in CI, both directions:

- **Forward:** all 131 needles are exact substrings of
  `ANALYSIS.md`; needles unique; ids sequential; statuses
  and revival codes in the declared taxonomies.
- **Reverse:** `ANALYSIS.md` parses to **96 bullets**;
  `BULLET_MAP` (96 rows) claims every bullet exactly once —
  with registry ids, or a named non-dead reason (proven /
  fact / key-hits headline / synthesis / pack / stale) — and
  claims every registry id exactly once. An ANALYSIS closure
  missing from the registry, or a registry entry with no
  ANALYSIS closure, fails CI. At design time both directions
  are complete: unmapped bullets 0, unclaimed entries 0.
- **Seat coverage:** seats 001–140 each appear in the
  registry or in `NON_DEAD_SEATS` (002 census, 003 proven,
  007 proven, 020 fingerprint, 113 sheet, 115/125/135 pack,
  116 exact-z proven), disjoint; every registry seat has an
  experiment directory on disk.
- **Anchors:** header 39, `s` bytes `5b890b292ba1abd9b1`
  all odd, sel9 11, 41, 43, 91, 137, 161, 171, 177, 217,
  H on-curve, no zero byte.

Status counts: DEAD 104, SUPERSEDED 8, INVALID 7,
REFUTED 5, RETIRED 4, CERTIFIED 3. Revival counts:
R-TRANSCRIPTION 37, R-OUTSIDE 30, R-GATE 21,
R-SUPERSEDED 18, R-NEW-DATA 12, R-AUTHOR 7, R-NONE 6.
The single largest revival route is a transcription diff
(37 families are transcription-conditional) — seat 142 is
the highest-leverage gate in the registry. Second is
R-OUTSIDE (30): scope discipline, i.e. this registry, is
what stands between those and silent re-grids.

## Discrepancies found (honest list, pinned in run.py)

Reported, not fixed — this seat does not edit `ANALYSIS.md`.
Each is pinned by exact needle; fixing ANALYSIS breaks the
pin and forces a registry re-audit, by design.

- **X1** Proven section still says exact signed bytes
  **Not yet** reproduced (8,192 variants); superseded by
  seat 116 exact recovery + seat 124 uniqueness, with no
  forward pointer in that bullet.
- **X2** Open-questions list is stale: Q1/Q2/Q3/Q6 answered
  or transformed by seats 003/007/116/124; list unmarked.
- **X3** Leads section is stale: meta retired (121), c
  retired (120), coin/cracking-face flavour-certified
  (136); leads unmarked.
- **X4** Batch 01 closure bundles seats
  001/004/005/008/009/010 families without naming them;
  registry entry 5's scope cannot be made exact from
  ANALYSIS alone — those seats' FINDINGS govern any rerun
  claim. This is the one registry entry whose exact scope
  is under-specified at source.
- **X5** Seat 042 count/unit anomaly: "279 generated /
  326 unique" — unique exceeds generated, impossible if
  unique is a subset; units must differ or a number is
  wrong.
- **X6** Seat 062 directory is named
  `062-second-transcription`, but its ANALYSIS closure is
  alternate reading orders + no independent second
  transcription obtainable; the name overclaims content.
- **X7** Batch 02 bullet still reads "Meta-clue CLOSED AS
  BAIT (019)" with no forward pointer; reopened seat 091,
  retired seat 121 (entry 14 SUPERSEDED).
- **X8** Seats 008/019 prose phrase shape 6-7-3/16 was
  wrong (code used the real string); their trigram/anagram
  arithmetic needs re-reading at 6-8-3/17 (ANALYSIS Batch
  11 notes this; the seats' own FINDINGS still carry it).
- **X9** Seat 018 carries two closures (equivalence
  streams entry 10, 129-class entry 13); counting closures
  by bullet double-counts it. Likewise synthesis seats
  050/060/070/080/090/100/110/120/130/140 each carry a
  dead family inside a batch dead bullet — the registry
  records them under the synthesis seat, ANALYSIS does not
  separate them.
- **X10** Batch 14 synthesis still says unassigned 2/15
  "flavour-certified conditional on 136 actual" although
  136 closed actual in the same batch; conditional wording
  stale (seat 140's conditionality, now spent).
- **X11** The "Dead (do not re-run)" section lists only
  the 3 pre-batch items; the ~128 batch dead families live
  only inside batch bullets — the scope-creep risk this
  registry exists to close.

Vice-versa check beyond ANALYSIS: at design time an empty
`experiments/144-joint-arm-bit-expansion/` directory existed
in the working tree (parallel Batch 15 seat, untracked, no
`run.py`); it has no ANALYSIS closure because Batch 15 is
not closed. Not pinned — pinning an in-flight directory
would break integration. Batch 15 closures must be added
to the registry when ANALYSIS gains its Batch 15 section,
per the procedure in `REGISTRY.md`.

## Traps and honest limits

- **Scope is ANALYSIS-scope.** Where ANALYSIS bundles or
  abbreviates (X4 worst case), the registry inherits that
  granularity; a family is dead exactly as far as its
  entry's scope says, no wider. Seat FINDINGS remain the
  finer record.
- **Needles are brittle on purpose.** Any ANALYSIS edit
  touching a needle, bullet prefix, or discrepancy pin
  fails CI until the registry is re-audited. That is the
  gate; do not weaken assertions to pass.
- **Bullet parsing assumes** `## ` sections and `- `
  bullets, true at HEAD `d669688` (96 bullets). A format
  change in ANALYSIS fails the count assert first.
- **INVALID is not DEAD.** Entries 23/30/37/76/105/112/123
  produced no evidence for or against their channels;
  their revival is new data, not a gate firing.
- **SUPERSEDED z entries** (4/6/20/36/62/67/83) are dead
  space that exact-z recovery made moot; they stay in the
  registry so nobody re-hunts signed-text layouts.
- Expected CI: exit 0, `generated=0 hits=0`,
  `unmapped_bullets=0 unclaimed_entries=0`,
  `seats_covered=140`, 11 discrepancy pins, well under
  60 s (no candidate generation, no oracle multiplications
  beyond anchor decompression).

Keyword-kwarg trap grep over `run.py`: clean (verified by
grep before delivery; parse-checked only, no local
execution). No f-strings in `run.py`.
