# Seat 092 — Prior-puzzle generation-script retrieval + transfer

Status: **designed, CI-pending.** No local execution was performed
(CI-only law). Counts below are exact by construction; verdicts
become final only when CI prints them on the integrating commit.
A hit prints `HIT` + family only — never the scalar, never a WIF.
The author was not contacted; web research was search + page-text
fetch only, no live browser.

Labels: **[PROVEN]** CI-checked in this repo or arithmetic ·
**[CLAIM]** public web record, cited · **[INFERENCE]** follows
from labelled premises.

## Retrieval: script itself unobtainable, stated plainly

The 2024-11-04 generation script was **not retrieved** — same gap
seat 049 recorded, re-attempted this seat with the same result:

- Search (three query shapes: author+script, address+date,
  minKey hex prefix) surfaces only secondary records; no script
  text, no msg id for the script post **[CLAIM, search 2026-12-11]**.
- writteninbitcoin confirms the script exists: "On 4 November
  2024 kTimesG posted the script that generated the challenge in
  the same Bitcointalk thread" — but does not reproduce it and
  links only the announcement / range / early-address posts
  **[CLAIM]** https://writteninbitcoin.com/en/puzzles/ktimesg-80-bit-challenge
- Fetching the Bitcointalk range-post URL returns a garbled
  thread slice not containing the anchored post, so thread
  pagination to the script post is not reachable with the
  available fetch tool **[CLAIM, fetch 2026-12-11]**.
- puzzles.agntn.dev records do not carry the script either, but
  they carry two documented facts seat 049 did not use (below)
  **[CLAIM]** https://puzzles.agntn.dev/raw/collections/80-bit.md
  and https://puzzles.agntn.dev/raw/authors/ktimesg.md

So: no index-base / sampling-call / RNG-source habits can be
scored against author code. Everything below transfers from
documented construction facts only. Anyone with live-browser
access to the thread (topic 1306983, posts after msg64697663,
2024-11-04) can close this gap; the script post is the one
corpus item two seats have now failed to obtain.

## Documented construction (prior puzzle)

| Fact | Label / source |
|---|---|
| 80 unknown bits in a 511-bit integer, chunk at bit shift 361, known flanks both sides, wraps mod n | [CLAIM] agntn 80-bit record; arithmetic re-asserted in `run.py` |
| Reconstruction form is OR into a zeroed field: `minKey \| (chunk << 361)`, then mod n — not add/xor into a live field | [CLAIM] agntn: "minKey \| (k << 361), then mod n, gives b40e7d34…6be5fe56" |
| Answer chunk and prior compressed pubkey are published in the record | [CLAIM] agntn 80-bit record (values encoded in `run.py`; no prior key encoded or printed) |
| Solve shape: subtract `minKey·G`, multiply by inverse of `2^361` mod n — "one addition (sub) and one multiplication in the EC group" (author) | [CLAIM] agntn author page, quoting msg64696210 |
| Range post carried a SHA-256 commitment to the solving steps; steps published after claim; script posted 2024-11-04 | [CLAIM] writteninbitcoin |
| Container described as "two 512-bit numbers" in one record vs 511-bit length in the other | [CLAIM] both records — i.e. a 512-bit frame with top bit clear; transfer tests both framings |

New check this seat adds: `run.py` asserts in CI that the
documented reconstruction `(minKey | (chunk << 361)) mod n`
multiplies to the documented prior pubkey **[PROVEN once CI
green]** — the OR-form is thus verified end-to-end, not just
quoted. That makes `replace` (clear field, OR chunk) the
author-faithful embedding op; xor/add are included only as
controls at the literal shift.

## Hypothesis

**[INFERENCE]** If the author reused the prior construction
shape for Phy, the hidden scalar (`k`, checkable z-free via
`x(k·G) mod n == r`, or `d` via the oracle) is a small chunk —
`s` (71 bits), packed sel9 positions (63/72 bits), or an H slice
padded to the prior 80-bit width — embedded in a container
**wider than 256 bits** with known flanks, at shift 361 or an
author-style arbitrary shift, reduced mod n; or it is the affine
normalisation `(X − Y)·2^±shift` of known Phy/prior values.

Why this survives the dead list: seat 049 tested embedding only
inside **256-bit** bases at shifts fitting 256 bits, with chunks
≤ 72 bits. The literal prior form — 511/512-bit container, chunk
field at bit 361, flanks on both sides, mod-n wrap — has never
been tested, because no Phy artifact is naturally 511 bits; the
containers here are built by concatenation (r‖target-x, H‖H,
arm/full low-byte streams, the prior min/max themselves as
author-reuse flanks, and a complemented prior-min flank).

## Method / candidate set (counted)

| Family | Construction | Generated |
|---|---|---|
| `container361_replace/xor/add` | 12 wide containers (prior min/max, prior-min complement, r‖tx, tx‖r, H‖H, H‖r, r‖H, H‖tx, arm-A/B/full first-64 low bytes) × 8 chunks (s72, pos8 asc/s-order 72, arm-A idx7 asc/s-order 63, H head/tail 80, s≪9 as 80) × 3 ops, shift 361 exactly | 288 (96/op) |
| `container_allshift_replace` | 5 containers (prior min, r‖tx, tx‖r, H‖H, arm-A64) × 4 chunks (72/72/63/80) × every shift fitting a 512-bit frame (441+441+450+433 per container), replace only | 8,825 |
| `affine_normalise` | 8 known values (H, r, target-x, arm-A32, prior min/max mod n, s, packed sel9) × 56 ordered differences × 6 author shifts {37, 80, 128, 256, 361, 511} × {×2^shift, ×inv(2^shift)} | 672 |
| `embed256_wide80_replace` | 4 Phy bases (H, r, target-x, arm-A32) × 4 chunks at prior width 80 (H head/tail, s≪9, pos8≪8) × 177 shifts, replace only — closes seat 049's ≤72-bit chunk limit inside 256 bits | 2,832 |

Total generated **12,617** (asserted in code); unique count,
oracle muls (= unique), and hits printed by CI. Each unique
candidate checked once with `mul_jac` as both `k` (`x mod n == r`)
and `d` (compressed point == target pubkey, the `oracle.is_hit`
predicate; equivalence spot-checked on a control in `anchors()`).
Controls asserted: prior interval arithmetic + OR-reconstruction
to prior pubkey, header 39, `s` all-odd/distinct/71-bit, sel9
low bytes == H body, arm counts 128/128, stream lengths ≥ 64.
Expected: `hits=0`, exit 0, well under 45 s (~12.6k Jacobian
muls; seat 049 ran ~9.5k). Keyword-kwarg trap grep clean; no
f-strings (one grep hit is a hex literal), no base64.

## Verdict (conditional on CI)

- If CI green with `hits=0`: the literal prior construction
  shape — wide container, chunk at 361 or any shift, OR-embed,
  mod-n wrap — is dead for these containers/chunks, and so are
  author-shift affine normalisations of known values and
  80-bit-wide chunks in 256-bit bases. Combined with seat 049,
  author-style embedding then survives only for containers or
  chunks outside both sets (e.g. a flank built from the signed
  text, or a chunk wider than 80 bits). Corpus analogy would
  have no remaining cheap candidate family; stop spending seats
  on it (seat 049's own recommendation, now with the wide form
  actually covered).
- The retrieval gap stays open regardless: script habits
  (RNG source, sampling call, index base in code) remain
  unscored. That is a record-access problem, not a candidate
  problem.

## Next

1. Live-browser fetch of topic 1306983 around 2024-11-04 to
   retrieve the script post; if it shows e.g. `secrets.randbits`
   flank generation or a specific sampling idiom, re-score
   transfer families against the actual code (one seat, cheap).
2. If this seat closes negative, retire prior-shape transfer;
   return to transcription ground truth and word-level `z`,
   which every exact-form death remains conditional on.
3. Do not re-run Kangaroo-flavoured readings of the prior
   puzzle onto Phy — author rejected that inference, and this
   seat's transfer is about construction shape, not search.
