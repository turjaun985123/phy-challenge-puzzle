# Seat 082 — Seeded RNG generation-script reconstruction

Status: **designed, CI-pending.** No local execution was performed
(CI-only law). Counts below are exact by construction; pool size,
best correlations, control quantiles and the verdict become final
only when CI prints them on the integrating commit. A hit prints
`HIT` + family only — never the scalar, never a WIF.

Labels: **[PROVEN]** CI-checked in this repo or arithmetic ·
**[CLAIM]** author/community statement · **[INFERENCE]** follows
from labelled premises.

## Hypothesis

Seat 066 rejected deterministic ordered/sorted/library generation
orders (max |rho| = 0.2074, weak `name_alpha` signal) and left
sample-then-shuffle undecided; its residual 4 named seeded-PRNG
reconstruction as not attempted. Seat 020 used seeded shuffles
only as a simulation null. The 🔀🔄 shuffle/rotate pointer
(second-hand, seat 077 census) and the sel9 arm-A sampling
fingerprint (all 9 `s` bytes odd, 1/852 unrestricted successes,
seat 030) both say sampling happened somewhere in the build. This
seat tests the concrete mechanism: an author script seeded a PRNG
with a guessable seed — date, headline/census number, `s`-derived
value, artifact string, or small integer — and shuffled/sampled
an emoji universe into the 256 draw order, possibly drawing `k`
from the same RNG stream. "The third one helps as well" (seat
077) has unknown referent; the number 3 is in the seed set, but
no referent is assumed.

## Method

Anchors re-asserted in CI before any trial: header 39, recid 0
(`r + N >= P`, so recids 2/3 are impossible and only 0/1 exist),
`s` 9 bytes all odd and distinct, sel9 positions 11, 41, 43, 91,
137, 161, 171, 177, 217 all arm A, sel9 low bytes == H body
byte-for-byte, H on-curve, arms 128/128 alternating, zero exact
duplicates, `mul_jac(1)` == generator. Synthetic controls:
identity permutation scores rho = 1 / fixed = 256 / adj = 255,
reversed scores rho = -1; each other-PRNG is deterministic under
reseeding and its shuffles are true permutations.

**Universes** (permutations of the 256 transcribed rows, row id =
0-based draw index; initial list orders an author script might
shuffle/sample from): `sorted_tuple` (codepoint tuple),
`name_alpha`, `base_first`, `class_key` (tone/VS16/gender/ZWJ
stripped tuple, then full tuple), `draw_order`,
`reversed_sorted`. **Expanded pool** (sampling from a larger
pool): each row contributes its exact sequence, its tone-stripped
sequence, and its five skin-tone variants (replacement if it
carries a tone, insertion after the first codepoint otherwise),
deduplicated per row, pool sorted by variant tuple. Pool size and
exact-sequence count in pool are printed, not asserted; the
exact-count threshold is derived from them in-run (below).

**Seed sets (counted):**

| Set | Contents | Count |
|---|---|---:|
| small int | 0..9999 (bulk bound; a hand-picked seed beyond 4 digits is a named seed, not a small int) | 10,000 |
| named int: date | 20260605, 05062026, 06052026, 260605, 050626, 060526, 2026, 605, 506, 20260621 (funded), epoch seconds of 2026-06-05 19:15:46 UTC (computed in code) | 11 |
| named int: headline/census | 2022, 17, 256, 128, 32, 3, 4, 97, 9, 8, 2048, 800000, 39, 80, 361, 511, 112, 130, 40, 20, 28, 24, 2, 1, 0, 6, 5 | 27 |
| named int: emoji codepoints | U+1F500, U+1F504, U+1F914, U+1F4E6, U+1FAEB | 5 |
| named int: `s` bytes | the 9 significant bytes individually | 9 |
| named int: aggregates | sum(`s`), product(`s`), `s` as integer, H body as integer, `r` | 5 |
| named string (Python `random.seed(str)`) | `kTimesG`, `Phy`, `phy`, `Phy Challenge`, `2026/06/05`, `2026-06-05`, `no hashing`, `no loose ends`, `already mentioned`, `third`, `shuffle`, period+LF | 12 |

Named int total 57, all values distinct (asserted); named total
with strings 69.

**Order trials (counted, asserted in code):**

| Family | Construction | Trials |
|---|---|---:|
| `bulk_shuffle` | seeds 0..9999 × Python `shuffle` × {sorted_tuple, name_alpha} | 20,000 |
| `bulk_sample` | seeds 0..9999 × Python `sample(universe, 256)` × sorted_tuple | 10,000 |
| `bulk_sample_expanded` | seeds 0..999 × Python `sample(pool, 256)` | 1,000 |
| `named_python` | 69 named seeds × 6 universes × {shuffle, sample} | 828 |
| `named_placement` | each named_python order rescored under 3 placements: reversed, dealt first-half→arm A / second-half→arm B, dealt swapped | 2,484 |
| `named_sample_expanded` + `named_shuffle_expanded` | 69 named seeds × {sample(pool,256), shuffle(pool)[:256]} | 138 |
| `other_small` | seeds 0..999 × 4 PRNGs × {descending, ascending Fisher-Yates} × sorted_tuple | 8,000 |
| `other_named` | 57 named int seeds × 4 PRNGs × 2 directions × {sorted_tuple, name_alpha} | 912 |
| **Total scored** | 40,878 generation trials + 2,484 placement rescorings | **43,362** |

Other PRNGs, each with its idiomatic bounded draw: mulberry32
and xorshift32 (float in [0,1), `j = floor(f * bound)`, the JS
idiom; xorshift32 zero state guarded to 0x9E3779B9), `lcg_ansi`
(state mod 2^31, constants 1103515245/12345, output
`(state >> 16) & 0x7fff`, `j = out % bound`), `java48`
(java.util.Random 48-bit LCG, `nextInt(bound)` with the standard
power-of-two and rejection paths).

**Scoring and pre-registered thresholds.** Each permutation trial
is scored against draw order by Spearman rho (from sum of squared
position displacements), fixed positions, and forward adjacent
draw pairs. Null means: rho sd ≈ 0.063 at n = 256, fixed ≈ 1,
adj ≈ 1 **[PROVEN arithmetic]**. A 2,000-draw permutation control
(deterministic control seed 987654321, outside every searched set)
is computed in-run; q50/q90/q99/max of |rho|, fixed and adj are
printed beside the best trial values. Best-of-43k exceeding a
single-draw control quantile is expected and is not a signal.
Pre-registered verdicts, fixed in code before CI:

- `SEEDED_ORDER_SIGNAL_ONLY` only if best |rho| ≥ 0.35 (≈5.6 sd,
  Bonferroni-safe over 43,362 trials), or best fixed ≥ 12, or
  best adj ≥ 12, or expanded-pool exact count reaches its
  threshold (placement rescorings included in the rho/fixed
  tests);
- `SEEDED_ORDER_SUPPORTED` only if best |rho| ≥ 0.90, or best
  fixed ≥ 128, or expanded-pool exact count ≥ 200 — near-exact
  order, allowing transcription noise;
- otherwise `SEEDED_ORDER_NO_SIGNAL`.

Expanded-pool trials are scored by exact-sequence count (sampled
entries that are exact transcription sequences), distinct source
rows, and — when at least 8 exact matches occur — the Pearson
correlation of matched positions vs draw positions. The exact
threshold is `max(64, ceil(mean + 12 sd))` under the
hypergeometric null with the in-run pool size and exact-in-pool
count printed; 64 is already many sd above any plausible null
mean for this pool shape.

**Candidate scalars (counted, asserted in code).** Each unique
valid candidate gets one `mul_jac`, checked as `k`
(`x mod n == r`, z-free) and as `d` (compressed point vs target
pubkey) **[PROVEN algebra]**:

| Family | Construction | Generated |
|---|---|---:|
| `small_getrandbits` | seeds 0..9999, first `getrandbits(256)` | 10,000 |
| `named_getrandbits` + `_rev` | 57 named int seeds, first `getrandbits(256)`, both endian readings | 114 |
| `named_randint` | 57 named int seeds, `randint(1, N-1)` | 57 |
| `named_seed_itself` | 57 named int seed values mod N (seed 0 is invalid and counted as such) | 57 |
| `named_after_*` | 69 named seeds × `getrandbits(256)` drawn after shuffle / sample / sample-expanded / shuffle-expanded (list first, then `k`, one stream) | 276 |
| `other_bytes_*` | 57 named int seeds × 4 PRNGs × 32 successive bytes (float PRNGs: `floor(f*256)`; lcg_ansi: `out % 256`; java48: `nextInt(256)`), big-endian | 228 |
| **Total** | unique ≤ generated; oracle muls = unique, asserted < 12,000 | **10,732** |

Expected: `hits=0`, verdict `SEEDED_ORDER_NO_SIGNAL`, exit 0.
Runtime shape: 43,362 scored permutations (mostly C-speed
`random` internals plus O(256) scoring), 2,000 control draws,
≤10,732 Jacobian muls — inside the 45 s seat limit by the same
margin as seats 013/066 (~11.7k / ~7.8k muls).

## What each outcome would mean

- **NO_SIGNAL + hits=0** (expected): no seed in the counted sets,
  under Python shuffle/sample over the six initial orders, the
  expanded tone-variant pool, or the four other PRNGs, reproduces
  anything resembling the draw order, and no named/small-seed RNG
  output is `k` or `d`. Sample-then-shuffle stays the consistent
  shape (seat 066) but with an unguessable seed, an unmodelled
  pool/order, or an unseeded RNG — the generation script then
  contributes no recoverable parameter, and 🔀 stays a pointer at
  order destruction rather than at a reproducible shuffle.
- **SIGNAL_ONLY:** a seed/order pair beats the Bonferroni-safe
  threshold without near-exact order — escalate that exact
  (family, universe, seed) triple: check its full order against
  transcription-error neighbourhoods and its post-shuffle stream
  values before believing it; a lone signal at exactly threshold
  strength is still more likely a tail event than the script.
- **SUPPORTED or any HIT:** the generation script is found.
  Escalate immediately; do not print the scalar. A supported
  order without a hit still pins the pool and seed, making the
  post-generation stream the prime `k` channel.

## Residuals not covered

1. **True pool and pool order.** The real emoji-test/CLDR pool
   (thousands of sequences, exact table order) is not in this
   seat; universes here are the 256 known rows in six initial
   orders and the expanded pool is a tone-variant proxy built
   from the transcription itself. A seed that sampled the true
   pool would show here only if the proxy pool/order happened to
   match — a negative does not close true-pool seeded sampling.
2. **NumPy RNGs** (legacy MT19937 `np.random.shuffle` and PCG64
   `default_rng`) and other languages' shuffles (Go, Rust rand,
   C `rand()` variants beyond the ANSI LCG constants) are not
   implemented; JS `Math.random` and Python `secrets`/
   `SystemRandom` are unseedable by design and untestable.
3. **Seed space beyond the counted sets:** int seeds > 9999 that
   are not named, other date formats, other strings, byte-string
   seeds, and seeds derived from the address/txid are outside
   the bound; widening needs its own pre-registered grid, not a
   grind.
4. **Construction variants:** sample-with-replacement then
   dedupe, shuffle-then-assign-tones separately, per-arm
   independent shuffles with separate seeds, rejection loops
   (reshuffle until a condition holds — e.g. the sel9/H
   checkpoint, which would consume a variable number of draws),
   and `k` drawn before the list for bulk seeds (named seeds
   cover `k`-first via `named_getrandbits`; bulk covers it via
   `small_getrandbits` as a scalar, just not its order effect).
5. Transcription error: every score is conditional on the seat
   002 transcription; the SUPPORTED thresholds (rho ≥ 0.90,
   fixed ≥ 128, exact ≥ 200) are set to survive ~3% glyph error,
   but a true script under a worse transcription could land in
   SIGNAL_ONLY territory — read any signal against seat 081
   ground truth before dismissing it.

Keyword-kwarg trap check over `run.py` and this file: clean
(verified by reading before delivery). No f-strings, no base64
in `run.py`.
