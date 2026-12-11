# Seat 015 — Algebraic role of H, the inside-out point

Status: **designed, CI-pending.** No local execution was performed (law).
Counts below are the exact counts `run.py` is constructed to print
(dedup-dependent counts are labelled); verdicts marked
"refuted (CI-pending)" become refuted only when CI prints
`notable_relations=0` and `hits=0` on the integrated commit.

## Hypothesis

H = `031dffd7ff0d400f0afcc3fdcefc0d400f0da10f3a390f77ff0d400f68fe0d080f`
is proven reproduced byte-for-byte (seat 003): the 9 significant `s`
bytes are 1-based positions (11, 41, 43, 91, 137, 161, 171, 177, 217)
into the 256-emoji in-out A,B draw order, selected emojis read in
ascending draw order, each codepoint contributes its low byte
(32 codepoints total), prefix `03`. H is on-curve, H ≠ R (x_H ≠ r,
both R parities), H ≠ Q (target pubkey `02425afd…6650eb`).

Candidate roles, and the test that decides each:

| Role reading | Algebraic form | Test in `run.py` |
|---|---|---|
| H is the nonce point / target in disguise | H = ±R, H = Q | direct equality, x_H mod n vs r |
| H = k·G + Q (commitment to k offset by Q) | H − Q = R | named check + a·H+b·Q combos |
| H = (k±d)·G, H = Q±R, 2H = Q+R, … | small-coeff relation among H, Q, R | triple combos a,b,c ∈ −4..4 |
| H = d·H2 or k·H2 for a structured H2 | a·H = b·Q / b·R / b·G, small a,b | pair combos a,b ∈ −16..16 |
| Checksum / shifted pubkey | H = Q + c·G, small c (also H±Q, H±R, 2H−Q, … vs c·G/c·Q/c·R/c·H) | small-shift tables, c ∈ −512..512 |
| h = k, d, s·k, r·d, z, s, r, x_H, y_H, ratios/inverses | c·H / c·Q / c·R hits a target; c·G = H/Q/R | structured multiples + scalar candidates |
| H plays R's or Q's part in ECDSA | s·H = z·G + r·Q; s·R = z·G + r·H; recovery r⁻¹(s·H − z·G) = Q | 5 z variants × 5 equations |
| x_H is a structured scalar in r, s, z | x_H = expr(r,s,z); a·x_H + b·r + c·s = 0 | scalar equalities + linear sweep |
| H is a checksum (redundant, error-detecting) | perturbation behaviour | §5 sensitivity analysis |

One reading is untestable in general and is noted, not chased:
H = d·H2 for an *arbitrary* H2 is a tautology (H2 := d⁻¹·H always
exists). Only structured H2 (small multiples/ratios of G, Q, R, or
signature-scalar multiples) carries information, and that is what
the combo/scaled sweeps cover.

## Method (`run.py`)

Pure stdlib, deterministic, `oracle.mul_jac` counted, exit 0 on
negative, a hitting scalar is never printed (`HIT` + count only).

1. **Bounded combos.** a·H+b·Q, a·H+b·R, a·H+b·G for a,b ∈ −16..16
   (1,089 each) and a·H+b·Q+c·R for a,b,c ∈ −4..4 (729):
   **3,996 combos**, each compared against {∞, G, Q, R, −R, H, −H,
   −Q} and x mod n == r. Identity-forced combos (e.g. 0·H+1·Q = Q)
   are excluded from the notable count. Ten named readings
   (H−Q=R, H=Q+R, …) printed explicitly. Multiples are built by
   repeated affine addition — no scalar muls.
2. **Structured multiples + ECDSA equations.** 22 structured
   scalars (s, r, inverses, s/r, r/s, x_H, x_H⁻¹, y_H, −s, −r, s²,
   r², 2, 3, 9, 256, 5 z variants) × bases {H, Q, R} = **66
   checks** against the target set + x mod n == r. Then **25
   equations** (5 z variants × {baseline s·R=z·G+r·Q, H-as-R,
   H-as-Q, H-as-both, recovery-with-H-as-R}); baseline is expected
   false throughout, since exact signed bytes are still open.
3. **Scalar candidates.** 56 candidates by construction (x_H/y_H
   transforms: negation, inverse, ±/xor/×/÷ with r and s, byte-/
   nibble-/bit-reversal, hi/lo halves, chunk xor-fold; positions
   packed BE/LE; codepoints as 3-byte-BE and UTF-8 ints; z and
   x_H⊕/±z per variant), deduped mod n. Each gets one mul and four
   tests (as d: c·G=Q; as k: x(c·G) mod n = r, z-free; as h:
   c·G=H; c·G=±R), plus d derived from c-as-k for each of the 5 z
   variants by point arithmetic (**280 derived-d checks** at 56
   candidates). Separately: **33 direct scalar equalities**
   x_H vs expressions in r, s, z, and **4,912 small-coefficient
   linear relations** a·x_H+b·r+c·s ≡ 0 (mod n), a,b,c ∈ −8..8.
4. **Small-shift commitment.** 8 difference points {H−Q, H+Q, H−R,
   H+R, 2H−Q, 2H−R, H−2Q, H−2R} against c·base for base ∈
   {G, Q, R, H}, c ∈ −512..512, via incremental-multiple tables:
   **32 lookups** over 4×1,025-entry tables.
5. **Perturbation sensitivity** of the 9 selected emojis (codepoint
   sequences embedded from seat 003's table; body reconstruction
   asserted equal to x_H bytes in-script):
   - single low-byte substitutions (+1, −1, xor 1, set 00, set FF
     per byte, skipping no-ops): **157 variants**, on-curve count,
     x == r / x == target-x counts, total bit flips;
   - skin-tone changes at the 7 tone sites × 4 alternative tones:
     **28 variants**, on-curve count;
   - modifier removal (22 modifier/tone codepoints): body shrinks
     to 31 bytes; zero-pad-left/right on-curve counts and how many
     bytes differ from the original body after padding (suffix
     shift);
   - VS16 insertion after each emoji (9 variants): body grows to
     33 bytes; first-32-bytes on-curve count;
   - emoji-block adjacent swaps + full reversal (9 variants, all
     length-32): on-curve count, bytes-differing min/max;
   - emoji-block replacement by another selected block (72
     variants, 18 of them length-32): on-curve count;
   - every unique perturbed x (byte + tone variants, ≤185) also
     oracle-tested as d and as k.

Total scalar multiplications ≈ 370 by construction (66 scaled +
14 equation + 5 z-points + 56 candidates + 56 derived-d bases +
≤185 perturbed); exact count printed. Runtime well under the
~45 s budget (seat 001 ran 1,854 muls in a few seconds).

## Perturbation reading (analytic, CI confirms the counts)

- **Substitution is byte-local.** Changing one emoji's tone or one
  codepoint changes exactly 1 of the 32 body bytes. There is no
  avalanche: the error stays in its byte, so a wrong tone is in
  principle localisable — but nothing in H flags *which* byte is
  wrong.
- **Length is fragile.** The body is exactly 32 bytes because the 9
  selected emojis carry exactly 32 codepoints. Removing or adding
  one modifier (tone, ZWJ, VS16, gender sign) breaks the length
  and shifts every subsequent byte; the result is not a point at
  all without an arbitrary padding/truncation convention.
- **On-curve is a 1-bit check, not a checksum.** A random 32-byte
  x is on secp256k1 with probability ≈ 1/2, so the perturbed
  variants are expected to land on-curve about half the time (CI
  prints the exact rates; ≈78/157 byte variants, ≈14/28 tone
  variants expected). H carries **zero redundancy**: 32 bytes
  exactly fill x, and the `03` prefix is one parity bit. A
  checksum/commitment designed for verification would be short and
  redundant; H is a full-width container. Conclusion: **H is not
  checksum-like; it is a fragile exact-length container whose only
  error detection is the ≈1-bit on-curve condition.**
- Corollary on construction: exact length 32 *and* on-curve
  together are unlikely to be pure accident if the author picked
  the 9 positions freely — but both are cheap to arrange (search
  position sets / emoji choices until codepoint count is 32;
  on-curve then costs ~2 tries in expectation). So H was plausibly
  *deliberately assembled as a point*, while its algebraic role
  remains the open part. On-curve alone (1 bit) cannot distinguish
  deliberate assembly from coincidence; the exact-32 length is the
  stronger signal, and it is already proven by seat 003.

## Verdicts per sub-hypothesis (all CI-pending)

- H = ±R / Q / G, x_H mod n = r: **refuted already by the
  constants** (x_H ≠ r, H ≠ Q); printed for the record.
- Small-coefficient relations among H, Q, R, G (incl. H = k·G+Q,
  H = Q±R, small-ratio d·H2 / k·H2): **refuted (CI-pending
  `combos_notable=0`)** over 3,996 combos.
- Signature-scalar multiples and H-as-R / H-as-Q in the ECDSA
  equations: **refuted (CI-pending)** over 66 scaled checks + 25
  equations.
- x_H / y_H-derived scalars as d, k, or h, and d derived from them
  as k: **refuted (CI-pending `hits=0`)**; x_H as a small linear
  combination of r, s: **refuted (CI-pending)** over 4,912 triples.
- Small-shift commitment (H = Q + c·G etc., |c| ≤ 512):
  **refuted (CI-pending)**.
- H as checksum: **refuted analytically** (zero redundancy,
  byte-local substitution, length-fragile, ≈1-bit on-curve check);
  CI perturbation counts are the measurement.
- H as deliberately assembled point of unknown role: **open,
  favoured** if all above print 0 — the assembly (exact 32
  codepoints, modifiers load-bearing) looks designed, but no
  small/structured algebraic relation to R, Q, G, r, s, z exists
  in the searched space. Remaining live readings: h is itself
  image-encoded elsewhere (H is a container/checkpoint, not the
  secret), H is a decoy, or the relation uses a quantity not yet
  pinned (exact z, full-256 stream, complementary 247 emojis).

Expected final lines: **`notable_relations=0`, `hits=0`**, exit 0.

## Next step

If CI confirms all-zero: stop treating H as an algebraic object and
treat it as a *format proof* — it proves the reading rules (s bytes
= 1-based positions, draw order, codepoint low bytes, modifiers
load-bearing). Apply those exact rules to the full 256-emoji stream
and to the complementary 247 emojis, and test the resulting
streams/scalars as k via the z-free r-match (seat 001/010
construction order: k is hidden, d is derived). In parallel, pin
exact z; with z known, H-as-R/H-as-Q equations and d-from-k become
decisive instead of variant-relative. If CI instead prints a
notable relation, that relation — not more searching — is the lead:
report it to the coordinator before extending the coefficient range.

Keyword-kwarg trap grep (`pass=`, `from=`, `class=`, `global=`,
`import=`, `return=`): clean, no occurrences in `run.py`; no
f-strings used at all.
