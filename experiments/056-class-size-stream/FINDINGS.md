# Seat 056 — Equivalence class-size stream (Batch 06)

Status: **designed, CI-pending.** No local execution was performed
(CI-only law). Generated counts below are exact by construction;
the unique count, actual class counts and hits become final only
when CI prints them on the integrating commit. A hit prints `HIT`
plus family and count only — never the scalar, never a WIF.

## Hypothesis

Seat 050's Batch 06 ranking, item 6: read the size of each row's
equivalence class as a byte stream. Seat 018 read class-id
streams — first-appearance ids, sorted ids, occurrence index,
tone rank, class-major permutation — for the full-equivalence
(153-class) and base+gender-neutral (129-class) normalizations,
and that channel is dead. Class size is a different statistic:
it is invariant under any relabelling of classes, it depends
only on how the 256 glyphs partition, and it is exactly the
kind of quantity a "proof-of-equivalence" construction would
expose if the partition itself carried data. Honest overlap:
seat 018 did carry `size` as one secondary stream among many
for the two main normalizations, at coarse window steps (every
8 offsets, reversed every 32, BE with LE only on a few
assemblies). This seat makes size the primary channel:
exhaustive windows, both endiannesses everywhere, two extra
normalizations, three companion streams, sel9 tiling and
folding. If the partition encodes the scalar, size / size−1 /
occurrence / remaining in some order should assemble into `k`
(checked z-free via `x(k·G) mod n == r`) or directly into `d`,
without hashing (author: "no hashing").

## Method

- Data: `experiments/002-emoji-transcription/transcription.csv`
  (`codepoints_hex` column; community claim, tones read through
  grayscale, author put recoloring at ~97%). Asserts cover rows
  (256, indices 1..256), arms (alternating A/B, 128 each) and
  the H anchor (sel9 low-byte body byte-for-byte, H on-curve)
  only. Actual class counts are printed, not asserted, so any
  drift between the CSV and the prior seats' 153/129 shows in
  the log instead of failing the run.
- Normalizations (documented seat 005 / 018 definitions,
  reimplemented in `run.py`):
  - `full` — strip skin tones; strip variation selectors
    (VS15/VS16); strip gender signs with a preceding ZWJ and
    person-map gendered/aged bases to neutral; strip hair
    components and the facing-right component, each with a
    preceding ZWJ; ZWJ role structure otherwise kept.
    Prior seats: **153 classes**.
  - `base_gender` — first codepoint only, person-mapped.
    Prior seats: **129 classes**.
  - `tone_only` — strip skin tones only, everything else kept.
  - `base_only` — first codepoint only, no person map.
  Per normalization CI prints distinct count, max class size,
  singleton count, mean size, the full size distribution, and
  the sel9 rows' size / occurrence / remaining values.
- Streams: per normalization, four 256-byte streams in
  transcription order — `size` (class size per row), `size_m1`
  (size − 1), `occ` (0-based occurrence index of the row
  within its class), `remaining` (members after this row,
  size − 1 − occ). 16 streams total.
- Assemblies per stream:
  - `window` — every contiguous 32-byte window over full order
    (225), arm A (97), arm B (97) and reversed full order
    (225), each read big-endian and little-endian.
  - `sel9_tiled` — stream bytes at the 9 sel9 positions
    (ascending, s-order, and both reversed), the 9-byte
    sequence tiled to 32 bytes, BE and LE.
  - `fold` — fold to 32 bytes (byte j combines `stream[j::32]`)
    by XOR and by sum mod 256, over full / arm A / arm B,
    BE and LE.
- Every unique scalar (deduped mod n) gets one `mul_jac`,
  checked as `d` (compressed point vs target pubkey) and as
  `k` (`x mod n == r`, z-free). On an r match, `d` is derived
  via `d = r⁻¹(sk − z)` with `z` from `oracle.SIGNED_TEXT`
  (exact byte layout unproven, labelled in code) and checked;
  `K_MATCH` prints family and count only.

## Counts

Exact by construction (CI prints generated / unique / muls /
k_matches / hits and per-family generated / unique_new):

| Family | Construction | Generated |
|---|---|---|
| `window` | 16 streams × 644 windows × BE/LE | 20,608 |
| `sel9_tiled` | 16 streams × 4 selections × BE/LE | 128 |
| `fold` | 16 streams × 3 parts × 2 modes × BE/LE | 192 |
| **Total** | | **20,928** |

Unique ≤ generated; oracle muls = unique (+1 per k-match for
the derived-`d` check). Dedup is expected to cut hard:
little-endian full-order windows coincide with big-endian
reversed-order windows, size streams use a tiny byte alphabet,
and the four normalizations' partitions overlap. Precedent for
the time bound: seat 013 ran 11,724 unique muls and seat 034
26,964 unique inside the seat limit, so this family is well
inside ~45 s even if dedup disappoints. Elapsed time is
printed by CI.

Class census (fill from CI `norm=` lines on green; the first
two rows are the prior seats' values, to be confirmed against
the printed actuals):

| Norm | Distinct | Max size | Singletons | Size distribution |
|---|---|---|---|---|
| `full` | 153 expected, CI actual | CI | CI | CI |
| `base_gender` | 129 expected, CI actual | CI | CI | CI |
| `tone_only` | CI | CI | CI | CI |
| `base_only` | CI | CI | CI | CI |

## Verdict

Pending CI. No hit is claimed here; expected `hits=0`,
`k_matches=0`, exit 0, conditional on the transcription. A
negative closes the per-row class-size reading at exhaustive
window coverage for these four normalizations and four
companion quantities — a stronger statement than seat 018's
coarse secondary-stream touch — but only that. Named residuals
a negative does **not** cover: cyclic wrap-around windows;
1-based occurrence index and inclusive remaining count (the
+1 shifts of `occ` / `remaining`); combinations such as
size XOR occ or size packed with occ; class size computed
within one arm only; the size sequence in class-id order
rather than per-row order; other normalizations (e.g.
role-only, ZWJ-component multisets from seat 005's census).

## Next step

1. Coordinator: run CI, paste the four `norm=` census lines,
   per-family counts and the final
   `generated / unique / oracle_muls / k_matches / hits` line
   into the tables above. If printed distinct counts differ
   from 153 / 129, that drift is itself the finding — the CSV
   or the normalization port disagrees with seats 005/018 and
   every equivalence-channel death needs re-reading.
2. If negative as expected, record class-size-alone as dead
   alongside class-id (018) in the dead list; the partition
   statistics channel is then closed at per-row granularity
   and remaining equivalence ideas must name a new statistic,
   not a new window step.
3. Only if a future seat needs it: the cheapest residuals are
   the +1 shifts and arm-restricted class sizes, both small
   counted families in the same harness.
