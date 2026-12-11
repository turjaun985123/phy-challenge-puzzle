# Seat 107 — Second-difference streams (Batch 11)

Status: **designed, CI-pending.** No local execution was performed
(CI-only law). Counts below are exact by construction; the verdict
becomes final only when CI prints it on the integrating commit.
A hit prints `HIT` + family + role only — never the scalar, never
a WIF, never stream/offset metadata that would reconstruct it.

Labels: **[PROVEN]** CI-checked in this repo or arithmetic ·
**[CLAIM]** author/community statement · **[INFERENCE]** follows
from labelled premises.

## Hypothesis

The nonce `k` (or `d`, or the c-ratio `c = d/k`) is a contiguous
32-byte read of a **second-differenced** per-row value stream:
`d2[i] = v[i+2] − 2·v[i+1] + v[i]`. The neighbouring lanes are
dead: first differences (seat 071, Batch 08) **[PROVEN,
ANALYSIS.md]** and inclusive prefix integrals (seat 080)
**[PROVEN, ANALYSIS.md]**. Second differencing is neither: it
annihilates any affine trend in `v`, and no window of a d2 stream
is a window of the value, delta, or prefix stream, so the lane is
genuinely untested. Differential encoding remains a natural
reading of the signed text's "modular values" **[INFERENCE]**,
and seat 071's own residual list named second differences third.

Construction-order background is unchanged: author fixed `k`,
chose tiny `s`, solved for `d` **[INFERENCE, seats 001/010]**, so
candidates are checked as `k` z-free via `x(k·G) mod n == r`, as
`d` via the target pubkey, and additionally in the c-ratio role
`c·R == Q` (R = signature point at recid 0, header 39, prefix
`02`, `x == r`; Q = target pubkey point) that seat 091's
recovered context points at **[PROVEN, seat 091]**.

## Method

Per-row values from `experiments/002-emoji-transcription/
transcription.csv` (256 rows, arms 128/128):

- `first` — first codepoint, full integer.
- `sum` — sum of all codepoints in the row, full integer.
- `low` — first codepoint low byte (`first & 0xFF`).
- `length` — codepoint count of the row.
- `tone` — first skin-tone modifier ordinal 1–5
  (U+1F3FB..U+1F3FF), else 0 (default/none conflated; pair rows
  take the first modifier).

Orders: full (256), full reversed, arm A (128), arm A reversed,
arm B (128), arm B reversed. Each sequence is second-differenced
cyclically (length m, indices mod m) and non-cyclically
(length m−2), and each raw `d2` is byte-encoded four ways:

- `mod256` — `d2 & 0xFF`.
- `clamp_tc` — clamp `d2` to [−128, 127], two's-complement byte
  (signed-clamped form).
- `clamp_offset` — clamp `d2` to [−128, 127], then +128
  (signed-clamped offset-binary form).
- `offset_mod` — `(d2 + 128) & 0xFF` (offset-binary of the
  mod-256 form, no clamping).

Per stream: every 32-byte window (wrap-around starts for cyclic
streams) plus whole-stream exact forms, each big- and
little-endian. Families are the 20 (value × form) pairs,
`d2_<value>_<form>`.

Equivalences used to bound the space without losing coverage
**[PROVEN, arithmetic]**, all re-asserted as in-run controls
where they are stream identities:

- **Reversal symmetry.** For a reversed sequence
  `d2_rev[i] = d2[−3−i]` (mod m, cyclic), so every reversed-order
  window is the byte reversal of a base-order cyclic window;
  under BE+LE its scalar set is already covered. Reversed
  orders are emitted and counted as generated anyway. The one
  escape is the reversed *cyclic whole-stream exact form* (a
  rotation of the byte reversal, not the reversal), counted
  separately in the unique bound.
- **Non-cyclic ⊂ cyclic windows** (cyclic starts 0..m−34
  reproduce every non-cyclic window).
- **`first` ≡ `low` under mod-256 forms** (`mod256`,
  `offset_mod`): mod-256 arithmetic sees only low bytes. They
  differ under the clamped forms, where magnitude matters —
  that is exactly why both values are in the seat.
- **`length`/`tone` clamping never bites**: length ∈ [1, 63]
  (asserted) and tone ∈ [0, 5] put raw `d2` inside [−128, 127],
  so `clamp_tc == mod256` and `clamp_offset == offset_mod`
  stream-for-stream for those two values.

Distinct (value, form) representatives: 20 − 6 = 14
(`first`×4, `sum`×4, `low` clamped×2, `length`
mod256/offset_mod, `tone` mod256/offset_mod).

Controls asserted in code (proven invariants only): header 39;
`s` 9 bytes all odd and distinct; sel9 positions
11, 41, 43, 91, 137, 161, 171, 177, 217 all on arm A; sel9 low
bytes == H body byte-for-byte, H on-curve; arms 128/128;
`mul_jac(1)` = generator; R decompresses at recid 0 with
`x == r`, Q decompresses to the target, R ≠ Q; Batch 10 closure
string in ANALYSIS.md; length/tone value ranges; cyclic d2 sums
to exactly 0 and non-cyclic d2 sum equals the boundary term
`v[m−1] − v[m−2] − v[1] + v[0]` for every value; reversal
identity on the `first` sequence; the `first`≡`low` and
`length`/`tone` clamp stream identities. Any control failure
invalidates the run.

## Counts (exact by construction; CI prints realised unique/hits)

Per (value, form) pair over the 6 orders (m-sum 1024): windows
per order are m cyclic + (m−33) non-cyclic, ×2 endians, + 4 exact
forms = 4m−62 per order, totalling 4·1024 − 62·6 = 3,724
generated.

| Family group | Construction | Generated | Unique ≤ |
|---|---|---:|---:|
| each `d2_<value>_<form>` (×20) | 5 values × 4 forms × 6 orders, cyclic + non-cyclic | 3,724 | 1,042 per distinct representative |
| **Total** | | **74,480** | **14,588** |

Unique bound = 14 distinct representatives × (base-order cyclic
windows (256+128+128 starts ×2 endians = 1,024) + exact forms
(3 base orders × (cyclic + non-cyclic + reversed-cyclic)
×2 endians = 18)) = 14 × 1,042 = 14,588, inside the ~20k cap;
asserted in code. Oracle muls = 2 × unique (one for k/d, one for
c·R) ≤ 29,176. `run.py` prints per-family and total
`generated / unique / hits_k / hits_d / hits_c` and elapsed
time; exit 0 on a clean negative.

## Verdict (conditional on CI)

Expected: `hits_k=0 hits_d=0 hits_c=0`, exit 0. **If CI prints
that,** second-difference reads are dead in the forms above:
`first`/`sum`/`low`/`length`/`tone` per-row values over
full/reversed/arm orders, cyclic and non-cyclic, mod-256,
signed-clamped two's-complement, signed-clamped offset, and
offset-mod byte encodings, every window and whole-stream exact
form, BE and LE, as `k`, `d`, and `c` — conditional on
transcription fidelity. That conditional is sharpest here
**[INFERENCE]**: one wrong row value corrupts three consecutive
d2 bytes and every window covering them, so a negative closes
the exact-transcription second-difference lane, not d2 encoding
under a repaired transcription (suspects arm A=2, arm B=5
**[PROVEN, seat 059]**).

## Residual / next

Not covered, in rough prior order:

1. **Flattened second differences** over all-codepoint low bytes
   (815/416/399 lengths), the flat analogue seat 071 covered for
   first differences.
2. **Wider encodings**: signed 16-bit BE/LE d2 pairs from full
   `first`/`sum` values (clamped to int16), not byte forms.
3. **Symmetric clamp** [−127, 127] and sign-magnitude byte
   forms; the [−128, 127] saturation here is the int8 standard
   but not the only author-script choice.
4. **Tone variants**: default vs none distinguished (e.g. 0 vs
   6), pair rows summed or second-modifier, tone from the CSV
   field rather than codepoints.
5. **Length variants**: UTF-8/UTF-16 byte length instead of
   codepoint count; `last`-codepoint value in place of `first`.
6. **Stride-2 second differences** (`v[i+4] − 2v[i+2] + v[i]`)
   and d2 of absolute first differences.
7. **Error-tolerant d2**: windows under the seat 059 suspect
   rows' repair neighbourhoods, only if a future seat revives
   differential encoding with a reason; unnamed grinding does
   not justify it.

Keyword-kwarg trap grep over `run.py` and this file: clean
(verified by grep before delivery). No f-strings, no base64 in
`run.py`.
