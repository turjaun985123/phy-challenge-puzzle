# Seat 061 — Exact Age and exact CLDR streams (Batch 07)

Status: **designed, CI-pending.** No local execution of `run.py` was
performed (CI-only law); the data table was derived by reading the
official Unicode files named below. Counts are exact by construction
and asserted in `run.py`; verdicts become final only when CI prints
them on the integrating commit. A hit prints `HIT` plus family only —
never the scalar, never a WIF.

## Hypothesis

Seat 060's Batch 07 ranking #1, closing seat 044's named gap: 044
read metadata *proxies* (reconstructed version eras, keyword CLDR
groups, within-set rank) and recorded exact-Age and exact-CLDR
channels as untested. An author generating the spiral from an emoji
table had each glyph's exact Unicode Age, exact CLDR group/subgroup
and true CLDR rank (among all emoji, not just this set) in hand, and
may have read `k` (or `d`) off one of those channels. This survives
the dead list because the dead channels are different data
(codepoint low bytes 013, RGI UTF streams 017, class ids 018, 044
proxies).

## Table provenance and limits (read before trusting a negative)

| Table | Source | Coverage / limit |
|---|---|---|
| Age per codepoint | `DerivedAge-15.1.0.txt`, Unicode 15.1.0, dated 2023-07-28, sha256 `04e16379…757256` (full hash in `data.tsv` header), embedded in `run.py` | All 178 distinct codepoints except U+1FAEA, supplemented **17.0** (distorted face, Emoji 17.0, verified in the 17.0 emoji-test). Age is version-stable — a codepoint's Age never changes in later Unicode versions — so Age channels are **exact unconditionally**. |
| CLDR group/subgroup, rank, status, E-version | `emoji-test.txt` Version **15.1**, dated 2023-06-05, sha256 `d876ee24…37ed9`, derived into `data.tsv` | 251/256 sequences present: 249 fully-qualified, 2 unqualified (rows 129, 141). Group/subgroup ids are order-of-first-appearance in that file (10 groups, 101 subgroups). `rank_all` = position among all 5034 data lines; `rank_fq` = position among 3773 fully-qualified lines (0 if not fully-qualified). E-version is the file's own `E<version>` tag per sequence. |
| Post-15.1 rows 9, 52, 196, 232, 244 | `emoji-test.txt` Version **17.0**, dated 2025-08-04 (`unicode.org/Public/17.0.0/emoji/emoji-test.txt`), checked 2026-12-11 | Rows 196 (ballet dancer, light tone) and 232 (distorted face) are fully-qualified E17.0 there; group/subgroup/E-version supplemented. Rows 9/52/244 **as transcribed** (trailing `200D 1F430`) are **not RGI in 17.0** — the nearest RGI bunny-ears pair sequences drop that tail (verified for row 9's tone pair; 52/244 follow the same men/women pattern). This matches their `pair-sequence-reconstructed-unverified` transcription notes and is a concrete suspect for seat 062/059-style adjudication. |
| Ranks of the five post-15.1 rows | — | **Unknown, encoded 0, never faked.** Exact 17.0 ranks for all 256 were not obtainable in-seat (the 17.0 file is ~11k lines with no local copy; only the five supplement rows were checked against it). A negative kills the **15.1-table** rank/group channels plus supplemented group/E-version/Age; it does not kill a 16.0/17.0/18.0 rank table, whose ranks shift by later insertions. That residual is stated, not hidden. |

Why 15.1 and not the puzzle-era 17.0: the only official tables
available locally in-seat are 15.1; inventing 17.0 ranks from memory
would be faking. Age and E-version/group for the supplement rows are
exact regardless; only CLDR *rank* is version-conditional.

## Method

10 one-byte-per-glyph channels (`age_base_x10`, `age_base_major`,
`age_max_x10`, `e_version_x10`, `group_id`, `subgroup_id`,
`rank_all_lo/hi`, `rank_fq_lo/hi`) over the seat 002 transcription
(full order, arm A, arm B), plus per-codepoint Age streams (815
codepoints full / 416 A / 399 B) and a 2-byte big-endian `rank_fq`
stream. Every unique candidate gets one `mul_jac`, checked as `k`
(`x(kG) mod n == r`, z-free) and as `d` (compressed point vs target
pubkey). Global dedup by scalar value; zero values skipped.

| Family | Construction | Generated |
|---|---|---:|
| `chan_window` | 10 channels × every 32-byte window over full (225) + arm A (97) + arm B (97) | 4,190 |
| `chan_window_rev` | reversed full order, 4 key channels × 225 | 900 |
| `interleaved` | glyph-aligned tuples: 4 width-2 pairs × 241 + 1 width-4 (`group, subgroup, rank_fq_hi, rank_fq_lo`) × 249 | 1,213 |
| `sorted_lowbyte` | sort glyphs by age / E-version / `rank_fq` / `rank_all` / (group, subgroup, rank), read base low bytes, 5 × 225 | 1,125 |
| `whole_fold` | per channel: whole-stream integer mod n + XOR fold to 32, over full/arm A/arm B: 10 × 6 | 60 |
| `sel9` | sel9 exact forms tiled to 32, ascending + s-order: (10 channels + 4 pairs + 1 quad) × 2 | 30 |
| `percp_age` | per-codepoint Age x10 windows full/A/B (784+385+368) + Age-major full (784) + sel9 tiled (4) | 2,325 |
| `rank16_window` | `rank_fq` as 2-byte BE stream, all-start windows: full 481 + arm A 225 + arm B 225 | 931 |
| **Total** | asserted in code; unique ≤ generated, oracle muls = unique | **10,774** |

Controls asserted only on proven invariants: header 39, sel9 =
[11, 41, 43, 91, 137, 161, 171, 177, 217], sel9 low bytes == H body.
CI prints row/arm counts, the status×source census, per-channel
distinct/min/max, and Age-table size / missing-lookup count, so table
behaviour on the real transcription is auditable from the log alone.
Expected: `hits=0`, exit 0, inside the 45 s seat budget (≤10,774
Jacobian muls before dedup; seat 013 ran ~10.7k). No f-strings, no
base64, keyword-kwarg trap grep over `run.py`: clean (trap literals
deliberately not reproduced here).

## Verdict

Pending CI. A negative closes, conditional on the transcription:
exact-Age byte streams (per-glyph and per-codepoint, windows,
interleaved, sorted, whole/fold, sel9) **unconditionally on table
version**, and exact CLDR group/subgroup/E-version plus true
15.1-table rank streams (lo/hi, 2-byte BE, sorted-by-rank order) —
with the five post-15.1 ranks encoded 0 and the 16.0+ rank-table
residual explicitly open.

## Next step

1. Coordinator: run CI; paste `anchor_ok`, census, channel stats and
   family counts here. If `age_missing_lookups` > 0, the embedded
   Age table has a typo — fix before reading Age channels as exact.
2. Rows 9/52/244: the transcription's trailing `200D 1F430` is not
   RGI in Emoji 17.0. Any seat re-running exact forms should also try
   the tail-dropped RGI sequences; seat 062's cross-check should
   adjudicate these three rows specifically.
3. If a coordinator later supplies emoji-test 17.0 (or 18.0) as repo
   data, re-derive `data.tsv` ranks from it and re-run unchanged —
   that is the only residual this seat leaves in the exact-CLDR lane.
