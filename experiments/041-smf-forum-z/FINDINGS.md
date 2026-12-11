# Seat 041 — SMF/forum byte reconstruction for `z`

Status: **designed, CI-pending.** No local execution was performed
(CI-only law; write + grep only). Counts below are exact by
construction; the verdict becomes final only when CI prints it on the
integrating commit. A hit prints `HIT` + family/description/count and
the recovered text (publishable) — never a scalar, never a WIF.

Labels: **[PROVEN]** CI-checked in this repo or arithmetic ·
**[CLAIM]** author/community statement · **[INFERENCE]** follows from
labelled premises.

## Hypothesis

Seat 040's Batch 05 ranking #1. The exact signed bytes are still
unrecovered after >54k dead variants (8,192 segment layouts; seat 006
layout/separator/digest; seat 011 source-faithful forms; seat 012
digest×layout; seat 025 word substitutions) **[PROVEN, ANALYSIS.md]**,
while the community claim is that the corrected signature over the
complete OP text recovers `02425afd…6650eb` **[CLAIM]**. The dead
searches varied the *displayed paragraph* one axis at a time. This
seat models the Bitcointalk (SMF) pipeline itself — author-typed →
`htmlspecialchars(ENT_QUOTES)` + `preparsecode` (stored) → `parse_bbc`
+ smiley substitution (rendered HTML) → browser copy — and tests the
bytes each stage hides from a plain-text transcription, plus
compositions of stages. Settling `z` matters beyond itself: with
`k` from the image, `d` follows by algebra only once exact `z` is
known **[PROVEN arithmetic, seats 001/010]**.

## Method

`run.py` (deterministic, pure stdlib, no network): recovery
`Q = A − (z·r⁻¹)·G` with `A = r⁻¹·s·R` precomputed once (recid 0 from
header 39), fixed-base 5-bit window multiplier over `G` (Jacobian,
x compared in Jacobian form, parity on x-match only), as proven in
seats 012/025. Byte-level candidates use the standard signed-message
digest over raw bytes. Dedup by `z`, seeded with the six dead prime
layouts (online space/LF/double-LF × trailing LF), so seeded checks
are skipped and counted, never re-tested. KATs gate the verdict:
byte-`z` = `oracle.message_z` on UTF-8, window multiplier vs
`oracle.mul_jac` (5 scalars incl. 0 and `n−1`), Jacobian hit test on
the target point and its parity flip, first 32 checks cross-checked
against the slow oracle path. Any `KAT-FAILURE` / `kat_bad>0` /
`cross_bad>0` invalidates the run.

Prime base = transcription with the evidenced blank line after
`online` (`online\n\npayments`, seat 006) **[CLAIM — rendered OP]**;
150 space-separated tokens, 6 sentence `. ` sites, 5 comma sites,
7 hyphen sites, 12 tokens of length ≥10 **[PROVEN by inspection of
`oracle.SIGNED_TEXT`]**.

## Families (generated counts, exact by construction)

| Family | Pipeline stage modelled | Generated |
|---|---|---:|
| `a_smiley_insert` | 16 SMF smiley codes (`:)`, `;D`, `???`, `::)`, `8)`, …) as a separate token at each of 151 gaps in the prime base — rendered as images, dropped by transcription | 2,416 |
| `a_smiley_glued` | 8 codes glued to each of 150 tokens | 1,200 |
| `a_symbol_gap` | 8 unicode emoji / `₿` / `[btc]` / `BTC` at 12 segment gaps | 96 |
| `a_btc_form` | `[btc]`/`₿` replacing or flanking `Bitcoin`, 6 forms × 2 layouts | 12 |
| `b_bbcode_word` | invisible BBCode pair (`b/i/u/s/tt/pre/sup/sub`) around each single token — seat 011 wrapped only the whole body | 1,200 |
| `b_bbcode_segment` | 20 tag forms (incl. `color=`, `size=`, `font=`, `glow=`, `shadow=`, `nobbc`, alignment) around each of 11 segments × 2 layouts | 440 |
| `b_bbcode_unbalanced` | opener-only / closer-only tag at each segment × 8 tags × 2 layouts | 352 |
| `b_bbcode_url` | `[url]` autolink wrappers on 5 likely-linkified tokens | 10 |
| `c_entity_forms` | stored/rendered entity stage: `htmlspecialchars` ENT_QUOTES, double-encoding, all-spaces `&nbsp;`/`&#32;`/`&#x20;`, punctuation entities (`.` `,` `-` `/` `=` decimal/hex, all combined), every-char and letters-only numeric entities, sentence `&nbsp;` — 18 forms × 2 layouts | 36 |
| `c_apostrophe_entity` | 7 apostrophe entity spellings in plain bytes × 2 layouts × 4 trailings (seat 011 had 5, HTML-only) | 56 |
| `c_nbsp_preserve` | double-space preservation: typed `.  ` copied as `.&nbsp; ` / NBSP forms, subsets of 6 sentence sites × 6 forms | 378 |
| `c_amp_gap` | `&` / `&amp;` / `&#38;` at 12 segment gaps | 36 |
| `d_all_spaces_unicode` | every space → one of 10 unicode spaces (NBSP, narrow, thin, figure, hair, en/em, …) × 2 layouts (seat 011: segment joins only) | 20 |
| `d_sentence_space_subsets` | unicode-space / ZWSP / word-joiner / tab / triple-space / space-before-period at subsets of 6 sentence sites × 10 forms | 630 |
| `d_comma_space_subsets` | NBSP/thin/double/ZWSP forms at subsets of 5 comma sites × 4 | 124 |
| `d_double_hyphen_subsets` | autocorrect inverse: typed `--` rendered as `-`, subsets of 7 hyphen sites | 127 |
| `d_ligature` | `fi` ligature substitution (all / first occurrence) | 2 |
| `d_invisible_affix` | BOM/ZWSP/NBSP/tab/double-space/LF/word-joiner affixes, both ends crossed (8×8−1) | 63 |
| `e_longword_every` | SMF long-word breaking: ZWSP/soft-hyphen/`<wbr>`/`&#8203;`/word-joiner every 4–20 chars inside tokens ≥10 chars | 85 |
| `e_longword_single` | one ZWSP/soft-hyphen at every interior position of the 12 long tokens (147 positions × 2) | 294 |
| `f_quote_epoch_minute` | SMF quote header, timezone offsets at 15-minute granularity (−12:00…+14:00, 105) × 2 link spellings — seat 011 swept whole hours, one spelling | 210 |
| `f_quote_spelling` | quote-parameter spellings (quoted author, reordered, `[quote=kTimesG]`, msg link) × 2 epochs × 3 suffixes | 30 |
| `f_last_edit_footer` | rendered `Last Edit: … by kTimesG` chrome (plain / `«…»`), hourly over 2026-07-29/30, with sig+img+`[hr]` | 96 |
| `f_edit_composed` | edit note × entity-escaped quotes × `[hr]` spellings × separator | 40 |
| `g_render_html` | full render simulation: escape → `[img]`/`[hr]`/`[b]`/`[i]` to HTML (4 img-tag forms) → double-space `&nbsp;` → `<br>` spellings → smiley img tag → post/quote div wrap; 5 OP templates × 3×4×3×3 | 540 |
| `g_smiley_img_gap` | smiley `<img>` tags at 12 segment gaps in plain bytes | 24 |
| `h_encodings` | same displayed text as raw bytes: UTF-8/BOM, UTF-16 LE/BE/BOM, UTF-32 LE/BE, Latin-1, CP1252, ISO-8859-15, ASCII-replace × 8 text forms (curly, NBSP joins, en-dash, smart quotes, CRLF, …) | 88 |
| `i_composed_pipeline` | stages crossed: online break (3) × apostrophe form (3) × separator form (`=`×17/`[hr]`/`<hr />`/`----`) × suffix (4) × wrap (none/`[b]`/`[quote]`) × trailing (2) | 864 |
| `j_wrap_composed` | word-wrap widths 50–100 step 5 × LF/CRLF × trailing-space-per-line × continuation indent (none/tab/2 spaces) × suffix (3) — seat 011 wrapped without these crosses | 396 |

Total generated **9,865**; unique tried ≤ that after dedup/seeding
(printed per family by CI, with `attempts_generated`,
`unique_tried`, `skipped_seen`, `cross_bad`, `x_only`, `hits`,
elapsed). One windowed recovery per unique check; bounded well under
the 45 s CI budget at seat 025's measured rate class (~18k checks).
Expected on a negative: `kat_bad=0`, `cross_bad=0`, `hits=0`, exit 0.

Residual overlap, bounded and deliberate: whole-body `[b]`/`[quote]`
wraps recur inside `i_composed_pipeline` only crossed with
separator/suffix/apostrophe choices seat 011 never combined; the
apostrophe entities recur in plain bytes (011: inside HTML only);
wrap widths recur only with indent/trailing-space/suffix crosses.
Everything else is a stage or position no prior seat generated.

Keyword-kwarg trap grep (`pass=`, `from=`, `class=`, `global=`,
`import=`, `return=`): clean (HTML class attribute built by string
concatenation). No f-strings in `run.py` (concatenation only), so no
split-f-string hazard.

## Verdict

**Pending CI** (no local execution per laws). Read the CI printout
as: KATs clean plus a `HIT family=… desc=…` line (with `HIT-TEXT`)
names the exact pipeline stage + bytes that recover the target
pubkey — that settles `z` exactly and hands it to the `k`-extraction
seats. KATs clean with `hits=0` excludes every modelled SMF stage
above (unique count as printed): the signed bytes are then not a
smiley/`[btc]`-hidden, per-word/segment-BBCode, entity-encoded,
NBSP-preserved, long-word-broken, quote/edit-chrome, render-HTML, or
re-encoded form of our transcription, nor a composition of those
stages at the crossed granularity — leaving (1) a stage outside this
model (e.g. censor-word substitution, `[code]`-block line numbering,
attachment/template chrome beyond the modelled divs), (2) ≥2
simultaneous deviations inside one stage (e.g. two smiley insertions,
tag + smiley), or (3) `z` is not a hash of post-derived text at all
(author solved for the message bytes, seats 001/010)
**[INFERENCE]**. Coordinator: record per-family `unique_tried` +
HIT/`hits=0` here after the CI run before any "not found" claim.

## Next step

If `hits=0` with KATs clean: do not widen single-stage SMF variants
further. The marginal value is (a) two-deviation crosses restricted
to the cheapest stages (smiley-at-segment-gap × per-segment tag,
12×16 × 11×8 ≈ 16.9k, prime layout) only if a future seat has spare
budget, or (b) accepting non-text `z` and closing the signed-bytes
question as unrecoverable from the post alone, putting all effort on
the `k`-from-image route where `x(k·G) mod n == r` verifies without
`z` — noting `d` extraction then still needs `z` from somewhere, so
(b) also implies asking the author for the exact signed text (seat
050's question pack). If HIT: record the recovered text here and in
ANALYSIS.md; never print or commit a hitting key.
