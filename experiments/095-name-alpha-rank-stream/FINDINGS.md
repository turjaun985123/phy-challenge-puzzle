# Seat 095 — Emoji name alphabetical rank stream

Status: **designed, CI-pending.** No local execution was performed
(CI-only law). Counts below are exact by construction; distinct-key
counts, correlations and the verdict become final only when CI prints
them on the integrating commit. A hit prints `HIT` + family + role
only — never the scalar, never a WIF. Puzzle state entering this
seat: unsolved, hits 0 across all prior seats.

## Hypothesis

The author encoded `k` (or `d`) as a byte stream of **alphabetical
ranks of the emoji names** — each row contributes one byte, its
name's position when the 256 names are sorted. This is a no-hashing
encoding a solver can reconstruct from the image plus a name table,
and it is the natural scalar shadow of the one weak ordering signal
on record: seat 066 found `name_alpha` the largest order correlation
at rho = 0.2074 (≈3 sd, weak signal), while rejecting ordered-slice
/ sorted-table / library-order generation. If any alphabetical
structure survived into the construction, the rank stream is where a
scalar would sit.

Distinguished from the two neighbouring dead channels:

- **Seat 066** tested rank *transforms* under six orderings
  (adjacent delta, rank xor draw index, rank ± draw index) and used
  plain rank only as a correlation statistic. It did not test plain
  rank bytes as windows, ranks within arm, base-name ranks, dense
  ranks, or the inverse permutation. (Its delta windows overlap
  this seat's full-name delta family; the overlap is deliberate
  re-coverage at stride 8, and dedupe counts it.)
- **Seat 055** tested dictionary ids of name *tokens* (word
  identity). A token id depends on a single word; a name rank
  depends on the whole name's position among all 256 names. Neither
  stream is a function of the other.

## Method

`run.py` (deterministic, pure stdlib) reads
`experiments/002-emoji-transcription/transcription.csv` (name, arm,
codepoints columns, sorted by index) and `tools/oracle.py`
(`mul_jac` / `compress` / `decompress` / `decode_signature`).

**Name keys** (lowercased; 4 variants, distinct-key counts printed):

1. `full` — the name as transcribed.
2. `base` — tone suffix stripped at the first `:` (`man judge`).
3. `base_nogender` — base with gender tokens removed
   (`man woman men women person people persons male female boy girl`).
4. `lastword` — sorted by last alpha token, then full name.

**Core streams per variant** (256 bytes, draw order unless noted;
permutation ranks break ties by draw index):

- `global` — rank among all 256 names, 0..255.
- `armrank` — rank within the row's own arm, 0..127.
- `armscaled` — `armrank * 2 + arm bit` (A=0, B=1), 0..255.
- `inverse` — sorted-order position permutation inverse: byte at
  position p is the draw index of the row holding rank p.

**Extra cores** (once, not per variant): `dense-full` and
`dense-base` (tie-sharing dense rank of full / base name, mod 256),
`dense-base-scaled` (dense base rank scaled to 0..255),
`within-base-pos` (position of the row inside its base-name group,
ordered by full name). Base-group count and largest group printed.

**Transforms** on every core: `plain`, `plus1` (mod 256), `delta`
(adjacent difference mod 256, wrap), `xoradj` (adjacent xor, wrap),
`complement` (255 − x).

**Readings:**

- Full streams: 32-byte windows at stride 8 (offsets 0..224,
  includes first/centre/end), BE and LE; plus xor-fold and add-fold
  of the whole 256 bytes to 32.
- Arm substreams: `global` and `armrank` restricted to arm A / arm B
  (128 bytes), `plain` and `delta`, windows at stride 4, BE/LE.
- Reversed plain `global` and `inverse` per variant, windowed as
  full streams.
- Codepoint low bytes read in name-sorted order per variant (the
  permutation applied to the proven low-byte alphabet), windowed.
- Sel9 assemblies first: the 9 rows selected by the significant `s`
  bytes as 1-based positions, their core bytes in s order, ascending
  order and reversed s order, tiled / zero-padded right / zero-padded
  left to 32 bytes, BE/LE — for all 20 plain cores (16 variant cores
  + 4 extras).

**Checking:** every unique scalar is checked once with `mul_jac` as
both `k` (`x mod n == r`, z-free) and `d` (compressed point equals
target pubkey). Duplicates across families are counted, not
rechecked. Per-variant Spearman-equivalent rho (Pearson of draw
index vs rank) is printed, so seat 066's 0.2074 is re-measured for
the `full` key and extended to the other three keys; no value is
asserted.

**Controls asserted** (proven anchors only): 256 rows; arms 128/128;
sel9 positions exactly {11, 41, 43, 91, 137, 161, 171, 177, 217};
H body (sel9 codepoint low bytes, ascending) length 32 and on-curve
with prefix 03; `mul_jac(1) == G`. Distinct-name / distinct-base /
group counts are printed, not asserted.

## Counts (exact by construction; CI prints unique/hits)

| Family | Generated |
|---|---:|
| Sel9: 20 cores × 3 orders × 3 forms × 2 endians | 360 |
| Full streams: 112 streams × (29 windows + 2 folds) × 2 endians | 6,944 |
| Arm substreams: 32 streams × 25 windows × 2 endians | 1,600 |
| **Total generated** | **8,904** |

Full-stream census: 4 variants × (4 cores × 5 transforms + 2 reversed
+ 1 sorted-lowbyte) = 92, plus 4 extra cores × 5 transforms = 20,
total 112. Arm streams: 4 variants × 2 cores × 2 arms × 2 transforms
= 32. Unique ≤ 8,904, so scalar multiplications (unique + 1 control)
are **≤ 8,905 by construction** — inside the 45 s budget (seat 013
ran ~11.7k Jacobian muls). CI prints generated / unique / duplicates
/ invalid / muls / hits.

## Verdict

CI-pending. If CI prints `hits 0`, the name alphabetical rank stream
family — plain/plus1/delta/xor/complement transforms of global,
within-arm, arm-scaled, inverse-permutation, dense and base-name
ranks under four name keys, over full/arm/reversed/sorted readings,
strided windows BE/LE, folds and sel9 assemblies — is dead as both
`k` and `d`, conditional on transcription fidelity. Combined with
seat 066, that would read the rho = 0.2074 signal as generation
residue (partial alphabetical dealing in list construction) rather
than a scalar channel, and close name-derived encodings alongside
initials (009), lengths (040) and token ids (055). If CI prints a
`HIT`, the family + role line identifies the exact construction; the
scalar is never printed (repo law).

## Next

- **Global name rank**: rank of each name in the full Unicode/CLDR
  emoji name list (thousands of entries, >1 byte per row; packed
  12-bit or rank mod 256) — the external-table analogue, mirroring
  seat 055's global-dictionary gap.
- **Full sliding windows** (stride 1) on the single most plausible
  stream (`full/global/plain`, BE) if stride-8 coverage is judged
  too thin; seat 066's delta coverage was already stride 1.
- **Rank bit-planes / nibble packing**: high/low nibbles of ranks
  packed pairwise, bridging toward seat 038's dead permutation-rank
  (Lehmer) family from the byte side.
- **CLDR collation rank**: locale-aware collation instead of codepoint
  alphabetical order (tone suffixes are primary-ignorable in CLDR
  collation, per seat 066's sources) — needs a collation table
  supplied in-seat.
