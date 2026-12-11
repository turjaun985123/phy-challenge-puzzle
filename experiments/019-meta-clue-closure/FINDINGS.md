# Seat 019 — meta-clue closure: `gvonys fhelucrM kbZ`

Status: written before CI run of `run.py` (no local execution, per law).
Seat 008 left this undecided (2,645 attempts, troll-leaning). This seat
closes it with a **pre-registered mechanical decision rule**: the CI
printout ends in exactly one of `VERDICT: ELEVATE` or
`VERDICT: CLOSE-AS-BAIT`. There is no third outcome.

## Hypothesis

H0 (bait): the string is deliberate LLM-bait / keyboard mash, as its own
framing ("to either wake up or confuse even more your LLMs", 2026-09-05)
suggests. H1 (real): it encodes an English instruction, a base-encoded
fragment (possibly with one missing character, like the signature `J`
incident), an acrostic of the OP text, or index data into the emoji
transcription in the same way the 9 significant `s` bytes do.

## Decision rule (registered before the run)

ELEVATE iff any trigger fires in CI:

- **T1** a decoding (Caesar/ROT/affine/Atbash/reverse/keyboard/layout/
  4×4-grid transposition/masking reading) with ≥2 dictionary tokens of
  length ≥3 covering ≥10 letters, or one dictionary token of length ≥7;
- **T2** a base64 completion (insert/delete/substitute one character,
  whole-string or per-word) whose decode is all-printable **and**
  contains a dictionary word of length ≥4 (printability alone is not
  evidence: ~5% of random 3-byte decodes are printable);
- **T3** an exact acrostic match (initials/last-letters of OP words,
  any Caesar shift, reversed, or every-k-th-word initials);
- **T4** an exact anagram cover of the 16 letters — or 16+1 letters
  (one missing, `J`-incident analogue, every a–z tried incl. `J`) or
  16−1 letters — by dictionary words;
- **T5** an oracle hit: candidate scalar = target `d`, or candidate
  scalar = nonce `k` via the z-free test `x(k·G) mod n == r`.

Otherwise: **CLOSE-AS-BAIT**. Hand analysis (below) predicts no trigger;
every cheap family seat 008 could hand-check was already dead, and the
structural statistics fit random/base-encoded text, not enciphered
English: 16 letters, **all distinct**, only 3 vowels (o, e, u), no
a/i/t/p/d, capitals exactly at the ends of words 2–3 (`…rM`, `…bZ`).

## Method (`run.py`, deterministic, pure stdlib, no candidate hashing)

1. **English-scored decodings** (~435): Caesar ×25, ROT13, Atbash, all
   312 affine ciphers, reversals/inside-out variants, masking readings
   (capitals-only `MZ`, lowercase-only, vowels-only, consonants-only,
   first+last letters), QWERTY horizontal ±1/±2 and vertical shifts,
   Dvorak/Colemak/AZERTY/QWERTZ both directions, and 4×4-grid
   transpositions (all 24 column perms, all 24 row perms, spiral-in,
   spiral-out/inside-out, boustrophedon, diagonals, transpose — the
   family seat 008 named as the only untested one worth a pass).
   Scoring: squared dictionary-token lengths + common-trigram bonus +
   vowel-ratio penalty, against an embedded ~800-word English + puzzle
   dictionary. Top 20 printed.
2. **Anagram exact cover**: recursive multiset cover branching on the
   rarest remaining letter, node-capped (200k exact / 60k per variant),
   for the 16 letters, 16+1 for each added a–z, and 16−1 for each
   deleted letter; per-word anagram lookup. Node counts printed and
   counted separately from attempt families.
3. **Base64-fragment interpretations** (~4,450 decode attempts):
   whole-string (16 chars → exactly 12 bytes, no padding) in
   standard/urlsafe, reversed, case-swapped, lower/upper, ROT13-first,
   word-order and per-word reversals; each word padded (6→`==`-style,
   7→`=`, 3→`=`); **missing-char completion**: insert 1 of 64 alphabet
   chars at every position of each word separately (1,216) and into the
   whole string decoding first-16/last-16 (2,176), with the `J`
   completions tracked separately as the cat-incident analogue;
   delete-1 (16) and substitute-1 (1,008) whole-string. Note a single
   missing character cannot make the *whole* string canonical base64
   (16+1=17 is not a multiple of 4, and 16 already decodes cleanly),
   so the missing-char hypothesis only survives per-word (word 2:
   7+1=8, word 3: 3+1=4) or as a fragment of a longer code — both are
   covered. Base58 is **impossible** for the whole string (alphabet
   excludes `l`, which the meta-clue contains); base32/base85 tried on
   whole/words/reverse. Printable decodes scored; best insert/substitute
   results printed with hex.
4. **Initials/acrostic vs OP text** (~230 + trigram scan): OP word
   initials and last-letters streams searched for the 16 letters under
   all 26 Caesar shifts, reversed streams, every-k-th-word initials
   (k=2..16, all offsets), per-word (6/7/3) contiguous initial groups,
   greedy subsequence, and 6-7-3 length-pattern trigrams. Meta-clue
   initials are `gfk`, last letters `sMZ` — no OP phrase matches by eye.
5. **Byte values as s-like indices into the transcription** (351 stream
   constructions): 13 index sources (ASCII, ASCII with spaces, a1z26,
   a0z25, base64 sextet values, ASCII−64, base64-decoded bytes,
   meta⊕s, meta+s, cracking-face UTF-8, `masking`/`reveal` bytes, and
   the 9 `s` bytes as control) × base mode (1-based / 0-based /
   from-end, mod 256) × order (original / sorted-ascending draw order /
   reversed) × encoding (codepoint low byte full sequence — the proven
   seat-003 mechanism — base-only low byte, full UTF-8). The control
   must reproduce the claimed point body `1dffd7…0d080f` via
   1-based/sorted/low-full, validating the transcription read.
   Emoji-name initials of each selection are English-scored.
6. **Oracle checks**: every unique stream, fragment decode, keyword and
   top-30 decoding expanded to scalars (first-32 BE, last-32 BE,
   XOR-fold-32 BE, first-32 LE; zero-padded, never hashed), deduplicated,
   capped at 2,200 `mul_jac` calls. Each scalar is tested **both** as
   `d` (compressed point vs target pubkey) and as `k`
   (`x(k·G) mod n == r`, decisive without knowing exact signed bytes).
   Hits print `HIT` + count only.
7. **Cracking face** (below): transcription scan, date arithmetic,
   keyword/UTF-8 candidates, masking operations on the meta-clue.

## Cracking face: semantics and timing

- U+1FAEB CRACKING FACE, Emoji 18.0, approved **September 2026**
  (seat 008, web-sourced); CLDR keywords *breaking, crumbling, masking,
  resilience, reveal, tension, transformation*. UTF-8 `f0 9f ab ab`.
- Timing is decisive against it being puzzle *data*: the image was
  published 2026-06-05, ~3 months before approval; the meta-clue is
  2026-09-05; the author's cracking-face post is 2026-10-07, i.e.
  124 days after the puzzle and 32 days after the meta-clue — topical
  commentary on a brand-new emoji in an emoji puzzle, or an instruction
  coined after the fact. `run.py` prints the exact day counts.
- The transcription contains **no U+1FAEB** (grep-verified by this seat;
  CI scan re-checks), but does contain its face-under-pressure family:
  U+1FAE1 saluting (pos 81), U+1FAE8 shaking (pos 178), U+1FAEA
  distorted (pos 232). So the spiral cannot literally hide a cracking
  face; at most the author points at the family already present.
- As *instruction*, the keyword pair **masking → reveal** maps cleanly
  onto the known construction: the grey redraw is a mask over skin
  tones/gender modifiers, and the author's "much easier and precise
  normalization" (2026-08-22) is the reveal. That reading directs work
  at image normalization (seats 002/005 territory), not at decoding
  `gvonys fhelucrM kbZ`. `run.py` still tests the literal bytes:
  keywords and UTF-8 as oracle candidates and as transcription indices,
  and XOR/add/subtract "masking" of the meta-clue by `f0 9f ab ab`.

## Counts (by construction; exact totals printed by CI)

- Decodings scored ≈435; anagram cover nodes capped and printed;
  base-fragment decodes ≈4,450; acrostic checks ≈230 + OP trigram scan;
  index streams 351 constructions (unique count printed); scalar
  expansions 4 per unique stream/candidate; oracle `mul_jac` ≤2,200.
- Total counted attempts ≈8,000–10,000 depending on anagram nodes and
  stream deduplication. Expected: `hits=0`, `r_matches=0`,
  `triggers=none`, `VERDICT: CLOSE-AS-BAIT`. Runtime budget <45 s
  (oracle muls dominate).

## Verdict

**Close `gvonys fhelucrM kbZ` as bait** — mechanically, via the rule
above: if CI prints any trigger, this verdict flips to ELEVATE and the
trigger line names the concrete decoding to pursue; if it prints none,
the string is closed with evidence across every bounded family that
could make it data (classical cipher, anagram, base-fragment with
missing-char completion, acrostic, s-style indices, oracle k/d), on top
of seat 008's 2,645 attempts. The author's own framing, the
all-distinct/3-vowel statistics, the base58 impossibility, the
17-not-multiple-of-4 missing-char inconsistency, and the cracking-face
timing (post-puzzle emoji, absent from the transcription) all point the
same way: the late posts are meta-instruction and misdirection —
"hints are literal" ("This is a hint."), "masking → reveal"
(cracking face), "shuffle + repeat" — while the actual data remains in
the first post, as the author keeps saying.

## Next step

1. Coordinator: append CI counts + verdict line here. On
   `CLOSE-AS-BAIT`, retire the meta-clue from ANALYSIS.md leads; do not
   re-run Caesar/Vigenère/base64 variants in later batches.
2. Spend the freed effort where masking→reveal points: exact
   normalization/equivalence of the 256 emojis and `k` extraction from
   the revealed stream, plus pinning the exact signed-text bytes.
3. Only reopen if a *new* author post references the string's content
   (not its existence), or a candidate `k` from the image turns out to
   need a 16-letter key — then T2/T5 families here are the test harness.
