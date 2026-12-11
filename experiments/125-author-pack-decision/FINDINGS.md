# Seat 125 — Author pack posting decision pack

Status: **designed, CI-pending.** No local execution was
performed (CI-only law; write + grep + parse only). Counts are
exact by construction and become final only when CI prints
them on the integrating commit. **DRAFT ONLY — DO NOT POST;
nobody was contacted from this seat.** Posting is the owner's
decision alone.

Labels: **[PROVEN]** CI-checked in this repo or arithmetic ·
**[CLAIM]** author/community statement · **[INFERENCE]**
follows from labelled premises.

Deliverable: `DECISION.md` in this directory — the one-page
owner decision — plus `run.py`, which censuses the pack state
and asserts the two files agree.

## Hypothesis

Seat 115's pack (12 entries, 11 live, short Q4/Q10b/Q11) is
stale in exactly one load-bearing place: seat 116 recovered
the exact signed text **[PROVEN in CI, ANALYSIS.md Batch 12:
variant joins=1222, trail=0, recid=0, four blank-line joins,
no trailing newline, headline/date and final sentence
included]**, so Q4 is ANSWERED_BY_RECORD and the posting
decision must be re-priced without its highest-value
question. Everything else in seat 115 — wording, etiquette,
fork map — carries over unchanged.

## Method

Read seat 115 (`QUESTIONS.md`, `FINDINGS.md`, `run.py`), the
Batch 12 results in `ANALYSIS.md` (116 z-recovery, 111/120
c-retirement, meta one seat left), seat 120's ranking of this
seat, and seat 050's park criteria. Then, in `DECISION.md`:
retire Q4 beside Q10, shrink the short post-ready text to
Q10b + Q11 verbatim, list the 10 remaining live questions,
price cost/benefit after z-recovery, give four owner options
with a recommendation (defer until after seat 121), and state
the park-criterion-2 consequence of each path. `run.py`
derives every count from an in-seat PACK data structure and
asserts DECISION.md agrees (register rows, census line,
options, anchors, short block verbatim with retired Q4/Q10
text absent, exactly 2 question marks in the block, no
programme-internal labels in the block, draft-only guardrails
in both files).

## Counts

- Pack: **12 entries, 10 live, 2 answered-by-record**
  (Q4 seat 116, Q10 seat 091). Live: Q1, Q2, Q3, Q5, Q6, Q7,
  Q8, Q9, Q10b, Q11.
- Short post-ready text: **2 questions** (Q10b, Q11), down
  from seat 115's 3. Full version: 10 questions.
- Owner options priced: **4** (defer / post short / post
  full / never).
- **Candidate family: none, honestly.** `generated=0`,
  `unique=0`, `oracle_checks=0`, `hits=0`, printed by
  `run.py`. No candidate grind, nothing scalar printed; this
  seat's deliverable is a decision, not a search.

## Verdict (CI-pending)

The pack's centre of gravity moved: with Q4 answered by
record, posting now spends the single polite-post allowance
on two leads already dying on internal evidence — meta, with
seat 121's exhaustion certificate ranked to settle it, and
`c`, already retired as a lead at seats 111/120 **[PROVEN
record]**. Recommendation in DECISION.md: **defer posting
until after seat 121**; if meta retires internally the pack
may never need posting, and if it does not, the two-question
short text remains available and better aimed. Park
criterion 2 stays unmet while unposted, at no programme cost
(park needs all three criteria; criterion 1 was reset by
116's proven sub-result, criterion 3 first comes due at seat
130, and the owner's standing order overrides parking
regardless). Posting plus silence would satisfy criterion 2
without parking anything; an answer would be a re-aiming /
unpark event. Q2 is narrowed, not retired: headline/date are
proven signed, unproven as payload **[INFERENCE from 116]**.

Traps honoured: no guessed asserts (every asserted string is
written verbatim in DECISION.md/FINDINGS.md by this seat); no
f-strings and no split f-strings in `run.py`; no keyword
kwargs anywhere; no scalar printed or committed; Q4/Q10
question text asserted absent from the copy-paste block so a
future edit cannot silently re-ask an answered question.

## Next step

Owner rules on options A–D in DECISION.md, or defers the
ruling until seat 121 reports. No seat may post, DM, or
contact the author on the basis of this pack; if the owner
ever posts, it is the short two-question text (or the full
ten), once, in-thread, and silence is final.
