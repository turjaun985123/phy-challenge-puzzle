# Seat 099 — Three-artifact combination stream

Status: **designed, CI-pending.** No local execution was performed
(CI-only law). Generated counts below are exact by construction and
asserted in `run.py`; unique counts and hits become final only when
CI prints them on the integrating commit. A hit prints `HIT` +
family only — never the scalar, never a WIF.

## Hypothesis

Seat 090 audited twelve referents for "The third one helps as well."
(2026-09-15, msg67146555) and classified the third-artifact reading
(text / signature / image) `NO_MECHANISM`, naming this seat as its
only falsifiable form. Executed here: **k (or d) is a combination
of three artifact streams at once** — signed-text bytes, the image
first-codepoint low-byte stream, and a third stream drawn from the
signature (raw 65 bytes, `r`, `s`), the PGP packet, the proven PGP
plaintext `2e0a`, or the H body — combined bytewise, interleaved,
by selection, or by chunk concatenation. A bounded companion lane
tests combined text+emoji strings as signed-message `z` candidates
by public-key recovery.

Why the dead list does not already kill it:

- Seat 033 crossed a second-channel scalar pool with k candidates
  (pair algebra `r^-1(s*k' - z')`); it never combined three byte
  streams into one scalar.
- Seat 040 tiled single-artifact pads over four fixed bases — two
  streams, one of them fixed, never three equal streams.
- Seat 054 (`r`/hash160 selectors and pads) and seat 058 (PGP
  packet selectors and pads) each used one artifact against
  emoji/H/sel9 bases; neither carried the signed text as an equal
  stream, and neither used one artifact to select from a second
  while combining with a third.
- Prior `z` seats (006/011/012/025/041/067/072/088, cumulative
  dead space past 76k variants) varied text layout and digest
  construction; none concatenated emoji glyph/name material into
  the signed string.

## Method

Streams: `TEXT` = `oracle.SIGNED_TEXT` UTF-8 bytes tiled (length
printed by CI, not asserted); `EMOJI` = first-codepoint low byte
per transcription row in draw order (256 bytes; arm A/B
subsequences 128 each); `SIG` = raw 65 signature bytes, `r` and
`s` 32 bytes each; `PGP` = armor packet bytes decoded from
`data/puzzle.json` with canonical-base64 validation (length
printed, not asserted); plaintext `2e0a`; `H` = proven inside-out
body. Every 32-byte window is read big- and little-endian, deduped
globally, and each unique scalar gets one `mul_jac` checked as k
(`x mod n == r`, z-free) and as d (compressed point == target).

Controls asserted: header 39; `s` bytes all odd and distinct;
sel9 positions 11, 41, 43, 91, 137, 161, 171, 177, 217 all on
arm A; sel9 all-codepoint low bytes == H body; H on-curve;
`mul_jac(1)` == generator; arms 128/128; stream lengths fixed by
the artifacts (256/128/65/32/2); first emoji low bytes `0x43`,
`0x68` from transcription rows 1–2; synthetic XOR/add/subtract
arithmetic controls. No guessed asserts: text and PGP packet
lengths are printed, never pinned.

| Family | Construction | Generated |
|---|---|---|
| `triple_sig` | TEXT⊕/+/− EMOJI⊕/+/− SIG, XOR + add + 3 subtract rotations, 225 windows × 2 orders × 5 ops | 2,250 |
| `triple_pgp` | TEXT, EMOJI, PGP packet by XOR/add | 900 |
| `triple_plain` | TEXT, EMOJI, plaintext `2e0a` tiled by XOR/add | 900 |
| `triple_h` | TEXT, EMOJI, H body by XOR/add | 900 |
| `triple_r` | TEXT, EMOJI, `r` bytes by XOR/add | 900 |
| `triple_s` | TEXT, EMOJI, `s` bytes by XOR/add | 900 |
| `triple_arm` | TEXT, arm-A EMOJI, SIG and TEXT, arm-B EMOJI, SIG by XOR/add (97 windows × 2 × 2 ops × 2 arms) | 776 |
| `interleave_sig` | round-robin TEXT/EMOJI/SIG, 768 bytes, 737 windows × 2 | 1,474 |
| `interleave_pgp` | round-robin TEXT/EMOJI/PGP, 768 bytes, 737 windows × 2 | 1,474 |
| `select_emoji` | SIG/PGP/H byte indexes EMOJI, picked byte XOR/add TEXT byte (3 selectors × 2 ops × 450) | 2,700 |
| `select_text` | SIG byte mod len(TEXT) indexes TEXT, picked byte XOR/add EMOJI | 900 |
| `select_sig` | EMOJI byte mod 65 indexes SIG, picked byte XOR/add TEXT | 900 |
| `chunk_concat` | 11+11+10 chunks of TEXT/EMOJI/SIG at common sliding offset, 3 rotations × 225 × 2 | 1,350 |
| `z_combined` | 16 text+emoji strings (all-glyph, first-codepoint, sel9, arm-A, arm-B, names; both orders where named; plaintext inserted before sel9), recovery check each | 16 |

Total scalar generated **16,324** (asserted per family and in
total) plus 16 `z` candidates. Unique scalars and oracle muls
(= unique, asserted ≤ generated) printed by CI; worst case
16,324 Jacobian muls, inside the 45 s seat bound by the scale of
prior seats (089 ran ~20k unique).

## Verdict

CI-pending. Expected `hits=0`, exit 0. If CI confirms, the
third-artifact reading is closed in its equal-stream combination
forms above: bytewise XOR/add/subtract, round-robin interleave,
select-by-third-artifact, and chunk concatenation over
text+image+signature/PGP/H, plus the 16 combined-string `z`
forms. That retires seat 090's `NO_MECHANISM` row as tested-and-
dead rather than untestable; it says nothing about the
quoted-list reading, which remains `UNTESTABLE_RECORD` pending
seat 091 context recovery.

Honest limits, so a negative is not over-claimed:

- **Tiling phase.** Shorter streams tile from offset 0 only;
  phase-shifted tilings (e.g. SIG starting at byte 1) are a
  named residual, not covered. Expanding into phases needs a
  named reason — the phase grid multiplies candidates without
  adding a mechanism.
- **Emoji encoding.** First-codepoint low byte only, per seat
  090's ranking; all-codepoint low-byte and UTF-8 emoji streams
  in three-way combination are residuals.
- **Text form.** The base signed text only; layout variants
  (extra LF, trailing LF) as the TEXT stream are residuals,
  since exact signed bytes remain unpinned.
- **Transcription conditional.** Like every exact-form family
  since seat 002, a negative is conditional on the single
  community transcription, rows 9/52/244 included.

## Next

Seat 100 synthesis: fold this verdict into the third-one audit
(third-artifact row moves from `NO_MECHANISM` to tested), with
seat 091's context recovery as the only route that can still
assign the sentence. No follow-up combination grid is proposed
without a new named mechanism; phase/encoding/text-form
residuals above are recorded, not queued.

Keyword-kwarg trap grep over `run.py` and this file: clean
(verified by grep before delivery). No f-strings in `run.py`.
