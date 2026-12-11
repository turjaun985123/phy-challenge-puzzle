# Seat 114 (Batch 12) — Second transcription fetch and diff

Status: **designed, CI-pending.** No local execution of `run.py`
was performed (CI-only law). Counts are exact by construction or
read off the cited source; CI prints the authoritative census.
A hit prints `HIT` + family + role only — never the scalar,
never a WIF.

Labels: **[PROVEN]** fetched/read verbatim this seat or
arithmetic · **[CLAIM]** author/community statement ·
**[INFERENCE]** follows from labelled premises.

## Source outcome: obtained, but same author

Seat 091 recorded SecretAdmirere (replies 116–119, 2026-12-04)
claiming colours updated to ~99% and data uploaded to
https://github.com/SecretAdmirere/kTimesG-PhyChallenge
**[CLAIM, via 091]**. This seat fetched it 2026-12-12:

- Repo page as page text **[PROVEN]**: public, default branch
  `main`, 1 commit
  `21f3014a79e79b84914227913c7b0da065aff97c`, created
  2026-12-04, root files include `Final_Emoji_Identified.csv`
  plus overlay PNGs and a `draw_overlay.py` (not run, not
  reproduced).
- `Final_Emoji_Identified.csv` read as plain text **[PROVEN]**:
  520 lines, sha256
  `d4b119061519b51f81c651b4b1fc20c6ba6762b92e45640e9da7c91a673f40c9`.
  Structure: `order_mode,1 · in-out A B` header, then 256 rows
  (`position,draw_order,pair_n,side,unicode,glyph,name,
  relabelled,hidden,paired_with`), then `PAIRS (0)` and
  `UNPAIRED (256)` sections repeating the same 256 rows.
  Every `relabelled`/`hidden` flag is 0 and `paired_with` is
  empty throughout: **the upload carries no pairing data**,
  despite the 180°-pairing claim seat 091 recorded, and only
  order 1 (in-out A,B) is tabulated.
- **No data file is committed in this directory.** The fetch
  result was flagged by an execution-risk check, which bars
  copying its files into a repository; only the 10 verified
  diff rows are embedded in `run.py`, transcribed from plain
  reading, with the URL, commit and sha256 above so the
  integrator can re-fetch and confirm byte-for-byte before
  relying on them. If the owner approves copying the CSV in,
  it should land beside `run.py` with this citation.

**Independence verdict, plainly:** this is not an independent
second transcription. SecretAdmirere is the author of the
original post our seat-002 CSV was extracted from (seat 062),
so the single-author conditional on every exact-form death
**stands**. What changed is that we now hold the author's own
revised table (~99% colours **[CLAIM]** vs the 97% **[CLAIM]**
seat 062 recorded for the original), and its disagreements
with our CSV are exactly enumerable.

## Row-by-row diff vs `experiments/002-emoji-transcription/transcription.csv`

Compared position by position (1–256) on side/arm, glyph and
codepoint sequence **[PROVEN, plain reading]**:

- **246/256 rows identical** in side, glyph and codepoints.
  Side agrees at all 256 positions (odd = A, even = B in both).
- **10 rows differ**, in three classes:

| Pos | Side | Class | Ours → theirs |
|---:|---|---|---|
| 9 | A | tone + pair truncation | second bunny-ears tone dark (`.5.R`, 1F3FF) → medium-dark (`.4.R`, 1F3FE); final `200D 1F430` dropped |
| 30 | B | FE0F convention | `26F9 1F3FB 200D 2640 FE0F` → FE0F also after the tone |
| 52 | B | pair truncation | final `200D 1F430` dropped; glyph/tones unchanged |
| 78 | B | FE0F convention | `26F9 1F3FC` → `26F9 1F3FC FE0F` |
| 171 | A | FE0F convention, **sel9** | `2639 FE0F` (seat-002 fe0f-standard) → `2639` |
| 187 | A | tone | levitating suit dark (`.5`, 1F3FF) → medium-dark (`.4`, 1F3FE) |
| 243 | A | FE0F convention | `1F441 FE0F` → `1F441` |
| 244 | B | pair truncation | final `200D 1F430` dropped; glyph/tones unchanged |
| 251 | A | tone | ninja medium-light (`.2`, 1F3FC) → default, no tone (the ninja aside of seat 091) |
| 255 | A | tone | mechanic dark (`.5`, 1F3FF) → medium-dark (`.4`, 1F3FE) |

- Name-only differences (codepoints identical, not oracle-fed):
  rows 30 and 129, where their `name` repeats the glyph
  notation (`u26F9.1.W`, `u1F3CB.0.M`) instead of a name.
- Split: arm A diffs 6 (9, 171, 187, 243, 251, 255), arm B
  diffs 4 (30, 52, 78, 244). Glyph-string diffs are exactly
  the 4 tone rows (9, 187, 251, 255).
- The three pair-truncation rows are exactly the known non-RGI
  rows 9/52/244: the author's own table ends those sequences
  after the second person's skin tone, so the final bunny-ears
  component in our CSV is our reconstruction, not his data.
  That resolves the *form* question for those rows in his
  notation; it does not prove the pixel truth.
- **sel9:** exactly one sel9 row differs — 171, FE0F omission
  only. No tone update touches sel9. Under their raw unicode
  the sel9 low-byte body is 31 bytes and is not H; under our
  fe0f-standard convention it is the proven 32-byte H body.
  **[INFERENCE]** The H reproduction therefore depends on the
  FE0F-standardisation seat 002 applied, which is consistent
  with the author's generator emitting standard emoji sequences
  (2639 FE0F is the RGI frowning face) while his identification
  table records the bare codepoint. The tone revisions, by
  contrast, leave the checkpoint untouched — sel9/arm-A colour
  readings survived the author's own ~99% revision unchanged,
  which weakly strengthens (same author, so only weakly) the
  sel9-clean result of seat 059.

## Bounded core re-run (only verified diffs feed it)

`run.py` anchors the proven core (header 39; `s` bytes
`5b890b292ba1abd9b1` all odd/distinct; sel9 positions, all arm
A, low bytes == H body, H on-curve; arms 128/128;
`mul_jac(1)` = generator; R/Q points for the c role), asserts
every embedded "ours" diff side matches the seat-002 CSV
exactly (a transcription slip in this seat fails CI rather
than testing a wrong variant), and asserts the diff census
shape (10 rows; classes tone+pair 1, tone 3, fe0f 4, pair 2;
sel9 diff exactly [171]).

Four variant tables, built from our CSV by applying verified
diffs only:

| Variant | Rows applied | sel9 body |
|---|---|---|
| `v1_tone` | 9, 187, 251, 255 | 32 bytes, == H (asserted) |
| `v2_tone_fe0f` | v1 + 30, 78, 171, 243 | 31 bytes, != H (asserted) |
| `v3_tone_pair` | v1 + 52, 244 (9 already in) | 32 bytes, == H (asserted) |
| `v4_all_diffs` | all 10 | 31 bytes, != H (asserted) |

Per variant, candidates are exactly the core forms a diff can
change: sel9 low-byte assemblies (ascending and s-byte order,
forward/reversed, first/last 32 or zero-padded; ≤8 checks),
plus every 32-byte low-byte window in both byte orders that
covers at least one changed row, over first-codepoint streams
(full/armA/armB) and the all-codepoint full stream. Windows
covering no changed row are byte-identical to baseline forms
already dead (seat 013 contiguous windows and kin) and are not
re-generated — that is the bound that keeps this a diff re-run
rather than a re-grind. Each unique candidate is checked as
`k` (`x(kG) mod n == r`), `d` (compressed `kG` == target) and
`c` (`c*R == Q`), 2 multiplications per unique, asserted.

Counts: generated ≤ 12,000 asserted in code (construction
bound per variant: ≤8 sel9 + ≤2×(225+97+97) first-cp windows
+ ≤2× all-cp covering windows, the covering restriction making
the real total far smaller; CI prints exact generated/unique/
hits per family). Expected: `hits=0`, exit 0.

Traps and honest limits:

- **Same author.** A negative closes core forms under the
  author's revised table; it does not confirm the table
  against the pixels. Coherent identity/tone error by
  SecretAdmirere remains invisible to this seat, exactly as
  seat 062 stated. Image-side evidence (seat 113 adjudication,
  templates) is still the only route that breaks that.
- **Diff-table provenance.** Their side of each diff is
  transcribed from plain reading under the execution-risk
  restriction above; the "ours" side is CI-asserted against
  the CSV, theirs is not machine-checked in-repo until the
  integrator re-fetches the cited commit/sha256 or the owner
  approves committing the file. A slip on their side would
  test a wrong variant row, bounded to that row's windows.
- **FE0F/pair variants are convention tests**, not colour
  claims: V2/V4 deliberately break the H body at 171 to price
  the convention; a hit there would indict the fe0f-standard
  assumption, a negative merely leaves it standing.
- **Scope of a negative:** core low-byte forms under these
  four tables only. It does not re-open or re-close any named
  stream family beyond the windows a diff actually changes.

Keyword-kwarg trap grep over `run.py` and this file: clean
(verified by grep before delivery). No f-strings in `run.py`.

## Next step

Integrator: re-fetch the cited commit, confirm sha256 and the
10 diff rows (or get the owner's word to commit the CSV beside
`run.py`), run CI, paste the `diff`/`variant=`/`family=`/
summary lines here. If hits=0 as expected: update ANALYSIS.md
— second transcription obtained but same-author; 246/256
identical; 4 tone revisions (9/187/251/255), none at sel9;
non-RGI rows' final component is our reconstruction, not
author data; single-author conditional stands, image-side
seat 113 remains the breaker. Do not cite this seat as
independent transcription confirmation.
