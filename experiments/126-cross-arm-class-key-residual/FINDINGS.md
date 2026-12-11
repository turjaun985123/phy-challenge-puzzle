# Seat 126 — Cross-arm equivalence class-key residual

Status: **designed, CI-pending.** No local execution was performed
(CI-only law). Counts below are exact by construction; the census,
gate verdicts and hit count become final only when CI prints them
on the integrating commit. A hit prints `HIT` + family + role only
— never the scalar, never a WIF.

## Hypothesis

Seat 120 read the cross-arm nearest-equivalent offset stream under
tone-stripped and gender-neutral keys and closed dead in Batch 12
CI (1,552 generated / 777 unique, hits=0; ANALYSIS.md, CI run
48884705933). Its Batch 13 ranking left exactly one residual in
this construction: the two proven equivalence-class keys of seats
005/018 — full equivalence (**153 classes**) and base+gender-neutral
(**129 classes**) — gated on match density so the residual cannot
become grinding.

If arm B is a second rendering of arm A's equivalence classes (the
"proof-of-equivalence" phrase read across arms), the spacestamp
between equivalents is the arm-step offset to the nearest row of
the same class in the other arm. The class keys are the author's
candidate equivalence relations (Q8 unanswered); the tone/gender
keys seat 120 spent are strictly finer than the 129-class key and
the tone-stripped key is finer than the 153-class key, so the
class-key streams are genuinely different streams, not a re-read
of seat 120's. Seat 018 read class-id streams themselves; no seat
has read the cross-arm nearest-equivalent offset under class keys.

## Method

Data: `experiments/002-emoji-transcription/transcription.csv`
(256 rows, arms 128/128), oracle pattern from seat 120's `run.py`.

Keys, seat 005/018 definitions reimplemented verbatim, class id by
first appearance in draw order over all 256 rows (matching by class
id is matching by normalized key; the id map is a bijection on
classes). Class counts are asserted against the CSV in CI:

- `full153` — strip skin tones and variation selectors; remove
  gender signs with any preceding ZWJ and apply the person map
  (man/woman→person, old man/woman→older person, boy/girl→child,
  prince/princess→crown, blond/bearded person→person, woman
  dancing→man dancing, pregnant man/woman→pregnant person,
  Santa/Mrs Claus→person, veil/tuxedo→person); remove hair
  components U+1F9B0–U+1F9B3 and facing-right U+27A1, each with any
  preceding ZWJ. Asserted distinct = 153.
- `base129` — first codepoint only, person-mapped. Asserted
  distinct = 129.

Construction, identical to seat 120 with the key swapped: for each
row of one arm, the signed arm-step offset to the nearest row of
the same class in the other arm (nearest by arm-step distance,
ties to the lower destination index), both directions (`AtoB`,
`BtoA`), two encodings — signed (`offset+128`, sentinel 0) and
absolute (`abs(offset)`, sentinel 255, unreachable as a real
absolute value with 128-row arms) — every 32-byte window of the
128-byte stream (97 windows), big- and little-endian, each unique
candidate checked as k (`x(kG) mod n == r`), d (compressed `kG` ==
target pubkey) and c (`c*R == Q`).

The seat 120 tone/gender census is recomputed and printed for
comparison only; those families are dead and are not re-checked.

### Pre-registered match-density gate

Fixed in `run.py` before any CI census is seen, per seat 120's
ranking ("gated on seat 120 match census showing non-trivial match
density; else no-signal certificate"):

- A (class key, direction) combination is tested **only if at
  least 32 of its 128 source rows (25%) have an equivalent in the
  other arm**.
- Rationale: below 25% matched, the stream is over 75% sentinel
  and a 32-byte window carries under 8 informative bytes in
  expectation; such a stream cannot plausibly be the author's
  spacestamp between equivalents, and testing it anyway is the
  grinding the gate exists to prevent.
- A combination that fails prints a `no_signal_certificate` line
  (key, direction, matched, gate minimum, `attempts=0`,
  `claim=none`) and contributes zero candidates — the seat 119
  precedent (gate fail, attempts=0). No density signal is claimed
  for a failed combination, and no oracle verdict is claimed for
  it either: it is untested by design, not dead.
- The gate is per combination, not global: one key or direction
  can fail while another is tested. If all four fail, CI prints a
  scope-wide no-signal certificate and `total_generated=0`.

Synthetic controls asserted in CI: known nearest offsets,
tie-break to the lower index, sentinel behaviour in both
encodings, and the gate boundary (31 fails, 32 passes). Anchors:
header 39; `s` bytes `5b890b292ba1abd9b1` all odd/distinct; sel9
11, 41, 43, 91, 137, 161, 171, 177, 217 all arm A, low bytes ==
H body, on-curve; generator/R/Q oracle controls; Batch 12 closure
strings in ANALYSIS.md including seat 120 dead at 1,552/777.

## Counts

Exact by construction; census and unique counts are printed by CI,
deliberately not guessed-asserted here.

| Family | Construction | Generated |
|---|---|---|
| `xarm_full153_AtoB_signed`, `..._abs`, `xarm_full153_BtoA_signed`, `..._abs` | 97 windows × 2 byte orders each, only if that direction passes the gate | 194 each |
| `xarm_base129_AtoB_signed`, `..._abs`, `xarm_base129_BtoA_signed`, `..._abs` | same | 194 each |

- Per passing (key, direction) combination: **388 generated**
  (2 encodings × 194). Per failed combination: **0**, with a
  no-signal certificate.
- Total generated = **388 × passing combinations**, at most
  **1,552** (all four pass), at least 0 (none pass). Asserted in
  CI per family and in total.
- Unique ≤ generated, under the ~15k cap; oracle multiplications
  exactly 2 × unique (G for k/d, R for c), asserted.
- Census printed by CI: seat 120 tone/gender matched counts (both
  directions, comparison only) and class-key matched counts with
  densities and gate verdicts. No census number is asserted in
  advance.

Expected: `hits=0`, exit 0 — or a gate-failure certificate with
fewer attempts, which is also exit 0 and is a result, not an error.

## Verdict

**CI-pending.** Read off the CI print, in order:

1. **Any `HIT` line** — solved in that family/role; the scalar is
   never printed and must be handled under the programme's
   never-commit-a-key law.
2. **Gate passes, hits=0** — cross-arm nearest-equivalent offsets
   are dead under all four named keys (tone, gender, 153-class,
   129-class) in exactly these forms. With seat 112's interleave
   negative, arm B then has no named data correspondence left,
   which is itself the P5/P1-relevant information seat 120 named.
3. **Gate fails for a combination** — no-signal certificate for
   that combination: its match density is too low for the offset
   reading to be plausible, it was not tested, and nothing is
   claimed about it. A partial failure still closes the passing
   combinations under (2).

Traps and honest limits:

- **Key choice.** Two pre-registered class keys, not the author's
  equivalence relation (Q8 unanswered). A negative closes these
  keys in this construction, not every equivalence relation.
- **Gate threshold.** 32/128 is a judgement fixed before the
  census, not derived from the data; a combination at 31 matched
  is untested, not disproven. The printed census lets the
  integrator see how close any failure was.
- **Nearest/tie/encoding conventions.** Nearest by arm-step
  distance, ties low; signed preserves direction, absolute
  discards it. Farthest-equivalent and all-equivalents forms are
  different streams, not covered.
- **Class-id assignment.** Ids by first appearance; any bijection
  on classes gives identical matching and identical offset
  streams, so the assignment convention cannot hide a hit here.
  (It would matter for a class-id stream itself — seat 018's
  dead family, not this one.)
- **Transcription conditional.** Negative is conditional on the
  single community transcription; seat 114's second transcription
  (246/256 identical) is the route that weakens that conditional,
  and this seat does not rerun on it.
- **Scope of a negative.** Exactly these forms: nearest-equivalent
  offsets, two encodings, 32-byte windows, BE/LE, k/d/c. No
  hashing, no fold, no window stride other than 1.

## Next

- Integrator: paste the CI census, gate verdicts and
  generated/unique/hits back into this file and ANALYSIS.md on
  green; a gate failure is recorded as a certificate, not a death.
- If all four combinations pass and close negative, the cross-arm
  offset construction is exhausted under every named key; no
  further seat in this family without a new named key (Q8) or a
  corrected transcription.
- If a combination fails the gate narrowly, do not lower the gate
  post hoc; that would void the pre-registration. A future seat
  would need a new reading rule, not a weaker threshold.

Keyword-kwarg trap grep over `run.py` and this file: clean
(verified by grep before delivery). No f-strings in `run.py`.
