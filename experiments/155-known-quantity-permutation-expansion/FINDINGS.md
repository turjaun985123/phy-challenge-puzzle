# Seat 155 — Known-quantity permutation expansion (gated)

Status: **designed, CI-pending.** No local execution was performed
(CI-only law; write + grep + parse only). Generated count is exact
by construction; the unique count is whatever dedup actually
leaves and is printed by CI, never guessed here. A hit prints
`HIT` + family + role only — never the scalar, never a WIF.

Labels: **[PROVEN]** CI-checked in this repo or arithmetic ·
**[CLAIM]** author/community statement · **[INFERENCE]** follows
from labelled premises.

## Mission and scope discipline

Seat 150 pre-named this seat's entire scope: faro + bit-transpose
permutations of H y-coordinate, Q y-coordinate, `s` zero-padded to
32 bytes, and hash160 zero-extended, under seat 150's transform
grid. This seat runs exactly that and nothing else — no extra
source, transform, byte order, or padding side. Seat 150 tested
z/r/H-body/Q-x under the same grid **[PROVEN, seat 150 FINDINGS]**;
this expansion closes the named known-quantity permutation class
rather than re-gridding it.

Padding convention, fixed explicitly because seat 150 named the
forms without a side: zero-padding / zero-extension is on the
**left**, i.e. the ordinary big-endian 32-byte encoding. For `s`
that is its signature encoding itself (23 leading zero bytes + 9
significant bytes `5b890b292ba1abd9b1`); for hash160 it is 12 zero
bytes + the 20-byte hash160 from `data/puzzle.json`, the same left
zero-extension seat 084 used. A right-padded variant was not named
and is not run; adding it would break the pre-registered count.

## Construction

| Family | Construction | Generated |
|---|---|---|
| `kqperm_{hy,qy,spad,h160ext}_{faro_out_1..4,faro_in_1..9,bittranspose32x8,bittranspose8x32}` | 4 sources × 15 transforms × 2 byte orders | 120 |

Sources, all exactly 32 bytes, re-anchored in `run.py`:

- `hy` — y-coordinate of H, from decompressing `03 || H_BODY`
  (the same bytes as `community_point_claim` in `puzzle.json`,
  asserted equal; compress roundtrip asserted).
- `qy` — y-coordinate of target Q, from decompressing
  `TARGET_PUBKEY` (prefix `02`, roundtrip asserted).
- `spad` — `s` as 32-byte big-endian (23 zero bytes asserted,
  9 significant bytes asserted odd).
- `h160ext` — 12 zero bytes + hash160 (length and value asserted
  against `puzzle.json`).

Transform bounds are exact, not chosen: faro-out at 32 bytes has
period 5 and faro-in period 10 **[PROVEN, arithmetic; asserted on
synthetic controls in `run.py`]**, so iterations 1–4 / 1–9 are
exactly the non-identity powers — the same grid as seat 150.
Bit-transpose 32×8 / 8×32 are exact inverses (roundtrip asserted
on a fixed pattern; single-bit positions asserted). Left-padding
controls on a synthetic short quantity assert padding side, value
roundtrip, and byte-multiset preservation under faro, so no
generated candidate can collapse to zero.

Every unique candidate is checked as k (`x(kG) mod n == r`), d
(`compress(kG) == target`) and c (`c·R == Q`) via the oracle;
oracle multiplications are exactly 2 × unique, asserted. Dedup is
by scalar across all families; per-family and total generated /
unique / hits are printed. Expected: `hits=0`, exit 0, well under
60 s (120 candidates).

## Traps and honest limits

- **Prior is structural, not capacity.** 120 candidates against a
  256-bit space is a reading-rule test; the oracle still decides
  exactly. The only motivation remains the shuffle pointer 🔀
  (pointer readings explicitly not retired, seat 136 actual via
  seat 150 FINDINGS); the prior is weak and stated as such.
- **Zero-heavy sources may collide.** `spad` (23 zero bytes) and
  `h160ext` (12 zero bytes) can legitimately produce duplicate
  scalars across transforms and/or byte orders. Unique ≤ 120 is
  therefore expected to possibly be strict; the actual unique
  count is CI's to print. A duplicate is dedup, not a defect.
- **Identity excluded by construction.** Period bounds exclude
  identity faro powers, so no candidate is a bare known quantity
  re-checked — including bare H-y/Q-y scalars, whatever their
  prior status elsewhere.
- **Transcription-free.** No transcription rows are read; the
  transcription-truth conditional (seats 131/142) does not apply.
  H rests on the proven compressed form re-anchored above.
- **Negative scope is exact.** A negative closes faro/bit-transpose
  permutation of exactly these four quantities in exactly these
  transforms, byte orders, and left-padding convention — nothing
  wider (not right-padding, not other shuffles, not other
  quantities). Combined with seat 150, the eight named known
  quantities are then closed under this grid.

## Verdict and next

**Verdict (conditional on CI):** if CI prints `hits=0`, the
pre-named known-quantity permutation expansion is **dead**, and
with seat 150 the whole named class (z, r, H-body, Q-x, H-y, Q-y,
`s`-padded, hash160-extended × faro/bit-transpose grid) is closed.
No successor permutation seat is named or implied; reviving this
class needs a new named form with its own justification, not a
wider grid. If CI prints `HIT`, the family + role line is the
whole report and the scalar is never printed or committed.

**Next:** per seat 150's Batch 16 ranking, seat 156
(normalization sensitivity exploitation or closure) — this seat's
negative neither gates nor alters it. The centre of gravity is
unchanged: P1 (k elsewhere, arm-A or off-image), transcription
truth, and the unposted author pack.

Keyword-kwarg trap grep over `run.py`: clean (verified by grep
before delivery; parse-checked only, no local execution). No
f-strings in `run.py`.
