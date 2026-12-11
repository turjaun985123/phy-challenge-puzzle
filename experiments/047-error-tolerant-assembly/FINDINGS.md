# Seat 047 — Error-tolerant assembly search (meet-in-the-middle)

Status: **designed, CI-pending.** No local execution was performed
(CI-only law). Counts below are exact by construction; verdicts
become final only when CI prints them on the integrating commit.
A hit prints `HIT` + family + role + count only — never the scalar,
never the substituted options, never a WIF.

Labels: **[PROVEN]** CI-checked in this repo or arithmetic ·
**[CLAIM]** author/community statement · **[INFERENCE]** follows
from labelled premises.

## Hypothesis

Seat 040's Batch 05 ranking #7: for the leading sel9 / arm-A exact
forms, multi-error repair against the exact assembly with
confidence-weighted positions is untested and matches the author's
97% recoloring figure **[CLAIM, seat 002]**. Seat 022 excluded
exactly-one error in the sel9 rows (162 perturbations × 8
assemblies); seat 035 re-ran exact families under 22 whole-
transcription canonicalization/repair policies; seat 021/023
killed the exact sel9 transforms and arm-A assemblies conditional
on the transcription. None searched **simultaneous** errors: if
~3% of rows carry a wrong tone, the sel9 set plausibly contains
≥2 wrong rows, and every exact-form seat then misses by
construction even if the assembly shape is the author's.

This seat searches the simultaneous-error neighbourhood of the
leading assemblies directly, bounded and pre-registered below.

## Method: why meet-in-the-middle is feasible here

For a fixed-length stream assembly the scalar is linear in the
stream bytes **[PROVEN arithmetic]**. A length-preserving
substitution in one row changes the scalar by an exact additive
delta; simultaneous substitutions in disjoint rows add:

```
scalar(combo) = baseline + sum of per-row deltas
```

So the product neighbourhood splits: enumerate each half's partial
delta points (`delta·G`, point additions only), store the left
half in a dict, and for each right partial look up
`target − baseline_point − right_point`. Targets are the d-role
point `Q` (target pubkey) and the k-role points with `x ≡ r (mod
n)` (both y parities; `x = r + n` included if it lies in field
range and on-curve) — the r-match oracle, z-free, exactly seat
022/023's predicate. Cost is sum-of-halves additions, not
product-of-halves multiplications: ~35M combos searched with
<800 Jacobian muls and ~80k affine adds (caps asserted).

Guards asserted in code before any verdict: header 39; 9
significant `s` bytes, all odd; sel9 positions
11, 41, 43, 91, 137, 161, 171, 177, 217; baseline low-byte body
== H body byte-for-byte and on-curve; `mul_jac(1)` == generator,
`is_hit(1)` false, affine/Jacobian agreement on 2G+3G=5G; a
synthetic MITM self-test with known answer (baseline 10, deltas
{0,2}×{0,3}, target 15G hits once, 16G zero); per-assembly
delta-linearity control (a deterministic all-rows-deviating combo
satisfies value(combo) − value(baseline) == sum of deltas exactly,
pre-modular); every option stream asserted equal in length to its
baseline stream; per-row option counts asserted against the
pre-registered alphabet, so transcription drift fails loudly.

## Pre-registered budget and neighbourhood

Substitution alphabets (length-preserving only):

- **sel9 rows:** all simultaneous combinations of tone state 1–5
  (where a modifier is present), gender sign ♀/♂ (where present),
  and man/woman/person base (row 217). Option counts per row:
  11→5, 41→10, 43→5, 91→5, 137→10, 161→1, 171→1, 177→10, 217→15.
  Rows 161/171 carry no tone/gender component, so they do not
  vary in this alphabet.
- **Suspect rows** (002 confidence below high — 9, 30, 52, 129,
  196, 232, 244 — plus 017's RGI row 141 and 035's row 243):
  baseline plus every single-component deviation per row (tone
  swap, gender flip, gendered-base swap, named-component ±1 at
  U+1F3CB / U+270D / U+1FA70 / U+1FAEA / U+1F441). Option counts:
  9→13, 30→6, 52→13, 129→4, 141→3, 196→9, 232→3, 243→3, 244→13.
  Multi-error structure comes from combining rows; within a
  suspect row at most one component deviates.

| Assembly | Varying rows | Combos searched |
|---|---|---:|
| `sel9_low_draw_be` | sel9 | 5·10·5·5·10·1·1·10·15 = 1,875,000 |
| `sel9_low_sorder_be` | sel9 | 1,875,000 |
| `sel9_low_draw_le` | sel9 | 1,875,000 |
| `sel9_utf8_draw_be` | sel9 | 1,875,000 |
| `sel9_utf8_sorder_be` | sel9 | 1,875,000 |
| `armA_alllow_whole_be` | 9, 129, 141, 243 | 13·4·3·3 = 468 |
| `armA_utf8_whole_be` | 9, 129, 141, 243 | 468 |
| `armB_alllow_whole_be` | 30, 52, 196, 232, 244 | 6·13·9·3·13 = 27,378 |
| `armB_utf8_whole_be` | 30, 52, 196, 232, 244 | 27,378 |
| `full_alllow_whole_be` | all 9 suspects | 468 · 27,378 = 12,812,904 |
| `full_utf8_whole_be` | all 9 suspects | 12,812,904 |
| **Total** | | **35,056,500** |

Caps asserted in code: total combos ≤ 36,000,000; Jacobian muls
≤ 800 (expected 571: 53 sel9 alternatives × 5 assemblies, 116
suspect alternatives × 2 full encodings, arm subsets, baselines,
near-miss, controls); affine adds ≤ 150,000 (expected ~77k).
Runtime is dominated by the adds; well inside the 45 s seat limit
at any plausible CI speed. No unbounded grind: the neighbourhood
is exactly the table above, enumerated by halves
(left/right sizes printed per assembly; e.g. sel9 draw splits
1,250 × 1,500, full splits 4,056 × 3,159).

Overlap accounting: each sel9 neighbourhood includes the baseline
and the 53 single-row deviations, a subset of seat 022's dead
1-error space (intentional control overlap). The new territory is
the ≥2-row simultaneous deviations: 1,874,946 combos per sel9
assembly, and 12,812,845 ≥2-suspect-row combos per full-stream
encoding. Combos are counted as searched neighbourhood, not as
unique scalars (distinct combos could in principle collide mod n;
a hit count counts hitting combos).

Explicitly excluded, by design: length-changing errors (tone
removal/addition — including adding a tone to rows 161/171 —
VS16/gender-component add/remove, neighbour-position
substitution), because they break byte-position linearity; seat
022 covered them at exactly-one error and 035 covered the named
VS16 repairs. Glyph-identity multi-errors in sel9 (base ±1 across
several selected rows) are excluded: the error model here is the
author's recoloring claim, tones being the least reliable field
**[INFERENCE, seats 002/016]**. XOR/add fold assemblies (seat
023) are excluded as non-linear in the stream bytes; whole-stream
arm/full assemblies are the linear arm-A forms. Hash readings
excluded per the author's "no hashing" **[CLAIM]**.

## Near-miss scoring vs H and r

A direct enumeration of the ≤2-row-error subset of
`sel9_low_draw_be` (1 baseline + 53 single-row + 1,161 two-row =
1,215 combos, points built by delta additions) scores each combo
against H (positional body matches /32, exact-body flag, on-curve
flag) and against r / target x (shared leading bytes of the
point's x-coordinate). Pre-registered noise expectations
**[INFERENCE]**: max H matches 31/32 at one row-error and 30/32
at two (each deviation changes ≥1 body byte; baseline alone is
exact); on-curve ≈ half of each tier (seat 015's coin flip);
x-prefix ≥1 byte vs r or target ≈ n/256 per tier (≈0.2 at
n=53, ≈4.5 at n=1,161), ≥2 bytes ≈ n/65,536 (≈0.02 at n=1,161).
Counts far above these would flag structure; counts at noise
level confirm the neighbourhood carries no near-miss gradient
toward r/H — i.e. there is no "almost" signal to climb, only the
exact MITM verdict.

## Verdict

**CI-pending; expected `hits_k = 0, hits_d = 0`, exit 0.** If CI
confirms hits = 0, the leading sel9 assemblies are dead not only
exactly and at one error, but under **every simultaneous
tone/gender error pattern** in the selected rows (all 1,875,000
per assembly), and the arm/full whole-stream assemblies are dead
under every simultaneous single-component deviation of the nine
named suspect rows. That would close transcription error as the
explanation for the sel9/arm exact-form deaths within this
alphabet, leaving: length-changing or glyph-identity multi-errors
(outside the recoloring model), errors in non-suspect non-sel9
rows feeding a non-whole-stream extraction, a non-linear assembly
(fold/permutation class), or H-as-checkpoint with `k` assembled
elsewhere (seat 030/040 pipelines P1/P5/P6). A hit prints `HIT` +
family + role + count only and is reported privately; a k-hit
still needs exact `z` to extract `d`.

## Next step

If negative: stop widening error neighbourhoods around exact
forms — the remaining transcription question is row-level ground
truth (seat 042's arm-A re-identification), and the remaining
assembly question is structural (pair-relation, metadata, point-
algebra lanes), not error tolerance. Re-run this seat unchanged
only if a future transcription revision changes sel9 or suspect
rows; the asserted option counts and H anchor make any drift
fail loudly instead of silently shifting the neighbourhood.

Keyword-kwarg trap grep and f-string/base64 absence: checked
before handoff (see seat report).
