# Seat 115 — Author pack v2 (post-ready draft, Q1–Q11)

Status: **DRAFT ONLY — DO NOT POST.** Designed, CI-pending. No
local execution was performed (CI-only law); counts are exact by
construction and become final only when CI prints them on the
integrating commit. **Nothing was posted and nobody was
contacted from this seat.** Posting, if ever, is the owner's
decision alone.

Labels: **[PROVEN]** CI-checked in this repo or arithmetic ·
**[CLAIM]** author/community statement · **[INFERENCE]** follows
from labelled premises.

Deliverable: `QUESTIONS.md` in this directory — the post-ready
v2 pack (short version + full version + register + fork map) —
plus `run.py`, which asserts the pack shape and prints counts.

## Why v2, and what changed since v1

- **v1 (seat 050)** drafted Q1–Q9 with a short version of
  coin / signed-bytes / arms (Q1/Q4/Q5), conditional on Batch 05
  closing negative. Batches 05–11 have since closed negative
  **[PROVEN, ANALYSIS.md]**; the coin, headline and date rows
  stayed unassigned and their repair lanes died (coin interior
  064, colour 085; headline seeds 082, three-artifact stream
  099), so Q1/Q2 remain worth asking but no longer decide the
  most.
- **Seat 090** added Q10 (what does "the third one" refer to?)
  when the quoted context was unrecoverable, and audited twelve
  referent hypotheses: the most literal reading was
  UNTESTABLE_RECORD, third-emoji CHRONOLOGY_DEAD.
- **Seat 091 answered Q10 by record [PROVEN record]:** the SMF
  wap2 view shows msg67146555 quotes KarTonP's "This phrase
  provides two clues right away" about the meta-clue
  `gvonys fhelucrM kbZ`, so the phrase provides three
  step-clues. Seat 019's close-as-bait reopened on its own
  condition. The same seat recovered that "This is a hint."
  (2026-09-23) immediately follows detechs' `c = d/k` post
  **[PROVEN adjacency; endorsement is INFERENCE]**.
- **Seat 110** recorded the revised pack shape — 12 entries,
  Q10 ANSWERED_BY_RECORD, Q10b/Q11 added, Q7 widened to
  k/d/c/none — and assigned this seat to make it post-ready
  with short version Q4/Q10b/Q11. Batch 11 then closed
  negative on the meta/c lanes (101–105, 107–109) without
  retiring either lead, exactly as seat 110's pre-registered
  criteria require: neither lead dies by one negative batch.

So v2 is not a re-ask. It removes the one question the record
already answers, adds the two questions the record created, and
re-aims the short version at the three live forks with the
highest decision value.

## The pack (12 entries, 1 answered)

| ID | Status | Fork |
|---|---|---|
| Q1 | LIVE | Coin: data or centre only |
| Q2 | LIVE | Headline/date: payload or signed fodder |
| Q3 | LIVE | Cracking-face referent |
| Q4 | LIVE | Exact signed bytes `z`; P6 necessity |
| Q5 | LIVE | Arm B: filler or data |
| Q6 | LIVE | Point H: checkpoint intent |
| Q7 | LIVE | Encoded unknown: k, d, c, or none |
| Q8 | LIVE | Equivalence relation definition |
| Q9 | LIVE | Shuffle/rotate referent |
| Q10 | **ANSWERED_BY_RECORD** | Third-one referent — retired, do not ask |
| Q10b | LIVE | Meta-clue: steps or letters |
| Q11 | LIVE | "This is a hint." = c endorsement? |

Full stable wording, both copy-paste blocks, and the
answer-consequence fork map are in `QUESTIONS.md`; `run.py`
asserts the two files agree (IDs, order, statuses, verbatim
question text modulo line wrapping, Q10 absent from both
copy-paste blocks, exactly 3 question marks in the short block
and 11 in the full block, no programme-internal labels —
P1/P5/P6, seat numbers, batch numbers — in either block).

## Short version: Q4 / Q10b / Q11, and why these three

Seat 050's short three (coin, signed bytes, arms) priced the
forks as they stood after Batch 04. Two of the three have since
been overtaken: the coin's data channels kept dying (064/085)
and arm-pairing/transpose/ink deaths (086/094/098) left arm B
unproven but with no named extraction either way, while two
new forks appeared that no seat budget can decide from inside:

1. **Q4 (exact signed bytes)** is still the highest-value
   either/or in the programme. Cumulative signed-byte variants
   dead past 76k **[PROVEN, ANALYSIS.md]**; even with `k`
   found, extracting `d` needs exact `z` **[PROVEN algebra]**.
   One answer either narrows the search to display-exact
   layouts or confirms the forum transform is the missing step.
2. **Q10b (steps or letters)** decides whether the meta-clue
   overlay is real. Batch 11 spent the cheap step grids
   (101/102/105) negative, but seat 110's criteria retire the
   meta lead only after the enumerated operation-triple space
   over the s→H pipeline is printed and exhausted — a large,
   possibly mis-aimed spend that one either/or answer can
   prevent or justify.
3. **Q11 (c endorsement)** decides whether `c` is the
   author-confirmed encoded unknown or merely a checked role.
   A yes promotes c-role checking to the primary oracle lane
   (z-free: `c*R == Q`); a no demotes the adjacency to
   coincidence and stops c-residue seats from being justified
   by it. Q7 asks the same fork from the other side in the
   full version; the short version asks Q11 instead because it
   is anchored to a specific author post and is therefore the
   easier question to answer honestly.

## Posting protocol (owner's call, not this seat's)

The author has asked people to stop sending DMs and LLM essays
and says everything required is in the first post **[CLAIM,
2026-08-28, HINTS.md]**, and that it is much easier than
anticipated. The pack is built to respect that:

- **One short thread post, once, or never.** No DM, no repeat,
  no follow-up nudge. Short version preferred; full version
  only if the owner judges eleven either/or questions still
  polite. Never both.
- Every question is yes/no or either/or; the copy-paste text
  says so and says no answer is fine. Silence, or "it is in
  the first post", is a final answer and decides no fork.
- No programme-internal labels, seat numbers, dead-family
  counts, or pipeline names reach the author (`run.py` asserts
  this for both blocks). The questions reference only public
  artifacts: the coin, the headline, the date, the cracking
  face post, the extra line break, the arms, the nine selected
  emojis, the equivalence phrase, the shuffle/rotate post, the
  meta-clue phrase, and "This is a hint.".
- Nothing the record already answers is asked. Q10 is the
  worked example; the missing `J`, the PGP plaintext being a
  hint rather than the missing character, and "no Kangaroo"
  are likewise settled **[CLAIM/record, HINTS.md]** and absent.

## Method and counts

`run.py` (deterministic, pure stdlib: `os`, `re`, `sys`) reads
`QUESTIONS.md`, this file, and `HINTS.md`, and asserts:

1. Pack shape: IDs exactly Q1–Q9, Q10, Q10b, Q11 in order;
   12 entries; exactly 1 ANSWERED_BY_RECORD (Q10); 11 LIVE;
   12 distinct forks.
2. Every question ends in `?`, is 20–180 characters, appears
   verbatim (whitespace-normalised) in `QUESTIONS.md`, and has
   its register row with matching status.
3. Copy-paste integrity: short block contains Q4/Q10b/Q11 and
   exactly 3 question marks; full block contains all 11 live
   questions and exactly 11 question marks; Q10's question
   appears in neither block; neither block contains
   programme-internal tokens.
4. Draft-only guardrails stated in both files; record anchors
   ("The third one helps as well.", "This is a hint.", the
   meta-clue phrase, "stop sending DMs") present in HINTS.md.

**Candidate family: none, honestly.** `generated=0`,
`unique=0`, `oracle_checks=0`, `hits=0`, printed by `run.py`.
This seat's deliverable is a decision pack, not a scalar
search; bolting on a token candidate family would add counts
without a named mechanism, which is the un-named grinding seat
110's meta/c criteria exist to prevent. Nothing scalar is
printed anywhere in this seat. Expected CI result: the two
count lines and exit 0.

## Traps and honest limits

- **Leading-question risk.** Q10b and Q11 each name our
  favoured reading first (steps; c endorsement). A polite or
  tired author might agree with the framing rather than the
  fact. Mitigation in the wording: both offer the alternative
  explicitly ("rather than about decoding the letters",
  "or was it pointing at something else?"), and any yes still
  has to reproduce a hit before it confirms anything (seat 110
  criteria: author naming the steps plus a reproduced hit, or
  a c-role hit — an answer alone is progress, not proof).
- **Compound-question risk.** Q4 bundles "as displayed" with
  "including the extra line break"; Q2 bundles headline with
  date. A yes/no could attach to either half. The fork map in
  `QUESTIONS.md` states the consequence per reading, and a
  bundled answer that splits the halves is still more
  information than silence — but no seat may record a bundled
  yes as pinning both halves.
- **Q10b asks category, not content.** Deliberately: asking
  "what are the three steps?" requests a new hint, which the
  author has declined in advance. The category answer still
  decides whether the operation-triple enumeration is aimed
  at the right space. If the owner ever wants the stronger
  ask, that is a different pack and a different politeness
  calculation.
- **Adjacency is not endorsement.** Q11 exists because seat
  091 proved adjacency, not intent **[INFERENCE]**. Until
  answered, no seat may cite "This is a hint." as author
  confirmation of c; seat 110's criteria already enforce this.
- **Transcription conditional.** Q5/Q6/Q8 presuppose the
  single community transcription (rows 9/52/244 known non-RGI;
  template gate invalid, 081/106). An author answer about arms
  or equivalence does not validate the transcription; the two
  conditionals are independent and must not be merged.
- **Silence decides nothing.** If the pack is posted and
  unanswered, every fork stays exactly as open as it is now,
  and the park-criteria item "author does not answer after at
  most one polite thread post" (seat 050) becomes evaluable —
  it does not become a licence to post again.
- **Wording drift.** The register wording in `QUESTIONS.md`,
  the copy-paste blocks, and `run.py`'s PACK tuple are three
  copies of the same questions. `run.py` asserts they agree
  verbatim (modulo wrapping) so a future edit to one copy
  fails CI instead of silently changing what would be asked.

Keyword-kwarg trap grep over `run.py` and this file: to be
verified by grep before delivery (see seat report). No
f-strings in `run.py`.
