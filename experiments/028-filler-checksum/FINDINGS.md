# Seat 028 — Filler as checksum/parity over sel9/arm-A

Status: **designed, CI-pending.** No local execution (law). Counts are
exact by construction or labelled bounds; CI prints the realised
values and is the judge.

## Hypothesis

Seat 003 proved the sel9 reading (s bytes = 1-based arm-A positions,
codepoint low bytes = 32-byte H body). Seat 014 closed the
complementary 247 as a plain windowed payload; seat 015 showed H
itself has zero redundancy; seat 020 ranked the open question: if
sel9/arm-A is the payload, do the other 247 glyphs — or arm B alone,
the natural checksum arm opposite the all-odd-s arm A — encode a
checksum/parity of the payload (sel9/H body, arm A, or the published
r/s/target-x) that would let a solver detect transcription errors?
A verified checksum would both confirm the sel9 family without a key
hit and give a correction signal. Null: every relation that matches
does so at the rate the same battery matches on random 9-subsets and
shuffled images.

## Method (`run.py`, deterministic, pure stdlib, seeded controls)

Transcription `../002-emoji-transcription/transcription.csv`; anchor
printed first (`sel_body_matches_known`, body length, carrier
lengths, tone histograms, arm-parity census).

**Relation battery — 2,262 relations**, each scored in bits
(log2 of output space):

- 14 carrier streams: complement-247, complement-arm-A (119), arm B
  (128) and full-256 low-byte streams; complement first/last-byte,
  complement-arm-A first-byte, arm-B first-byte; complement and arm-B
  tone-sum streams; complement codepoint-count, per-emoji-xor and
  per-emoji-sum streams; arm-B per-emoji-xor.
- 8 payload readings: sel9 low bytes (= H body), sel9 in s order,
  arm-A low bytes, arm-A first bytes, the 9 s bytes, r bytes, target
  pubkey x, sel9 tone sums.
- 15 checksum functions: sum mod 256/255/65536, xor8, byte parity,
  popcount mod 256, weighted sum mod 256/255, CRC-8 (poly 0x07),
  CRC-16 CCITT, CRC-32, FNV-1a-32, poly-31 mod 2^16, first byte,
  last byte.
- Pair relations 14×8×15 = 1,680; constant relations
  F(carrier) ∈ {0, all-ones} 14×15×2 = 420 (whole-image parity/checksum
  designs land here via the full-256 carrier); tone-histogram
  relations 162 (carrier ∈ {comp, compA, armB} tone counts mod
  9/16/32 vs sel/arm-A counts and vs 0).

Pre-registered verdict rule: a relation is **notable** only if it is
strong (output space ≥ 2^16: CRC-16/32, FNV-1a, poly-31, sum mod
65536 — the last is distribution-concentrated, so a lone sum65536
match is a flag to inspect against controls, not proof) **or** the
real battery's total score in bits beats every control score.
Byte-level and parity matches are expected by chance at this battery
size (CI prints `expected_matches` / `expected_big`); they are listed
(`match_big`, space ≥ 255) for the record and prove nothing alone.

**Chance controls — identical battery, 100 trials each, seeded
20261211:** (a) random arm-A 9-subsets with exactly 32 codepoints
(length-matched to sel9), (b) random any-arm 9-subsets with exactly
32 codepoints, (c) shuffled 256 emojis with sel9 positions fixed
(destroys order; sum/xor relations survive shuffling by construction,
CRC/weighted ones do not — the control separates the two). Printed
per control: mean/max score, mean/max big matches, how many controls
reach or beat the real score/big count, strong matches in controls.

**Exploitation (runs regardless, so a verified relation is used at
once; ≤618 generated candidates, deduplicated, one `mul_jac` each,
checked as k via x mod n == r and as d via compress == target):**

- xor/sum folds into 32 bytes of comp/compA/armB/full/armA streams,
  forward and reversed: 20.
- H body xor carrier pads (comp head/tail, armB head, compA head,
  comp xor-fold, tiled comp xor8/sum256 bytes, tiled comp CRC-32): 8;
  arm-A xor arm-B heads/tails, arm-B reversed variants: 4.
- **Checksum-delta correction:** for sum256/xor8, carrier ∈
  {comp, armB}, target ∈ {sel9 value, 0}: the mismatch delta (add
  and xor forms, ≤16 distinct nonzero) applied at each of the 32
  body positions — a checksum names the error magnitude, not its
  position, so all positions are tried: ≤512.
- Single-byte parity flips: 32. Tone-byte ±1 steps at the 7 tone
  sites in the body: 14.
- Tiled CRC-32 / FNV-1a checksum scalars, all 14 carriers: 28.

A hit prints `HIT` + role + count only — never the value, candidate,
or position. Exit 0 on a clean negative.

## Counts (by construction; CI prints realised numbers)

| Item | Count |
|---|---|
| Relations per battery | 2,262 |
| Batteries (real + 3×100 controls) | 301 |
| Relation evaluations | 680,862 |
| Exploitation candidates generated | ≤618 |
| Oracle muls | = unique nonzero candidates, printed |

Runtime: relation evaluation is byte loops over ≤~900-byte streams
(CRC-16 table-driven; CRC-32 via `binascii`), ~300 batteries, plus
≤618 Jacobian muls — well under the 45 s budget by construction
(seat 001 ran 1,854 muls in seconds). Unverified until CI.

## Verdict (CI-pending)

Expected under the null: `notable_relation=False`, `strong=0`,
`hits=0`, real score inside the control distributions — that refutes
"complement/arm-B carries a simple checksum of sel9/arm-A/r/s" over
the 15-function battery, conditional on transcription fidelity
(tone-histogram relations doubly so, per seat 016's tone-grey
negative). It does not refute: checksums over equivalence-normalised
readings (seat 005/018 territory), checksums keyed/seeded by s,
multi-byte checksum blocks stored as a glyph subset rather than a
stream function, or error-correction (not just detection) codes.
A strong match or a score beating all 300 controls flips this: the
named relation is then the lead, and the delta-correction candidates
already oracle-test its most direct correction reading.

## Next step

1. Read CI: anchor lines, `real_score_bits` vs the three control
   distributions, `STRONG` lines if any, `hits=`.
2. If negative: filler-checksum in stream-function form is closed;
   remaining redundancy readings are subset-stored checksum blocks
   and normalised-reading checksums — lower priority than the
   sel9-transform / arm-A assembly families (020 ranking 1–2).
3. If notable: report the relation to the coordinator before
   extending; use it to score transcription-error neighbourhoods of
   the 9 selected glyphs (only corrections restoring the checksum
   survive), then r-match.

Trap grep (`pass=`, `from=`, `class=`, `global=`, `import=`,
`return=`): checked after writing, result reported to coordinator;
no base64 used; f-strings avoided in favour of concatenation.
