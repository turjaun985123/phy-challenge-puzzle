# Seat 087 — Unicode normalization-form streams

Status: **designed, CI-pending.** No local execution was performed
(CI-only law). Changed-row counts are printed by `run.py` in CI from
data read at runtime; none is asserted here or in code. A hit prints
`HIT` + family + construction label only, never the scalar.

## Hypothesis

The author's "precise normalization" (2026-08-22) is literal Unicode
normalization: the hidden scalar — nonce `k` (r-match, z-free) or
private key `d` (target pubkey) — is a window or exact form of the
256 glyphs after per-row NFC/NFD/NFKC/NFKD, or of the
delta-vs-original stream that normalization induces. This survives
the dead list because seats 005/035 canonicalization stripped skin
tones, gender signs, hair and direction — equivalence collapsing,
not Unicode normalization — and seat 017 read raw RGI UTF streams.
The normalization forms are a distinct dataset in principle. The
honest prior is weak: emoji sequences are mostly already in NFC and
have no canonical or compatibility decompositions, so the census may
close this lane cheaply. That census is the seat's first output and
is itself the falsifiable deliverable, with the counted candidate
set run regardless.

## Method

- **Input:** `../002-emoji-transcription/transcription.csv`, 256
  rows, arms 128/128 asserted; glyph string per row reconstructed
  as `"".join(chr(cp) for cp in codepoints_hex)`, surrogates and
  out-of-range codepoints rejected. Proven anchors asserted before
  candidate work: header 39, `s` bytes all odd/distinct, sel9
  positions 11, 41, 43, 91, 137, 161, 171, 177, 217 (all arm A),
  original sel9 low bytes == H body and on-curve, `mul_jac(1)` ==
  generator with x ≠ r.
- **Synthetic controls (labelled synthetic):** NFC/NFD on
  e + combining acute, NFKC/NFKD on the ﬁ ligature, NFC leaving ﬁ
  alone. Version-independent properties asserted on every row/form:
  idempotence, `is_normalized` of each output, NFC∘NFD == NFC and
  NFKC∘NFKD == NFKC per row.
- **Census printed first, per form (NFC/NFD/NFKC/NFKD):**
  changed rows (total, arm A, arm B, sel9, with positions),
  length-changed rows, total codepoints, distinct glyphs,
  already-normalized rows, distinct change pairs, whether
  whole-string normalization of the full concatenation equals the
  per-row concatenation, whether it changed vs the original, and
  the sel9 low-byte length / equality with H / on-curve status.
  Nothing about these numbers is asserted in advance.
- **Version dependence:** CI pins Python 3.12
  (`.github/workflows/ci.yml`); `run.py` prints `sys.version` and
  `unicodedata.unidata_version` at runtime and asserts neither.
  Normalization tables are the interpreter's Unicode version's, so
  the census is a fact about (transcription × that Unicode
  version), not about Unicode in the abstract. Codepoints newer
  than that version — the transcription contains possible Emoji 17
  codepoints (rows 9/52/244 non-RGI, seats 017/061) — are
  unassigned in older tables and normalize to themselves by
  definition. A near-zero census therefore does **not** prove the
  author's toolchain saw identity forms, and a future Unicode
  version assigning decompositions to those codepoints would
  reopen the census (not the candidate machinery). Conversely, any
  changed row the census does print is a real decomposition under
  the CI tables and localises exactly which rows carry the lane.
- **Candidate families** (global scalar dedup; one `mul_jac` per
  unique candidate, checked as both `k` and `d`; identical stream
  bytes within a family are skipped and counted, which is what
  makes an identity census cheap):

  | Family | Construction | Streams |
  |---|---|---:|
  | `norm_stream` | 4 forms × 6 orders (full, rev_full, armA, armB, rev_armA, rev_armB) × 4 encodings (codepoint low byte, UTF-8, UTF-16LE, UTF-16BE) | 96 |
  | `delta_stream` | 4 forms × 6 orders × 2 delta types: aligned codepoint subtraction vs original (zero-padded to longer row), per-row summary (changed flag, length delta, codepoint-sum delta) | 48 |
  | `whole_string` | normalize the full-order concatenation as one string (boundary reordering can differ from per-row), low-byte + UTF-8 | 8 |
  | `sel9_exact` | 4 forms × 3 sel9 orders (ascending, s-byte order, descending) × 4 encodings, exact forms only | 48 |

  Per non-exact stream: stride-32 windows (offsets 0, 32, 64, …,
  plus the final offset) and exact forms (first/last/centre 32
  bytes, whole-stream integer), each read big- and little-endian.
  Per exact-only stream: first-32 and whole-stream, BE and LE.
  Identity delta streams are all-zero; their window/whole values
  are 0 and are skipped by the checker (counted as generated, not
  unique).

## Counts (by construction; CI prints exact generated/unique/hits)

| Quantity | Value |
|---|---:|
| Streams total | 200 (96 + 48 + 8 + 48, asserted) |
| Candidates per non-exact stream of length L ≥ 32 | 2·(⌊(L−32)/32⌋ + 1 + [final offset not on stride]) + 8 |
| Candidates per sel9 stream | ≤ 4 |
| Generated / unique / oracle muls | printed by CI; unique ≤ generated, muls == unique (asserted) |

Exact generated/unique totals depend on the census (stream lengths
and how many forms collapse to identical bytes), so they are
runtime facts, deliberately not pre-asserted. If the census is
~0 changes, stream dedup collapses the four forms (and
whole-string) onto one byte set per order/encoding and the delta
families onto zero streams, so unique muls land in the low
thousands — the counted set still runs in full, it just dedups to
the raw-stream neighbourhood seat 017 already killed, which is
the honest cheap closure. Worst case (every form distinct) stays
bounded by the stride-32 window scheme at roughly ten thousand
generated candidates, inside the ~45 s seat budget at the
programme's observed few-ms `mul_jac` cost.

## Verdict (CI-pending)

Expected: census printed first, then `hits=0`, exit 0. Reading the
outcome, pre-registered:

- **Census ~0 changed rows in all four forms + hits=0:** literal
  Unicode normalization is identity on this transcription under
  the CI Unicode tables, so no normalization-form stream differs
  from the raw streams already dead (017), and the delta channel
  is empty. The lane closes conditional on (a) transcription
  fidelity and (b) the CI Unicode version — see residual traps.
  The author's "precise normalization" is then not
  `unicodedata.normalize` in any of its four forms, which pushes
  the phrase back toward seat 005's equivalence reading.
- **Some rows change + hits=0:** the changed positions printed by
  the census are the only rows where normalization carries
  information; stride-32 windows and exact forms over the changed
  streams are dead as `k` and `d`, and any revival must name a
  different extraction over exactly those rows.
- **A `HIT` line** names family + form/order/encoding/offset for
  private owner reconstruction; the scalar is never printed.

## Residual traps / not covered

- **Unicode version:** as above — newer tables could assign
  decompositions to currently-unassigned codepoints in the
  transcription; re-running this seat unchanged under a newer
  Python is the whole fix, and the census print makes the delta
  readable.
- **Window density:** stride-32 windows plus exact forms only;
  all-offset windows (the seat 013/017 contiguous-window shape)
  over a genuinely changed stream are not covered. Justified only
  if the census shows changed rows worth that density.
- **Encodings:** UTF-32LE/BE of normalized forms not read (017
  killed raw UTF-32; normalized UTF-32 differs only where the
  census changes rows).
- **Whole-string orders:** whole-string normalization only in full
  order, low-byte/UTF-8; reversed/arm whole-string forms and
  UTF-16 whole-string forms not covered.
- **Delta variants:** aligned XOR and first-difference-position
  delta streams not covered; subtraction + row summary are the
  two named delta readings.
- **Adjacent transforms that are not normalization:** casefold,
  grapheme-cluster segmentation, name-based forms (seat 055),
  and locale tailorings are different operations and stay open
  only under their own names, not as this lane.
- **Transcription error:** every stream is conditional on seat
  002; a wrong glyph identity could hide a decomposable codepoint
  the census cannot see.

Keyword-kwarg trap grep over `run.py`: checked clean before
handoff (see seat report). No f-strings, no base64 in `run.py`.
