# Seat 101 (Batch 11) — meta-clue steps 1–2: reversal × rot-13/half as operations on puzzle data

Status: **designed, CI-pending.** No local execution was performed
(CI-only law). Counts are exact by construction; the verdict
becomes final only when CI prints it on the integrating commit.
A hit prints `HIT` + family/role only — never the scalar, never
a WIF. This seat reconstructs the first two of the three step
clues seat 091 recovered; the third clue is another seat's scope.

## Hypothesis

KarTonP's framing, which the author answered without correction
(seat 091): the phrase `gvonys fhelucrM kbZ` is not Latin-alphabet
content but exhibits **steps to take**. unaimous guessed the two
steps are reversal and rot-13(half?); KarTonP explored both, then
appended `UPD ROT-13 = No`; the author: "The third one helps as
well." Hypothesis: step 1 is a reversal-family order operation
and step 2 is a half/rot-family operation, applied to puzzle
data (transcription streams, signed text, the proven s→H
pipeline), in some order, and the result read as a 32-byte scalar
in role k, d, or c. The `ROT-13 = No` update is treated as
closing rot13 **as a decoding of the phrase** (its scope is not
recorded in-thread), not as closing half/rotate operations on
the data — those are exactly what this seat tests, with
identity controls so a single-step hit is distinguishable from
a pair hit.

## Surface correction (exact, hand- and construction-checked)

The phrase is **17 letters, words 6-8-3**, all 17 distinct
(b c e f g h k l m n o r s u v y z), capitals exactly word-final
in words 2–3 (`…rM`, `…bZ`, flat positions 14 and 17), vowels
o/e/u only, initials `g f k`, finals `s M Z`, missing letters
**a d i j p q t w x** (9 letters — the same count as the 9
significant s bytes; coincidence until proven otherwise).
Seats 008/019 prose says 6-7-3 and 16 letters; their code used
the real string, so their decoding sweeps stand, but their
6-7-3 length-pattern trigram search tested the wrong pattern.
The aakhey missing-letter list quoted in seat 091
(C D G J K N Q V W) is inconsistent with the phrase as written
(c, g, k, n, v are present; a, i, p, t, x are absent but
unlisted) and should not be cited without re-fetching that post.
a1z26 values: `7 22 15 14 25 19 / 6 8 5 12 21 3 18 13 / 11 2 26`
— note M=13 at flat position 14, Z=26 closing the string, and
rot13 swaps the two capitals exactly (M↔Z), which is presumably
what made unaimous guess rot-13(half?): 13 is half of 26, and
the only capitals sit at the half and full alphabet marks.

## What the community / prior seats actually tried

| Who | Transform tried | Result |
|---|---|---|
| unaimous (quoted in KarTonP reply 75) | guessed steps = reversal + rot-13(half?) | guess only, no method recorded |
| KarTonP (reply 75) | explored reversal and rot-13 | `UPD ROT-13 = No`, scope/method unrecorded |
| Seat 008 | phrase as decoding: Caesar ×25, Atbash, affine ×312, reversals ×7 (whole/per-word/word-order/halves/even-odd), Vigenère ×34 keys, keyboard/layout shifts, a1z26 indices into signed text, s-byte shifts/XOR; anagram + length-pattern checks; base64/58/32 fragments; oracle k/d on ≤240 candidate strings | no decoding; troll-leaning |
| Seat 019 | pre-registered closure: ~435 scored decodings (incl. masking readings, 4×4 grid transpositions), anagram exact cover 17±1 letters, ~4,450 base-fragment decodes incl. missing-char completion, acrostic vs OP text, meta values as s-style transcription indices (351 constructions), oracle k/d ≤2,200 muls | CLOSE-AS-BAIT, reopened by seat 091 on its own condition |
| Seat 091 | 8 operation combinations (reversal × rot13 × atbash) on the 17 letters as a1z26 transcription positions (3 modes, fwd/rev) | bounded grid, CI-pending at writing |

Hand-checkable decodings, for the record: whole reverse
`Zbk Mrculehf synovg` (capitals become word-initial — the only
reading where the case pattern looks like sentence case, word
lengths 3-8-6); rot13 `tibalf suryhpeZ xoM`; Atbash
`telmbh usvofxiN pyA`. None is English, consistent with
KarTonP's steps-not-alphabet framing. Nobody in the recovered
record applied reversal/half operations **to the puzzle data
streams themselves** as a pair; that is the gap this seat fills.

## Step-clue readings enumerated, and which are implemented

| Surface feature | Step reading (operation on puzzle data) | Here |
|---|---|---|
| capitals word-final; reverse makes them initial | reverse reading order: whole stream (spiral outside-in), per-block, block-order (word-order analogue), centre-out / outside-in literal inside-out, even/odd deinterleave = arm separation | step 1: 12 ops incl. identity control; block sizes 6/8/3 from word lengths |
| M=13, Z=26; rot13 swaps capitals | half-turn: rotate stream by half (128 of 256 = antipodal/arm swap, 64 of an arm), rotate by 128, rotate positions ±13, byte ±13, xor 13, alpha rot13 | step 2: 10 ops incl. identity control |
| unknown Caesar amount | byte-add shift 1..25 (all Caesar as data step) × identity/reverse | `caesar` family |
| Atbash / affine shape | all 312 affine maps (Caesar a=1, Atbash a=25 members) on meta values as transcription positions | `affine_index` family; byte-Atbash also in step 2 |
| case pattern (2 capitals / 15 lower) | period-17 selection mask over streams; likewise vowel (3) / consonant (14) masks | `mask` family |
| word lengths 6-8-3 | block sizes (above); also strides/offsets 6/8/3, arm rotation by 6/8/3 | blocks implemented; strides **not** — named next |
| 17 distinct, 9 missing | no-repeat selection / permutation key; missing set as 9 selectors like s bytes | not implemented beyond affine indices — third-clue territory |
| initials gfk / finals sMZ, spaces | boundary markers, segment-wise ops on signed text | not implemented — named next |
| transpose / bit-reverse / nibble swap | other "reversal" geometries (16×16 transpose of the 256 stream) | not implemented — named next |

## Method (`run.py`, deterministic, pure stdlib)

Anchors asserted (construction-exact only): phrase surface
above; header 39; 9 s bytes all odd/distinct; sel9 positions
all arm A; sel9 codepoint low bytes == H body (32 bytes);
arms 128/128; `mul_jac(1) == G`; R = decompress(02‖r) with
x == r, even y (recid 0); Q = decompress(target pubkey);
stream lengths. Streams: full/armA/armB first-codepoint low
bytes, full all-codepoint low bytes, emoji-name initials,
signed-text bytes, meta a1z26 values. Candidate = step1 op,
then step2 op, then first/last 32-byte window (short streams
tiled); scalar = window big-endian mod n, zero skipped.
Every unique scalar checked via `oracle.mul_jac` in three
roles: k (`x(kG) mod n == r`), d (compressed point == target),
c (`c*R == Q`). No hashing anywhere.

## Counts (by construction; unique/hits printed by CI)

| Family | Construction | Generated |
|---|---|---|
| `main` | 7 streams × 12 step1 × 10 step2 × 2 windows | 1,680 |
| `caesar` | 3 streams × {identity, reverse} × shifts 1..25 × 2 windows | 300 |
| `affine_index` | 312 affine maps × fwd/rev index stream | 624 |
| `pipeline` | {H body, s bytes} × 12 step1 × 10 step2 × 1 window | 240 |
| `mask` | 2 streams × 4 period-17 masks × 2 step1 × 3 step2 × 2 windows | 96 |
| **Total** | | **2,940** |

Unique ≤ 2,940 (printed, with per-family first-seen counts);
oracle work ≤ 2 `mul_jac` per unique scalar, designed to run
well under 60 s in CI (elapsed printed). Expected printout if
negative: `generated=2940`, `hits_k=0 hits_d=0 hits_c=0`.

## Verdict (conditional on CI)

- **If CI prints a HIT**: the family label names the exact
  stream + step1 + step2 + window and role; steps 1–2 are
  identified, the third clue is then either already absorbed
  (identity control winning would mean only one step is real)
  or still owed — coordinator escalates immediately, scalar
  never printed.
- **If CI prints hits=0**: reversal×half operation pairs on
  these streams/windows are dead in all three roles. That does
  **not** close the step-clue reading: KarTonP's `ROT-13 = No`
  plus a negative here would push step 2 away from half/rotate
  toward the unimplemented readings (strides 6/8/3, transpose,
  segment-wise ops, missing-letter selectors), and step 1
  could act on a stream not in the set (tone/grey streams,
  antipodal-pair streams). The surface correction (6-8-3, 17
  letters, true missing set) stands regardless.

## Next step

1. Coordinator: append CI generated/unique/hits/elapsed here;
   fix the 6-7-3/16-letter prose in seats 008/019 findings or
   note the correction in ANALYSIS.md; re-fetch or drop the
   aakhey missing-letter row.
2. If negative: stride/offset readings of 6-8-3 and 16×16
   transpose as step 1, paired with the same step-2 set;
   segment-wise reversal of the signed text (word/sentence
   order) as a stream.
3. Third-clue seat should state its candidate operation in the
   same pair/triple harness so triples compose with this grid
   instead of re-running it.

Keyword-kwarg trap grep over `run.py` and this file: clean
(verified by grep before delivery). No f-strings in `run.py`.
