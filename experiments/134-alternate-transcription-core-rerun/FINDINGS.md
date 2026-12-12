# Seat 134 (Batch 14) — Alternate-transcription core rerun

Status: **designed, CI-pending.** No local execution of `run.py`
was performed (CI-only law). Counts below are exact by
construction; generated/unique/hits per family are printed by
CI and unique is not guessed here. A hit prints `HIT` + family
+ role only — never the scalar, never a WIF.

Labels: **[PROVEN]** read verbatim / arithmetic, asserted in
code where stated · **[CLAIM]** author/community statement ·
**[INFERENCE]** follows from labelled premises.

## Hypothesis

Seat 130 ranked this seat fourth in Batch 14: bounded core
families (sel9/H, arm-A assembly forms) on the seat-114
author-repo CSV rows exactly as published, FE0F row 171
included. Seat 114 obtained SecretAdmirere's revised table
(same author as the seat-002 source — not an independent
transcription) and diffed it against our CSV **[PROVEN, via
114]**: 246/256 rows identical; 10 diffs — tone at 9/187/251/
255, FE0F convention at 30/78/171/243 (171 the only sel9
diff), pair truncation at the non-RGI rows 9/52/244, name-only
rows 30/129. Seats 114/123 then ran *variant* tables with
changed-row (114) or novelty (123) filters, so their negatives
lean on baseline forms already dead. If a core form was dead
only because the published alternate whole differs from our
table, generating the bounded core families whole on that one
table — no variants, no filter — should produce a hit as `k`,
`d` or `c`. A negative is a standalone certificate for the
as-published table in exactly these forms.

## Method

One table only: seat-002 rows with all 10 seat-114 diffs
applied, row 171 exactly as published (bare `2639`, no FE0F).
The author CSV is not in this repo (seat 114 recorded an
execution-risk restriction on copying it; commit
`21f3014a79e79b84914227913c7b0da065aff97c` and sha256 are
cited in `run.py`), so the 10 diff rows are embedded exactly
as seat 114 transcribed them. Every embedded "ours" side is
asserted byte-exact against the seat-002 CSV (glyph included),
and the built author table is asserted to differ from base at
exactly those 10 positions — 246 identical rows by
construction. Their side remains seat 114's cited
transcription, not machine-checked in-repo.

Anchors: header 39; `s` bytes `5b890b292ba1abd9b1` all
odd/distinct; sel9 `[11,41,43,91,137,161,171,177,217]` all
arm A; baseline sel9 low bytes == H body, H on-curve; arms
128/128; `mul_jac(1)` = generator; R/Q points for the c role.
Stream controls on known diff rows are asserted (row 187 tone
5→4, row 251 tone 2→0, row 9 codepoint count 9→7).

**H verdict [PROVEN by construction, asserted]:** the author
sel9 body is **31 bytes and is not H** — row 171 as published
drops the FE0F low byte. Re-inserting FE0F at row 171 alone
restores the proven 32-byte H body byte-for-byte. So on the
author's own published table, H rests entirely on the
seat-002 FE0F standardisation at row 171 **[INFERENCE, as
114/123]**: consistent with a generator emitting the RGI
sequence `2639 FE0F` while the identification table records
the bare codepoint, and with every substantive tone revision
leaving the checkpoint untouched. CI prints the common-prefix
length of the 31-byte body with H.

Families, generated whole on the author table (no novelty
filter, no changed-row restriction):

| Family | Construction | Generated |
|---|---|---:|
| `sel9_assembly` | 4 row orders (ascending, s-byte, both reversed) × body/reversed × zero-pad right/left | 16 |
| `arma_block32` | 5 per-row arm-A streams (first/last/second low byte, first tone, cp count) × 32-byte blocks fwd/rev × 2 endian | 80 |
| `arma_allcp_chunk32` | arm-A all-codepoint low-byte stream, 32-byte chunks fwd/rev × 2 endian | 4·⌊L/32⌋ |
| `arma_window32` | every contiguous 32-byte window, arm-A first-cp (97) and allcp (L−31) streams, × 2 endian | 194 + 2·(L−31) |
| `arma_fold32` | 6 arm-A streams wrap-folded xor/add, fwd/rev, × 2 endian | 48 |
| `arma_stride32` | first/allcp streams, strides 2/3/5, all starts, 32 wrapping picks, × 2 endian | 40 |
| `arma_sel9_anchored` | first/last streams, 9 sel9 anchors, start/centred/end placement, × 2 endian | 108 |

Total generated = **486 + 4·⌊L/32⌋ + 2·(L−31)**, where L is
the arm-A allcp length (asserted equal to the baseline arm-A
allcp length minus 5: arm-A diffs drop 2+1+1+1 codepoints at
rows 9/171/243/251; L itself is printed by CI, not guessed
here). Each family count and the total are asserted in code.
Every unique candidate is checked as `k` (`x(kG) mod n == r`),
`d` (compressed `kG` == target) and `c` (`c*R == Q`), exactly
2 multiplications per unique, asserted. Expected: `hits=0`,
exit 0, well under the 60 s bound at this generated count.

Two invariance facts bound what this seat can move, both
asserted: every diff keeps its first codepoint, so the arm-A
first-cp stream is byte-identical to baseline (its windows,
blocks, strides and anchored forms are baseline forms,
re-generated here only because the certificate is whole-table);
the allcp, last, second, tone and cp-count streams do move.

## Verdict

CI-pending. If `hits=0`: the bounded core families are dead
on the author's as-published table taken whole, including
the FE0F-less row 171 — the negative no longer leans on
114/123 variant or novelty logic. That does **not** break the
single-author conditional: a coherent error by SecretAdmirere
in both tables remains invisible, the author side of the 10
diffs is still seat 114's transcription until the integrator
re-fetches the cited commit, and forms outside the table
above (full seat-023 grid, seat-123 class/strided streams,
arm B, full-table windows) are untouched by this seat. Most
forms here overlap 114/123 coverage logically; the claim is
the standalone whole-table certificate seat 130 named, not
new form space. If a hit occurs, verify the implicated rows
against the pixels before anything else, and never commit
the scalar.

Traps: no f-strings in `run.py`; no keyword arguments at all
in `run.py` (positional `open`, no `sort` key); every asserted
count is construction arithmetic or a diff-table fact
re-asserted against the CSV; keyword-trap grep over both
files clean, verified by grep before delivery.

## Next step

Integrator: run CI, paste the `anchor_ok`/`family=`/summary
lines here. If hits=0 as expected, update ANALYSIS.md:
alternate-transcription core rerun closed whole-table;
author sel9 body 31 bytes, H restored by FE0F at row 171
alone; single-author conditional stands — image-side
adjudication (seat 131) remains the breaker, and no further
diff-table seats are warranted without new transcription
evidence.
