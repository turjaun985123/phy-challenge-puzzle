# Seat 001 — Signature algebra / backward construction

Status: **designed, CI-pending.** No local execution was performed (law).
Every count below is the exact count `run.py` is constructed to print;
verdicts marked "refuted (CI-pending)" become refuted only when CI prints
`hits=0` on the integrated commit. Community claims are labelled as claims.

## The equation and the one hard constraint

ECDSA: `s = k^-1 (z + r d) mod n`, where `r = x(k·G) mod n`, `d` is the
prize key, `z` is the Bitcoin signed-message digest of the exact text,
header 39 / recid 0, so `R = k·G` has `x = r` exactly and even `y`.

Published: `r` is full-width (255 bits), `s = 23 zero bytes || 5b890b292ba1abd9b1`
(71 bits). For a uniformly random `s`, `P(s < 2^72) ≈ 2^-184`. The tiny `s`
was therefore **chosen**, not computed and not ground. That single fact
decides the construction order, because `r` is not an independent variable:
whoever fixed `r` fixed the point `R`, and only someone who knows `k`
(the discrete log of `R`) or who solves for `d` afterwards can complete a
valid signature with a chosen `s`.

Rearrangements (all verified in-code on a synthetic triple):
`d = (s·k − z)·r^-1`, `k = (z + r·d)·s^-1`, `z = s·k − r·d (mod n)`.

## Construction hypotheses, ranked for a 3-day author build

| # | Author fixes first | Solves for | Feasible? | Where hidden data lives |
|---|---|---|---|---|
| H1 | `k` (from image), `s` (9-byte payload), message/`z` | `d = (s·k − z)·r^-1`, then funds `Q = d·G` | **Yes — trivial script.** `r` falls out of `k`. | **`k` in the image.** Solver: image → `k` → `d` in milliseconds (fits the author's "~4 ms", "no hashing" beyond the signature digest itself). |
| H2 | `d` (from image), `s`, message/`z` | `k = (z + r·d)·s^-1` | **No.** `r = x(k·G)` depends on the unknown `k`; this is a fixed-point / discrete-log problem, ~2^256 work. | — |
| H3 | `k`, `d`, `s` | `z = s·k − r·d`, then a message with that digest | **No.** Double-SHA256 preimage, ~2^256; also contradicts "no hashing". | — |
| H4 | `k`, `d`, message (normal signing), grind tweaks until `s` tiny | `s` computed | **No.** Each tweak succeeds with probability ≈2^-184. | — |
| H5 | Point `R` only (e.g. assembled from emoji bytes, `k` unknown even to author), `s`, message | `Q = r^-1(s·R − z·G)` by recovery, fund `Q` | Constructible, but then **nobody** knows `d` unless `R` was built with a known discrete log — which collapses to H1 with `k` encoded in the image construction. Pure point-only `R` leaves the solver a discrete log (the Kangaroo reading the author explicitly rejected). | `k` as the construction recipe of `R`. |
| H6 | `d` and `k` both image-derived, `s` chosen | `z`, then message | **No**, same preimage wall as H3. If both were image-derived and `s` computed, H4's 2^-184 wall applies. | — |

**Verdict: H1 is the only simple feasible construction (proven as a
feasibility argument; the identity of `k`'s encoding remains open).**
Consequences the rest of the batch should exploit:

1. The image most plausibly encodes **`k`, not `d`**. A seat that produces
   a candidate scalar should test it as `k` first: `x(candidate·G) mod n == r`
   is a **z-independent** nonce check — it works even though the exact
   signed-text bytes are still unrecovered (8,192 layouts failed).
2. Extracting `d` from a found `k` still needs the exact `z`. So exact
   signed bytes remain a hard prerequisite for the final step, not a
   nicety. (Unless the image encodes `d` too, which H6 argues against.)
3. The 9 significant `s` bytes are a chosen payload — plausibly indices
   selecting emojis/bytes that assemble `k` (community claim, unconfirmed),
   or a checksum/selector. `s` itself as `k` or `d` is tested here.
4. The community point claim `031dffd7…0d080f` (UNCONFIRMED) cannot be `R`
   (its x ≠ `r`) and is not `Q`. If real, it is an intermediate point whose
   discrete log is known by construction, or a decoy/artifact of reversed
   UTF-8. This seat checks: on-curve, equals `R`/`Q`, `x mod n == r`,
   substituted for `R` in recovery over all 5 z variants, and whether any
   candidate scalar below generates it.

## What a `k`-candidate source must look like

- A full-entropy 256-bit scalar, or a point built from known scalars
  (known discrete log). 256 emojis × 1 byte each, or 9 `s`-indexed emojis
  whose UTF-8/skin-tone bytes assemble ~32 bytes, both fit the size.
- Deterministic and exact: one wrong byte gives a wrong `k`, and the
  nonce check `x(k·G) == r` is an all-or-nothing oracle — which is good:
  any proposed transcription/order/normalization can be falsified in one
  multiplication, with no dependence on `z`.
- Not a small/guessable formula: the classes below (constants, dates,
  φ-fractions, ASCII phrases, byte reorderings) are exactly the cheap
  sources a 3-day author might have used instead of the image; refuting
  them (CI-pending) pushes all weight onto the image encoding.

## Method (`run.py`)

Candidate scalars from published constants only, each tested as `d`
directly, as `k` via the nonce check (plus point equality vs `R` and vs
the community-claim point), and as `k` with `d` derived for each of the
5 documented z variants (`oracle.text_variants()`). Derived-`d` checks
use point arithmetic `d_z·G = (s·k·r^-1)·G − (z·r^-1)·G`, so each
candidate costs 2 scalar multiplications + 5 affine adds instead of 6
multiplications. A hitting scalar is never printed — only `HIT`.

Structural checks: header/recid, bit lengths, `s` byte sum/xor/distinct
count, probable-primality of `s` and `r` (Miller–Rabin, 12 bases),
`s/2^72` as float, first 16 continued-fraction terms of `s/2^72` and
`r/n`, `R` reconstruction from `r`/recid (on-curve, `x == r`, even `y`),
pubkey recovery over the 5 z variants, community-point relations above,
synthetic rearrangement roundtrip, and two φ-structure searches:
(a) is `s`/`r`/target-x exactly `floor(frac(n·α)·2^m)` for
α ∈ {φ, 2−φ}, `m ∈ {71, 72}` (for `s`), `n = 1..100,000`;
(b) closest `frac(n·α)` to `s/2^72` for `n = 1..256`, reported as the
bit-length of the scaled difference (256 = no closeness).

## Exact designed counts (what CI should print)

Candidates by category:

| Category | Count | Contents |
|---|---:|---|
| constants_algebra | 14 | `s, r, s^-1, r^-1, r/s, s/r, n−s, n−r, r+s, r−s, s−r, r·s, s², r²` |
| small_dates_prize | 26 | 1,2,3,8,9,17,23,32,39,64,128,256,512,1024,2048, 8000, 800000, 2022, 2026, 60605, 20260605, 20260621, 20260729, 20260813, 20260915, 20261118 |
| s_bytes_orders | 30 | 9 rotations + 9 reversed rotations + nibble-swap + bit-reverse + tile-to-32 BE/LE + `s << {8,16,32,64,96,128,160,184}` |
| r_bytes_orders | 21 | BE, LE, nibble-swap, bit-reverse, 6 rotations, 6 reversed rotations, hi/lo halves, hi^lo, hi+lo, hi·lo |
| phi_fractional | 640 | `floor(frac(n·α)·2^m)`, α ∈ {φ, 2−φ}, n=1..64, m ∈ {32,64,72,128,256} |
| ascii_phrases | 60 | 20 key phrases × {BE, LE, tile-to-32 BE} |
| published_points | 11 | claim-x constructions (8) + target-x constructions (3) |
| continued_fraction_convergents | 80 | first 10 convergents of `s/2^72` and `r/n` × {p, q, ⌊p/q·2^128⌋, ⌊p/q·2^256⌋} |
| fibonacci_lucas | 18 | F_m and Lucas L_m, m ∈ {8,9,16,23,32,39,64,128,256} |
| byte_chunks | 23 | s 3-byte chunks BE/LE (6), s single bytes (9), r 8-byte chunks BE/LE (8) |
| **total_candidates** | **923** | |

Checks: `direct_d_tried=923`, `nonce_k_tried=923`,
`claim_point_tried=923`, `r_point_tried=923`,
`derived_d_tried=4615` (923×5 z variants),
**`candidate_comparisons=8307`**.
**`scalar_multiplications=1854`** (2×923 candidates + 5 z-points + 1
recovery `a_point` + 1 claim-scaled + 1 synthetic; **1853** if the
community-claim point is not on the curve, in which case
`claim_as_R_recovery_tried=0` instead of 5).
φ-floor search: `iterations=200000`, `comparisons=800000`;
closest-φ search: `comparisons=512`.
Recovery over z variants: 5 tried, expected `recovery_target_matches=0`
(these 5 are a subset of the 8,192 layouts already known to fail).
Expected final line: **`hits=0`**, exit 0, runtime a few seconds
(1,854 Jacobian multiplications + 4,615 affine adds, pure Python).

## Verdicts per sub-hypothesis

- H1 (k-first, d solved, k hidden in image): **open, strongly favoured**
  — only feasible simple construction; awaiting a `k` candidate source.
- H2/H3/H4/H6: **refuted as construction routes** by the feasibility
  argument above (fixed-point/preimage/2^-184 grind), independent of CI.
- H5 (point-only R): **open but collapses to H1** unless the author
  deliberately made a puzzle whose key nobody knows, which contradicts
  the "~4 ms smart approach" claim.
- Simple-formula `k`/`d` (all 923 candidates above, incl. `s` itself,
  φ-fractions to n=64, dates, ASCII phrases, byte reorderings):
  **refuted (CI-pending `hits=0`)**.
- `s`/`r`/target-x as exact φ-fractional floors with n ≤ 100,000:
  **refuted (CI-pending `phi_floor_search_matches=0`)**; closest-φ
  distance printed for the record, no threshold claimed.
- Community point as `R`/`Q`/recovery substitute: **refuted (CI-pending)**
  by x-coordinate mismatch already visible in the constants; on-curve
  status and recovery-substitution counts printed by CI.

## Next step

Feed any image-derived scalar candidate (seats 002/003/005/009:
transcription, s-index selection, normalization, structured grind)
through the z-independent nonce check `x(candidate·G) mod n == r` first —
one multiplication falsifies or confirms. In parallel, exact signed-text
bytes must be recovered, because a confirmed `k` only yields `d` via
`d = (s·k − z)·r^-1` with the true `z`. If a candidate ever prints `HIT`,
report seat 001 + HIT to the coordinator privately; never print the value.

Keyword-kwarg trap grep (`pass=`, `from=`, `class=`, `global=`,
`import=`, `return=`): clean, no occurrences in `run.py`.
