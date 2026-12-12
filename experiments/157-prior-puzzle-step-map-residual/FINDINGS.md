# Seat 157 (Batch 16) — Prior-puzzle step-map residual / corpus certificate

Status: **designed, CI-pending.** No local execution was performed
(CI-only law; write + grep + parse only). Generated counts below are
exact by construction; unique counts and hits are CI-printed actuals,
never guessed. A hit prints `HIT` + family + role only — never a
scalar, never a WIF. The author was not contacted; no web research
was needed beyond the records seats 049/092/145 already cited.

Labels: **[PROVEN]** CI-checked in this repo or arithmetic ·
**[CLAIM]** public web record or author statement, cited in
049/092/145 · **[INFERENCE]** follows from labelled premises.

## Audit: is any step 145 leaves unmapped or uncertified?

Seat 150's mission for this seat: only steps 145 leaves
unmapped/uncertified, one bounded family or certificate each; if
145 closes the map, an author-corpus exhaustion certificate.

**Audit result: no step is unmapped.** Seat 145 maps all seven
documented prior steps — S0/S2/S4 as certificates, S1/S3/S5/S6 as
bounded families. What remains is four *sub-step* residuals inside
the mapped steps, each named in 049/092/145's own text. This seat
closes exactly those, one bounded family (R1–R3) or certificate
(R4) each, and nothing else. Widening 145's container/chunk/shift
grids beyond these named residuals would be the re-grid seat 150
forbids and 145's own Next item 1 rejects.

| Step | 145 disposition | Residual 145 leaves | Seat 157 |
|---|---|---|---|
| S0 announce + SHA-256 commitment | Certificate (exact text/`z` known) | None named | — |
| S1 interval, known flanks | Family `step1_*`, chunks ≤ 80 bits, post-116 containers only | Chunk wider than 80 bits (092's named survivor, uncapped by 145); literal prior flank never paired with post-116 chunks | **R1, R2** |
| S2 pubkey extraction | Certificate (Q/R/H known) | None named | — |
| S3 EC normalisation | Family `step3_*`, scaling by `2^±shift` only | `v = 37` herd parameter used only as a shift; as a multiplier it was spent by 049 over pre-116 bases only | **R3** |
| S4 chunk search | Certificate (no interval; author rejected Kangaroo) | None — transfer breaks here (145) | — |
| S5 OR reconstruction | Family `step5_*`, post-116 bases, chunks ≤ 80 bits | Same wide-chunk and literal-prior-base gaps as S1 | **R1, R2** |
| S6 steps + generation script | Family `step6_*` (byte order only); script unobtainable, habits unscored | RNG source / sampling call unscored after 049/092/145 | **R4 certificate** |

Why each residual is real, not a re-grid:

- **R1 wide chunk.** Seat 092's verdict: author-style embedding
  survives "for containers or chunks outside both sets (e.g. a flank
  built from the signed text, or a chunk wider than 80 bits)". Seat
  145 spent the signed-text flank but kept the 80-bit cap (its
  chunk widths assert `[63, 72, 80]`). A 96/128-bit field at shift
  361 still fits the 512-bit frame with flank bits on both sides
  **[PROVEN, arithmetic; asserted in `run.py`]**, so the prior
  shape does not itself forbid wider chunks. No earlier seat embeds
  a >80-bit chunk in a wide container (088's 128s are wallet
  serialization chunk sizes, not bitfield chunks).
- **R2 literal prior flank.** The most author-faithful flank
  material is the prior `minKey`/`maxKey` themselves. Seat 092 spent
  them with pre-116 chunks (361 and all-shift); seat 145's step1
  containers and step5 bases deliberately exclude them (post-116
  only), and its step6 touches prior-min only with byte-reversed
  chunks at 7 shifts. Prior flank × post-116 chunk, big-endian, at
  361/all-shift and as a reconstruction base, is unspent.
- **R3 `v = 37` multiplier.** The announcement record (049) carries
  `v = 37`, explicitly "not a power of two" **[CLAIM, 049]** — a
  herd-offset parameter, i.e. a multiplier-shaped constant. Seat
  049 spent author constants {37, 80, 128, 256, 361, 511} as affine
  multipliers over four pre-116 bases; seat 145 used 37 only inside
  the shift set, where `2^37` scaling is a different operation from
  `×37` **[PROVEN, arithmetic]**. Post-116 values under `×37` /
  `×37⁻¹` are unspent.
- **R4 script gap.** The corpus is exactly two puzzles, one prior
  (049) **[CLAIM, author catalogue]**. The 2024-11-04 generation
  script was not retrieved by 049, 092, or 145; RNG source and
  sampling call therefore cannot be scored by any candidate family
  — there is no seed, call, or idiom to test against. This is a
  record-access problem (live-browser fetch of Bitcointalk topic
  1306983 around 2024-11-04), not a candidate problem, and this
  seat certifies it as such instead of inventing script habits.

## Candidate families (counted)

Every unique candidate is checked as `k` (point == R), `d`
(point == Q), and `c` (`v·R == Q`), with x-only matches reported
as negated roles; two window multiplications per unique candidate
(seat 138/145 pattern, KAT-checked against `oracle.mul_jac` for
both bases G and R).

| Family | Construction | Generated |
|---|---|---:|
| `r1_wide361_replace/xor/add` | 3 containers (text head/tail 64 B, `z‖H`) × 12 wide chunks (z/text/H head/tail at 96 and 128 bits) × 3 ops at shift 361 | 108 (36/op) |
| `r1_wide_allshift_replace` | `z‖H` × 2 chunks (`z_head128`, `text_tail128`) × every shift fitting a 512-bit frame (385 each), replace only | 770 |
| `r2_prior361_replace/xor/add` | Prior min/max × 4 post-116 80-bit chunks (z/text head/tail) × 3 ops at shift 361 | 24 (8/op) |
| `r2_prior_allshift_replace` | Prior-min × 2 chunks (`z_head80`, `text_head80`) × every fitting shift (433 each), replace only | 866 |
| `r2_prior_base_add/sub/xor` | Prior-min base × 4 post-116 chunks × shifts {0} ∪ author set × 3 forms | 84 (28/form) |
| `r3_v37_pair` | 126 ordered pairs (14 values, ≥1 post-116, seat-145 set) × {×37, ×37⁻¹} on `X − Y` | 252 |
| `r3_v37_affine_new` | 6 post-116 values × {×37, ×37⁻¹} × 9 offsets {0, ±1, 17, 80, 361, 511, ±s} (049 offset set) | 108 |
| R4 corpus certificate | Step audit table printed; no candidates | 0 |

Total generated **2,212** (asserted per family and in total);
unique ≤ generated, printed by CI; `ec_muls = 2 × unique`
asserted. Expected on a negative: anchors/KATs clean, `hits=0`,
exit 0, well under 60 s (≤4,424 window multiplications). Controls
asserted: prior interval + OR reconstruction to prior pubkey,
header 39, `s` bytes all odd/distinct/71-bit, sel9 all arm A with
low bytes == H body, exact-text recovery, `37` not a power of two
with inverse round-trip, window/embed KATs, wide-field frame fit.

## Traps and honest limits

- **n=1 prior, weak throughout.** Every family tests "author reused
  a sub-shape 145 left open", not a documented Phy fact. A negative
  closes exactly the containers/chunks/shifts/forms in the table.
- **R1's width choice is bounded, not predicted.** 96/128 are the
  next byte widths above 80 that keep both flanks at shift 361;
  nothing in the record predicts them. Widths above 128, and
  all-shift forms for the other ten wide chunks, stay unspent by
  design — spending them would be grid-widening without a named
  construction, which 145/150 forbid. The certificate below is
  therefore "no remaining *named* bounded family", not "every
  conceivable embedding excluded".
- **R2 overlap is deliberate and measured.** Prior-min all-shift
  with new chunks is adjacent to 092's prior-min all-shift with old
  chunks and 145's step6 LE embeds; chunk material or byte order
  differs in every case. Global dedup prints unique counts, so
  internal overlap (e.g. shift-361 cells regenerated by all-shift
  families) is measured, not hidden.
- **R3 attribution caveat carries over.** The `v = 37` record comes
  from announcement-post text whose author headers the fetch
  stripped (049's caveat); it is weaker evidence than the interval
  facts. `×37` on a difference is also not the prior's documented
  normalisation (`×2⁻³⁶¹`); it tests the herd parameter as a scalar
  multiplier, nothing more.
- **R4 certifies a gap, not a fact about the script.** "Unscored"
  means this programme cannot test RNG/sampling habits, not that
  they are irrelevant. If the script is ever retrieved and shows a
  specific idiom, this certificate is the revival trigger for one
  cheap re-scoring seat.
- **Transcription conditional.** H/arm-A inputs rest on the
  community transcription (weakened, not removed, by seats
  114/131/134; 142 conditional). The `z`/text/prior inputs are
  transcription-free.
- **Negated hits are real hits** (`k_negated` etc.): the negation
  is then the true scalar and the pair follows by the signature
  equation. `hits=` counts HIT lines.

Keyword-kwarg trap grep over `run.py`: clean except legitimate
`newline=`/`encoding=` (verified by grep before delivery;
parse-checked only, no local execution). No f-strings in `run.py`.

## Verdict (CI-pending)

Read the CI printout as: anchors/KATs clean plus a
`HIT family=… role=…` line solves the puzzle (scalar never printed
or committed). KATs clean with `hits=0` excludes: 96/128-bit chunk
embedding in the named containers at 361 and (two chunks) at all
shifts, literal prior flank/base paired with post-116 chunks, and
`v = 37` multiplier normalisation/affine forms over post-116
values. Combined with 049/092/145 and the R4 certificate, that is
the **author-corpus exhaustion certificate**: the step map is
closed (7/7 steps, 3 certificates + 4 families in 145, 4 named
sub-step residuals closed here), the corpus is one prior puzzle,
its script is unobtainable with available tools, and prior-shape
transfer has no remaining named bounded family. Coordinator:
record per-family generated/unique and HIT/`hits=0` here after the
CI run before any "not found" claim.

## Next

1. If negative: retire prior-puzzle transfer / author-corpus
   analogy as a lane, finally (049/092/145 recommendations, now
   with wide chunks, literal prior flanks, and the `v = 37`
   multiplier actually covered). Do not widen grids without a
   named construction that predicts them.
2. Sole revival trigger: retrieval of the 2024-11-04 generation
   script (live-browser fetch of topic 1306983). If it shows a
   specific sampling/flank idiom, one cheap seat re-scores transfer
   against author code instead of documented shape; otherwise the
   lane stays closed.
3. Otherwise return to Batch 16 lanes (151 author pack, 152
   transcription truth, 153 P1 fingerprint fit) — the transcription
   conditional underlies more dead families than this prior ever
   did.
