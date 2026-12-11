# Seat 059 — Full-256 transcription adjudication census: findings

Status: **designed, CI-pending.** No local execution was performed
(CI-only law). Counts below are proven anchors, hand-derived
expectations from the seat-002 CSV, or by construction; CI prints
the authoritative census. A hit prints `HIT` + family only — never
the scalar, never a WIF.

## Hypothesis

Every exact-form death so far is conditional on the seat-002
community transcription (~97% recoloring per the author; tones its
least reliable field). Seat 042 adjudicated sel9 + arm A only
(suspect 2 / watch 14, sel9 clean-ish) using geometry and grey
distribution on top of CSV-internal checks. This seat extends the
**CSV-internal** adjudication to all 256 rows, both arms, with no
pixel work: seat 016 proved sqrt-spiral geometry (240/256 cells)
but tone-vs-grey is chance-level (016/029) and seat 024 glyph
shape re-ID was invalid, so **no glyph identity is claimed from
pixels here**. If the transcription is internally coherent, the
only disagreement types should be the already-known ones
(low/medium confidence rows, VS16 ambiguity at 129/141, unknown
codepoint at 232, the default-tone population watch from the
seat-002 medium deficit). Any *new* structural disagreement —
glyph notation that does not reconstruct to the shipped
codepoints, name words contradicting modifiers, arm alternation
breaks, exact duplicates — would be a transcription-internal error
that downstream seats inherit silently, and its row list is the
deliverable. Repair flips on the suspect rows then re-test the key
exact forms: if a single tone/gender/VS16 flip on a suspect row
carries `k` or `d`, the census has localised the error; if not,
single-flip repair of internally-flagged rows is dead too.

## Method (`run.py`, CI only, pure stdlib, deterministic)

Anchors asserted (proven facts only): CSV header exact, 256 rows,
indices 1..256, arms 128/128, signature header 39, sorted
significant s-bytes = sel9 (11, 41, 43, 91, 137, 161, 171, 177,
217, all arm A), baseline sel9 low-byte body length 32 and
on-curve (**baseline H reproduction must hold**), `mul_jac(1)` =
generator. Census outcomes never assert; construction bounds do
(variants ≤600, generated ≤12,000).

Per-row internal checks, all 256 rows:

- **Arm alternation:** arm vs index parity (odd=A, even=B),
  adjacent same-arm pairs; per-arm confidence / tone / notes /
  codepoint-length distributions.
- **Glyph field vs codepoints:** the seat-002 notation is parsed
  per segment (components, tone digit, `.W`/`.M`, `.u27A1`,
  `.L`/`.R` pair markers) and reconstructed to a codepoint
  sequence by the seat-002 rules (tone digit → modifier on first
  component, `_`/`.uXXXX` → ZWJ component, VS16 after
  2695/2696/2708/2764/2639/2620/26A0/1F441 components, gender and
  facing as ZWJ+sign+VS16, pair halves ZWJ-joined). Compared
  exactly, with a VS16-only-difference category; notation
  components must also be a subsequence of the codepoints, and
  notation digits/gender/facing must agree with the modifiers
  present.
- **RGI validity patterns:** tone modifier count/values vs the
  `skin_tone` field; tone position; ZWJ not leading/trailing/
  doubled; gender/facing only as ZWJ+sign+VS16; VS16 position and
  unexpected VS16 (after a component that never carries it);
  missing expected VS16 (FE0F-expected component, or
  text-presentation base 270D/1F3CB/26F9/1F3CC with neither tone
  nor VS16 — the 129/141 pattern); BMP standalone VS16 ambiguity;
  codepoints unknown to the running `unicodedata` (Emoji-17
  candidates, watch not error).
- **Name vs codepoints:** tone words in the name (in order) vs
  tone modifiers and vs `skin_tone`; gender words
  (woman/women/man/men/person/people) vs gender sign and vs
  inherent-gender bases (1F468/1F469/1F475/1F478/1F934/1F483/
  1F930/1F385/1FAC3/1F466), including gendered name with no
  marker at all; "facing right" iff U+27A1 present; hair phrases
  (red/curly/white/bald) iff the hair component
  1F9B0/1F9B1/1F9B3/1F9B2 is present; name equal to notation.
- **Confidence/notes:** confidence census by arm; notes tokens
  vs fields (`default-tone-0` iff tone is default,
  `fe0f-standard` requires VS16, pair note requires a pair
  notation, low confidence requires a pair); unknown note tokens.
- **Duplicate/equivalence anomalies:** exact codepoints, exact
  glyph, exact name, stripped key (tone/VS16/gender/facing
  removed), person-unified stripped key (1F468/1F469→1F9D1),
  first codepoint, and low-byte tuple — unique count, duplicate
  groups, cross-arm vs within-arm groups, rows in duplicate
  groups; stripped/unified collision rows per arm. Collision
  membership is fragility, **not scored** (seat-042 precedent:
  same-base rows are expected).
- **Population watch:** every explicit-default row carries
  `default_tone_population_watch` (seat 002: medium 23 primary
  rows vs 35–41 for other states — default may hide misread
  medium). Labelled population-level, not row evidence.

**Suspect scoring, both arms:** confidence low +3 / medium +2;
each structural flag (arm parity, reconstruction mismatch, tone/
name/notation mismatch, sequence-grammar breaks, exact
duplicate, invalid codepoint, pair-marker mismatch) +3; watch
flags (VS16 ambiguity/missing, unknown codepoint, notes
disagreement, gender-without-marker, default population watch,
VS16-only reconstruction diff) capped at **+1 total**, so watch
evidence alone never makes a suspect and stacked watches for one
ambiguity (row 141) do not inflate. Suspect = score ≥2, watch =
1, clean = 0, printed per arm with the score distribution, sel9
scores, and every suspect row in full.

**Repair variants + exact forms:** repair rows = suspects ∪ sel9
(control). Per row, bounded flips: each tone position → each
other tone + removal; default rows → tone insertion (5); gender
sign flip/removal; person-base gender flip (1F468/1F469/1F9D1)
where no sign is present; VS16 removal (each, and all) or VS16
addition after the base. Each single-row repair is assembled as:
sel9 low-byte body in draw order and in s-byte order (H
reproduction measured per variant: exact / on-curve / wrong
length — repairs outside sel9 leave H exact by construction,
sel9 flips are expected to break exactness); arm low-byte
windows (first-32, last-32, window at the repaired row, window
ending at the repaired row) for the repaired row's arm; the same
four windows on the full low-byte stream. Baseline control
assemblies included. Each assembly contributes BE and
byte-reversed scalars; unique scalars get one Jacobian multiply
checked as `d` (target pubkey) and as `k` (z-free `x mod n` vs
`r`). Census counts, per-family generated, and
generated/unique/hits are printed; a hit prints family only.

## Census (expected; CI prints authoritative `DISAGREE` lines)

| Disagreement type | Arm A | Arm B | Basis |
|---|---:|---:|---|
| arm parity mismatch / adjacent same-arm | 0 | 0 | seat 002 alternation |
| glyph reconstruction mismatch (incl. VS16-only) | 0 | 0 | notation rules as shipped |
| notation digit/gender/facing mismatch | 0 | 0 | seat 002 construction |
| tone count/value/position, ZWJ, gender/facing/VS16 sequence breaks | 0 | 0 | RGI grammar as shipped |
| name tone/gender/facing/hair mismatch | 0 | 0 | name field as shipped |
| missing expected VS16 | 2 (129, 141) | 0 | seat 017/042 flags |
| BMP standalone VS16 ambiguity | 1 (141) | 1 (38) | single BMP codepoint rows |
| codepoint unknown to unicodedata | 0 | 1 (232) | Emoji-17 candidate |
| notes disagreement / unknown note token | 0 | 0 | notes as shipped |
| exact duplicate (cps/glyph/name) | 0 groups | — | seat 002: 0 exact glyph dups |
| confidence low / medium | 1 / 1 (9; 129) | 2 / 3 (52, 244; 30, 196, 232) | 249 high / 4 medium / 3 low total |
| notes: pair / name-inferred / emoji17 / fe0f-standard | 1 / 1 / 0 / 5 | 2 / 1 / 2 / 1 | token census, CI splits default-tone-0 (34 total) |
| default-tone population watch | CI split | CI split | 34 default rows total |
| stripped / person-unified collisions | CI counts | CI counts | fragility only, unscored |

Expected scores under the rule above: **suspects A=2 (9, 129),
B=5 (30, 52, 196, 232, 244)**; sel9 all score 0; watch rows are
the default-tone rows plus 38/141-style VS16 watches. This
extends seat 042's arm-A suspect count (2) to both arms with
CSV-internal evidence only — agreement of the arm-A count is a
consistency check, not independent confirmation, since 042's
geometry/tone watches are not re-run here.

## Counts (by construction; CI prints exact generated/unique/hits)

| Quantity | Value |
|---|---:|
| Rows adjudicated | 256 (128 A / 128 B) |
| Repair rows | suspects ∪ sel9, expected 7 + 9 = 16 |
| Repair variants | ≤ ~13/row, asserted ≤600 total |
| Assemblies generated | ≤10/variant + 8 baseline, asserted ≤12,000 |
| Unique scalars / muls | ≤2 per assembly, deduped globally |
| H checks | 1 + variants (exact/on-curve/wrong-length printed) |

Runtime is a few thousand Jacobian multiplies at most — well
inside the 45 s budget; elapsed is printed. Keyword-kwarg trap
grep (the pass/from/class/global/import/return keyword patterns):
clean (verified by grep before delivery). No f-strings, no
base64 in `run.py`.

## Verdict (CI-pending)

Interpretation rules, fixed in advance:

- **Expected outcome** (census as tabled, hits=0, r_matches=0):
  the transcription is internally adjudicated clean on both
  arms — every field agrees with every other field except the
  seven known confidence suspects and the VS16/default watches.
  That does **not** prove glyph identities or tones against the
  image (024/016/029 forbid that claim); it proves remaining
  transcription error, if any, is *coherent* error (a wrong
  identity/tone recorded consistently in all fields), which no
  internal census can see. Single tone/gender/VS16 flips on
  suspect+sel9 rows through sel9/arm/full windows would also be
  dead, joining seats 022/035/042's repair deaths.
- **New structural flags** beyond the table: those rows are the
  disagreement census deliverable, in score order; every
  downstream result touching them inherits the uncertainty
  until the row is settled by crop/template evidence. A
  reconstruction mismatch specifically means notation and
  codepoints disagree about what was transcribed — reconcile
  which field is authoritative before any re-grind.
- **H accounting:** `h_exact` should equal 1 + variants on
  non-sel9 rows; any deviation means a repair touched sel9
  unexpectedly. Sel9-flip bodies on-curve at ~half rate is the
  seat-015 coin-flip expectation, not signal.
- Any `HIT` line overrides all of the above: report seat 059 +
  family to the coordinator privately, never the scalar.

## Next step

Integrator: run CI, paste the `CENSUS` / `DISAGREE` / `SCORE` /
`SUSPECTROW` / `REPAIR` / `FAMILY` / `SUMMARY` lines here. If the
census matches expectation, stop internal adjudication: the open
question is coherent identity/tone error vs pixels, which needs
enlarged per-cell crops or rendered-template matching at seat
016's frozen geometry for the seven suspect rows plus the
default/medium tone population — not more internal variants. If
new structural rows appear, they join that crop list first.
