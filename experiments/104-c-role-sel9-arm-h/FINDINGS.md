# Seat 104 (Batch 11) — c-role sel9 / arm-A / H assemblies

Status: **designed, CI-pending.** No local execution (CI-only law).
Generated counts are exact by construction and asserted in
`run.py`; unique counts are dedup-dependent and printed by CI.
A hit prints `HIT` + family only — never the scalar, never which
of `c` / `c^-1` / `-c` fired, never a WIF.

## Hypothesis

Seat 091 recovered the context of the author's 2026-09-23 post
"This is a hint.": it immediately follows detechs' c-ratio
reformulation `c = d/k` (with `k = e*(s-r*c)^-1 mod n`), and
KarTonP read it that way in-thread. If the image encodes the
ratio `c` rather than `k` or `d` directly, then every family on
the ANALYSIS dead list is dead only as `k` and as `d` — the
c role was never tested before seat 091's own 210 candidates.
The test is one multiplication: `c*R == Q`, where `R` is the
r-point (header 39 = recid 0, compressed prefix `02`, `x = r`,
even `y`) and `Q` is the target pubkey point. This seat re-runs
the strongest bounded forms of the three most author-plausible
dead families in the c role: sel9 transforms (seat 021), arm-A
assemblies (seat 023), and H point/coordinate scalars (seat
051), plus s/r/hash160-derived scalars and sel9 gaps/lengths.
Each unique base candidate is tested as `c`, `c^-1 mod n`, and
`-c` — the reciprocal/sign neighbours of the ratio reading —
deduplicated globally before checking, one `oracle.mul_jac`
against `R` per expanded unique scalar. The k/d roles are not
re-checked: seats 021/023/051 already closed these forms there.

## Method

Source: `experiments/002-emoji-transcription/transcription.csv`
(256 rows; arm A asserted to be exactly the odd positions;
sel9 positions 11, 41, 43, 91, 137, 161, 171, 177, 217, arm
indices 5, 20, 21, 45, 68, 80, 85, 88, 108; sel9 low bytes
asserted byte-identical to the H body `1dffd7…0d080f`, tones
[5,5,2,3,2,0,0,5,4]). Anchors asserted in-script: header 39;
s bytes `5b 89 0b 29 2b a1 ab d9 b1` all odd; H decompresses
from `03||body` with odd y; R even-y with `x = r`; Q round-trips
the target pubkey; hash160 matches `data/puzzle.json`; synthetic
c-role control at c0 = 7 (7·R, its inverse recovering R, and
−7·R = −(7·R)); `R != Q` and `-R != Q`. Conditional on the
transcription, as in seats 021/023.

| Family | Construction (core grid of the cited seat) | Generated |
|---|---|---:|
| `sel9_streams` | 021 streams: 4 orders (asc/desc/s/rev-s) × 6 encodings (low-all, low-base, UTF-8, UTF-16BE/LE, cp 3-byte BE) × 5 reductions (whole BE/LE, tile-32 BE/LE, reversed tile BE) | 120 |
| `sel9_body_ops` | 021 rotations/body-ops on H body: 32 byte rotations × BE/LE, 255 bit rotations, 256 XOR constants, `a·body`/`a^-1·body`/`a·body+b` (a = 2..32, b ∈ {±1, ±s}), 12 specials (inverse, square, negation, ±/XOR s, r, Qx) | 773 |
| `sel9_chunk_perms` | 021 structured chunk perms: 2 orders × 128 perms (9 rotations, 9 reflections, 36 swaps, 72 relocations, 2 deinterleaves) × 2 readings (concat BE, per-chunk-reversed BE) | 512 |
| `sel9_weighted` | 021 folds/weighted: 4 per-glyph values × 6 weightings × sum/XOR × 2 orders (96) + polynomial folds, 2 streams × 5 bases × 2 directions × 2 orders (40) | 136 |
| `arm_fold` | 023 fold-permuted: 9 arm-A streams (base/last/mid/high/tone/second/cp-count 128 B, all-low/all-mid) × 6 perms × 3 fold ops (xor/add/alt-sub) × 2 endian | 324 |
| `arm_stride` | 023 stride32 reduced: 4 streams × 2 directions × strides {2,3,4,7,9} × 11 starts (0, 1, sel9 arm indices) × 2 endian | 880 |
| `arm_sel9_anchored` | 023 sel9-anchored: 9 anchors × 3 placements × 6 block perms × 2 variants (base/tone) × 2 endian | 648 |
| `arm_weighted_poly` | 023 weighted-fold (5 streams × 2 dir × 4 weightings × 2 folds × 2 endian = 160) + polynomial scalars (9 × 2 × 3 multipliers × add/xor = 108) | 268 |
| `arm_bit_tone` | 023 bit-planes (8 features × MSB/LSB pack × 3 readings = 48) + tone-nibble pack (3 transforms × 2 orders × 3 halves ops × 2 endian = 36) | 84 |
| `h_point` | 051 core: 102 points (H, i·H i = 2..48, H±Q, H±R_even, H±R_odd, a·H+b·Q+c·R for a ∈ {16,64}, b,c ∈ −2..2 excl. pure) × 12 transforms (x, y, x±y, x·y, y/x, x/y, 1/x, 1/y, x⊕y, byte-reversed x/y) + 4 prefix readings of the body | 1,228 |
| `sig_derived` | Seeds {s, r, hash160, Qx, Hy, body, s-tiled, r-reversed}: ×a (a = 1..16), ×a^-1 (a = 2..16), +b (b ∈ {±1, ±s, ±r, ±hash160}), XOR pads {s-tiled, r, hash160-tiled, Qx} (344); selectors: s/r/hash160 bytes as positions (3 modes) picking first/last low bytes, tile/reversed readings (36) | 380 |
| `sel9_gaps_lengths` | 13 sequences (positions, s-order, gaps, wrap/ends gaps, arm indices, chunk lengths asc/s, tones asc/s, arm gaps, s diffs) × 12 readings (tile BE/LE/rev, sum, weighted sums, poly-31/257, decimal, product, fold, zero-pad) = 156; gap-step picks (9 anchors × 8 gaps × 2 dir × 2 endian = 288); length-step picks (9 × 9 lengths × 2 dir = 162) | 606 |
| **Total** | | **5,959** |

Expansion: `{v, v^-1, -v}` per unique base candidate,
deduplicated globally; expanded generated = 3 × unique_base,
unique_expanded ≤ 17,877 by construction (asserted ≤ 20,000),
one `mul_jac` vs R per expanded unique — inside the ~60 s seat
budget by the seat 013/064 precedent (~12–18k unique muls).
Deliberately not re-covered: full 9! chunk perms (021's stated
exclusion), arm-B / A⊕B assemblies (023's exclusion), H
multiples beyond 48 and the full 33-transform closure (051),
hash-of-stream readings (author: "no hashing"), and the k/d
roles (already dead for these forms).

## Verdict (CI-pending)

Expected: `anchor_ok=True`, `generated=5959`, `hits=0`, exit 0.
That closes the c role — including `c^-1` and `-c` — for the
core grids above, conditional on seat 002's transcription: the
ratio reading does not revive sel9 transforms, arm-A assemblies,
H coordinate scalars, s/r/hash160-derived scalars, or sel9
gaps/lengths at author-plausible bounds. It does not touch
c-role forms outside these grids (full 9!, arm-B combinations,
wider H closures, error-neighbourhood glyphs), nor the separate
question of whether "This is a hint." endorses the c-ratio at
all (seat 091 inference, not author-confirmed).

If CI prints `HIT`: report seat + family to the coordinator
privately; do not print or commit the scalar or its derivation.
A c-hit gives `d = c·k` only once `k` (or exact `z`) is known,
but `c` alone plus the signature algebra is a breakthrough
either way.

## Next

1. If hits = 0: the c-role revival hypothesis is dead at the
   same bounds where k/d died; do not widen these grids in the
   c role without a new author hint — remaining live forks stay
   the meta-clue three step-clues (seat 091), exact signed bytes
   z, and transcription ground truth.
2. If a sibling seat wants one more c-role slice, the only
   structurally distinct leftovers are arm-B/A⊕B assemblies and
   sel9 error-neighbourhood glyphs in the c role, in that order.
3. Ask-the-author pack: whether "This is a hint." endorses
   `c = d/k` remains the cheapest disambiguation (seat 091).
