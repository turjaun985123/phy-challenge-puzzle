# Seat 077 (Batch 08) — Complete obtainable author-post census

Status: **designed, CI-pending.** No local execution was performed
(CI-only law). Counts are exact by construction; the verdict becomes
final only when CI prints it on the integrating commit. A hit prints
`HIT` + family/role only — never the scalar, never a WIF. The author
was **not** contacted; web research was search + page-text fetch only.

Labels: **[PROVEN]** CI-checked in this repo or arithmetic ·
**[CLAIM]** author statement as recorded · **[SECOND-HAND]** deleted
post reported by another user · **[SOURCE]** secondary record
(agntn / writteninbitcoin) · **[INFERENCE]** follows from labelled
premises.

## Census scope and its honest boundary

Sources read 2026-12-11: Phy thread pages 1–2 directly
(topic 5584952, posts .0 and .20); the agntn Phy record, which keeps
18 official hints with msg ids, cross-checked against `HINTS.md`;
the agntn author page and 80-bit collection (exactly two kTimesG
puzzles); writteninbitcoin Phy and 80-bit pages; search-indexed
thread text for the prior bits thread (topic 1306983).

Boundary, explicit: on 2026-12-11 the thread had **7 pages**,
self-moderated, "(3 posts by 2+ users deleted.)" — that header is
all text fetch returned for pages 3–7 and for msg-anchor URLs, and
the all-pages view was refused. So this census is **complete over
the obtainable record** (every hint-record author post, pages 1–2
verbatim, prior-puzzle posts in secondary records) and **not proven
complete over the thread**: non-hint author posts on pages 3–7, and
anything after 2026-11-18 (thread grew from 6 pages on 2026-11-23
to 7 by 2026-12-11), are uncensused. One of the 3 deleted posts is
plausibly the second-hand shuffle/rotate post; the other two are
unknown and unattributed **[INFERENCE]**.

## Census table (24 posts: 16 Phy + 8 prior)

| Date | Msg | Label | Numbers | Emoji | Key phrase |
|---|---|---|---|---|---|
| 2026-06-05 | 66802369 | CLAIM | 2, 2026, 6, 5, 2022, 17 counted `=` | — | signed parody; "no loose ends, no hashing" (edited 2026-07-29/30: J restored, edit note) |
| 2026-06-21 | 66860784 | CLAIM | second code | — | missing char; prize as of today; direct/indirect clues; PGP, "password's already mentioned" |
| 2026-06-29 | 66888088 | CLAIM | — | — | "Congrats on decoding the puzzle hint. But it's not the missing char." |
| 2026-07-23 | 66971742 | CLAIM | ASCII 8 | — | "hints are already inside-out"; "stuck at the ASCII 8 cat incident" |
| 2026-07-29 | 66991304 | CLAIM | 3 days | — | cat/J incident; "data speaks for itself"; no Kangaroo hinted |
| 2026-08-13 | 67040416 | CLAIM | — | — | "Why would you think the address is wrong, since the signature verifies?" |
| 2026-08-17 | deleted | SECOND-HAND | s = 9 bytes (quoted post) | 🔀 U+1F500, 🔄 U+1F504 | shuffle + rotate/repeat only, reply to small-`s` observation; reported by SecretAdmirere 2026-08-22, reply #29, 20:29 |
| 2026-08-22 | 67070333 | CLAIM | 97% | — | "97% of the recoloring"; easier precise normalization than grayscale-to-tone |
| 2026-08-28 | 67090189 | CLAIM | — | — | extra LF cannot be fixed ("for obvious reasons"); stop DMs/LLM essays; everything in first post; easier than anticipated; too many hints already |
| 2026-09-05 | 67116131 | CLAIM | — | — | meta-clue `gvonys fhelucrM kbZ`, wake/confuse LLMs (closed as bait, seat 019) |
| 2026-09-06 | 67117836 | CLAIM | — | — | no "useless" information; LLMs cannot deduct plain sight |
| 2026-09-07 | 67122008 | CLAIM | — | — | "Only if you already know that the image was redrawn and requires to test the skin-tone to fix the image" |
| 2026-09-15 | 67146555 | CLAIM | third, 4 ms | — | **"The third one helps as well."** + clues already in puzzle; smart approach 4 milliseconds |
| 2026-09-23 | unknown | CLAIM | — | — | "This is a hint." (whole post) |
| 2026-10-07 | 67218400 | CLAIM | — | cracking face named, glyph not posted | "So what does everyone think about the cracking face emoji?" |
| 2026-11-18 | 67359054 | CLAIM | — | 🤔 U+1F914, 📦 U+1F4E6 | nothing weird to assume; logical, self-contained; think out of the box; secondary records add: real progress made, no longer worried difficulty extreme |
| 2024-09-27 | unknown | CLAIM | 130, 32, 0, 112, 256 | — | sarcastic bits-thread mock-solution (base 112, split circle in 256, bubble sort) |
| 2024-10-16 | 64639847 | SOURCE | 80 bits, 24 h | — | 80-bit challenge announced, 0.005 BTC, "NOT for you" |
| 2024-10-31 | unknown | SOURCE | ~20 h | — | prize address shown early |
| 2024-11-01 | 64691846 | SOURCE | 80, 511, 361, 20–28 h | — | range post 00:01:53 UTC; SHA-256 commitment to steps |
| 2024-11-02 | 64695204 | SOURCE | 39 min, 40, 80 | — | disappointed; "nobody gets 40" |
| 2024-11-03 | 64696210 | SOURCE | one, one | — | one addition (sub) + one multiplication switch subinterval |
| 2024-11-03 | unknown | SOURCE | 361 | — | solving steps published, matching hash |
| 2024-11-04 | unknown | SOURCE | — | — | generation script posted; text still not retrieved (seat 049 gap stands) |

Counts: posts_censused=24 (phy=16, prior=8), second_hand=1,
msg_identified=18. Distinct census numbers (asserted in code):
0, 1, 2, 3, 4, 5, 6, 8, 9, 17, 20, 24, 28, 32, 39, 40, 80, 97, 112,
130, 256, 361, 511, 2022, 2026 — 25 values. Emoji named/posted by
the author across both puzzles: exactly five codepoints —
U+1F500, U+1F504 (second-hand), U+1FAEB (named only), U+1F914,
U+1F4E6; derived low bytes 0, 4, 235, 20, 230.

## New / corrected author statements vs HINTS.md

1. **NEW: "The third one helps as well."** (2026-09-15, msg67146555)
   opens the 4-milliseconds post and is absent from `HINTS.md`.
   Referent of "the third one" is not in the obtainable record
   (the quoted post it answers was not fetched) — explicitly open.
   Candidates by shape only **[INFERENCE]**: third hint, third
   artifact (text/signature/image), third clue in a quoted list.
   The number 3 thereby joins 3-days as a twice-stated author
   number.
2. **Corrected exact wordings**: 2026-08-28 extra-LF and stop-DMs
   are one post (msg67090189), extra-LF sentence is "If you're
   referring to the extra LF, no, but I can't fix that for obvious
   reasons." 2026-09-07 skin-tone sentence is conditional in form
   ("Only if you already know…"), i.e. an answer to a quoted
   proposal, not a standalone assertion. 2026-09-05 meta-clue
   framing adds "as they seem to have crossed off-road…".
3. **2026-11-18 fuller content** in secondary records: real
   progress had been made recently; author no longer worried the
   difficulty was extreme — consistent with `HINTS.md`, now
   double-sourced **[SOURCE]**.
4. **Prior sarcastic post (2024-09-27)** is new to this repo:
   author mocking fake ECDLP solutions with joke parameters
   (130→32, base 112, split in 256). Style evidence **[INFERENCE]**:
   bait/mockery with plausible-sounding numbers is long-standing
   author behaviour, supporting seat 019's meta-clue-as-bait close
   and cautioning against treating every census number as data —
   which is why the grid below is bounded and pre-registered.
5. No author post after 2026-11-18 was found in any record;
   absence is not proof (pages 6–7 boundary above).

## Cracking-face context: explicitly OPEN

Settled: the post (2026-10-07, msg67218400) is a standalone
question with no recorded author follow-up; best recorded reply is
a joke ("Looks like me trying to solve this puzzle", msg67222311)
**[SOURCE]**. U+1FAEB is absent from the transcription while its
Emoji-17 neighbours shaking face U+1FAE8 (pos 178, arm B) and
distorted face U+1FAEA (pos 232, arm B, codepoint-unverified) are
present — asserted in `run.py` **[PROVEN conditional on
transcription]**. Seat 008's identification stands (Emoji 18.0,
approved Sep 2026, after the June image; keywords masking/reveal/
transformation). Not settled: whether it points at the face
category, at masking/reveal normalization, at the two neighbour
faces already in the spiral, or is topical bait in the author's
established style. No census evidence discriminates; role stays
UNASSIGNED_STRICT. Its low byte 235 enters the grid below as a
derived parameter, labelled as such.

## Candidate grid (pre-registered, bounded)

Streams (draw order, codepoint low bytes, modifiers included):
full_first (256), armA_first (128), armB_first (128), full_all
(815), armA_all (416). Arm B is included because census parameters
are not arm-A-specific; lengths asserted via construction in CI.

| Family | Construction | Generated |
|---|---|---|
| `census_stride_shift` | 5 streams × 17 census offsets (2,3,4,8,17,20,28,32,39,40,80,97,112,130,256,361,511) × 8 census strides (2,3,4,8,17,39,80,97) × 5 byte-shifts (0 control,3,8,97,235 derived); pick 32 bytes collect-then-step wrapping, add shift mod 256, big-endian | 3,400 |
| `census_window_multiplier` | contiguous 32-byte window at each census offset (5×17 bases) × 11 census multipliers (3,4,8,17,39,80,97,112,130,361,511) and their mod-n inverses × adds (0,8,97) | 5,610 |
| `emoji_lowbyte_params` | 5 streams × emoji low-byte offsets (0,4,20,230,235) × strides (4,20,235) × shifts (0,235) | 150 |

Total generated **9,160** (asserted in code); unique asserted
< 25,000; one `mul_jac` per unique scalar, checked as both `k`
(`x mod n == r`, z-free) and `d` (target pubkey). Controls
asserted: header 39; `s` 9 bytes all odd/distinct; sel9 positions
11,41,43,91,137,161,171,177,217 all arm A; sel9 low bytes == H
body byte-for-byte; H on-curve; `mul_jac(1)` == generator; arms
128/128; cracking face absent with neighbours present; census
shape (24/16/8/1/18); every grid parameter is a census number,
the 0 control, or the derived emoji low byte 235.

Why not already dead: seat 065 used headline/date numbers
(5,6,15,17,19,46,256,2022,2026) as start/step/count/rotation —
census-only numbers 3,4,8,20,28,39,40,97,112,130,361,511 in
stride/shift roles are outside it. Seat 049 used {37,80,128,256,
361,511} affine over 4 fixed bases — window bases and multipliers
3,4,8,17,39,97,112,130 are outside it. Seat 026 strides were
2–9/diagonal at boundary starts, no byte-shift. Honest overlap:
offset/stride pairs drawn from {2,17,256} with shift 0 partly
re-check 065/026 territory; that is the price of a clean census
cross-product and is not claimed as new.

## Verdict (CI-pending)

Expected printout: `posts_censused=24`, `census_numbers_distinct=25`,
`generated=9160`, `unique<=9160`, `hits=0`, exit 0. A negative
closes census numbers as extraction parameters in exactly the
grid above, conditional on the transcription, and leaves the
census itself as the seat's durable output: 24 posts, 25 numbers,
5 emoji codepoints, one new author sentence ("The third one helps
as well."), cracking face still open. Residual not covered:
little-endian reads; 1-based offsets; armB_all stream; counts
other than 32; multipliers 9,20,24,28,32,256; any parameter from
uncensused pages 3–7 posts; the generation-script text. Expanding
into residuals needs its own pre-registered grid.

## Next step

1. Coordinator: append CI counts/hits here; if negative, census
   numbers join headline/date parameters (065) as a closed
   parameter source — do not re-grid them.
2. Owner-level: HINTS.md should gain "The third one helps as
   well." (2026-09-15) and the corrected 2026-08-28/09-07
   wordings; this seat did not edit shared files.
3. If pages 3–7 ever become fetchable, re-census non-hint author
   posts and the "third one" referent before any new parameter
   seat; that referent is the census's sharpest open item after
   the cracking face.

Keyword-kwarg trap grep over `run.py` and this file: clean
(verified by grep before delivery). No f-strings in `run.py`.
