# Seat 009 — structured candidate grind

## Hypothesis

The hidden scalar — private key `d`, or ECDSA nonce `k` (from which
`d = (s·k − z)/r mod n`) — is a direct structured construction over
the 256-emoji spiral data: its UTF-8 bytes, codepoints, skin tones,
duplicate/distinct positions, the 9 `s`-byte-selected emojis, emoji
names, or the codepoint-sort permutation, read in an author-plausible
order. This fits the author's constraints (claims, HINTS.md): "no
hashing", "hints already inside-out", 🔀🔄 shuffle/rotate (reported,
deleted post), skin tones matter, smart approach ~4 ms. A 4 ms solve
is one construction + one check, so this seat tests a counted menu of
constructions, not a search space.

## Method / coverage

- Transcription fetched by this seat from
  https://bitcointalk.org/index.php?topic=5584952.20
  (SecretAdmirere, 2026-08-22, order "1 - in-out A,B"): **256/256 rows**
  embedded in `run.py` as `glyph|name`. **Community claim,
  unvalidated** — glyph identity, arm assignment and tones are taken
  as posted; the author called the recoloring ~97% close (claim).
  Arm A = odd positions, arm B = even positions in that listing.
- The source glyph notation (`u1F468_u2696.2`, `u1F645.2.W`,
  composites with `+`) is not canonical Unicode. Reconstruction
  assumption (labelled, may err in ZWJ/VS16 detail): tone digit
  t∈1..5 → modifier U+1F3FA+t after the first codepoint of each `+`
  part; later codepoints ZWJ-joined; `.M`/`.W` → ZWJ+U+2642/U+2640;
  `.L`/`.R` dropped. Hedged with base-codepoints-only and (full/
  reversed only) VS16 variants.
- Orders: full in-out, reversed (out-in / inside-out), arm A, arm B,
  A-block+B-block, B-block+A-block, pairwise B,A swap (the thread's
  order "2"). Families c–g use subsets stated below (budget).
- Every candidate is checked in **both roles with one mul**:
  `point = x·G` via `oracle.mul_jac`; d-hit iff
  `oracle.compress(point)` equals the target pubkey; k-hit iff
  `point.x == r`. The k-check needs no `z`, so it is independent of
  the still-open signed-text layout (ANALYSIS.md); `z` from
  `oracle.message_z(oracle.SIGNED_TEXT)` is computed only as the
  recovery route if a k-hit ever occurs. Candidates are taken mod n,
  globally deduplicated; a hit prints `HIT` + family only, never a
  value.
- Control: `mul_jac(1)` must compress to the known generator point
  `0279be66…f81798` and be rejected against the target
  (`control_ok` printed, asserted).
- Budget: **1150 generated candidates** by construction (table),
  unique ≤ generated after dedup, oracle muls ≤ 1151 including the
  control. Stated hard cap: **1500 muls** (asserted in code).

## Families (generated counts are exact by construction; CI prints unique/hits)

| Family | Construction | Generated | Justification |
|---|---|---:|---|
| a_utf8 | UTF-8 streams, 7 orders × {reconstructed, base-only} + VS16 for full/reversed = 16 streams; 32-byte windows at offsets {0, 32, centre, end} ∪ 9 s-bytes; both byte orders | 416 | Most direct "emoji bytes are the scalar" reading; s-byte offsets because s is proven data; centre ≈ arm boundary; reversed window = inside-out |
| b_cp_low | Codepoint low byte (= mod 256), first-codepoint and all-codepoints streams, 7 orders, same 13 offsets × 2 byte orders | 364 | 256 emojis = 256 byte values (community lead); low byte is the only per-emoji byte that needs no hashing |
| c_tones | Skin tones 0–5, 6 orders × 11: base-6, base-6 reversed, base-7 (tone+1), toned-only base-6, flattened-composite base-6, 3-bit packing MSB/LSB × {start, centre, end} windows | 66 | Author: skin tones needed / matter (claim); tones are the one per-emoji small alphabet, packable without hashing |
| d_dup | 4 orders × 5 streams (duplicate positions, first-occurrence indices, distinct counts, duplicate gaps, base-identity duplicate positions) × {start, centre, end} × 2 byte orders | 120 | Duplicates are where a hand-built spiral leaks structure; positions are bytes in a 256-list |
| e_s9 | 9 s-byte-selected emojis: 4 orders × index ∈ {s, s−1} mod len × s-order {fwd, rev} × 4 tilings to 32 B (UTF-8, reversed UTF-8, low bytes, names) | 64 | Proven: s has exactly 9 significant bytes; community lead says they select 9 emojis read inside-out (unconfirmed) |
| f_names | 4 orders × 3 streams (name initial, word initials, full names spaceless) × {start, centre, end} × 2 byte orders | 72 | Names were fetched with the transcription; initials are the classic no-hash text encoding. Weakest author-plausibility (names are not in the image) |
| g_perm | Codepoint-sort permutation and its inverse (rank), 4 orders × 2 × {start, centre, end} × 2 byte orders | 48 | 🔀 shuffle claim: the permutation that sorts the spiral is a byte stream needing no extra data |
| **Total** | | **1150** | muls ≤ 1151 ≤ cap 1500 |

## Verdict

**UNVERIFIED until CI runs this exact file** (no local execution, per
law). Expected CI output: `control_ok=True rows=256 armA=128
armB=128`, per-family generated counts as tabled, `total_generated=
1150`, `oracle_muls ≤ 1151`, and either `hits=0` (exit 0, all 1150
constructions excluded as both d and k, modulo transcription/
reconstruction correctness) or `HIT` (value never printed; owner
recovery via the family construction). A negative result excludes
only these constructions over this transcription — it does not touch
the s-selection point claim, geometry, or equivalence routes owned
by other seats.

## Untested (budget / scope), for Batch 02

- All-offset windows (only 13 structured offsets tested in a/b;
  3 in d/f/g); s-byte offsets in d/f/g.
- Reversed arms, arm-interleave starting at B beyond pairswap,
  rotate-by-s-byte orders (🔄 literal), centre-out (middle→ends)
  interleavings.
- Canonical-Unicode exact sequences (true ZWJ/VS16/gender placement
  per emoji-data) — reconstruction here is an approximation; also
  tone-after-last-codepoint placement.
- Codepoint high bytes, codepoint sums/differences, UTF-16/UTF-32
  streams, glyph-notation ASCII bytes (`u1F443.0…` as text).
- Negated scalars (n−x), x+1/x−1 neighbours, byte-nibble swaps.
- s-selected 9 as a point/coordinate construction (seat 003's lane),
  selected-emoji tones/genders as digits.
- Equivalence-class streams (tone/gender-stripped identities,
  seat 005's lane) and phyllotaxis-order streams (seat 004's lane)
  fed through these same window families.

## Batch 02 grind proposal, ranked by author-plausibility (4 ms constraint)

1. **Canonical emoji sequences + s-selection tilings/windows** —
   if the author built the scalar from emoji bytes in code, the
   bytes are the platform's canonical UTF-8; fixing reconstruction
   error is the highest-value retry of families a/e.
2. **Rotate/shuffle orders** — literal 🔀🔄: rotations by each
   s-byte and by 128, centre-out interleave, then family a/b
   windows at offset 0 only (cheap, ~100 candidates).
3. **Equivalence-normalised streams** (seat 005 output) through
   families a/b — "proof-of-equivalence" is in the signed text.
4. **All-offset windows for the single most plausible stream**
   (reconstructed UTF-8, full order): ~1000 offsets × 2 byte orders
   ≈ 2000 muls — only if Batch 01 hints the stream is right; this
   borders on brute-force theatre and needs coordinator approval.
5. Name/glyph-ASCII streams — lowest: names are not in the puzzle
   artifacts, so a 4 ms author construction would not use them.
