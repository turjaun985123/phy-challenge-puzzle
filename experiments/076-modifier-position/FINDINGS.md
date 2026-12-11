# Seat 076 — Modifier position and component streams

Status: **designed, CI-pending.** No local execution was performed
(CI-only law). Generated counts below are exact by construction and
asserted in `run.py`; census, unique counts and hits are printed by
CI on the integrating commit. A hit prints `HIT` + family only —
never the scalar, never a WIF.

Labels: **[PROVEN]** CI-checked in this repo or arithmetic ·
**[CLAIM]** author/community statement · **[INFERENCE]** follows
from labelled premises.

## Hypothesis

Where each modifier sits inside its emoji sequence, and what the
sequence's components are, forms per-row byte streams whose 32-byte
windows or whole-stream exact scalars contain `k` or `d`
**[INFERENCE — seat 070 ranking, item 6]**. Why it survives the dead
list: seat 052 read sequence syntax as *presence* bits only (has
tone / ZWJ / VS16 / gender / facing) and that lane is dead
(5,878 generated / 4,572 unique, hits=0 **[PROVEN, Batch 06]**);
the *position index* of each modifier within its sequence and the
identity of the second / last component were never read as data.
Position is also the kind of reading rule a solver can apply from
the image without naming the exact glyph. Against: position is
largely determined by glyph identity (a tone almost always follows
its base), so several of these streams are low-entropy and will
dedup heavily — the census and per-encoding distinct counts printed
by CI make that visible rather than assumed. This seat closes the
bounded form below, not every syntax encoding.

## Method

Source: `experiments/002-emoji-transcription/transcription.csv`,
`codepoints_hex` per row, rows 1–256 in draw order.

Encodings, one byte per row, 17 total:

| Group | Encodings |
|---|---|
| Modifier position (10) | For each class — skin tone U+1F3FB–U+1F3FF, ZWJ U+200D, gender U+2640/U+2642, VS16 U+FE0F, facing U+27A1 — the first-occurrence position index under two absent encodings: `pos+1` with absent = 0, and 0-based `pos` with absent = 255 |
| Component structure (7) | Components = ZWJ-separated segments: segment count; codepoint count; second-segment head low byte (0 if single segment); second-codepoint low byte (0 if length 1); last-segment head low byte; last-codepoint low byte; component-length pattern (segment lengths capped at 3, two bits each, first four segments) |

Both readings of "component" are covered deliberately: ZWJ segment
(the seat 070 wording, "what the second ZWJ component is") and raw
codepoint. Facing is the U+27A1 component only; left/right-facing
fist bases are bases, not facing components.

Streams and reads: each encoding over full (256), arm A (128),
arm B (128) and reversed full (256, row order reversed, bytes
unchanged); every 32-byte window as BE and LE scalars; plus each
whole stream as an exact BE and LE scalar mod `n`. Every unique
candidate is checked once with `mul_jac` as `k` (`x mod n == r`,
z-free) and as `d` (compressed point == target pubkey)
**[PROVEN algebra]**.

Census printed by CI before candidates: per class present / absent
/ multiple-occurrence rows and first-position histogram; segment-
count and codepoint-count histograms, max segment length, rows
with >4 segments, segments longer than 3 (length-pattern
truncation made visible), single-segment and length-1 rows; per
encoding distinct values, min, max, zero count.

Controls asserted before any candidate: header 39; sel9 positions
exactly 11, 41, 43, 91, 137, 161, 171, 177, 217, all arm A, `s`
bytes all-odd and distinct; sel9 low bytes == H body byte-for-byte
and H on-curve **[PROVEN, seat 003]**; arms 128/128;
`mul_jac(1)` == generator; every modifier class present in
strictly between 0 and 256 rows (presence **[PROVEN, seat 052]**);
every encoding byte in 0–255 on all rows. Any control failure
invalidates the run.

## Counts

| Family | Construction | Generated |
|---|---|---|
| `<encoding>:window` × 17 | (225 full + 97 arm A + 97 arm B + 225 reversed) windows × 2 endian | 1,288 each |
| `<encoding>:exact` × 17 | 4 streams × 2 endian | 8 each |

Total generated **22,032** (asserted in code). Unique candidates
after global dedup (zero excluded) equal the oracle mul count,
≤ 22,032 < 25,000, printed by CI; position/count streams are
expected to dedup far below their generated counts. Expected
runtime well under the 45 s seat limit. Hits printed by CI;
expected `hits=0`, exit 0.

## Verdict

CI-pending. If CI prints `hits=0`: modifier position and component
streams are dead in the bounded form above — first-occurrence
positions of all five modifier classes under both absent encodings,
segment/codepoint counts, second/last component low bytes under
both component readings, and the length-pattern byte, over
full/arm A/arm B/reversed-full windows and exact scalars in both
endians — conditional on the transcription. Residuals explicitly
not covered, so no future seat should claim more: second- and
last-occurrence positions (multiple-occurrence rows are censused,
not read); reversed arm A / arm B streams; absent = sequence
length sentinel; gender *value* (♀ vs ♂) and tone *value* combined
with position (tone value alone was seat 052's variant lane);
segment *tail* low byte; length patterns beyond four segments or
segment length > 3 (census shows whether either occurs); folds,
sel9 tilings and packed multi-class position bytes. If CI prints
`HIT`, the family name is the deliverable and the scalar is never
printed.

## Next

- If negative: syntax-as-data is closed in both presence (052) and
  position/component (076) forms; do not re-run with more sentinels
  or packings without a named reason — that is the unnamed-transform
  trap. The only residual with a distinct mechanism is
  last-occurrence position on multiple-occurrence rows, and only if
  the census shows those rows are numerous enough to carry a stream.
- Batch 08 siblings are independent of this result; a hit in any
  of them pre-empts this lane's residuals.
