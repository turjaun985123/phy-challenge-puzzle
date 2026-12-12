# Seat 148 — Flavour disposition final certificate

Status: **designed, CI-pending.** No local execution was performed
(CI-only law; write + grep + parse only). Counts below are exact by
construction; the certificate becomes final only when CI prints it
on the integrating commit. Generated=0, so no hit is possible and
nothing here can print a scalar or a WIF.

Labels: **[PROVEN]** CI-checked in this repo or arithmetic ·
**[CLAIM]** author/community statement · **[INFERENCE]** follows
from labelled premises.

## Hypothesis

Seat 140 ranked this eighth in Batch 15: *"148 — Flavour
disposition final certificate. If 136/139 negative: coin, cracking
face, shuffle/rotate, PGP pointer retired-as-flavour with evidence
list; strict verdict restated. Survives: ends perpetual role
hunting over the residue."* Seat 140 also fixed the scope: "148
restates the strict verdict, it does not re-hunt them."

Both conditions are now **actual, not conditional** **[PROVEN,
ANALYSIS.md]**: Batch 14 closed (CI run 48918456867 green, head
e5e4a6c, key hits=0, 33,198 generated / 27,058 unique) with

- **Coin + cracking face RETIRE_AS_FLAVOUR_BOTH (136):** new rim
  signals no primary detector, coin gate fail, coin_generated=0;
  cracking-face forms 556 generated / 394 unique, hits=0;
  certificate revival only via author input or new named signal;
  pointer readings not retired.
- **Image-channel gate (139):** assignment v2 STABLE, covered
  252/256, 6 channels gated=0, NO_GATE_CERTIFICATE, generated=0 —
  on top of **129 NO_SIGNAL_CERTIFICATE** (9 channels, 24 tests,
  15,992 permutation shuffles, gated=0, generated=0; grey/coin/name
  measurement retired-as-data at those gates).
- **Meta RETIRED as steps-exhausted (121)** actual: declared
  25-op set, 22,385 generated / 9,249 unique, k/d/c hits=0;
  revival needs an op outside the set or author Q10b.

This seat therefore issues the final certificate: four elements
dispositioned with a grep-asserted evidence list, the strict
verdict restated, and **generated=0** — no seat named an untested
bounded candidate form for any of the four (residual gaps below
are gate-blocked widenings or interpretations, each with its
revival gate), so inventing candidates here would be the
perpetual role hunting this certificate exists to end.

## Method (`run.py`, CI only, pure stdlib, deterministic)

- **Anchors asserted (proven only):** header 39; 9 significant
  `s` bytes `5b890b292ba1abd9b1` all odd/distinct; sel9
  11, 41, 43, 91, 137, 161, 171, 177, 217 all arm A; sel9 low
  bytes == H body, on-curve, prefix `03`, no zero byte; arms
  128/128; cracking face U+1FAEB absent from the transcription
  (136 presence census, transcription-conditional).
- **Evidence needles:** 44 exact strings (coin 18, cracking face
  9, shuffle/rotate 10, PGP pointer 7), each copied from the file
  it is asserted against — ANALYSIS.md, HINTS.md, and the
  FINDINGS.md of seats 121/128/129/136/139/140 — bold markers and
  punctuation included, plus 3 Batch-14 closure needles and 7
  seat-140 mandate needles. A synthetic selftest proves the
  needle checker catches a missing string (a checker that cannot
  fail certifies nothing).
- **Role-table arithmetic:** seat 140's 15-element table restated
  as data; the strict count is computed from it (only
  UNASSIGNED_STRICT rows count), not asserted from prose.
- **Residual-gap classification:** seat 136's named gaps (plus
  keyed shuffles and PGP sliding windows) each classified with
  why no candidate family is owed.

| Quantity | Value |
|---|---|
| Evidence needles | **44** (18/9/10/7) + 10 closure/mandate |
| Role-table elements | **15** |
| Strict unassigned | **2/15** (computed) |
| Residual gaps classified | **8** |
| **Generated / unique / hits** | **0 / 0 / 0 by construction** |

Prefixes: `ANCHOR`, `SELFTEST`, `CLOSURE`, `EVIDENCE`,
`ROLE_TABLE`, `RESIDUAL`, `CERTIFICATE`, `VERDICT`, `CANDIDATES`,
`SUMMARY`. Budget: file reads + a few point multiplications,
well under 60 s, exit 0.

## Dispositions

| Element | Final disposition | Evidence core | Revival gate |
|---|---|---|---|
| Coin | **RETIRED_AS_FLAVOUR** (data channel) | Interior dead (064), colour dead by capacity (085), rim-tick no primary detector + gate fail (119), no-signal certificate (129), new rim census gate fail + coin_generated=0 (136), image gate closed (139) | Author input naming the coin, or a genuinely new named signal passing a pre-registered gate. Pointer readings were never retired (136) |
| Cracking face | **RETIRED_AS_FLAVOUR** (encoding) | Chronology postdates the image (Emoji 18.0 vs author post; 008/136), U+1FAEB absent from transcription, role forms 556/394 hits=0 under k/d/c/k_to_d with exact z (136), no-signal (129) | Author input, or a genuinely new named signal. Pointer semantics ("masking → reveal") survive as interpretation, not encoding |
| Shuffle/rotate 🔀🔄 | **RETIRED_AS_POINTER_PROCESS** | Deleted-post claim is second-hand **[CLAIM]**; shuffle/rotate families dead (9,401 attempts, Batch 02); meta home retired — riffle_shuffle and the 12 rotate/value ops are inside seat 121's exhausted declared set; seat 140 reclassified POINTER_PROCESS (shuffle = subset sampling, rotate = spiral arms under P1 **[INFERENCE]**) | Author Q9 answer, or an operation outside the 121 set / Q10b. The process reading is inference, not payload, and is not certified as author intent |
| PGP `.\n` pointer | **RETIRED_AS_POINTER_ONLY** | Plaintext proven (007, MDC-verified, password `already mentioned`); packet selectors/pads dead (058: 11,428/6,359); second-channel residual `pgp_pad_reverse_le` dead in 128 closure (9,692/6,594); missing-character reading denied by author | Author input on what period+LF instructs, or a genuinely new named bounded form. Pointer semantics were never an encoding claim |

## Strict verdict restated

Strict "no useless information" stays **FALSIFIED, conditional on
the dead list, by 2/15 elements** — coin and cracking face, now
flavour-certified with a closed evidence list instead of an open
hunt. Shuffle/rotate and the PGP pointer do **not** add to the
strict count: seat 140's table carries them as POINTER_PROCESS
and POINTER respectively (a process/pointer assignment, however
weak, is an assignment), and this certificate retires their
encoding readings without upgrading the pointer readings to
proven author intent. The falsification is conditional exactly
as seat 140 stated it: on dead-list accuracy and on the single
community transcription (rows 9/52/244 suspect; U+1FAEB absence
inherits it).

What this certificate does **not** claim: that the author put
nothing in these four elements in any conceivable reading; that
pointer/process readings are correct; or that a future author
answer (Q1/Q3/Q9, Q10b) could not revive any of them. It claims
the tested encoding space is closed, the gates that governed
further grinding failed, and no named bounded form remains owed.

## Residual gaps (named, none owed a candidate family)

Coin signals beyond the nine measured; coin-symbol texture/OCR
(named in 136 as residual only, explicitly not a lead without
printed structure — the gate failed); rim bands inside 0.70R as
angular series (radial profile already covered radially);
detrend widths/thresholds other than 136's (parameter widening of
a failed gate — the cherry-picking route 136 pre-registered
against); tick-to-emoji alignment for the new signals (owed only
if the 136 gate passed; it failed); cracking-face pointer
semantics (interpretation, no candidate form exists); keyed
shuffles (unbounded without a named key source; Q9/Q10b route);
PGP sliding windows beyond 128 (grinding widening 128 excluded).
Each becomes a lead only through its element's revival gate —
author input or a new named signal with a pre-registered test —
never through another reading of the same measurements.

## Verdict (CI-pending)

- **Certificate prints** (all 54 needles asserted, role-table
  arithmetic holds) → `FLAVOUR_FINAL_CERTIFICATE`: coin and
  cracking face RETIRED_AS_FLAVOUR, shuffle/rotate
  RETIRED_AS_POINTER_PROCESS, PGP RETIRED_AS_POINTER_ONLY;
  strict verdict FALSIFIED by 2/15 conditional on the dead list;
  generated=0. Batch 15/16 allocates none of the four an encoding
  seat without a revival gate firing. Seat 150's role re-audit
  records the four dispositions as final.
- **Any needle fails** → the evidence record has drifted from
  what this certificate rests on; that drift, not a flavour
  claim, is the result. Fix the needle to the file's exact
  string (or record why the closure was rewritten) — never
  weaken the assert to a substring that cannot fail.

## Next

Integrator: run CI, paste `CLOSURE`, `EVIDENCE`, `ROLE_TABLE`,
`CERTIFICATE`, `VERDICT`, `CANDIDATES` and `SUMMARY` lines here,
and record the four dispositions + strict 2/15 restatement in
ANALYSIS.md Batch 15 results. No follow-up seat is owed on these
elements; revival routes are the author pack (Q1/Q3/Q9/Q10b) or
a new named signal, full stop.

## Traps and honest limits

- **No local execution, build or test** (CI-only law); counts
  are by construction, needle presence was grep-verified while
  writing, CI prints the verdict.
- **Needle trap (seat 140 red 48915781908):** every needle was
  copied from its file with bold markers included and checked
  verbatim before writing; the PGP needle carries a single
  literal backslash (`.\n` in the files), escaped once in
  `run.py` — doubling it is the known failure mode.
- **No guessed asserts:** asserts cover proven anchors, exact
  evidence strings, the synthetic checker control and table
  arithmetic only. Dispositions and revival gates print as the
  certificate's content, conditional on the dead list as stated.
- **Generated=0 honesty:** zero candidates is the result, not a
  missing lane — 136/139 negative was seat 140's stated
  condition, and both are actual. A future seat claiming a
  bounded form for these elements must name it against the
  residual-gap list above and its revival gate.
- **Pointer readings not retired, not proven:** flavour
  retirement closes encodings. Treating POINTER_PROCESS or the
  PGP pointer as confirmed author intent would over-claim in
  the opposite direction.
- Keyword-argument trap grep over `run.py`: clean (no
  keyword-named kwargs; the Batch 04/06 SyntaxError class).
  No f-strings, no base64, no `random` module in `run.py`.
  No scalar exists in this seat; nothing candidate-shaped prints.
