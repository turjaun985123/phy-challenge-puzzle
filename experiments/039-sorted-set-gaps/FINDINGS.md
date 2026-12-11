# Seat 039 — Sorted-set gap channel

Status: **designed, CI-pending.** No local execution was performed
(CI-only law). Census numbers, generated/unique counts and hits are
printed by `run.py` on the integrating commit; verdicts become final
only when CI prints them. A real hit prints `HIT` + count only —
never the scalar, never its construction label. This is Batch 04
item 9 from seat 030's ranking.

## Hypothesis

Every stream seat so far read glyphs in draw order or arm order
(contiguous windows dead: 013/014/017/018; strided/arm-A/sel9 forms
dead: 021–023/026/027). Nobody has read the *sorted set* — what the
author chose to include. If `k` (fixed first, `d` solved for;
seats 001/010/020) was assembled from the inclusion pattern itself,
the successive gaps between distinct base codepoints, or the
presence/exclusion bitset over the spanned codepoint range, are
candidate exact forms. The channel is tone-robust (base identity
only, no skin tone, no modifier), matching the tone–grey null
(seat 016) and the "precise normalization" hint: sorting distinct
bases *is* a normalization. It also gives the 247 non-selected
glyphs a role under "no useless information" without needing their
order.

Base = first codepoint of the reconstructed sequence (seat 005
`base_only`), plus the gender-neutral variant mapping U+1F468/U+1F469
onto U+1F9D1 (seat 005 `base_gender_neutral`, whose CI class count
was 129 per ANALYSIS.md — this seat's `full_gn` census must reproduce
that number; it is printed, not asserted).

## Method

`run.py` (deterministic, pure stdlib, no network) loads
`experiments/002-emoji-transcription/transcription.csv` and tests
eight counted families; every unique scalar gets one `mul_jac`,
checked as `k` (`x mod n == r`, z-free) and as `d`
(compress == target pubkey `02425afd…6650eb`).

Sorted sets (12): full / arm A / arm B / sel9 / complement-247 raw,
full / arm A / arm B gender-neutral, and arm set algebra
(intersection, A-only, B-only, symmetric difference). Per set a
census line is printed: distinct count, rows, min/max base, span,
gap min/max/mean/median, gap = 1 count, intra-block / BMP / astral
gap counts, multiplicity histogram, gap-size histogram, top-5 gaps
with endpoints. Census is printed, never asserted.

| Family | Construction |
|---|---|
| `gaps_byte` | Gap sequences (gaps, gaps−1, intra-block gaps and −1, BMP gaps, astral gaps, multiplicities) as byte streams: mod-256 both directions, saturated forward; first/last/tiled 32 bytes and whole-stream integer, both endiannesses |
| `gaps_baseint` | Same sequences folded as base-64/256/257 digits, both directions; weighted sum, sum of squares, product of the full gap sequence |
| `gaps_packed` | Same sequences bit-packed at widths 6/8/12/17 (forward MSB+LSB, reversed MSB; first/last 32 + whole integer, big-endian); threshold bitstreams (gap = 1, odd, > median, ≤ 8, and complements) at width 1 |
| `sorted_bases` | Sorted bases: low-byte and second-byte streams; offsets packed 17-bit, codepoints packed 21-bit; base-2^17 / base-2^21 folds |
| `bitset_span` | Presence and exclusion bitsets over the spanned range in non-overlapping 32-byte blocks. Full set: MSB- and LSB-first, presence both endiannesses. Arms (own span and full span) and gender-neutral full: MSB-first blocks |
| `bitset_windows` | Full-set MSB presence bitset: half-block-shifted 32-byte windows, plus windows starting/ending at each present codepoint's byte, both endiannesses |
| `block_ranges` | Inclusion/exclusion vs 25 standard emoji Unicode block ranges (General Punctuation … Symbols and Pictographs Extended-A), for full and gender-neutral sets: per-block presence/exclusion bitsets (stream forms + 32-byte blocks), per-block gap byte/base/packed forms, end gaps to block bounds, concatenated block-union presence/exclusion bitsets (MSB/LSB, blocks), missing- and present-codepoint low/second-byte streams and blocks over the union |
| `block_counts_runs` | Per-block inclusion counts and exclusion counts as byte/base-16/64/256/packed sequences; run lengths of the block-union presence bitstream as byte/base/packed sequences |

Block census is printed per block (size, present, missing, density)
plus bases falling outside every listed block (codepoints listed).
Asserts cover only proven invariants (256 rows, contiguous indices,
arm parity, header 39, s bytes all odd and distinct, sel9 low bytes
== H body byte-for-byte, H on-curve, `mul_jac(1)` == generator) and
mathematical identities (gap sum == span, bitset popcount ==
distinct count inside the span/block, block census partitions the
distinct set).

Known structural caveat, stated up front: the spanned range crosses
the BMP→astral desert, so the full-span bitset is mostly empty and
one gap is enormous; that is exactly why the intra-block / per-plane
gap subsequences and the block-union bitset (desert removed) are
tested alongside the raw span forms. Exclusion blocks over the
desert are near-constant and deduplicate heavily.

## Counts

Exact generated / unique / oracle-muls / hits and per-family unique
counts are printed by CI (`family … unique=…`,
`generated=… unique=… oracle_muls=… hits=…`, `elapsed_s=…`); they
are not claimed here. By construction the unique count is designed
to stay in the same budget class as seat 013's 11,724-mul run
(packed forms use light first/last/whole readings; gender-neutral
variant is restricted to full/arms for the sorted-set families).
Keyword-kwarg trap grep (`pass=`, `from=`, `class=`, `global=`,
`import=`, `return=`): clean. No f-strings in `run.py`.

## Verdict (CI-pending)

Expected: `hits=0`, exit 0. That would close the sorted-set exact
forms above — gaps, presence/exclusion bitsets, block inclusion —
conditional on the community transcription's base identities
(tones do not enter this seat at all, so the 97%-recoloring caveat
applies only through glyph identity, not tone). The printed census
is itself a deliverable either way: distinct-base counts per arm,
arm overlap, gap histogram and block densities are the numbers any
future inclusion-pattern theory must match. If CI instead prints
`HIT`, report seat 039 + count to the coordinator privately;
nothing else goes in the log or this file.

## Next step

1. Coordinator: paste the CI census lines (`census set=…`,
   `arm_overlap`, `block_census`, `bitset set=…`) and the
   generated/unique/hits line into this file; check `full_gn`
   distinct == 129 against seat 005.
2. If negative but the census shows a clean number (distinct count,
   arm overlap, or a block density near a simple fraction), that
   number — not another assembly — is the lead: test it as a
   structural constraint on the author's sampling pool (seat 020/030
   rejection model) before grinding more forms.
3. Untested residue if this closes negative: little-endian packed
   gap forms, presence bitsets over the union of *occupied* blocks
   only, and gap sequences of all distinct codepoints (not just
   bases) — each is a small counted follow-up, not a re-run.
