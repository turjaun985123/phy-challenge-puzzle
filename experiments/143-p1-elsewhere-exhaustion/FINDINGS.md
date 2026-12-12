# Seat 143 — P1 elsewhere named-location exhaustion

Status: **designed, CI-pending.** No local execution was performed
(CI-only law; write + grep + AST parse only). Counts below are exact
by construction; unique/hits become final only when CI prints them
on the integrating commit. A hit prints `HIT` + family + role only —
never the scalar, never a WIF.

Labels: **[PROVEN]** CI-checked in this repo or arithmetic ·
**[INFERENCE]** follows from labelled premises.

## Mandate

Seat 140 ranked this seat third in Batch 15: "132's ranked elsewhere
locations in order; each gets one bounded pre-registered extraction
family or a written infeasibility certificate; no unnamed
locations." State at HEAD `d669688` **[PROVEN, ANALYSIS.md Batch
14]**: unsolved, key hits=0 through 140 experiments; exact `z` known
and unique in scope (116/124); P1 the lead pipeline (subset
rejection, H = checkpoint, `k` elsewhere); P1 simulations 127/132
dead actual (2,278/2,156 and 2,428/2,424); arm-B elsewhere closed
by seat 137 (15,222/11,510, no named bounded arm correspondence
remains — P1's elsewhere cannot silently mean arm B); joint arm-bit
`z` selection dead at 140 (224/112).

This seat unions **every** elsewhere location named in seats 127,
132 and 140 — 132's ranked list, 127's ranked list and next-step
conditional, 132's named residual sub-locations, and 140's own
family — into 19 rows. Each row gets exactly one disposition:
one bounded family run here (only where 132 named an untested
residual verbatim), or a written dead/infeasibility certificate
citing the closing seat. `run.py` prints all 19 rows and asserts
the closure/residual strings in ANALYSIS.md and seats 132/140
FINDINGS, so the inventory cannot drift from the record silently.

## Inventory — 19 named locations, 6 run, 13 certified

| # | Location (named in) | Disposition |
|---|---|---|
| 1 | Rest-of-arm-A circular windows, 6 streams (127 rank 1) | **Certificate dead** — 127, 2,278/2,156 **[PROVEN]** |
| 2 | Rest tone/second windows (132 rank 1) | **Certificate dead** — 132 **[PROVEN]** |
| 3 | Rest fold assemblies (132 rank 2) | **Run residual** — fold rotations beyond the six `s`-derived amounts 132 used: `rest_fold_rotate_rest` |
| 4 | Rest stride assemblies (132 rank 2) | **Run residual** — reversed-stream rest strides (132 forward only): `rest_stride_reversed_*` |
| 5 | Rest segment reorderings (132 rank 3) | **Run residual** — segment windows (132 first/last/fold only): `segment_window_*` |
| 6 | Rest bit-plane/poly/weighted forms (132 residual) | **Run** — `rest_bitplane_*`, `rest_weighted_fold`, `rest_poly_*` (full-arm-A forms dead 023) |
| 7 | Sel9 arm-A shifts within ±16 (127 rank 2, 132 rank 6) | **Certificate dead** — 127, five forms **[PROVEN]** |
| 8 | Sel9 arm-A shifts ±18..±64 (132 rank 4) | **Run residual** — last-low/cp-count/all-low-last32 forms 127 used within ±16, untested at large shifts: `sel9_largeshift_resid_*` |
| 9 | Sel9 shifts beyond ±64 (132 residual) | **Run** — `sel9_farshift_*`, to the ring limit 128; with 127/132 every nonzero even shift residue is then covered (asserted in code) |
| 10 | Complement 247 / arm-B mirror (127 rank 3, 132 rank 7) | **Certificate dead** — 014/030/032, closed in full by 137 **[PROVEN]** |
| 11 | Sel9 / H transforms (127 rank 4, 132 rank 8) | **Certificate dead** — 021, error neighbourhood 047 |
| 12 | Full arm-A assemblies (127 rank 5, 132 rank 8) | **Certificate dead** — 013/023 |
| 13 | Gaps / lengths / permutation rank (127 rank 6) | **Certificate dead** — 037/038/039 |
| 14 | Equivalence-class streams (127 rank 7) | **Certificate dead** — 018/053/057/096/110/120/126 |
| 15 | RNG state / rejected draws / next subset (127 rank 8, 132 rank 9) | **Certificate infeasible** — rejection history leaves no trace in published artifacts, so a solvable puzzle cannot hide `k` there (127/132 recoverability gate **[INFERENCE]**); artifact-seeded forms dead/no-signal 082. Revival: author Q7 only |
| 16 | Text / date / headline parameters (127 rank 9, 132 rank 10) | **Certificate dead/assigned** — text is the exact-`z` source (116); parameter forms dead 040/065 |
| 17 | PNG / PGP / coin second channel (127 rank 10, 132 rank 10) | **Certificate dead/gated** — residuals 128, no-signal 129, flavour 136, gated 139; revival needs a fired gate or author input, not a re-grid |
| 18 | Joint arm-bit `z` selection (140 family) | **Certificate dead** — 140, 224/112 **[PROVEN]** |
| 19 | Bucket/partial-sort extraction order (127 next step b) | **Certificate identity** — a stable bucket sort (widths 32/64/128) of the already-ascending rest subsequence is the identity (asserted in code **[PROVEN arithmetic]**), so its windows are row 1, dead 127; `s`-order segment reading dead 132. No distinct extraction order exists to run |

## Families run (pre-registered, all residuals named by seat 132)

All over the 119 non-selected arm-A glyphs (rest subsequence) or
sel9 itself, both byte orders throughout. Stream lengths asserted:
`all_low` 384, the other seven streams 119 each. Every unique
candidate checked as `k` (`x mod n == r`), `d` (compressed point ==
`TARGET_PUBKEY`) and `c` (`c·R == Q`, R rebuilt from `r`), via
`oracle.mul_jac`/`oracle.compress`; anchors via
`oracle.decode_signature`, exact-`z` recovery asserted, header 39,
`s` bytes `5b890b292ba1abd9b1` all odd/distinct, sel9
11/41/43/91/137/161/171/177/217 all arm A, low bytes == H body
on-curve under `03`, arms 128/128, generator control.

| Family | Construction | Generated |
|---|---|---:|
| `rest_fold_rotate_rest` | Seat 132's 16 canonical fold bases (all_low/base_low/tone_byte/second_low × block/lane × xor/add) rotated by the 25 nonzero amounts 132 did not use (its six: 1, 9, 11, 17, 25, 27; complement asserted) | 16 × 25 × 2 = **800** |
| `rest_stride_reversed_*` | Seat 132's stride grid {2,3,4,5,7,8,9,11,13,15} and 9 starts (0 + first rest glyph after each sel9 position), six streams, stream reversed first | 6 × 10 × 9 × 2 = **1,080** |
| `segment_window_*` | Every circular 32-byte window of seat 132's five segment-reordered rest streams (reverse, s-order, reverse-s-order, gap-desc, gap-asc), five streams each | 5 × (384 + 4×119) × 2 = **8,600** |
| `rest_bitplane_*` / `rest_weighted_fold` / `rest_poly_*` | Five content streams: 8 bit-planes packed MSB-first (stream tiled to 256 bytes); weighted block fold (slot accumulates (block+1)·byte); rolling polynomial mod 2²⁵⁶, multipliers 31/257 | 80 + 10 + 20 = **110** |
| `sel9_largeshift_resid_*` | All-nine even shifts 18 ≤ \|shift\| ≤ 64 (48), ascending + s-order readings, forms all-low-last32 / last-low tiled / cp-count tiled | 48 × 2 × 3 × 2 = **576** |
| `sel9_farshift_*` | All-nine even shifts 66 ≤ \|shift\| ≤ 126 plus 128 (63 shifts, ring limit), ascending + s-order, seat 132's forms all-low-first32 / base-low tiled | 63 × 2 × 2 × 2 = **504** |

Total generated **11,670** (asserted per family and in total);
unique ≤ generated, under the ~15k cap (asserted); oracle
multiplications exactly 2 × unique (G for k/d, R for c), asserted.
Synthetic controls asserted: fold/weighted/poly/bit-plane known
values, rotation complement, bucket-sort identity, and shift-residue
completeness — seats 127 (±2..16) + 132 (±18..64) + this seat
(±66..126, 128) cover all 127 nonzero even residues mod 256, so
after this seat no all-nine arm-A shift exists untested in at
least seat 132's two forms. Expected: `hits=0`, exit 0, well
under 60 s (≤23,340 Jacobian muls, seat 132's scale ×5).

## What exhaustion means here

Conditional on CI printing `hits=0`: every elsewhere location
named in 127/132/140 is then either dead in the forms its naming
seat specified, certified infeasible/identity, or closed by the
residual family above. P1's "elsewhere" survives only as
(a) a location **no seat has named** — which by seat 140's rule
must be named, with a bounded form, before it earns a seat;
(b) author input (Q7: where `k` lives); or (c) a transcription
diff (142's lane) reviving exact forms conditional on the single
community transcription. It cannot mean arm B (137), the rest
subsequence in window/fold/stride/segment/bit-plane forms, any
all-nine shift, gaps/lengths/rank, equivalence streams, sel9/H
transforms, text parameters, or the second channel, in the forms
above. **[INFERENCE from the table]**

Traps and honest limits:

- **Exhaustion is over named locations and named forms, not over
  all functions of the image.** Bit-plane packing (MSB-first,
  tiled), weighted fold and poly multipliers 31/257 are this
  seat's bounded readings of 132's three words; other packings/
  weights/multipliers are unnamed forms, not covered and not owed
  until named. Same for reversed-stride starts (132's start set
  reused on the reversed stream, pre-registered here).
- **Segment windows are the identity-ordering complement:** the
  unpermuted rest windows are rows 1–2, already dead; only 132's
  five reorderings are windowed here. Other segment permutations
  (10! in principle) are unnamed — no seat named a sixth ordering.
- **Shift forms are not uniform across ranges** (127 five forms
  ≤16; 132 two forms + this seat's three residual forms 18..64;
  two forms beyond 64). A negative does not claim last-low/cp-count
  forms beyond ±64; that combination was never named by any seat.
- **Transcription conditional.** Every stream form rests on the
  single community transcription (114 same-author; 131 truth not
  established). Negatives close these exact forms conditional on
  it, nothing more.
- **Certificates cite, they do not re-run.** Rows 1, 2, 7, 10–18
  rely on the cited seats' CI actuals; the asserted closure
  strings guard against record drift, not against an error inside
  a cited seat. Row 15's infeasibility is an inference from the
  recoverability requirement, labelled as such.
- **Prior is structural, not capacity.** 11,670 candidates against
  a 256-bit space is a reading-rule test; the oracle decides
  exactly. The value of a negative is the shrunken elsewhere
  clause, per seat 140.

Keyword-kwarg trap grep over `run.py`: clean (verified by grep and
AST keyword scan before delivery; zero f-string nodes by AST).
Only `experiments/143-p1-elsewhere-exhaustion/run.py` and this
file were written; no commits, no shared-file edits.

## Verdict (CI-pending)

1. **Any `HIT` line** — the elsewhere location is identified by
   family/role; a `k` hit plus exact `z` completes the solve by
   the seat 132 O1 algebra. Report seat + family + role to the
   coordinator, nothing else; scalar never printed, never
   committed.
2. **`hits=0` with anchors clean** — the 19-row exhaustion above
   stands as scoped. Coordinator records generated/unique/hits in
   ANALYSIS.md; P1 elsewhere then requires a newly named location,
   author Q7, or a transcription diff before another extraction
   seat is justified.
