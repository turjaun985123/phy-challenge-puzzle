# Seat 049 — Author-corpus construction style

Status: **designed, CI-pending.** No local execution was performed
(CI-only law). Counts below are exact by construction; verdicts
become final only when CI prints them on the integrating commit.
A hit prints `HIT` + family/count only — never the scalar, never
a WIF. The author was not contacted; web research was search +
page-text fetch only, no live browser.

Labels: **[PROVEN]** CI-checked in this repo or arithmetic ·
**[SOURCE]** public web record, cited · **[INFERENCE]** follows
from labelled premises.

## Corpus (complete, and small)

The author page catalogues exactly **two** kTimesG puzzles: the
2024 80-bit challenge and the Phy Challenge **[SOURCE]**.
So "author style" here is n=1 prior construction plus Phy itself;
every habit below is a weak prior, scored as a falsifiable
prediction rather than asserted.

| Fact | Source |
|---|---|
| Prior: 0.005 BTC, 80 unknown bits, public key shown only in an unconfirmed spend, claimed 39 min after the spend | https://puzzles.agntn.dev/raw/collections/80-bit.md |
| Prior interval: `minKey`/`maxKey` are 511-bit numbers differing only in 80 contiguous bits starting at bit 361; known flanks on both sides; key wraps mod n | https://puzzles.agntn.dev/raw/collections/80-bit.md |
| Prior solve shape: subtract `minKey·G`, multiply by inverse of `2^361` mod n — "one addition (sub) and one multiplication in the EC group to switch between any internal subinterval and a sequential interval" (author, quoted) | https://puzzles.agntn.dev/raw/authors/ktimesg.md |
| Prior announced 2024-10-16 for 2024-11-01 00:00 UTC; range post 00:01:53 UTC carried a SHA-256 hash of the correct solving steps; steps published after the claim; generation script posted 2024-11-04 | https://writteninbitcoin.com/en/puzzles/ktimesg-80-bit-challenge |
| Prior announcement post (thread code style: Python, big-endian `int.from_bytes`, interval `[1, 2^n]`, puzzle #X has X−1 unknown bits, tame/wild herds, `v = 37` explicitly "not a power of two") — attribution caveat: fetched page text strips author headers, so code-style items are weaker evidence than the interval facts | https://bitcointalk.org/index.php?topic=1306983.msg64639847#msg64639847 |
| Prior range post | https://bitcointalk.org/index.php?topic=1306983.msg64691846#msg64691846 |
| Phy: 800,000 sats, signed post + emoji spiral, "no loose ends, no hashing", no range to search | https://puzzles.agntn.dev/collections/phy |
| Author catalogue (exactly 2 puzzles) | https://puzzles.agntn.dev/raw/authors/ktimesg.md |

**Gap, stated plainly:** the 2024-11-04 generation script itself
was not retrieved — search surfaced only secondary records of it
(writteninbitcoin, agntn), and one page fetch timed out. Habits
below therefore rest on the published interval (verified
arithmetically in `run.py` from min/max alone), the quoted
author explanation, and the announcement/range records — not on
the script text. If the integrator can fetch the script post,
index-base/order habits should be re-scored against it directly.

## Habits extracted

1. **Embed a small contiguous unknown chunk inside a larger known
   structure, then normalise algebraically.** Prior: 80 unknown
   bits at shift 361 inside 511 known-flanked bits, wrap mod n,
   solve by one EC sub + one mul. Phy analogue: 71-bit `s` as the
   visible chunk; `k` plausibly an embedded/normalised chunk, not
   a searched interval (author rejected Kangaroo **[PROVEN]**,
   HINTS 2026-07-29 — the Kangaroo anchoring came from solvers
   pattern-matching this prior puzzle, exactly the trap).
2. **Awkward-but-exact parameters inside round containers.**
   511 not 512, shift 361 (not byte-aligned), `v=37`; Phy: 256 /
   2048 container vs 9-byte `s`, 17 separators. Do not assume
   byte alignment or round offsets in the `k` assembly.
3. **Pre-commitment and validation.** Prior: schedule announced
   two weeks early, SHA-256 of solving steps posted before the
   pubkey existed, script published after. Phy: "3 days to create
   and validate" **[SOURCE, HINTS]**. Prediction: exact signed
   bytes are recoverable from the first post; a lost-`z` puzzle
   would break the author's own pattern. This is in tension with
   >54k dead layout variants — the surviving reading is
   word-level difference, not another layout.
4. **Hash as commitment, never as derivation.** Prior used
   SHA-256 only to commit to steps; Phy says "no hashing"
   outright. Hash-of-stream families stay deprioritised.
5. **Terse, mocking hint style; bait is in-character.** Prior
   announcement pre-empts arguers ("this competition is NOT for
   you"); Phy meta-clue was closed as bait (seat 019) and later
   hints are pointers. Payload should already be in post one.
6. **Two-herd / two-arm thinking, one side primary.** Prior
   tame/wild herds with an offset; Phy arm A carries all 9
   selected positions **[PROVEN]**, arm B secondary.
7. **1-based, ascending, big-endian conventions** (thread code:
   puzzle #X, `[1, 2^n]`, big-endian bytes; weaker evidence, see
   caveat) — all three match the proven sel9/H reading.

## Predictions scored against anchors (mechanical in `run.py`)

| # | Prediction | Status |
|---|---|---|
| P1 | Indices 1-based | **PASS** — 1-based sel9 low bytes = H byte-exact; 0-based reading ≠ H **[PROVEN anchor]** |
| P2 | Assembly ascending, not sample order | **PASS** — ascending = H, s-order ≠ H |
| P3 | One primary arm/herd | **PASS** — all 9 selected on arm A (p=2⁻⁹ uniform) |
| P4 | Small contiguous chunk payload | **PASS** — `s` is 71 bits, one contiguous low chunk (prior: 80) |
| P5 | Sample order preserved unsorted | **PASS** — `s` unsorted, inversions printed by CI |
| P6 | Big-endian reading | **PASS** — H body big-endian is on-curve; reversed-body on-curve flag printed by CI for contrast |
| P7 | `k`/`d` = chunk embedded at arbitrary bit shift in a known base | **OPEN** — tested this seat (below) |
| P8 | `k`/`d` = affine transform, author constants | **OPEN** — tested this seat |
| P9 | Exact signed bytes recoverable (pre-commit/validate habit) | **OPEN, tension** — >54k variants dead; favours word-level `z` over lost-`z`/P6 |
| P10 | Hash never in derivation | PASS (consistent; unfalsified) |
| P11 | Later hints pointer/bait, payload in post one | PASS (consistent; meta-clue bait already proven) |
| P12 | Round container, awkward payload parameters | PASS (consistent) |

Score: 6 anchor PASS, 3 consistent PASS, 3 OPEN (2 tested here).
No prediction FAILs — but with n=1 prior, PASSes P1–P6 mostly
re-describe the already-proven sel9 reading; the seat's new
information is P7/P8's candidate test and P9's tension flag.

## Candidate set (priors applied, counted)

Why it survives the dead list: seat 021 tested XOR/add/sub of
`s`/position integers at **byte** offsets and affine `a ≤ 32`.
This seat tests **bit** offsets (prior shift 361 is not
byte-aligned), bitfield **replace** (prior form: known base with
the chunk field zeroed, chunk OR-ed in), packed **7-bit arm-A
indices** `(pos−1)/2` (the arm-A-native index the two-herd habit
implies; never packed by any seat), and affine multipliers from
author constants {37, 80, 128, 256, 361, 511} and their inverses.

| Family | Construction | Generated |
|---|---|---|
| `embed_replace` / `embed_xor` / `embed_add` | 4 bases (H body, `r`, target x, arm-A first-32 low bytes) × 4 chunks (arm-A idx7 asc/s-order width 63, pos8 asc width 72, `s` width 72) × every bit shift 0..256−width × 3 ops | 3,032 each, 9,096 total |
| `affine_author` | 4 bases × 12 multipliers (6 constants + inverses) × 9 offsets {0, ±1, 17, 80, 361, 511, ±s} | 432 |

Total generated **9,528** (asserted in code); unique count,
oracle muls (= unique), and hits printed by CI. Each unique
candidate checked once with `mul_jac` as both `k` (`x mod n == r`,
z-free) and `d` (target pubkey). Controls asserted: prior
interval arithmetic (511-bit, xor = mask `((2^80−1) << 361)`,
known flanks, shift not byte-aligned), header 39, `s` all-odd/
distinct/71-bit/unsorted, sel9 body == H, H on-curve,
`mul_jac(1)` == generator. Expected: `hits=0`, exit 0, well
under 45 s (~9.5k Jacobian muls; seat 013 ran ~11.7k). A
negative closes author-style bitfield-embedding and
author-constant affine readings over these bases/chunks,
conditional on the transcription — P7/P8 then survive only for
bases/chunks outside this set (e.g. arm-B or complement chunks,
or a chunk wider than 72 bits).

Keyword-kwarg trap grep (`pass=`, `from=`, `class=`, `global=`,
`import=`, `return=`): clean (verified by grep before delivery).
No f-strings, no base64 in `run.py`.

## Next

1. Fetch the 2024-11-04 generation-script post directly and
   re-score P1/P2/P5/P6 against the author's actual code
   (index base, sampling call, order handling) — the one corpus
   item this seat could not retrieve.
2. If P7/P8 close negative here, author-style priors have no
   remaining cheap candidate family; stop spending seats on
   corpus analogy and return to transcription ground truth
   (040 item 2), which every exact-form death is conditional on.
3. P9 tension is the corpus's sharpest output: a pre-committing,
   validating author does not lose `z`. Weight word-level-`z`
   and forum-pipeline (040 item 1) seats above P6 second-channel
   seats accordingly.
