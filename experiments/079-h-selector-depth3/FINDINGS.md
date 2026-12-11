# Seat 079 — H-selector depth 3 and arm-restricted forms

Status: **designed, CI-pending.** No local execution was performed
(CI-only law). Generated counts below are exact by construction or
stated as formulas over distinct-source counts that CI prints;
distinct counts, unique counts and the verdict become final only
when CI prints them on the integrating commit. A hit prints `HIT`
plus family only — never the scalar, never a WIF.

## Hypothesis and prior deaths

The proven construction step is selection: the 9 significant `s`
bytes, as 1-based positions in ascending draw order
(11, 41, 43, 91, 137, 161, 171, 177, 217, all arm A), select rows
whose codepoint low bytes form the 32-byte H body byte-for-byte,
on-curve under prefix `03`, with no zero byte (seat 003). Seat 070
ran the same operation with H's own 32 bytes as selectors into the
full 256 rows, iterated to depth 2: **4,440 generated / 1,218
unique, hits=0** (ANALYSIS.md, Batch 07, CI 48840305795). Seat 070
named depth 3 and arm-restricted position maps as its residual;
this seat is that residual, ranked ninth in seat 070's Batch 08
list. The neighbouring selector deaths do not cover it: seat 054
killed `r` / hash160 / pubkey-x bytes as selectors (5,538 raw /
1,888 unique) and seat 058 killed PGP packet bytes as selectors
(11,428 / 6,359) — other sources, full pool only, no iteration of
H. Prior, stated plainly: this extends a family whose depth 1–2
already closed negative, so the prior is weak; the arm-restricted
forms are the fresher half, since sel9 landing entirely on arm A
is the programme's standing fingerprint (seat 020/030) and no seat
has read H as a selector into a single arm.

## Construction

Seat 070's construction, unchanged. Per 32-byte selector source:
3 byte-to-position maps (`b` with 0 mapped to 256; `b+1`; `256-b`)
× 4 selector orders (given, ascending, descending, reversed)
× 10 scalar forms (first-codepoint / last-codepoint /
codepoint-sum low bytes, each BE+LE = 6; all-low-bytes
concatenation first-32 / last-32, each BE+LE = 4) = **120
generated per source**. The next depth's sources are the 36
single-stream output bodies per source (3 maps × 4 orders × 3
streams), exactly as in seat 070; concatenation forms are checked
as scalars but are not selector sources, again as in seat 070.
Every unique scalar gets exactly one `mul_jac`, checked as both
`k` (`x mod n == r`, z-free) and `d` (compressed point equals the
target pubkey); duplicates across families and the zero scalar are
counted, never rechecked.

**Source census first.** `run.py` builds and prints every source
set — raw bodies, distinct bodies, distinct bodies containing a
zero byte, cap, picked count, uncapped remainder, and picked
indices — before any candidate in this seat is checked. Distinct
counts are CI-printed, not guessed here.

**Full-pool depth 3 (bounded subset, honestly capped).** Depth-1
bodies from H (36 raw) are deduplicated; each distinct depth-1
body yields 36 depth-2 bodies; those are deduplicated into the
complete distinct depth-2 source census. Full-pool depth-1/2
candidates are **not** rechecked — they are dead in seat 070; only
their bodies are regenerated as sources. Checking every distinct
depth-2 source at depth 3 would exceed the seat budget, so depth
3 checks at most **64 sources**, chosen evenly spaced over the
deduplicated census in generation order (indices `(i·len)//64`),
not a first-64 prefix, so the subset spreads across map / order /
stream provenance. The remaining distinct depth-2 sources are
residual: this seat does not close full-pool depth 3 exhaustively,
and no future seat should cite it as doing so.

**Arm-restricted forms, depths 1–3.** The pool is the 128 arm-A
rows or the 128 arm-B rows in draw order. The byte map is seat
070's 1..256 position reduced mod 128 into the arm, index
`((pos−1) mod 128) + 1` in 1..128 — i.e. the three byte variants
`b mod 128` (0 and 128 both landing on 128), `(b mod 128) + 1`,
and `128 − (b mod 128)`. Orders and scalar forms are seat 070's.
Each arm chain stays in its own arm: depth 1 from H (complete,
1 source per arm), depth 2 from **every** distinct depth-1 arm
body (complete over distinct sources, at most 36 per arm), depth 3
from a bounded evenly spaced subset of at most **16 distinct
depth-2 arm bodies per arm**, with the uncapped remainder printed
in the census and left as residual.

| Family | Sources checked | Generated |
|---|---|---:|
| `h_selector_depth3_full` | ≤64 picked distinct depth-2 bodies, full pool | 120 × picked ≤ 7,680 |
| `h_selector_armA_depth1` / `armB_depth1` | H, arm pool | 120 each |
| `h_selector_armA_depth2` / `armB_depth2` | all distinct depth-1 arm bodies (≤36/arm) | 120 × distinct ≤ 4,320 each |
| `h_selector_armA_depth3` / `armB_depth3` | ≤16 picked distinct depth-2 arm bodies/arm | 120 × picked ≤ 1,920 each |

Total generated is at most 120 × (64 + 1 + 1 + 36 + 36 + 16 + 16)
= **20,400 by construction** (asserted in code), and unique
scalars cannot exceed generated, so **unique < 25,000** and oracle
muls (= unique) are bounded the same way. Exact generated counts
per family are asserted in code against the censused source
counts; CI prints generated / unique / duplicate-or-zero / hits
per family plus totals and elapsed seconds.

Controls, all asserted before the census and any candidate check:
header 39; `s` bytes all odd and distinct; sel9 positions exact
and all on arm A; sel9 low bytes equal the H body byte-for-byte;
H on-curve; **H contains no zero byte**; `mul_jac(1)` equals the
generator; arms 128/128 with arm A on odd positions and arm B on
even positions; and the ANALYSIS.md anchors for the seat 070
depth-1/2 death (4,440/1,218) and the seat 054 / 058 selector
deaths. Any control failure invalidates the run.

## Verdict (conditional on CI)

- `hits=0` with controls green: H-as-selector is dead at full-pool
  depth 3 **over the capped 64-source evenly spaced subset** of
  the distinct depth-2 census, and dead in arm-A/arm-B restricted
  form at depth 1 and depth 2 completely over distinct sources
  plus depth 3 over the capped 16-source-per-arm subsets — in seat
  070's maps, orders and scalar forms, in both `k` and `d` roles,
  conditional on transcription fidelity. Combined with seat 070,
  the H-selector family then has no complete-depth survivor left;
  only capped remainders remain.
- A `HIT` family line: that family is the channel; the scalar
  stays withheld pending the owner's handling, per the no-scalar
  law.

## Residual (not covered, named so the closure is not overstated)

- The uncapped remainder of the distinct depth-2 census at
  full-pool depth 3 (census prints its size), and the uncapped
  remainders of both arm depth-2 censuses at arm depth 3.
- Cross-arm chains: arm-A output bodies read as selectors into
  the arm-B pool, and vice versa, at any depth.
- Concatenation-form bodies (first-32 / last-32 all-low-bytes) as
  selector sources for a further depth; seat 070's construction
  never used them as sources and this seat keeps that boundary.
- Selector sources derived from H by algebra (negation,
  y-coordinate bytes — seat 051's lane) and depth 4 or beyond.
- Arm maps other than the mod-128 reduction of seat 070's maps
  (e.g. skip-zero variants within the arm, byte-pair readings).

If CI closes this seat negative, the honest next step is not a
bigger cap on the same family without a new prior: the capped
remainders are a budget artefact, and spending a seat to exhaust
them ranks behind any lane with a named mechanism the dead list
does not already cover.

Keyword-kwarg trap grep over `run.py` and this file: clean
(verified by grep before delivery). No f-strings in `run.py`.
