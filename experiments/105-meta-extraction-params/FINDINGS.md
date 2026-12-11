# Seat 105 (Batch 11) — Meta phrase as extraction parameters

Status: **designed, CI-pending.** No local execution was performed
(CI-only law). Counts are exact by construction and asserted in
`run.py`; unique/hits/elapsed become final only when CI prints
them on the integrating commit. A hit prints `HIT` + family/role
only — never the scalar, never a WIF. No candidate hashing.

## Correction first: the phrase is 6-8-3, not 6-7-3

`gvonys fhelucrM kbZ` has word lengths **6-8-3 = 17 letters**
(`fhelucrM` is eight letters), all 17 distinct when lowercased.
Seats 008/019 and this seat's brief said 6-7-3 / 16 letters;
seat 091's code already used the 17-letter string. This seat
grids **both** triples — every permutation of (6,8,3) and of
(6,7,3) — so the brief's parameter grid is covered exactly and
the true lengths are covered too. Any earlier argument resting
on "16 letters" (008's base64 16-char → 12-byte fit, 019's
16+1 missing-char arithmetic, anagram covers of 16 letters)
should be re-read with 17; that re-audit is not this seat.

## Hypothesis

Seat 091 recovered the context: KarTonP framed the phrase as
being about *what steps to take*, not Latin-alphabet content,
claimed it "provides two clues right away", and the author
answered "The third one helps as well." Seats 008/019 tested
the phrase as a cipher/index source and closed the decoding
reading; 091 tested reversal/rot13/atbash operation triples as
index streams (48 candidates). Untested: the phrase's numeric
surface as **extraction parameters** — starts, steps, strides,
counts, shifts, selectors — over the two data surfaces (emoji
transcription, signed text), checked in all three scalar roles
including the c-ratio role (`c*R == Q`) 091 named. That is this
seat. It does not revive decoding the phrase to English.

## Parameter surface (asserted exactly in `run.py`)

| Sequence | Values |
|---|---|
| a1z26 | 7 22 15 14 25 19 6 8 5 12 21 3 18 13 11 2 26 |
| a0z25 | a1z26 − 1 |
| ASCII | 103 118 111 110 121 115 102 104 101 108 117 99 114 77 107 98 90 |
| ASCII−64 | ASCII − 64 (M→13, Z→26, lowercase 33–58) |
| rank_sorted | 5 15 11 10 16 13 4 6 3 8 14 2 12 9 7 1 17 (rank among the 17 distinct letters b c e f g h k l m n o r s u v y z) |
| rank_rev | 18 − rank_sorted |
| diff_mod26 | 15 19 25 11 20 13 2 23 7 9 8 15 21 24 17 24 (successive a1z26 differences mod 26, 16 values) |
| absdiff | 15 7 1 11 6 13 2 3 7 9 18 15 5 2 9 24 |
| wordlen_per_letter | 6×6, 8×8, 3×3 |

Capitals: `M` at letter index 13 (position 14, word 2 internal
position 8), `Z` at index 16 (position 17, word 3 internal
position 3); ASCII 77 / 90; a1z26 13 / 26. Note M's a1z26 value
13 equals its 0-based index, and Z's value 26 is the alphabet
end — recorded as parameter coincidences, not evidence.

Streams (6): `emoji_full_first` (256 first-codepoint low bytes),
`emoji_armA_first` / `emoji_armB_first` (128 each),
`emoji_all_low` (all codepoint low bytes flattened, the seat-003
H mechanism's byte type), `text_bytes` (`SIGNED_TEXT` UTF-8),
`text_alpha_lower` (signed text, lowercase a–z only). Anchors:
sel9 positions/arm A/H body on-curve, header 39, R from
compressed prefix 02 with x = r, Q decompress/recompress,
`mul_jac(1) == G`, scalar 1 not a hit.

## Families (exact generated counts, asserted)

| Family | Construction | Generated |
|---|---|---|
| `selector_positions` | 6 streams × 9 sequences as positions × offset {0,−1} × mirror {no,yes} × expand {repeat, pad-right-0, pad-left-0, reversed-repeat} | 864 |
| `start_step_stride` | 6 streams × {a1z26, ASCII, rank} × start = each value × step = each value, 32 bytes wrapping | 5,202 |
| `start_step_count` | 6 streams × a1z26 start (17) × step {3,6,7,8} × count {3,6,7,8,13,17,26}, repeat-expanded to 32 | 2,856 |
| `wordlen_triples` | 6 streams × 12 triples (perms of 6-8-3 and 6-7-3) × 9 capital-derived starts {0,2,7,13,14,16,17,77,90} × 2 modes (stride/shift/offset+, stride/xor/offset−) | 1,296 |
| `capital_grid` | 6 streams × starts {2,7,13,14,16,17,77,90} × steps {2,3,8,13,14,17,26,77,90} × byte shifts {0,13,26} | 1,296 |
| `walk_variable_steps` | 6 streams × 9 sequences × starts {0,13,16,seq[0]} × direction {+1,−1} × byte op {none, add cycled seq}; position advances by successive sequence values | 864 |
| `segment_shift_xor` | 6 streams × a1z26 start (17) × stride {1,8} × cycled seq {a1z26, ASCII, rank} × byte op {add, xor, subtract} | 1,836 |
| **Total** | | **14,214** |

Global dedup by scalar (first generating family owns hit
attribution); unique asserted ≤ 20,000 cap (and ≤ generated).
Each unique scalar gets two `mul_jac` calls serving three
roles: k (`x(kG) mod n == r`), d (point == Q, confirmed by
`oracle.is_hit` on a match), c (`c*R == Q`). CI prints
per-family generated/new-unique, total generated/unique/
duplicates/skipped-zero, `hits_k/hits_d/hits_c/hits`, oracle
muls (= 2 × unique), elapsed. Budget: ≤ ~28.4k muls worst case,
in line with prior ~20k-unique seats inside 60 s.

## Why this is not already dead

- 008: decodings, a1z26 into signed-text words/chars, raw-byte
  candidates — not parameterised extraction over streams.
- 019: byte values as s-like *indices* (13 sources × base/order/
  encoding, 351 constructions, 16/17-byte selections) — selector
  family here overlaps that idea but adds mirror/expand variants,
  rank/difference/word-length sequences, arm and text-alpha
  streams, and the c role; the other six families (start/step/
  count grids, triples, capital grid, variable-step walks,
  segment shift/xor) are new constructions.
- 091: operation-combination index streams only (48), plus the
  c role this seat adopts for every candidate.

## Boundaries (what a negative does not close)

- Selector positions are raw values (≤122), not scaled to stream
  length; deep positions in `text_bytes`/`emoji_all_low` are
  reached only via stride/walk families.
- Most families read forward only; reversal appears only in
  `selector_positions` expansion and walk direction.
- Signed text is the canonical `SIGNED_TEXT` only, not the
  8,192 layout variants; word-initial/word-length text streams
  are not included.
- Extraction is bytewise low-byte/ASCII; no tone, name, or
  equivalence-class stream (other seats' surfaces), and no
  composition of two parameter sequences beyond the grids above
  (e.g. start from one sequence, step from another, except
  F3/F4/F5's fixed sets).
- Hit attribution is first-family; a duplicate scalar generated
  by a later family would be reported under the earlier name.

## Verdict (CI-pending)

Expected printout: `generated=14214`, `unique<=14214`,
`hits_k=0 hits_d=0 hits_c=0 hits=0`, exit 0. A negative closes
exactly the grids above: the meta phrase's numeric surface as
starts/steps/strides/counts/shifts/selectors over these six
streams, in k/d/c roles. It does not close the phrase as three
*operation* clues (091's next step 2 — operation triples applied
to the s→H pipeline), nor scaled selectors, nor cross-sequence
parameter composition. The puzzle is not solved by this seat
and no claim here says otherwise.

## Next step

1. Coordinator: append CI unique/hits/elapsed; record the
   6-8-3 correction wherever 6-7-3/16-letters is cited
   (008/019 findings, ANALYSIS/HINTS if present).
2. If pursued further: scaled selectors (value × stream_len/26),
   cross-sequence start/step pairs, and operation-triple
   application to the proven s→H pipeline — each as its own
   bounded seat, not an extension of these grids.
3. Ask-the-author pack: which three steps; whether "This is a
   hint." endorses the c-ratio (unchanged from 091).

Keyword-kwarg trap grep over `run.py` and this file: clean
(verified by grep before delivery). No f-strings in `run.py`.
