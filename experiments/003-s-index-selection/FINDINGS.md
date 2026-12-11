# Seat 003 — s-index selection: the claimed inside-out point

## Hypothesis

Community claim (NotATether, 2026-07-29, UNCONFIRMED in repo records):
the 9 significant `s` bytes `5b 89 0b 29 2b a1 ab d9 b1` select nine
emojis from the 256-emoji spiral, and their Unicode bytes read
"inside-out" give the compressed point

```
031dffd7ff0d400f0afcc3fdcefc0d400f0da10f3a390f77ff0d400f68fe0d080f
```

Author hints in scope: "the hints are already inside-out"
(2026-07-23); deleted post 🔀🔄 replying to the small-`s` observation
(second-hand claim, reported by SecretAdmirere).

## Transcription source and coverage

Fetched by this seat from
https://bitcointalk.org/index.php?topic=5584952.20 — SecretAdmirere's
post of 2026-08-22, draw order **"1 - in-out A,B"**, all **256**
positions with side (A = odd positions, B = even) and glyph codes.
The full glyph sequence is embedded in `run.py`; **CI uses the
embedded sequence**, so results are deterministic regardless of seat
002. If `../002-emoji-transcription/transcription.csv` exists at run
time, `run.py` reads it tolerantly (glyph column by header name) and
reports row count / agreement only — it never feeds the variant
counts. Seat 002's CSV did not exist when this was written.

Coverage limits, honestly: only draw order 1 of SecretAdmirere's 8 was
fetched; arm/reversal/interleave sequence variants are derived from
order 1. Glyph-code expansion to codepoints is a documented
approximation for complex multi-person sequences (skin tone attaches
to the first base of each part; `.W`/`.M`/`.uXXXX` become ZWJ
components; a small VS16 base/symbol set). It is exact for the nine
selected emojis below. No emojis were invented.

## Method

`run.py` sweeps, deterministically:

- **Sequences (10):** full 256 in-out A,B; reversed; arm A only;
  arm B only; A-then-B; B-then-A; swapped-pair interleave;
  arm-reversed concatenations (×3).
- **Index modes (6):** 1-based (position = `s` byte), 0-based,
  both modulo sequence length, both from-the-end.
- **Selection order (6):** `s` order, reversed, sorted by `s`
  ascending/descending, draw order ascending/descending index.
- **Codepoint filters (6):** full sequence, base only, strip skin,
  strip VS16/ZWJ, strip skin/VS16/ZWJ/gender, base+skin.
- **Encodings (10):** codepoint low byte (`cp & 0xFF`), UTF-8,
  UTF-16BE/LE, UTF-32BE/LE, minimal big/little-endian codepoint
  bytes, UTF-8 last byte, low-nibble swap.
- **Stream transforms (8):** identity, reverse stream, reverse per
  emoji, reverse emoji order, nibble swap, reverse+nibble swap,
  bit-reverse bytes, reverse+bit-reverse.
- **Prefix (3):** none, prepend `02`, prepend `03`.

Per variant: exact equality with the claimed point, exact equality
with the target pubkey `02425afd…6650eb`, length-33 + `02`/`03`
prefix, on-curve via `oracle.decompress`, prefix-match length and
equal-byte count vs the claimed point (top 12 reported). Finally a
bounded scalar check (`oracle.mul_jac` + `compress`, cap 1200 muls,
unique streams ≤33 bytes as big/little-endian scalars, claimed /
target / headline / best matches first) prints `HIT` + count only.

Exact counts by construction: 312 valid selections (288 over the
eight length-256 sequences, 24 over the two length-128 arm sequences
under modulo indexing) × 6 filters × 10 encodings × 8 transforms ×
3 prefixes = **449,280 variants**; 69,120 further variants skipped
as out-of-range indices. Unique-stream, length-33, on-curve and
exact-match counts are printed by CI (not asserted here — CI is the
judge, and this seat ran nothing locally).

## Result: the claim reproduces byte-for-byte

One variant family reconstructs the claimed point exactly from the
embedded transcription (CI prints every exact-match variant name;
the headline is):

`full256_inout_AB | 1based | sorted_asc_by_s | full | cp_low_byte |
identity | prepend03`

i.e. **position = `s` byte (1-based), selected emojis read in
ascending position (draw) order, full codepoint sequence of each
emoji, one low byte per codepoint (`cp & 0xFF`), prefix `03`.**
(`draw_order_asc_index` and `1based_mod` coincide with the headline
on the full sequence, so CI will list those names as exact too.)

| pos | glyph | codepoints | low bytes |
|---|---|---|---|
| 11 | `u261D.5` | 261D 1F3FF | `1d ff` |
| 41 | `u1F9D7.5.W` | 1F9D7 1F3FF 200D 2640 FE0F | `d7 ff 0d 40 0f` |
| 43 | `u270A.2` | 270A 1F3FC | `0a fc` |
| 91 | `u1F3C3.3` | 1F3C3 1F3FD | `c3 fd` |
| 137 | `u1F9CE.2.W.u27A1` | 1F9CE 1F3FC 200D 2640 FE0F 200D 27A1 FE0F | `ce fc 0d 40 0f 0d a1 0f` |
| 161 | `u1F63A` | 1F63A | `3a` |
| 171 | `u2639` | 2639 FE0F | `39 0f` |
| 177 | `u1F477.5.W` | 1F477 1F3FF 200D 2640 FE0F | `77 ff 0d 40 0f` |
| 217 | `u1F468_u2708.4` | 1F468 1F3FE 200D 2708 FE0F | `68 fe 0d 08 0f` |

Concatenated body (32 bytes):
`1dffd7ff0d400f0afcc3fdcefc0d400f0da10f3a390f77ff0d400f68fe0d080f`;
with prefix `03` this is the claimed point, byte-for-byte. The
repeated `0d 40 0f` fragments are ZWJ + ♀ + VS16 low bytes; `ff/fc/fd/fe`
are skin-tone low bytes. Every modifier is load-bearing: stripping
skin tones, gender signs, ZWJ or VS16 destroys the match, which
cross-checks the author's "skin tones matter" hint.

Whether the claimed x is on-curve (equivalently for prefixes `02`
and `03` — they are the two y parities of the same x) is printed by
CI (`claimed_on_curve`, `headline_prepend02/03_on_curve`). The
community's ~80-bit Kangaroo scan (claim; author rejected the
inference) presupposes a valid point, but this seat does not assert
it ahead of CI.

## Verdict

- **Claim as a byte construction: PROVEN** (subject to CI confirming
  the embedded transcription/parser — the reconstruction above is
  checkable by hand from the table). The 9 `s` bytes are 1-based
  positions into the in-out A,B draw order; "inside-out" most
  plausibly means exactly that draw order: the selected set is read
  in spiral (inside→out) order, not in `s`-byte order, and each
  codepoint contributes its low byte. No reversal, nibble flip or
  UTF-8/16/32 encoding is involved.
- **Role of the point: OPEN.** Nothing here shows what the point is
  algebraically (R? `k·G`? `h·G` for some h? a decoy?), and the
  bounded scalar check in `run.py` covers only stream-as-scalar
  readings (CI reports hits; expected `hits=0`).
- 🔀🔄 (second-hand claim) fits loosely: selection is a shuffle of
  positions, read back in draw order — but that reading is
  speculation, labelled as such.

## Next step

Hand the now-exact point to the algebra seats: test relations
against `r`, `s`, `z`, and the target pubkey (e.g. `s·P`, `r·P`,
`P ± target`, x-coordinate comparisons, `P` as `R` in the recovery
equation), and check the complementary 247 emojis' low-byte stream
and the full-256 low-byte stream for a second embedded point/scalar.
Do not re-run Kangaroo on it (dead, author-rejected).
