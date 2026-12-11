# Seat 113 — Human adjudication sheet for suspect rows (Batch 12)

Status: **sheet designed, CI-pending, owner verdicts pending.**
No local execution was performed (CI-only law). Counts are exact
by construction; `run.py` prints the authoritative validation
lines in CI. This seat generates no key candidates (hits=0 by
construction), prints no scalar, commits no crop or image, and
makes **no glyph claim** — the deliverable is `ADJUDICATION.md`,
a decision sheet for the owner's eyes.

## Hypothesis

Every exact-form death is conditional on the single seat-002
transcription, and the machine routes to ground truth are closed:
glyph shape re-ID invalid (seat 024), template gate invalid
(seat 081), tone-vs-grey chance-level (seats 016/029). Seat 110
ranked the human sheet #3 in Batch 12 for exactly that reason:
owner eyes are the remaining adjudicator for the rows internal
censuses flagged. If the owner confirms the suspect rows blind,
the visible-content transcription question closes on every
flagged row; if a suspect differs, the verbatim description
defines a named repair axis instead of another blind variant
grid. Sel9 controls come first so a broken locator cannot
manufacture suspect verdicts.

## Sheet contents

- **Suspects (7):** arm A rows 9, 129; arm B rows 30, 52, 196,
  232, 244 — seat 059's suspect set (score ≥2, both arms), with
  seat 042's arm-A census agreeing on the arm-A count (2 suspect,
  14 watch, sel9 suspect 0). Watch rows (e.g. 38/141 VS16
  ambiguity, the default-tone population) are deliberately **not**
  sheet rows; this sheet is the suspect set, not the watch set.
- **Non-RGI subset (3):** rows 9/52/244, proven non-RGI as
  transcribed in Emoji 17.0 (seat 061, trailing `200D 1F430`
  tail), repair-checked with hits=0 in seat 073. The sheet asks
  only visible questions (figure count, left/right presentation
  and tones, bunny ears per figure); the tail itself is invisible
  and no verdict can confirm or refute RGI status.
- **Controls (9):** sel9 rows 11, 41, 43, 91, 137, 161, 171,
  177, 217, all arm A, all high confidence, doubling as the
  tone-category reference set for relative grey judgements.
- **Prompts (40):** 11 question codes (figure count, left/right
  base and tone, rabbit ears, single tone, gender presentation,
  object, pose, face features, facing, control match), tailored
  per row; verdict vocabulary CONFIRM / DIFFER / UNSURE /
  CANNOT_LOCATE, blind Pass 1 before the CSV claim is uncovered,
  confidence 1–3, verdicts recorded verbatim.
- **Crops:** protocol only — 200×200 px cell crop plus 320×320 px
  context crop, ×4 nearest-neighbour viewing copy, local filename
  recorded in the verdict log. **No image is committed**;
  `run.py` asserts this directory holds only `.py`/`.md` files
  and the sheet embeds no image.

## Geometry, and its stated gap

Proven constants only: 2048×2048 image, phyllotaxis sqrt spiral
sign −1 with in-out draw order (seat 016: 240/256 cells covered,
spearman(n, radius) 0.9978), golden angle 137.50776405003785°,
`n = index − 1`, model form `r = scale·sqrt(n+off)`,
`angle = theta0 − n·golden` (seat 042). `run.py` prints per row:
n, relative angle `−n·golden mod 360`, radius-fraction interval
over seat 042's offset grid off ∈ {0.5, 1, 2, 4}, radial band
(sheet convention, quartile of n), and neighbour indices.

**No fitted `theta0`/`scale`/centre/`off` values exist in this
repo** (016/042 FINDINGS are CI-pending texts; ANALYSIS.md holds
only covered counts), so absolute pixel coordinates are not
printed — inventing them would be faking. The sheet gives two
honest locators: counting outward from row 1 along the spiral
(controls verify the count), and the formula protocol once the
integrator pastes fitted parameters from a geometry seat's CI
log plus this seat's `SHEETROW` lines into `ADJUDICATION.md`.
That paste is an open integrator item, named here so the sheet
is not mistaken for pixel-ready.

## Validation (`run.py`, CI only, pure stdlib)

Anchors asserted (proven facts only): CSV 256 rows, indices
1..256, arms 128/128 with parity arm = odd A / even B; signature
header 39 and sorted significant s-bytes = sel9 via the oracle;
image 2048×2048 from `data/puzzle.json`; golden-angle constant
consistency. Sheet data asserted against the CSV character-for-
character (arm, confidence, skin_tone, codepoints, name for all
16 rows); suspect/control/non-RGI set relations (7 = 2+5,
non-RGI ⊂ suspects, sel9 disjoint from suspects); suspects
low/medium confidence, controls high; non-RGI rows end in
`200D 1F430`; radius fractions in (0,1) and increasing with n;
neighbours inside 1..256; `ADJUDICATION.md` contains every
`ROW-NNN` id, every question code and the verdict vocabulary,
and no embedded image; directory contains only `.py`/`.md`.
No f-strings; keyword-kwarg trap grep clean (verified by grep
before delivery).

## Counts (exact by construction; CI prints authoritative lines)

| Quantity | Value |
|---|---:|
| Sheet rows | 16 (7 suspects + 9 sel9 controls) |
| Suspects arm A / arm B | 2 / 5 |
| Non-RGI rows flagged | 3 (subset of suspects) |
| Decision prompts | 40 (23 suspect + 17 control) |
| Question codes | 11 |
| Key candidates generated / hits | 0 / 0 by construction |
| Images committed | 0 (asserted in CI) |

## Verdict (pending owner + CI)

Interpretation fixed in advance, mirroring the sheet: controls
CONFIRM + suspects CONFIRM closes visible-content adjudication
on flagged rows (sequence-level facts stay open); a suspect
DIFFER with controls clean names a repair axis for a follow-up
oracle seat, quoted verbatim, CSV unedited until ruled; controls
DIFFER/CANNOT_LOCATE triggers the stop rule (locator or sel9
assumption is the problem); UNSURE rows remain open and must not
be rounded to CONFIRM downstream.

## Next step

Integrator: run CI, paste `SHEETROW` / `SHEET` / `GEOMETRY` /
`SUMMARY` lines here, and paste fitted geometry parameters from
a geometry seat's log into `ADJUDICATION.md` if pixel coordinates
are wanted. Owner: controls first, blind, then suspects; return
the verdict log verbatim. Any DIFFER goes to the coordinator
before any CSV edit or re-grind.
