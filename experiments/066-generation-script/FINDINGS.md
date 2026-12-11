# Seat 066 — Author generation-script reconstruction

Status: **designed, CI-pending.** No local execution was performed
(CI-only law). Counts below are exact by construction; census,
correlations and verdicts become final only when CI prints them on
the integrating commit. A hit prints `HIT` + family only — never
the scalar, never a WIF.

Labels: **[PROVEN]** CI-checked in this repo or arithmetic ·
**[SOURCE]** public web record, cited · **[INFERENCE]** follows
from labelled premises.

## Question

Seat 060 Batch 07 item 6: does the 256 set and its draw order match
a plausible author generation script — a contiguous or
category-filtered slice of emoji-test order, a sorted/filtered
emoji table, or a library-default emoji list order? Nobody has
reconstructed how this emoji list itself was selected and ordered;
seat 049 used the author's prior-puzzle style, not list generation.
If a script generated the list, its fingerprints (pool, filter,
order) are where a script-generated `k` would also leave traces.

## Ordering sources supplied in-seat

| Fact | Source |
|---|---|
| emoji-test.txt "is in CLDR order, not codepoint order"; groups/subgroups illustrative | https://www.unicode.org/Public/emoji/4.0//emoji-test.txt |
| Emoji ordering chart: CLDR ordering grouping like characters together; skin-tone modifiers ordered after their bases / primary-ignorable in CLDR collation | https://www.unicode.org/emoji/charts-14.0/emoji-ordering.txt |
| Python `emoji` package data pipeline follows Unicode `emoji-test.txt` (+ variation sequences, CLDR annotations); its `EMOJI_DATA` is a flat mapping with no group/subgroup concept | https://adamj.eu/tech/2026/08/12/python-introducing-emojet/ |
| emoji-datasource `sort_order` is a "global sorting index for all emoji, based on Unicode CLDR ordering"; entries carry category/subcategory and skin variations | https://iamcal.github.io/emoji-data/ |
| Full Emoji List ordering and annotations are based on Unicode CLDR data | https://unicode.org/emoji/charts-16.0/full-emoji-list.html |

**Consequence [INFERENCE]:** the three "ordered list" hypotheses
collapse to two order families — CLDR order (emoji-test slice,
Python `emoji` default iteration, emoji-datasource `sort_order`)
and sorted-table order (codepoint tuple, name, UTF-8 bytes; what
`sorted(...)` on strings/tuples produces). A generation script
either (a) took an ordered slice/list as-is, (b) filtered a
category and kept table order, or (c) sampled/shuffled from a pool,
destroying order correlation while leaving set-composition
fingerprints. This seat tests all three shapes.

**Honest limit:** the exact emoji-test.txt table is not in this
seat (supplying it is seat 061). CLDR order is therefore tested
through a documented bucket proxy — keyword buckets over the CSV
name in approximate CLDR group order (face; hand; body; person;
gesture; role; fantasy; activity; other), then base codepoint —
plus necessary conditions that need no table. A negative here
rejects ordered-slice/table/library readings under the proxy and
the necessary conditions; it does not by itself measure exact
CLDR rank correlation. That measurement belongs to seat 061's
data, and this seat's verdict lines say `REJECTED` only in the
pre-registered senses defined below.

## Method

All statistics are computed by `run.py` in CI from
`experiments/002-emoji-transcription/transcription.csv`
(256 rows, arms 128/128 alternating asserted; sel9 low bytes
asserted byte-equal to the proven H body, so the transcription
anchor is re-checked before any verdict or candidate).

**Set-membership census (printed, not asserted):** distinct bases,
base span/min/max/density, base-multiplicity histogram,
tone-stripped distinct count, distinct names; tone histogram
0–5, multi-tone count, CSV skin-tone histogram, chi-square of
tones 1–5 against uniform (df 4); bucket histogram; counts of
tone/ZWJ/VS16/gender-sign/facing-right/single-codepoint/
person-codepoint (U+1F468/U+1F469/U+1F9D1 anywhere) rows;
BMP vs astral bases. Exact duplicates = 0 is asserted
**[PROVEN, ANALYSIS.md Batch 01 census]** — sampling without
replacement and slice readings both predict it; sampling with
replacement from any pool of a few thousand would expect several
exact collisions in 256 draws, so this already discriminates.

**Order correlation:** six orderings — `base_cp`, `tuple_lex`,
`name_alpha`, `utf8_lex`, `cldr_proxy`, `tone_then_base` (ties
broken by codepoint tuple then index, so each is a permutation of
0..255). Per ordering: Spearman rho of draw position vs rank,
arm-A and arm-B rho separately (a script dealing a sorted list
into two arms would show there), inversion count, ascents,
mean absolute adjacent rank delta, longest ascending run.
Null values printed beside them: rho sd ≈ 0.063 at n=256,
ascents mean 127.5, mean |delta| mean 85.33, inversions mean
16320 **[PROVEN arithmetic]**.

**Adjacency clustering:** adjacent-in-draw pairs sharing base,
bucket, tone, or name first word, against a deterministic
200-shuffle LCG permutation control (mean, sd, z printed). An
unsorted contiguous slice predicts strong same-bucket/same-base
adjacency; sample-then-shuffle predicts chance adjacency.

**Pre-registered verdict rules (in code, fixed before CI):**

| Hypothesis | Rule |
|---|---|
| Codepoint-contiguous slice | `REJECTED` if distinct-base span > 1024 (a 256-row contiguous codepoint slice spans at most a few hundred codepoints even with repeats) |
| CLDR-ordered slice / sorted table / library-default order | `SUPPORTED` only if max \|rho\| > 0.9 over the six orderings; `REJECTED` otherwise, with `weak_signal` flagged separately if 0.19 < max \|rho\| ≤ 0.9 (≈3 sd) |
| Pure People-and-Body category filter | `REJECTED_PROXY` if face+other bucket exceptions ≥ 5; the proxy can misclassify borderline rows, hence the threshold instead of 1 |
| Sample-then-shuffle from a large pool | `CONSISTENT` only if max \|rho\| < 0.19, \|bucket-adjacency z\| < 3, and exact duplicates = 0; otherwise `UNDECIDED`. Consistent is not proven: any shuffled construction looks like this |

**Candidate streams (from the script orderings):** within-set
rank transforms under the six orderings — adjacent rank delta
mod 256, rank xor draw index, rank plus draw index, rank minus
draw index. Plain rank windows are dead (seat 044 CLDR-proxy
rank) and Lehmer digits/factorial rank are dead (seat 038);
adjacent-delta and draw-index transforms of the rank permutation
are neither. Each unique candidate is checked once with
`mul_jac` as `k` (`x mod n == r`, z-free) and as `d` (compressed
point vs target pubkey) **[PROVEN algebra]**.

| Family | Construction | Generated |
|---|---|---:|
| `stream_window` | 6 orderings × 4 transforms × 225 windows | 5,400 |
| `stream_arm_window` | 6 × 2 transforms (delta, xor) × 2 arms × 97 | 2,328 |
| `stream_exact` | 6 × 4 × {first-32, last-32, XOR fold} | 72 |
| `sel9_rank` | 6 orderings × {ascending, s-order} rank bytes tiled | 12 |
| **Total** | asserted in code; unique ≤ generated | **7,812** |

Controls asserted: header 39; `s` bytes all odd and distinct;
sel9 positions exactly 11, 41, 43, 91, 137, 161, 171, 177, 217,
all arm A; sel9 low bytes == H body byte-for-byte, H on-curve;
arms 128/128 alternating; exact duplicates 0; `mul_jac(1)` ==
generator; Spearman identity/reverse synthetic controls;
each ordering is a true permutation; each control shuffle is a
true permutation. Expected: `hits=0`, exit 0, well under the
45 s seat limit (~7.8k Jacobian muls; seat 013 ran ~11.7k).

## What each outcome would mean

- **Ordered verdicts REJECTED + shuffle CONSISTENT** (the
  expected shape, given draw order visibly mixes roles, hands,
  faces and objects from the first rows of the CSV): the list was
  sampled and shuffled, or equivalently order was destroyed after
  selection. The generation script then contributes pool/filter
  information only — read it off the census: tone-bearing share,
  person-codepoint share, bucket spread and tone chi-square say
  whether the pool looks like all fully-qualified sequences
  (tone variants dominate such a pool, so people/hand rows
  dominate a uniform sample), a People-and-Body filter, or a
  skin-tone-supporting filter. Exact pool identification needs
  seat 061's table for pool-composition denominators; this seat
  prints the numerators and the exceptions.
- **Weak signal (0.19 < max |rho| ≤ 0.9):** partial order
  survived — e.g. two interleaved ordered lists, a sort by a
  coarser key, or arm-wise dealing. Arm rho values printed here
  are the first discriminator; a follow-up seat would need the
  exact table.
- **Any SUPPORTED ordered verdict:** the draw order is a table
  order and `k` plausibly sits in pool indices — escalate
  immediately; the candidate families here are only the
  within-set shadow of that channel.

## Residuals not covered

1. **True pool indices:** rank of each glyph in the full
   emoji-test table (thousands of entries) needs >1 byte per
   glyph; packed 12-bit pool-index streams are untested and
   become testable only with seat 061's supplied table. This is
   the single most script-faithful `k` channel if sampling is
   confirmed, and this seat does not close it.
2. Exact CLDR rank correlation (proxy used here; seat 061).
3. Pool-composition denominators (how large each candidate pool
   is, hence exact sampling probabilities) — seat 061 data.
4. Seeded-PRNG reconstruction (e.g. Python `random.sample` with
   a small seed): not attempted; seed space and pool must both
   be pinned first, and an unpinned seed search is grinding.
5. Transcription error: every statistic is conditional on the
   seat 002 transcription (~97% per author **[CLAIM]**); bucket
   exceptions near the threshold of 5 should be re-read against
   seat 059/062 adjudication before the category verdict is
   treated as final.

Keyword-kwarg trap grep over `run.py` and this file: clean
(verified by grep before delivery). No f-strings, no base64 in
`run.py`.
