# Seat 138 (Batch 14) — Construction-order algebra with exact `z`

Status: **designed, CI-pending.** No local execution was performed
(CI-only law; write + grep + parse only). Equation counts are exact
by construction; generated/unique counts are printed by CI, never
guessed. The verdict becomes final only when CI prints it on the
integrating commit. A hit prints `HIT` + family + role only —
never a scalar value, never a WIF.

Labels: **[PROVEN]** in CI in a prior seat or arithmetic ·
**[INFERENCE]** follows from labelled premises.

## Hypothesis

Seat 130 ranked this lane eighth in Batch 14: structured `k`/`d`
relation families implied by the `s` equation with `z` known —
small-ratio and affine `k`–`d` relations beyond `c`, bounded and
pre-registered, `c` itself retired and not re-run. The premises
are now all proven: seat 116 recovered the exact signed text
(`joins=1222 trail=0 recid=0`, single LF after `online`, blank
lines at the other three sites, no trailing newline), seat 124
certified that text unique inside its residual axes, and seat 122
spent exact `z` on derived cross-role values, `z`-affine
transforms of 1,122 bases, pair/triple residuals and small-ratio
`c = p/q` for `p, q ∈ 1..32` — all negative. Seat 001's
construction analysis (H1: `k` fixed first, `s` chosen tiny,
`d = (s·k − z)/r` derived) is the frame.

With `(r, s, z)` all known, the signature equation
`s·k = z + r·d (mod n)` plus **one extra structured relation
between `k` and `d`** determines the pair `(k, d)` exactly:
linear relations give a 2×2 linear system, quadratic / inverse /
product relations give a quadratic in one variable (roots by
Tonelli–Shanks mod the prime `n`). This seat enumerates the
pre-registered relation forms below, solves each against the
signature equation, and oracle-checks every solved pair as `k`
(`k·G == R`) and as `d` (`d·G == Q`), with x-only matches
reported as `k_negated` / `d_negated` roles.

Honest prior, stated before the grid: **low.** Under H1 the
author fixes `k`, computes `r`, chooses tiny `s` and text `z`,
and `d` falls out generic — a small-coefficient affine relation
between `k` and `d` with a structured intercept would then hold
only by a ~2⁻²⁵⁶ coincidence, by grinding `k` until the relation
parameter landed structured (infeasible at these bounds), or by
encoding the relation parameter in the image instead of `k`
(the `c`-role shape, retired after seats 103/104/111 — and in
that shape the parameter would be a generic 256-bit value, not
a structured one). Imposing the relation *before* `k` is fixed
is a fixed-point problem, since `r = x(k·G)` enters the system
(seat 001, H2/H6). The value of the seat is closure: these
relation forms were `z`-blocked before seat 116, they are cheap
and exact to test now, and a negative removes "the pair itself
is structured" from the construction-order space so later seats
need not re-derive it.

## Method

`run.py` (deterministic, pure stdlib, no network, no
transcription input — this seat is transcription-free): exact
text re-derived from `oracle.SIGNED_TEXT` at seat 116's four
markers with uniqueness/word-for-word asserts; anchors assert
`oracle.recover_pubkey(EXACT_TEXT) == TARGET_PUBKEY`, the
identity `s·R − z·G = r·Q`, header 39, `s` bytes
`5b890b292ba1abd9b1` all odd, `s` bit length 71, `z ≠ 0`, and
seat 122's three excluded boundary values distinct. KATs gate
the verdict: 5-bit window multiplier vs `oracle.mul_jac`,
Tonelli–Shanks roots of known squares, quadratic solver on
known roots incl. a double root, linear solver round-trip on a
synthetic pair placed on the signature equation, and the
signature equation as its own relation returning singular.
Every generated pair is asserted to satisfy both the signature
equation and its defining relation before the oracle check;
every quadratic discriminant with no root is asserted a
quadratic non-residue (Euler criterion), so no root can be
silently dropped by a sqrt bug. Dedup is by `k` (`d` is then
fixed by the equation); both points are checked per unique
pair because a negated `k` or `d` is not implied by the other,
even though exact `k` ⇔ exact `d` follows from the identity.
Singular systems (determinant 0) and zero-scalar solutions are
counted and printed, never asserted away.

Structured intercept set `T` (23 slots, named in advance):
`0, ±1, ±2, ±3, ±9` (s-byte count), `17` (separator), `23`
(zero bytes), `32`, `39` (header), `128` (arm size), `256`
(emoji count), `2022, 2026` (headline years), `±s, ±r, ±z`.
All affine/linear families use the 22 nonzero slots only, so
**no generated pair is a pure-ratio `c` pair**: intercept 0 is
exactly the retired `c` form and seat 122's `p, q ≤ 32` grid
is not re-run in any parameterisation. Slope-0 relations
(`k` or `d` equal to a structured constant) are likewise
excluded as seats 001/122 territory.

## Families (equation counts, exact by construction)

| Family | Relation | Equations |
|---|---|---:|
| `linear_small_coeff` | `αk + βd = γ`, `|α| ≤ 12`, `1 ≤ β ≤ 12`, `gcd(|α|,β)=1`, `α≠0` (182 coefficient pairs), `γ ∈ T∖{0}` | 4,004 |
| `affine_d_of_k` | `d = (p/q)k + t`, `p ∈ ±1..12`, `q ∈ 1..8`, coprime (126 slopes), `t ∈ T∖{0}` | 2,772 |
| `affine_k_of_d` | `k = (p/q)d + t`, `p ∈ ±1..8`, `q ∈ 1..8`, coprime (86 slopes), `t ∈ T∖{0}` | 1,892 |
| `linear_known_coeff` | `αk + βd = γ`, `α,β ∈ {±1,±s,±r,±z}`, `γ ∈ T∖{0}`, minus the 2 tautology triples `(s,−r,z)`, `(−s,r,−z)` | 1,406 |
| `quadratic_d_of_k` | `d = a·k² + b·k + t`, `a ∈ ±1..4`, `b ∈ −4..4`, `t ∈ −2..2` | 360 |
| `quadratic_k_of_d` | `k = a·d² + b·d + t`, same bounds | 360 |
| `inverse_d_of_k` | `d = a/k + t`, `a ∈ ±1..16`, `t ∈ T∖{0}` | 704 |
| `inverse_k_of_d` | `k = a/d + t`, same bounds | 704 |
| `product_structured` | `k·d = t`, `t ∈ T∖{0}` | 22 |
| `quadform_structured` | `d²−k²`, `d²+k²`, `(d−k)²`, `(d+k)²` each `= t`, `t ∈ T∖{0}` | 88 |

Total **12,312 equations** (asserted per family and in total).
Linear equations yield at most one candidate pair each
(10,074 slots); quadratic equations at most two roots each
(2,238 equations, ≤4,476 root slots), so
`total_generated ≤ 14,550` before dedup, `total_unique ≤
total_generated`, and `ec_muls = 2 × total_unique` — all
asserted as accounting identities in code. Root counts depend
on Legendre symbols of the actual discriminants and are
printed, not pre-asserted. Expected on a negative: anchors/
KATs clean, `hits=0`, exit 0, well under 60 s (≤29,100 window
multiplications, comparable to seat 122's check volume).

Overlap, bounded and deliberate: the three affine/linear
parameterisations overlap where intercepts rescale into each
other (e.g. `γ = β·t` with both in `T`, or inverse slopes with
rescaled intercepts), and `product_structured` meets
`inverse_d_of_k` at small `t`. They are kept as separate
families because the intercept is structured in different
units in each (relation units `γ`, `d`-units `t`, `k`-units
`t`) — which unit the author would have structured is exactly
what is unknown — and dedup by `k` ensures each distinct pair
is oracle-checked once, with `unique` printed per family so
the overlap is measured, not hidden. Coprime/sign
normalisations (`β > 0`, `gcd = 1`) already remove the trivial
rescaling duplicates inside each family. Nothing here re-runs
seat 122: no base windows, no derived cross-role values, no
`z`-affine transforms, no pair/triple residuals, no
small-ratio `c`.

## Traps and honest limits

- **Relation existence is meaningless without the bound.** Any
  pair `(k, d)` satisfies infinitely many affine relations;
  the entire content of this seat is the pre-registered
  smallness/structure of coefficients and intercepts. A
  negative closes exactly the forms and bounds in the table —
  not "affine relations" in general, and widening the bounds
  without a named construction reason is grinding, not
  inference.
- **Construction-order prior is against the hypothesis**
  (above): under H1 a structured relation parameter is a
  coincidence, a grind, or an encoded generic value. This seat
  is a closure seat in seat 130's ranking, not a lead.
- **Tautology trap:** the signature equation itself, its
  negation, and slope/intercept degenerations of it are
  relations every true pair satisfies; the two known-coefficient
  tautology triples are excluded by name (asserted count 2),
  intercept-0 (pure `c`) and slope-0 (structured constant)
  forms are excluded by the `T∖{0}` / nonzero-slope rules, and
  any other singular system is counted in `singular=`, not
  silently dropped.
- **Parameterisation duplicates** across families are absorbed
  by dedup-by-`k`; `generated` counts parameter slots,
  `unique` counts distinct pairs actually oracle-checked. The
  `z` slots of `T` are not asserted distinct from `s`/`r`
  slots — a collision would only merge slots under dedup and
  is visible in the printed counts.
- **Excluded relation shapes:** cubic and higher polynomial
  relations, exponential/power relations beyond the quadratic
  forms above (`d = a·k^e` for `e ≥ 3` has no closed-form root
  extraction here), ratio-of-squares and other pure-`c`
  algebraic dress (`c² = p/q` is still `c`), xor/bitwise
  relations (not algebraic; `k XOR d = t` does not solve), and
  relations with image-derived coefficients (that is extraction,
  other seats' lanes). A negative says nothing about these.
- **Negated hits are real hits:** an x-only match means the
  negation of the solved `k` (resp. `d`) is the true scalar,
  from which the pair follows by the signature equation; it
  prints as `role=k_negated` / `role=d_negated` with family
  only. `hits=` counts HIT lines, so a true pair found exact
  in both roles would print two lines.
- **Transcription-free cuts both ways:** the negative would
  not depend on the emoji transcription at all — and the seat
  uses no image information, so it cannot corroborate any
  extraction reading either.

Keyword-kwarg trap grep over `run.py` and this file: clean
(verified by grep before delivery). No f-strings in `run.py`.

## Verdict (CI-pending)

Read the CI printout as: anchors/KATs clean plus a
`HIT family=… role=…` line solves the puzzle (role names which
of `k`/`d`, or a negation, the solved pair carries; the scalar
itself is never printed or committed). KATs clean with
`hits=0` excludes: every small-coefficient linear relation
`|α|,β ≤ 12` with structured nonzero intercept, affine
`d`-of-`k` / `k`-of-`d` relations at the stated slope bounds
with structured nonzero intercept, known-scalar-coefficient
linear relations, and the small quadratic / inverse / product /
quadform relations in the table — i.e. the true pair is not
structured in any of these named ways, consistent with seat
001's H1 picture of a generic derived `d`. Coordinator: record
per-family `generated`/`unique`, `singular`, `invalid_zero`,
`total_unique`, `ec_muls` and HIT/`hits=0` here after the CI
run before any "not found" claim.

## Next step

If negative: construction-order algebra is closed at these
bounds; do not widen coefficient/intercept grids or add
relation shapes without a named construction that predicts
them (seat 122's closing instruction applies here too). Exact
`z`'s remaining value is as the standard oracle/filter for
extraction families and for instant `d` recovery the moment
any `k` candidate hits. Return to seat 130's Batch 14 ranking
(transcription truth, P1 simulation with exact `z`, gated
exact-`z` selection expansion) rather than relation hunting.
