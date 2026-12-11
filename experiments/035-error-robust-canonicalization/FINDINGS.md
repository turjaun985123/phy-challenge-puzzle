# Seat 035 — Error-robust canonicalization re-run

Status: **designed, CI-pending.** No local execution was performed (law).
Counts below are by construction or labelled expectations; CI prints the
authoritative numbers. A hit prints `HIT` + role + family + variant only,
never the scalar.

## Hypothesis

Every exact-form death in Batches 01–03 is conditional on the seat-002
community transcription, which the author put at ~97% on recoloring,
whose skin tones are its least reliable field (002), whose tone-vs-grey
correlation is chance-level (016/029), and whose glyph shape pipeline
could not validate row identities (024). Seat 030 ranked this re-run
#5 for Batch 04: collapse the transcription to seat-005
equivalence-canonical glyphs, repair the known suspect rows and the
tone deficit under bounded deterministic policies, and re-run the dead
exact families once on each repaired variant. If a canonical or
repaired reading is the author's "precise normalization", one of these
variants carries `k` (r-match, z-free) or `d` (target pubkey); if all
miss, the exact families are dead not just on the raw transcription
but on its whole canonical/repair neighbourhood defined here.

## Method

Input: `../002-emoji-transcription/transcription.csv` (256 rows, arms
128/128 asserted). Proven anchors asserted before any candidate work:
header 39, `s` bytes `5b890b292ba1abd9b1` all odd, sel9 positions
11, 41, 43, 91, 137, 161, 171, 177, 217, baseline sel9 low bytes ==
H body `1dffd7…0d080f` and on-curve, `mul_jac(1)` == generator with
x ≠ r. Nothing else is asserted about the transcription; in particular
seat 005's class counts (full-equivalence 153, base+gender-neutral 129,
derived from glyph notation) are **compared, not asserted** — this seat
reads CSV codepoints, so the printed delta is a disagreement measure
between the two reconstructions.

Canonicalizations (seat 005 definitions copied in substance, incl. the
person map): `canon_full` (tone/VS/gender/hair/direction stripped,
roles kept), `canon_base_gender_neutral` (first codepoint,
person-mapped), `canon_strip_tone_vs`, and `canon_tone_kept`
(VS/gender/hair/direction stripped, tone retained — the collapse that
keeps the tone dimension the author says matters). Census printed per
canonicalization: distinct classes, delta vs 005 where proven,
singletons, max class size, rows in collision classes, rows changed
vs raw.

Repair variants (22 whole-transcription variants total, baseline
included as control):

| Variant | Repair |
|---|---|
| `baseline` | as transcribed (control) |
| 4 × `canon_*` | every row replaced by its canonical glyph |
| `rgi_vs16_repair` | seat-017 rule: insert VS16 after an unmodified VS16-required base (expected rows 129, 141) |
| `suspect_canon_full` / `suspect_tone_strip` | suspect rows 9, 30, 52, 129, 141, 196, 232, 243, 244 (017 suspects + RGI flag 141 + 024's 243) canonicalized / tone-stripped, rest raw |
| `bunny_person_unify` | low-confidence pair rows 9, 52, 244 person-mapped (man/woman → person), tones kept (expected 2 rows changed; 9 is already person-based) |
| `tone_default_to_medium` | every explicit-default row gains medium tone — "default = misread medium" extreme |
| `tone_medlight_to_medium` / `tone_meddark_to_medium` / `tone_neighbours_to_medium` | neighbouring tone(s) remapped to medium — the deficit (medium 23 primary rows vs 35–41, seat 002) read as systematic neighbour misreading |
| 9 × `single_suspect_canon_<pos>` | one suspect row canonicalized at a time, localising any repair effect |

The tone policies are deliberately global extremes, not row-level
claims: single-row tone errors in sel9 were already excluded by seat
022, and which non-sel9 rows might be misread is exactly what no seat
can currently name. Per variant the run prints rows changed, changed
positions, sel9 rows changed, sel9 stream length, and the H check
(exact body / on-curve / positional byte matches vs claimed H).

Families re-run lite on every variant, each unique scalar checked once
(`mul_jac`; d-hit iff compressed point == target, k-hit iff x mod n
== r):

| Family | Lite form |
|---|---|
| `sel9` | low-byte and UTF-8 streams, draw-ascending and s-byte order, BE/LE whole-stream |
| `mirror_armB` | sel9 neighbours ±1, sorted and s-order: first-32, whole stream, XOR vs H body, BE/LE |
| `walk_lite` | pools full/arm A/arm B × steps (s bytes, sel9 gaps) × first-cp/all-cp, start 0, 32 bytes BE/LE |
| `cp_lengths` | codepoint counts over full/arm A/arm B/sel9/mirror+1: first-32, whole, base-9 fwd/rev, 3-bit pack, BE/LE |
| `arm_windows_lite` | low-byte streams full/arm A/arm B/A-then-B, wrap windows at offsets 0..224 step 32, BE/LE; plus UTF-8 full/arm A first/last 32 |

## Counts (by construction; CI prints exact generated/unique/hits)

| Quantity | Value |
|---|---:|
| Variants | 22 |
| Generated per variant | ≤164 (sel9 8 + mirror ≤24 + walk 24 + lengths 36 + windows 72) |
| Generated total | ≤3,608 (asserted) |
| Unique scalars / oracle muls | ≤ generated; asserted ≤4,000 |
| Runtime | a few thousand Jacobian muls, well inside 45 s |

Dedup is global across variants, so repair-invariant families show up
as generated-but-not-new: e.g. `cp_lengths` is invariant under every
tone-remap policy, and single-suspect variants only add candidates
whose windows/streams actually touch the repaired row. The
per-family generated vs new-unique printout is the disagreement
accounting: it measures how much of each dead family a repair
actually moves.

**H survival, by construction:** H survives exactly in every variant
that does not touch a sel9 row's codepoints — baseline, RGI repair,
both suspect variants, bunny unify, default→medium (no sel9 row is
explicit-default), and all 9 single-suspect variants: **15/22
expected exact**. The 4 canonical collapses and the 3 neighbour-tone
remaps destroy the exact body (7/22); of those, only the 3 tone
remaps keep length 32, so `H_on_curve_but_not_exact` can only come
from them (~50% each by seat 015's coin-flip picture). CI prints the
actual lists; any deviation from 15/22 means a repair policy touched
a sel9 row unexpectedly and the changed-positions printout localises
it. Reading: H is robust to every *localised* repair the evidence
names (suspects, RGI, bunny, default-tone) and fragile only to
*global* canonicalization/tone remapping — consistent with H being a
checkpoint over the raw reading rules (030/P1), not over a normalized
form. If a canonical variant nonetheless produced a hit, that reading
inverts: normalization first, H as artefact.

## Verdict (CI-pending)

Expected: `hits=0`, exit 0 — closing the sel9/mirror/walk/lengths/
arm-window exact families not only on the raw transcription but on
its canonical collapses, its named-suspect repairs, and its
tone-deficit policy extremes, with H surviving exactly the localised
repairs. That would leave transcription error as an explanation only
in forms this seat does not cover: wrong glyph *identities* outside
the suspect set (024 could not validate identities), ≥2 sel9 errors
under assemblies beyond 022's, or per-row tone errors at specific
non-sel9 positions feeding a non-window extraction. A `HIT` line
names role/family/variant for private owner reconstruction; the
scalar is never printed.

## Next step

If negative, stop repairing by policy: the remaining error-robustness
question is row-level truth, which needs template matching against a
rendered Emoji 17 set at seat 024's frozen geometry (its own next
step), not more deterministic variants. Re-run this seat unchanged if
that ever revises rows — the variant/family accounting makes the
delta readable at a glance. If the census delta vs seat 005 is
nonzero, reconcile CSV-vs-notation reconstruction first; every
downstream seat inherits whichever is wrong.

Keyword-kwarg trap grep (`pass=`, `from=`, `class=`, `global=`,
`import=`, `return=`): checked clean before handoff (see seat report).
No f-strings, no base64 in `run.py`.
