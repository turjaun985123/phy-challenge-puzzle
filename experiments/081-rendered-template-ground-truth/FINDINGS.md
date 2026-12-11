# Seat 081 — Rendered-template transcription ground truth: findings

Status: **designed, CI-pending, expected honest gate failure.**
No local execution was performed (CI-only law; reading/grep only).
Counts below are exact by construction or proven repo facts; CI
prints the authoritative numbers. A hit prints `HIT` plus family
only — never the scalar, never a WIF.

## Hypothesis

Every exact-form death in Batches 01–08 is conditional on one
community transcription (seat 062: no independent second source
exists; seat 059: internal census suspects A=2/B=5, sel9 clean,
coherent error invisible internally; rows 9/52/244 non-RGI).
Seat 024's descriptor shape pipeline was invalid and named
template matching against rendered emoji as the fix; seat 036
used analytic font models, no rendered templates, gate
`no_signal`. If each puzzle cell is matched against rendered
reference glyphs (Twemoji/Noto-class) and the matcher first
proves itself on anchors — sel9 (11, 41, 43, 91, 137, 161, 171,
177, 217, whose low bytes reproduce H byte-for-byte) plus the
source-confirmed rows — then a per-row disagreement census is
real transcription evidence, and counted repair assemblies built
from disagreements either localise the error or kill the
single-flip repair lane at template level. If the matcher cannot
prove itself on anchors, no row-level claim means anything.

## Why templates.json ships empty (infeasibility, stated plainly)

- No rendered reference set exists in this repo at HEAD
  `12d07e7` (grep: no Twemoji/Noto asset data anywhere; seat 036
  explicitly used no rendered templates).
- CI (`.github/workflows`) is checkout plus pure-stdlib Python
  with no fetch step, and `run.py` must be deterministic pure
  stdlib: it cannot download a glyph set at run time, and doing
  so would make the verdict depend on a live external service.
- Deriving compact templates means downloading, decoding,
  greyscaling/alpha-thresholding and downsampling ~256 rendered
  PNGs and validating that derivation — execution this seat is
  forbidden (CI is the only judge; no local execution). Embedding
  bitmaps that were not actually derived would be fabrication,
  which is worse than an honest invalid gate.
- Web check (2026-12-12): Twemoji (jdecked/twemoji, graphics
  CC BY 4.0) v17.0 supports Emoji 17.0 RGI sequences, assets at
  `assets/72x72/<lowercase-hex-codepoints>.png` (example pattern
  `https://cdn.jsdelivr.net/gh/jdecked/twemoji@latest/assets/72x72/2764.png`).
  RGI-only support has a direct consequence here: rows 9/52/244
  as transcribed are non-RGI, so **no Twemoji asset exists for
  them by construction** — they are rows to be judged by nearest
  template, never anchor rows. The author's actual font is also
  unproven (seat 036 fingerprint was hypothesis-only), so even a
  populated Twemoji set must pass the anchor gates before any
  claim; font mismatch failing the gate is a legitimate outcome,
  not a bug to tune away.

So this seat ships the complete, runnable pipeline plus an empty
`templates.json` carrying the exact derivation contract
(ink = alpha >= 128; ink bbox; 16x16 bins, bin set iff
bin count / capacity > 0.12, capacity = (bbox_w/16)*(bbox_h/16)
in source pixels; bit k = by*16+bx; `bits_hex` = bitmap integer
as exactly 64 hex chars; `aspect` = bbox_w/bbox_h; `cps` = exact
codepoint list; Twemoji filename rule: strip FE0F/FE0E when the
sequence has no ZWJ, keep FE0F when it has one; CC BY 4.0
attribution recorded in the file). Populating that one data file
— by an integrator/owner derivation run outside this seat's
constraints, version pinned — turns the identical `run.py` into
the real test. Nothing else changes.

## Method (`run.py`, CI only, pure stdlib, deterministic)

Anchors asserted (proven facts only): header 39; `s` 9 bytes all
odd/distinct; sorted s-bytes = sel9, all arm A; baseline sel9
low-byte body == H and on-curve; `mul_jac(1)` = generator; arms
128/128; `r + N >= P` (no pubkey recovery is performed anywhere
in this seat, so no recid is used at all). Census/gate outcomes
never assert; construction bounds do (repair generated <= 1302).

1. **Cells:** seat 024's PNG decode, stride-2 foreground mask,
   coin centre, phyllotaxis sqrt-spiral refit (both signs, sign
   +1 as control), centroid refit and Voronoi assignment, reused
   by import (seat-036 precedent). Per filled cell (area >= 20):
   16x16 bbox-normalised ink bitmap (same 0.12 occupancy rule)
   and bbox aspect. Anchor-cell filled/area/aspect printed.
2. **Templates:** `templates.json` entries validated before use
   (codepoint count/range, `bits_hex` length exactly 64 and hex,
   aspect range; invalid and duplicate entries counted and
   excluded). Distance, fixed in advance: bitmap Hamming
   fraction + 0.25 * min(abs(log aspect ratio)), 1). Identity is
   judged at seat-024 tier T2 (skin tone, gender sign,
   facing-right, VS16 stripped; man/woman/person unified):
   rendered shape cannot settle tone/gender/VS16 detail, and
   this seat claims nothing about them.
3. **Pre-registered gates — ALL must hold, else `GATE invalid`,
   zero glyph claims, zero repair candidates, exit 0:**
   - G0 coverage: 240–1024 distinct valid templates and an own
     template for all 13 template anchors (16 source-confirmed
     rows minus non-RGI 9/52/244).
   - G1 geometry: chosen sign -1 and >= 200 filled cells.
   - G2 anchor match: top-1 tier match >= 12/13 template
     anchors and >= 8/9 sel9.
   - G3 margin: median anchor margin (best other-tier distance
     minus own distance) > 0.02.
   - G4 permutation control: 20 seeded (81) template-label
     shuffles; real anchor top-1 count strictly exceeds every
     control count.
   - G5 leave-one-out control: among templates whose tier has
     another template, nearest-other-template tier agreement
     >= 0.50 with denominator >= 20.
4. **Only if the gate passes:** per-row census over all 256 rows
   (agree / disagree / unfilled / uncovered, split by arm, sel9
   and suspects). Disagreement = best template tier differs from
   the transcribed tier and beats the own template by >= 0.03
   (rows with no own template: beats the best different-tier
   template by >= 0.03). Each disagreement row printed with
   margin and both codepoint sequences. Repair assemblies:
   single-row replacement by the best template's codepoints for
   the top <= 64 disagreements by margin, plus one simultaneous
   repair; 10 assemblies per variant (sel9 draw order, sel9
   s-byte order, full-stream first/last/at-row/end-at-row
   32-byte low-byte windows, arm-A first/last, arm-B first/last),
   each as big-endian and byte-reversed scalar, plus a 2-scalar
   baseline sel9 control. Every unique scalar: one `mul_jac`,
   checked as `k` (x mod n against `r`, z-free) and as `d`
   (target pubkey).
5. A synthetic matcher self-test (identical bitmap distance 0,
   complement distance 1, tier stripping) runs first and is
   labelled synthetic-only; it is machinery validation, not
   glyph evidence.

## Counts (by construction; CI prints authoritative numbers)

| Quantity | Value |
|---|---:|
| Theta evaluations (2 signs x 3 scales x 4 p1 x 360) | 8,640 |
| Cells / source anchors / template anchors | 256 / 16 / 13 |
| Templates shipped in `templates.json` | 0 (empty, contract only) |
| Cell-template matches if populated | <= 256 x 1024 = 262,144 |
| Permutation control | 20 reps x 13 anchors (<= 266,240 matches) |
| LOO control distance evals if populated | <= 1024 x 1023 = 1,047,552 |
| Repair generated if gate passes | <= 2 + 65 x 10 x 2 = 1,302 |
| Repair generated if gate fails (expected) | 0 |
| Expected this run | generated=0 unique=0 hits=0, exit 0 |

Runtime is bounded by the seat-024 geometry pipeline (which ran
inside the seat budget in Batch 03) plus, only if populated,
~1.6M small distance evaluations and <= 1,302 Jacobian
multiplies — inside the ~45 s seat budget; elapsed is printed.
No f-strings, no base64 in `run.py`; keyword-kwarg trap grep
clean (verified by grep before delivery).

## Verdict (expected, CI-pending)

**Expected outcome: `GATE invalid`** with reasons
coverage_templates_0, anchor_coverage_0_of_13, anchor_top1_0,
sel9_top1_0, median_margin_0, perm_control_not_beaten,
loo_control_denom_0 — while geometry (sign -1, ~240 filled
cells, per seats 016/024) is expected to pass its half and print
the anchor-cell census. That verdict means exactly this and no
more: **transcription ground truth from rendered templates was
not obtainable under this seat's constraints; the transcription
question remains open**, conditional as before. It is not
evidence for or against any row's identity, and must not be
cited as transcription confirmation or refutation. The census
printed on the invalid path is an unscored census (256 rows,
128/128 by arm, sel9 9, suspects 7, glyph_claims=0) so the
absence of claims is explicit in the log, not silent.

Interpretation rules if a populated `templates.json` ever runs:

- **Gate passes, disagreements found:** those rows (margin
  order) are the first template-backed transcription-error
  candidates in the programme; repair hits=0 would kill
  single-row template repair through the tested exact forms,
  and the corrected rows become input to re-running
  transcription-dependent seats. A `HIT` line overrides
  everything: report seat 081 plus family privately.
- **Gate passes, zero disagreements:** transcription identity
  (tier level only — not tone/gender/VS16) is corroborated
  against that rendered set for every filled, covered row;
  coherent-error space shrinks to tone/detail and unfilled/
  uncovered rows, which the census names.
- **Gate fails on anchor match/margin/control with templates
  populated:** that rendered set (font, derivation, or cell
  geometry) does not identify these glyphs — the seat-024
  outcome one level up. Do not lower thresholds post hoc; the
  next move is a different rendered set (Noto-class) or
  enlarged-crop human adjudication of the 7 suspect rows, under
  a new pre-registered seat.
- **Limits even on success:** disagreement can only name
  identities present in the supplied template universe;
  agreement does not prove skin tone, gender sign, facing or
  VS16; unfilled cells (innermost/coin-overlapped) and the
  non-RGI bunny rows carry weaker evidence than anchored rows.

## Next step

Integrator: run CI, paste the `GEOMETRY` / `CELLS` /
`anchor_cell` / `templates_*` / `GATE` / `SUMMARY` lines here.
Then the one unblocking action, owned outside this seat:
derive `templates.json` from a pinned Twemoji v17.0 (or
Noto-class) rendered set per the contract in that file, with
CC BY 4.0 attribution if Twemoji, commit it as data, and let
the unchanged `run.py` re-run in CI. Until that data exists,
spend no further seat budget re-deriving descriptors (024),
analytic fonts (036) or internal censuses (059) — none of them
can see coherent identity error, which is the open question.
