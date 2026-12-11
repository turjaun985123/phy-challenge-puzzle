# Seat 106 — Template data derivation + seat-081 rerun contract: findings

Status: **designed, CI-pending, expected honest gate failure.**
No local execution was performed (CI-only law; reading/grep and
web text research only). No templates were faked, no bulk assets
downloaded, seat 081 untouched. Counts below are exact by
construction or proven repo facts; CI prints the authoritative
manifest numbers. This seat generates no oracle candidates.

## Hypothesis

Seat 081's rendered-template gate is invalid for exactly one
reason: `templates.json` is empty (status
`empty_no_rendered_reference_set_supplied` at HEAD `d2e857e`).
If a pinned, licensed rendered set can be identified and the
derivation + rerun contract made exact enough that an integrator
with execution rights can populate that one data file without
any judgement calls that could bias the result, then seat 081
unchanged becomes the real transcription ground-truth test.
If derivation cannot be done under this seat's constraints
(no local execution, no unlicensed bulk copying), the honest
deliverable is a CI validator of the contract/gate state plus
exact unblock steps — not bitmaps.

## Pinned source identification (web research, text only, 2026-12-12)

| Source | Pin | Assets | Licence | Constraint |
|---|---|---|---|---|
| Twemoji `jdecked/twemoji` | tag `v17.0.3` (Emoji 17.0) | `assets/72x72/<lowercase-hex-cps-joined-by-dash>.png` | graphics **CC BY 4.0** (attribution required), code MIT | RGI sequences only — rows 9/52/244 have no asset by construction |
| Noto Emoji `googlefonts/noto-emoji` | release line `2.057` (2026-11-09) | `png/128/emoji_u<lowercase-hex-cps-joined-by-underscore>.png` (128×128) | fonts **SIL OFL 1.1**; tools and most image resources **Apache-2.0** | licence split must be recorded per asset class; FE0F filename handling must be confirmed per file in the pinned tree |

Neither pin may be replaced by `latest`: a floating source
makes the gate verdict non-reproducible. The author's actual
font remains unproven, so either set must still pass seat 081's
anchor gates G2–G5; font mismatch failing the gate is a
legitimate outcome, not a bug to tune away.

## Why no templates ship from this seat (infeasibility, stated plainly)

- Deriving 240–1024 templates means downloading, decoding,
  alpha-thresholding and downsampling that many rendered PNGs
  and validating the derivation — execution this seat is
  forbidden (CI is the only judge; no local execution).
- CI (`.github/workflows`) is checkout plus pure-stdlib Python
  with no fetch step; `run.py` must be deterministic and cannot
  download a glyph set at run time.
- Committing bulk upstream PNGs into the repo is unnecessary
  (only the derived 16×16 bitmaps belong in `templates.json`)
  and, for Twemoji, would require the CC BY 4.0 attribution to
  travel with them; derived bitmaps must carry that attribution
  and licence note in the file regardless.
- Embedding bitmaps that were not actually derived would be
  fabrication, worse than an honest invalid gate.

## Method (`run.py`, CI only, pure stdlib, deterministic, bounded)

1. **Geometry/provenance anchors (asserted):** `puzzle.png`
   PNG signature + IHDR 2048×2048, sha256 equal to
   `data/puzzle.json`, `emoji_count_claim` 256; header 39;
   `s` 9 bytes all odd/distinct; sorted s-bytes = sel9
   (11, 41, 43, 91, 137, 161, 171, 177, 217); sel9 low-byte
   body == H and on-curve; `mul_jac(1)` = generator; arms
   128/128; sel9 all arm A; `r + N >= P`; source anchors
   agree 16/16; template anchors 13; suspects 7. (Filled-cell
   geometry remains seat 081's half of the same CI run; this
   seat does not duplicate its ~8,640-evaluation pipeline.)
2. **Template schema validation:** seat 081's `templates.json`
   format pinned to `seat081-templates-v1`; every entry checked
   under seat 081's exact acceptance rules (cps 1–16 in range,
   `bits_hex` exactly 64 hex chars, aspect in (0.05, 20)).
   Unlike seat 081, which counts and excludes bad entries,
   this seat **asserts invalid = 0 and duplicates = 0**: a
   populated file with malformed entries is a derivation bug
   and must fail loudly. Contract-token presence
   (`alpha >= 128`, `0.12`, `64`, `FE0F`, `16x16`), CC BY 4.0
   attribution presence, and per-entry `source_file` /
   `source_sha256` provenance coverage are counted and printed.
3. **Coverage accounting:** distinct row sequences, distinct
   T2 tier keys, own-template coverage of rows / 13 template
   anchors / sel9 / non-RGI rows, and the **distractor
   shortfall**: seat 081's G0 requires 240–1024 distinct
   templates, so if distinct row sequences < 240 a row-only
   universe cannot pass G0 — distractor RGI templates beyond
   the 256 rows are mandatory, with the selection rule
   pre-registered in provenance before any match is seen.
   (CI prints the exact distinct/shortfall numbers; they are
   not asserted here because they were not executed locally.)
4. **Derivation manifest arithmetic:** Twemoji filename
   (strip FE0F/FE0E iff no ZWJ, keep FE0F with ZWJ) and
   candidate Noto filename for every distinct row sequence;
   filename-collision counts; ZWJ / FE0F / skin-tone /
   multi-codepoint census; exact expected filenames printed
   for the 13 template anchors and the 3 non-RGI rows.
   Synthetic filename/tier self-tests assert the naming
   contract (e.g. `2764 FE0F -> 2764.png`,
   `1F468 200D 2708 FE0F -> 1f468-200d-2708-fe0f.png`,
   `1F600 -> emoji_u1f600.png`); synthetic only, no glyph claim.
5. **Verdict:** coverage reasons printed in seat 081's own
   vocabulary (`coverage_templates_<n>_outside_240_1024`,
   `anchor_coverage_<n>_of_13`); exact unblock steps printed;
   `glyph_claims=0`, `generated=0`, `unique=0`, `hits=0`
   always. If a future populated file satisfies coverage, the
   verdict flips to `coverage_satisfied` and seat 081 —
   unchanged, thresholds unlowered — decides G1–G5.

## Counts (by construction; CI prints authoritative numbers)

| Quantity | Value |
|---|---:|
| Rows / arms | 256 / 128+128 |
| Source anchors / template anchors / non-RGI / suspects | 16 / 13 / 3 / 7 |
| Templates at HEAD `d2e857e` | 0 (empty, contract only) |
| G0 coverage window | 240–1024 distinct valid templates |
| Anchor filenames printed | 16 (13 anchors + 3 non-RGI) |
| Pinned candidate sources | 2 (Twemoji v17.0.3, Noto 2.057) |
| Oracle candidates generated | 0 |
| Expected this run | `GATE invalid`, glyph_claims=0, hits=0, exit 0 |

Runtime is bounded by 256 rows and ≤1024 template entries plus
one sha256 of `puzzle.png` — negligible against the seat budget;
elapsed is printed. No f-strings in `run.py`; keyword-kwarg trap
grep clean (verified by grep before delivery).

## Verdict (expected, CI-pending)

**Expected outcome: `GATE invalid`** with reasons
`coverage_templates_0_outside_240_1024` and
`anchor_coverage_0_of_13`, while every anchor, schema and
manifest check passes. That verdict means exactly this:
**template data was not derivable under this seat's constraints;
the pinned sources and the derivation/rerun contract are now
exact; the transcription question remains open** and conditional
on the single community transcription, as seat 081 stated. It
is not evidence for or against any row's identity.

## Next step (exact unblock, owned outside this seat)

1. Integrator with execution rights fetches **one** pinned
   source (Twemoji tag `v17.0.3` `assets/72x72/`, or
   Noto Emoji release `2.057` `png/128/`); never `latest`;
   records tag/commit and licence attribution in
   `templates.json` provenance.
2. Candidate universe = every distinct row sequence plus
   pre-registered distractor RGI sequences totalling
   240–1024 distinct templates (row-only shortfall printed by
   CI); selection rule written in provenance **before** any
   match result is seen.
3. Derive per contract: ink = alpha ≥ 128; ink bbox; 16×16
   bins set iff bin count / capacity > 0.12 with
   capacity = (bbox_w/16)·(bbox_h/16); `bits_hex` exactly 64
   lowercase hex chars, bit k = by·16+bx; `aspect` =
   bbox_w/bbox_h; `cps` exact. Log every missing filename
   (non-RGI 9/52/244 expected missing in RGI sets); never
   substitute silently; record `source_file` and
   `source_sha256` per entry.
4. Commit **only** the populated
   `experiments/081-rendered-template-ground-truth/templates.json`
   as data (derivation script itself in a new seat for
   reproducibility); do not edit seat 081 `run.py`, do not
   lower any threshold.
5. Push; CI reruns seat 081 (G0–G5) and seat 106
   (schema/coverage); paste the `GEOMETRY` / `CELLS` /
   `anchor_match` / `GATE` / `SUMMARY` lines into seat 081's
   FINDINGS. Gate failure with templates populated means a
   different rendered set under a new pre-registered seat —
   not tuned thresholds. Until that data exists, spend no
   further seat budget on descriptors (024), analytic fonts
   (036) or internal censuses (059): none can see coherent
   identity error, which is the open question.
