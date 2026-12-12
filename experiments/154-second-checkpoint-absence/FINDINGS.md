# Seat 154 — Second-checkpoint absence certificate, gated

Status: **designed, CI-pending.** No local execution was performed
(CI-only law; write + grep + parse only). Counts below are the
recorded Batch 15 actuals from ANALYSIS.md or arithmetic on them,
labelled where derived; `run.py` parses the actuals from
ANALYSIS.md and needle-asserts every scope statement against the
146 FINDINGS, the 146 `run.py`, the 150 FINDINGS and ANALYSIS.md.
This seat generates no candidate, so no scalar or WIF can print.

Labels: **[PROVEN]** CI-checked in this repo or arithmetic ·
**[CLAIM]** author/community statement · **[INFERENCE]** follows
from labelled premises.

## Mandate and verdict up front

Seat 150 ranked this seat fourth in Batch 16: *"If 146 negative:
certify exactly which 9-row subset rules were excluded, run only
the gated complement forms 146 names."* Seat 146 is actual
negative **[PROVEN, ANALYSIS.md]**: Batch 15 closed CI run
48941992676 green, head `e410536`, key hits=0; seat 146 ran
11,049 rule subset trials + 4,000 controls separate, found 151
candidates with on-curve 151/295 against 147.5 expected under the
null, and oracle-checked 2,414 unique scalars, hits=0.

**Verdict: `SECOND_CHECKPOINT_ABSENCE` certified for exactly the
146 rule scope below, and nothing wider. No gated complement form
is named by 146, so this seat is a certificate with
`generated=0`** **[INFERENCE from the classification below]**.
Inventing parameters for the untested categories 146 names would
be the post-hoc rule addition 146 pre-registered against
("Adding a rule after seeing CI output would be a new seat, not a
fix round" — and a new seat still needs a named bounded form,
which none of the three remainders supplies).

## Scope certificate — exactly what 146 excluded

Checkpoint form **[PROVEN, 146]**: a unique valid 9-row subset of
one pool — **Acomp** (arm-A complement, 119 rows, sel9 removed)
or **B** (arm B, 128 rows, containing the sel9 mirror rows
`sel+1`) — whose rows carry exactly 32 codepoints in total, whose
low-byte body in ascending draw order has no zero byte, with
`x < p`, `x` on-curve, and `x` distinct from `x_H`, `r`, `x_Q`.
Prefix parity was not a filter (any on-curve `x` admits both
`02` and `03`). 4,000 deterministic LCG control subsets (2,000
per pool) measured the base rate and were never candidates.

| Family | Rule exactly as pre-registered | Generated |
|---|---|---|
| `stride_pool` | Circular strides in pool order: every start, steps {1,2,3,5,7,9,11,13,17,19,23,29,31} coprime to pool length (11 steps for 119, 12 for 128), both directions, 9 rows, both pools | 119·11·2 + 128·12·2 = **5,690** |
| `byte_source` | 8 selector streams (`r`, `z`, H body, Q-x, `r^z`, `r^H`, `z^H`, bytewise `r+z`) × 32 windows (24 consecutive 9-byte + 8 stride-3) × 4 mappings (pool index mod len; arm index mod 128; parity-forced direct position; scaled pool index) × 2 pools; sel9 / out-of-pool landings invalid, never repaired | 8·32·4·2 = **2,048** |
| `sel_transform` | Sel9 translations, xor masks, reflections (256 each, position 0 read as 256) and multiplications mod 257 (255), classified into Acomp / B / out-of-pool; sel9 itself excluded; mixed-arm results invalid out-of-pool | **1,023** |
| `class_rules` | 30 row-class filters (codepoint length 1–8; tone presence and each of 5 tones; ZWJ/VS16/gender presence and absence; name-length parity/mod-3; first-low-byte parity; last-low-byte modifier/plain) × 6 picks (first 9, last 9, evenly spaced, step 2/3/5) × 2 pools, only where the class has ≥9 rows | ≤360 by construction; **312 derived** (11,049 recorded total − 10,737 exact families) |
| `gap_walk` | Walks from every pool row, both directions: sel9 internal gaps (30,2,48,46,24,10,6,40) in position space and halved in pool-index space; `s` bytes as pool steps in `s` order and sorted order | 247·4·2 = **1,976** |

Total rule trials **11,049** **[PROVEN, ANALYSIS.md]**; the
`class_rules` 312 is the residual of that recorded total over the
four exact family counts **[PROVEN arithmetic, derived]** and
respects the ≤360 bound. Unique-subset and per-family
valid/invalid counts were printed by 146's CI run but are not
recorded in ANALYSIS.md, so they are not restated or guessed
here.

Downstream exclusion **[PROVEN, 146]**: each of the 151
candidates contributed 16 scalar forms (`body_be`, `body_le`,
`body_neg`, `body_inv`, `body_xor_r`, `body_xor_z`, `body_xor_H`,
`body_plus_r`, `body_minus_r`, `body_plus_z`, `body_minus_z`,
`pos_be`, `pos_le`, `armidx_be`, `firstlow_be`, `lastlow_be`),
globally deduplicated to 2,414 unique scalars, each checked as
`k`, `d` and `c` (exactly 2 multiplications per scalar), hits=0;
candidates also received 10 small-combination point-relation
checks each against {Q, R, H, G} and `x mod n == r` (the
notable count is not recorded in ANALYSIS.md and is not guessed
here). The on-curve rate 151/295 sits at the
null expectation 147.5, so the candidates are chance on-curve
subsets, not a second checkpoint signal.

No truncated remainder is owed **[PROVEN arithmetic on actuals]**:
relation checks covered the first 400 candidates and only 151
existed; the oracle cap admitted a candidate only if its at most
16 new scalars fit under 4,000, and the final count was 2,414
(2,414 + 16 ≤ 4,000 at every admission decision), so
`candidates_truncated=0`. Candidates (151) equal on-curve
eligible subsets (151), so the known-`x` exclusion removed none
**[derived]**.

## Gated complement forms: none named

146 names exactly three remainders, all in one traps sentence:
*"Gap rotations, other selector streams/mappings, and class
definitions outside the 30 filters remain untested by
construction."* Classification **[INFERENCE]**:

| Remainder named by 146 | Gated complement form? | Why |
|---|---|---|
| Gap rotations | No | Named only as untested by construction; no rotation set, walk mode, pool, start, direction or oracle assembly specified. Seat 150 also lists gap re-grids as not proposed for Batch 16. Supplying parameters here would invent the rule after seeing 146's result. |
| Other selector streams/mappings | No | Explicitly "other": no stream or mapping named, unbounded as stated. Seat 150 lists unnamed sel9 transforms as not proposed. |
| Class definitions outside the 30 filters | No | Explicitly outside the certified 30; no class definition named, unbounded as stated. |

Everything else outside the certificate is form definition, not
a gated complement: mixed-arm subsets, row counts other than 9,
codepoint totals other than 32, zero-byte bodies, `x ≥ p`,
off-curve `x`, known `x`, sel9 itself, invalid/no-repair
landings, and non-ascending reads were never candidate
checkpoints under 146, and 146 names no bounded form that would
admit them. The full subset space C(119,9) / C(128,9) remains
uncertified, exactly as 146 stated: absence is certified under
these rules only. The transcription conditional also stands
(131: transcription truth still not established), so even the
scoped absence is relative to the current transcription for
complement/B rows.

Therefore `run.py` generates **0** subsets and **0** scalars,
performs no candidate oracle multiplication, and prints the
certificate, the remainder classification, and `hits=0` by
construction. Expected CI result: exit 0, `generated=0`,
`gated_forms=0`, well under budget (needle checks and arithmetic
only).

## Next

- No further second-checkpoint subset seat is owed on 146's
  remainders. Revival requires a **new named bounded rule**
  (exact construction, parameters, and oracle assembly fixed in
  advance, with a reason it is not a re-grid of the five families
  above) or **author input** naming a second checkpoint's
  location/form — the same revival discipline as the flavour
  certificate (148) and dead-list registry (149).
- Seat 159 (dead-list registry v2) should record this scope:
  second checkpoint absent under 146's five families / 11,049
  trials / 151 candidates at the null rate, remainders
  classified ungated, revival as above.
- P1 reading unchanged: "elsewhere" for `k` remains arm-A or
  off-image (137), and a second checkpoint under any
  pre-registered rule an author plausibly used is now certified
  absent in the only scope ever specified for it.

Keyword-kwarg trap grep over `run.py`: clean (verified by grep
before delivery; parse-checked only, no local execution). No
f-strings in `run.py`.
