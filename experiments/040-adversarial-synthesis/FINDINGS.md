# Seat 040 — Adversarial synthesis: role-assignment audit

Status: **designed, CI-pending.** No local execution was performed
(CI-only law). Counts below are exact by construction; verdicts become
final only when CI prints them on the integrating commit. A hit prints
`HIT` + family/count only — never the scalar, never a WIF.

Labels: **[PROVEN]** CI-checked in this repo or arithmetic ·
**[CLAIM]** author/community statement · **[INFERENCE]** follows from
labelled premises.

## Hypothesis

Under the surviving pipelines (seat 030 definitions) — **P1** subset
rejection (9 arm-A positions sampled until sel9 low bytes total 32 and
land on-curve; H = checkpoint; sampled order = `s` order; `k`
elsewhere), **P5** arm-A assembly (arm A data, arm B filler/second
channel), **P6** second channel for `d`/`z` — every artifact element
can be assigned a role, or the author's "There's no 'useless'
information added into the puzzle" (2026-09-06) **[CLAIM]** is
falsified in its strict form. This seat forces the assignment,
mechanically, element by element.

## Method

`run.py` (deterministic, pure stdlib) does three things:

1. **Anchors** — recomputes the factual basis of each role: separator
   is exactly 17 `=`; date/headline/tail substrings present in
   `oracle.SIGNED_TEXT`; no LF in the canonical transcription but
   LF variants documented; image note + 256 transcribed rows make the
   coin a 257th visual element with no row; PNG is 2048×2048; PGP
   plaintext claim `2e0a` (decryption proven by seat 007, not re-run);
   "This is a hint." and "cracking face" present in `HINTS.md`, the
   former absent from the signed text; U+1FAEB absent from the
   transcription (shuffle/rotate presence printed, not assumed);
   stripping skin-tone modifiers from sel9 changes the H body
   (tones load-bearing); arms 128/128; sel9 all arm A; `s` unsorted
   (inversions printed); H body byte-exact and on-curve;
   `mul_jac(1)` = generator control.
2. **Role table** — one row per mandated element (headline split into
   market sentence + instruction tail, so 15 rows), role under each
   of P1/P5/P6, and a status: `ASSIGNED` (load-bearing), `POINTER`
   (redundant instruction, no unique payload), `Z_FODDER` (inside
   signed bytes, wording/count free), `EXPLAINED_TRACE` (construction
   artifact, no extra payload), `UNASSIGNED_STRICT` (no role found).
   The verdict is mechanical from the status counts.
3. **New candidate family** (below), each unique candidate checked
   once with `mul_jac` as both `k` (`x mod n == r`, z-free) and `d`
   (target pubkey).

## Role table

| Element | Status | Role under P1 / P5 / P6 |
|---|---|---|
| Headline market sentence ("Bitcoin has worst weekly fall…") | **UNASSIGNED_STRICT** | z-fodder only under all three; any wording works because text was fixed before solving for `d` **[INFERENCE, seats 001/010]**. No payload in the wording identified by any seat. |
| Headline tail ("no loose ends, no hashing") | POINTER | Instruction excluding hash-as-puzzle constructions, all pipelines. |
| Date `2026/06/05` | **UNASSIGNED_STRICT** | z-fodder; the post date is already public metadata. Digit-parameter role is *tested* this seat (pads/constants), not assumed. |
| Separator (17 `=`) | Z_FODDER | Boundary marker abstract\|headline inside the signed bytes; the count 17 itself is arbitrary — seat 006 searched counts 1..32 for `z` recovery, none hit. Assigned as boundary, unassigned as number. |
| Extra LF | ASSIGNED | z-layout discriminator: author says it "cannot simply be removed" **[CLAIM]**, so it is load-bearing for exact signed bytes, not for `k`. Role assigned, exact position still unpinned after >54k dead variants (seats 006/011/012/025). Under P6 this is precisely the element a second channel would have to replace. |
| Coin | **UNASSIGNED_STRICT** | Spiral origin / thematic centre only. 257th visual element, no transcription row; the 129-class "128 pairs + coin" theory is dead (seat 018: pair deficit 176, 89 singletons). Only surviving data role: a pixel/residual channel — that is a Batch 04 lane (seat 031 per seat 030's ranking), conditional on its result. |
| PGP `.\n` | POINTER | Points at period+LF layout in the signed text; redundant with the extra LF, no unique payload. Consistent with "all clues already in the puzzle" **[CLAIM]** only as a pointer. |
| "This is a hint." | POINTER | Meta-pointer, no payload; post-hoc (2026-09-23), absent from the signed text **[PROVEN by anchor]**. |
| Cracking face | **UNASSIGNED_STRICT** | Post-hoc pointer (2026-10-07); U+1FAEB absent from the transcription **[PROVEN by anchor]**. Referent unidentified: face category, breakage, or bait of the meta-clue kind (closed as bait, seat 019). |
| Shuffle/rotate 🔀🔄 | POINTER | Instruction pointer to a permutation/rotation reading (second-hand **[CLAIM]**); tested permutation families are dead (seats 014/027), so the referent, if any, is unidentified. |
| Skin tones | ASSIGNED | Modifiers load-bearing in the H body **[PROVEN by anchor]**; normalization channel under all pipelines. |
| Count 256 | ASSIGNED | Byte-index capacity: one `s` byte selects one position. Minor waste: position 256 and byte 0 are dead slots under 1-based indexing **[PROVEN arithmetic]** — a designed index scheme would more naturally be 0-based (seat 020). |
| Arm structure | ASSIGNED | P1: arm A = sampled pool, arm B role weak. P5: arm A data arm, arm B filler/second channel. P6: arm B = candidate `d`/`z` channel. This is the element whose role most separates the pipelines. |
| Point H | ASSIGNED | Checkpoint proving the reading rules (positions, ascending order, low bytes, modifiers load-bearing); not `k`/`d`/`R`, no small relation, not a checksum (seats 003/015/021) **[PROVEN]**. |
| `s` byte order | EXPLAINED_TRACE | Sampling-order trace under P1: explains why `s` is unsorted, carries no payload beyond the position set. The chunk-permutation payload reading is dead (seat 027). Explained ≠ useful. |

## Verdict on "no useless information"

**Strict form: FALSIFIED, conditional on the dead list.** Four
elements (headline market sentence, date, coin, cracking face) have
no assigned role under P1, P5, or P6; four more are pointers and one
is z-fodder with an arbitrary count. The conjunction the author
asserts — (a) no useless information, (b) everything required is in
the first post, (c) later clues carry information — is inconsistent
**[INFERENCE]**: post-hoc elements ("This is a hint.", cracking
face, shuffle/rotate, PGP) are absent from the first post, so under
(b) they can only be redundant pointers, which breaks (a) read
strictly; if any of them carries unique payload, (b) breaks instead.
At least one author claim is false or meant loosely. The charitable
weak form — every element is assigned, pointer, fodder, or trace —
also fails today, solely on the four `UNASSIGNED_STRICT` rows. The
two cheapest repairs: the coin carries a pixel/residual channel
(Batch 04 lane, conditional), or headline/date digits are parameters
of the `k` assembly (tested below). If both close negative, "no
useless information" should be retired as rhetoric, like the
meta-clue, and seats should stop spending budget on element-role
hunting for the market sentence/date/coin.

This does **not** falsify P1/P5/P6 themselves: all three survive with
the assigned core (tones, 256, arms, H, extra LF) intact. What dies
is the use of the author's claim as a completeness oracle.

## New candidate family (not in the dead list)

Why it survives: seat 021's pads were `s`-derived; seat 010 tested
raw text windows as scalars; no seat used **artifact-element bytes
as pads** over sel9/arm-A bases. Seat 009 tested emoji-name initials,
word-initials, and full names at three offsets; **name length and
name word-count streams were never read as data** by any seat. Neither
family repeats a Batch 04 lane from seat 030's ranking (PNG residual,
mirror algebra, P6 hunt, walk, canonicalization, toolchain,
length/gap, perm-rank, sorted-set gaps), so the family is new even
assuming seats 031–039 close negative.

| Family | Construction | Generated |
|---|---|---|
| `artifact_pad` | 4 bases (H body, sel9 s-order low bytes, reversed H body, arm-A first-32 low bytes) × 14 element pads (market sentence, `The kTimesG 2026/06/05`, date ×2 forms, `=`×17, `kTimesG`, `Phy Challenge`, `This is a hint.`, tail clause, cracking-face UTF-8, shuffle+rotate UTF-8, `.\n`, `Bitcoin`, `phylo-based proof-of-equivalence`) × XOR/add/sub byte-wise tiled | 168 |
| `artifact_const` | 4 bases × 6 element constants (17, headline word count, 20260605, 800000, 256, 2048) × scalar add/sub | 48 |
| `name_metric_window` | name-length and name word-count byte streams, every 32-byte window over full (225×2), arm A (97×2), arm B (97×2) | 838 |
| `name_metric_sel9` | sel9 name-length / word-count, ascending and s-order, tiled to 32 | 4 |

Total generated **1,058** (asserted in code); unique count, oracle
muls (= unique), and hits printed by CI. Controls asserted: header
39, `s` all-odd/distinct/unsorted, sel9 body == H byte-for-byte, H
on-curve, tone-stripping changes H, `mul_jac(1)` == generator, all
role-table anchors. Any control failure invalidates the run.
Expected: `hits=0`, exit 0, well under the 45 s seat limit
(~1k Jacobian muls; seat 013 ran ~10.7k). A negative closes
element-as-pad/parameter and name-metric readings conditional on the
transcription, removing the cheapest repair to the falsified claim.

Keyword-kwarg trap grep (`pass=`, `from=`, `class=`, `global=`,
`import=`, `return=`): clean (verified by grep before delivery).
No f-strings, no base64 in `run.py`.

## Next: Batch 05 ranking (seats 041–050)

Ranked by expected information gain, **conditional on Batch 04 seats
031–039 closing negative on their lanes** (PNG residual, mirror-point
algebra, P6 second channel, walk exhaustive, error-robust
canonicalization, toolchain fingerprint, length/gap exhaustive,
perm-rank completion, sorted-set gaps) and on this seat's family
closing negative. If any 031–039 lane hits or produces a live lead,
that lead pre-empts this ranking. Each seat is falsifiable and states
why the dead list does not already kill it.

1. **041 — SMF/forum byte reconstruction for `z`.** Simulate the
   Bitcointalk (SMF) rendering pipeline between author-typed text and
   displayed post: BBCode parsing, smiley substitution, entity
   encoding, word-wrap insertion, quote/edit artifacts. *Falsifiable:*
   counted variant set, pubkey-recovery check. *Survives:* >54k dead
   variants were layout/digest/word substitutions over our
   transcription; none modelled the forum software transform itself,
   and `z` remains the fork that blocks `d` even if `k` is found.
2. **042 — Transcription ground truth for sel9 + arm A only.** Enlarged
   per-cell crops, independent re-identification of the 128 arm-A
   glyphs/tones against the CSV, disagreement census. *Falsifiable:*
   disagreement count at sel9/arm-A positions, or exact confirmation.
   *Survives:* glyph shape re-ID (024) was pipeline-invalid and
   tone-grey (016/029) is chance-level; every exact-form death is
   conditional on a transcription the author called 97%.
3. **043 — Arm-pair relation bitstream.** The 128 A/B pairs as pairs:
   same-base, tone-difference, length-difference, gender-match bits
   packed in pair order (and reversed), as 128-bit halves combined
   XOR/add/interleave. *Falsifiable:* counted r-match set. *Survives:*
   mirror seats read arm B as a stream/point; pair *relations* were
   never read, and pairing is the one structure P5 leaves unused.
4. **044 — Emoji metadata channels.** Unicode block id, emoji
   version-introduced, and category id per glyph (stdlib
   `unicodedata` where available, embedded tables otherwise) as byte
   streams/windows over full/arm orders. *Falsifiable:* counted set.
   *Survives:* name metrics (040) and codepoint streams are different
   channels; metadata is what an author generating from an emoji
   table would have had in hand.
5. **045 — Point-algebra `k` derivation.** `k` = x-coordinate (and
   x mod n, negations) of bounded combos `a·H + b·Q + c·R` for small
   a/b/c grids beyond seat 015's relation bounds. *Falsifiable:*
   counted grid, r-match. *Survives:* 015 tested relations *among*
   points; deriving the scalar `k` from point arithmetic is a
   different, untested direction, and H's role is otherwise only
   "checkpoint".
6. **046 — Modal/centre grey stream.** Per-cell modal grey value and
   centre-pixel grey as byte streams in draw/arm order, windows and
   exact forms. *Falsifiable:* counted set + grey-value census.
   *Survives:* 016 killed mean-grey vs tone and 029 killed grey
   shape vs tone; neither read a per-cell grey *value sequence* as
   the data channel itself (conditional on 031's residual lane).
7. **047 — Error-tolerant assembly search.** For the leading assembly
   (sel9/arm-A exact forms), meet-in-the-middle / bounded substitution
   over low-confidence transcription rows only, r-match as oracle,
   budget pre-registered. *Falsifiable:* searched neighbourhood size
   and hits. *Survives:* seat 022 perturbed sel9 by one error in
   transform space; multi-error repair against the exact assembly
   with confidence-weighted positions is untested and matches the
   author's 97% figure.
8. **048 — Swapped-phrase spec literalism.** Each parody swap as a
   formal operation (modular → mod n arithmetic, fractional →
   fractional parts of φ multiples as indices, spacestamps/measuring
   → geometry order, proof-of-equivalence → equivalence classes,
   minimal structure → length channel), composed in text order into
   one pipeline. *Falsifiable:* the composed candidate set, counted.
   *Survives:* phrases were used as flavour/pointers; nobody has
   executed them as an ordered spec.
9. **049 — Author-corpus construction style.** kTimesG's prior
   80-bit interval challenge and any other public puzzles: extract
   construction habits (index base, order conventions, hint style)
   as falsifiable predictions applied to this puzzle. *Falsifiable:*
   prediction list with pass/fail against known anchors (1-based
   indexing, arm-A sampling). *Survives:* no seat has used the
   author's own prior work as evidence; seat 010 noted the Kangaroo
   anchoring came from exactly there.
10. **050 — Synthesis + author-question / park decision pack.**
    Re-audit roles after Batch 04/05, rank surviving pipelines, and
    produce copy-paste questions for the author (coin role? headline
    role? cracking-face referent? exact LF position?) with park
    criteria if unanswered. *Falsifiable:* role table with zero
    unassigned elements or explicit falsification update.
    *Survives:* this seat falsified the strict claim conditionally;
    050 re-tests that verdict against two more batches of evidence.

Explicitly not proposed: Kangaroo/interval DLP, hash grinding,
contiguous window re-runs, meta-clue revival, tone-mean re-tests,
element-role hunting for the market sentence/date if 040 closes
negative.
