# Seat 142 — Independent transcription, second renderer stack (Batch 15, seat 2)

Status: **designed, CI-pending, expected honest gate failure.**
No local execution was performed (CI-only law; reading/grep and
AST parse only). No templates, glyph labels or margins were
faked, no shared file edited. Counts are exact by construction,
proven repo facts, or printed by CI and not guessed here. This
seat generates no candidates in any verdict band, so
generated=0, unique=0, hits=0 by construction; a hit in any
future variant would print `HIT` + family + role only — never
a scalar, never a WIF.

Labels: **[PROVEN]** CI-checked in this repo or arithmetic ·
**[CLAIM]** author/community statement · **[INFERENCE]** follows
from labelled premises.

## Hypothesis

Seat 140 ranked this second because the single-transcription
conditional underlies every exact-form death: seat 002 is one
community transcription, seat 114's second table is same-author
(246/256 identical) and therefore not independent, seat 131
certified transcription truth NOT established (actual CI: 17
gates pass, 5 fail, template/human gates invalid), and seats
081/106 left the rendered-template route as an exact but
unpopulated contract (0 templates). A fresh cell-by-cell
transcription produced by a *different renderer/font stack*
than the human identification behind 002/114 — machine template
matching against a pinned rendered set, blind to both tables —
is the input that can corroborate the transcription, name a
repair axis, or expose a systematic disagreement. If that
artifact cannot be produced under this seat's constraints, the
honest deliverable is the executable contract that makes it
decidable the moment it lands, plus every in-repo check that
can run today.

## Why no independent transcription ships from this seat

- Producing one means fetching a pinned glyph set (240–1024
  rendered templates incl. distractors), deriving templates,
  extracting 256 cells and matching — execution this seat is
  forbidden (no local execution; CI is the only judge).
- CI is checkout plus pure-stdlib Python with no fetch step;
  `run.py` cannot download fonts/glyphs at run time, and a live
  external dependency would make the verdict non-reproducible.
- No rendered reference set exists in the repo (seat 081
  `templates.json` carries 0 templates; `run.py` re-counts it),
  and labels/bitmaps authored from memory would be fabrication
  — worse than an honest invalid gate. The author's actual
  font is also unproven, so even a populated set must earn its
  verdict through the anchor checks below, thresholds unlowered.

## Renderer-stack specification (pinned source, licence)

Seat 106 pins, reused unchanged. Exactly one stack per
artifact; "second stack" = machine matching against a pinned
rendered set, independent of 002/114 human identification, and
different from any stack behind a prior template claim (none
has passed yet — seat 081 gate invalid).

| Stack id | Source | Pin | Assets | Licence |
|---|---|---|---|---|
| `twemoji-v17.0.3` | `jdecked/twemoji` | tag `v17.0.3` | `assets/72x72/` | graphics CC BY 4.0 (attribution required); code MIT |
| `noto-emoji-2.057` | `googlefonts/noto-emoji` | release `2.057` | `png/128/` | fonts SIL OFL 1.1; tools and most image resources Apache-2.0, recorded per asset class |

Never `latest`: a floating source makes the verdict
non-reproducible. Twemoji is RGI-only, so rows 9/52/244 have
no asset by construction; missing rows are logged, never
substituted, in either stack.

## Method (`run.py`, CI only, pure stdlib, deterministic)

Only proven anchors assert (header 39; `s` bytes
`5b890b292ba1abd9b1` all odd/distinct; sorted s-bytes = sel9
11, 41, 43, 91, 137, 161, 171, 177, 217, all arm A; sel9
low-byte body == H `031dffd7…0d080f` raw and FE0F-normalised,
on-curve roundtrip, no zero byte, distinct from target; arms
128/128; oracle controls; source anchors agree 16/16 —
extraction fidelity, not image truth; `puzzle.png` PNG
signature + IHDR dimensions + sha256 equal to
`data/puzzle.json`, emoji count claim 256). Everything else is
a pre-registered counted gate: failure prints as a finding,
exit stays 0. Synthetic controls assert the diff classifier
(8 known pairs, including the seat-114 row-9 tone+pair shape
whose kind classification failed in seat 131's actual CI run —
here pair tail is trimmed before tier identity, so tone+pair
can never masquerade as a tier change), the FE0F normaliser,
all verdict-band boundaries, and the schema validator (valid
synthetic artifact passes I1–I6; 7 single mutations each fail
their own gate). Machinery only, glyph_claims=0.

11 gates in three groups:

- **I — independent-artifact contract.** The artifact is
  `independent_transcription.json` beside `run.py`, format
  `seat142-independent-transcription-v1`. I0 present; I1 stack
  id/pin/licence exactly match the specification table and
  differ from `prior_stack_id`; I2 blind attestation all true
  (`blind_to_002`, `blind_to_114`,
  `matcher_frozen_before_diff`, `cell_geometry_reuse_only`);
  I3 image sha256 matches `data/puzzle.json`; I4 exactly 256
  rows, positions 1–256, arm parity odd=A/even=B, codepoint
  lists 1–16 in range; I5 a numeric matcher margin on every
  row (a bare label table — e.g. a copy of 002 — cannot pass);
  I6 cell-geometry provenance (spiral sign −1, ≥200 filled
  cells, seat 081 G1 vocabulary) plus named matcher distance
  and margin definition.
- **D — pre-registered diff threshold (D0, only if I0–I6
  pass).** Mechanical classification per row (identical /
  fe0f / tone / pair_tail / gender_facing / tier_identity /
  sequence; tier = seat 081 T2). A diff is *claimed* only at
  matcher margin ≥ 0.03 (seat 081 disagree margin); below that
  the row is uncertain, not a diff. Thresholds fixed now,
  before any diff exists: tone budget 8 (author 97%
  recolouring **[CLAIM]** prices ~3% of 256 = 7.68 rows);
  total claimed diffs ≤ 16 (6.25%) else systematic; uncertain
  ≤ 32 (12.5%) else inconclusive. Verdict bands, in
  precedence order: `ANCHOR_CONFLICT` (sel9/H anchor fails) >
  `INCONCLUSIVE_UNCERTAIN` > `SYSTEMATIC_DISAGREEMENT` >
  `CORROBORATED_WITHIN_BUDGET` (tier diffs 0 and tone diffs
  ≤ 8) > `REPAIR_AXIS_NAMED`. Sel9/H anchor check runs on
  diffs only: claimed/uncertain sel9 rows named, raw and
  FE0F-normalised sel9 bodies printed (normalisation inserts
  FE0F after seat 002's standalone standard bases — convention,
  never identity; row 171 is the known case from seat 114),
  each claimed sel9 diff also priced singleton against the
  baseline table. Anchor pass requires the normalised body to
  be exactly the 32-byte H body.
- **S — suspect-row census.** The 7 suspects (9, 30, 52, 129,
  196, 232, 244) cross-tabulated (arm, confidence, non-RGI,
  in-114-diff, in-sel9, notes); S1 suspects disjoint from
  sel9; S2 non-RGI 9/52/244 ⊆ suspects; S3 sel9 all high
  confidence; confidence census printed. Template census
  (seat 081 count/status) printed, unasserted.

No oracle candidates in any band: seats 114/123/134 already
re-ran the core forms a verified diff can change (hits=0), and
repair assemblies from new diffs belong to a future
pre-registered seat — or seat 081 unchanged if its G0–G5
gates ever pass — not to an ad-hoc grind inside the gate seat.

## Counts (by construction; CI prints authoritative numbers)

| Quantity | Value |
|---|---:|
| Rows / arms / sel9 / suspects / non-RGI | 256 / 128+128 / 9 / 7 / 3 |
| Pinned renderer stacks | 2 (Twemoji v17.0.3, Noto Emoji 2.057) |
| Gates | 11 (I7 + D1 + S3) |
| Expected gate outcome | 3 PASS (S1–S3); FAIL = I0–I6, D0 |
| Independent artifact at HEAD `d669688` | absent |
| Seat 081 templates | 0 (re-counted by CI) |
| Thresholds | margin ≥ 0.03; tone ≤ 8; total ≤ 16; uncertain ≤ 32 |
| Oracle candidates generated / unique / hits | 0 / 0 / 0 |
| Glyph claims | 0 |
| Expected verdict | `GATE invalid`, `transcription_truth=NOT_ESTABLISHED`, exit 0 |

Runtime is bounded by 256 rows, one image sha256 and one
template-file parse — negligible against the 45 s seat budget;
elapsed is printed. No f-strings in `run.py`; keyword-kwarg
trap grep clean (verified by grep before delivery).

## Verdict (expected, CI-pending)

**Expected: `GATE invalid`** (independent_artifact_absent,
seat081_templates_0_no_rendered_set_in_repo,
ci_stdlib_no_fetch_cannot_obtain_glyph_set,
seat_may_not_execute_derivation_locally), suspect census
passing, and **`transcription_truth=NOT_ESTABLISHED`**. That
means exactly this: the contract for an independent
second-stack transcription is now executable and
boundary-tested, the in-repo anchors and suspect census are
re-verified in the same run — **and no independent
transcription exists**. The single-author conditional stands
at full strength. This seat must not be cited as transcription
confirmation, and its synthetic controls are machinery
validation, not glyph evidence.

Interpretation rules fixed in advance for a future artifact:
any I-gate failure is a contract defect, not a transcription
result — fix the artifact, never the gate;
`CORROBORATED_WITHIN_BUDGET` corroborates tier identity and
bounds tone error at the author's own claimed rate, nothing
wider (gender/facing/FE0F detail beyond the classifier flags
is not proven); `REPAIR_AXIS_NAMED` names the exact rows a
pre-registered repair seat may test, in margin order;
`ANCHOR_CONFLICT` means the independent table and the proven
H checkpoint cannot both be right — the sel9 rows named are
adjudicated first (seat 113 route), no repair grind;
`SYSTEMATIC_DISAGREEMENT` / `INCONCLUSIVE_UNCERTAIN` indict
the matcher or one whole table and earn no row-level claims.

## Next step (exact unblock, owned outside this seat)

1. Integrator with execution rights fetches **one** pinned
   stack (Twemoji tag `v17.0.3` `assets/72x72/`, CC BY 4.0
   attribution recorded; or Noto Emoji `2.057` `png/128/`,
   licence per asset class); never `latest`.
2. Derive templates per the seat 081 contract (ink alpha
   ≥ 128, ink bbox, 16×16 bins at > 0.12 occupancy, 64-hex
   bits, aspect, exact cps, per-entry source file + sha256,
   240–1024 distinct including pre-registered distractors,
   non-RGI 9/52/244 logged missing, never substituted).
3. Match all 256 cells blind to seat 002/114 labels (cell
   geometry reuse only, spiral sign −1, ≥200 filled cells),
   thresholds frozen before the diff is seen, per-row margin
   retained.
4. Commit `independent_transcription.json` beside this
   `run.py` with stack pin, licence, blind attestation and
   image sha256; CI then evaluates I0–I6 and the diff bands
   unchanged, and seat 081's G0–G5 remain the template-matcher
   proof if templates are also populated there.

Until that artifact lands, spend no further seat budget on
internal censuses or diff re-runs — seats 131/134/142 close
that space; the open question is pixels from a second stack,
or owner eyes (seat 113), and both are one named action away.
