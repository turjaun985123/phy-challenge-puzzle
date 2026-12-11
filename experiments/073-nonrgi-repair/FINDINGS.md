# Seat 073 — Non-RGI row repair: rows 9/52/244 (Batch 08, rescoped)

Status: **designed, CI-pending.** No local execution of `run.py` was
performed (CI-only law); counts below are exact by construction,
bounded, or labelled estimates, and CI prints the authoritative
numbers. A hit prints `HIT` plus role only — never the scalar,
never a WIF.

## Hypothesis

Seat 061 proved rows 9/52/244 as transcribed are not RGI in Emoji
17.0: each is a bunny-ears pair sequence ending in a trailing
`200D 1F430` tail, matching their
`pair-sequence-reconstructed-unverified` notes in the seat 002
transcription, and the nearest RGI form drops that tail (verified
for row 9's tone pair; rows 52/244 follow the same men/women
pattern). Seat 069 proved the PNG carries no ancillary chunks, so
the original seat 073 direction is dropped. This rescoped seat
asks the repair question: every exact-form death so far is
conditional on the transcription, and these three rows are its
only proven-wrong entries — if the reconstruction of one or all
three is wrong in some other plausible way, does a repaired
transcription carry `k` (z-free r-match) or `d` (target pubkey)
through the core families?

Rows as transcribed (asserted against the CSV in `run.py`):

| Row | Arm | Sequence | Name |
|---:|---|---|---|
| 9 | A | `1F9D1 1F3FC 200D 1F430 200D 1F9D1 1F3FF 200D 1F430` | people with bunny ears: medium-light, dark |
| 52 | B | `1F468 1F3FF 200D 1F430 200D 1F468 1F3FE 200D 1F430` | men with bunny ears: dark, medium-dark |
| 244 | B | `1F469 1F3FC 200D 1F430 200D 1F469 1F3FD 200D 1F430` | women with bunny ears: medium-light, medium |

Seat 059 already flipped single tone/gender/VS16 values on suspect
rows (these three included) through sel9/arm/full windows, and
seat 035 unified the bunny rows' person base; neither tried the
tail-drop canonical form, structural reorderings, rabbit
replacements, or legacy `1F46F` forms, and neither crossed repairs
of all three rows. That is the gap this seat closes.

## Repair set (per row, bounded, deduplicated by codepoint tuple)

One axis at a time off the tail-dropped canonical form
`base tone 200D 1F430 200D base tone`, plus named alternatives:

- **Canonical tail-drop** and the **as-transcribed original**
  (control, known non-RGI).
- **Gender/base variants:** all 9 ordered base pairs from
  {person `1F9D1`, man `1F468`, woman `1F469`}, mixed pairs
  included, transcribed tones kept.
- **Tone variants:** each tone within one step of transcribed
  (grid), first/second/both tone dropped, tones swapped,
  both-tones-equal for all five tones.
- **Component-order swaps:** swapped halves with tail kept,
  rabbit first (one and two rabbits), pair-then-rabbit.
- **Structural drops:** all/first/second ZWJ dropped, rabbit
  dropped, single-half forms (first or second half + rabbit).
- **Rabbit replaced:** `1F407` rabbit, `1F46F` people with bunny
  ears, `1F442` ear in the canonical slot; the first two also in
  the tailed form. These are the plausible alternatives the
  notes/context suggest: the pre-17 bunny-ears glyph itself, the
  plain rabbit, and a literal ear.
- **Legacy whole-row `1F46F` forms:** plain, +VS16, female/male
  gender-sign ZWJ forms, +first tone.
- **VS16 forms:** VS16 inserted after each canonical component
  (first base, first tone, rabbit, second base, end) and at the
  tailed original's end.
- **Gender-sign suffix:** canonical + ZWJ + female/male sign +
  VS16.

Entries generated per row before dedup: 54 (row 9), 54 (row 52),
57 (row 244) — row 244's tone grid is 3×3, the others 3×2/2×3.
Distinct forms per row are at most those numbers (canonical
repeats inside the base-pair and tone-grid axes, so strictly
fewer); CI prints the exact form count, per-label counts, and the
pattern census per row.

## RGI-ness logic and its limits (honest)

`run.py` classifies every repair form by pattern only:

- `known_non_rgi_original` — the exact as-transcribed tuples,
  proven non-RGI in Emoji 17.0 by seat 061.
- `bunny_pair_pattern_both_tones` — tail-dropped pair with both
  tones present. Seat 061 verified this shape is RGI for row 9's
  exact tone pair; other tone/gender combinations are
  pattern-consistent but **not table-verified in this seat**,
  because the repo holds no emoji-test 17.0 table (seat 061
  checked the five supplement rows against it externally).
- `bunny_pair_pattern_tone_missing` — same shape with one or
  both tones dropped; RGI status unknown here.
- `legacy_bunny_people_pattern` — `1F46F` plain, +VS16, or with
  a gender-sign ZWJ suffix: the long-standing pre-17 forms,
  labelled as patterns, not re-verified against a table here.
- `no_known_pattern` — everything else (VS16 insertions, rabbit
  replacements, reorderings, drops, sign suffixes). This means
  "matches no pattern this seat knows", **not** a proof of
  non-RGI status; only the three originals carry a proven
  non-RGI verdict, and only row 9's canonical form a proven RGI
  one. A negative therefore does not depend on the classifier:
  every form is oracle-checked regardless of its label.

## Transcriptions and families

Distinct repaired transcriptions: every single-row repair with
the other two rows canonical (single tier), plus a capped cross
product of 6 core forms per row — canonical, original,
gender-alternate canonical, tones-none canonical,
VS16-after-rabbit canonical, legacy `1F46F` form (gendered for
rows 52/244, plain for row 9) — 216 combinations, deduplicated
against the single tier. All-canonical and all-original are
included as controls and asserted present. Distinct
transcriptions ≤ 363 by construction; CI prints the exact count.

Per repaired transcription:

- **sel9/H anchor:** rows 9/52/244 are not sel9 rows, so the H
  body (`1dffd7…0d080f`, seat 003) must stay byte-exact and
  on-curve under every repair — asserted per transcription, with
  the exact count printed. Any deviation indicts this seat's
  bookkeeping, not the puzzle.
- **Contiguous low-byte windows:** every 32-byte window of the
  all-codepoint and first-codepoint low-byte streams, full order
  and each arm separately, big- and little-endian, that touches
  at least one repaired row's span. Windows touching no repaired
  row are substrings of the original streams and already died in
  seat 013, so they are not re-generated; length-changing
  repairs only shift downstream offsets, they do not create new
  untouched window contents.
- **Arm assemblies (core forms):** XOR/add wrap-folds to 32
  bytes of the full, arm A and arm B all-codepoint streams, XOR
  folds of the arm first-codepoint streams, and the sel9 body;
  BE+LE. (Seat 023's wider arm-A assembly zoo is not re-run;
  these are its fold core, now on both arms and repaired rows.)
- **Class counts:** seat 005/018 full-equivalence and
  base+gender-neutral class counts per transcription (baseline
  control asserted at 153/129 on the raw transcription), printed
  as a distribution over all repaired transcriptions with the
  all-canonical counts named; XOR/add folds of both class-id
  streams are also offered as candidates.

Every unique scalar gets one `mul_jac`, checked as `k`
(`x mod n == r`, z-free) and as `d` (compressed point equals the
target pubkey, confirmed by `oracle.is_hit` on any d-match).
Global dedup by scalar value; zero skipped and counted.

## Counts (by construction; CI prints exact generated/unique/hits)

| Quantity | Value |
|---|---:|
| Repair entries per row (pre-dedup) | 54 / 54 / 57 |
| Distinct forms per row | ≤ entries; CI prints exact |
| Cross product | 6³ = 216, asserted |
| Distinct transcriptions | ≤ 363; CI prints exact |
| Generated per transcription | ≤ 902 (windows ≤ 876, assemblies 18, class folds 8) |
| Generated total | ≤ ~327k, mostly dedup; CI prints exact |
| Unique scalars / oracle muls | asserted < 25,000 before the oracle loop; expected ~15k (estimate: row 52's mid-stream windows dominate; rows 9/244 windows truncate at stream ends) |
| H checks | 1 per transcription, all must be exact |

Runtime is the unique-mul count at pure-Python Jacobian speed,
inside the seat budget the 25k cap encodes; elapsed is printed.
No f-strings in `run.py`; keyword-kwarg trap grep over `run.py`:
clean (trap literals deliberately not reproduced here).

## Verdict (CI-pending)

Interpretation fixed in advance:

- **Expected outcome** (`hits=0`, H exact on every transcription,
  class-count distribution printed): the three proven-non-RGI
  rows are not hiding `k` or `d` in any single-axis plausible
  repair, nor in the 216-combination core cross product, through
  contiguous low-byte windows, arm fold assemblies, or class-id
  folds. Combined with seats 013/022/035/042/059, that closes the
  "the bunny rows were reconstructed wrong" explanation for the
  core families' deaths — conditional on the other 253 rows and
  on these family shapes. Residuals, stated plainly: two-axis
  repairs beyond the core cross product (e.g. mixed base pair
  *and* shifted tones on the same row), UTF-8/16/32 stream
  windows of repaired forms (seat 017 shapes), seat 023's wider
  non-fold arm assemblies, and any repair form outside the
  enumerated set (a wholly different glyph identity for these
  rows is a coherent-error question no internal seat can settle;
  seat 059's crop/template route remains the way to test it).
- **Class counts:** if all-canonical keeps 153/129, the tail-drop
  repair is class-neutral and seats 005/018/053/056/057 class
  results survive the repair unchanged in count (stream contents
  still shift, and the folds here test that). A changed count
  names exactly how much class structure the non-RGI tail was
  carrying, and the distribution shows which repair axes move it.
- Any `HIT` line overrides all of the above: report seat 073 +
  role to the coordinator privately, never the scalar.

## Next step

Integrator: run CI; paste the per-row form/pattern census,
transcription counts, `h_exact`, class-count distribution,
per-family generated/new-unique, and the summary line here. If
green with `hits=0`, retire the non-RGI-row repair direction for
core families and leave the residuals above to a seat that
brings pixel evidence for these three rows.
