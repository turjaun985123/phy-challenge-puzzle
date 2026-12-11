# Seat 067 — `z` via raw SMF views and archive captures

Status: **designed, CI-pending.** No local execution was performed
(CI-only law; write + grep only). Counts below are exact by
construction; the verdict becomes final only when CI prints it on
the integrating commit. A hit prints `HIT` + family/description/
count and the recovered text (publishable) — never a scalar, never
a WIF.

Labels: **[PROVEN]** CI-checked in this repo or arithmetic ·
**[CLAIM]** author/community statement · **[INFERENCE]** follows
from labelled premises · **[RECON]** reconstructed byte shape, not
observed bytes.

## Hypothesis

Batch 07 ranking #7 (seat 060). Exact signed bytes are still
unrecovered after >64k dead variants **[PROVEN, ANALYSIS.md]**:
segment layouts (8,192), seat 006, seat 011 source-faithful OP
blocks (9,178 generated, incl. only 8 archive-headed copies), seat
012 digest×layout, seat 025 word substitutions, seat 041 SMF
rendering-pipeline simulation (10,013 generated). Those seats
modelled the *displayed paragraph* and the *render pipeline*. This
seat models the *documents SMF serves through its alternate raw
views* and the *documents archive services serve for a capture* —
byte shapes with chrome (doctype, head, navigation, feed channel,
toolbar, banner, saved-page comment) that no prior seat generated
as whole documents. Settling `z` matters independently of every
`k`-side lane: with `k` from the image, `d` follows by algebra
only once exact `z` is known **[PROVEN arithmetic, seats 001/010]**.

## Evidence for the view shapes (web search, 2026-12-11)

- Print view exists on Bitcointalk and is linked as
  `?action=printpage;topic=<id>.0` in SMF's display template
  (https://www.simplemachines.org/community/index.php?topic=518545.0;prev_next=next);
  Printpage is a distinct SMF template (print_above / main /
  print_below)
  (https://wiki.simplemachines.org/smf/Templates_-_Is_there_a_list_of_templates).
  A search extract of a Bitcointalk print page shows the header
  shape modelled here: "Print Page - <title>", "Bitcoin Forum",
  breadcrumb, "Topic started by: <author> on <date>", then per
  post "Title: … Post by: … on …" with `---` separators
  (https://bitcointalk.org/index.php?action=printpage;topic=5332416.0).
- Wireless views are reached by appending `;wap`, `;wap2` or
  `;imode` to a topic URL, and posts there are **not** run through
  BBCode/smiley parsing
  (https://www.simplemachines.org/community/index.php?topic=376859.0;prev_next=prev),
  so `[img]`/`[hr]` stay literal; the WAP display template also
  strips rendered tags in one variant
  (https://www.simplemachines.org/community/index.php?topic=20964.msg212554).
  Both forms are modelled.
- All SMF XML output goes through the `.xml` action; `;type=rss`,
  `;type=rss2`, `;type=rdf`, `;type=atom` select the feed format,
  with sub-actions recent/news/members
  (https://www.simplemachines.org/community/index.php?topic=570955.0,
  https://www.simplemachines.org/community/index.php?topic=328245.0;prev_next=next).
  There is no per-topic feed, so the OP would appear as one item
  among recent posts — modelled as a single-item document, a
  labelled simplification **[RECON]**.
- Wayback capture URLs are `web.archive.org/web/<14-digit
  datetime>[modifier]/<original URL>`; modifiers include `id_`
  (identity, no alteration), `if_`/`fw_` (no toolbar), `im_`,
  `js_`, `cs_`; the default form rewrites URLs and injects a
  navigational toolbar
  (https://en.wikipedia.org/wiki/Wikipedia:Using_the_Wayback_Machine).
- A June 29, 2026 capture of this thread is recorded in seat 011
  and in the agntn record ("a June 29 capture as confirmation")
  (https://puzzles.agntn.dev/collections/phy). Web search for this
  seat found **no archive URL** for that capture, and seat 011's
  direct fetch returned HTTP 403 and was not retried. Capture
  timestamps/hosts below are therefore a reconstruction grid
  **[RECON]**, not claimed capture times. The board breadcrumb of
  the OP is likewise not in evidence here, so header variants use
  forum/title/topic-started lines only and never invent a board
  name.

## Method

`run.py` (deterministic, pure stdlib, no network): recovery
`Q = A − (z·r⁻¹)·G` with `A = r⁻¹·s·R` precomputed once (recid 0
from header 39), fixed-base 5-bit window multiplier over `G`
(Jacobian, x compared in Jacobian form, parity on x-match only),
as proven in seats 012/025/041. Dedup by `z`, seeded with the six
dead prime layouts (online space/LF/double-LF × trailing LF), so
seeded forms (e.g. the bare quotefast body) are skipped and
counted, never re-tested. KATs gate the verdict: byte-`z` equals
`oracle.message_z` on UTF-8, window multiplier vs
`oracle.mul_jac` (5 scalars incl. 0 and `n−1`), Jacobian hit test
on the target point and its parity flip, header/recid, first 32
checks cross-checked against the slow oracle path. Any
`KAT-FAILURE` / `kat_bad>0` / `cross_bad>0` invalidates the run.
List-length asserts pin every family product; the total generated
count is asserted in code.

Body forms carried by the views: 6 plain OP forms (prime
`online\n\n` layout, single-space base, pre-edit first-posted
signature + `[img]`, post-edit signature-without-`=` + `[img]` +
`[hr]` + edit note with the evidenced trailing space, bare image
URL, corrected signature with `=`), 4 rendered-HTML forms
(`<br />`/`<br>` breaks, image tag with/without the `bbc_img`
class attribute, link-wrapped image, `<hr />`, entity-escaped
apostrophe/edit quotes), 4 wireless forms (literal BBCode pre/post
edit, tag-stripped with gaps, parsed HTML).

## Families (generated counts, exact by construction)

| Family | Raw view modelled | Generated |
|---|---|---:|
| `a_printpage_html` | Printpage document: doctype/head (3) × title tag (2) × header block (3) × HTML body (4) × footer (3) × LF/CRLF (2) | 432 |
| `b_printpage_text` | Browser copy of print view: header shape (4) × date format (4) × plain body (6) × separator (3) × footer (3) | 864 |
| `c_wap2` | WAP2 XHTML-mobile document: head (3) × nav (3) × wireless body (4) × footer links (3) × trailing LF (2) | 216 |
| `d_wap_imode` | WAP 1.1 WML card + iMode: protocol (2) × head (2) × wireless body (3) × footer (3) | 36 |
| `e_rss_xml` | Feed document: type rss/rss2/rdf/atom/SMF-XML (5) × channel (3) × payload encoding CDATA/escaped × HTML/plain (4) × item meta (3) | 180 |
| `f_rss_truncated` | Length-capped feed description: cap 100/255/500/1000 (4) × ellipsis tail (3) × plain body (4) × rss2/atom wrap (2) | 96 |
| `g_raw_topic_html` | Raw topic page skeleton: head (3) × post chrome div/td/anchor/msg-id forms (6) × HTML body (4) × footer (2) | 144 |
| `h_wayback` | Wayback capture: stamp grid (6) × modifier none/`id_`/`if_`/`fw_` (4) × original-URL form (4) × toolbar none/injected/rewritten-URLs (3) × captured doc print/topic (2); identity (no-toolbar) form generated once per doc, not per grid cell: 384 + 2 | 386 |
| `i_archive_today` | archive.today capture: host ph/today/is (3) × path newest/date/wip forms (4) × banner (2) × doc (2); bannerless form once per doc: 24 + 2 | 26 |
| `j_url_headed` | Raw-view URL line + body: 12 URL forms (topic, msg anchor, printpage ×2, wap2, wap, imode, rss, rss2, atom, Wayback, archive.ph) × joiner (3) × plain body (4) × trailing LF (2) | 288 |
| `k_saved_page` | Browser saved page: saved-from comment (3 URLs × 2 docs) + view-source headed (3 × 2) + MHTML multipart (3 boundaries × 2 docs) | 18 |
| `l_quote_raw` | Quote raw forms: post textarea chrome (3) × plain body (4) × entity-escaped or not (2) = 24, quotefast bare BBCode body (6), XML quote wrapper (2 × 4) | 38 |
| `m_ssi_sendtopic` | SSI recent-posts wrappers (3 × 4) + send-topic email headers (3 × 4) | 24 |

Total generated **2,748** (asserted in code); unique tried ≤ that
after dedup/seeding (printed per family by CI, with
`variants_generated`, `variants_unique`, `skipped_seen`,
`cross_bad`, `x_only`, `hits`, elapsed). One windowed recovery
per unique check; bounded well under the 45 s CI budget at seat
041's measured rate class (~10k checks). Expected on a negative:
`kat_bad=0`, `cross_bad=0`, `hits=0`, exit 0.

Residual overlap, bounded and deliberate: whole-body HTML/div
forms recur only inside whole raw-view documents with chrome seat
011/041 never generated; URL-headed copies extend seat 011's 8
archive-headed forms to the 12 raw-view URLs crossed with
joiner/body/trailing; quotefast bare bodies include two seeded
dead layouts, skipped by dedup and counted. The printpage/wap2/
feed documents contain the OP only: a whole-thread printpage or
multi-item feed also carries replies/other posts whose bytes are
not reconstructed here — that is a named residual, not coverage.

Keyword-kwarg trap grep over `run.py` and this file: clean
(verified by grep before delivery; the HTML class attribute is
built by string concatenation). No f-strings in `run.py`, so no
split-f-string hazard.

## Verdict

**Pending CI** (no local execution per laws). Read the CI printout
as: KATs clean plus a `HIT family=… desc=…` line (with `HIT-TEXT`)
names the exact raw-view/capture document that recovers the target
pubkey — that settles `z` exactly and hands it to the
`k`-extraction seats. KATs clean with `hits=0` excludes every
modelled raw-view and capture document above (unique count as
printed): the signed bytes are then not a printpage, wireless,
feed, raw-topic, quote/SSI/send-topic, saved-page, Wayback or
archive.today form of our transcription at the modelled chrome
granularity — leaving (1) whole-thread/multi-item documents whose
other posts' bytes we cannot reconstruct, (2) chrome details
outside the modelled variants (exact theme markup, board
breadcrumb, real capture timestamp/toolbar bytes), (3) a
word-level transcription difference inside an otherwise correct
view, or (4) `z` is not a hash of post-derived text at all
(author solved for the message bytes, seats 001/010)
**[INFERENCE]**. Coordinator: record per-family `unique_tried` +
HIT/`hits=0` here after the CI run before any "not found" claim.

## Next step

If `hits=0` with KATs clean: do not widen raw-view chrome grids.
The remaining byte-level value is obtaining the actual June 29
capture bytes (owner-side fetch; seat 011 got HTTP 403 from this
VM) and diffing them against the transcription, or accepting
non-text `z` and putting effort on the `k`-from-image route where
`x(k·G) mod n == r` verifies without `z` — noting `d` extraction
then still needs `z`, so that path also implies asking the author
for the exact signed text (seat 050's question pack). If HIT:
record the recovered text here and in ANALYSIS.md; never print or
commit a hitting key.
