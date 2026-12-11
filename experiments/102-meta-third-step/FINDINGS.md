# Seat 102 (Batch 11) — Meta-clue third-step hunt

Status: **designed, CI-pending.** No local execution was performed
(CI-only law). Counts are exact by construction and asserted in
`run.py`; the verdict becomes final only when CI prints it on the
integrating commit. A hit prints `HIT` + family/role only — never
the scalar, never a WIF.

Labels: **[PROVEN]** arithmetic/record in repo · **[CLAIM]** author
statement · **[COMMUNITY]** other posters, unverified ·
**[INFERENCE]** follows from labelled premises.

## Correction first: the phrase is 6-8-3, not 6-7-3

`gvonys fhelucrM kbZ` is word lengths **6-8-3, 17 letters, all
distinct** **[PROVEN by counting]**. Seats 008/019 wrote 6-7-3 /
16 letters, and that miscount has propagated into briefs since.
Any parameter reading built on 7 as the middle word length is
built on a typo. This seat uses 6-8-3 as the real triple and
includes 6-7-3 only as a labelled legacy control, so the dead
territory is closed explicitly rather than silently. Capitals are
the last letters of words 2 and 3: `M` (a1z26 **13**) and `Z`
(a1z26 **26**) **[PROVEN]** — note 13 is exactly the rot-13 shift
and 26 the full alphabet, sitting at the ends of the last two
words **[INFERENCE: possibly the step clues are numeric, carried
by the capitals]**. Third word `kbZ` a1z26 = **11, 2, 26**
**[PROVEN]**.

## Hypothesis

Seat 091 recovered the quoted context **[PROVEN, wap2 fetch]**:
"The third one helps as well" answers KarTonP's "This phrase
provides two clues right away" about the meta-clue, so the phrase
provides **three step-clues**. unaimous guessed the two as
reversal and rot-13(half?); KarTonP explored both, then appended
"UPD ROT-13 = No" **[COMMUNITY]**. So reversal is unrefuted,
rot-13 is community-refuted (not author-refuted), and a third
step exists that neither named. This seat enumerates plausible
third steps from everything else in the record and composes them
into bounded 3-step pipelines over the transcription and
signed-text streams, checking every candidate as `k`, `d`, and
`c` (`c*R == Q`, seat 091's recovered c-ratio role).

## Third-step candidates, ranked, and how each is encoded

| # | Candidate third step | Source | Encoded as |
|---|---|---|---|
| 1 | Masking / normalization: strip skin tones, reveal the normalized stream | Author: skin tones needed (2026-09-07), "easier and precise normalization" (2026-08-22) **[CLAIM]**; cracking-face masking→reveal reading (seats 008/019) **[INFERENCE]** | `tx_no_tone_low` stream; xor-mask value step with capital bytes `M`,`Z` cycling |
| 2 | Equivalence collapse: emojis equivalent under stripping tones/VS/ZWJ/gender/hair/direction, person bases unified | Signed text "proof-of-equivalence" **[PROVEN text]**; seat 005 | `tx_equiv_low` stream; equivalence-dedupe assembly |
| 3 | Inside-out order: centre-out (spiral) reading, or its inverse outside-in | Author: "hints are already inside-out" (2026-07-23) **[CLAIM]**; proven s→H draw order (seat 003) | `inside_out` / `outside_in` order steps |
| 4 | Shuffle 🔀: riffle or even-odd interleave (arm A/B structure) | Deleted 🔀🔄 post **[COMMUNITY, second-hand]**; 128/128 arms **[PROVEN]** | `riffle_shuffle` / `even_odd_shuffle` order steps |
| 5 | Repeat / rotate 🔄: half-turn, tiling a short stream to 32 | Same deleted post **[COMMUNITY]** | `rotate_half` order step; tile-to-32 in assemblies and measure cycling |
| 6 | Spacestamp measuring: space positions / gaps and word lengths as the measuring ruler | Signed text "spacestamps … carefully measuring" **[PROVEN text]** | `signed_space_gaps`, `signed_word_lengths` streams; measure-index family (word lengths, cumulative lengths, space positions as indices into transcription streams) |
| 7 | Modular / fractional: stride arithmetic mod stream length; fractional (even) sampling across the stream | Signed text "modular values", "fractional reserve" **[PROVEN text]** | Parameter-triple stride collection mod length; `fractional_sample` assembly |
| 8 | Word-length parameters: 6-8-3 assigned to (offset, stride, shift) in some order | Phrase shape **[PROVEN]** | Parameter-triple family, all 6 assignments (+ 6-7-3 legacy control) |
| 9 | Capital positions/values: M=13, Z=26 as shift/stride parameters | Phrase shape **[PROVEN]** | Capital triples (13,26,3) etc. in parameter family; xor-MZ mask |
| 10 | Third word encodes a step: `kbZ` = 11,2,26 as (offset, stride, shift) | Phrase shape **[PROVEN]**; "the third one" **[CLAIM]** | Parameter-triple family, all 6 assignments |
| 11 | Three words = three steps, each word's length/value parameterizing one pipeline stage | **[INFERENCE]** from 091 | The pipeline shape itself: order × value × assembly, with word-length triples parameterizing collection |
| 12 | Atbash / alphabet reversal as the value step instead of rot-13 | Seat 091's third operation **[INFERENCE]** | `atbash` value step (letters mirrored, other bytes 255−b) |

Not encoded, honestly: keyed shuffles needing an unknown key,
keyboard-layout steps (dead in 008/019 as decoding; no reason to
revive as pipeline stage), and any step requiring data outside
the first post (author: everything required is in the first post
**[CLAIM]**). Rot-13 is kept as a value step despite KarTonP's
"No" because that refutation is community, not author, and
dropping it would leave the guessed pair untested in composition;
identity and atbash cover its absence.

## Method (`run.py`, deterministic, stdlib only, no hashing)

Base streams (9): transcription full codepoint low-byte,
first-codepoint low-byte (256), skin-tone-stripped low-byte,
equivalence-normalized low-byte, per-emoji tone values (0–5,
256); signed-text raw bytes, word lengths, space gaps, word
initials. Anchors asserted: header 39; 9 `s` bytes odd/distinct;
sel9 all arm A, low bytes == H body, H on-curve; arms 128/128;
`mul_jac(1)` == generator; R x == r; phrase 6-8-3 / 17 distinct /
capitals M,Z at word ends / `kbZ` = 11,2,26; stream shapes;
synthetic permutation/involution/assembly checks.

| Family | Construction | Generated |
|---|---|---|
| `core_3step` | 9 streams × 7 orders (identity, reverse, inside-out, outside-in, even-odd shuffle, riffle shuffle, rotate-half) × 4 values (identity, rot13, atbash, xor-MZ-mask) × 5 assemblies (first-32, last-32, centre-32, fractional sample, equivalence-dedupe-tile); big-endian scalar | 1,260 |
| `param_triple` | 22 triples (6-8-3 perms, 6-7-3 legacy perms, 11-2-26 perms, 4 capital triples) as (offset, stride, shift) × 6 streams × order (identity/reverse) × value (identity/rot13); 32 bytes collect-then-step wrapping | 528 |
| `measure_index` | 5 measures (word lengths, cumulative word lengths, space positions mod 256, meta a1z26, `s` bytes) as positions into 4 transcription streams, repeat cycles stepped by 17 × order (identity/reverse) × value (identity/rot13) | 80 |

Total generated **1,868** (asserted); unique printed by CI. Each
unique candidate is checked in three roles via `oracle.mul_jac`:
`k` (`x(kG) mod n == r`), `d` (compressed point == target
pubkey, same point), `c` (`c*R == Q`). Counts and hits print per
role. Runtime budget <60 s (≤1,868 unique × 2 point
multiplications).

Why not already dead: seats 008/019 tested the phrase as
*content* (decodings, indices, fragments) as `k`/`d` only; seat
091 tested operation combinations as index sources, not as
pipeline stages over full streams, and only 210 candidates. The
composition (order × value × assembly), the parameter-triple and
measure-index readings, and the `c` role for all of them are new.
Honest overlap: individual ingredients (reverse, stride
collection, first/last-32) have appeared in earlier seats in
other compositions and roles; a negative here closes this grid,
not the ingredients in every possible composition.

## Verdict (CI-pending)

Expected printout: `generated=1868`, `unique<=1868`, hits 0 in
each role, exit 0. A negative closes exactly the grid above and
leaves two durable outputs: the 6-8-3 correction (retire every
6-7-3 / 16-letter claim downstream), and the ranked third-step
table with the strongest candidates (masking/normalization,
equivalence, inside-out) shown dead *in these compositions* —
which would push the third step toward either a parameter
reading with values not in the triple list, or a step acting on
the image geometry rather than on byte streams. The puzzle is
not solved by this seat unless CI prints a `HIT` line, and no
claim here says otherwise.

## Next step

1. Coordinator: append CI counts/hits per role; fix the 6-7-3
   miscount wherever ANALYSIS.md/HINTS.md repeat it.
2. If negative: the remaining unencoded third-step space is
   geometric (spiral angle/radius orderings of the 256 positions
   as the order step, seat 004 territory) and image-level
   masking (grey-value streams, not transcription streams).
3. Ask-the-author pack: replace "what is the third one" (answered
   by seat 091) with "which three steps" and whether the capitals
   M/Z carry the numbers 13/26.

Keyword-kwarg trap grep over `run.py` and this file: clean
(verified by grep before delivery). No f-strings in `run.py`.
