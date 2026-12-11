# Seat 017 — canonical RGI byte-stream grind

## Hypothesis

The hidden scalar — ECDSA nonce `k` (then `d = (s·k − z)/r mod n`),
or private key `d` directly — is a 32-byte window/rotation, or the
whole-stream integer, of the 256-emoji spiral written as true
Unicode bytes. Seat 009 reconstructed sequences approximately from
glyph notation (`u1F468_u2696.2` etc.) and itself ranked fixing that
reconstruction error as Batch 02's highest-value retry. This seat
does the exact version: sequences come from the `codepoints_hex`
column of `../002-emoji-transcription/transcription.csv`, are
validated against RGI structural grammar, and are encoded in full
UTF-8/16/32 and codepoint-integer forms. Codepoint low byte is seat
013's lane and is deliberately not repeated. Author constraints
honoured: no hashing, skin tones/modifiers load-bearing (seat 003
proved they are), ~4 ms smart approach ⇒ counted constructions,
not a search space.

## Method

- **Input:** 256 rows asserted (indices 1–256, arms 128/128);
  arm-vs-parity mismatches counted and printed.
- **RGI structural validation** per row (UTS #51 shapes): each
  ZWJ-separated component must be `BASE [MODIFIER] [VS16]`;
  gender signs U+2640/U+2642 and facing-right U+27A1 require VS16
  and forbid a modifier; hair components U+1F9B0–U+1F9B3 stand
  alone; text-presentation bases (U+261D, U+2620, U+2639, U+2695,
  U+2696, U+26A0, U+26F9, U+2708, U+270C, U+270D, U+2764, U+27A1,
  U+1F3CB, U+1F3CC, U+1F575, U+1F3F3) carry VS16 exactly when
  unmodified (modifier sequences drop it); VS16 anywhere else,
  empty/edge ZWJ components, and non-scalar codepoints are flagged.
  Modifier count is cross-checked against the CSV `skin_tone`
  column. Rows with confidence below high or an "unverified" note
  are listed separately as suspect — that is a transcription
  caveat, not a grammar verdict. Honest limit: stdlib carries no
  emoji-sequences.txt, so this certifies sequence *shape*, not
  membership of each specific base+modifier pairing in the RGI set.
- **Expected flags (CI prints the authoritative list):** row 129
  (`1F3CB 200D 2642 FE0F`, man lifting weights) and row 141
  (`270D`, writing hand) are missing the VS16 their RGI forms
  carry. Suspect rows by confidence/notes: 9, 30, 52, 129, 196,
  232, 244 (pair-sequence reconstructions, inferred names, and the
  possible-Emoji-17 codepoints U+1FA70/U+1FAEA).
- **Two stream variants:** as-transcribed, and VS16-repaired
  (insert VS16 after an unmodified VS16-required base, drop VS16
  after a modifier, nothing else). A repaired stream identical to
  its as-transcribed twin is skipped and counted.
- **Orders (11):** in-out A,B; reversed (out-in); arm A; arm B;
  A-then-B; B-then-A; pairwise B,A swap; reversed arms A-then-B;
  and the 9 s-byte-selected rows (seat 003's proven 1-based
  positions) in draw-ascending, s-byte, and draw-descending order.
- **Encodings (7):** UTF-8, UTF-16LE, UTF-16BE, UTF-32LE, UTF-32BE,
  codepoint as 3-byte big-endian, codepoint as 3-byte little-endian
  (every codepoint here fits 3 bytes, so these are full integer
  streams, distinct from UTF-32's zero-padded form).
- **Candidates per stream (≤28):** 32-byte wrap-around windows at
  offsets {0, 32, centre, end} ∪ {the 9 s-byte values}, each read
  big- and little-endian — a wrap window at offset o is exactly
  the head of the stream rotated by o, so rotations are covered;
  a byte-reversed window read big-endian equals the same window
  read little-endian, so reversal needs no extra family — plus
  the whole stream as a big- and little-endian integer mod n.
- **Check:** one `oracle.mul_jac` per unique candidate (global
  dedup by scalar value) serves both roles: d-hit iff
  `compress(x·G)` equals the target pubkey (the `oracle.is_hit`
  predicate, exercised on the control), k-hit iff
  `x(k·G) mod n == r`, which needs no `z` and is independent of
  the open signed-text layout. Control: `mul_jac(1)` compresses
  to the generator point, `is_hit(1)` is false, and its x is not
  `r`. A hit prints `HIT` + role + construction label only, never
  the value.

## Counts (by construction; CI prints exact generated/unique/hits)

| Quantity | Value |
|---|---:|
| Orders × variants × encodings | 11 × ≤2 × 7 = ≤154 streams |
| Expected streams (armB + 3 s9 orders need no repair, repaired twins skipped) | 126 |
| Candidates per stream | ≤13 offsets × 2 endian + 2 whole = ≤28 |
| Generated, expected / hard cap | ≤3,528 / ≤4,312 (asserted) |
| Oracle muls incl. control | ≤ generated + 1 ≤ 4,313 (asserted) |

At a few ms per Jacobian mul this is roughly 10–20 s of CI, inside
the ~45 s seat budget; the exact time is CI's to report.

## Verdict

**UNVERIFIED until CI runs this exact file** (no local execution,
per law). Expected CI output: `rows=256`, the flagged/suspect/
tone-mismatch lists, `vs16_repairs` (expected 2), stream counts,
`control_ok=True`, and either `hits=0` with exit 0 — excluding
every window/rotation/whole-stream reading above, as both `k` and
`d`, over this transcription — or a `HIT` line naming the role and
construction (value never printed; owner recovery rebuilds it from
the label). A negative result does not touch low-byte streams
(seat 013), equivalence-normalised streams, geometry orders, or
any construction needing a hash, a permutation, or a repaired
transcription beyond VS16 placement.

## Next step

If negative: (1) all-offset windows on the single most plausible
stream (UTF-8, in-out, as-transcribed) only with coordinator
approval — that borders on brute force; (2) the same encodings
over equivalence-normalised sequences (seat 005 output) and over
the complementary 247 non-s-selected rows; (3) re-run unchanged
if seat 002 ever revises a suspect row's codepoints, since the
flagged/suspect list localises exactly which rows could move the
bytes. If the flagged-row list differs from the expected two, the
transcription — not this grind — is what needs the next look.
