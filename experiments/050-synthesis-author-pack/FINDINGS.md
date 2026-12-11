# Seat 050 — Synthesis + author-question / park pack

Status: **designed, CI-pending.** No local execution was performed
(CI-only law). Counts below are exact by construction; verdicts become
final only when CI prints them on the integrating commit. A hit prints
`HIT` + family/count only — never the scalar, never a WIF. The author
was **not** contacted; the questions below are drafts for the owner.

Labels: **[PROVEN]** CI-checked in this repo or arithmetic ·
**[CLAIM]** author/community statement · **[INFERENCE]** follows from
labelled premises.

Scope note: Batch 05 seats 041–049 are parallel work and are not in
this tree at HEAD `994cd51`. Every ranking in this pack is
**conditional on seats 041–049 closing negative** on the lanes seat
040 proposed (SMF/forum `z`, sel9+arm-A ground truth, arm-pair
relations, emoji metadata, point-algebra `k`, modal grey,
error-tolerant assembly, swapped-phrase spec, author corpus). Any
live lead from 041–049 pre-empts this pack and the Batch 06 ranking.

## Hypothesis

Seat 040 falsified the strict form of "There's no 'useless'
information added into the puzzle" **[CLAIM, 2026-09-06]**,
conditional on the dead list, with 4/15 elements unassigned, and
named two cheapest repairs: the coin carries a pixel/residual
channel, or headline/date digits are parameters of the `k` assembly.
Batch 04 has since closed both repairs negative **[PROVEN,
ANALYSIS.md]**: seat 031 PNG residual dead as a scalar channel
(4,961 attempts / 1,744 unique, hits=0) and seat 040's own
artifact-element pad/constant family dead (1,058 candidates,
hits=0). This seat re-audits the 15 elements against that evidence,
ranks what survives, and turns the remaining forks into author
questions, park criteria, and a falsifiable Batch 06.

## Method

`run.py` (deterministic, pure stdlib) does four things:

1. **Anchors** — header 39, `s` all-odd/distinct, sel9 low bytes ==
   H body byte-for-byte, H on-curve, `mul_jac(1)` = generator
   control, arms 128/128, sel9 all arm A; the four unassigned
   elements present as claimed; Batch 04 closure strings present in
   `ANALYSIS.md` (PNG residual dead, 1,058 candidates, 4/15
   unassigned).
2. **Role re-audit** — the 15-element table with status and the
   Batch 04 evidence delta per element; mechanical verdict from
   status counts; the unassigned set is asserted exactly.
3. **Pack** — pipeline ranking with a falsifier per pipeline, nine
   author questions each mapped to the fork it decides, park/unpark
   criteria, and Batch 06 seats 051–060 each with a falsifiable
   deliverable. All asserted for shape (counts, order, question
   marks) and printed.
4. **New candidate family** (below), each unique candidate checked
   once with `mul_jac` as both `k` (`x mod n == r`, z-free) and `d`
   (target pubkey).

## Role re-audit (15 elements, after Batch 04)

| Element | Status | Delta since seat 040 |
|---|---|---|
| Headline market sentence | **UNASSIGNED_STRICT** | Artifact-pad repair dead (040 family). Wording still z-fodder only; any wording works because text was fixed before solving for `d` **[INFERENCE, seats 001/010]**. |
| Headline tail ("no loose ends, no hashing") | POINTER | Unchanged. Instruction excluding hash-as-puzzle constructions. |
| Date `2026/06/05` | **UNASSIGNED_STRICT** | Date pad/constant repair dead (040 family). Digits carry no proven role; post date is public metadata. |
| Separator (17 `=`) | Z_FODDER | Unchanged. Boundary assigned, count 17 arbitrary (seat 006 searched counts 1..32 for `z`). |
| Extra LF | ASSIGNED | Unchanged. z-layout discriminator **[CLAIM: cannot simply be removed]**; exact position still unpinned after >54k dead variants. The SMF lane (041) is the live test. |
| Coin | **UNASSIGNED_STRICT** | Pixel/residual repair dead (031); 129-class "128 pairs + coin" theory dead (018). Thematic centre / spiral origin only. No surviving data role is currently proposed. |
| PGP `.\n` | POINTER | Unchanged. Points at period+LF layout; redundant with the extra LF, no unique payload. |
| "This is a hint." | POINTER | Unchanged. Post-hoc meta-pointer, absent from the signed text. |
| Cracking face | **UNASSIGNED_STRICT** | Unchanged. U+1FAEB absent from the transcription; referent unidentified (face category, breakage, or bait of the meta-clue kind, closed as bait by seat 019). |
| Shuffle/rotate 🔀🔄 | POINTER | Unchanged. Tested permutation families dead (014/027); referent unidentified. |
| Skin tones | ASSIGNED | Unchanged. Modifiers load-bearing in the H body **[PROVEN]**; normalization channel. |
| Count 256 | ASSIGNED | Unchanged. Byte-index capacity; position 256 and byte 0 are dead slots under 1-based indexing — minor waste a designed scheme would avoid. |
| Arm structure | ASSIGNED | Arm B remains the pipeline separator. Its tested second-channel pool is dead (033: 209,605 pair tests, hits=0); arm-pair relations are the Batch 05 lane (043). |
| Point H | ASSIGNED | Unchanged. Reading-rules checkpoint; not `k`/`d`/`R`, no small relation (015), mirror relation dead (032), not a checksum (028). |
| `s` byte order | EXPLAINED_TRACE | Unchanged. Sampling-order trace under P1; chunk-permutation payload dead (027). Explained ≠ useful. |

**Verdict update:** strict "no useless information" stays
**FALSIFIED, conditional on the dead list**, and the falsification
is now stronger than at seat 040: both cheapest repairs closed
negative, so the four unassigned elements (headline market
sentence, date, coin, cracking face) have no proposed data role
left standing in any seat. The charitable weak form (every element
assigned, pointer, fodder, or trace) also still fails, solely on
those four rows. Recommendation: retire the claim as rhetoric, like
the meta-clue (019). Stop spending seat budget on element-role
hunting for the market sentence, date, and coin unless the author
answers Q1/Q2 below or a new artifact appears. This does not
falsify the pipelines themselves; the assigned core (tones, 256,
arms, H, extra LF) is intact under all of them.

## Surviving pipelines, ranked

Definitions from seat 030. Ranked by evidence for, minus dead space
against, conditional on seats 041–049 closing negative.

1. **P1 — subset rejection, H = checkpoint, `k` elsewhere.** The
   author sampled 9 distinct arm-A positions until sel9 low bytes
   totalled 32 and landed on-curve (~33 tries expected); sampled
   order became `s` byte order. Evidence: all 9 `s` bytes odd ⇒ all
   sel9 on arm A, which happens for only 1/852 unrestricted
   successes (030) **[PROVEN simulation]**; unsorted `s` is exactly
   a sampling-order trace; H's length+on-curve fit is otherwise a
   ~33-try coincidence. Weakness: "`k` elsewhere" is the least
   falsifiable clause in the programme — the park criteria below
   exist to bound it. *Falsifier:* a `k` extraction that requires
   arm-B/non-arm-A data, or ground-truth proof that sel9/arm-A
   transcription rows are wrong (lane 042).
2. **P5 — arm-A assembly, arm B filler/second channel.** P1's
   natural completion: arm A is the data arm. Against: arm-A
   assemblies (023, 8,112 unique), exhaustive walks (034),
   length/gap (037), permutation-rank (038) and sorted-set gaps
   (039) are all dead, so the non-window extraction space is
   shrinking fast. *Falsifier:* Batch 05/06 arm-A lanes (043 pair
   relations is arm-pair, 047 error-tolerant assembly) closing
   negative leaves P5 with no named extraction — demote below P6.
3. **P6 — second channel encodes `d` or `z`.** Needed only if the
   exact signed bytes are truly not recoverable from the post.
   Against: tested second-channel pool dead (033). For: `z` is
   still unrecovered after >54k variants, which is itself evidence
   either the forum transform matters (041) or a second channel
   exists. *Falsifier:* recovery of exact signed bytes removes its
   necessity entirely; that is the single highest-value event
   available short of a key hit.
4. **P2 — glyph rejection at fixed `s`.** Kept only as a
   construction-order alternative. It does not explain odd-only
   `s` before glyphs exist, and has no positive evidence.
5. **P3 — tone-tweak rejection.** Length-32 fit unexplained, and
   tone-vs-grey recovery is chance-level (016/029), so a solver
   could not reliably recover the tweaked modifier — a design the
   author, who says the smart approach takes ~4 ms **[CLAIM]**,
   would be unlikely to ship.
6. **P4 — `k` is a sel9 transform.** Transform, error-neighbourhood
   and permutation space largely dead (021/022/027). The residual
   "some transform not yet tried" is the weakest live claim and
   should not receive further seats without a named transform.

The `z` fork sits across all six: even with `k` found, extracting
`d` needs exact `z` **[PROVEN algebra]**. Until 041 or an author
answer pins the signed bytes, every `k`-side result is a checkpoint,
not a solution.

## Author questions (copy-paste; do NOT contact from this seat)

The author has asked people to stop sending DMs and LLM essays and
says everything required is in the first post **[CLAIM,
2026-08-28]**. So: one short thread post at most, owner's decision,
no DM. Each question is yes/no or either/or and maps to a fork
above. Short version first — three questions decide the most.

### Short version (3 questions)

> Three short questions, if you are willing:
>
> 1. Is the gold coin in the centre part of the data, or only the
>    centre the spiral is drawn around?
> 2. Is the signed text exactly the first post as displayed,
>    including the extra line break, or was it signed before the
>    forum formatted it?
> 3. Is one spiral arm the data and the other filler, or do both
>    arms carry data?

Q1 decides the coin row (the last repair to "no useless
information" is dead). Q2 decides the `z` fork and whether P6 is
necessary at all. Q3 decides P1/P5 versus a both-arms construction.

### Full version (9 questions)

> A few short either/or questions, if you are willing. No hints
> beyond yes/no needed:
>
> 1. Is the gold coin in the centre part of the data, or only the
>    centre the spiral is drawn around?
> 2. Do the headline sentence and the 2026/06/05 date carry any
>    data, or are they only there to be signed?
> 3. When you asked about the cracking face emoji, did you mean a
>    specific emoji in the image, the face category, or something
>    breaking?
> 4. Is the signed text exactly the first post as displayed,
>    including the extra line break, or was it signed before the
>    forum formatted it?
> 5. Is one spiral arm the data and the other filler, or do both
>    arms carry data?
> 6. Is the point formed by the nine selected emojis meant as a
>    checkpoint that the reading rules are right?
> 7. Does the image encode the nonce k, the private key d, or
>    neither directly?
> 8. For the proof-of-equivalence, which differences between
>    emojis are meant to be ignored: skin tone, gender, or
>    something else?
> 9. Did the shuffle and rotate emojis point at the order the
>    nine bytes are read in, or at the whole spiral?

Fork map: Q1 coin role · Q2 headline/date payload · Q3
cracking-face referent · Q4 exact `z` / P6 necessity · Q5 P1/P5 vs
both-arms · Q6 H checkpoint intent (P1 core) · Q7 construction
order / where the secret lives · Q8 normalization definition ·
Q9 shuffle/rotate referent. A "neither/flavour/bait" answer is as
valuable as a "data" answer: it retires a row honestly instead of
leaving it unassigned.

## Park criteria

Pre-registered, so parking is a decision rule and not fatigue.
**Park when all three hold:**

1. Batch 05 seats 041–049 and Batch 06 seats 051–059 all close
   negative with no new proven sub-result (a proven sub-result =
   a CI-checked fact that changes the role table or pipeline
   ranking, like seats 003/007/016/030 produced).
2. The author does not answer Q1–Q9, or declines to add
   information, after at most one polite thread post (owner's
   decision whether to post at all).
3. Two consecutive batches produce no live lead and no reduction
   of the surviving pipeline set {P1, P5, P6}.

**Unpark on any one of:** author posts a new hint or answers any
of Q1–Q9; exact signed bytes are recovered (`z` pinned);
transcription ground truth finds sel9/arm-A disagreements (every
exact-form death is conditional on the transcription); a new
artifact, transcription, or construction claim appears that
changes the role table.

**Park means:** no new seats; `tools/oracle.py`, `data/`, and the
dead list in `ANALYSIS.md` stay frozen and CI-green; the puzzle is
recorded as unsolved with hits=0 and the falsified-claim verdict
attached. It does not mean deleting anything, and it does not
block the owner from resuming on an unpark trigger. Rationale: P1's
"`k` elsewhere" clause can absorb unlimited negative seats without
ever being falsified; without a pre-registered stop, the programme
grinds structured candidates forever, which the author's ~4 ms
claim **[CLAIM]** says is the wrong shape of search anyway.

## Batch 06 ranking (seats 051–060)

Conditional on 041–049 closing negative; any live lead pre-empts.
Each seat is falsifiable and states why the dead list does not
already kill it. Explicitly not proposed: Kangaroo/interval DLP,
hash grinding, contiguous-window re-runs, meta-clue revival,
tone-mean re-tests, element-role hunting for market
sentence/date/coin, unnamed sel9 transforms (P4 residue).

1. **051 — H y-coordinate scalars.** `k`/`d` candidates from H's
   y-coordinate: y, −y, x+y, x−y, x XOR y, byte reversals, and
   x(2^i·H) for i=1..16, plus x(H±Q), x(H±R). *Falsifiable:*
   counted set (<100), r-match/oracle. *Survives:* seat 015 tested
   relations among points and 021 transformed the body bytes;
   no seat has extracted the y-coordinate as a scalar.
2. **052 — Structural bitmask byte stream.** One byte per emoji
   from sequence syntax bits (has skin tone, has ZWJ, has VS16,
   has gender sign, multi-codepoint, facing-right, …), windows
   over full/arm orders + sel9 forms. *Falsifiable:* counted set.
   *Survives:* lane 044 is emoji metadata (version/category/block);
   syntax structure of the transcribed sequences was never read
   as data.
3. **053 — Novelty / first-occurrence bitstreams.** Bits for
   first-of-base, first-of-153-class, first-of-129-class packed
   MSB/LSB into exact 32-byte forms, arm halves combined.
   *Falsifiable:* counted exact forms. *Survives:* seat 018 read
   class-id streams; novelty bits are a different channel and
   match the 256-bit = 32-byte capacity exactly.
4. **054 — `r` and hash160 bytes as position selectors.** The 32
   `r` bytes and 20 hash160 bytes read as 1-based positions
   (skipping/wrapping zero), low bytes of selected rows; also as
   pads over the H body. *Falsifiable:* counted set. *Survives:*
   `s`-bytes as selectors are proven (003); `r`/hash160 as
   selectors were never tried — every prior mention is the target,
   not a selector.
5. **055 — Emoji name-token dictionary-id stream.** Name tokens
   mapped to alphabetical and frequency ids (mod 256), byte-stream
   windows over full/arm orders. *Falsifiable:* counted set.
   *Survives:* seat 009 tested initials/full names, 040 tested
   name length/word-count; token identity as a stream is untested.
6. **056 — Equivalence class-size stream.** 153-class and
   129-class size per row as a byte stream, windows over full/arm
   orders. *Falsifiable:* counted set. *Survives:* seat 018 read
   class ids and occurrence counts in combination; class size
   alone was never a stream.
7. **057 — Class representative position stream.** First-occurrence
   position of each row's equivalence class as a byte stream,
   windows over full/arm orders. *Falsifiable:* counted set.
   *Survives:* representative positions are neither class ids
   (018) nor sorted-set gaps (039).
8. **058 — PGP packet bytes as selectors and pads.** Salt (8
   octets), S2K count and packet header bytes as position
   selectors and as pads over sel9/arm-A bases. *Falsifiable:*
   counted set. *Survives:* seat 007 parsed and decrypted the
   packet; its bytes were never used as selectors/pads, and the
   PGP element is currently only a pointer.
9. **059 — Full-256 transcription adjudication.** Independent
   re-identification of all 256 rows (lane 042 covers sel9+arm A;
   this completes arm B), disagreement census, exact forms re-run
   on the adjudicated set. *Falsifiable:* disagreement count, or
   exact confirmation. *Survives:* every exact-form death in
   Batches 01–05 is conditional on a transcription the author
   called 97% **[CLAIM]**; only ground truth removes the
   conditional.
10. **060 — Synthesis and park execution.** Re-audit the role
    table after Batch 06, then either execute the park criteria
    above or name the unpark trigger that fired, with counts.
    *Falsifiable:* role table with zero unassigned elements, a
    named live lead, or a parked state — one of the three must
    print.

## New candidate family (not in the dead list)

**Per-row codepoint aggregate byte streams.** Why it survives:
every prior stream read codepoints individually (low bytes 013,
UTF-8/16/32 streams 017, class-id/tone-rank 018, arm-A streams
023, name metrics 040) or folded a whole stream down to 32 bytes
(005/018/023). No seat collapsed each emoji row to **one aggregate
byte** and read the resulting 256-byte stream — one byte per emoji,
which is exactly the capacity the count-256 element advertises.
It also avoids every Batch 05 lane (041–049), so it is new even
assuming those close negative. Aggregate definitions, per row:
sum of codepoints mod 256; XOR of codepoint low bytes; sum of
UTF-8 bytes mod 256. ("No hashing" **[CLAIM]** excludes hash
digests; these are arithmetic aggregates, not hashes.)

| Family | Construction | Generated |
|---|---|---|
| `aggregate_window` | 3 aggregate streams × every 32-byte window over full (225), arm A (97), arm B (97) | 1,257 |
| `aggregate_sel9` | sel9 aggregate bytes, ascending and s-order, tiled to 32, × 3 streams | 6 |

Total generated **1,263** (asserted in code); unique count, oracle
muls (= unique), and hits printed by CI. Controls asserted: header
39, `s` all-odd/distinct, sel9 body == H byte-for-byte, H
on-curve, `mul_jac(1)` == generator, arms 128/128, sel9 all arm A,
Batch 04 closure anchors, role/pipeline/question/park/Batch-06
pack shape. Any control failure invalidates the run. Expected:
`hits=0`, exit 0, well under the 45 s seat limit (~1.3k Jacobian
muls; seat 040 ran ~1k). A negative closes the one-byte-per-emoji
aggregate reading conditional on the transcription. Residual not
covered: reversed-stream windows and little-endian scalars of the
same streams — named here so a future seat does not claim this
family closed more than it did.

Keyword-kwarg trap grep over `run.py` and this file: clean
(verified by grep before delivery). No f-strings, no base64 in
`run.py`.
