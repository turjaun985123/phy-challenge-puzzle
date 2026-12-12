# Seat 145 (Batch 15) — Construction-script archaeology, prior-puzzle transfer v2

Status: **designed, CI-pending.** No local execution was performed
(CI-only law; write + grep + parse only). Counts below are exact by
construction; verdicts become final only when CI prints them on the
integrating commit. A hit prints `HIT` + family + role only — never
a scalar, never a WIF. The author was not contacted; web research
was search + page-text fetch only, no live browser.

Labels: **[PROVEN]** CI-checked in this repo or arithmetic ·
**[CLAIM]** public web record or author statement, cited ·
**[INFERENCE]** follows from labelled premises.

## Why v2 is not a re-grid of 049/092

Seat 049 extracted the author prior (80-bit chunk at shift 361
inside known flanks, OR-embed, awkward parameters, hash as
commitment only) and seat 092 verified the OR-embed form end-to-end
against the prior pubkey and spent it on wide containers built from
`r`/target-x/H/arm streams — all **before** seat 116 recovered the
exact signed text and `z`. Seat 092's own verdict named the
surviving residual: "a flank built from the signed text". This seat
maps the prior **solution structure step by step** (not just the
embedding shape) and spends the post-116 quantities — exact `z`,
exact text bytes, point y-coordinates — in every family, restricted
so old-value pairs/containers from 049/092 are not regenerated.
Seat 140 ranked this lane fifth in Batch 15 on exactly that basis.

## Prior solution structure (documented record)

| Step | Prior puzzle | Label / source |
|---|---|---|
| S0 | Announced 2024-10-16 for 2024-11-01; range post carried a SHA-256 hash of the correct solving steps, steps published after the claim | [CLAIM] https://writteninbitcoin.com/en/puzzles/ktimesg-80-bit-challenge |
| S1 | Address + interval published: `minKey`/`maxKey` 511-bit, differing only in 80 contiguous bits starting at bit 361, known flanks both sides, wraps mod n | [CLAIM] https://puzzles.agntn.dev/raw/collections/80-bit.md |
| S2 | Pubkey shown only in an unconfirmed spend; extracting it from the raw TX was the stated hard part; claimed 39 min after the spend | [CLAIM] agntn 80-bit record (above) |
| S3 | Normalise: subtract `minKey·G`, multiply by inverse of `2^361` mod n — "one addition (sub) and one multiplication in the EC group to switch between any internal subinterval and a sequential interval" (author, quoted) | [CLAIM] https://puzzles.agntn.dev/raw/authors/ktimesg.md |
| S4 | Search the resulting ordinary 80-bit interval (Kangaroo, minutes on GPU) | [CLAIM] writteninbitcoin (above) |
| S5 | Reconstruct `minKey \| (chunk << 361)`, then mod n | [CLAIM] agntn 80-bit record; [PROVEN] re-asserted vs prior pubkey in seats 092 and here |
| S6 | Solving steps published after claim; generation script posted 2024-11-04 in the same thread | [CLAIM] writteninbitcoin (above) |

**Script gap, unchanged:** the 2024-11-04 generation script itself
remains unobtainable with the available tools (seats 049/092;
re-checked this seat by search + fetch of the two records above,
which confirm the script was posted but do not reproduce it).
RNG source, sampling call, and index-base habits in author code
therefore stay unscored. Anyone with live-browser access to
Bitcointalk topic 1306983 around 2024-11-04 can close this; it is
a record-access problem, not a candidate problem.

## Step-by-step map onto Phy

| Step | Phy analogue | Disposition |
|---|---|---|
| S0 commitment | Exact signed text recovered (116), `z` unique in scope (124); author: "no loose ends, no hashing" [CLAIM, HINTS.md 2026-06-05] | **Certificate.** The commitment analogue is already discharged — the text/`z` are known quantities, not a hash to invert. Hash-derivation families stay deprioritised (049 habit 4). `run.py` asserts recovery of Q from the exact text. Generated=0 |
| S1 known-flank interval | No interval was published; candidate flanks are the post-116 quantities: exact-text slices (head/mid/tail 64 B) and `z` paired with H/`r`/target-x as 512-bit containers; chunks add `z`/text head/tail 80-bit slices to the 092 set | **Family `step1_*`** (below). Min/max pair arithmetic (clear vs fill the 361 field, widths 63/72/80) asserted for every container |
| S2 pubkey extraction | Q recovered from the signature, R from `r` (recid 0), H on-curve under `03`; identity `s·R − z·G = r·Q` | **Certificate.** No mempool/extraction step exists in Phy; all three points are known and asserted. Generated=0 |
| S3 EC normalisation | `(X − Y)·2^±shift` at author shifts {37, 80, 128, 256, 361, 511}, restricted to ordered pairs where at least one value is post-116 (`z`, text head/tail 32 B, H/R/Q y-coordinates); seat 092 ran the old-value pairs | **Family `step3_ec_normalise`** |
| S4 chunk search | No range to search; author: "no Kangaroo was ever hinted" and "the smart approach can find the correct solution in 4 milliseconds" [CLAIM, HINTS.md 2026-07-29 / 2026-09-15] | **Certificate — transfer breaks here.** The prior's search step has no Phy analogue: there is no published interval, and an 80-bit search is exactly what the author rejected. [INFERENCE] Whatever transfers from the prior is construction shape (embed/normalise/reconstruct), never search. Generated=0 |
| S5 OR reconstruction | Base (minKey analogue) = post-116 values only (`z`, text head/tail, H y); named chunk scaled by `2^shift`, shifts {0} ∪ author set, forms add/subtract/xor, mod n | **Family `step5_reconstruct_*`** |
| S6 steps + script | Script unobtainable (above); the one bounded code-idiom test is byte order | **Family `step6_le_embed_replace`**: byte-reversed (little-endian) chunk packings replace-embedded at shifts {0, 37, 80, 128, 256, 361, 431} into prior-min, `z‖H`, text-head containers. All other script habits remain unscored, stated plainly |

## Candidate families (counted)

Every unique candidate is checked as `k` (point == R), `d`
(point == Q), and `c` (`v·R == Q`), with x-only matches reported
as negated roles; two window multiplications per unique candidate
(seat 138 pattern, KAT-checked against `oracle.mul_jac` for both
bases G and R).

| Family | Construction | Generated |
|---|---|---:|
| `step1_flank361_replace/xor/add` | 9 containers (text head/mid/tail 64 B; `z‖H`, `H‖z`, `z‖r`, `r‖z`, `z‖target-x`, `target-x‖z`) × 12 chunks (092 set + `z`/text head/tail 80) × 3 ops at shift 361 | 324 (108/op) |
| `step1_flank_allshift_replace` | 3 containers (text head/tail, `z‖H`) × 4 chunks (s72, pos72, idx63, z-head80) × every shift fitting a 512-bit frame (441+441+450+433 per container), replace only | 5,295 |
| `step3_ec_normalise` | 126 ordered pairs (14 values, ≥1 post-116) × 6 author shifts × {×2^shift, ×inv(2^shift)} | 1,512 |
| `step5_reconstruct_add/sub/xor` | 4 post-116 bases × 6 chunks × 7 shifts × 3 forms | 504 (168/form) |
| `step6_le_embed_replace` | 6 byte-reversed chunks × 3 containers × 7 shifts, replace only | 126 |

Total generated **7,761** (asserted per family and in total);
unique ≤ generated, printed by CI; `ec_muls = 2 × unique`
asserted. Certificates S0/S2/S4 generate 0. Expected on a
negative: anchors/KATs clean, `hits=0`, exit 0, well under 60 s
(≤15,522 window multiplications, comparable to seat 122/138
check volume). Controls asserted: prior interval + OR
reconstruction to prior pubkey, min/max field arithmetic on all
Phy containers, header 39, `s` bytes all odd/distinct/71-bit,
sel9 all arm A with low bytes == H body, exact-text recovery,
`s·R − z·G = r·Q`, window/embed KATs.

## Traps and honest limits

- **n=1 prior, and the map is an inference.** One prior
  construction plus Phy is the whole corpus (049). Every family
  here tests "author reused the shape with post-116 quantities
  as flanks/bases", not a documented Phy fact. A negative closes
  exactly the containers/chunks/bases/shifts/forms in the table.
- **Text flanks are not random flanks.** [INFERENCE] The prior's
  flanks look like random filler; Phy text bytes are ASCII with
  structure. If the author reused the shape, the flank would more
  plausibly be image-derived — but those containers are dead
  (092), and text/`z` are the only unspent flank material, which
  is the whole reason this seat exists. Weak prior, stated.
- **`z` as data vs "no hashing".** Using `z`/text slices as
  chunks and bases does not claim the author hashed anything;
  `z` is a known quantity since seat 116 and the oracle decides
  exactly. But a construction that *required* the solver to use
  `z` as payload would sit oddly with the author's claim —
  another reason the prior is weak.
- **S4 is the load-bearing certificate.** The prior puzzle's
  difficulty lived in S2+S4 (extraction + search); Phy has
  neither. [INFERENCE] If the author consciously inverted the
  prior design ("opposite game": no range, no race — agntn
  author record), then even S1/S3/S5 shape transfer may be
  anti-correlated with the true construction. This seat cannot
  distinguish "shape reused with new flanks" from "shape
  deliberately inverted" on a negative; it can only close the
  named families.
- **Overlap, bounded and deliberate.** `step1` at shift 361 with
  old chunks in new containers, and `step6` into prior-min with
  reversed chunks, are adjacent to 092 families; the containers
  or chunk byte order differ in every case, and global dedup
  within this seat prints unique counts so internal overlap is
  measured, not hidden. Cross-seat duplicates, if any, cost CI
  seconds, not correctness.
- **Transcription conditional.** Sel9/H/arm-A inputs rest on the
  community transcription (weakened, not removed, by seats
  114/131/134). The `z`/text/prior inputs are transcription-free.
- **Negated hits are real hits** (`k_negated` etc.): the negation
  is then the true scalar and the pair follows by the signature
  equation. `hits=` counts HIT lines.

Keyword-kwarg trap grep over `run.py`: clean except legitimate
`newline=`/`encoding=` (verified by grep before delivery;
parse-checked only, no local execution). No f-strings in `run.py`.

## Verdict (CI-pending)

Read the CI printout as: anchors/KATs clean plus a
`HIT family=… role=…` line solves the puzzle (scalar never
printed or committed). KATs clean with `hits=0` excludes:
signed-text/`z` flank embedding at shift 361 and at all shifts
(replace form, named containers/chunks), EC normalisation over
post-116 value pairs at author shifts, scaled-chunk
reconstruction on post-116 bases, and little-endian chunk
embedding in the named containers — i.e. combined with 049/092,
prior-shape transfer then has no remaining named bounded family,
and the S4 certificate stands as the structural conclusion: the
prior's search step does not transfer, and its construction
shape is dead in every flank material Phy offers. Coordinator:
record per-family generated/unique and HIT/`hits=0` here after
the CI run before any "not found" claim.

## Next

1. If negative: retire prior-puzzle transfer as a lane (049/092
   recommendations, now with text/`z` flanks actually covered).
   Do not widen container/chunk/shift grids without a named
   construction that predicts them.
2. The script-retrieval gap (S6) is the only corpus item that
   could revive this lane: live-browser fetch of topic 1306983
   around 2024-11-04. If the script shows a specific sampling or
   flank-generation idiom, one cheap seat re-scores transfer
   against author code instead of documented shape.
3. Otherwise return to Batch 15 lanes (141 author pack, 142
   independent transcription, 143 P1 elsewhere exhaustion) —
   the transcription conditional underlies more dead families
   than this prior ever did.
