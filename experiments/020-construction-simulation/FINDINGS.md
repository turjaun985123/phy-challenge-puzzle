# Seat 020 — Construction simulation (author's 3 days, replayed)

Status: **designed, CI-pending.** No local execution (law). Counts below
are exact by construction or labelled estimates; CI prints the measured
values. Synthetic keys in CI output are labelled synthetic; a real hit
prints `HIT` + label + count only.

## Hypothesis

Batch 01 (seats 001+010) forced the construction order: author fixes
`k` (image-encoded) + tiny `s` + text, solves `d = r⁻¹(sk − z) mod n`,
funds `Q = d·G`. This seat replays that build end-to-end — emoji data →
`k` by an assembly rule → chosen `s` → fixed text → `d` → signature
(header/r/s) → pubkey → bech32 P2WPKH address (encoder KAT-checked in
code against the published HASH160→address pair) — under 17 assembly
rules × 32 trials, using seeded shuffles of the real 256-glyph multiset
(from seat 002's `transcription.csv`, codepoints column) so byte
statistics are realistic while order is destroyed. Then: which choices
are forced, which are free, what fingerprint each leaves, and which
rules survive **all** published constraints simultaneously.

Rules simulated: `sel9` family (9 s-indexed emojis' codepoint low bytes
= 32-byte body: sorted draw order / s-order / per-emoji reversed /
chunk-reversed), first/last-32 of the full low-byte stream, arm-A /
arm-B first-32, stride-8 base bytes, XOR-fold and sum-fold of 256 base
bytes, 1-bit-per-emoji (skin presence, base LSB), UTF-8 first-32,
base-only first-32 (modifiers stripped), plus two controls
(SHA-256-of-stream, uniform random `k`).

## Forced vs free (the author's parameter budget)

| Parameter | Status | Why |
|---|---|---|
| Construction order k,s,text → solve d | **Forced** | Only feasible order (001/010): solving for k is circular, for z is a 2²⁵⁶ preimage, grinding tiny s is 2¹⁸⁴ |
| `s` tiny, 9 significant bytes | **Chosen** (payload) | P(random s this small) ≈ 2⁻¹⁸⁴ |
| `r`, header parity, `d`, `Q`, address | **Forced outputs** | Deterministic given (k, s, z); author cannot also choose them |
| Header = 39 (recid 0, R.y even) | **Free / luck, 1 bit** | Every rule gives header 39 in ~50% of trials (CI-measured per rule); author could force it by tweaking any one free input (one emoji, one s byte, one text character) and re-solving — each tweak re-rolls parity |
| `r` full-width, lead byte 0x47 | **No information** | All rules, incl. structured-k rules, give r_bits ≈ 255, P(r < 2²⁵⁵) ≈ ½: EC multiplication uniformizes r/Q/d regardless of how structured k's bytes are. r's *shape* cannot fingerprint the rule; only exact r-match can |
| Text / z | **Chosen before d** | Any text works; parody swaps are instruction-flavoured free choices. Exact bytes still unrecovered (ANALYSIS.md), but k-checks are z-free |
| Emoji identities outside the k-encoding subset | **Free filler** (rule-dependent) | See sensitivity: sel9/first-32 rules ignore ~96% of glyphs; fold/bit rules use all 256 |
| s byte *order* | **Free, and suspicious** | Observed s is not sorted (inversions printed by CI; sorted would be 0). If author picked 9 positions as a set, ascending order is natural. Unsorted ⇒ order is data (s-order assembly / permutation), or s bytes were generated first and positions are derived |
| Funding amount/date, image rendering | **Free** | Post-construction; rendering must only preserve glyph+tone identity |

## Fingerprints, measured

1. **All 9 s-bytes are odd** ⇒ all 9 selected emojis sit on **arm A**
   (positions 11, 41, 43, 91, 137, 161, 171, 217). P(all odd | uniform
   bytes) = 2⁻⁹ ≈ 0.002. Combined with distinct+nonzero (P ≈ 0.84
   alone), s was *sampled from odd bytes / arm-A positions*, or arm A
   is the data arm and arm B is filler/decoy/second channel. This is
   the strongest statistical fingerprint in the artifacts and it
   points at the sel9/arm-A family. Corollary: byte-indexing reaches
   positions 1–255 only — position 256 can never be s-selected, byte 0
   is unused; a designed index scheme would more likely be 0-based
   0–255, so 1-based-with-dead-256 smells like "positions in a list"
   thinking by the author.
2. **Point H on-curve is cheap to arrange, expensive to dismiss.**
   CI measures P(9 random distinct indices total exactly 32
   codepoints), P(on-curve | 32), P(prefix 03 | on-curve), for both
   any-position and arm-A-only sampling. Estimates: p_len32 ≈ 0.09,
   on-curve ≈ ½ (any x is on secp256k1 w.p. ≈ ½), prefix-03 ≈ ½ of
   those (parity is *reported*, not chosen — 03 is not an extra
   constraint unless fixed in advance). So P(len32 ∧ on-curve) ≈ 0.045:
   author needs ~22 rejection tries to arrange H as a checkpoint —
   trivial in a build script, invisible in artifacts. But as pure
   coincidence it is also only ~1-in-22, and the community searched
   many readings (seat 003: 449,280 variants), so H alone does not
   prove design. What *does* load weight: H's derivation uses exactly
   the s-indices, arm A, ascending order, low bytes, modifiers
   load-bearing — too many simultaneous fits for the *reading* to be
   accidental, even if on-curve-ness were luck.
3. **k's internal structure is invisible externally.** Low-byte rules
   produce k with few distinct bytes and many modifier bytes
   (0x0D/0x0F/0xFB–FF/0x40/0x42; CI prints per-rule means vs the
   uniform control's ~30 distinct bytes). None of it shows in r, Q, or
   the address. Therefore no amount of staring at r/Q can rank rules;
   only exact assembly + r-match, or author-statement consistency, can.
4. **Sensitivity = the "no useless information" / robustness axis.**
   CI measures P(k changes) under one random glyph replacement, one
   tone strip, a full shuffle, an arm swap, and the implied
   P(k survives 8 wrong glyphs) ≈ (1−p)⁸ (the author's "97%
   recoloring" ≈ 8 glyphs wrong):
   - sel9 / first-32 / arm-first-32: p ≈ 0.03–0.04, survive-8 ≈ 0.7.
     Most of the image is filler — tension with "no useless
     information", comfort for "easier than anticipated".
   - XOR/sum fold, bit-per-emoji: p ≈ 1, survive-8 ≈ 0. Every emoji
     matters — fits "no useless", but one transcription error kills
     the solve with no error signal until the final r-match fails.
     Folds are additionally **shuffle-invariant** (p_change_shuffle
     = 0): if the reported 🔀🔄 (shuffle/rotate) hint is real, fold
     rules throw away exactly the information it points at.
   - stride-8: p ≈ 0.125, intermediate; uses 32 glyphs, ignores 224.
   - base-only-first-32: p_change_tone_strip = 0 exactly — skin tones
     provably irrelevant, contradicting the author's tone claims
     *unless* tones matter only through the sel9/H checkpoint.
5. **4 ms** covers assembly + algebra, nothing else. CI times: the
   d-solve (one inverse + multiplies) and assembly+double-SHA256(z)
   are both ≪ 1 ms; one pure-Python Jacobian mul is ~ms-scale (a
   native library: tens of µs). So "4 ms" = *final computation with
   extracted data in hand*, for every rule except point-H-as-dlog
   (infeasible — the rejected Kangaroo reading). It cannot include
   PNG decode/transcription under any rule.
6. **"No hashing"** cannot be literal: z is a double-SHA256 and the
   address is HASH160 — both unavoidable, both in the simulation.
   Read as "no hash *as the puzzle*": it excludes k = SHA256(stream)
   (control rule — externally indistinguishable, excluded only by the
   author's word) and any z-preimage construction. XOR/sum folds,
   bit packing, low-byte assembly all comply.
7. **k-first-then-encode is implausible.** If author had chosen a
   uniform k first and then hunted emojis whose low bytes spell it,
   each byte must lie in the glyph pool's low-byte alphabet (CI prints
   base-low-byte coverage of 256; the full stream's distinct count and
   ~entropy per byte are printed too — well under 8 bits/byte).
   Emoji-first, k-derived is the only comfortable direction, which
   also means k is *not* uniform: it inherits emoji byte statistics.

## Consistency verdict per rule family

| Family | s explained? | H explained? | Tones matter? | All emojis matter? | Robust to 8 errors? | No-hashing / 4 ms | Verdict |
|---|---|---|---|---|---|---|---|
| sel9 transforms | **Yes** (pointer) | **Yes** (checkpoint, ~22 tries) | Yes (selected) | No (9/256) | Yes (~0.7) | Yes | **Most consistent.** But exact body-as-k is already refuted (001/009 hits=0) *if* the 9 selected glyphs are transcribed exactly — so either a transform (s-order / per-emoji-rev / chunk-rev / sorted-bytes / xor-s / rotate), or ≥1 selected glyph is among the ~3% recoloring errors |
| arm-A stream/fold/stride | Partly (all-odd s) | Coincidence (~1/22) | Yes | Arm A only | Mixed | Yes | **Consistent, second.** All-odd s is explained if arm A is the data arm; s/H then a checkpoint into it |
| full-stream first/last-32, UTF-8-32 | No | Coincidence | Yes | No (~10 glyphs) | Yes | Yes | Weak: s and H both unexplained, 246 filler glyphs |
| XOR/sum fold, bit-per-emoji | No | Coincidence | Bit-skin yes; folds yes | **Yes** | **No (~0)** | Yes (fold shuffle-invariant vs 🔀) | Weak–mixed: fits "no useless", fights robustness + shuffle hint + s/H |
| base-only | No | No | **No** | No | Yes | Yes | **Inconsistent** with tone claims as a complete story |
| SHA256(stream) | No | No | Yes | Yes | No | **Violates no-hashing** | Excluded by author's word only |
| random k / H-dlog | No | — | No | No | — | 4 ms impossible (dlog) | **Dead** (Kangaroo, author-rejected) |

## Real-transcription tests (this seat, counted)

46 generated exact-form candidates from the surviving families, not in
001 (constants/claim-x algebra), 005 (class/tone/gender streams, full
folds, bit streams), or 009 (UTF-8/low windows, s9 tilings): sel9
s-order, per-emoji-reversed (sorted+s-order), chunk-reversed
(sorted+s-order), body bytes sorted asc/desc, body XOR tiled-s, body
byte-rotations (by sum(s)%32, s₀%32, 9), sel9 sum/product of emoji
integers; arm-A/arm-B XOR+sum folds; arm stride-4 (4 offsets × 2 arms)
and full stride-8 (8 offsets) base bytes; arm low-stream byte
interleave; even/odd-codepoint low streams; alternating-XOR and
poly-31 folds (base + full stream); base-MSB / codepoint-parity /
arm-A-LSB bit packings; codepoint sums; tiled s bytes. Each unique
candidate: one mul, checked as k (x mod n == r, z-free) and as d
(compress == target). Checked against Batch-02 seats 013 (sliding
32-byte windows over image streams) and 014 (shuffle/rotate readings
of the complementary 247) as they landed in-tree: this set is
exact-forms-only — sel9 transforms, arm folds/strides, whole-stream
folds — no sliding windows and no complementary-247 readings, so no
duplication theatre. Expected `hits=0` (CI decides).

Counts: synthetic constructions 17 rules × 32 = 544 (each: k·G, d·G,
signature-equation assert; recovery assert once per rule); H/sampling
statistics 40,000 selections; sensitivity 16 rules × 200 × 4
perturbations; real candidates 46 generated, unique tried printed;
`attempts` = 544 + unique real. Runtime: ~1,250 Jacobian muls +
40k selections, well under 45 s. Exit 0.

## Batch 03 ranking

1. **Sel9 transform completion + selected-glyph error neighbourhood.**
   The surviving family. Systematically enumerate *author-plausible*
   transforms of the 32-byte body (chunk permutations induced by s
   order/ranks, per-emoji reversals, rotations, xor/add of s-derived
   pads) and, in parallel, single-glyph substitutions at the 9
   selected positions from equivalence-class neighbours (tone ±1,
   gender flip, VS16/ZWJ variants) — the 97%-recoloring error model
   applied where it matters. r-match each; counted.
2. **Arm-A-only assemblies.** All-odd s says arm A is special: arm-A
   low/base streams in both directions, arm-A folds/strides/bit
   packings not yet covered, and arm-B as checksum/second channel
   (e.g. k = armA_bytes XOR armB_bytes).
3. **Pin exact signed bytes / z** (carried from Batch 01): a k-hit is
   only half the prize without z; also verifies the community claim.
4. **Transcription ground-truth for the 9 selected + arm A** via the
   author's "precise normalization" (grey-value lookup per glyph+tone):
   shrink the error neighbourhood seat 1 must search.
5. **s-order permutation decoding**: ranks/inversions of s as an
   instruction (permutation of 9 chunks = 18.5 bits), 🔀🔄 as
   shuffle/rotate applied to chunks; meta-clue/PGP `.\n` role
   assignment under "no useless information".
6. **Redundancy/checksum hunt in filler**: if sel9 is the path, do the
   other 247 glyphs encode a checksum of k/H (equivalence classes,
   tone histogram) that would let a solver detect transcription
   errors? A found checksum would confirm the family without a hit.

Explicitly not proposed: Kangaroo/interval DLP, hash grinding,
window-grind over streams (009 covered), fold/bit re-runs (005 covered).
