# Seat 118 — Name token-length concatenated stream

Status: **designed, CI-pending.** No local execution was performed
(CI-only law). Census numbers (token totals, stream lengths,
histograms) are derived and printed by CI before any candidate is
checked; none is asserted here with a guessed value. Counts below
are exact formulas in those census lengths. A hit prints `HIT` +
family + role only — never the scalar, never a WIF. Puzzle state
entering this seat: unsolved, hits 0 across all prior seats. This
is the lane ranked eighth for Batch 12 by seat 110, ranked low
honestly — the name prior is weak.

## Hypothesis

The author encoded `k`, `d` or `c` as the **concatenated lengths
of the words in the emoji names** — one byte per token, in draw
order, with arm-A and arm-B subsequences. A name table plus a
one-line reduction (`len` of each word, concatenated) is a
no-hashing encoding a solver can reconstruct from the image plus
a name list.

Why the dead list does not already kill it:

- **Seat 055** read token *identity* (dictionary ids of the
  words). A length stream is not a function of the id stream.
- **Seat 040** read whole-name length — one value per row, a
  256-byte stream with row-aligned windows. Concatenated token
  lengths form a longer stream whose row boundaries fall at
  token offsets, so its windows are different candidates.
- **Seat 095** read whole-name alphabetical rank. Rank depends
  on the whole name's position among all 256 names; token
  lengths depend only on word shapes.
- **Seat 097** read ZWJ segment lengths of the glyphs, not name
  token lengths.

## Method

`run.py` (deterministic, pure stdlib) reads
`experiments/002-emoji-transcription/transcription.csv` (name,
arm, codepoints columns, sorted by index) and `tools/oracle.py`
(`mul_jac` / `compress` / `decompress` / `decode_signature`).

**Census first, derived.** All streams are built first; CI prints,
per tokenization, total tokens, arm-A/arm-B token counts, empty
rows, min/max/distinct token lengths, the full length histogram,
sel9 token counts, pairwise stream equality between
tokenizations, decimal digit-stream lengths, and the planned
generated count per family computed from those lengths — all
before the first candidate is checked. Asserts cover proven
anchors, synthetic controls and identities only (arm tokens sum
to the total; planned equals generated per family; oracle muls
equal twice unique). No census value is asserted.

**Tokenizations** (the token definition is the main fork; the
probe name `woman gesturing NO: medium-light skin tone` is a
synthetic control asserted in code):

1. `alpha_raw` — lowercase `[a-z]+` tokens: `[5,9,2,6,5,4,4]`
   (seat 055 tokenization, for comparability).
2. `alpha_notone` — skin-tone phrase tokens stripped
   (`light medium dark skin tone`): `[5,9,2]`.
3. `alpha_notone_nogender` — additionally gender tokens stripped
   (`man woman men women person people persons male female boy
   girl`): `[9,2]`.
4. `space_raw` — whitespace split, punctuation counted in the
   length (`judge:` is 6, `medium-light` is 12): `[5,9,3,12,4,4]`.
   This is what a naive author script over CLDR-style names
   produces.
5. `space_base` — whitespace split of the pre-colon part (base
   name without its tone suffix): `[5,9,2]`.

Rows left empty by stripping contribute no tokens; the empty-row
count per variant is in the census.

**Encodings** (every unique scalar checked as `k` —
`x(kG) mod n == r`, z-free — as `d` — compressed `kG` equals the
target pubkey — and as `c` — `c*R == Q`, the seat 091 lead,
standard oracle from seat 110 onward; duplicates counted, not
rechecked; zero counted invalid):

- `plain` — one byte per token length; every 32-byte window at
  stride 1 over full draw order and the arm-A / arm-B
  subsequences, big- and little-endian. Reversed-stream windows
  are deliberately not generated separately: the reversed window
  set read big-endian is exactly the original window set read
  little-endian, so both endians already cover reversal. A
  substream under 32 bytes (not expected) falls back to
  tile/pad-right/pad-left forms.
- `sel9` — token lengths of the 9 rows selected by the
  significant `s` bytes as 1-based positions, concatenated in s
  order, ascending order and reversed s order, tiled /
  zero-padded right / zero-padded left to 32 bytes, both
  endians, per tokenization.
- `fold` — xor-fold and add-fold of each plain stream (full,
  arm A, arm B) down to 32 bytes, both endians, per
  tokenization.
- `decimal` — `alpha_raw` lengths joined as a decimal digit
  string (lengths 5, 9, 2 become the digits `592`; a two-digit
  length contributes two digits); 32-digit windows at stride 2
  plus the end-aligned window, over full, arm A, arm B and the
  reversed digit stream of each, parsed as a decimal integer.
  Reversal is not redundant here: decimal parsing has no endian
  twin. Stride 2 (not 1) bounds this secondary encoding; the
  census prints the digit lengths so the coverage is visible.

**Controls asserted** (proven anchors only): 256 rows, indices
1..256; arms 128/128; header 39; `s` significant bytes exactly
`5b890b292ba1abd9b1`, all odd, distinct; sel9 positions exactly
{11, 41, 43, 91, 137, 161, 171, 177, 217}, all arm A; H body
(sel9 codepoint low bytes, ascending) byte-for-byte, on-curve
with prefix 03; `mul_jac(1) == G`; R point x == r and Q
decompress/compress roundtrip for the c role; synthetic
tokenizer, window-offset, tile/pad and decimal-parse controls.

## Counts (exact formulas in census lengths; CI prints values)

Let `L(v, sub)` be the census token count of variant `v` on
substream `sub` (full / armA / armB), and `D(sub)` the census
decimal digit count of `alpha_raw` on `sub`. Window counts use
`W(len, stride)` = number of stride-spaced 32-wide offsets with
the end-aligned offset always included (0 if `len < 32`).

| Family | Generated |
|---|---:|
| `plain` (15 families) | sum over 5 variants × 3 substreams of `2 × W(L(v,sub), 1)`, with `2 × 3` tile/pad forms replacing any substream under 32 |
| `sel9` (5 families) | 5 × 3 orders × 3 forms × 2 endians = **90** |
| `fold` (5 families) | 5 × 3 substreams × 2 folds × 2 endians = **60** |
| `decimal` (6 families) | sum over 3 substreams of `2 × max(1, W(D(sub), 2))` (forward + reversed) |
| **Total** | planned total printed by CI from the census, asserted equal to generated |

Unique ≤ generated; oracle multiplications are exactly
2 × unique (against G for k/d, against R for c), asserted. Plain
and sel9/fold scalars have small bytes (token lengths, per the
census histogram), so their bit length is well under 256 and
each `mul_jac` is proportionally cheaper than a full-size
scalar; decimal scalars are 32-digit numbers. CI prints
generated / unique / invalid / muls / hits per family and in
total; exit code 0 either way.

## Verdict

CI-pending. If CI prints `hits=0`, the name token-length
concatenated stream family — five tokenizations (alpha raw /
tone-stripped / tone+gender-stripped, whitespace raw, whitespace
base), plain byte windows at stride 1 over draw order and arm
subsequences in both endians (reversal covered by the endian
twin), sel9 assemblies, xor/add folds, and the alpha-raw
decimal digit-string windows — is dead as `k`, as `d` and as
`c`, conditional on transcription fidelity (names included;
rows 9/52/244 are known non-RGI glyphs, and their names ride
along). That closes the last named name-derived stream from
seat 110's ranking alongside initials (009), whole-name length
(040), token ids (055) and name rank (095), and reads as one
more name-channel death consistent with the weak name prior
seat 110 stated. If CI prints a `HIT`, the family + role line
identifies the exact construction; the scalar is never printed
(repo law).

## Next

- **Nibble packing**: token lengths are small (census max
  printed); two lengths per byte (`len << 4 | next`) is a
  different stream this seat deliberately did not spend muls
  on. Only worth a seat if a name channel ever shows signal.
- **Decimal stride 1 / other tokenizations**: the decimal
  encoding ran at stride 2 on `alpha_raw` only; full coverage
  is a cheap doubling if judged necessary.
- **Token-count-per-row stream**: one byte per row counting its
  tokens (256-byte stream) — adjacent to whole-name length
  (040) but not identical to it; not covered here.
- **Length transforms**: length+1, complement, adjacent delta
  of the concatenated stream — unnamed re-grids unless a
  mechanism names them; do not run on completeness grounds.
- **Global name table**: lengths from a pinned CLDR/Unicode
  name list instead of the transcribed names, mirroring the
  global-dictionary gaps left by seats 055 and 095; needs the
  external table pinned in-seat.

## Traps and honest limits

- **Token definition is a fork, not a fact.** The five
  tokenizations are this seat's pre-registration. An author
  script splitting on hyphens only, stripping punctuation
  differently, or using a different name table (CLDR short
  names, Unicode 1.0 names) produces a different stream; a
  negative closes exactly the five forms above. The census
  pairwise-equality lines show which forms collapse into each
  other on this transcription, so the effective coverage is
  visible rather than assumed.
- **Small-alphabet scalars.** Plain windows are built from a
  handful of distinct length values (histogram in the census),
  so duplicate windows across variants and offsets are expected
  and dedupe counts them; unique, not generated, is the real
  coverage number.
- **Stride asymmetry.** Plain coverage is stride 1 (complete
  for its forms); decimal coverage is stride 2 with the
  end-aligned window, so half the decimal offsets are unread —
  stated, not hidden.
- **Transcription conditional.** Like every exact-form family
  since seat 002, a negative is conditional on the single
  community transcription, names included. Batch 12 seats
  113/114 are the routes that weaken that conditional.
- **Scope of a negative.** It closes token-length streams in
  the forms above. It does not close name-derived encodings in
  general (global tables, other reductions), and it says
  nothing about the meta-clue three step-clues or the c role
  beyond this family checking all three roles.

Keyword-kwarg trap grep over `run.py` and this file: clean
(verified by grep before delivery). No f-strings in `run.py`.
