# Seat 144 — Joint arm-bit selector expansion, gated

Status: **designed, CI-pending.** No local execution was performed
(CI-only law; write + grep + parse only). Generated counts below are
computed from the pre-registered grid dimensions (and recomputed in
`run.py` from the grid tuple lengths — no count is asserted from a
guess); unique counts are deduplicated by scalar across all
families and printed by CI, never pre-claimed. A hit prints `HIT` +
family + role only — never the scalar, never a WIF.

## Gate

Seat 140 named this seat and the gate exactly (asserted verbatim in
`run.py` against seat 140's FINDINGS): "Only forms outside this
seat's grid: H-body and `r` joint arm-bit scopes, z joint scopes
with class-id picks." Seat 140's joint arm-bit z selection is dead
(224 generated / 112 unique, Batch 14, CI 48918456867 green) and is
**not** re-run here. Seat 133's z-selected class ids ran under the
canonical `full_plus1` / `full_or256` scopes only (1,136/698 dead)
and those scopes are **not** re-run here. This seat builds exactly
the three named forms and nothing else:

- **A. H-body joint arm-bit scopes** — selector = 32-byte H body.
- **B. `r` joint arm-bit scopes** — selector = 32-byte big-endian `r`.
- **C. z joint scopes with class-id picks** — selector = exact `z`
  (seat 116 construction, re-derived and pubkey-asserted), output
  byte = a class quantity of the jointly selected row.

Explicitly not built: z joint scopes with row byte picks (140
dead), H-body/`r` class-id picks (not named), H-body/`r` canonical
scopes, any other selector quantity (s, Q, meta, grey…), any other
scope, pick, order or assembly.

## Pre-registered scopes, picks, orders

Conventions are inherited verbatim so the convention choice cannot
be relitigated after a negative: seat 140's four joint scopes,
seven row picks, two orders and two byte orders for forms A/B;
seat 140's joint scopes plus seat 133's class definitions and
class encodings for form C. The reversed-source convention
(`z`/`zrev` in 140) is applied to H body and `r` alike.

**Joint scopes** (one selector byte = arm choice + within-arm
index, 128 rows per arm; arms are the transcription's A/B rows in
draw order):

| Scope | Arm choice | Within-arm index |
|---|---|---|
| `armbit_hi` | byte ≥ 128 → B, else A | byte & 127 |
| `armbit_hi_swap` | byte ≥ 128 → A, else B | byte & 127 |
| `armbit_parity` | odd byte → B, even → A | byte // 2 |
| `armbit_parity_swap` | odd byte → A, even → B | byte // 2 |

`armbit_parity_swap` is the literal analogue of the proven
structure (all 9 `s` bytes odd, all sel9 rows arm A).

**Row picks** (forms A/B only, seat 140 set): `first`, `last`,
`second` (first codepoint's low byte if the row has one codepoint),
`sum`, `xor` (low bytes of all codepoints), `namelen`, `tone`
(skin-tone index 1–5, else 0). One pick byte per selected row
assembles the 32-byte candidate body.

**Class-id picks** (form C only, seat 133 set): equivalence classes
of seats 005/018/126 — `full153` (full equivalence: tone, VS,
gender, hair, direction stripped) and `base129` (base +
gender-neutral) — class id by first appearance in draw order over
all 256 rows (counts 153/129 asserted against the transcription in
`run.py`, as in 126/133). Encodings: `cid`, `cid_plus1`,
`class_size`, `rank_in_class` (0-based rank within the class). All
four are byte-valued by arithmetic (class count < 256; largest
class ≤ 256 − (count − 1) since every class is non-empty), asserted
per row in `run.py`.

**Orders:** source order (`srcorder` for A/B, `zorder` for C) and
`sortedpos` (selected rows sorted by transcription position).
**Byte orders:** candidate body read big-endian and little-endian.
**Oracle:** every unique candidate checked as k (`x(kG) mod n ==
r`), d (`compress(kG) == target`) and c (`c·R == Q`); oracle
multiplications exactly 2 × unique, asserted.

## Families and counts

| Family | Construction | Generated |
|---|---|---|
| `joint_{hbody,hbodyrev,r,rrev}_{armbit_hi,armbit_hi_swap,armbit_parity,armbit_parity_swap}_{first,last,second,sum,xor,namelen,tone}_{srcorder,sortedpos}` | 4 sources × 4 scopes × 7 picks × 2 orders = 224 families × 2 byte orders | 448 |
| `zjointcid_{z,zrev}_{armbit_hi,armbit_hi_swap,armbit_parity,armbit_parity_swap}_{full153,base129}_{cid,cid_plus1,class_size,rank_in_class}_{zorder,sortedpos}` | 2 sources × 4 scopes × 2 class kinds × 4 encodings × 2 orders = 128 families × 2 byte orders | 256 |

Total generated **704** in 352 families of 2, by the arithmetic
above; `run.py` recomputes both numbers from its grid tuple
lengths and asserts the built totals against those computed
values only. Unique ≤ generated, deduplicated globally by scalar
and printed; no unique value is guessed or asserted. Synthetic
controls asserted: joint scope mapping at all boundaries and over
all 256 byte values, every row pick on a known fake row, tone
index, class representative/id agreement, all four class encodings
byte-valued on every row, exact-z recovery itself, H on-curve with
no zero byte, `r`/`Q` oracle points, Batch 14 / seat 140 gate
strings. Expected: `hits=0`, exit 0, well under 60 s (704
candidates).

## Traps and honest limits

- **Prior is structural, not capacity.** 704 candidates against a
  256-bit space is a reading-rule test; the oracle still decides
  exactly. A negative closes exactly these three named forms in
  these scopes/picks/orders and nothing wider — in particular it
  says nothing about H/`r`/z under canonical scopes beyond what
  earlier seats already closed, and it does not reopen 140/133.
- **Gate discipline.** The expansion is the named list, not a
  licence: H-body/`r` class picks, other selector quantities and
  further scope variants would each need a new named gate from a
  synthesis seat, not a quiet extension of this one.
- **Inherited conventions.** Reversed sources, both swap
  directions, both orders and both byte orders are included
  precisely so no convention can be relitigated after a negative;
  duplicates dedup by scalar with unique printed. Class-id
  assignment is by first appearance — a different bijection would
  change form C's bytes, but that is seat 133's settled convention,
  inherited, not re-chosen here.
- **Transcription conditional.** Selection and class ids read the
  community transcription (experiments/002); the selector
  quantities themselves (H body, `r`, exact `z`) are
  transcription-free. A transcription correction would revive
  this grid only through a named revival gate.
- **Weak-assignment caveat.** H, `r` and `z` being known does not
  make any of them likely selector data; the gate makes these
  scopes testable for the first time, which is the whole claim.
  `r` in particular is a public signature component — if it
  selected the secret, the construction would be self-defeating;
  it is tested because seat 140 named it, to close the class.

Keyword-kwarg trap grep over `run.py`: clean (verified by grep
before delivery; parse-checked only, no local execution). No
f-strings in `run.py`.
