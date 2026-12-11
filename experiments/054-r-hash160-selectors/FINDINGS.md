# Seat 054 — r / hash160 / pubkey-x bytes as position selectors

Status: **designed, CI-pending.** No local execution was performed
(CI-only law). Counts below are exact by construction; the verdict
becomes final only when CI prints it on the integrating commit. A hit
prints `HIT` plus its family label only — never the scalar, never a
WIF.

## Hypothesis

The one proven selection mechanism in this puzzle is sel9: the 9
significant `s` bytes, read as 1-based positions in ascending order,
select rows whose codepoint low bytes concatenate to the 32-byte
H body (`1dffd7…0d080f`, on-curve under prefix `03`). This seat asks
whether the puzzle's other public byte strings play the same role —
as selectors into the 256-row transcription, or as pads over the
H / sel9 bases:

- `r` = `4775bc7c…0d06b2f8` (32 bytes)
- `hash160` = `1866a383…c16e7a5` (20 bytes)
- pubkey x = `425afdd1…c6650eb` (32 bytes)

Prior, stated plainly: this is a weak-prior lane. `r`, `hash160` and
pubkey-x are *outputs* of the construction (of `k`, resp. of `d`).
A scheme in which `r` selects the rows that assemble `k` is a
fixed-point condition the author could only satisfy by grinding,
and likewise for `d` via pubkey-x/hash160. The lane is still worth
one cheap, bounded falsification: if any of these byte strings was
used as a selector or pad *after* the fact (e.g. as a checkpoint
encoding the author derived from the finished puzzle), this sweep
covers the natural readings. A hit would therefore be doubly
interesting — it would imply deliberate grinding or a post-hoc
encoding layer.

One observation by inspection of the hex above (CI prints the
counts): none of the three sources contains a `00` byte, so for the
primary byte-selector family the skip-0 and wrap-0→256 maps coincide
exactly; only the shift-mod-256 map (position = byte mod 256 + 1)
differs. The 0-byte ambiguity that sel9 leaves open is moot here.
Pair-derived and nibble-derived selector sequences do contain zeros,
so skip vs wrap stays distinct in family C.

## Method

`run.py` (deterministic, pure stdlib) loads the seat-002
transcription CSV (`experiments/002-*/transcription.csv`, exactly
one match asserted; 256 rows, indices 1..256), taking each row's
codepoint low bytes from `codepoints_hex`.

Controls, all asserted before any candidate is generated:

- Constants match the oracle/puzzle data: `r` and `s` from
  `decode_signature()`, `hash160` from `data/puzzle.json`, pubkey-x
  from the target compressed pubkey.
- **sel9 reproduces H**: sorted `s` bytes are
  11, 41, 43, 91, 137, 161, 171, 177, 217, and those rows' low bytes
  in ascending order equal the H body byte-for-byte; `03‖H`
  decompresses on-curve.
- Oracle arithmetic: `mul_jac(1) == G`, negation keeps x
  (`mul_jac(N-2).x == mul_jac(2).x`), and the k-check helper detects
  a synthetic `k=2` against its own `x mod N` and rejects `x+1`.

Candidate families (raw counts by construction; every scalar is
reduced mod N, zero skipped, duplicates across families checked
once and attributed to the first family that produced them):

| Family | Construction | Raw |
|---|---|---:|
| A byte selectors | 3 sources × 3 maps (skip0, wrap0→256, shift-mod256) × 4 orders (given, ascending, descending, reverse-given) × 3 row streams (all low bytes, first-cp only, last-cp only) × 20 scalar forms | 2,160 |
| B nibble selectors | 3 sources × 2 nibble orders (hi-lo, lo-hi) × 3 maps (`n+1`, `n*16+1`, `(n+1)*16`) × 2 orders (given, ascending) × 2 row streams × 10 scalar forms | 720 |
| C pair selectors | 3 sources × 2 pairings (overlapping, non-overlapping) × 4 pair ops (add, sub, xor, mul, all mod 256) × 2 maps (skip0, wrap0→256) × 2 orders × 2 row streams × 10 scalar forms | 1,920 |
| D selector pads | 5 bases × 3 pad sources × 4 alignments (tile, reversed tile, left-zero, right-zero) × 6 ops (xor, bytewise add, bytewise sub, bytewise reverse-sub, integer add, integer sub) × BE/LE | 720 |
| E direct scalars | 3 sources × (raw, tiled-32, reversed) × BE/LE | 18 |
| **Total** | | **5,538** |

Scalar forms for a selected-row stream: full set (family A) is
truncate-first-32, truncate-last-32, tile-to-32, fold-xor-32,
pad-right-zero, pad-left-zero, pad-right-`ff`, pad-left-`ff`,
fold-add-32 — each read BE and LE — plus the raw stream as an
integer mod N in both endians (9×2+2 = 20). The reduced set
(families B and C, to stay inside the mul budget) is
truncate-first-32, truncate-last-32, tile-to-32, fold-xor-32 in
BE/LE plus raw-mod-N in both endians (4×2+2 = 10).

Family D bases (all 32 bytes): the H body, sel9 low bytes in
given (`s`-byte) order, sel9 low bytes in descending order, the
H body reversed, and the sel9 first-codepoint low bytes (9 bytes)
tiled to 32. The ascending sel9 base is the H body itself, already
covered.

Every unique scalar is checked once with `mul_jac` in both roles:
as `k` (`x(k·G) mod N == r`, z-free) and as `d` (compressed point
equals the target pubkey). Unique muls ≤ raw = 5,538 < 6,000 by
construction; duplicates (skip0≡wrap0 in family A, tile≡truncate
for long streams, reversed-LE≡raw-BE in family E, …) only lower
the count. CI prints per-family raw / new-unique / duplicate /
skipped-zero / hits, the unique mul total, and elapsed seconds;
the design target is well under 45 s of pure-Python Jacobian muls.

## Counts

Exact by construction: raw 5,538 (table above). Unique scalars,
per-family new-unique counts, zero-byte counts per source, and
elapsed time are printed by CI and are not guessed here. The
unique-mul bound (≤ 5,538) is asserted in code against the 6,000
budget.

## Verdict

CI-pending. If CI prints `hits=0`, the verdict is: **r, hash160 and
pubkey-x do not act as row selectors (byte, nibble, or byte-pair
readings, in given/ascending/descending/reverse order) nor as
xor/add/sub pads over the H/sel9 bases, under pad/tile/truncate/
fold scalar forms in either endian** — for either the `k` role or
the `d` role. That closes the output-as-selector lane in its
natural readings and is consistent with the fixed-point prior
above; it says nothing about `s`-derived or image-derived
selectors, which other seats cover. If CI prints a `HIT` family
label instead, that family is the lead and the scalar stays
withheld pending the owner's handling.

## Next

- On `hits=0`: do not expand this lane (no extra pair ops, no
  16-bit pair readings, no selector-of-selector compositions);
  the fixed-point argument says further output-derived selector
  families have the same weak prior. Spend the budget on
  input-side channels (image/arm structure, signed-text `z`,
  sel9-adjacent assemblies) instead.
- On a hit: reproduce the family label in isolation, then hand
  the owner the family description only, per the no-scalar law.
