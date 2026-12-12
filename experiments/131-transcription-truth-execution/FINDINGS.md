# Seat 131 — Transcription truth execution (Batch 14, seat 1)

Status: **designed, CI-pending, expected honest gate failure.**
No local execution was performed (CI-only law; reading/grep and
AST parse only). No templates were faked, no verdicts invented,
no shared file edited. Counts are exact by construction, proven
repo facts, or printed by CI and not guessed here. A hit would
print `HIT` + family + role only — never a scalar, never a WIF;
this seat generates no candidates, so hits=0 by construction.

Labels: **[PROVEN]** CI-checked in this repo or arithmetic ·
**[CLAIM]** author/community statement · **[INFERENCE]** follows
from labelled premises.

## Hypothesis

Seat 130 ranked this first because the single-transcription
conditional underlies every exact-form death: seat 114's second
table is same-author (246/256 identical), not independent, so
coherent identity/tone error by SecretAdmirere remains invisible
to every seat so far **[PROVEN, 114/130]**. Two image-side
routes can break it: rendered-template matching (081 gate, 106
contract) and owner adjudication of suspect rows (113 sheet).
If either route executes to a verdict, transcription truth is
established or a named repair axis exists. If neither can
execute under this seat's constraints, the honest deliverable
is a machine-checked certificate of exactly that, plus every
transcription-truth check that CI stdlib *can* execute — so the
conditional is priced precisely instead of re-asserted.

## Why template data does not ship from this seat

Best effort, stated plainly — derivation is genuinely
unobtainable here, for the reasons seats 081/106 established
and which still hold at HEAD `28cc746`:

- Deriving 240–1024 templates means downloading, decoding,
  alpha-thresholding and downsampling that many rendered PNGs
  from a pinned licensed set (Twemoji `v17.0.3`, graphics
  CC BY 4.0; or Noto Emoji `2.057`, OFL/Apache split — seat 106
  pins) and validating the derivation. That is execution this
  seat is forbidden (no local execution; CI is the only judge).
- CI is checkout plus pure-stdlib Python with no fetch step;
  `run.py` cannot download a glyph set at run time, and a live
  external dependency would make the verdict non-reproducible.
- No rendered reference set exists in the repo to derive from,
  and bitmaps authored from memory or by hand would be
  fabrication — worse than an honest invalid gate. The author's
  actual font is also unproven, so even a populated set must
  still pass seat 081's anchor gates G1–G5 unchanged.
- Human verdicts likewise cannot be manufactured: the seat-113
  sheet's verdict log is the owner's to fill.

## Method (`run.py`, CI only, pure stdlib, deterministic)

Only proven anchors assert (header 39; `s` bytes
`5b890b292ba1abd9b1` all odd/distinct; sorted s-bytes = sel9
11, 41, 43, 91, 137, 161, 171, 177, 217, all arm A; sel9
low-byte body == H `031dffd7…0d080f`, on-curve roundtrip, no
zero byte, distinct from target; arms 128/128; oracle controls
`mul_jac(1)` = generator, target decompress/compress roundtrip,
`is_hit(0/1)` false; source anchors agree 16/16; template
anchors 13; suspects 7; seat-114 "ours" diff side byte-exact
against the CSV). Everything else is a pre-registered counted
gate: failure prints as a finding, exit stays 0. Synthetic
controls assert the glyph parser, diff classifier and tier key
on known inputs before any real row is judged (machinery only,
glyph_claims=0).

22 gates in five groups:

- **T — template-data gate (executed certificate).** Schema
  validation (cps 1–16 in range, `bits_hex` exactly 64 hex,
  aspect in (0.05, 20)) and distinct-coverage accounting over
  seat 081's `templates.json` plus an optional `templates.json`
  dropped beside this seat's `run.py` by a future integrator:
  T0 coverage inside the G0 window 240–1024, T1 own-template
  coverage of the 13 template anchors, T2 schema clean
  (invalid/duplicate = 0), T3 derivation-contract/licence
  tokens present. Row-only distractor shortfall printed.
  Even if coverage were satisfied, glyph_claims stays 0 here —
  matcher gates G1–G5 belong to seat 081, unchanged.
- **C — internal consistency, every cross-encoding in the CSV.**
  C1 structure (arm parity odd=A/even=B, non-empty fields,
  codepoint range); C2 glyph base tokens vs codepoints with
  tone/FE0F/ZWJ/gender stripped; C3 glyph tone digits vs tone
  codepoints in order; C4 glyph gender/pair markers vs gender
  signs and pair form; C5 `skin_tone` column vs tone sequence
  (tone-bearing exact, toneless in {none, default}); C6
  sequence grammar (ZWJ edge/double, FE0F/tone/gender/facing
  placement); C7 suspects == non-high-confidence set; C8 notes
  alignment (`fe0f-standard` rows carry FE0F, `default-tone-0`
  rows carry digit 0 and no tone, pair-reconstructed rows ==
  non-RGI 9/52/244); C9 no exact/glyph duplicates. Duplicate
  census (tier, tone-stripped), confidence/notes census and
  per-arm census printed, unasserted.
- **D — seat-114 diff execution.** The 10 diff rows are
  re-classified mechanically (FE0F count, tone sequence,
  pair-tail truncation, base identity) and checked against
  their declared kinds (D1); tier identity ours-vs-theirs and
  no base change (D2); sel9 diff exactly [171] (D3); combined
  all-diffs sel9 body 31 bytes, H broken by the row-171 FE0F
  convention alone (D4). Singleton H keep/break printed per
  diff. Same-author, not independent — printed as such.
- **S — suspect rows + adjudication status.** Per-suspect
  cross-tab (arm, confidence, notes, non-RGI, in-114-diff,
  in-sel9); S1 suspects disjoint from sel9; S2 non-RGI subset
  of suspects; S3 sel9 all high confidence; S4 seat-113 sheet
  covers exactly suspects + sel9 controls with a 16-row verdict
  log; S5 human verdicts complete (filled counted by parsing
  the log — expected 0/16, gate FAIL, pending owner).
- **H — anchors** as above, folded into the asserted block.

No oracle candidates: seats 114/123 already re-ran every core
form a verified diff can change (hits=0), and a repair family
without a passed template or human gate would be a re-grind of
dead forms. `generated=0 unique=0 hits=0 glyph_claims=0`.

## Counts (by construction; CI prints authoritative numbers)

| Quantity | Value |
|---|---:|
| Rows / arms / sel9 / suspects / non-RGI | 256 / 128+128 / 9 / 7 / 3 |
| Source anchors / template anchors | 16 / 13 |
| Gates | 22 (T4 + C9 + D4 + S5) |
| Expected gate outcome | 19 PASS; FAIL = T0, T1, S5 |
| Templates present at HEAD `28cc746` | 0 (081 file empty, contract only) |
| G0 coverage window | 240–1024 distinct valid templates |
| Seat-114 diff rows re-classified | 10 (246/256 identical) |
| Adjudication verdicts | 0/16 filled expected (owner pending) |
| Oracle candidates generated / unique / hits | 0 / 0 / 0 |
| Glyph claims | 0 |
| Expected verdict | `GATE invalid`, `transcription_truth=NOT_ESTABLISHED`, exit 0 |

Runtime is bounded by 256 rows, ≤1024 template entries and one
sheet parse — negligible against the seat budget; elapsed is
printed. No f-strings in `run.py`; keyword-kwarg trap grep clean
(verified by grep before delivery).

## Verdict (expected, CI-pending)

**Expected: `GATE invalid`** (coverage_templates_0_outside_
240_1024, anchor_coverage_0_of_13), human gate pending 0/16,
internal-consistency and diff gates passing, and
**`transcription_truth=NOT_ESTABLISHED`**. That means exactly
this: every check executable without pixels or owner eyes has
now been executed in one place — the CSV is internally
coherent across all its cross-encodings, the same-author diff
is mechanically what seat 114 declared (tone/FE0F/pair only, no
tier or base change, H resting on the row-171 FE0F
standardisation), suspects are exactly the non-high-confidence
rows and disjoint from sel9 — **and none of that can see
coherent error**. The single-author conditional stands at full
strength for identity/tone truth. This seat must not be cited
as transcription confirmation.

Interpretation rules fixed in advance: any C/D/S gate failure
in CI is a named transcription defect (row list printed) and
pre-empts downstream seats until ruled on; T0/T1 passing in a
future run means coverage only — seat 081's G1–G5 then decide,
thresholds unlowered; S5 passing means owner verdicts exist
and their content (CONFIRM/DIFFER per seat 113's reading rules)
decides, not this seat.

## Next step

The two unblocking actions, both owned outside this seat,
unchanged from 106/113 and now certified as the *only* routes:

1. **Templates:** an integrator with execution rights derives
   `templates.json` from one pinned source (Twemoji tag
   `v17.0.3` `assets/72x72/`, CC BY 4.0 attribution recorded;
   or Noto Emoji `2.057` `png/128/`, licence per asset class)
   per the seat-081 contract (ink alpha ≥ 128, ink bbox, 16×16
   bins at > 0.12 occupancy, 64-hex bits, aspect, exact cps,
   per-entry source file + sha256, distractor selection rule
   pre-registered, non-RGI 9/52/244 logged missing, never
   substituted), commits it as data, and lets seat 081 run
   unchanged. This seat's T gates will then certify coverage
   in the same CI run.
2. **Owner eyes:** fill the seat-113 verdict log (controls
   first, blind, then suspects), verbatim. S5 flips when
   16/16 are filled; any DIFFER names the repair axis before
   any CSV edit.

Until one route lands, spend no further seat budget on internal
censuses, descriptors or diff re-runs — this seat closes that
space; the open question is pixels or eyes, and both are now
one named action away.
