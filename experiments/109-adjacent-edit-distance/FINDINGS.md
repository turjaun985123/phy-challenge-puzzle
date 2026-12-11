# Seat 109 — Adjacent-row edit-distance streams

Status: **designed, CI-pending.** No local execution was performed
(CI-only law). Generated counts below are exact by construction and
asserted in `run.py`; unique count, per-metric census and hits
become final only when CI prints them on the integrating commit.
A hit prints `HIT` + family + role only — never the scalar, never
a WIF, never the metric/order/start metadata that would
reconstruct it.

Labels: **[PROVEN]** CI-checked in this repo or arithmetic ·
**[CLAIM]** author/community statement · **[INFERENCE]** follows
from labelled premises.

## Hypothesis

The scalar (k most plausibly, d secondarily, c = d/k ratio third —
construction algebra in ANALYSIS.md, c-role lead from seat 091) is
read from a stream of **edit-distance bytes between consecutive
emoji rows' codepoint sequences**. If the author script generated
the spiral by mutating one emoji into the next, or graded
neighbour similarity while laying out the two arms, the per-step
distance sequence is a natural byte channel **[INFERENCE]**: one
small integer per adjacent pair, 255 values in draw order, 127
per arm **[PROVEN, arithmetic on the seat 002 census]**.

**Distinction from the dead lanes.** Seat 071 closed arithmetic
deltas of codepoint *values* between rows; seat 037 closed row
length/gap channels; seat 097 closed ZWJ segment lengths within a
row **[PROVEN dead, ANALYSIS.md]**. None computed a
sequence-similarity metric between neighbouring rows. Edit
distance is not a value delta — it depends only on the pattern of
codepoint equality, not on which codepoints differ — and not a
length channel, since equal-length rows can have any distance.
Those negatives therefore do not cover this family. No earlier
seat computed Levenshtein/Hamming/common-prefix/common-suffix
streams over adjacent rows.

## Method (`run.py`, CI only, pure stdlib, deterministic)

**Orders (6):** draw (rows 1..256), draw reversed, arm A, arm A
reversed, arm B, arm B reversed; adjacent pairs 255, 255, 127,
127, 127, 127. For symmetric metrics the reversed stream is the
exact reverse of the forward stream, so raw reversed BE/LE
windows duplicate forward LE/BE windows and global dedup
collapses them **[PROVEN, arithmetic]**; reversed orders still
contribute distinct candidates through the nibble-packed phase
(odd stream lengths shift the pairing) and through the two
directional metrics, whose reversed streams are genuinely
different sequences.

**Metrics (14)**, each mapping an adjacent pair of codepoint
tuples to one byte (range asserted 0..255 at stream build;
per-metric draw min/max/zero-count printed for the census):

- Symmetric, full codepoints (8): `lev` (Levenshtein,
  substitution/insertion/deletion cost 1), `osa` (optimal string
  alignment — Levenshtein plus adjacent transposition), `indel`
  (len_a + len_b − 2·LCS), `hamming_pad` (mismatches over the
  shorter length plus the length difference), `common_prefix`,
  `common_suffix`, `lcs_len`, `symdiff_set`
  (|set(a) △ set(b)|).
- Directional, full codepoints (2): `a_minus_b` (multiset count
  of codepoints in a beyond their multiplicity in b),
  `len_delta_signed` ((len_b − len_a) mod 256, a signed byte).
- Symmetric, low-byte alphabet (4): `lev_low`,
  `hamming_pad_low`, `common_prefix_low`, `common_suffix_low`,
  computed on codepoint low bytes, where distinct codepoints
  sharing a low byte count as equal — the equality relation of
  the seat 003 encoding, whose modifiers are load-bearing
  **[PROVEN, seat 003]**.

Metric implementations are pinned by hand-checked synthetic
controls asserted in code (e.g. lev((1,2),(2,1)) = 2 while
osa((1,2),(2,1)) = 1; a_minus_b multiplicity cases;
len_delta_signed wrap to 254).

**Assemblies.** Family A: raw distance bytes, every 32-byte
window, BE+LE, all 14 metrics × 6 orders. Family B: the 10
full-codepoint metrics, values packed two per byte high-nibble
first (value mod 16 — no unproven max-value assert), every
window of the packed stream (128 bytes draw, 64 arm), BE+LE.
Family C: ASCII-digit rendering (byte = value + 48 mod 256) at 8
evenly spaced structured starts including both ends, BE+LE.
Family D: the raw 16-byte segment at each of 8 structured
starts tiled twice to 32 bytes, BE+LE.

**Oracle check.** Candidates are deduplicated globally (first
family kept for reporting; value 0 mod n skipped and counted).
Each unique candidate gets two `oracle.mul_jac` calls serving all
three roles: k iff point_G.x mod n == r (z-free, covers k and
−k); d iff compressed point_G equals the target pubkey,
confirmed with `oracle.is_hit`; c iff candidate·R == Q, with R
decompressed from prefix 02 ‖ r (header 39 ⇒ recid 0) and Q the
target pubkey point — i.e. candidate == d/k mod n, the seat 091
c-ratio role. Controls asserted: header 39, sorted s-bytes
11, 41, 43, 91, 137, 161, 171, 177, 217, `mul_jac(1)` ==
generator, `is_hit(1)` false, R.x == r, 1·R == R ≠ Q, metric and
packing controls above.

## Counts (exact by construction; CI prints realised unique/hits)

| Family | Construction | Generated |
|---|---|---|
| `A_raw_allwin` | 14 metrics × (2×224 + 4×96) windows × BE/LE | 23,296 |
| `B_nibble_allwin` | 10 metrics × (2×97 + 4×33) windows × BE/LE | 6,520 |
| `C_ascii_structured` | 10 × 6 orders × 8 starts × BE/LE | 960 |
| `D_tile16_structured` | 10 × 6 orders × 8 starts × BE/LE | 960 |
| **Total** | | **31,736** |

Unique ≤ generated, with heavy expected collapse: symmetric
reversed raw windows duplicate forward windows exactly, and the
distance metrics are mutually correlated (lev/osa/indel/hamming
streams coincide wherever no transposition or length change
separates them) **[INFERENCE]**. A hard unique cap of 20,000 is
asserted before the oracle loop; oracle muls = 2·unique + 4
controls, printed. That mul shape is inside the range earlier
seats ran in one CI leg (seat 083 bounded 23,438 muls under the
~45 s seat budget), so the leg stays within the ~60 s budget
shape. Elapsed time is printed.

## Verdict (CI-pending)

- **Hit (any family/role):** the channel is an adjacent-row
  edit-distance stream; family + role identify the lane only.
  Scalar is never printed; integrator handles recovery under the
  standing law (never commit a hitting WIF/privkey).
- **hits=0 (expected):** adjacent-row edit-distance reads are
  dead as specified — 14 metrics (Levenshtein, OSA, indel,
  Hamming-pad, common prefix/suffix, LCS length, set symmetric
  difference, directional multiset excess and signed length
  delta, plus 4 low-byte-alphabet variants) over draw/arm/
  reversed orders, raw every-window, nibble-packed every-window,
  ASCII and tile-16 structured assemblies, BE+LE, as k, d and
  c, conditional on seat 002's transcription.

Until CI prints on the integrating commit, the verdict is
**unverified**, not negative.

## Residual (not covered, must not be claimed closed)

- Distance streams over non-adjacent pairings: lag-2+ pairs
  within an order, cross-arm pairs at the same spiral radius
  (row i vs i+1 is draw-adjacent but cross-arm; same-arm lag-2
  is covered only as arm adjacency), pairs against a fixed
  reference row (e.g. every row vs row 1 or vs the sel9 rows),
  and all-pairs distance matrices read row-wise.
- Other metrics: true Damerau–Levenshtein (unrestricted
  transpositions), Jaro/Jaro–Winkler, Sørensen–Dice and Jaccard
  scaled to bytes, normalised distances (lev / max length)
  scaled to bytes, weighted edit costs (modifier/ZWJ/VS16
  cheaper than base-codepoint changes), and distances over
  grapheme/name-token sequences instead of codepoints.
- Other encodings of the same streams: 3-bit packing, value+1 /
  complement / XOR-masked bytes at non-structured starts, ASCII
  and tile-16 at every window, cumulative-sum (prefix-integral)
  distance streams, and distance bytes interleaved with another
  channel (tone, length) before windowing.
- Edit-script channels: the actual operation sequence
  (sub/ins/del positions and payloads) rather than its length,
  and first-difference position / last-difference position
  streams.
- Transcription-error neighbourhoods of the distance streams
  (one row misread changes two adjacent distances).

## Next

If hits=0, fold into the Batch 11 synthesis dead list as
"adjacent-row similarity channels dead in length-of-edit-script
form", alongside seats 037/071/097. The natural successor, only
if a new hint points at neighbour similarity, is the edit-script
/ first-difference-position residual above; otherwise this lane
needs an author statement rather than more metric variants.

## Traps avoided

Keyword-argument trap (the SyntaxError family that killed seats
in Batches 004/008): no keyword argument in `run.py` uses a
Python keyword as its name. No f-strings in either file; no
count, length, or census value is asserted that is not either
proven in ANALYSIS.md or exact by construction above (stream
lengths 255/127 and packed lengths 128/64 follow from the row
counts; metric value ranges are asserted only as the byte range
0..255 at build time, and the nibble pack takes value mod 16
rather than asserting an unproven maximum). No shared-file
edits, no commits by this seat; only
`experiments/109-adjacent-edit-distance/run.py` and this file
were written, and nothing was executed locally.
