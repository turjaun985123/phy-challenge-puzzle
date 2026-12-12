# Seat 151 — Author pack silence protocol (owner-gated draft)

**DRAFT ONLY — DO NOT POST from this seat. Nobody was contacted;
nothing posted.** This protocol is dormant until the owner rules.
No seat may post, DM, or contact the author on the basis of this
document; posting, if ever, is the owner's own act, once, in-thread,
never by DM, never repeated, never followed up. The author has
asked people to stop sending DMs and LLM essays and says everything
required is in the first post [CLAIM, 2026-08-28 record], and no
author post after 2026-11-18 is in the censused record (seat 091).

Why this seat exists: seat 141 recommended GO_POST_SHORT — seat
135's short pack (Q10b/Q11/Q7/Q5) with Q9 appended as item 5 — and
seat 150 ranked this seat first in Batch 16 because park trigger
(c) cannot be evaluated until posting or decline is actual. Seat
141's deferral expiry (seat 150) has passed with no owner ruling
recorded in the tree: the pack is not posted and no decline is
recorded (seat 150, trigger (c) NOT MET on actuals). This protocol
pre-registers everything that happens after either ruling, so that
silence, a partial answer, or a decline cannot be re-interpreted
after the fact. Pack state: 12 entries, 10 live, 2 answered by
record (Q4 seat 116, Q10 seat 091, struck — must not be asked).
The final block asks 5; the other 5 live questions (Q1, Q2, Q3,
Q6, Q8) stay excluded; 5 + 5 + 2 = 12.

## Owner gate — two branches, protocol dormant until ruled

- **Branch POST (seat 141 option A).** The owner posts the final
  block below once, in-thread, exactly as drafted, and records T0
  (below). The silence clock and response triage then govern. If
  the owner explicitly prefers seat 135's four-question version
  instead, Q9 is coded not-asked and everything else in this
  protocol is unchanged; the two versions are never both posted.
- **Branch DECLINE (seat 141 option C).** The owner declines
  outright and Template A is filled in. The external lane closes
  by decline; no clock starts.
- **Further deferral** is a new owner ruling with a new named
  trigger, not a branch of this protocol: the protocol stays
  dormant, the external lane is neither open nor closed, and
  trigger (c) stays unevaluable. No seat may treat silence from
  the owner as either branch.

## Final post text (seat 135 four verbatim + Q9, per seat 141)

<!-- BEGIN FINAL COPY-PASTE -->
Five short either/or questions, if you are willing — yes/no is
enough, answer any or none, and no answer is fine too:

1. For "gvonys fhelucrM kbZ", are the three clues about steps
   to take with the image or signature, rather than about
   decoding the letters?
2. Was "This is a hint." endorsing c = d/k as the encoded
   unknown, or was it pointing at something else?
3. Does the image encode the nonce k, the private key d,
   c = d/k, or none of these directly?
4. Is one spiral arm the data and the other filler, or do both
   arms carry data?
5. Did the shuffle and rotate emojis point at the order the
   nine bytes are read in, or at the whole spiral?
<!-- END FINAL COPY-PASTE -->

The block carries no programme-internal labels, seat numbers, or
dead-family counts. It is posted exactly once or not at all; it is
never edited into a second version, never quoted back at the
author, and never sent by DM, email, or any other channel.

## Pre-registered response triage

Applied in this order to anything that appears after T0:
(1) verify authorship — the reply is from the original author's
account, in-thread; anything else is not an author answer.
(2) Capture verbatim text, URL, and timestamp before interpreting.
(3) Classify into exactly one triage category below.
(4) Code each of the five questions independently into exactly
one branch code; a question the author does not address is coded
silent for that fork, never inferred from another answer.
(5) Apply the conflict rules. (6) Record the coding in the next
synthesis seat; shared files change only through the integrator.
No answer solves anything alone: any yes re-aims seats and still
needs a reproduced hit before it confirms anything.

| Code | Category | Protocol consequence |
|---|---|---|
| R0 | No author reply (silence) | Clock runs; no fork moves; no follow-up of any kind |
| R1 | Author answers all five | Code five branches; clock stops; no reply post |
| R2 | Author answers a subset | Code answered branches; rest silent; clock stops — a partial answer is final, the remainder is never re-asked |
| R3 | Author declines, says it is already in the first post, thread locked, or post removed | External lane closed by refusal/removal; clock stops; never repost elsewhere |
| R4 | Author reply ambiguous or partial-branch (e.g. a negation without naming the branch) | Code only what is explicit; ambiguous forks stay open; no clarifying follow-up |
| R5 | Author posts new information not addressed to the questions (new hint, edited first post, post elsewhere) | Triage the new information on its merits; code a question branch only if explicitly answered; author activity elsewhere does not reset or extend the clock |
| R6 | Non-author reply, or unverifiable/impersonator account | Not an author answer; no engagement; clock unaffected; a claimed derivation is judged only by reproduction, like any community lead |

### Per-question branch codes (23)

| Question | Branch codes | What each branch decides |
|---|---|---|
| Q10b meta steps or letters | `Q10b-STEPS` `Q10b-LETTERS` `Q10b-OTHER` `Q10b-SILENT` | Steps revives meta only outside seat 121's declared 25-op set and still needs author-named steps plus a reproduced hit; letters buries meta finally; other/silent leave meta retired |
| Q11 c endorsement | `Q11-C_YES` `Q11-SOMETHING_ELSE` `Q11-OTHER` `Q11-SILENT` | Yes makes c the primary oracle lane (sole revival route); something-else confirms the retirement; other/silent leave c retired |
| Q7 encoded unknown | `Q7-K` `Q7-D` `Q7-C` `Q7-NONE` `Q7-PARTIAL` `Q7-SILENT` | K completes the solve shape by algebra with exact z once k is found; D/C name the oracle lane; none-directly kills stream-to-scalar shape and re-aims to indirect assembly; a bare negation is partial and must not be recorded as naming the unknown |
| Q5 arm filler or data | `Q5-ONE_ARM` `Q5-BOTH_ARMS` `Q5-OTHER` `Q5-SILENT` | One-arm confirms the operating assumption behind arm-A-only deaths; both-arms forces a new named arm-B correspondence and a re-read of arm-A-only deaths — it does not by itself invalidate seat 137's closure; other/silent leave Q5 open. No arm answer validates the transcription, whose truth is still NOT established |
| Q9 shuffle/rotate referent | `Q9-NINE_BYTE` `Q9-WHOLE_SPIRAL` `Q9-BOTH` `Q9-NEITHER_OTHER` `Q9-SILENT` | Nine-byte makes s byte order payload and weakens the P1 trace reading; whole-spiral keeps a spiral permutation reading alive; both/neither-other recorded as stated; silent leaves Q9 open. Neither branch names an extraction |

### Conflict rules (4)

| Code | Rule |
|---|---|
| C1 | Q11 is anchored to a specific author post and governs the c fork over the general Q7; a Q7/Q11 conflict is recorded verbatim, never resolved by preference |
| C2 | A steps answer revives meta only outside the retired op set; a nine-byte Q9 answer alone does not revive meta, and a steps answer alone does not settle Q9 |
| C3 | A both-arms Q5 answer reopens the search for a named correspondence; seat 137's tested-dead correspondences stay dead until a new named one is tested |
| C4 | A none-directly Q7 answer changes the assembly shape, not the algebra: exact z stays known and unique in scope, and any candidate still decides by the oracle |

## Silence clock (starts only if the owner posts)

T0 is the posting timestamp in UTC, recorded by the owner with
the post URL and the exact text posted. Checks are passive reads
of the thread only — no bump, quote, like, edit, DM, or any other
signal to the author or the thread.

| Checkpoint | Action |
|---|---|
| T+7d | Passive check; record author-reply present/absent with date. Silence so far decides nothing |
| T+30d | Passive check; record again. Interim silence is not evidence for or against any reading and licenses no action |
| T+90d | Passive check; if still no author reply, silence is final for programme purposes: fill Template B, external lane closed by silence |

At expiry, meta and c stay retired, Q7/Q5/Q9 stay open, and no
fork has moved; what expiry settles is only the external lane
itself and seat 150's park trigger (c) component (posted with
silence), for seat 160 to evaluate under the fixed (a)(b)(c)
triggers — the owner's standing order to continue overrides
parking regardless. A genuine author reply after expiry is still
triaged normally under R1–R5 and supersedes the silence
certificate; expiry is a programme bookkeeping line, never a
deadline communicated to the author and never a reason to chase.
An author reply at any point stops the clock; the remaining
checkpoints are cancelled, not converted into follow-ups.

## Forbidden after either branch (6)

| Code | Never |
|---|---|
| F1 | A second post, repost, or edited re-ask, in any thread |
| F2 | A DM, email, or any direct contact with the author |
| F3 | A follow-up nudge, bump, quote, or thank-you post under this protocol |
| F4 | Asking a community member to relay the questions (proxy posting) |
| F5 | Reading silence, refusal, or a partial answer as confirmation of any reading |
| F6 | Reinterpreting a decline as deferral, or owner silence as consent to post |

## Closure certificate templates (2)

### Template A — decline closure certificate

TEMPLATE ONLY — not a record that anything was posted or declined.

```
EXTERNAL LANE CLOSURE — DECLINE
Owner decision: DECLINE (seat 141 option C), date <YYYY-MM-DD UTC>
Pack closed unposted: seat 151 final block, 5 questions
  (Q10b/Q11/Q7/Q5/Q9); pack 12 entries, 10 live, 2 answered.
Fork states at closure: meta retired (121), c retired,
  Q7/Q5/Q9 open, transcription truth NOT established.
Park trigger (c) component: satisfied by outright decline
  (seat 150 definition); (a) and (b) untouched by this
  certificate; standing order to continue overrides parking.
Reopening: only by explicit owner reversal naming this
  certificate. No seat may post, proxy-post, or treat this
  decline as deferral.
Owner: <name/handle>  Recorded by seat: <seat>
```

### Template B — silence-expiry closure certificate

TEMPLATE ONLY — not a record that anything was posted or declined.

```
EXTERNAL LANE CLOSURE — SILENCE
Posted by owner: T0 <YYYY-MM-DD HH:MM UTC>, URL <post URL>,
  text = seat 151 final block (5 questions), posted once.
Passive checks: T+7d <date, absent>, T+30d <date, absent>,
  T+90d <date, absent>. No follow-up was sent (F1-F6 held).
Fork states at closure: meta retired (121), c retired,
  Q7/Q5/Q9 open; silence confirmed no fork.
Park trigger (c) component: satisfied by posted-with-silence
  (seat 150 definition); (a) and (b) untouched; standing
  order to continue overrides parking.
Late author reply: triage under R1-R5; this certificate is
  superseded, not defended. No chase is licensed by expiry.
Owner: <name/handle>  Recorded by seat: <seat>
```

## Response record template

```
AUTHOR REPLY RECORD
Category: <R1/R2/R3/R4/R5>  Timestamp: <UTC>  URL: <post URL>
Verbatim: <exact author text, unedited>
Branch codes: Q10b=<code> Q11=<code> Q7=<code> Q5=<code> Q9=<code>
Conflicts: <C1-C4 applied, or none>
Consequence: <seats re-aimed; reproduced hit still required>
Clock: stopped at <date>; remaining checkpoints cancelled.
```
