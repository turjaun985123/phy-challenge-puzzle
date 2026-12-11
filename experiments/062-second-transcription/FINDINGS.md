# Seat 062 — Second transcription source cross-check: findings

Status: **designed, CI-pending.** No local execution was performed
(CI-only law). Counts below are exact by construction or read off
the cited sources; CI prints the authoritative census. A hit
prints `HIT` + family only — never the scalar, never a WIF.

## Hypothesis

Every exact-form death in Batches 01–06 is conditional on one
community transcription the author called 97% **[CLAIM]**, and no
seat has cross-checked two independent text sources (seat 060
ranking, seat 2). If an independent transcription or order list
exists, aligning it position-by-position to
`experiments/002-emoji-transcription/transcription.csv` gives a
disagreement census by arm and at sel9, and exact forms re-run
only on disagreement neighbourhoods either localise the error or
kill the order-ambiguity excuse. If no independent source is
obtainable, that absence is itself the finding, and the fallback
is alternate-order reconstruction from the CSV with the limit
stated honestly.

## Source search (2026-12-11, web)

- **Only transcription text found:**
  https://bitcointalk.org/index.php?topic=5584952.20 —
  SecretAdmirere's post (2026-08-22), the seat-002 CSV's own
  source. It carries **4 draw orders in text** ("1 - in-out A,B",
  "2 - in-out B,A", "3 - arms in-out A then B", "4 - arms in-out
  B then A", each `position,draw_order,side,glyph,name`), claims
  8 possible draw orders plus a coloured version at
  https://imgur.com/a/ktimesg-phy-challenge-BzcJMdl (same author,
  images — not an independent text source, not machine-aligned
  here).
- https://puzzles.agntn.dev/collections/phy — hint record and
  narrative; **no transcription** (seat 002 already noted this).
- https://writteninbitcoin.com/en/puzzles/phy-challenge — rules,
  clues, status; **no transcription**.
- Further searches (`"phy challenge" emoji spiral 256
  transcription list`, `agntn phy puzzle emoji list draw order`,
  `github phy challenge kTimesG emoji transcription csv`,
  `"u1F443.0" nose emoji spiral`) returned the same post, the two
  records above, and unrelated emoji references. **No independent
  second transcription, order list, or CSV was obtainable.**

**Limit, stated plainly:** the fallback below cannot detect a
coherent glyph-identity or skin-tone error, because every
alternate order is rebuilt from the same 256 CSV rows. It tests
(1) CSV extraction fidelity against the source post at the rows
that matter most, and (2) reading-order ambiguity — nothing
more. Seat 059's internal adjudication (suspects A=2/B=5, sel9
clean) plus this seat still leave coherent error vs pixels open;
only an independent transcription or per-cell image evidence
closes it.

## Method (`run.py`, CI only, pure stdlib, deterministic)

Anchors asserted (proven facts only): header 39; `s` 9 bytes all
odd/distinct; sel9 = 11, 41, 43, 91, 137, 161, 171, 177, 217, all
arm A; baseline sel9 low-byte body == H byte-for-byte and
on-curve; `mul_jac(1)` = generator. Census outcomes never
assert; construction bounds do (each order a permutation of
1..256, baseline identity, pair-swap fixed-point-free, total
generated ≤226).

1. **Source-anchor alignment:** 16 rows read directly off the
   source post order 1 — sel9 (11, 41, 43, 91, 137, 161, 171,
   177, 217) plus seat-059 suspects (9, 30, 52, 129, 196, 232,
   244) — embedded as (position, side, glyph) and compared to
   the CSV's arm and glyph fields. Agreement/disagreement
   printed, with sel9 split. This is extraction fidelity, not
   image truth (same author).
2. **Alternate-order reconstructions (8):** the 4 posted orders
   (in-out A,B baseline; in-out B,A pair-swap; arms A then B;
   arms B then A) plus their 4 reversals (out-in reverse A,B;
   out-in reverse B,A; arms out-in A then B; arms out-in B then
   A) — the natural completion of the claimed 8.
3. **Disagreement census per order** vs baseline, position by
   position (8 × 256 = 2,048 positions): same-index count,
   same-arm count, disagreements split by baseline arm A/B; at
   sel9: which baseline indices sit at the s-byte positions,
   how many are arm A, sel9 low-byte body length / on-curve /
   exact-H, and where the baseline sel9 glyphs land in the
   alternate order.
4. **Exact forms only on disagreement neighbourhoods** (7
   non-baseline orders): sel9 assemblies at s-positions in
   ascending and s-byte order (body, reversed, first/last 32 if
   longer); 32-byte low-byte windows starting/ending at each
   disagreeing sel9 row; head/tail 32-byte windows of the full
   and per-arm alternate streams. Baseline sel9 body as control.
   Each unique candidate gets one `mul_jac`, checked as `k`
   (z-free `x mod n` vs `r`) and as `d` (target pubkey).

## Counts (by construction; CI prints exact generated/unique/hits)

| Quantity | Value |
|---|---:|
| Independent transcription sources found | 0 |
| Source-anchor rows aligned | 16 (9 sel9 + 7 suspects) |
| Orders reconstructed | 8 (4 posted + 4 reversals) |
| Positions compared | 2,048 |
| Candidate generated | ≤226 (2 baseline + 7 × ≤32) |
| Unique scalars / muls | ≤ generated, deduped globally |

Runtime is at most ~226 Jacobian multiplies — far inside the
45 s budget; elapsed is printed. Keyword-kwarg trap grep over
`run.py` and this file: clean (verified by grep before
delivery). No f-strings, no base64 in `run.py`.

## Verdict (CI-pending)

Interpretation rules, fixed in advance:

- **Expected outcome** (anchors 16/16 agree, sel9 9/9; only the
  baseline order reproduces H exactly; hits=0): CSV extraction
  is faithful at sel9 + suspect rows, and no alternate reading
  order rescues an exact form on its disagreement neighbourhood
  — order ambiguity joins the dead list for these forms. The
  transcription question that remains is exactly the one this
  seat could not test: coherent identity/tone error, which needs
  a genuinely independent source or image-side evidence. Do not
  cite this seat as transcription confirmation.
- **Anchor disagreement:** the CSV extraction (not the image)
  is wrong at that row; fix the CSV first, then every downstream
  result touching that row is suspect until re-run. A sel9
  anchor disagreement would additionally break the H-reproduction
  story and pre-empts the batch.
- **Alternate order with exact-H or on-curve sel9 body at
  length 32:** reading-order ambiguity is live; that order's
  neighbourhood forms become the priority lane.
- Any `HIT` line overrides all of the above: report seat 062 +
  family to the coordinator privately, never the scalar.

## Next step

Integrator: run CI, paste the `source_anchors` / `order=` /
`family=` / summary lines here. If the expected outcome holds,
stop text-source cross-checking — there is no second source to
find — and spend the transcription budget on image-side evidence
(enlarged per-cell crops / template matching at seat 016's frozen
geometry for the 7 suspect rows plus the default/medium tone
population), which is the only route that can see coherent
error.
