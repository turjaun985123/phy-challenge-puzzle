# Seat 005 — equivalence normalization

Status: **UNVERIFIED locally** (CI-only law; no local execution). All exact
class counts are printed by `run.py` in CI; the table below is the reading
frame for that output, plus hand-tallied field counts from the embedded
transcription (labelled as such, to be confirmed against the CI printout).
Hits: unknown until CI; `run.py` prints `hits=<n>` and `HIT` + label only.

## Hypothesis

"Phylo-based proof-of-equivalence" + the author's claims (2026-08-22:
recoloring ~97% close; "a much easier and precise normalization than
grayscale-to-tone exists, if some overall observations are made";
2026-09-07: skin tones needed to reconstruct the redrawn image) suggest
the 256 grey emojis are equivalent under some normalization — strip skin
tone (U+1F3FB..U+1F3FF), variation selectors (U+FE0E/U+FE0F), ZWJ tails,
gender signs (U+2640/U+2642) and man/woman/person bases
(U+1F468/U+1F469/U+1F9D1), hair components (U+1F9B0..U+1F9B3), direction
(U+27A1) — and that under the *right* normalization the class census is
clean: distinct classes a power of two (16/32/64/128/256), uniform class
sizes, or clean tone/gender totals. A clean number is the signal; a messy
census under every normalization refutes this reading (or indicts the
transcription).

## Method

- Sequence: fetched by this seat from Bitcointalk topic 5584952 page 2,
  SecretAdmirere's 2026-08-22 transcription, order "1 - in-out A,B",
  all 256 glyphs embedded verbatim in `run.py` (position 1 = nose,
  256 = clapping hands; odd positions arm A, even arm B). This is a
  **community claim**, not ground truth — tones were read through
  grayscale and the author put the recoloring at ~97%.
- Notation parsed deterministically: `uXXXX` codepoint, `.N` tone 0..5
  (`.0` = explicitly none, no digit = not stated), `.M`/`.W` gender
  variant, `_uXXXX`/`.uXXXX` ZWJ component, `.u27A1` facing right,
  `A+B` two-person glyph. Reconstruction inserts ZWJ/tone/gender-sign/
  FE0F in canonical positions; every normalization strips exactly those,
  so reconstruction choices cannot invent equivalence.
- 14 normalizations (below): per-normalization distinct-class count,
  power-of-two test, arm-A/arm-B distinct counts, class-size distribution,
  singleton count. Duplicate-group analysis under `strip_tone_vs`,
  `full_equivalence`, `base_gender_neutral`: do duplicates differ only in
  tone/gender (tone as a free variable dimension = equivalence evidence),
  are tones within a group all distinct, monotonic in position?
- Candidate streams: class-id (first-appearance and sorted-key order),
  tone (first/second part), gender code, base low byte, codepoint length;
  bit streams for tone presence/explicitness, gender M/W/any, direction,
  hair, ZWJ, multi-person, arm. Assemblies: first/last/reversed 32,
  arm splits (32, 16+16 both orders), XOR/sum fold 256→32, 9 s-byte
  selections (0- and 1-based, reversed; s significant bytes
  `5b890b292ba1abd9b1`), bit packing (+reversed/inverted/arm-packed),
  tone as base-6 and 3-bit packing, gender/class-ids as base-N digits.
  Every candidate checked as `d` (d·G vs target
  `02425afd…6650eb`) and as `k` (k·G x-coordinate vs r; on match,
  d = r⁻¹(sk − z) with z from `oracle.SIGNED_TEXT`, whose exact byte
  layout is **unproven** — labelled in code). Bulk `mul_jac`, deduped,
  bounded well under ~2000 muls. No hashing of candidates (author:
  "no hashing").
- Synthetic machinery checks (labelled synthetic, not puzzle data):
  tone/VS/gender-sign/person/hair/ZWJ-first collapse pairs.

## Counts

Hand tally of the embedded 256 (first-part tone; CI printout is the
authority and must match):

| tone | count |
|---|---|
| 1 (light) | 40 |
| 2 (medium-light) | 39 |
| 3 (medium) | 23 |
| 4 (medium-dark) | 41 |
| 5 (dark) | 35 |
| explicit `.0` | 34 |
| no tone digit | 44 (41 plain + 3 gender-only: positions 88, 181, 214) |

Tone present (1–5): **178**; no modifier: **78**. Nothing here is clean:
no power of two, no uniform split (178/5 ≈ 35.6 vs observed 23..41, tone 3
a clear deficit). Readings, in order of plausibility: (a) transcription
tone errors through grayscale — exactly what "97% close" and the
grayscale warning predict, with medium tone hardest to place; (b) tone
distribution was never meant to be uniform. Either way, **tone counts
alone are not the precise normalization**.

Multi-person glyphs: 4 (positions 9, 52, 235, 244 — bunny ears ×3,
handshake ×1), each carrying two tones; the second-tone stream is
therefore almost entirely padding and any assembly using it is weak.

Class-count table (exact values from CI `norm=...` lines; fill on green):

| normalization | distinct | pow2? | arm A | arm B | max size | singletons |
|---|---|---|---|---|---|---|
| raw | CI | CI | CI | CI | CI | CI |
| strip_tone | CI | CI | CI | CI | CI | CI |
| strip_vs | CI | CI | CI | CI | CI | CI |
| strip_tone_vs | CI | CI | CI | CI | CI | CI |
| zwj_first | CI | CI | CI | CI | CI | CI |
| zwj_first_strip_tone_vs | CI | CI | CI | CI | CI | CI |
| zwj_components_sorted | CI | CI | CI | CI | CI | CI |
| gender_neutral | CI | CI | CI | CI | CI | CI |
| hair_strip | CI | CI | CI | CI | CI | CI |
| full_equivalence | CI | CI | CI | CI | CI | CI |
| full_first_component | CI | CI | CI | CI | CI | CI |
| base_only | CI | CI | CI | CI | CI | CI |
| base_gender_neutral | CI | CI | CI | CI | CI | CI |
| role_only | CI | CI | CI | CI | CI | CI |

How to read it: the signal normalization is the one whose distinct count
lands on/near a power of two **and** whose class sizes are uniform or
near-uniform (e.g. 128 classes × 2, 64 × 4) **and** whose duplicate
groups differ only in tone/gender with all-distinct tones. Near-miss by a
few classes points at transcription error (97% claim), not at a wrong
normalization — count the deficit before discarding.

## Verdict

Pending CI. What is already established without execution: the full
256-glyph community sequence is embedded and parseable; tone totals are
not clean, so if a precise normalization exists it is a class-structure
fact (equivalence classes / duplicate pattern), not a tone histogram.
Candidate coverage is bounded and counted in the CI log
(`candidates=… oracle_muls=… hits=…`); a negative result kills only the
assemblies tried, not the equivalence idea.

## Next step

1. Coordinator: run CI, paste the `norm=` census + `dup_analysis` lines
   into the table above; flag any pow2/near-pow2 distinct count.
2. If one normalization is near-clean, re-derive the few offending
   glyphs from the image (seat 002) — those positions are where
   grayscale tone/gender reading most plausibly erred.
3. If `full_equivalence` duplicates show all-distinct tones per group,
   test tone-as-index-within-class orderings (position of each member
   sorted by tone) as a permutation stream — not covered here.
