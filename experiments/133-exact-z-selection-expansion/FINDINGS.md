# Seat 133 — Exact-z selection expansion, gated

Status: **designed, CI-pending.** No local execution was performed
(CI-only law; write + grep only). Counts are exact by construction;
the verdict becomes final only when CI prints it on the integrating
commit. A hit prints `HIT` + family + role only — never the scalar,
never a WIF.

Labels: **[PROVEN]** CI-checked in this repo or arithmetic ·
**[CLAIM]** author/community statement · **[INFERENCE]** follows
from labelled premises.

## Gate and context

This seat is item 3 of seat 130's Batch 14 ranking, at HEAD
`28cc746`: "Only forms outside seat 130 grid: z bytes as offsets
from sel9 positions, z-selected equivalence-class ids, z byte pairs
as 16-bit positions mod 256." The named-form list is the gate. This
seat runs exactly those three forms plus the close variants
pre-registered in the table below, and nothing else — no widening
after seeing CI output, no re-grid of seat 130.

Context **[PROVEN, ANALYSIS.md]**: key hits=0 through 130 agents
(Batch 13, CI 48898206923 green, head 646ad8f); exact signed text
and exact `z` recovered by seat 116 (`joins=1222 trail=0 recid=0`
recovers target pubkey `02425afd…6650eb`); seat 130's
zsel/zalgebra grid dead at 352 generated / 184 unique; meta retired
as steps-exhausted (121); `z` unique within seat 124's residual
axes. Seat 130 tested the literal analogue of s-selection — the 32
bytes of `z` (and reversed `z`) directly selecting rows under six
scopes, seven row byte picks, two orders, both byte orders — plus
16 z-algebra scalars. All dead. What seat 130 did **not** test is
any form where a z byte is not itself the row index, or where the
output byte is not a row byte pick. Those are the three named
forms here.

Why any of this survives the dead list **[INFERENCE]**: `z` as data
was untestable before seat 116, and seat 130 closed only the direct
index reading. If the author's construction fixed the text first
(topical headline/date inside the signed bytes) and then touched
`z` as data at all, offsets from the proven sel9 anchors,
equivalence-class ids (the "proof-of-equivalence" phrase made
literal), and 16-bit pair positions are the remaining named
readings. The prior is weak and stated as such: exact `z` being
known makes these forms *testable*, not likely. A negative closes
z-selection as a lane (see Next step); it does not touch P1's
k-elsewhere clause.

## Method

`run.py` (deterministic, pure stdlib, no network, bounded well
under 60 s: 1,136 generated, at most 2,272 oracle multiplications):

- Exact signed text rebuilt from `oracle.SIGNED_TEXT` at seat
  116's four markers with uniqueness asserts; `recover_pubkey`
  asserted equal to the target before any candidate is built, so
  the `z` bytes used are the proven ones, not a layout guess.
- Anchors asserted, proven facts only: header 39; `s` bytes
  `5b890b292ba1abd9b1` all odd/distinct; sel9
  11, 41, 43, 91, 137, 161, 171, 177, 217 all arm A; sel9 low
  bytes == H body, on-curve, prefix `03`, no zero byte; arms
  128/128 alternating from position 1 (so sel9 arm-A indices are
  exactly `(pos-1)//2`); generator/R/Q oracle controls; Batch 13
  closure and seat 130 gate strings present in ANALYSIS.md and
  seat 130's FINDINGS.md.
- Equivalence classes use the seats 005/018/126 definitions
  verbatim (full equivalence: tone/VS stripped, gender sign +
  preceding ZWJ removed with person map, hair and facing-right
  components + preceding ZWJ removed; base+gender-neutral: first
  codepoint person-mapped). Class counts asserted 153 and 129
  against the transcription; class id is by first appearance in
  draw order; sizes sum to 256; every row's rank within its class
  and representative rows are asserted consistent.
- Synthetic controls asserted before candidates: signed-byte
  values, every offset mode on known anchors (including wrap and
  arm-A wrap), cumulative-walk probe, class representative
  consistency, pair-position modes on known pairs, and the
  mod-256 degeneracy identity over all 65,536 pair values.
- Candidates dedup by scalar mod `n`; zero skipped. Every unique
  candidate is checked as `k` (`x(kG) mod n == r`), `d`
  (`compress(kG) == target`) and `c` (`c*R == Q`) — the standard
  oracle, c included at no seat cost though retired as a lead.
  Oracle multiplications asserted exactly `2 × unique`.
- Per-prefix generated counts and the total are asserted in code.

## Pre-registered families (generated counts, exact by construction)

Row byte picks, where used, are seat 130's seven for continuity of
assembly: `first`, `last`, `second`, `sum`, `xor`, `namelen`,
`tone`. Sources are `z` bytes big-endian and reversed (`zrev`) in
every form. Final assembly is both byte orders (big, little) in
every family; each printed family therefore has generated=2.

### Form A — z bytes as offsets from sel9 positions

Byte `i` is an offset from anchor `sel9[i mod 9]`, cyclically.
Anchor order is sorted sel9 (`selsorted`) or s-byte order
(`selsorder`). Offset modes: `full_fwd` (anchor + byte, wrap 256),
`full_signed` (anchor + signed byte), `full_back` (anchor − byte),
and the same three inside arm A only (`armA_fwd`, `armA_signed`,
`armA_back`, wrap 128 — sel9 are all arm A **[PROVEN]**, so the
arm-A reading keeps the selection on the proven arm).

| Family | Construction | Generated |
|---|---|---:|
| `zoffsel_{z,zrev}_{selsorted,selsorder}_{full_fwd,full_signed,full_back,armA_fwd,armA_signed,armA_back}_{7 picks}` | 2×2×6 selections × 7 picks × 2 byte orders | 336 |
| `zoffcum_{z,zrev}_{sel11,sel91}_{cum_full_fwd,cum_full_signed,cum_armA_fwd}_{7 picks}` | close variant: cumulative walk — position `i` is the start anchor (11 = first sorted sel9, 91 = first s-order sel9) displaced by the prefix sum of z bytes `0..i` (signed prefix sum in `cum_full_signed`), wrapping as above; 2×2×3 × 7 × 2 | 168 |

### Form B — z-selected equivalence-class ids

Both directions of the reading, for both proven class keys
(`full153`, `base129`):

| Family | Construction | Generated |
|---|---|---:|
| `zcid_row_{z,zrev}_{full_plus1,full_or256}_{full153,base129}_{cid,cid_plus1,class_size,rank_in_class}` | z byte selects a row under the two canonical scopes only; output byte is a class quantity of that row (its class id, id+1, class size, or 0-based rank within its class) — never a seat-130 row pick; 2×2×2×4 × 2 | 64 |
| `zcid_rep_{z,zrev}_{full153,base129}_{firstrep,lastrep}_{7 picks}` | z byte reduced mod the class count selects a class; first/last representative row in draw order, standard picks; 2×2×2 × 7 × 2 | 112 |
| `zcid_direct_{z,zrev}_{full153,base129}_{cid,cid_plus1}` | close variant: the reduced class id itself is the output byte; 2×2×2 × 2 | 16 |

### Form C — z byte pairs as 16-bit positions mod 256

**Degeneracy, stated plainly [PROVEN arithmetic]:** a 16-bit value
mod 256 is its low byte. Big-endian, the literal named form
selects by the pair's second byte; little-endian, by its first.
The literal form therefore carries no pair information in the
index — seat 130's ranking named it, so it is tested, but in
assemblies seat 130 did not generate (16 rows × two bytes per row;
wrap-overlapping rotated selection), and alongside the
pre-registered pair-sensitive folds that make both bytes matter:
`mod255` (value mod 255, positions 1–255), `mod257` (value mod
257, 0 folded to 256), `bytesum` ((hi+lo) mod 256), `bytexor`
(hi xor lo). No other fold is generated. The split reading
(hi selects one row, lo the next) is exactly seat 130's direct
selection and is excluded as a re-grid.

| Family | Construction | Generated |
|---|---|---:|
| `zpair16_{z,zrev}_{be,le}_{mod256,mod255,mod257,bytesum,bytexor}_{first_last,last_first,first_sum,sum_xor}` | 16 non-overlapping pairs select 16 rows; two named pick bytes per row; 2×2×5×4 × 2 | 160 |
| `zpair32_{z,zrev}_{be,le}_{mod256,mod255,mod257,bytesum,bytexor}_{7 picks}` | 32 wrap-overlapping pairs (byte `i`, byte `i+1 mod 32`) select 32 rows; standard picks; 2×2×5 × 7 × 2 | 280 |

Total generated **1,136** (asserted per prefix and in total);
unique ≤ generated, printed by CI; oracle multiplications exactly
2 × unique. Expected on a negative: `hits=0`, exit 0.

## Traps and honest limits

- **Construction outside the grid ≠ scalar disjointness.** Dedup
  is within this seat only. A candidate here could in principle
  coincide with a scalar seat 130 already checked (the literal
  `mod256` pair index is a z byte, as shown above); the claim is
  that the *construction* is outside seat 130's grid, and unique
  counts are printed, never guessed. No cross-seat dedup is
  attempted or needed at this size.
- **Prior is structural, not capacity.** 1,136 candidates against
  a 256-bit space is a reading-rule test. A negative closes
  exactly the forms above — offset-from-sel9, class-id, and pair
  readings of `z` at the stated conventions — and, with seat 130,
  the whole z-selection lane as named. It says nothing about
  `z` in algebra beyond seat 122/130, and nothing about P1.
- **Conventions are pre-registered, not the author's.** Cyclic
  anchor assignment (`i mod 9`), signed-byte reading, class id by
  first appearance, representative choice, and the four pair
  folds are this seat's stated conventions. Other conventions
  exist; generating them after a negative would be the re-grid
  the gate forbids. A future z seat needs a new named form from
  outside this list (author input, or a simulation seat ranking
  one), not a convention tweak.
- **Transcription conditional.** Forms A–C read the community
  transcription (seat 002 CSV); class ids additionally inherit
  the 005/018 normalization choice. Seat 114's same-author second
  transcription (246/256 identical) weakens but does not remove
  the conditional; seats 131/134 are the routes that address it.
  The exact-`z` half is transcription-free and proven.
- **Weak z-assignment caveat applies.** Headline/date/separator
  are proven inside the signed bytes (116); that proves inclusion,
  not that the author used `z` as data. This seat tests the
  data reading because it is now testable and was named in
  advance — the whole claim.

Keyword-kwarg trap grep over `run.py` and this file: clean
(verified by grep before delivery). No f-strings in `run.py`.

## Verdict (CI-pending)

Read the CI printout as: anchors and controls clean, per-family
generated/unique/hits, `total_generated=1136`, oracle
multiplications = 2 × unique. A `HIT family=… role=…` line names
the exact form and role — coordinator records family + role only,
never the scalar, and the solve completes by the standard algebra
(exact `z` known: a `k` hit gives `d` directly). `hits=0` with
controls clean excludes the three named forms and their
pre-registered variants above, conditional on the transcription;
with seat 130, z-indexed selection is then closed as a lane.

## Next step

If `hits=0`: do not widen. No further z-selection seat without a
new named form ranked from outside this list; Batch 14 continues
on its other ranked lanes (131 transcription truth, 132 P1
simulation with exact z, 134 alternate-transcription rerun, …).
If `HIT`: record family + role in ANALYSIS.md, complete the solve
through the coordinator, and never print or commit the key.
