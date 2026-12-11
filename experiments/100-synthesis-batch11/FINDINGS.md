# Seat 100 — Synthesis after Batch 09, Batch 11 ranking

Status: **designed, CI-pending.** No local execution was performed
(CI-only law). Counts below are exact by construction; verdicts
become final only when CI prints them on the integrating commit.
A hit prints `HIT` + family only — never the scalar, never a WIF.

Labels: **[PROVEN]** CI-checked in this repo or arithmetic ·
**[CLAIM]** author/community statement · **[INFERENCE]** follows
from labelled premises.

Conditional scope note: Batch 10 seats 091–099 are parallel work
and are not in this tree at HEAD `e165bab` (quoted-context recovery
for msg67146555 and pages 3–7, prior-puzzle generation script
retrieval and transfer, bit-reversed and Gray-code index order
reads, matrix transpose and anti-diagonal reads, emoji name
alphabetical rank stream, equivalence class representative glyph
stream, concatenated ZWJ segment-length stream, ink-coverage and
dark-ink fraction streams, three-artifact combination stream).
Every statement below is **conditional on seats 091–099 closing
negative** on those named lanes. Any live lead from 091–099
pre-empts this synthesis and the Batch 11 ranking — in particular
091 quoted context assigning the third-one line (and possibly the
cracking face), 092 author generation script against the
selection/order unknown, and 099 three-artifact combination
requiring all three artifacts as data. Lane titles here are seat
090's Batch 10 ranking; if a parallel seat's actual lane differs
from that plan, the conditional statements attach to the lane as
named, not to the seat number.

## State of the programme

**Unsolved, hits=0** across Batches 01–09 **[PROVEN,
ANALYSIS.md]**. Batch 09 (CI 48852690883 green first push, head
46571bf) closed unconditional: template ground-truth gate INVALID
(081, templates.json empty, glyph_claims=0, geometry half passed),
seeded RNG no signal (082, 43,362 order trials, best |rho|=0.2682
below the pre-registered 0.35 threshold), bbox corner/dimension/
aspect (083), H/h_y bitmask (084), colour channels (085, dead by
capacity: grey R=G=B on 99.47% of pixels), geometric arm pairing
(086, mutual 74/126, partner_other=126/126 — a genuinely new
correspondence, still hits=0), Unicode normalization (087, census
changed_rows=0 in all four forms), wallet-format `z` (088, 3,047
unique `z`, cumulative signed dead space past 76k variants),
angular sector/turn (089) and third-position streams (090).
157,501 generated / ~95,735 unique scalar checks + 3,047 unique
wallet-format `z`. Two Batch 09 facts change the shape of the
remaining work without changing any verdict. First, the one route
that could remove the single-transcription conditional — rendered
template ground truth — produced **no evidence either way**: the
gate is invalid, not negative, and seat 081 must not be cited for
or against any row. Second, H-as-operation is now closed in both
named forms (selector at depth 3, seat 079; bitmask subset
selection, seat 084), which is exactly what H-as-checkpoint
predicts. The proven core is unchanged and is re-anchored by
`run.py`: header 39; `s` significant bytes exactly
`5b890b292ba1abd9b1`, all odd, distinct; sel9 positions 11, 41, 43,
91, 137, 161, 171, 177, 217, all on arm A; sel9 codepoint low
bytes in ascending draw order == H body byte-for-byte, H on-curve
via `tools/oracle.py` decompress/compress roundtrip, prefix `03`,
no zero byte in H; arms 128/128; `mul_jac(1)` = generator control;
Batch 09 closure strings present in ANALYSIS.md (CI 48852690883,
157,501 generated, gate INVALID with glyph_claims=0, RNG/bbox/
H-bitmask/colour/pairing/normalization/wallet-z/angular/
third-position deaths, cumulative signed dead >76k, 4/15
unassigned with P1 > P6 > P5 standing, Q10 added to the unposted
author pack).

## Role re-audit (15 elements, after Batch 09, conditional on 091–099)

| Element | Status | Delta since seat 090 |
|---|---|---|
| Headline market sentence | **UNASSIGNED_STRICT** | Seeded-RNG lane (082) dead unconditional: headline numbers as seed material spent, no signal in 43,362 trials. Conditional three-artifact lane (099) would spend the signed text as a stream, not assign the sentence. Wording remains `z`-fodder only **[INFERENCE, seats 001/010]**; bounded repairs exhausted. |
| Headline tail ("no loose ends, no hashing") | POINTER | Unchanged. Instruction excluding hash constructions. The residue family tested in this seat is a modular reduction, not a hash, and is consistent with the pointer. |
| Date `2026/06/05` | **UNASSIGNED_STRICT** | Date-derived seeds spent inside the dead seeded-RNG lane (082). Digits carry no proven role, no named repair remains after it, and no conditional Batch 10 lane addresses the date. |
| Separator (17 `=`) | Z_FODDER | Unchanged. Boundary assigned, count 17 arbitrary; no Batch 09 or conditional Batch 10 lane assigns the count. |
| Extra LF | ASSIGNED | Wallet-format `z` census (088) dead unconditional, cumulative signed dead past 76k variants. Exact signed bytes still unpinned — the `z` fork remains the programme's hardest open fact, and no conditional Batch 10 lane is a `z` lane. |
| Coin | **UNASSIGNED_STRICT** | Coin-interior channel (064) dead in Batch 07; colour channels (085) now dead unconditional by capacity, so the coin gains no colour role either. Coin retired as data completely. |
| PGP `.\n` | POINTER | Unchanged. Packet selectors/pads dead (058) **[PROVEN]**; pointer at period+LF layout, no unique payload. |
| "This is a hint." | POINTER | Unchanged. Post-hoc meta-pointer, absent from signed text. The third-one line is the same class of statement and stays audited separately, not as a 16th element; conditional quoted-context recovery (091) is the only lane that could assign it, assumed negative. |
| Cracking face | **UNASSIGNED_STRICT** | Template gate INVALID (081): templates.json empty, glyph_claims=0, so even absence from the image is unconfirmed by that route — a weaker position than seat 090 assumed for the conditional lane. Referent unidentified. Conditional record recovery (091) could assign it from the thread, assumed negative. Batch 11 seats 101/102 are the image-side routes. |
| Shuffle/rotate 🔀🔄 | POINTER | Seeded-RNG lane (082) dead unconditional, spending the first concrete shuffle mechanism ever proposed. Conditional bit-reversed/Gray-code (093) and matrix transpose (094) lanes are the remaining exact-permutation mechanisms, assumed negative. Referent still unidentified. |
| Skin tones | ASSIGNED | Normalization forms (087) dead unconditional, census changed_rows=0 in all four forms — the named forms collapse nothing in this transcription. Template ground truth (081) invalid, so tones stay load-bearing **[PROVEN, seat 003]** and unconfirmed by glyph. MITM (047) stands. |
| Count 256 | ASSIGNED | Byte-index capacity stands. Seeded-RNG selection/order lane (082) dead unconditional, so how the 256 were selected and ordered stays unknown; conditional prior-script lane (092) is the remaining author-code route, assumed negative. |
| Arm structure | ASSIGNED | Bbox (083), colour channels (085), geometric pairing (086) and angular sector (089) dead unconditional. Pairing was a genuinely new correspondence (mutual 74/126, partner_other=126/126) and still hits=0 — the strongest arm-B data candidate yet, spent. Arm B's role is still the pipeline separator, still unproven as data. Conditional ink-coverage lane (098) assumed negative. |
| Point H | ASSIGNED | H-bitmask subset selection (084) dead unconditional, closing the last named H operation after H-as-selector (070, 079). Checkpoint reading stands; no small relation (015), mirror dead (032), not a checksum (028). |
| `s` byte order | EXPLAINED_TRACE | Unchanged. Sampling-order trace under P1; explained ≠ useful. Third-position streams (090) dead unconditional close the bounded third-reading without touching the trace. |

**Verdict:** strict "no useless information" stays **FALSIFIED,
conditional on the dead list**, with the same 4/15 elements
unassigned (headline market sentence, date, coin, cracking face)
as at seats 040, 050, 060, 070, 080 and 090. Batch 09 changed the
quality of the falsification, not its content: headline and date
lost their last parameter mechanism (082 seeds), the coin lost a
colour role it never had (085), and the cracking face lost even
the conditional image-absence check (081 invalid rather than
negative). Conditional on Batch 10, all four unassigned elements
have had every named, bounded, falsifiable repair spent, and the
only conditional lanes touching any of them (091 record recovery
for the cracking face, 099 signed-text stream) are record or
stream lanes, not role mechanisms. Retire the claim as rhetoric
for good; no further seat budget on element-role hunting without a
genuinely new named mechanism. Batch 11 proposes none — seats
101–103 are ground truth, human adjudication and author/record
routes, which can produce a mechanism, not role hunting, which
cannot.

## Author question pack Q1–Q10 — status

Q1–Q9 drafted at seat 050, Q10 (third-one referent) added at seat
090. **None posted, none answered** **[PROVEN, programme record]**;
posting is the owner's call and remains the one actionable park
item. `run.py` prints the pack shape and asserts every entry is
UNPOSTED. Fork map with Batch 09 narrowing:

| ID | Fork it decides | Status after Batch 09 |
|---|---|---|
| Q1 coin | Coin role | UNPOSTED. Interior (064) and colour (085) dead; a flavour answer retires the row, a data answer needs a mechanism no seat has named. |
| Q2 headline/date | Payload vs flavour | UNPOSTED. Seed material dead (082); both rows unassigned strict. |
| Q3 cracking face | Referent | UNPOSTED. Template gate invalid (081); conditional record recovery (091) is the non-author route. |
| Q4 signed bytes | Exact `z`; P6 necessity | UNPOSTED. Wallet census dead (088), cumulative dead past 76k. Still the highest-value either/or in the pack. |
| Q5 arm B | P1 vs P5; arm B role | UNPOSTED. Geometric pairing dead (086); arm B has no surviving data correspondence. |
| Q6 point H | Checkpoint intent (P1 core) | UNPOSTED. Selector (070, 079) and bitmask (084) both dead, consistent with checkpoint over operation. |
| Q7 k or d | Construction order; where the secret lives | UNPOSTED. Unchanged; decides which oracle lane matters. |
| Q8 normalization | Equivalence relation definition | UNPOSTED. Census changed_rows=0 (087); named forms collapse nothing here. |
| Q9 shuffle/rotate | Referent | UNPOSTED. Seeded shuffle dead (082); conditional exact permutations (093, 094) assumed negative. |
| Q10 third one | Referent of msg67146555 | UNPOSTED, added seat 090. Third-position streams dead (090); quoted-list reading untestable until conditional record recovery (091). Cheapest either/or in the pack. |

A "neither/flavour/bait" answer is as valuable as a "data" answer:
it retires a row honestly instead of leaving it unassigned (seat
050). Batch 11 seat 103 makes the pack post-ready — final wording,
fork map, short three-question version (Q4, Q10, Q6) — without
posting it.

## Surviving pipelines, re-ranked — P1 > P6 > P5 stands (conditional)

Definitions from seat 030; swap executed at seat 070, confirmed
unconditional after Batches 07, 08 and 09. Conditional on 091–099
closing negative, nothing in Batch 10 reorders the pipelines; the
three conditional lanes that could (091, 092, 099) are named as
pre-emption conditions above.

1. **P1 — subset rejection, H = checkpoint, `k` elsewhere.**
   Still the lead, unweakened. Evidence: all-odd `s` ⇒ all sel9
   on arm A (1/852 unrestricted successes, seat 030 simulation
   **[PROVEN]**); unsorted `s` as sampling order; H
   length+on-curve fit costs ~33 rejection tries; sel9 clean in
   the full-256 adjudication (059 **[PROVEN]**); H-as-operation
   closing negative in both named forms (selector 079, bitmask
   084) is consistent with H as checkpoint rather than as a
   further selection step. Weaknesses unchanged and one deepened:
   "`k` elsewhere" is still the least falsifiable clause in the
   programme, and the template gate INVALID verdict (081) means
   the one route that could remove the single-transcription
   conditional produced no evidence either way — every exact-form
   death stays conditional on one community transcription whose
   rows 9/52/244 are known non-RGI. *Falsifier:* a `k` extraction
   that requires arm-B/non-arm-A data, or ground-truth proof that
   sel9/arm-A transcription rows are wrong (Batch 11 seat 101
   unblocks that route; seat 102 is the human fallback).
2. **P6 — second channel encodes `d` or `z`.** Second by the
   executed swap, on necessity rather than evidence: `z` is
   unrecovered past 76k variants and the wallet-format census
   (088) is dead unconditional, removing the last cheap named `z`
   lane after BIP322 (072). Honest weakness, deepened again:
   P6's named second channels keep dying — coin interior (064),
   PNG filter/IDAT (069), ancillary payload empty by census fact,
   PGP selectors (058), `r`/hash160 selectors (054), colour
   channels (085), all unconditional. The promotion stays
   relative: P5 exhausted its named extractions, P6 has not
   exhausted its necessity. *Falsifier:* recovery of exact signed
   bytes removes P6's necessity entirely — still the single
   highest-value event short of a key hit, and Q4 asks it
   directly.
3. **P5 — arm-A assembly, arm B filler/second channel.** Third,
   with **no named extraction left** and now no arm-B
   correspondence either: geometric pairing (086) was a genuinely
   new arm-B correspondence and still hits=0, on top of
   assemblies (023), walks (034), length/gap (037),
   permutation-rank (038), sorted-set gaps (039), arm-pair bits
   (043), MITM assembly (047), parameter grid (065), equivalence
   graph (068), delta (071), CLDR keyword (075), modifier
   position (076), mean grey (078) and prefix-integral (080).
   *Re-promotion condition:* a new named arm-A extraction whose
   mechanism the dead list does not already cover. Batch 11 seats
   104–109 are full-256 stream lanes, not arm-A assemblies, and
   do not re-promote P5 even if one hits — a hit there would be a
   P1 completion (`k` elsewhere, found), which is the correct
   bookkeeping.

P2 (glyph rejection at fixed `s`), P3 (tone-tweak rejection) and
P4 (`k` is a sel9 transform) remain retired as seat-worthy: no
positive evidence, P4's space dead (021/022/027, reinforced by
047). No Batch 11 seat is allocated to them.

## Park-criteria evaluation (honest) — and why we do not park

Seat 050 pre-registered: park when (1) Batches 05 and 06 close
negative with no new proven sub-result, (2) the author does not
answer Q1–Q9 after at most one polite thread post, and (3) two
consecutive batches produce no live lead and no reduction of the
surviving pipeline set {P1, P5, P6}.

1. **Met, conditional.** Batches 05, 06, 07, 08 and 09 all closed
   negative with no role-changing proven sub-result **[PROVEN]**.
   Batch 09's facts — template gate invalid, RNG no signal,
   pairing census, normalization census — bound existing anchors;
   none changes a role or a pipeline, so they do not count as
   proven sub-results under seat 050's definition. Batch 10 seats
   091–099 are assumed negative here.
2. **Not met.** The author questions Q1–Q10 were drafted (050,
   090) but never posted; there is no answer and no refusal. It
   remains the one actionable park item: one short thread post,
   owner's decision. Batch 11 seat 103 removes the last excuse
   for delay by making the pack post-ready; it does not post it.
3. **Partly met.** No live lead in Batches 05–10 (10
   conditional), and the pipeline set {P1, P6, P5} has not
   reduced since the swap executed at seat 070. But the
   hypothesis space reduced again in Batch 09 — seeded RNG,
   bbox, H-bitmask, colour, geometric pairing, normalization,
   wallet `z`, angular and third-position lanes all closed
   unconditional. Reduction of space is not reduction of the
   set, so the criterion as written does not fire cleanly;
   rewriting it now to make it fire would be moving the
   goalposts, and this seat does not.

So park is **not triggered on the criteria alone** (criterion 2
unmet, criterion 3 partly met). Independently of that: **the
owner's standing order is to continue until solved, and that order
overrides the park criteria.** Parking is therefore not executed,
no seats are frozen, and Batch 11 is ranked below regardless.
Unpark triggers from seat 050 are unchanged and moot while the
standing order holds.

## Batch 11 ranking (seats 101–110)

Conditional on 091–099 closing negative; any live lead pre-empts.
Each seat is falsifiable and states why the dead list does not
already kill it. Explicitly **not** proposed, with reasons:
coin/headline/date/cracking-face role hunting (repairs exhausted
unconditional 064/065/077/082/085; seats 101–103 are ground truth,
human adjudication and author/record routes, not role hunting);
arm-A assembly re-runs in any covered form and unnamed sel9
transforms (P5 demoted until a new named extraction appears);
geometric pairing re-grids including partner index-delta streams
(086 dead); Kangaroo/interval DLP; hash grinding; meta-clue
revival; tone-mean re-tests; seeded-RNG re-grids (082 dead);
contiguous low-byte window re-runs (013 dead);
`r`/hash160/PGP/H byte-selector re-runs (054/058/070/079/084
dead); third-one re-grids (stride-3, third-selected,
third-operation and third-position forms dead 026/013/032/090;
only quoted-context recovery and Q10 remain, both already ranked).

1. **101 — Template data derivation and seat 081 rerun.** Derive
   templates.json from a pinned Twemoji v17.0 or Noto-class
   rendered set per the contract in that file, commit it as data
   with attribution, and rerun seat 081 unchanged; print the
   anchor gates and per-row verdicts, or a route-by-route
   boundary if no pinned set is obtainable. *Falsifiable:*
   populated templates passing anchor gates plus verdicts, or an
   explicit boundary per route. *Survives:* seat 081's gate is
   INVALID, not negative — templates.json empty, glyph_claims=0,
   geometry half passed — and this is the only named route that
   removes the single-transcription conditional under every
   exact-form death and the P1 falsifier. Ranked first because
   every other seat in the batch grinds under a transcription
   this seat could simply check.
2. **102 — Human adjudication sheet for suspect rows.** Print
   cell coordinates and a decision sheet for the adjudication
   suspects (arm A 2, arm B 5, seat 059), the non-RGI rows
   9/52/244 and the sel9 rows as controls; crops are delivered
   to the owner out of repo, never committed, and the owner's
   per-row verdict is recorded verbatim. *Falsifiable:* the
   named sheet plus recorded verdicts, or an explicit owner
   deferral. *Survives:* glyph shape re-ID (024) and the
   template gate (081) both failed as machines; the owner's eyes
   are the remaining adjudicator and have never been given the
   named suspect set as one bounded sheet. Conditional record
   recovery (091) is text, not image adjudication.
3. **103 — Author pack Q1–Q10 post-ready decision pack.** Final
   post-ready wording of Q1–Q10 with the fork map updated after
   Batch 09, a short three-question version (Q4, Q10, Q6) and
   the exact either/or each answer decides; the seat does not
   post it and prints the pack shape only. *Falsifiable:* pack
   shape with ten questions, fork map and short version all
   present. *Survives:* the pack has been unposted since seat
   050 and Q10 was added at seat 090 without final wording; park
   criterion 2 cannot fire until the owner can post in one step,
   and no grinding seat substitutes for an author either/or.
4. **104 — Second-difference streams.** Per-row second
   differences of first-codepoint and codepoint-sum values modulo
   256, full/reversed/arm orders, windows counted,
   first-difference control stream printed for comparison.
   *Falsifiable:* census plus counted set. *Survives:* seat 071
   closed first differences unconditional and named second
   differences as its untested residue; prefix-integral streams
   (080) are the inverse operation, not the second difference.
5. **105 — Concatenated ZWJ segment-head stream.** Every ZWJ
   segment head codepoint low byte in draw order as one
   concatenated stream, plus arm subsequences, windows counted
   with the segment census printed first so the stream length is
   derived, not assumed. *Falsifiable:* census plus counted set.
   *Survives:* seat 076 read per-row second and last segment
   heads, seat 090 the per-row third, conditional seat 097
   segment lengths; the concatenated heads are a longer stream
   no seat read.
6. **106 — Adjacent-row edit-distance stream.** Levenshtein
   distance and codepoint-multiset symmetric difference between
   consecutive rows, and between arm-consecutive rows, as one
   byte per adjacent pair, windows counted, distance census
   printed first. *Falsifiable:* census plus counted set.
   *Survives:* seat 043 packed pair relation bits for A/B pairs
   and seat 071 read value deltas; edit distance between
   neighbouring sequences is a different quantity and is not
   named in the dead list.
7. **107 — Recurrence-gap stream.** Per row, distance to the
   previous occurrence of the same 153-class, same 129-class and
   same stripped base, sentinel 0 when first occurrence, full
   and arm orders, windows counted, first-occurrence census
   printed first. *Falsifiable:* census plus counted set.
   *Survives:* seat 053 read novelty bits and seat 057 first/last
   occurrence positions; the gap to the previous occurrence
   itself was never the stream.
8. **108 — Per-cell distinct-grey and grey-entropy streams.**
   Per image cell, distinct grey-level count and grey histogram
   entropy quantized to bytes at pre-registered scales, draw and
   arm orders, windows counted, census printed first.
   *Falsifiable:* census plus counted set. *Survives:* seat 029
   used grey histograms for tone inference, 046 modal/centre
   grey, 078 mean grey, 085 colour channels and conditional 098
   thresholded ink fraction; distinct count and entropy are
   distinct measured quantities from every luminance statistic.
   Transcription-immune, like 060/063.
9. **109 — Name token-length concatenated stream.** Every name
   token length in draw order as one byte per token, plus arm
   subsequences, windows counted with the token census printed
   first so the stream length is derived, not assumed.
   *Falsifiable:* census plus counted set. *Survives:* seat 055
   read name-token dictionary ids and initials, 040 whole-name
   length metrics and conditional 095 whole-name rank; the
   concatenated token lengths are a longer stream no seat read.
   Ranked ninth honestly: name-derived streams have no positive
   prior beyond seat 066's weak `name_alpha` signal.
10. **110 — Synthesis and Batch 12 ranking.** Role table
    re-audit after Batch 11, template and adjudication verdicts
    folded in, pipeline re-rank, park criteria re-evaluated under
    the standing order; Batch 12 seats ranked with falsifiers.
    *Falsifiable:* updated role table with unassigned set stated,
    pipeline order stated, park verdict stated — all three must
    print. *Survives:* synthesis seats
    030/040/050/060/070/080/090/100 each re-tested the verdict
    against new batches; 110 does the same for Batch 11.

## New candidate family (not in the dead list)

**Prime-modulus residue streams.** Why it survives: the low byte
is the residue of the codepoint value modulo 256 and is dead
(seats 009/013); first differences modulo 256 are dead (071);
prefix sums and prefix XOR modulo 256 are dead (080); delta,
rank, selector and fold forms all reduce modulo 256 or read the
low byte directly. The residue of the **full** codepoint value
under a prime modulus below 256 was never read as a stream. The
signed text itself says "modular values" **[CLAIM, artifact
text]**, and the rule is a one-line author-script reduction with
no hashing **[INFERENCE]**, consistent with the headline tail
pointer. It is also the natural completion of the modulus axis:
every prior stream fixed the modulus at 256 by construction and
varied everything else.

Construction: per row, two values — first codepoint, and sum of
codepoints — each reduced modulo m for m in the four largest
primes below 256 (251, 241, 239, 233), over full, reversed-full,
arm-A and arm-B orders; every 32-byte window read big- and
little-endian. Controls asserted are synthetic residue identities
only, plus stream length and the arithmetic bound max residue
below m; distinct-residue census counts are printed by CI and
deliberately **not** asserted: their values are unknown before
CI, and a guessed assert would invalidate the run for no
information.

| Family | Construction | Generated |
|---|---|---|
| `mod251_first`, `mod241_first`, `mod239_first`, `mod233_first` | (225 + 225 + 97 + 97) windows × 2 byte orders each | 1,288 each |
| `mod251_sum`, `mod241_sum`, `mod239_sum`, `mod233_sum` | (225 + 225 + 97 + 97) windows × 2 byte orders each | 1,288 each |

Total generated **10,304** (asserted in code, per family and in
total); unique count, oracle muls (= unique, asserted under
11,000 — guaranteed since unique cannot exceed generated) and
hits printed by CI. Each unique candidate is checked once with
`mul_jac` as both `k` (`x mod n == r`, z-free) and `d` (target
pubkey). Controls asserted: header 39, `s` bytes exactly
`5b890b292ba1abd9b1` and all-odd/distinct, sel9 exact positions
and all arm A, sel9 body == H byte-for-byte, H on-curve via
`tools/oracle.py` decompress/compress roundtrip, H has no zero
byte, `mul_jac(1)` == generator, arms 128/128, Batch 09 closure
anchors, residue synthetic controls, role/author-pack/pipeline/
park/Batch-11 pack shape (including the 4/15 unassigned set, ten
UNPOSTED author questions and the P1 > P6 > P5 order). Any control
failure invalidates the run. Expected: `hits=0`, exit 0, well
under the 45 s seat limit (~10.3k Jacobian muls worst case; seat
083 ran ~22.9k unique in Batch 09).

Traps and honest limits, stated so no future seat over-claims this
family in either direction:

- **Modulus choice.** The four largest primes below 256 are this
  seat's pre-registration, not an author-named constant. A
  negative closes exactly {251, 241, 239, 233} for the two value
  forms above; other moduli (255, 257 truncated, small primes)
  are residuals, and expanding into them needs a named reason,
  not completeness — the parameter-grid warning of seats
  065/077 applies.
- **Information loss.** Residues discard the quotient, so the
  stream is many-to-one in the codepoint value; distinct-residue
  census prints make the surviving alphabet visible instead of
  assumed. A hit would still be exact — the oracle decides — but
  the prior is a reading-rule prior, not a capacity argument.
- **Transcription conditional.** Like every exact-form family
  since seat 002, a negative is conditional on the single
  community transcription, rows 9/52/244 included; Batch 11 seat
  101 is the route that removes that conditional.
- **Scope of a negative.** It closes prime-modulus residue
  windows in exactly the forms above. It does not close
  "modular values" as a phrase: modular arithmetic in the
  construction itself (the ECDSA algebra) is already proven, and
  other modular reading rules would need their own named seat.

Keyword-kwarg trap grep over `run.py` and this file: clean
(verified by grep before delivery). No f-strings in `run.py`.
