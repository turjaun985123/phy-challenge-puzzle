# Seat 113 — Human adjudication sheet: suspect rows + sel9 controls

For the owner's eyes only. This sheet makes **no glyph claim**: it
asks what is visibly in each cell, blind first, and records the
owner's verdict verbatim. No crop or image is committed to this
repo — coordinates and instructions only. Crops the owner makes
stay on the owner's machine, out of repo (seat 110 ranking #3).

Rows: arm-A suspects 2 (9, 129) and arm-B suspects 5 (30, 52,
196, 232, 244) from seat 059's full-256 census (seat 042 agrees on
the arm-A count); the proven non-RGI rows 9/52/244 (seats 061/073)
are inside that set and flagged; the nine sel9 rows are controls.
16 rows total, 40 decision prompts.

## Why controls first, and the stop rule

Do the nine sel9 controls **before** any suspect. They are
high-confidence rows whose low bytes build point H (seat 003), so
they test the locating method itself:

- If the controls' blind descriptions match their CSV claims, the
  locator works and suspect verdicts are meaningful.
- If two or more controls clearly DIFFER, or controls cannot be
  located, **stop**: the locator/geometry assumption is wrong (or,
  far less likely, sel9 itself is wrong, which would reopen every
  H-conditional conclusion). Record that outcome; do not adjudicate
  suspects on a broken locator and do not silently edit the CSV.

## Geometry: what is proven, what is not in the repo

Proven (seat 016, from pixels): phyllotaxis sqrt spiral, winding
sign −1, 240/256 cells covered, in-out draw order, arms alternating
(odd index = arm A, even = arm B). Seat 042's model form, with
`n = index − 1` (row 1 is n=0, innermost):

```
r     = scale * sqrt(n + off)
angle = theta0 - n * 137.50776405003785 degrees
x     = cx + r * cos(angle)
y     = cy + r * sin(angle)        (image coordinates, y down)
```

**Gap, stated plainly:** no fitted `theta0` / `scale` / centre
`(cx, cy)` / `off` values are committed anywhere in this repo —
seats 016/042 FINDINGS are CI-pending texts and ANALYSIS.md records
only covered-cell counts. So this sheet does **not** print invented
absolute pixel coordinates. Two honest ways to locate a cell:

1. **Counting protocol (no fitted parameters needed).** Start at
   the innermost cell (row 1, next to the coin) and follow the
   spiral outward: each next row sits one golden-angle step
   (−137.507764°) around and slightly further out, arms alternating
   A, B, A, B. Count to the target index, using the radial band and
   neighbour rows in the table as cross-checks (neighbours are
   index−2, −1, +1, +2). The sel9 controls verify the count.
2. **Formula protocol (after CI).** `run.py` prints one
   `SHEETROW` line per row with `n`, `angle_rel_deg`
   (= `−n × golden angle mod 360`, the angle relative to row 1) and
   `r_frac_lo..r_frac_hi` (= `sqrt((n+off)/(255+off))` over seat
   042's offset grid off ∈ {0.5, 1, 2, 4}). The integrator pastes
   those lines plus fitted `theta0/scale/cx/cy/off` from a geometry
   seat's CI log into this sheet; then `x, y` follow from the
   formula above. Until that paste happens, absolute coordinates
   are an open integrator item, not a number to guess.

Image is 2048×2048 (`data/puzzle.json`). Radial band below is a
sheet convention (quartile of n), not a fitted claim: inner
n<64, inner_mid 64≤n<128, outer_mid 128≤n<192, outer n≥192.

## Crop protocol (owner's machine, never committed)

- Crop a 200×200 px box centred on the located cell centre
  (half-width 100 px, matching seat 016's >100 px outlier rule),
  plus a 320×320 px context crop (half-width 160 px) showing
  neighbours. Keep the original crop unmodified; enlarge a copy
  ×4 with nearest-neighbour for viewing — no smoothing, no
  recolouring, no contrast stretch on the evidence copy.
- Name local crops by row id (for example `ROW-009` plus a local
  image extension). **Do not commit crops to this repo** and do
  not paste them into FINDINGS; record only the local filename in
  the verdict log so the owner can re-find the evidence.
- Tone judgements are relative: judge a suspect's tone against the
  sel9 control cells of known tone category viewed in the same
  session (dark: rows 11, 41, 177; medium-dark: 217; medium: 91;
  medium-light: 43, 137), not from memory of emoji colours. The
  image is grey; the question is grey level of the skin region,
  and "UNSURE" is a valid, useful answer.

## Two-pass protocol and verdict vocabulary

Pass 1 (blind): cover or ignore the CSV-claim columns. Describe
the crop in your own words, answering the row's prompt codes.
Pass 2: uncover the claim and record exactly one verdict per row:

- `CONFIRM` — blind description matches the CSV claim on every
  prompt for that row.
- `DIFFER` — blind description contradicts the claim on at least
  one prompt; say which prompt and what you see instead.
- `UNSURE` — cell located, but a prompt cannot be decided from
  the crop (too small, ambiguous grey, overlapping neighbours).
- `CANNOT_LOCATE` — the cell cannot be found with confidence;
  say where the count/formula broke down.

Record per row, verbatim: verdict, blind description, prompt-by-
prompt answers, confidence 1–3, local crop filename, date. A
verdict is evidence about visible figures/tones/objects only: it
cannot confirm or refute invisible sequence facts (ZWJ joins,
VS16, RGI status). In particular for rows 9/52/244 the trailing
`200D 1F430` tail is a reconstruction artefact no eye can see;
the decidable questions are figure count, left/right presentation,
left/right tones, and whether bunny ears sit on each figure.

## Prompt codes

| Code | Question |
|---|---|
| Q_FIG_COUNT | How many figures are in the cell? |
| Q_BASE_LR | Left and right figure presentation (person/man/woman/unsure)? |
| Q_TONE_LR | Left vs right tone: which is darker, and each one's category vs controls? |
| Q_RABBIT_EARS | Bunny ears on each figure, or a separate rabbit figure? |
| Q_TONE_SINGLE | Single figure's tone category vs controls, or default/no tone? |
| Q_GENDER_PRESENT | Is a gender presentation visibly marked, and which? |
| Q_OBJECT | What object/prop is visible? Describe blind before comparing. |
| Q_POSE | Pose and footwear, described blind. |
| Q_FACE_FEATURES | Face features (eyes, mouth, distortion), described blind. |
| Q_FACING | Which way does the figure face? |
| Q_CONTROL_MATCH | Does the blind description match the CSV claim? |

## Suspect rows (do after controls pass)

| ID | Row | Arm | n | Band | Neighbours | Why suspect | Prompts | CSV claim (cover in Pass 1) | Verdict |
|---|---:|---|---:|---|---|---|---|---|---|
| ROW-009 | 9 | A | 8 | inner | 7,8,10,11 | low confidence, non-RGI tail | Q_FIG_COUNT, Q_BASE_LR, Q_TONE_LR, Q_RABBIT_EARS | people with bunny ears: medium-light, dark | |
| ROW-129 | 129 | A | 128 | outer_mid | 127,128,130,131 | medium confidence, VS16 watch, default tone | Q_TONE_SINGLE, Q_GENDER_PRESENT, Q_OBJECT | man lifting weights, default tone | |
| ROW-030 | 30 | B | 29 | inner | 28,29,31,32 | medium confidence, name-inferred | Q_TONE_SINGLE, Q_GENDER_PRESENT, Q_OBJECT | woman bouncing ball: light | |
| ROW-052 | 52 | B | 51 | inner | 50,51,53,54 | low confidence, non-RGI tail | Q_FIG_COUNT, Q_BASE_LR, Q_TONE_LR, Q_RABBIT_EARS | men with bunny ears: dark, medium-dark | |
| ROW-196 | 196 | B | 195 | outer | 194,195,197,198 | medium confidence, sequence unverified (possible Emoji 17) | Q_TONE_SINGLE, Q_POSE, Q_OBJECT | ballet dancer: light | |
| ROW-232 | 232 | B | 231 | outer | 230,231,233,234 | medium confidence, codepoint unverified (possible Emoji 17) | Q_FACE_FEATURES, Q_TONE_SINGLE | distorted face, no tone | |
| ROW-244 | 244 | B | 243 | outer | 242,243,245,246 | low confidence, non-RGI tail | Q_FIG_COUNT, Q_BASE_LR, Q_TONE_LR, Q_RABBIT_EARS | women with bunny ears: medium-light, medium | |

Per-row notes (what a DIFFER would mean):

- ROW-009 / ROW-052 / ROW-244: seat 073 already oracle-checked
  bounded repairs of these rows (tail-drop canonical, base/tone
  variants) with hits=0, so a CONFIRM closes the visible-figure
  question and leaves only the invisible sequence reconstruction;
  a DIFFER on figure count, presentation or tones names a repair
  axis seat 073 may not have covered and must be quoted verbatim
  to the coordinator before any re-grind.
- ROW-129: the decidable fork is default vs toned skin and whether
  weights are the object; VS16 presence itself is invisible and
  stays a sequence question (seats 042/059 watch).
- ROW-030: name was inferred from notation; gender presentation
  and the ball are the visible checks.
- ROW-196: pose/footwear decide whether this is a ballet dancer at
  all; tone category is the second fork.
- ROW-232: blind face description decides whether "distorted face"
  is even the right family; there is no tone claim to check beyond
  confirming no skin-tone region.

## Sel9 control rows (do these first)

| ID | Row | Arm | n | Band | Neighbours | Prompts | CSV claim (cover in Pass 1) | Verdict |
|---|---:|---|---:|---|---|---|---|---|
| ROW-011 | 11 | A | 10 | inner | 9,10,12,13 | Q_CONTROL_MATCH, Q_TONE_SINGLE | index pointing up: dark | |
| ROW-041 | 41 | A | 40 | inner | 39,40,42,43 | Q_CONTROL_MATCH, Q_TONE_SINGLE | woman climbing: dark | |
| ROW-043 | 43 | A | 42 | inner | 41,42,44,45 | Q_CONTROL_MATCH, Q_TONE_SINGLE | raised fist: medium-light | |
| ROW-091 | 91 | A | 90 | inner_mid | 89,90,92,93 | Q_CONTROL_MATCH, Q_TONE_SINGLE | person running: medium | |
| ROW-137 | 137 | A | 136 | outer_mid | 135,136,138,139 | Q_CONTROL_MATCH, Q_TONE_SINGLE, Q_FACING | woman kneeling: medium-light, facing right | |
| ROW-161 | 161 | A | 160 | outer_mid | 159,160,162,163 | Q_CONTROL_MATCH | grinning cat | |
| ROW-171 | 171 | A | 170 | outer_mid | 169,170,172,173 | Q_CONTROL_MATCH | frowning face | |
| ROW-177 | 177 | A | 176 | outer_mid | 175,176,178,179 | Q_CONTROL_MATCH, Q_TONE_SINGLE | woman construction worker: dark | |
| ROW-217 | 217 | A | 216 | outer | 215,216,218,219 | Q_CONTROL_MATCH, Q_TONE_SINGLE | man pilot: medium-dark | |

Note ROW-011's neighbours include suspect row 9 and ROW-041/043
are neighbours of each other: use them to sanity-check the count
in the inner band before trusting outer-band locations.

## Verdict log (owner fills; integrator pastes verbatim)

| ID | Verdict | Confidence 1–3 | Blind description (verbatim) | Local crop filename | Date |
|---|---|---|---|---|---|
| ROW-011 | | | | | |
| ROW-041 | | | | | |
| ROW-043 | | | | | |
| ROW-091 | | | | | |
| ROW-137 | | | | | |
| ROW-161 | | | | | |
| ROW-171 | | | | | |
| ROW-177 | | | | | |
| ROW-217 | | | | | |
| ROW-009 | | | | | |
| ROW-129 | | | | | |
| ROW-030 | | | | | |
| ROW-052 | | | | | |
| ROW-196 | | | | | |
| ROW-232 | | | | | |
| ROW-244 | | | | | |

## Reading the outcome

- Controls CONFIRM + suspects CONFIRM: transcription's visible
  content is owner-verified on every internally-flagged row;
  remaining error, if any, is invisible-sequence or coherent
  error elsewhere. This does not prove codepoint sequences.
- Controls CONFIRM + a suspect DIFFER: that row's visible content
  is wrong in the CSV; the verbatim description defines the
  repair set for a follow-up oracle seat. Do not edit the CSV
  until the coordinator rules which field changes.
- Controls DIFFER/CANNOT_LOCATE: stop rule above applies; the
  locator or sel9 assumption is the problem, not the suspects.
- UNSURE rows stay open; they are not evidence either way and
  must not be rounded to CONFIRM in later seats.
