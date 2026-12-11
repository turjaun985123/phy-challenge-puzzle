# Seat 112 (Batch 12) — Meta-letter-indexed arm interleavings

Status: **designed, CI-pending.** No local execution was performed
(CI-only law). Generated counts are exact by construction and
asserted in `run.py`; unique/hits/elapsed become final only when
CI prints them on the integrating commit. A hit prints `HIT` +
family/role, with hit counts per role in the summary line — never
the scalar, never a WIF. No candidate hashing.

## Hypothesis

Seat 091 recovered the context: KarTonP framed the meta-clue
phrase `gvonys fhelucrM kbZ` as being about *what steps to take*,
claimed it "provides two clues right away", and the author
answered "The third one helps as well." Batch 11 then closed, in
k/d/c roles: reversal × half operation pairs on whole streams
(101: 2,940/2,705), 3-step pipelines over single streams (102:
1,868/1,868), and the phrase numeric surface as extraction
parameters over single streams (105: 14,214/12,800). Seat 110
ranked this seat second in Batch 12 and named it a component of
the meta-retirement criterion, on the grounds that
phrase-as-interleave-program is a different mechanism: the 17
letters (words **6-8-3**, all distinct, capitals word-final
`M`=13 and `Z`=26 at flat positions 14 and 17) drive a
two-pointer merge of the arm-A and arm-B streams, each letter
selecting which arm supplies the next bytes, how many, and from
what offset. Arm interleaving is not in the ANALYSIS dead list —
transpose (094) and geometric arm pairing (086) are other
correspondences, and 105 read arm A and arm B only separately.

## Method (`run.py`, deterministic, pure stdlib)

Data: `experiments/002-emoji-transcription/transcription.csv`,
arms 128/128 in draw order (arm A = odd positions, arm B = even,
asserted). Three stream pairs, arm A against arm B: `first_cp`
(first-codepoint low bytes, the seat-003 H byte type), `all_cp`
(all codepoint low bytes flattened per arm; lengths printed by
CI, not asserted), `last_cp` (last-codepoint low bytes).
Letter sequences: a1z26, ASCII, rank among the 17 distinct
letters, word-length-per-letter. Arm selectors (0 = A, 1 = B):
alternation starting at A or B, a1z26 parity (odd → A), case
(upper → B, so only `M`/`Z` steps draw from B), vowel → B,
a1z26 > 13 → B. Direction pairs cover both arms forward, both
reversed, and the two mixed readings; offsets rotate both arm
pointers. Pointers wrap within their arm; the 17 letters cycle
until 32 bytes are collected (256 for the merge family).

Anchors asserted (construction-exact only): phrase shape above;
a1z26 and rank tables; mask lengths and the hand-counted case
(2), vowel (3), and word-initial (3) mask weights; selector and
two-pointer take controls on synthetic data; strict base64
guard — `signature_b64_corrected` decodes with validation to 65
bytes agreeing field-for-field with the oracle decode; header
39, so recid 0, and `r + N >= P` so recid 2/3 would put x out
of field and only recid 0/1 are possible (the k check
`x(kG) mod n == r` covers both y parities); sel9 positions all
arm A with codepoint low bytes == H body, H on-curve;
`mul_jac(1) == G`; R decompresses at x = r with y parity =
recid; Q decompress/recompress roundtrip.

| Family | Construction | Generated |
|---|---|---|
| `run_program` | 3 pairs × 4 sequences × run mods {2,3,4,6,8,13} (run = ((value−1) mod m)+1) × 6 selectors × 4 direction pairs × offsets {0,13,26} | 5,184 |
| `skip_program` | 3 pairs × 3 sequences (a1z26/ASCII/rank) × 4 selectors × skip mods {8,13,17,26,128} (letter value = offset jump in chosen arm) × fixed runs {1,2,4} × 2 direction pairs | 1,080 |
| `mask_interleave` | 3 pairs × 8 period-17 masks (case both polarities, vowel both polarities, parity, half, rank-odd, word-initial) × offsets {0,3,6,8,13,17,26} × 4 direction pairs × advance {taken-only, both} | 1,344 |
| `word_block` | 3 pairs × 10 block sequences (6 permutations of 6-8-3, (13,26), (26,13), (3,13,26), (26,13,3)) alternating arms × 2 start arms × 4 direction pairs × offsets {0,3,6,8,13,26} | 1,440 |
| `index_interleave` | 3 pairs × 4 sequences × 6 selectors × index modes {absolute, cumulative, mirrored} × offsets {0,−1,13} × run lengths {1,2} | 1,296 |
| `full_merge_windows` | (3 pairs × 2 sequences × run mods {2,3,6,8} × 4 selectors × 2 direction pairs) 256-byte merges × first/centre/last windows × both byte orders | 1,152 |
| **Total** | | **11,496** |

Global dedup by scalar (first generating family owns hit
attribution); unique ≤ 11,496 by construction. Each unique
scalar gets two `mul_jac` calls serving three roles: k
(`x(kG) mod n == r`), d (point == Q, confirmed by
`oracle.is_hit` on a match), c (`c*R == Q`). CI prints
per-family generated/new-unique, total
generated/unique/duplicates/skipped-zero,
`hits_k/hits_d/hits_c/hits`, oracle muls (= 2 × unique),
elapsed. Exit 0.

## Why this is not already dead

- 101: operation pairs on single streams; even-odd deinterleave
  there separates arms, it never merges them under letter
  control.
- 102: order × value × assembly pipelines on single streams;
  its even-odd/riffle shuffles are fixed permutations of one
  stream, not a letter-programmed two-pointer merge.
- 105: starts/steps/strides/selectors on six single streams
  including each arm alone; no candidate there mixes bytes from
  both arms under per-letter arm choice.
- 008/019: phrase as content/decoding and as s-style indices,
  k/d only; superseded framing per seat 091.

Honest overlap: individual ingredients (alternation, offsets
13/26, word-length blocks, selector positions) have appeared in
earlier seats in other compositions. A negative closes this
grid, not the ingredients in every composition.

## Boundaries (what a negative does not close)

- Byte type is codepoint low bytes only; tone, name, grey, and
  equivalence-class arm streams are not interleaved here.
- Run lengths are value-mod forms and fixed/block forms only;
  raw value-as-run (up to 26, or ASCII up to 122) without a mod
  is covered only through the (13,26) block sequences, not
  per-letter.
- Selectors are the six named letter properties; word-index
  selectors beyond the word-initial mask, and selectors driven
  by the *previous* letter, are residuals.
- Offsets rotate both arms by the same amount; independent
  per-arm offsets, and offsets that advance per word, are not
  gridded.
- Windows are the first 32 collected bytes (plus first/centre/
  last of the 256-byte merges); every-window reads of merged
  streams are a different, larger grid.
- Conditional on the single transcription, rows 9/52/244
  included, like every exact-form family since seat 002.

## Verdict (CI-pending)

Expected printout: `generated=11496`, `unique<=11496`,
`hits_k=0 hits_d=0 hits_c=0 hits=0`, exit 0. A negative closes
exactly the grids above: meta letters as arm/offset/run-length
program over these three stream pairs, in k/d/c roles. Per seat
110's pre-registered criteria, that negative is one of the three
components of meta retirement — it does **not** retire the meta
lead by itself: the enumerated operation-triple space over the
s→H pipeline must still be printed with its size and exhausted,
and seat 120 applies the criteria. A HIT line would name the
family and role; the coordinator escalates immediately and the
scalar is never printed. The puzzle is not solved by this seat
unless CI prints a `HIT` line, and no claim here says otherwise.

## Next step

1. Coordinator: append CI generated/unique/hits/elapsed here.
2. If negative: the remaining meta space is the operation-triple
   enumeration over the s→H pipeline named in seat 110's
   retirement criterion; raw-value runs and per-arm independent
   offsets are residuals needing a named reason, not a re-grid.
3. Ask-the-author pack unchanged: Q10b (which three steps),
   Q11 (does "This is a hint." endorse c).

Keyword-kwarg trap grep over `run.py` and this file: clean
(verified by grep before delivery). No f-strings in `run.py`.
