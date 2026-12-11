# Seat 033 (Batch 04) — Second-channel d/z hunt (pipeline P6)

Status: **designed, CI-pending.** No local execution was performed (law);
syntax was checked by parse + keyword-kwarg grep only. Counts below are
exact by construction or stated as bounds; the verdict becomes final
only when CI prints it on the integrated commit. A hit prints `HIT` +
role counts only — never a scalar, never a construction label.

## Hypothesis

Seat 030's z fork: exact signed bytes are unrecovered after >54k
layout/digest/word-level variants (006/011/012/025), yet under the
proven k-first construction (001/010) a found `k` yields the prize key
only through `d = r^-1 (s·k − z) mod n`, which needs exact `z`. The
author validated the puzzle end-to-end, so either exact `z` is
recoverable from the post in an untried form, or the image/text carries
a **second channel** (pipeline P6). This seat tests the three coherent
second-channel readings over one counted pool:

1. **Direct `d`** — a complement / mirror / arm-B / sel9 assembly *is*
   the prize key, bypassing `z` entirely.
2. **`z` substitute** — an assembly *is* the exact `z` scalar (the
   digest value embedded in the image, so the solver never needs the
   text layout), crossed with leading `k` candidates in
   `d = r^-1 (s·k_cand − z_cand)`.
3. **Split-share pair** — a pair `(k', z')` with
   `r^-1 (s·k' − z') = d` even though `k'` is not the nonce. The pair
   test covers this automatically; it is indistinguishable from
   reading 2 by the check alone.

## The z-fork logic (why these are the only coherent forms)

- A `z` substitute can only work if it equals the true signed-message
  digest value mod `n`: the published signature verifies against that
  digest and no other, so a `d` solved from any other `z` would not
  match the funded pubkey under a verifying signature. Reading 2 is
  therefore "the digest value is embedded", not "a different `z`
  convention".
- Symmetrically, there is no construction where the author fixed `d`
  and `k` from the image, chose tiny `s`, and let `z = s·k − r·d` fall
  out, unless a text with that digest exists — a double-SHA256
  preimage (001, H3/H6, refuted as a route). So a second channel must
  carry `d`, the digest value, or a split-share pair.
- A pair hit is a **joint** hypothesis: both halves right (or a
  split-share pair). A pair negative does not separate which half was
  wrong, and does not touch a `k` outside the bounded leading set or a
  `z` assembly outside the pool below. The direct-`d` and `k`-role
  checks are the separable halves.

## Method (`run.py`, deterministic, pure stdlib, no network)

- Source: `../002-emoji-transcription/transcription.csv` (256 rows,
  arms alternating, asserted). Conditional on transcription fidelity,
  tones included, like every exact-form seat.
- **Image pool:** 18 subsets × 11 channels × 12 reductions = **2,376
  generated** scalars, deduplicated by value.
  - Subsets: sel9 (sorted, s-order), mirror ±1 of sel9 (sorted,
    s-order — all arm B, asserted), arm B and reversed, complement 247
    and reversed, complement-arm-A (119) and reversed, arm A and
    reversed, full 256 and reversed, sel9/mirror interleaved,
    sel9+mirror concatenated.
  - Channels: codepoint low bytes (all / first / last — `low_all` is
    the proven seat-003 encoding), UTF-8, UTF-16LE, high bytes
    (bits 8–15, 16–23), 3-byte big-endian codepoints, codepoint-count,
    skin-tone index, position byte.
  - Reductions: whole-stream BE/LE mod `n`, first/last 32 bytes
    (tiled if short) BE/LE, XOR-fold and sum-fold of 32-byte blocks,
    byte-complement / nibble-swap / bit-reverse of the tiled head,
    negated whole-stream, position-weighted byte sum. Zero is kept in
    the pool: invalid as `d`/`k`, valid as a `z` substitute.
- **Text/algebraic pool:** **79 generated** scalars added to the same
  pool — `message_z` of the 5 documented layout variants, of each of
  the 11 segments, of abstract / headline / PGP-`.\n` forms (4); raw
  BE/LE integer, single/double SHA-256 and single prefixed hash of
  full text / abstract / headline (15); word-length streams (6);
  8 published phrases × BE/LE/tiled (24); algebraic scalars
  `0, 1, ±s, ±r, target-x, H-x` and prime-`z` ±/xor H-x and mirror-tile
  combinations (14).
- **Leading `k` set (bounded):** proven-encoding assemblies only —
  8 subsets (sel9 sorted/s-order, mirror ±1 sorted, arm A, arm B,
  complement 247, full 256) × 3 channels (`low_all`, `low_first`,
  `utf8_all`) × 4 reductions (`whole_be`, `whole_le`, `first32_be`,
  `fold_xor_be`) = **96 generated**, plus **16 explicit extras**
  (`s`, `r`, H-x and negation, H±s, H xor s-tile / mirror tiles /
  gaps-tile, mirror tiles, s-tile, gaps-tile, sel9-positions-tile,
  mirror-plus xor mirror-minus). `k_unique ≤ 112`, asserted ≤ 128.
- **Checks:** one `mul_jac` per unique pool scalar serves the direct-`d`
  check (`compress == target`) and is reused as `z_cand·G` for every
  pair in its column. Two `mul_jac` per `k` candidate give `k·G` (z-free
  nonce check `x mod n == r`) and `s·(k·G)`. Each pair is then one
  Jacobian addition: derived `d` hits iff
  `s·(k_cand·G) − z_cand·G == r·Q` (equivalent to
  `r^-1 (s·k_cand − z_cand)·G == Q` since `r` is invertible mod `n`),
  compared in Jacobian form against precomputed `r·Q` — no per-pair
  inversion, no derived scalar materialised.
- **Controls asserted in-code:** header 39; `s` bytes all odd, distinct,
  sel positions `[11, 41, 43, 91, 137, 161, 171, 177, 217]`; sel9 low
  bytes == H body byte-for-byte; arm counts 128/128; complement 247;
  mirror subsets all arm B; `mul_jac(1)` compresses to the generator;
  and a **synthetic planted pair** — the pair checker must accept the
  exact `(k0, z0)` deriving a synthetic `d0`, reject `k0+1` and `z0+1`
  shifts, and accept the `z = 0` edge. Any control failure invalidates
  the run. Only proven facts are asserted; no mirror length or
  on-curve property is assumed.

Overlap honesty: some individual direct-`d`/`k` exact forms in the pool
(e.g. sel9/arm whole-stream and head forms) were already covered in
those roles by seats 013/014/021/023/030. They are retained because
the **pair cross-product is the new test** and dedup is within-seat;
the new information is `hits_pair`, plus the text/algebraic `z`
substitutes and channel/reduction combinations not previously crossed
with a `k` set. A negative must not be cited as re-closing those
earlier families.

## Counts (exact by construction; CI prints realised uniques)

| Quantity | Value |
|---|---|
| Image generated | 18 × 11 × 12 = **2,376** |
| Text/algebraic generated | **79** |
| `z_unique` (direct-`d` tried) | ≤ 2,455, asserted ≤ 3,000 |
| `k` generated | 96 + 16 extras = **112**, `k_unique ≤ 112` |
| Pairs tried | `z_unique × k_unique` ≤ 274,960, asserted ≤ 280,000 |
| Oracle muls (main loop, excl. controls) | `z_unique + 2·k_unique + 2` ≤ 2,681 |
| Pair Jacobian adds | = pairs tried |

Per-subset generated/new-unique, pool uniques, pair count, muls and
elapsed seconds are printed by CI. Budget is far under the 45 s seat
limit at the mul counts seats 013/023 already ran in CI; the pair loop
is inversion-free Jacobian additions.

## Verdict (CI-pending)

Expected: `control_ok=True`, `image_generated=2376`,
`text_generated=79`, `k_generated=96`, and either `hits=0` — closing
direct-`d`, embedded-`z`, and split-share readings over exactly this
pool × leading-`k` set, conditional on the transcription — or `HIT`
with role counts only (value and construction withheld; owner-private
recovery re-run). A `hits_pair > 0` with `hits_k = 0` would point at a
split-share pair or a `k` half that is not the nonce; `hits_k > 0`
would settle `k` z-free and make the pair column that hits the exact
`z`. Exit 0 either way.

Keyword-kwarg trap grep (`pass=`, `from=`, `class=`, `global=`,
`import=`, `return=`): clean, no occurrences in `run.py`.

## Next step

If negative: P6 survives only outside this pool — a `k` extraction
that is not a proven-encoding assembly (walk/rank/length channels,
Batch 04 seats 4/7/8 in seat 030's ranking) crossed with this same `z`
pool is the natural follow-up, since the pair machinery here is
reusable and cheap; or a `z`/`d` assembly depending on transcription
repair (seat 030 ranking #5). Do not widen this pool by adding more
channels/reductions of the same subsets — the marginal value is in a
better `k` half, not a bigger `z` half. If `HIT`: report seat 033 +
role counts to the coordinator privately; nothing else goes in the log
or this file. Never print or commit a hitting key.
