# Seat 008 — meta-clues

Status: written before CI run of `run.py` (no local execution, per law).
Analytic claims below are hand-verified; scored decoding rankings and exact
attempt counts come from the CI printout of `run.py` and should be appended
by the coordinator. Claims are labelled **[author]**, **[second-hand]**,
**[community]**, **[web]**, or **[inference]**.

## Hypothesis

The late author posts are either (a) literal, self-describing pointers at
mechanisms already in the first post (inside-out reading, normalization /
masking, shuffle+repeat), or (b) deliberate LLM-bait. The meta-clue string
itself is most likely *not* a classical cipher of an English phrase: its
surface statistics (below) fit random/base-encoded text or keyboard mash
better than enciphered English.

## Method (`run.py`, deterministic, stdlib only)

1. **Meta-clue decoding sweep**, each result scored against an embedded
   English + puzzle-vocabulary dictionary (~330 words; score = sum of
   squared lengths of dictionary-token hits, vowel-ratio penalty), top 15
   printed: Caesar ×25, Atbash, all 312 affine ciphers, reversals /
   inside-out variants (whole, per-word, word-order, halves-swap,
   even/odd split) ×7, Vigenère ×34 bounded puzzle-phrase keys ×2
   directions, QWERTY row shifts ±1/±2 (wrap), QWERTY↔Dvorak and
   QWERTY↔Colemak conversions, a1z26 values as indices into signed-text
   words/chars, ASCII mod-26 maps, per-character Caesar shifts from the
   9 significant `s` bytes (cycled, ±), byte XOR/add/subtract with `s`
   bytes and XOR with `hint`/`phy`/`cat`/`insideout`.
2. **Anagram / pattern analysis**: exact letter-multiset match of each word
   and of the whole string against puzzle vocabulary and every signed-text
   trigram; closest phrases by multiset distance; length pattern 6-7-3
   matched against signed-text trigrams and puzzle phrases.
3. **Fragment decodes**: base64 / base58 / base32 of the space-stripped
   string and of each word (12 attempts), hex + printability printed.
4. **"This is a hint."**, **emoji clues**, **🔀🔄 semantics on `s` bytes**,
   **ASCII 8 / cat / J** variants: byte-string candidates (see below).
5. **Oracle checks**: up to 240 candidate byte strings (raw meta-clue
   variants, top-30 and dictionary-hit decodings, fragment-decode outputs,
   hint/emoji/keyword bytes, `s` constructions, cat/J variants) expanded
   to scalars *without hashing* (author: "no hashing" **[author]**):
   big/little-endian raw integer, repeat-to-32, pad-right-to-32, reversed
   bytes; plus, for the first 120 strings, interpretation as nonce `k`
   with `d = (s·k − z)/r mod n` for the first 3 documented signed-text
   `z` variants. Deduplicated, asserted < 2000 `mul_jac` calls, checked
   against the target pubkey. Prints counts and `hits=0`/`HIT` only.

## Findings by clue

### 1. `gvonys fhelucrM kbZ` (2026-09-05) — OPEN, troll-leaning

**[author]** Framed by the author himself as "to either wake up or confuse
even more your LLMs". Next day **[author]**: "There's no 'useless'
information added into the puzzle" and LLMs "can't deduce what is in plain
sight" — which either rehabilitates the meta-clue or is part of the bait.

Hand-verified surface facts **[inference]**:

- Word lengths **6-7-3**, 16 letters, **all 16 letters distinct**
  (b c e f g h k l m n o r s u v y z). Only 3 vowels (o, e, u) + y.
  Enciphered English of 16 letters with zero repeated letters and a 19%
  vowel rate is unusual; random letters from a 26-letter alphabet are
  all-distinct with probability ≈1%, from a 64-symbol alphabet ≈15%.
- Capitals are exactly the **last letters of words 2 and 3** (`…rM`, `…bZ`).
  Reversing the whole string (`Zbk Mrculehf synovg`) puts both capitals in
  word-initial position — the only "inside-out" reading that makes the
  case pattern look natural, but the result is still gibberish.
- **Caesar is dead** (hand-checked): the 25 shifts of `kbZ` contain no
  English word except `rig` (+7) and `jay` (+24), and those give
  `ncvufz molsjjyT rig` / `etmlwq dfcjsapK jay`. Atbash gives `… pyA`.
- **QWERTY row shifts are dead** (hand-checked): left =
  `fcibta dgwkyxen jvM`, right = `hbpmud gjr;ivtZ lnX`.
- Length pattern 6-7-3 does not match the obvious puzzle phrases
  (`minimal structure` 7-9, `modular values` 7-6, `phylo-based` 5-5,
  `outside the box` 7-3-3, `private key recovery` 7-3-8); `run.py` checks
  every signed-text trigram exhaustively.
- Anagram plausibility is low: 3 vowels in 16 letters, no `a/i/t/p/d`;
  e.g. `synchron…`, `golden…`, `fulcrum` (needs two `u`) are all
  impossible. Exact vocabulary check is in `run.py`.
- Base-encoding plausibility is the best structural fit: 16 alphanumeric
  chars decode as base64 to exactly 12 bytes with no padding, and the two
  capitals are unremarkable in base64/base58. Against it: the 6-7-3
  spacing is not a base64 grouping (4s) and no fragment source is named.
- a1z26 values: `7 22 15 14 25 19 / 6 8 5 12 21 3 18 13 / 11 2 26` — all
  ≤26, so usable as small indices; `run.py` tries them into the signed
  text. Note `M`=13 sits at letter-position 13 and `Z`=26 ends the string
  **[inference, probably coincidence]**.

**Troll assessment [inference]**: 50–65% that this string is deliberate
LLM-bait / keyboard mash with no decoding (the author's own framing, the
statistics above, and the fact that every cheap classical family that can
be hand-checked is dead), 20–30% a base-encoded fragment, 10–20% a
keyed/structured encoding whose key is elsewhere in the puzzle (Vigenère
with puzzle keys and `s`-byte shifts are covered in `run.py`; a key we
have not guessed is not excluded). Verdict: **open, do not sink Batch 02
time here unless CI's top-scored decodings show a real phrase.**

### 2. "This is a hint." (2026-09-23) — PLAUSIBLE self-describing pointer

**[author]** The entire post. 15 characters, word lengths 4-2-1-4 plus a
final period. Parallels: the PGP plaintext is `.\n` (period + LF)
**[community decryption, author-confirmed as a hint]**, and the signed
text has an "extra LF" the author says cannot simply be removed
**[author, 2026-08-28]**. Reading **[inference]**: hints in this puzzle are
*literal and self-describing* — a period is a period, "inside-out" means
reverse, "shuffle/repeat" means shuffle/repeat; the post instructs solvers
to stop looking for a deeper layer under each hint. It may also flag
sentence-final period+LF as a byte-level ingredient (tested as candidate
bytes in `run.py`: the string ± period/LF/case, `.\n`, `.`, `\n`).
Verdict: **plausible as meta-instruction; no standalone data content
identified.**

### 3. Cracking face emoji (2026-10-07) — IDENTIFIED literally; role OPEN

**[author]** "So what does everyone think about the cracking face emoji?"
This is not (only) a metaphor: **CRACKING FACE is a real emoji,
U+1FAEB 🫫, approved in Emoji 18.0 in September 2026** — weeks before the
author's post **[web]**:

- Unicode Emoji 18.0 chart lists U+1FAEB "cracking face", keywords
  *breaking, crumbling, masking, resilience, reveal, tension,
  transformation*: https://www.unicode.org/emoji/charts-18.0/emoji-released.html
- It replaced FACE WITH SQUINTING EYES at the same codepoint in Jan 2026
  (ESR report L2/26-008):
  https://www.unicode.org/L2/L2026/26008-esr-report-utc186.pdf?ref=blog.emojipedia.org
- Emojipedia: "Approved in September 2026 as part of Emoji 18.0. Expected
  to arrive on most devices and platforms throughout 2027":
  http://emojipedia.org/cracking-face
- Background: https://blog.emojipedia.org/the-2026-2027-emoji-list-could-change-this-week/

UTF-8 bytes are `f0 9f ab ab` (note the repeated `ab`); it sits directly
after DISTORTED FACE U+1FAEA (Emoji 17.0) in the "face under pressure"
family with MELTING FACE U+1FAE0 and SHAKING FACE U+1FAE8 — all four are
candidate-tested in `run.py` along with the CLDR keywords.

Timing matters **[inference]**: the puzzle image was published 2026-06-05,
*before* Emoji 18.0 approval (proposal/draft designs existed from
2025/Jan 2026, but no platform glyph). So either (a) the author is
pointing at a face already in the spiral whose *meaning* is
masking/reveal/transformation — which aligns suspiciously well with the
grey-redraw + skin-tone normalization story ("masking", "reveal"), or
(b) "cracking" is the password/puzzle-cracking pun, or (c) it is
topical small talk about a brand-new emoji in an emoji puzzle. The
keyword set (*masking / reveal / transformation*) makes (a) the most
interesting reading: the grey image is a mask; normalization reveals.
Verdict: **identification high-confidence; puzzle role open.**

### 4. 🔀🔄 shuffle + repeat/rotate (2026-08-17) — SECOND-HAND, semantics plausible

**[second-hand]** Deleted author post, reported by SecretAdmirere, in reply
to "the unusually small (s) value (9 bytes) may also be a clue": just
🔀 U+1F500 (shuffle tracks) + 🔄 U+1F504 (repeat/rotate). UTF-8:
`f0 9f 94 80` and `f0 9f 94 84`. Because the post is deleted and reported,
treat the exact glyphs as a lead, not fact. `run.py` tests the literal
codepoint bytes and applies the semantics to the 9 `s` bytes (all 9
rotations, repeat-to-32, reverse, even/odd riffles, sorted) as candidate
scalars; permutation theory proper belongs to seats 003/004.
Verdict: **plausible instruction (shuffle + repeat the small-`s` data),
unverified source.**

### 5. 🤔📦 think outside the box (2026-11-18); inside-out; ASCII 8 / cat / J

**[author]** "one needs to 🤔 out of the 📦" (U+1F914 `f0 9f a4 94`,
U+1F4E6 `f0 9f 93 a6`) with "everything is very logical and
self-contained". Read with "the hints are already inside-out"
**[author, 2026-07-23]** and everyone "stuck at the ASCII 8 cat incident"
(the missing `J`, BACKSPACE = ASCII 8, blamed on the cat **[author]**):
the consistent meta-message **[inference]** is that the transformation is
a *reading-order / representation* change (reverse, shuffle, normalize),
not more data. All literal bytes are candidate-tested in `run.py`.

## Counts (by construction; exact totals printed by CI)

- Decoding attempts scored: Caesar 25 + Atbash 1 + affine 312 + reversals 7
  + Vigenère 68 + keyboard 4 + layouts 4 + a1z26-index 4 + ASCII-mod 2 +
  `s`-shift 2 ≈ **429**, plus anagram/length checks over the full
  vocabulary and signed-text trigrams, 12 fragment decodes, 7 `s`-byte
  mixes, 4 key-XORs.
- Candidate byte strings ≤ 240; scalar expansions ≤ 5 each plus ≤ 360
  `k`-derivations; deduplicated oracle `mul_jac` calls asserted **< 2000**.
- Hits: **0 expected**; CI printout is the verdict. A hit would print
  `HIT` + count only, per law.

## Verdict summary

| Clue | Verdict |
|---|---|
| `gvonys fhelucrM kbZ` | Open; 50–65% troll/bait, base-fragment next best |
| "This is a hint." | Plausible: hints are literal/self-describing |
| Cracking face | Identified: U+1FAEB, Emoji 18.0 (Sep 2026); role open, masking/reveal reading most interesting |
| 🔀🔄 | Second-hand; shuffle+repeat semantics plausible |
| 🤔📦 / inside-out / cat-J | Representation-change meta-message, no new data |

## Next step

1. Coordinator: append CI top-15 decodings + exact counts here; if no
   decoding scores a real phrase, close the meta-clue as probable bait.
2. Cross-seat: ask seat 002 whether any spiral face is a
   melting/shaking/distorted/cracking-family glyph or a mask-like face,
   and seat 005 whether "masking → reveal" matches the normalization.
3. If Batch 02 revisits the meta-clue, the only untested families worth
   one bounded pass are keyed columnar transposition and treating the 16
   letters as a 4×4 grid read inside-out — not more Caesar/Vigenère.
