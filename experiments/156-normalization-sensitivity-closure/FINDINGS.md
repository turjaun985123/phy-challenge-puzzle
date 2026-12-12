# Seat 156 — Normalization sensitivity exploitation or closure (Batch 16)

Status: **designed, CI-pending.** No local execution was performed
(CI-only law; write + grep + parse only). Counts below are exact by
construction or CI-proven in prior seats; printed actuals become
final only when CI runs this on the integrating commit. A hit in
any future revival prints `HIT` + family + role only — never the
scalar, never a WIF.

Labels: **[PROVEN]** CI-checked in this repo or arithmetic ·
**[CLAIM]** author/community statement · **[INFERENCE]** follows
from labelled premises.

## Branch taken: closure certificate, generated=0

Seat 150 ranked this seat sixth, conditional on Batch 15 outcomes
unknown when it was written: *if 147 certifies any dead family
normalization-sensitive, rerun only those under the certified
alternate relation, pre-registered and bounded; if none, a closure
certificate.* Batch 15 actuals (ANALYSIS.md, CI 48941992676 green,
head e410536, all 150 experiments ran, key hits=0) decide the
branch — for closure, on three grounds that are each machine-checked
in `run.py`:

1. **147 certified conditional sensitivity, not a rerun licence.**
   The 19-family registry defines "sensitive" as *a 142 diff of
   that kind can change the family's input stream*, with revival
   rules R1 (kernel diffs: rerun forbidden, byte-identical dead
   set), R2 (read-set rule), R3 (changed stream revives only a
   bounded novelty rerun), R4 (sel9 diff: H-anchor verdict first)
   **[PROVEN, seat 147]**. Sensitivity is possibility under a
   transcription diff.
2. **142 produced no diffs, so no revival condition fired.**
   Independent-transcription artifact absent, gates 3 pass / 8
   fail, `transcription_truth=NOT_ESTABLISHED`, generated=0
   **[PROVEN, seat 142 / ANALYSIS.md]**. `run.py` asserts the
   artifact `independent_transcription.json` is still absent from
   seat 142's directory — if that ever changes, this closure is
   void by construction and 147 R3 novelty reruns must be designed
   instead. Under R1–R4 with zero claimed diffs, the rerun set is
   empty: 17 conditional families unfired, 2 families
   (geometry/grey/coin gated channels; z/meta/H algebra) never
   revivable via transcription/normalization at all.
3. **The certified alternate relation was already exploited.**
   `tone_vs_gender` (strip tone+VS+gender/person, keep
   hair+direction — the form closest to the author's tone/gender
   normalization claims **[CLAIM]**) landed at distinct=163
   **[PROVEN, seat 147 CI]**, partition differing from full-153,
   and 147 ran its bounded cid/size/occ grid: 5,232 generated /
   3,432 unique, hits=0 **[PROVEN, ANALYSIS.md]**. `run.py`
   recomputes the census asserting only proven counts (raw 256,
   strip_tone 256, tone_vs_gender 163, full 153, base_only 141,
   base_gender_neutral 129) and the refinement
   tone_vs_gender → full-153, so the partition-differs branch 147
   took is re-derived, not assumed. Re-running those streams here
   would regenerate the identical dead set — a re-grid.

The remaining registry families under `tone_vs_gender` (novelty
053, representative position/glyph 057/096, graph edges 068,
recurrence gaps 110, cross-arm 120/126, class-id streams 005, …)
are **not** opened: 147 explicitly did not claim them for the new
form ("partition equality is not stream equality … this seat does
not claim them") and closed the remaining ablation lattice without
author input — Q8, the author's precise normalization, is
unanswered, and "naming it here is the certificate that it stays
closed without author input (Q8)" **[PROVEN, seat 147 FINDINGS]**.
Exploiting sensitivity therefore means honouring the certificate,
not routing around it. The kernel seam is re-asserted synthetically
in `run.py`: hair/direction diffs are exactly what separates
`tone_vs_gender` from full equivalence, and no such diff exists in
the record.

## What run.py checks

- Proven anchors: header 39; `s` bytes `5b890b292ba1abd9b1` all
  odd/distinct; sel9 11, 41, 43, 91, 137, 161, 171, 177, 217 all
  arm A; sel9 low-byte body == H `031dffd7…0d080f`, on-curve, no
  zero byte; arms 128/128.
- Oracle synthetic controls only (scalar 1 is not k/d/c;
  `mul_jac(1) == G` compressed) — no candidate generated, so no
  k/d/c candidate check arises in this branch.
- Census above, refinement, kernel seam; 19-row registry printed
  with per-family disposition (`revival_fired=False rerun=False`);
  seat-142 artifact absence asserted; eight ANALYSIS.md needles
  for the Batch 15 actuals asserted (grep-verified pre-delivery).
- Prints actuals: `generated=0 unique=0 hits=0`,
  `branch=closure_certificate`,
  `verdict=NORMALIZATION_SENSITIVITY_CLOSED_NO_DIFF_NO_RERUN`.

## Verdict

**NORMALIZATION_SENSITIVITY_CLOSED_NO_DIFF_NO_RERUN** (CI-pending).
The normalization-sensitivity lane terminates: every dead family
147 certified sensitive stays dead because the diff that could
revive it never landed, and the one author-motivated alternate
relation is already dead at stream level (163 classes,
5,232/3,432, hits=0). This closes seat 150's rank-6 lane in both
directions — it is not a deferral. Q8 remains unanswered and is
now the *only* normalization question with any content; no further
ablation-lattice seat is justified without it.

## Next

- **Revival is armed, narrowly.** If seat 152 (transcription-truth
  unblock) or any later seat lands a claimed diff (margin-gated,
  per 142's contract), apply 147 R1–R4 mechanically: kernel/read-set
  diffs revive nothing; a changed stream revives only its bounded
  novelty rerun (candidates minus baseline dead set, counted in
  advance, k/d/c oracle, seat 123 template); a sel9 diff gets the
  H-anchor verdict first (R4). Nothing else reopens this lane.
- **Q8 via author pack** (seat 151 lane): an answer naming the
  precise normalization would be a new certified relation and
  would justify exactly one bounded stream grid under it, on the
  147 template — not a lattice sweep.
- Otherwise no Batch 17 seat on normalization; seat 159's registry
  v2 should record this closure against the 19 families.

## Traps and honest limits

- **Closure is conditional on the record, and says so in code.**
  The artifact-absence assert makes the certificate self-voiding
  if an independent transcription lands; the ANALYSIS.md needles
  pin the Batch 15 actuals it rests on. It does not assert glyph
  truth — transcription truth remains NOT_ESTABLISHED (142), and
  every exact-form death keeps that conditional.
- **Sensitivity ≠ likelihood** (147's own limit, inherited):
  closing the lane says the revival condition never fired, not
  that a future diff could not matter. R3's novelty bound is what
  keeps a future revival from becoming an unbounded re-grid.
- **Person map is seat 005's, ad hoc** (17 bases); a completed
  person neutralization would be a different relation with no
  author motivation — not opened here, Q8 or nothing.
- No clean census is resurrected: 163/153/141/129, no power of
  two; seat 018's forensics stand.

Keyword-kwarg trap grep over `run.py`: clean (verified by grep
before delivery; parse-checked only, no local execution). No
f-strings in `run.py`.
