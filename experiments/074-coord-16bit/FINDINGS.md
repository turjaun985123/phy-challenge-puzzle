# Seat 074 — 16-bit formula coordinate quantization

Status: **designed, CI-pending.** No local execution was performed
(CI-only law). Generated counts below are exact by construction and
asserted in `run.py`; unique counts, oracle muls and hits become
final only when CI prints them on the integrating commit. A hit
prints `HIT` + family only — never the scalar, never a WIF, never
the candidate bytes.

Labels: **[PROVEN]** CI-checked in this repo or arithmetic ·
**[CLAIM]** author/community statement · **[INFERENCE]** follows
from labelled premises.

## Hypothesis

Seat 070 ranked this seat fourth in Batch 08: *"074 — 16-bit
formula coordinate quantization. Seat 060's spiral coordinates at
16-bit scale, BE and LE byte streams, windows forward and
reversed, counted. Falsifiable: counted set. Survives: 060 closed
byte-scale formula coordinates only and named 16-bit quantization
plus reversed/LE windows as its residual; 063 (conditional) read
measured centroids, a different quantity. Transcription-immune,
like 060."*

The signed text's pointer is "spacestamps … carefully measuring"
**[CLAIM, signed text]**. Seat 060 executed it at byte scale:
formula coordinates from draw index alone, quantized to one byte
per coordinate, every 32-byte window dead (5,276 generated / 4,438
unique, hits=0 **[PROVEN, ANALYSIS.md]**). That seat explicitly
did **not** close finer quantization: an author script computing
coordinates in floating point and packing them as 16-bit integers
(`struct.pack` with a 2-byte format, either endianness) is the
natural next scale, and a 32-byte scalar is then exactly 16
coordinates or 8 interleaved cells. This seat tests that scale
and nothing else.

Why the dead list does not already kill it:

- Seat 004 tested angle/radius byte generators over 17 selected
  index sequences, not Cartesian coordinates at any scale.
- Seat 016 **[PROVEN]** fitted the geometry from pixels
  (phyllotaxis sqrt spiral, sign=-1, 240/256 cells covered,
  spearman(n, radius)=0.9978) but read per-cell grey, never
  coordinates as data.
- Seat 060 quantized *formula* coordinates at byte scale only;
  its FINDINGS named "finer quantization (16-bit coordinates),
  and little-endian/reversed windows" as residual not covered.
- Seat 063 quantized *measured centroid residuals* against the
  fitted spiral at byte scales — where glyphs actually are,
  including glyph-shape offsets. That is a different quantity
  from the formula coordinates themselves, and it did not cover
  16-bit quantization either (its own residual list says so).

Like seat 060, this family needs no PNG and no transcription for
the candidate streams, so it is immune to transcription error.
The transcription is read only for the sel9/H anchors and to
assert that position parity is the arm split.

## Method (`run.py`, CI only, pure stdlib, deterministic)

Formula definitions are seat 060's, reimplemented in this seat's
`run.py` (read from seat 060, not imported): for n = 1..256,
θ = sign·n·golden angle with golden angle = π(3−√5); radius =
√(n/256) in disc mode or 1 in unit mode; x = 0.5 + 0.5·radius·
cos θ, y likewise with sin θ. Sign ∈ {+1, −1} and mode ∈ {disc,
unit} give the same 4 configs as seat 060.

Quantization is the direct 16-bit analogue of seat 060's byte
rule: q = min(65535, ⌊coord·65536⌋), where seat 060 used
min(255, ⌊coord·256⌋). A control asserts for every coordinate
that the high byte of q equals seat 060's byte, tying this run
arithmetically to the dead byte family **[PROVEN by construction,
asserted in code]**.

Streams per config: both endiannesses (big, little) × coordinate
form (x, y, xy-interleaved per cell) × order (full draw order,
arm A = odd positions, arm B = even positions). Windows are
32 bytes and **cell-aligned**: start offsets step 2 bytes for
x/y streams (a window is 16 coordinates) and step 4 bytes for
interleaved streams (a window is 8 cells). Every window is read
forward and reversed; the reversed stream's aligned windows are
exactly the byte-reversed forward windows **[PROVEN,
arithmetic]**. Alignment is what keeps the counted set under
the 25k unique-scalar cap while covering every axis seat 070
named (BE/LE, x/y/interleaved, forward/reversed, arm/full);
unaligned odd-offset windows are residual, named below, not
silently claimed.

Exact 32-byte forms (44 per config×endian) add: arm-concatenated
orders (A-then-B, B-then-A) first/last/reversed-first forms of
the x, y and interleaved streams; x-then-y and y-then-x
concatenations (first, last, byte-256 middle, reversed-first);
stride-selected cells (16 cells at stride 16 for x and y at
offsets 0 and 8; 8 interleaved cells at stride 32 at offsets 0
and 16; each also byte-reversed); and sel9 cells (xy and yx
interleavings are 36 bytes; first, last and reversed-first
32-byte forms).

| Family | Construction | Generated |
|---|---|---|
| `coord16_window` | 8 config×endian × 2 coords × 241 aligned starts (512-byte stream) × fwd/rev | 7,712 |
| `coord16_arm_window` | 8 × 2 coords × 2 arms × 113 starts (256-byte stream) × fwd/rev | 7,232 |
| `coord16_interleave` | 8 × 249 starts (1024-byte stream, step 4) × fwd/rev | 3,984 |
| `coord16_interleave_arm` | 8 × 2 arms × 121 starts (512-byte stream, step 4) × fwd/rev | 3,872 |
| `coord16_exact` | 8 × 44 exact forms | 352 |
| **Total** | | **23,152** |

Generated counts are asserted in code. Every unique candidate
(global dedup, value 0 mod n skipped) gets exactly one
`oracle.mul_jac`, checked as k (`x mod n == r`, z-free) and as d
(compressed point == target pubkey). Unique count is therefore
≤ 23,152 < 25,000 by construction; it will print strictly below
generated, because the x stream is identical for sign +1 and
sign −1 (cos is even) **[PROVEN, arithmetic]**, so those windows
dedup across configs. Distinct quantized x/y counts per config
are printed as a census, not asserted.

Controls asserted (proven only; any failure invalidates the run):
header 39; s 9 significant bytes, all odd, distinct, sorted =
11, 41, 43, 91, 137, 161, 171, 177, 217; transcription 256 rows,
arms 128/128, odd positions all arm A and even positions all
arm B, sel9 all arm A, sel9 codepoint low bytes == H body
byte-for-byte, H on-curve; `mul_jac(1)` == generator; ANALYSIS.md
anchors for the seat 016 geometry result, the seat 060 byte-scale
closure and the seat 063 centroid lane. Geometry control: disc
radius strictly increasing in n (asserted), and spearman(n,
radius) for the formula asserted only against the loose bound
> 0.99 — the measured value 0.9978 is seat 016's proven pixel
result and is printed for comparison, not re-asserted here.

Runtime shape: ≤ 23,152 Jacobian muls worst case, in practice
the unique count after sign-dedup of x streams; seat 063 ran
15,921 unique inside the seat budget and seat 013 ~10.7k.
Expected under the ~45 s seat limit; elapsed time is printed.

## Verdict (CI-pending)

- **Hit (any family):** the channel is found at 16-bit formula
  scale; the family name identifies the stream class only.
  Scalar is never printed; integrator handles recovery under the
  standing law (never commit a hitting WIF/privkey).
- **hits=0 (expected):** 16-bit formula coordinate quantization
  is dead as specified — seat 060's coordinates at 16-bit scale,
  BE and LE, x/y/interleaved, cell-aligned windows forward and
  reversed over full and arm orders, plus the exact forms above.
  Combined with seat 060, formula coordinates are then dead at
  both byte and 16-bit scales, and seat 063's measured-centroid
  negative stands as the separate pixel-geometry result. The
  "carefully measuring" pointer would have no surviving
  coordinate-quantization reading at either scale.

Until CI prints on the integrating commit, the verdict is
**unverified**, not negative.

## Residual (not covered, must not be claimed closed)

- Unaligned windows: odd byte offsets in x/y streams and
  non-multiple-of-4 offsets in interleaved streams (a scalar
  read starting mid-coordinate). Excluded by the alignment
  choice that keeps this seat under the unique-scalar cap.
- Other 16-bit scalings: round-to-nearest, scale 65535 instead
  of 65536, signed/two's-complement or offset-binary encodings,
  coordinates centred at 0 rather than mapped to [0, 1].
- Other formula variants: radius √(n/255) or √((n−1)/255),
  angle offset θ₀ ≠ 0, n = 0..255 indexing, arm-local index
  restart, 32-bit float packing. Seat 060's definitions were
  reused verbatim by design; varying them is a new seat.
- Measured coordinates at 16-bit scale (seat 063's centroid
  quantity, finer quantization) — a different quantity, still
  open on its own terms.
- yx-interleaved windows (yx appears only in sel9 exact forms),
  arm-concatenated windows (concatenation appears only in exact
  forms), and windows over the complementary 247 positions.

## Traps avoided

Keyword-argument trap (the SyntaxError family that killed seats
in Batches 004/008): no keyword argument in `run.py` uses a
Python keyword as its name. No f-strings and no base64 in
`run.py`; trap grep over both files (word-boundary f-string
pattern and the keyword-argument pattern) is clean, verified by
grep before delivery — grep only, nothing was executed locally.
No shared-file edits, no commits by this seat; only
`experiments/074-coord-16bit/run.py` and this file were written.
Seat 060's `run.py` was read, not edited; its formula definitions
are reimplemented above with the quantization scale changed.
