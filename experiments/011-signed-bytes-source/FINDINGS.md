# Seat 011 — signed-text bytes, source-faithful forms

## Hypothesis

The dead searches (8192 space/LF segment layouts, CI 48821213895; seat 006's
4864 variants) treated the signed text as the bare paragraph with joiner /
separator / headline-alone / append-alone variations. If the author signed
what was actually in the post source — or what a copy of the post yields —
the bytes include material those searches never crossed together: title,
signature line, image markup, horizontal rule, edit note, BBCode/HTML
wrappers, or line breaks at arbitrary word boundaries (author file wrapped
at some width, browser copy-paste). Source evidence fetched 2026-12-11 from
the OP (bitcointalk topic 5584952.0, msg66802369): title `Phy Challenge`;
first line ends `would allow online`, blank line, then
`payments ... no hashing. ` with a trailing space in the render; signature
on the next line **without** `=` padding, talkimg image on the same rendered
line; then a horizontal rule; then
`2026-07-30 edit: fixed BACKSPACE cat incident (missing "J" character)`.
The agntn record says the signature "signs the whole text above it" and the
`=` is padding "the post leaves off" (community claim, labelled). A
2026-06-29 Wayback capture of the thread exists (pre-edit era); direct fetch
returned HTTP 403 on 2026-12-11 and was not retried, so pre-edit forms are
reconstructed from in-thread quotes (signature without `J`, no edit note).

## Method

`run.py`: deterministic, pure stdlib, no network. Recovery via the Jacobian
trick (precompute `r^-1*s*R` once, one `mul_jac` per unique `z`, dedup by
`z`). Every candidate is a deterministic generator over the evidenced OP
blocks. HIT prints family + description + count only; no scalar is printed.
Generated counts below are exact by construction; the script prints
`generated` and `unique_tried` per family in CI (dedup can only lower
unique). No local execution per laws; syntax checked by parse + grep only
(keyword-kwarg grep clean except `class=` inside an intentional HTML string
literal; all f-strings single-line).

## Families searched (generated counts)

| Family | Dimension | Generated |
|---|---|---:|
| `a_op_block` | title (none/`\n`/`\n\n`/space) × online break (space/`\n`/`\n\n`) × sig (no-`=`, `=`, first-posted) × img (none, `[img]png[/img]`, bare png, page URL, `[url][img]`) × tail (none, `[hr]`+edit, `---`+edit) × block sep (`\n`,`\n\n`,` \n`) × trailing (`""`,`\n`) | 3240 |
| `b_bbcode` | `[quote]`/`[code]`/`[b]`/`[i]`/`[center]`/`[size]`/`[font]` wraps, sig in `[code]`, centered/sized `[img]`, `[hr]`/`[hr /]`/`----`, bold/sized title, `[url]` forms × online space/`\n\n` × trailing | 186 |
| `b_quote_header` | SMF `[quote author=kTimesG link=topic=5584952.msg66802369#msg66802369 date=EPOCH]` with epoch for 2026-06-05 19:15:46 at UTC offsets −12..+14 × online × suffix (none, first-posted sig+img, sig) | 162 |
| `b_copy_header` | rendered quote/copy header lines (author/date/title) × joiner × suffix | 48 |
| `c_html` | SMF HTML: `<br />`/`<br>`/`<br/>` × apostrophe entity (`'`, `&#039;`, `&#39;`, `&apos;`, `&rsquo;`) × online 1–2 breaks × suffix (sig/img tag/hr/edit forms) × `<div class="post">` wrap × trailing | 1080 |
| `d_wrap` | word-wrap at widths 40–120 × LF/CRLF × trailing | 486 |
| `d_wrap_online_blank` | blank line after `online` preserved, remainder wrapped, widths 40–120 × LF/CRLF | 162 |
| `d_wrap_trailing_spaces` | wrapped, trailing space on every line | 162 |
| `d_wrap_sig` / `d_wrap_title` | wrapped (widths 40–120 step 2) + sig line / title line | 82 + 82 |
| `d_wrap_indent` | wrapped with continuation indent (2/4 spaces, tab) at widths 60/72/80/100 | 12 |
| `e_single_break` | one break substituted at **any** of the 150 word boundaries: `\n`,`\n\n`,` \n`,`\n `,`\r\n`,`\r\n\r\n`,tab,double-space,NBSP,ZWSP (segment-join pure-LF and seat-006 online forms skipped as already dead) | 1486 |
| `e_space_deleted` | one space deleted at any boundary (backspace class) | 150 |
| `e_single_break_online_blank` | one extra `\n`/`\n\n` at any boundary, blank line after `online` also present | 298 |
| `f_dash_subsets` | en/em/minus dash substituted at any subset of the 7 hyphen sites (peer-to-peer, phylo-based, proof-of-equivalence ×2) × online | 762 |
| `f_apostrophe_cross` | curly/modifier/backtick apostrophe × online × suffix | 32 |
| `f_date_cross` | 6 date formats × online × suffix | 48 |
| `f_nbsp_joins` | NBSP/narrow-NBSP/thin-space segment joins × suffix | 12 |
| `g_edit_note` | 8 edit-note text forms (quote chars, period, `[i]`/`[size]` wrap) × online × sep × hr form × trailing, sig+img present | 432 |
| `g_pre_edit` | pre-edit OP (first-posted sig + img, no rule/edit) × title × online × sep × img form | 108 |
| `g_archive_head` | Wayback-capture URL headed copies (labelled weak) | 8 |
| `h_line_artifacts` | per-line trailing/leading spaces, tab indent, CRLF conversion on 5 prime OP templates × trailing | 140 |

Total generated: **9178** (unique after `z` dedup printed by the script).

## Verdict

**Pending CI** (no local execution per laws). A `HIT family=... desc=...`
line names the exact source form; absence means the signed bytes are none
of these source-faithful forms. Coordinator: record per-family
`unique_tried` + HIT/hits=0 here after the CI run before any "not found"
claim.

## Next

If hits=0: the remaining byte-level explanations are (1) a word-level
transcription difference (single-word substitutions at swapped phrases,
seat 006's ranked item 4), (2) two simultaneous deviations (e.g. wrap width
× suffix block, or single break × title), or (3) the community "complete
text, no trailing newline, verifies" claim rests on a text variant outside
both seat 006 and this seat — in which case exact `z` may be unrecoverable
from the post alone and effort belongs on the `k`-from-image route, where
`x(k*G) mod n == r` verifies without `z`.
