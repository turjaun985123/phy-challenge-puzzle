# Seat 090 — Synthesis after Batch 08, "third one" audit, Batch 10 ranking

Status: **designed, CI-pending.** No local execution was performed
(CI-only law). Counts below are exact by construction; verdicts
become final only when CI prints them on the integrating commit.
A hit prints `HIT` + family only — never the scalar, never a WIF.

Labels: **[PROVEN]** CI-checked in this repo or arithmetic ·
**[CLAIM]** author/community statement · **[INFERENCE]** follows
from labelled premises.

Scope note: Batch 09 seats 081–089 are parallel work and are not
in this tree at HEAD `12d07e7` (rendered-template transcription
ground truth, seeded RNG generation-script reconstruction,
bbox-corner/dimension streams, H-bitmask subset selection,
per-channel colour mean streams, geometric nearest-neighbour arm
pairing, Unicode normalization-form streams, wallet signing-format
`z` census, angular sector/turn-index streams). Every statement
below is **conditional on seats 081–089 closing negative** on
those named lanes. Any live lead from 081–089 pre-empts this
synthesis and the Batch 10 ranking — in particular 081 ground
truth against P1, 086 geometric pairing for arm B, and 088 `z`
recovery against P6's necessity. Lane titles here are seat 080's
Batch 09 ranking; if a parallel seat's actual lane differs from
that plan, the conditional statements attach to the lane as
named, not to the seat number.

## State of the programme

**Unsolved, hits=0** across Batches 01–08 **[PROVEN,
ANALYSIS.md]**. Batch 08 (CI 48847537898 green; reds seat 072
recid, seat 075 count) closed unconditional: codepoint deltas
(071), BIP322/signing-standard `z` (072, cumulative signed dead
space past 73k variants), non-RGI rows 9/52/244 repair core
families (073), 16-bit formula coordinates (074), CLDR keywords
(075, coverage 253/256 exact), modifier position/component
(076), author census (077, 24 posts), mean-grey stream (078),
H-selector depth3/arm forms (079), prefix-integral streams
(080). 367,406 generated / ~123k unique checks. Two facts from
Batch 08 change the shape of the remaining work without changing
any verdict: a new author sentence, "The third one helps as
well." (2026-09-15, msg67146555 **[CLAIM]**, census seat 077,
now in HINTS.md), whose referent is not in the obtainable
record; and the closure of H-as-selector in its named forms
(079), which leaves H-bitmask (conditional 084) as the only
H-operation not yet spent. The proven core is unchanged and is
re-anchored by `run.py`: header 39; `s` = 9 significant bytes,
all odd, distinct; sel9 positions 11, 41, 43, 91, 137, 161,
171, 177, 217, all on arm A; third selected position 43
ascending, 11 in `s` order; sel9 codepoint low bytes in
ascending draw order == H body byte-for-byte, H on-curve,
prefix `03`, no zero byte in H; arms 128/128; `mul_jac(1)` =
generator control; Batch 08 closure strings present in
ANALYSIS.md (CI 48847537898, 367,406 generated, delta/BIP322/
repair/coord/CLDR/modifier/census/grey/H-depth3/prefix deaths,
cumulative signed dead >73k, the third-one line and msg id,
4/15 unassigned with P1 > P6 > P5 standing).

## Role re-audit (15 elements, after Batch 08, conditional on 081–089)

| Element | Status | Delta since seat 080 |
|---|---|---|
| Headline market sentence | **UNASSIGNED_STRICT** | No Batch 08 lane assigns it; census parameters (077) dead unconditional. Conditional seeded-RNG lane (082) would also spend headline numbers as seed material. Bounded repairs exhausted; wording remains `z`-fodder only **[INFERENCE, seats 001/010]**. |
| Headline tail ("no loose ends, no hashing") | POINTER | Unchanged. Instruction excluding hash constructions. |
| Date `2026/06/05` | **UNASSIGNED_STRICT** | Census parameters (077) dead unconditional; conditional 082 spends date-derived seeds. Digits carry no proven role, no named repair remains after it. |
| Separator (17 `=`) | Z_FODDER | Unchanged. Boundary assigned, count 17 arbitrary; the census grid (077) spent 17 as an extraction parameter, dead. |
| Extra LF | ASSIGNED | BIP322/signing-standard `z` (072) dead unconditional, cumulative dead past 73k; conditional wallet-format census (088) assumed negative. Exact signed bytes still unpinned — the `z` fork remains the programme's hardest open fact. |
| Coin | **UNASSIGNED_STRICT** | Coin-interior channel (064) dead unconditional in Batch 07; no Batch 08 lane reopened it and no conditional Batch 09 lane addresses it. Coin retired as data completely. |
| PGP `.\n` | POINTER | Unchanged. Packet selectors/pads dead (058) **[PROVEN]**; pointer at period+LF layout, no unique payload. |
| "This is a hint." | POINTER | Unchanged. Post-hoc meta-pointer, absent from signed text. The third-one line is the same class of statement and is audited in its own section below, deliberately not as a 16th element: the 15-element table counts puzzle artifacts, and a 2026-09-15 thread sentence is not one. |
| Cracking face | **UNASSIGNED_STRICT** | Census context lane (077) now dead unconditional, not conditional as at seat 080: standalone question, no recorded author follow-up, U+1FAEB absent from the transcription with its Emoji-17 neighbours present. Conditional template lane (081) could confirm absence from the image itself but names no role. Referent unidentified. |
| Shuffle/rotate 🔀🔄 | POINTER | Delta streams (071) dead unconditional. Conditional seeded-RNG lane (082) is the first concrete mechanism ever proposed for the shuffle pointer and is assumed negative. Referent still unidentified. |
| Skin tones | ASSIGNED | CLDR keywords (075) and modifier position/component (076) dead unconditional; conditional template ground truth (081) and normalization forms (087) assumed negative. Tones load-bearing; MITM (047) stands. |
| Count 256 | ASSIGNED | Byte-index capacity stands. Conditional 082 spends the selection/order mechanism question (how the 256 were chosen and ordered) and is assumed negative; the question itself stays open. |
| Arm structure | ASSIGNED | 16-bit formula coords (074), mean grey (078) and H-selector arm forms (079) dead unconditional; conditional bbox (083), colour channels (085), geometric pairing (086) and angular sector (089) assumed negative. Arm B's role is still the pipeline separator, still unproven as data. Seat 086 is the one conditional lane that would give arm B a data role by a new correspondence; its assumed negative is load-bearing for this row. |
| Point H | ASSIGNED | H-selector depth3 and arm-restricted forms (079) dead unconditional, closing H-as-selector in its named forms; prefix-integral streams (080) dead. Conditional H-bitmask (084) is a different operation (set selection, no repetition) and is assumed negative. Checkpoint reading stands; no small relation (015), mirror dead (032), not a checksum (028). |
| `s` byte order | EXPLAINED_TRACE | Unchanged. Sampling-order trace under P1; explained ≠ useful. |

**Verdict:** strict "no useless information" stays **FALSIFIED,
conditional on the dead list**, with the same 4/15 elements
unassigned (headline market sentence, date, coin, cracking
face) as at seats 040, 050, 060, 070 and 080. Batch 08 changed
the quality of the falsification, not its content: the
cracking-face context lane is now spent unconditional (077),
so conditional on Batch 09 all four unassigned elements have
had every named, bounded, falsifiable repair spent, and the
only conditional lanes touching any of them (082 seeds from
headline/date numbers) are parameter re-spends, not new
mechanisms. The third-one line does not rescue the claim: an
unidentified referent assigns nothing, and treating it as a
role for an unassigned element would be exactly the
interpretation-hunting seats 050–080 retired. Retire the claim
as rhetoric for good; no further seat budget on element-role
hunting without a genuinely new named mechanism. Batch 10
proposes none — seat 091 is record recovery, which can produce
a mechanism, not role hunting, which cannot.

## "The third one helps as well." — referent audit

The sentence opens the 2026-09-15 post (msg67146555) that also
carries the 4-milliseconds claim **[CLAIM]**; seat 077's census
established that the quoted post it answers is not in the
obtainable record (thread pages 3–7 uncensused) **[PROVEN,
seat 077 boundary]**. Twelve referent hypotheses, each
classified; the classification, not a guess at the referent, is
the deliverable. `run.py` prints the same table in machine
form and asserts exactly one TESTED_HERE entry.

| Hypothesis | Class | Basis |
|---|---|---|
| Third clue in a quoted list | UNTESTABLE_RECORD | Most literal grammar: "as well" implies an enumeration in the quoted post. No test exists until that context is recovered (Batch 10 seat 091). This is the prior favourite and it is currently unfalsifiable — stated plainly so no seat grinds against it. |
| Third artifact (text / signature / image) | NO_MECHANISM | On the natural OP order the third artifact is the image, already the centre of every pipeline; the reading assigns nothing new. Batch 10 seat 099 executes it as a three-artifact combination mechanism, the only falsifiable form this reading has. |
| Third hint chronologically | UNTESTABLE_RECORD | Author hint posts before 2026-09-15 do not group uniquely: missing char, direct/indirect clues and the PGP hint all land 2026-06-21 (HINTS.md). No unique third exists to test; any seat picking one grouping is guessing. |
| Third author emoji | CHRONOLOGY_DEAD | Only 🔀 and 🔄 precede 2026-09-15 in the census (077); the cracking face is named 2026-10-07 and 🤔📦 posted 2026-11-18. A third author emoji did not yet exist to be referred to. This also kills the tempting "third emoji = cracking face" reading by date, whatever its shape appeal. |
| Third element of the role table | OUR_LABEL | The 15-element table is this programme's enumeration, coined in Batch 04, not the author's. Its third row (date) is unassigned with parameter lanes dead (065, 077) in any case. |
| Third pipeline (P3) | OUR_LABEL | Pipeline labels are this programme's, also postdating the sentence. P3 tone-tweak rejection stays retired on its own evidence (050): length-32 fit unexplained, tone recovery chance-level. The sentence does not revive it. |
| Third arm | DEAD_ALREADY | Arms are exactly 128/128 **[PROVEN]**; no literal third arm exists. Candidate third streams are spent: coin centre (064), H as selector (070, 079), arm relation bits (043); H-bitmask conditional (084). |
| Third selected emoji / third `s` byte | DEAD_ALREADY | Third ascending is position 43, third in `s` order is 11 (asserted in `run.py` anchors). Anchored windows are contiguous reads (013 dead); sel9 transforms, error neighbourhood, permutation and MITM assembly are dead (021, 022, 027, 047). |
| Every third row (stride 3) | DEAD_ALREADY | Emoji-strided stride-3 residue reads dead (026), arm-A stride forms dead (023), census stride 3 dead (077). |
| Third codepoint / segment / UTF-8 byte per row | **TESTED_HERE** | The one bounded third-reading the dead list misses: seat 076 read second and last component low bytes under both component readings, never the third; seat 017 read concatenated UTF-8 streams, never the per-row third byte isolated. Family below. |
| Third sentence / "trusted third party" | NO_MECHANISM | The signed text contains a trusted third party and its third sentence is `z`-fodder; word-level `z` (025) and headline parameters (065) are dead, and the pun reading names no extraction mechanism. |
| Third operation after shuffle/rotate | DEAD_ALREADY | Flip/mirror/reverse as a third operation is spent: mirror point and assemblies (032), permutation and walk families (014, 027, 034); seeded shuffle conditional (082). |

Net: of twelve readings, one is tested here, four are already
dead, one is chronology-dead, two are our own labels, two name
no mechanism, and two — including the most literal — are
untestable until the quoted context is recovered. That
distribution is the honest state of the sentence: it is
evidence that something enumerated helps, and it is not yet
evidence about what. Any future seat claiming the sentence as
support for a mechanism must first say which row of this table
it is executing.

## Surviving pipelines, re-ranked — P1 > P6 > P5 stands (conditional)

Definitions from seat 030; swap executed at seat 070, confirmed
unconditional after Batch 07 and again after Batch 08.
Conditional on 081–089 closing negative, nothing in Batch 09
reorders the pipelines; the three conditional lanes that could
(081, 086, 088) are named as pre-emption conditions above.

1. **P1 — subset rejection, H = checkpoint, `k` elsewhere.**
   Still the lead, unweakened. Evidence: all-odd `s` ⇒ all
   sel9 on arm A (1/852 unrestricted successes, seat 030
   simulation **[PROVEN]**); unsorted `s` as sampling order; H
   length+on-curve fit costs ~33 rejection tries; sel9 clean in
   the full-256 adjudication (059 **[PROVEN]**); H-as-selector
   closing negative at depth 3 (079 unconditional) is
   consistent with H as checkpoint rather than as a further
   selection step, and the third-one audit adds nothing
   against it. Weaknesses unchanged: "`k` elsewhere" is still
   the least falsifiable clause in the programme, and with no
   second transcription obtainable (062) every exact-form
   death stays conditional on a single community transcription
   whose rows 9/52/244 are known non-RGI and whose repair core
   families are now dead (073) without settling the rows.
   *Falsifier:* a `k` extraction that requires arm-B/non-arm-A
   data, or ground-truth proof that sel9/arm-A transcription
   rows are wrong (conditional lane 081).
2. **P6 — second channel encodes `d` or `z`.** Second by the
   executed swap, on necessity rather than evidence: `z` is
   unrecovered past 73k variants and the BIP322 lane (072) is
   dead unconditional, removing the last named
   signing-standard construction; conditional wallet-format
   census (088) is the last cheap `z` lane named by seat 080
   and is assumed negative. Honest weakness, deepened again:
   P6's named second channels keep dying — coin interior
   (064), PNG filter/IDAT (069), ancillary payload empty by
   census fact, PGP selectors (058), `r`/hash160 selectors
   (054), all unconditional. The promotion stays relative: P5
   exhausted its named extractions, P6 has not exhausted its
   necessity. *Falsifier:* recovery of exact signed bytes
   removes P6's necessity entirely — still the single
   highest-value event short of a key hit.
3. **P5 — arm-A assembly, arm B filler/second channel.** Third,
   with **no named extraction left**. Batch 08 spent five more
   extraction forms unconditional — delta (071), CLDR keyword
   (075), modifier position (076), mean grey (078),
   prefix-integral (080) — on top of assemblies (023), walks
   (034), length/gap (037), permutation-rank (038), sorted-set
   gaps (039), arm-pair bits (043), MITM assembly (047),
   parameter grid (065) and equivalence graph (068).
   *Re-promotion condition:* a new named arm-A extraction whose
   mechanism the dead list does not already cover. Batch 10
   seats 093–097 are stream/permutation lanes over the full
   256 rows, not arm-A assemblies, and do not re-promote P5
   even if one hits — a hit there would be a P1 completion
   (`k` elsewhere, found), which is the correct bookkeeping.

P2 (glyph rejection at fixed `s`), P3 (tone-tweak rejection)
and P4 (`k` is a sel9 transform) remain retired as seat-worthy:
no positive evidence, P4's space dead (021/022/027, reinforced
by 047). The third-one sentence does not revive P3, for the
label and chronology reasons in the audit table. No Batch 10
seat is allocated to them.

## Park-criteria evaluation (honest) — and why we do not park

Seat 050 pre-registered: park when (1) Batches 05 and 06 close
negative with no new proven sub-result, (2) the author does not
answer Q1–Q9 after at most one polite thread post, and (3) two
consecutive batches produce no live lead and no reduction of
the surviving pipeline set {P1, P5, P6}.

1. **Met, conditional.** Batches 05, 06, 07 and 08 all closed
   negative with no role-changing proven sub-result
   **[PROVEN]**. Batch 08's census facts — the third-one line,
   CLDR coverage 253/256, the non-RGI repair census — bound
   existing anchors; none changes a role or a pipeline, so
   they do not count as proven sub-results under seat 050's
   definition. Batch 09 seats 081–089 are assumed negative
   here. Honest nuance: the third-one line is a new author
   statement entering the record, which is the shape of seat
   050's unpark trigger "author posts a new hint" — discovered
   late rather than posted late. That argues for continuing,
   not parking, and is recorded so the criterion is not read
   as cleaner than it is.
2. **Not met.** The author questions Q1–Q9 were drafted (050)
   but never posted; there is no answer and no refusal. The
   census (077) is not an author answer and cannot fire this
   criterion. It remains the one actionable park item: one
   short thread post, owner's decision — and the pack now
   needs a tenth question, the third-one referent, which is
   the cheapest either/or the author could be asked and the
   one whose answer would retire the largest block of this
   seat's audit table.
3. **Partly met.** No live lead in Batches 05–09 (09
   conditional), and the pipeline set {P1, P6, P5} has not
   reduced since the swap executed at seat 070. But the
   hypothesis space reduced again in Batch 08 — BIP322 `z`,
   delta, CLDR keyword, modifier, grey and H-selector depth3
   lanes all closed unconditional. Reduction of space is not
   reduction of the set, so the criterion as written does not
   fire cleanly; rewriting it now to make it fire would be
   moving the goalposts, and this seat does not.

So park is **not triggered on the criteria alone** (criterion 2
unmet, criterion 3 partly met). Independently of that: **the
owner's standing order is to continue until solved, and that
order overrides the park criteria.** Parking is therefore not
executed, no seats are frozen, and Batch 10 is ranked below
regardless. Unpark triggers from seat 050 are unchanged; the
third-one discovery is noted under criterion 1 as
trigger-shaped, and all triggers are moot while the standing
order holds.

## Batch 10 ranking (seats 091–100)

Conditional on 081–089 closing negative; any live lead
pre-empts. Each seat is falsifiable and states why the dead
list does not already kill it. Explicitly **not** proposed,
with reasons: coin/headline/date/cracking-face role hunting
(repairs exhausted, no new mechanism; seat 091 is record
recovery, not role hunting); arm-A assembly re-runs in any
covered form (P5 demoted until a new named extraction
appears); Kangaroo/interval DLP; hash grinding; meta-clue
revival; tone-mean re-tests; unnamed sel9 transforms;
contiguous low-byte window re-runs (013 dead);
`r`/hash160/PGP/H byte-selector re-runs (054/058/070/079
dead); third-one re-grids in the dead rows of the audit table
(stride-3, third-selected, third-operation).

1. **091 — Quoted-context recovery for msg67146555 and pages
   3–7.** Recover the quoted post the third-one sentence
   answers and census non-hint author posts on thread pages
   3–7 via archive, mirror and search-index routes; print the
   recovered context or a route-by-route boundary proof; any
   new author statement is censused with numbers and emoji.
   *Falsifiable:* recovered context, or an explicit boundary
   per route. *Survives:* seat 077 named this exact residual —
   census complete over the obtainable record only, pages 3–7
   uncensused, third-one referent not in record — and no
   Batch 09 lane is a record-recovery lane. Ranked first
   because it is the only seat that can assign the third-one
   line and the cracking face at once, and because every
   other seat in this batch is grinding under a sentence
   whose referent this seat could simply read.
2. **092 — Prior-puzzle generation script retrieval and
   transfer.** Retrieve the 80-bit generation script text the
   author posted 2024-11-04 from archive and secondary
   records; print its RNG, ordering and index-base structure,
   then run counted transfer tests of that structure on the
   Phy transcription; a failed retrieval prints the boundary.
   *Falsifiable:* script structure plus counted transfer set,
   or boundary proof. *Survives:* seat 049 used prior-puzzle
   style priors and seat 077 recorded the script text as
   still not retrieved; conditional lane 082 searches seeded
   shuffles of Phy universes, which is not the author's own
   script. The script is the one author-code artifact never
   read, and author-code structure is the strongest prior
   this programme has (049).
3. **093 — Bit-reversed and Gray-code index order reads.**
   Reorder the 256 rows by 8-bit index bit-reversal and by
   Gray code of index, plus arm-restricted 7-bit forms;
   first/last/sum low-byte streams, every 32-byte window
   counted, permutation census printed first. *Falsifiable:*
   census plus counted set. *Survives:* 256 is exactly 2^8, so
   index-bit permutations are exact shuffles with no padding
   choice, matching the 🔀 pointer with a mechanism no seat
   has run — 026 read constant strides and diagonals, 014
   riffles, 034 variable-step walks; conditional 082 is
   seeded RNG shuffle, a different mechanism.
4. **094 — Matrix transpose and anti-diagonal reads.** Lay the
   256 rows out as 16×16, 8×32 and 32×8 matrices in draw
   order; transpose and anti-diagonal traversals as
   first/last/sum low-byte streams, windows counted, traversal
   census printed. *Falsifiable:* census plus counted set.
   *Survives:* seat 026 named strides at and above 10 as its
   residual, and a transpose traversal read as a stream is
   not a stride gather of 32; seat 021 transposed the sel9
   body only; seat 019 read matrix geometries on the
   meta-clue, not the emoji stream.
5. **095 — Emoji name alphabetical rank stream.** Rank each
   row by full CSV name among the 256, position tie-break,
   rank and reverse-rank bytes in draw and arm orders, windows
   counted, name-distinctness census printed first.
   *Falsifiable:* census plus counted set. *Survives:* seat
   055 read name-token dictionary ids and initials, 040 name
   length metrics; the rank of the whole name was never a
   stream, and seat 066 found its only order signal in
   `name_alpha` (max |rho| = 0.2074), which motivates reading
   name rank as data rather than as generation order.
6. **096 — Equivalence class representative glyph stream.**
   Per row, first-codepoint low byte of the first-occurrence
   representative of its 153-class and 129-class, draw and arm
   orders, windows counted, representative census printed.
   *Falsifiable:* census plus counted set. *Survives:* seat
   057 read representative position, 056 class size, 018
   class id; the representative glyph identity itself was
   never the stream, and proof-of-equivalence names exactly
   this collapse to a representative.
7. **097 — Concatenated ZWJ segment-length stream.** Every ZWJ
   segment length in draw order as one byte per segment, plus
   arm subsequences, windows counted with the segment census
   printed first so the stream length is derived, not
   assumed. *Falsifiable:* census plus counted set.
   *Survives:* seat 076 read per-row segment count and a
   capped length-pattern byte; the concatenated segment
   lengths are a longer stream no seat read; conditional 087
   normalization forms are a different dataset.
8. **098 — Ink-coverage and dark-ink fraction streams.**
   Per-cell ink coverage and dark-ink fraction quantized to
   bytes at pre-registered thresholds, draw and arm orders,
   windows counted, coverage census printed first.
   *Falsifiable:* census plus counted set. *Survives:* seat
   024 used ink area as a glyph-ID descriptor, never as a
   scalar stream; 046 read modal and centre grey, 078 mean
   grey, conditional 083 bbox dimensions and 085 channel
   means; thresholded area fraction is a distinct measured
   quantity from every luminance statistic. Transcription-
   immune, like 060/063.
9. **099 — Three-artifact combination stream.** Signed-text
   bytes tiled, signature bytes tiled and image
   first-codepoint low-byte stream combined bytewise by XOR,
   add and subtract in all artifact orders, windows counted.
   *Falsifiable:* counted set. *Survives:* seat 040 tiled
   single artifact pads over four fixed bases and 033 tested
   a bounded second-channel pool; no seat combined all three
   artifacts as equal streams. Ranked ninth honestly: it
   executes the third-artifact reading of the third-one line
   as a mechanism, and that reading's prior is low — but it
   is the only falsifiable form the reading has, and closing
   it retires the row.
10. **100 — Synthesis and Batch 11 ranking.** Re-audit the role
    table after Batch 10, update the third-one verdict from
    seat 091, re-rank pipelines, re-evaluate park criteria
    under the standing order, rank Batch 11 with falsifiers.
    *Falsifiable:* updated role table with unassigned set
    stated, pipeline order stated, park verdict stated — all
    three must print. *Survives:* synthesis seats
    030/040/050/060/070/080/090 each re-tested the verdict
    against new batches; 100 does the same for Batch 10.

## New candidate family (not in the dead list)

**Third-position streams.** Why it survives: it is the one
bounded reading of "the third one" that the dead list does not
already cover, per the audit table. Seat 076 read second and
last component low bytes under both component readings (ZWJ
segment and raw codepoint) and closed them unconditional in
Batch 08; the third component under either reading was never
read. Seat 017 read concatenated RGI UTF-8/16/32 streams;
the per-row third UTF-8 byte isolated as a one-byte-per-emoji
stream was never read. Stride-3 row reads (026), third-selected
anchors (013/021) and third-operation permutations (032) are
different quantities and are dead, which is precisely why this
family is the remaining one. It is also a one-line author-script
reading rule — take the third element of each sequence — with
no hashing **[INFERENCE]**.

Construction: per row, three bytes — third codepoint low byte
(sentinel 0 when the row has fewer than three codepoints),
third ZWJ-segment head low byte (sentinel 0 when fewer than
three segments), third UTF-8 byte of the row sequence (sentinel
0 when shorter than three bytes) — over full, reversed-full,
arm-A and arm-B orders; every 32-byte window read big- and
little-endian. Controls asserted from transcription rows 1–2
read directly from the CSV (row 1 single codepoint U+1F443:
third codepoint and segment absent, third UTF-8 byte 0x91;
row 2 U+1F468 U+1F3FC U+200D U+2696 U+FE0F: third codepoint
U+200D low byte 0x0D, only two segments so third segment
absent). Present/absent census counts are printed by CI and
deliberately **not** asserted: their values are unknown before
CI, a present byte can itself be zero, and a guessed assert
would invalidate the run for no information.

| Family | Construction | Generated |
|---|---|---|
| `third_codepoint` | (225 + 225 + 97 + 97) windows × 2 byte orders | 1,288 |
| `third_segment` | (225 + 225 + 97 + 97) windows × 2 byte orders | 1,288 |
| `third_utf8` | (225 + 225 + 97 + 97) windows × 2 byte orders | 1,288 |

Total generated **3,864** (asserted in code, per family and in
total); unique count, oracle muls (= unique, asserted under
10,000 — guaranteed since unique cannot exceed generated) and
hits printed by CI. Each unique candidate is checked once with
`mul_jac` as both `k` (`x mod n == r`, z-free) and `d` (target
pubkey). Controls asserted: header 39, `s` all-odd/distinct,
sel9 exact positions and all arm A, third selected 43
ascending and 11 in `s` order, sel9 body == H byte-for-byte, H
on-curve, H has no zero byte, `mul_jac(1)` == generator, arms
128/128, Batch 08 closure anchors, third-one line present in
HINTS.md, third-stream row controls, role/third-hypothesis/
pipeline/park/Batch-10 pack shape (including exactly one
TESTED_HERE hypothesis, the P1 > P6 > P5 order and the 4/15
unassigned set). Any control failure invalidates the run.
Expected: `hits=0`, exit 0, well under the 45 s seat limit
(~3.9k Jacobian muls worst case; seat 080 ran ~7.7k generated).

Traps and honest limits, stated so no future seat over-claims
this family in either direction:

- **Sentinel choice.** Absent = 0 is one convention; absent =
  255 or present-rows-only subsequences are residuals, named
  here. Seat 076's warning against re-running syntax streams
  with more sentinels applies: expanding into those residuals
  needs a named reason, not completeness.
- **Low entropy.** The third UTF-8 byte is largely determined
  by the first codepoint's range, and the third-segment stream
  is sentinel-heavy wherever rows have fewer than three
  segments; both will dedup below their generated counts. The
  census print makes the mass visible instead of assumed.
- **Transcription conditional.** Like every exact-form family
  since seat 002, a negative is conditional on the single
  community transcription, rows 9/52/244 included; conditional
  lane 081 is the only route that removes that conditional.
- **Scope of a negative.** It closes third-position windows in
  exactly the forms above. It does not close the third-one
  sentence: the quoted-list and third-artifact readings
  survive it untouched and belong to seats 091 and 099.

Keyword-kwarg trap grep over `run.py` and this file: clean
(verified by grep before delivery). No f-strings, no base64 in
`run.py`.
