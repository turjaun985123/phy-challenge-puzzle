# Seat 025 — word-level substitutions for signed-text recovery

## Hypothesis

The signed bytes are not recoverable by layout/digest variation over our
transcription: 8,192 segment layouts (CI 48821213895), seat 006's 4,864
text/digest variants, seat 011's 9,178 generated source-faithful forms
and seat 012's 14,504 generated digest×layout checks all recovered
nothing — dead space >36k variants. The remaining text-side explanation
(seat 006 ranked item 4, seat 011 next-step item 1, seat 012 next-step)
is a **word-level difference**: the author signed a text whose wording
differs from the posted parody at one or two points — most plausibly a
whitepaper-original phrase left un-parodied (or parodied differently)
at one of the known swap points, a headline/author/date wording variant,
or a single-word transcription error anywhere in the abstract. This
seat holds the digest at the standard Bitcoin signed-message
construction and the layout at a small prime set, and varies the words.
Target: recovery to pubkey `02425afd…6650eb`.

## Method

`run.py`: deterministic, pure stdlib, no network, exit 0. Recovery
`Q = A − (z·r⁻¹)·G` with `A = r⁻¹·s·R` precomputed once (recid from the
signature header, as in `oracle.recover_pubkey`); fixed-base 5-bit
window table over `G` (Jacobian additions, no per-check inversion,
target x compared in Jacobian form, parity resolved only on an x
match). KATs gate the verdict: window multiplier vs `oracle.mul_jac`
(5 scalars incl. 0 and `n−1`), Jacobian hit test on the target point
and its parity flip, first 32 family checks cross-checked against the
slow oracle path. Dedup by `z`, seeded with the base text at every
layout used here (already dead), so seeded checks are skipped and
counted, never re-tested. A HIT prints family + description + recovered
(public) pubkey + the recovered text (publishable) + count only; no
scalar is ever printed.

Layouts: prime set only — online break space/`\n`/`\n\n` × trailing
`""`/`\n` (6), plus separator-own-line × online `\n\n` × trailing (2)
for single deviations; narrower subsets (4/2/1 layouts) for the larger
families, always including the evidenced prime form (blank line after
`online`, no trailing newline). Word deviations are applied to
`oracle.SIGNED_TEXT` by exact span (occurrence-aware, descending order,
overlap-safe). No local execution per laws; syntax checked by parse +
grep only (keyword-kwarg grep clean, all f-strings single-line).

Residual overlap with prior seats is bounded and documented: some
author/date forms (seat 006 `c_author_date`, seat 011 `f_date_cross`)
and the curly apostrophe (seats 006/011/012) recur at layouts those
seats also covered; here they are additionally crossed with trailing-LF,
separator-own-line and canonical-abstract deviations. Every word
substitution proper is new. Separator count, dash character, digest
construction and recid are not re-varied (dead in 006/011/012).

## Families searched (generated counts, exact by construction)

Single-deviation sites: 20 main parody points (78 alternatives,
whitepaper-original wording first: `peer-to-peer`, `electronic cash`,
`financial institution`, `double-spending`, `timestamps`,
`transactions`, `hashing them`, `hash-based`, `proof-of-work` ×2,
`itself` for `not only`, `and proof that it came from the largest pool
of CPU power`, `requires` for `itself requires`, plus near variants),
11 headline sites (39 alternatives: `Bitcoin's`/`BTC`, drop/crash/
decline, year variants, `looks worse`, bear-market forms, `here's a
challenge`, loose-end/hashing variants, …), author/date site (24 forms:
no-`The`, hyphen/dot/slash dates, month-name dates, `by`/`@`/comma/
parenthesised, casing, `The Times` forms, timestamped), apostrophe
site (3). Canonical reverts = the 13 parody points where original
wording differs. Tokens: 151 total, 117 abstract (before the separator
token); script prints both.

| Family | Dimension | Generated |
|---|---|---:|
| `a_single_site` | 144 single alternatives × 8 layouts (6 prime + 2 separator-own-line) | 1,152 |
| `b_canonical_subsets` | subsets of 13 canonical original-wording reverts, sizes 2/3/10/11/12/13 (78+286+286+78+13+1=742) × 2 layouts | 1,484 |
| `c_two_deviation` | main-site pairs C(20,2)=190 × first-3 alts each (9) + canonical abstract (13) × headline/author alternatives (63), prime layout | 1,710 + 819 = 2,529 |
| `d_token_mutations` | per token delete/duplicate/lower/upper/plural-toggle (151×5) + adjacent swap (150) + adjacent pair delete (150), × 2 layouts | 2,110 |
| `e_vocab_replace` | each abstract token (117) replaced by each of 85 whitepaper-abstract vocabulary words (trailing `.`/`,` preserved), prime layout | 9,945 |
| `f_insertions` | deleted majority-CPU-power/longest-chain sentence (6 forms) and Messages-broadcast tail (4 forms) × 4 positions (after `minimal structure.`, after separator, after chain sentence, replacing headline block) = 40 texts; both sentences (2) × 2 positions; longest-chain/CPU-power chain-phrase variants (8); full-original reconstruction (all canonical reverts + both sentences, headline kept/replaced, 2); 54 texts × 4 layouts | 216 |
| `g_punct_subsets` | comma-removal subsets (6 comma sites, 63) ×2, period→comma and period→semicolon subsets (6 period sites, 63+63) ×2, hyphen→space subsets (7 hyphen sites, 127) ×2, hyphen-delete subsets (127) ×1 | 759 |
| `h_case` | sentence-start lowercase subsets (6 abstract sentence starts, 63) ×1, whole-text lower/upper/title (3) ×2, headline case variants (3) ×2 | 75 |

Total generated: **18,270** checks before dedup/seeding; the script
prints per-family `generated`, `unique_tried`, `skipped_seen`, totals,
cross-check count and elapsed seconds. Attempt count for the record is
`total_unique_tried` from CI. One windowed recovery per unique check;
bounded well under the 45 s CI budget at seat 012's measured rate class.

## Verdict

**Pending CI** (no local execution per laws). Read the CI printout as:
all KAT lines clean (`kat_bad=0`, `cross_bad=0`) plus a
`HIT family=… desc=…` line (with `HIT-TEXT`) names the exact wording +
layout that recovers the target pubkey — that settles `z` exactly, the
missing input for extracting `d` from any image-derived `k`. KATs clean
with `hits=0` excludes every one- and two-deviation word substitution
above (unique count as printed) and, combined with the >36k dead
layout/digest variants, leaves three explanations: (1) ≥3 simultaneous
word deviations or a deviation outside these vocabularies (e.g. a
wholly different headline sentence), (2) signed material beyond the
paragraph that is not word-level (seat 011 territory, largely dead), or
(3) `z` is not a hash of text at all (author solved for the message
bytes, per seat 001/010 construction-order algebra) — in which case
effort belongs on the `k`-from-image route, where `x(k·G) mod n == r`
verifies without `z`. Any `KAT-FAILURE` invalidates the run; fix round
first. Coordinator: record per-family `unique_tried` + HIT/hits=0 here
after the CI run before any "not found" claim.

## Next step

If hits=0 with KATs clean: do not widen single-word vocabularies over
this transcription further — the marginal value is in (a) three-deviation
crosses restricted to canonical reverts × headline (C(13,2)×63 ≈ 4.9k,
prime layout) only if a future seat has spare budget, or (b) accepting
non-text `z` and closing the signed-bytes question as unrecoverable
from the post alone. If HIT: the recovered text is publishable; record
it here and in ANALYSIS.md, and hand exact `z` to the `k`-extraction
seats. Never print or commit a hitting key.
