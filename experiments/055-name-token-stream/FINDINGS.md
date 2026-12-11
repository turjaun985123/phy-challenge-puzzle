# Seat 055 — Emoji name-token dictionary-id stream

Status: **designed, CI-pending.** No local execution was performed
(CI-only law). Counts below are exact by construction where stated;
dictionary sizes and the token-sequence lengths are printed by CI,
not asserted here. A hit prints `HIT` + family + role only — never
the scalar, never a WIF. Puzzle state entering this seat: unsolved,
hits 0 across all prior seats.

## Hypothesis

The author encoded `k` (or `d`) as a byte stream of **dictionary ids
of the words in the emoji names** — a no-hashing text encoding where
each name token maps to one byte via a dictionary. This is token
*identity*, distinct from the two dead name channels: seat 009 tested
name initials / word initials / full-name ASCII streams, and seat 040
tested name-length-derived values. Neither touches a word-id
dictionary, so this family is untested.

Caveat stated up front: the dictionaries here are **corpus-internal**
(built from the 256 transcribed names). If the author used a global
emoji-name dictionary (e.g. the full Unicode CLDR name list), ids
would differ. This seat tests the corpus-internal version, which is
the only one a solver can reconstruct from the image alone without
pinning an external wordlist version.

## Method

`run.py` (deterministic, pure stdlib) reads
`experiments/002-emoji-transcription/transcription.csv` (name + arm
columns, sorted by index) and `tools/oracle.py`
(`mul_jac` / `compress` / `decode_signature`).

**Tokenization variants** (lowercase alpha tokens via `[a-z]+`):

1. `raw` — all tokens (`woman gesturing no medium light skin tone`).
2. `notone` — skin-tone phrase tokens stripped
   (`light medium dark skin tone` removed).
3. `notone_nogender` — additionally gender words stripped
   (`man woman men women person people male female boy girl`).

Rows left empty by stripping contribute a `0` byte in the first-token
stream and the empty string in the whole-name dictionary; the empty
count per variant is printed.

**Id schemes** (per variant, dictionary sizes printed by CI):

- `alpha` — alphabetical dictionary id mod 256.
- `freq` — frequency-rank id mod 256, ties broken alphabetically.
  Token frequencies counted over all token occurrences; whole-name
  frequencies over rows.

**Streams** (per variant × scheme):

- `first` — first-token id per row (256 bytes).
- `whole` — whole-name id per row (256 bytes; dictionary over
  distinct joined token strings).
- `seq` — token-sequence stream: every token's id concatenated in
  row order (length printed by CI).

**Readings:** each stream as `full` / `armA` / `armB` /
`rev` (reversed full) substreams; 32-byte windows, big- and
little-endian. Row streams use stride 8 (offsets include 0, centre
112/48 and end 224/96); the token-sequence stream uses stride 16.
Stride grows adaptively if needed to cap windows per substream
(40 row / 70 seq), and the final end-aligned window is always
included. Substreams shorter than 32 bytes (not expected) fall back
to tile/pad forms.

**Sel9 forms** (generated first, most author-plausible): the 9 rows
selected by the significant `s` bytes as 1-based positions — their
`first`/`whole` ids in s order, ascending order and reversed s
order, tiled to 32 bytes, zero-padded right and zero-padded left;
plus the selected rows' full token sequences (s order and ascending)
in the same three 32-byte forms. Both endians throughout.

**Checking:** every unique scalar is checked once with `mul_jac` as
both `k` (`x mod n == r`, z-free) and `d` (compressed point equals
target pubkey). Duplicates across families are counted, not
rechecked.

**Controls** (printed, not asserted): row count; `s` significant-byte
count and sel9 positions; arm counts; sel9 arm membership in s order;
the H body (codepoint low bytes of sel9 rows) length and on-curve
status for both orders and both prefixes — the seat-003 checkpoint
recomputed; `mul_jac(1) == G`.

## Counts (by construction; CI prints the exact values)

| Family | Generated |
|---|---|
| sel9 `first`/`whole`: 3 variants × 2 schemes × 2 kinds × 3 orders × 3 forms × 2 endians | 216 |
| sel9 `seq`: 3 × 2 × 2 orders × 3 forms × 2 endians | 72 |
| `first`/`whole` windows: 12 combos × (29 full + 13 armA + 13 armB + 29 rev) × 2 endians | 2016 |
| `seq` windows: 6 combos × ≤4 substreams × ≤71 windows × 2 endians | ≤ 3408 |
| **Total generated** | **≤ 5712** |

Unique ≤ generated, so scalar multiplications (unique + 1 control)
are **< 6000 by construction**; CI prints generated / unique /
duplicates / invalid / muls / hits and the per-variant dictionary
sizes and token totals. Pure-stdlib Jacobian multiplication of
≤5712 scalars is sized to finish well inside the 45 s budget;
exit code 0 either way.

## Verdict

CI-pending. If CI prints `hits 0`, the corpus-internal name-token
dictionary-id family — alphabetical and frequency-rank ids, raw /
tone-stripped / tone+gender-stripped tokenization, first-token,
whole-name and full token-sequence streams over full/arm/reversed
readings, strided 32-byte windows BE/LE, and the sel9 pointed forms —
is dead as both `k` and `d`, joining initials (009) and name lengths
(040). That would leave name-derived encodings alive only in forms
this seat deliberately did not cover (below). If CI prints a `HIT`,
the family + role line identifies the exact construction; the scalar
is never printed (repo law).

## Next

- **Global dictionary**: ids from the full Unicode/CLDR emoji name
  list (alphabetical over all emoji names, or CLDR order) instead of
  the corpus-internal dictionary — the main structural gap.
- **Id offset**: `id + 1 mod 256` (1-based dictionary) for all
  streams; cheap doubling, excluded here only for the mul budget.
- **Full sliding windows** (stride 1) on the single most plausible
  stream (`raw`/`alpha`/`first`, full, BE) if strided coverage is
  judged too thin.
- **Other per-row reductions**: last-token id, sum/xor of token ids,
  token-count-weighted ids.
- **Sub-word tokens**: character n-gram dictionary ids, bridging
  toward seat 009's dead initials from the other side.
