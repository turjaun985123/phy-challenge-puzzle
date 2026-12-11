# Seat 128 — Second-channel inventory closure audit

Status: **designed, CI-pending.** No local execution was performed
(CI-only law). Counts below are exact by construction; unique counts,
the IDAT length census and the verdict become final only when CI
prints them. A hit prints `HIT` + family + role only — never the
scalar, never a WIF.

Context at HEAD `619409e`: key hits 0; seat 116 recovered the exact
signed text and `z`, so P6 second-channel-`z` necessity is dead and
any found `k` yields `d` by direct algebra; `c` is retired as a lead
and checked only in the standard `k`/`d`/`c` oracle role.

## Hypothesis

Every named second channel — PNG container, PNG pixels/grey, PGP
packet, coin, `r`/hash160/pubkey-x, headline, date, cracking face —
is either already spent in the ANALYSIS.md dead list, gate-blocked
by a pre-registered rule, or carries exactly one small bounded
residual form its own seat named as unspent. If those residual forms
also miss as `k`, `d` and `c`, second-channel hunting closes: no
channel remains with a named, bounded, untested reading, and further
seats need a new pointer (author input, transcription ground truth,
or a signal anomaly), not another widening. **Audit completeness is
conditional on dead-list accuracy** — the certificate asserts its
seat references verbatim in ANALYSIS.md, but it cannot re-prove the
seats it cites — and, where a family reads transcription rows,
conditional on the single community transcription.

## Method (`run.py`, CI only, pure stdlib, deterministic)

1. **Anchors (proven facts only):** header 39; `s` bytes
   `5b890b292ba1abd9b1`, all odd, sel9 positions
   11, 41, 43, 91, 137, 161, 171, 177, 217 all arm A reproducing
   the H body byte-for-byte, H on-curve; arms 128/128; U+1FAEB
   absent from every transcription row; headline/date/separator
   provenance strings present in PUZZLE.md; seat-116 `z` recovery
   and `c`-retirement needles present in ANALYSIS.md.
2. **Closure certificate:** eight channel rows (table below), each
   with forms spent, seat references and a residual disposition.
   Every needle string is asserted present verbatim in ANALYSIS.md
   text before any candidate is generated, so the certificate
   cannot silently cite a dead-list entry that is not there.
3. **Residual families:** only forms a prior seat explicitly named
   unspent, or the exact mirror of a grid that excluded a channel
   half by design. Each unique scalar gets two Jacobian
   multiplications: against `G` for `k` (`x(kG) mod n == r`) and
   `d` (compressed `kG` == target), against `R` for `c`
   (`c·R == Q`). Global dedup by scalar value; zero scalars counted
   invalid, never checked.

## Closure certificate (asserted against ANALYSIS.md)

| Channel | Forms spent | Seats | Residual disposition |
|---|---|---|---|
| PNG container | chunk inventory, filter stream (all type 2, entropy 0), bounded IDAT windows/exact, ancillary payloads (none: IHDR + 412 IDAT + IEND only) | 010/036/063/064/069 | `idat_length_windows` tested here; exhaustive IDAT/filtered-pixel windows and DEFLATE internals excluded as grinding / hand-crafted-container claims (069 residual), not bounded forms |
| PNG pixels/grey | residual cells + LSB paths, font/grey lookup gate (no signal, zero candidates), centroid residuals, mean/modal/centre/median/min/max grey, colour, ink coverage, distinct-grey/entropy | 016/024/029/031/036/046/063/078/085/098/117 | no bounded unspent form named; stride-1, RGB-level distinct count and off-grid scales (117 residual) are widenings of dead families, not a named form |
| PGP packet | plaintext `.\n` pointer; packet selectors, XOR/add/sub pads read BE, direct tiled/truncated/whole-integer; three-artifact combinations | 007/058/099 | `pgp_pad_reverse_le` tested here (058 named pad-minus-base and LE pad readings unspent; its bases were arm-A only, so the arm-B base gets the full op × endian grid) |
| Coin | interior sector/colour/LSB streams, colour channels, tick-alignment census — gate failed, attempts=0 | 040/064/085/119 | **gate-blocked, not dead:** tick/rim scalar streams were not authorised after the 119 gate failure and are not generated here; G-channel sector means and the rim annulus (064 residual) remain named residuals needing their own gated seat |
| `r`/hash160/pubkey-x | byte/nibble/pair selectors, pads over H/sel9 bases, direct scalars | 054 | `output_selector2` tested here (054 named selector-of-selector unspent); 16-bit pair readings collapse to byte selectors (value mod 256) or the xor-pair op, both already dead |
| Headline | byte pads/constants, extraction parameters on full/arm-A streams; wording is `z`-fodder inside the exact signed text | 040/065/116 | `headline_armb_param` + `headline_armb_digit` tested here (065 excluded arm B by design, named it residual) |
| Date | byte pads/constants, digit parameters/walks on full/arm-A streams; `z`-fodder in exact signed text | 040/065/116 | same arm-B mirror grid as headline |
| Cracking face | identified U+1FAEB (Emoji 18.0), absent from transcription, UTF-8 pad, meta xor, author-post context census | 008/019/040/077/091 | `cracking_codepoint` tested here (codepoint bytes and ascii name as direct/pad/selector were unspent); referent still unassigned, no data role claimed |

The four `UNASSIGNED_STRICT` elements (headline, date, coin,
cracking face) stay unassigned by this audit either way: a negative
here removes their last named bounded data readings, it does not
assign them a role. Strict "no useless information" stays falsified
conditional on the dead list.

## Residual families and counts (exact by construction)

| Family | Construction | Generated |
|---|---|---:|
| `pgp_pad_reverse_le` | 25 packet subsets (seat 058 list, re-derived from parsed packets) × 3 pad forms (tile, reversed-tile, right-aligned) × readings: 4 bases × 5 unspent readings (xor/add/sub-base read LE; sub-pad BE/LE) + arm-B base × 8 (full op × endian grid) | 2,100 |
| `headline_armb_param` | seat 065 grid mirrored to arm B: 2 streams (arm-B first-codepoint, arm-B all-codepoint low bytes) × 9 starts × 7 steps × 2 signs × 3 counts × 5 bit rotations, collect-then-step, big-endian | 3,780 |
| `headline_armb_digit` | 2 arm-B streams × 4 digit sequences (`20260605`, `2022`, `0605`, `191546`) × 2 offsets × 9 starts × 2 signs × 2 rotations, 32 bytes picked | 576 |
| `output_selector2` | 3 sources (`r`, hash160, pubkey-x) × 3 maps (skip-zero, wrap-zero, shift) × 2 orders × 2 row streams × 10 scalar forms; stage-1 selected low bytes (first source-length bytes) re-used as stage-2 selector bytes under the same map/order/stream | 360 |
| `cracking_codepoint` | 5 sources (codepoint BE `01faeb`, LE, `cracking face`, `CRACKING FACE`, `U+1FAEB`) × (8 direct + 30 pads over 5 bases × 3 ops × BE/LE + 80 selector: 2 maps × 2 orders × 2 row streams × 10 forms) | 590 |
| `idat_length_windows` | PNG chunk walk with CRC and sha256 asserted; 3 byte streams over the 412 IDAT chunks (length low byte, length mid byte, chunk-offset low byte) × 381 windows × BE/LE | 2,286 |
| **Total** | asserted per family and in total | **9,692** |

Scalar forms (selector families): first-32/right-pad, last-32/
left-pad, tile-to-32, fold-xor-32, each BE and LE, plus whole-stream
integer mod `n` BE/LE — the seat 054 reduced set. Unique ≤ 9,692 by
construction; oracle multiplications exactly 2 × unique (asserted),
≤ 19,384 — inside the seat budget by comparison with seat 117
(16,632 generated, ≤ 33,264 multiplications). No PNG pixel decode is
performed; the container family is a chunk walk only.

## Verdict (CI-pending)

- `HIT family=… role=…` → that residual form carries the unknown in
  the named role; report to the owner privately, scalar withheld.
  A `k` hit now completes the solve by algebra against seat 116's
  exact `z`; a `d` or `c` hit likewise closes it directly.
- `hits=0` with certificate needles asserted → every second channel
  is spent, gate-blocked (coin ticks), or closed in its last named
  bounded residual form, **conditional on dead-list accuracy** and
  on the transcription where rows were read. P6 channel-hunting is
  then closed as a programme: remaining named residuals are only
  widenings (stride-1/RGB grey, exhaustive container windows,
  DEFLATE internals, sliding PGP windows over arm streams beyond
  the bases used here) or gated lanes (coin rim/G-sector), none of
  which justifies a seat without a new signal or author pointer.
- Any anchor/certificate/CRC/sha256 assert firing → the artifact or
  dead list does not match the recorded state; that is itself the
  finding and no closure claim counts until it is explained.

## Traps and honest limits

- **No guessed asserts:** asserted values are proven in ANALYSIS.md
  or prior FINDINGS (sel9/H, packet tags/lengths/salt/checksum,
  IHDR + 412 IDAT + IEND, asset sha256) or exact by construction
  (family counts). Stream lengths, IDAT length census and unique
  counts are printed, never asserted.
- **Gate discipline:** seat 119's failed gate is respected — coin
  tick/rim streams are reported gate-blocked, not quietly generated
  here under an audit label.
- **Overlap honesty:** `zero_iv16` pads and skip/wrap coincidences
  regenerate some already-dead scalars (e.g. bases themselves);
  global dedup counts them once and they are not claimed as new.
  The new content is the conjunction of channel × unspent reading.
- **Transcription conditional:** PGP/headline/output/cracking
  selector families read seat-002 rows; a coherent transcription
  error in picked positions defeats them, as in every prior seat.
  The IDAT family is transcription-independent.
- Keyword-kwarg trap and split-string trap: no keyword argument
  named like a keyword anywhere in `run.py`; no f-strings in
  `run.py`; counts are asserted from construction arithmetic, not
  measured locally (no local execution).

## Next step

Integrator: run CI, paste the `certificate`, `family=` and
`total_generated` lines into ANALYSIS.md. If `hits=0`, record the
second-channel closure certificate (conditional on the dead list)
and spend no further seat on PNG/PGP/coin/`r`-hash160/headline/
date/cracking-face channel hunting without a new pointer; the
coin rim/G-sector gated lane and transcription ground truth are
the only named re-openers. If `HIT`, owner-only handling per law.
