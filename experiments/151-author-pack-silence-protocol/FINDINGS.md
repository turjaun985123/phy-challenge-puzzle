# Seat 151 — Author pack silence protocol

Status: **designed, CI-pending.** No local execution was performed
(CI-only law; write + grep + parse only). Counts are exact by
construction and become final only when CI prints them on the
integrating commit. **DRAFT ONLY — DO NOT POST; nobody was
contacted and nothing posted from this seat.** Posting or
declining is the owner's decision alone; this protocol is dormant
until the owner rules.

Labels: **[PROVEN]** CI-checked in this repo or arithmetic ·
**[CLAIM]** author/community statement · **[INFERENCE]** follows
from labelled premises.

Deliverable: `PROTOCOL.md` in this directory — final post text,
pre-registered response triage, silence clock, and decline /
silence-expiry closure certificate templates — plus `run.py`,
which verifies the pack contents against repo files and that the
protocol structure matches the counts below.

## Hypothesis

Seat 150 ranked this seat first in Batch 16: seat 141 recommended
GO_POST_SHORT (seat 135's Q10b/Q11/Q7/Q5 with Q9 appended), seat
141's deferral expiry at seat 150 has passed, and park trigger
(c) — pack posted with silence or owner declines outright —
cannot be evaluated until one of those is actual **[PROVEN
record: ANALYSIS.md Batch 15; seat 150 trigger (c) NOT MET on
actuals, pack not posted, no decline recorded]**. The hypothesis
this seat tests by construction: the remaining risk of the pack
is no longer the questions (settled at 135/141) but post-hoc
drift — silence re-read as confirmation, a partial answer
re-asked, a decline treated as deferral, a second post. A
pre-registered protocol with fixed triage categories, branch
codes, a passive silence clock, and closure certificates removes
that drift whichever way the owner rules, at zero goodwill cost
while dormant **[INFERENCE]**.

## Method

Read README.md, the ANALYSIS.md tail (Batches 13–15), seat 135
(`FINDINGS.md`, `POST.md`), seat 141 (`FINDINGS.md`,
`GO_NOGO.md`), seat 150 `FINDINGS.md` (Batch 16 ranking, seat
151), and seat 115 `QUESTIONS.md` (Q9 verbatim wording). In
`PROTOCOL.md`: fixed the final block as seat 141's five-question
text (135 four verbatim and in order + Q9), with seat 135's
four-question version retained as an explicit owner alternative,
never both; gated the protocol on two owner branches (POST /
DECLINE), with further deferral named as a new owner ruling that
leaves the protocol dormant rather than a third branch;
pre-registered 7 response-triage categories (silence, full,
partial, refusal/removal, ambiguous, new information, non-author)
with a fixed capture-then-code order; assigned 23 per-question
branch codes so every answer shape — including partial negations
and per-question silence — has a code decided in advance; fixed
4 conflict rules (anchored Q11 governs the c fork; steps revives
meta only outside seat 121's op set; both-arms does not by itself
invalidate seat 137; none-directly changes assembly shape, not
the exact-z algebra); set a passive silence clock (T0 recorded
by the owner in UTC, read-only checks at T+7d/T+30d/T+90d, expiry
closes the external lane by silence and settles only trigger
(c)'s component, late replies still triaged and supersede the
certificate); listed 6 forbidden actions (second post, direct
contact, follow-up of any kind, proxy posting, silence-as-
confirmation, decline-as-deferral); and drafted decline and
silence-expiry closure certificate templates plus a response
record template, each marked template-only. `run.py` verifies
pack contents against repo files with whitespace-normalized
needles (bold markers and backticks stripped, so line wrapping
cannot break an assert): meta/c retirements and GO_POST_SHORT in
ANALYSIS.md, seat 150's ranking and trigger (c) wording, seat
141's GO verdict, seat 135's pack state and register
dispositions (4 SHORT, 6 EXCLUDED_LIVE, 2 STRUCK_ANSWERED), and
Q9's wording in seat 115. It asserts the final block equals seat
141's block modulo wrapping, five questions in order, exactly 5
question marks, struck Q4/Q10 text absent, no programme-internal
labels in the block, every triage/branch/conflict/checkpoint/
template/forbidden count below, and the draft-only guardrail in
both files.

## Counts

- Pack: **12 entries, 10 live, 2 answered-by-record** (Q4 seat
  116, Q10 seat 091), struck; seat 135 register dispositions
  asserted from repo file: 4 SHORT, 6 EXCLUDED_LIVE,
  2 STRUCK_ANSWERED.
- Final block: **5 questions** — Q10b, Q11, Q7, Q5, Q9 — exactly
  5 question marks; remaining excluded live **5** (Q1, Q2, Q3,
  Q6, Q8); 5 + 5 + 2 = 12.
- Owner branches: **2** (POST / DECLINE); deferral is dormant,
  not a branch.
- Response triage categories: **7** (R0–R6).
- Per-question branch codes: **23** (Q10b 4, Q11 4, Q7 6, Q5 4,
  Q9 5), each asserted exactly once in `PROTOCOL.md`.
- Conflict rules: **4** (C1–C4). Silence checkpoints: **3**
  (T+7d, T+30d, T+90d). Closure certificate templates: **2**
  (decline, silence-expiry). Forbidden actions: **6** (F1–F6).
- **Candidate family: none, honestly.** `generated=0`,
  `unique=0`, `oracle_checks=0`, `hits=0`, printed by `run.py`.
  No candidate grind, nothing scalar printed; this seat's
  deliverable is a protocol, not a search.

## Verdict (CI-pending)

**Protocol ready; owner gate is the only open step.** The final
text is frozen (byte-equal to seat 141's block modulo wrapping),
and every post-ruling outcome now has a pre-registered handling:
silence runs a passive 90-day clock and then closes the external
lane by certificate without moving any fork; a full or partial
answer is coded per question with unanswered forks silent and
never re-asked; refusal or removal closes the lane; ambiguity is
coded only as far as it is explicit; new author information is
triaged on its merits; non-author replies count for nothing.
Decline closes the lane immediately by certificate. Either
closure satisfies only the (c) component of seat 150's park
triggers, for seat 160 to evaluate — parking itself remains a
recommendation the standing order overrides. This seat does not
re-litigate seat 141's GO: if the owner posts, the protocol
bounds the cost to the one post; if the owner declines, the
certificate makes the decline final and legible instead of
another deferral. Silence remains the likeliest outcome of
posting **[INFERENCE from seats 135/141]** and, under this
protocol, decides no fork and licenses no second attempt.

## Next step

Owner rules POST or DECLINE (or explicitly defers again with a
new trigger, leaving the protocol dormant). No seat may post, DM,
or contact the author on the basis of this pack. If posted, the
owner records T0 and the URL, passive checks run at the three
checkpoints, and any reply is captured verbatim and coded under
R0–R6 in the next synthesis seat; a Q10b/Q11 yes resurrects
exactly one retired lead each and still requires a reproduced
hit, Q7 names or negates the oracle lane, Q5 both-arms forces a
new named arm-B correspondence, Q9 settles the shuffle/rotate
referent. If declined or silence expires, the matching template
is filled in and the external lane is closed; batches continue
on internal evidence under the standing order either way.

## Traps and honest limits

- **Clock lengths are convention, not measurement.** T+7d/30d/90d
  are pre-registered bookkeeping lines chosen so expiry lands
  well inside the programme's batch cadence; no author response
  rate is estimated, expiry is never communicated to the author,
  and a late reply supersedes the silence certificate.
- **Passive checks still cost attention.** Three read-only thread
  checks are the minimum that distinguishes silence from a missed
  reply; they must stay read-only — any signal to the thread
  breaks F3.
- **Branch codes cannot capture every wording.** R4 exists
  precisely for answers the codes do not fit; forcing an
  ambiguous reply into a branch code is the failure mode the
  capture-verbatim-first order exists to prevent.
- **Leading/compound/overlap risks** (Q10b/Q11 favoured reading
  first, Q7 compound, Q7/Q11 overlap) carry over from seats
  135/141 unchanged; conflict rule C1 and the partial code bound
  their damage, and any yes still needs a reproduced hit.
- **Transcription conditional.** Transcription truth is NOT
  established (131/142); Q5/Q9 presuppose the community
  transcription and no answer validates it.
- **Answered-question relapse.** Q4/Q10 text is asserted absent
  from the final block by `run.py`, as at seats 125/135/141.
- **Templates are not records.** Both certificates are marked
  template-only and asserted as such; a filled certificate is a
  future seat's record of an actual owner ruling, never this
  seat's claim.
- **Silence decides nothing.** Unposted, declined, or
  unanswered, meta and c stay retired and Q7/Q5/Q9 stay open.

Keyword-kwarg trap grep over `run.py` and this file: clean
(verified by grep before delivery). No f-strings in `run.py`.
