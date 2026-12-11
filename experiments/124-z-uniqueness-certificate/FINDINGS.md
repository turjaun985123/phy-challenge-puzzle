# Seat 124 (Batch 13) — `z` uniqueness / residual-axes certificate

Status: **designed, CI-pending.** No local execution was performed
(CI-only law; write + grep + parse only). Generated counts are
exact by construction (family `a` as a formula in the boundary
count `B`, printed by CI); unique counts are printed, not
asserted. The verdict becomes final only when CI prints it on
the integrating commit. A new hit prints `HIT` +
family/description/recid and the recovered text (publishable) —
never a scalar, never a WIF.

Labels: **[PROVEN]** established in CI by seat 116 or arithmetic ·
**[INFERENCE]** follows from labelled premises.

## Hypothesis

Seat 116 recovered the exact signed text in CI **[PROVEN]**:
family `a_core_layouts`, variant `joins=1222`, `trail=0`,
`recid=0`, recovering the target pubkey. The joins digits index
seat 116's joiner list (space / LF / blank line / CRLF blank
line) at its four sites — after `online`, after
`minimal structure.`, after the 17-character separator line,
after `since 2022` — so the exact text is: **single LF after
`online`, blank lines at the other three sites, no trailing
newline**, headline/date line and final sentence included.
Exact `z` is therefore known; any found `k` yields `d` by
direct algebra.

Hypothesis under test: that text is the **unique** recovering
text inside the residual axes around it that seat 116 families
a–g did not cover. Those families were built around the
all-blank-line wap2 core (joins `2222`) or varied single sites
only, so axes re-based on the exact joins (`1222`) — arbitrary
word-boundary breaks, leading whitespace, CRLF/CR conversions,
code wrappers around the exact text, per-line whitespace,
join/separator residues, signature-block tails, sentence and
headline/tail joins, simultaneous join artifacts — are mostly
untested byte shapes. Expected outcome: exactly the one known
hit (counted separately), no distinct text with the same `z`,
no new recovering variant.

## Method

`run.py` (deterministic, pure stdlib, no network):

1. Re-derive the exact text in-seat from `oracle.SIGNED_TEXT`
   at seat 116's four evidenced markers, with asserts that the
   markers are unique, the whitespace-normalized text equals
   the transcription word for word, it carries exactly three
   blank-line joins and seven LFs, no CR, no double space, and
   no trailing whitespace — so the only content is the
   transcription's words plus the `1222` joins.
2. Assert `oracle.recover_pubkey(EXACT)` equals the target
   pubkey, and cross-check the fast recovery path against it
   in the KATs. Seed the exact `z` as the one known hit,
   counted separately and never re-tested.
3. Exhaust families a–k below. Dedup by `z`. A generated
   variant whose `z` equals the known `z` is counted in the
   equivalence class, split into byte-identical constructions
   vs distinct text with the same `z` (the latter printed in
   full — it would also recover the target). Any other unique
   variant recovering the target at recid 0 or 1 is a new hit,
   printed with its text.
4. Recovery `Q = A_recid − (z·r⁻¹)·G` for recids 0 and 1
   (header 39 gives recid 0; `r + N >= P` asserted, so recids
   2/3 have no curve point), fixed-base 5-bit window
   multiplier, Jacobian x-compare, parity on x-match only, as
   proven in seats 012/041/067/116. KATs gate the verdict:
   byte-`z` vs `oracle.message_z` (transcription and exact
   text), window multiplier vs `oracle.mul_jac` (5 scalars
   incl. 0 and `n−1`), Jacobian hit test on the target and its
   parity flip, header/recid, `s` significant bytes vs the
   record, fast-path and oracle recovery of the exact text vs
   the target, first 32 unique checks cross-checked against
   the slow oracle path. Any `KAT-FAILURE` / `kat_bad>0` /
   `cross_bad>0` invalidates the run.
5. Per-family generated counts are asserted in code (family
   `a` as `B × 8 × 2`, where `B` is the number of remaining
   single-space word boundaries in the exact text, computed
   and printed by CI as `boundaries=`); `recovery_checks` is
   asserted to equal twice the unique count. Unique counts,
   equivalence counts and hit counts are printed only.

## Families (generated counts, exact by construction)

| Family | Construction | Generated |
|---|---|---:|
| `a_word_boundary_breaks` | single break substituted at every remaining word boundary of the exact text (seat 116's named residual, crossed with the exact joins): `B` boundaries × 8 forms (LF / blank line / space+LF / LF+space / CRLF / CRLF blank line / tab / double space) × trailing (none / LF) | `16B` |
| `b_leading_trailing` | leading whitespace 9 forms × trailing whitespace 11 forms around the exact text (116 varied trailing only, 4 forms, no leading) | 99 |
| `c_join_crlf_cr` | each exact join site independently kept / CRLF / CR-only, 3^4 × trailing (none / LF / CRLF / CR) | 324 |
| `d_code_wrappers_exact` | code-wrapper residues around the exact text: 16 prefixes (BBCode / `Code:` / wap `Code: --` / fences / HTML / quote) × 14 suffixes × trailing 2 (116 b wrapped the all-blank core) | 448 |
| `e_line_whitespace` | 16 per-line transforms (indent 1/2/4/tab, trailing space/tab, blank-line space/tab/4-space, space/tab before each LF, first/last-line indent) × trailing 2 | 32 |
| `f_join_residues` | one join site at a time replaced by 10 residue forms outside the 116 a/e grids (triple/quadruple LF, tab joins, mixed CRLF+LF, padded blank lines) × 4 sites × trailing 3 | 120 |
| `g_separator_residues` | separator line varied 10 forms (lengths 1/3/16/18/34, space/tab padding, `-`/`_` rules), exact joins elsewhere, × trailing 2 | 20 |
| `h_exact_plus_sig` | exact text + join 4 × signature form 3 × signature wrapping 4 × tail (none / LF / edit note) 3 (116 c appended these to the all-blank core) | 144 |
| `i_sentence_joins_exact` | 5 sentence joins inside the paragraph (space / LF / blank line), exact joins elsewhere, 3^5 × trailing 2 (116 f sat on the all-blank core) | 486 |
| `j_head_tail_exact` | headline/tail internal joins (date \| Bitcoin, sight, \| so here's) 4^2 × trailing 4, exact joins elsewhere (116 g sat on the all-blank core) | 64 |
| `k_join_artifact_grid` | simultaneous stray-space/CRLF artifact forms at all 4 join sites around the exact joins, 5^4 × trailing 2 (116 e sat on the all-blank core) | 1,250 |

Total generated **`16B + 2,987`** (asserted in code as the sum
of the per-family formulas); unique tried ≤ that after
dedup/seeding, printed per family by CI with
`variants_generated`, `variants_unique`, `skipped_seen`,
`recovery_checks` (= 2 × unique, both valid recids),
`cross_bad`, `x_only`, `known_hit`, `equiv_generated`,
`equiv_identical`, `equiv_distinct`, `new_hits`,
`total_distinct_recovering`, `uniqueness_within_scope`,
elapsed. Expected on the certificate holding: `kat_bad=0`,
`cross_bad=0`, `known_hit=1`, `equiv_distinct=0`,
`new_hits=0`, `total_distinct_recovering=1`,
`uniqueness_within_scope=yes`, exit 0. The identity cells of
families b/c/i/j/k regenerate the exact text itself and land
in `equiv_identical` by construction; that count is printed,
not asserted.

Residual overlap, bounded and deliberate: sentence and
headline/tail boundaries inside family `a` re-enter 116 f/g
territory only at the extra break forms and on the exact
joins; families d/h/i/j/k re-run 116 b/c/f/g/e shapes re-based
from the all-blank core onto the exact text, which is the
point of the certificate — those byte shapes were never
generated. Dedup is within this seat plus the seeded known
`z`; overlap with seat 116's own grid is not re-seeded, since
re-testing a bounded overlap is cheaper than importing its
variant list, and the certificate scope statement below
covers exactly what this seat generated.

## Certificate scope

**[INFERENCE]** If CI prints the expected line, uniqueness is
certified **only inside the enumerated axes a–k around the
exact text**: no variant in those axes, other than
byte-identical regenerations of the exact text, has the known
`z` or recovers the target pubkey. This does not exclude
recovering texts outside the axes (other word-level edits,
multi-boundary breaks beyond families i/j/k, chrome outside
the modelled wrappers), and it says nothing about `k` — it
closes the `z` side so later seats can treat `z` as a fixed
known constant and spend everything on `k` extraction. A
distinct same-`z` text or a new hit would instead name a
second recovering text (printed in full, publishable) and
break uniqueness inside the scope; either would be recorded
here and in ANALYSIS.md, never with any scalar or key.

Keyword-kwarg trap grep over `run.py`: clean (verified by grep
before delivery). No f-strings in `run.py`.

## Verdict (CI-pending)

Read the CI printout as: KATs clean plus
`total_distinct_recovering=1` / `uniqueness_within_scope=yes`
certifies the exact text as the unique recovering text within
axes a–k (unique count as printed), with the known hit counted
separately from the residual sweep. KATs clean with
`equiv_distinct>0` or `new_hits>0` prints the second
recovering text — uniqueness fails inside the scope and the
equivalence class must be re-stated. Coordinator: record
`boundaries=`, per-family `unique_tried`, the equivalence
counts and the certificate line here after the CI run before
any uniqueness claim is quoted.

## Next step

If the certificate holds: `z` work is closed — do not widen
whitespace/wrapper grids further; all remaining effort goes to
`k` extraction against the now-fixed exact `z` (any found `k`
yields `d` by direct algebra). If it fails, record the second
text, check whether it differs from the exact text by a
construction artifact (e.g. a wrapper reading of the OP), and
re-issue the certificate with the enlarged equivalence class
before drawing `k`-side conclusions.
