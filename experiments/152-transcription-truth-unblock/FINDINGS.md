# Seat 152 — Transcription truth unblock execution (Batch 16, seat 2)

Status: **designed, CI-pending, expected honest gate failure.**
No local execution was performed (CI-only law; reading/grep and
AST parse only). No templates, glyph labels, margins or human
verdicts were faked, no shared file edited. Counts are exact by
construction, proven repo facts, or printed by CI and not guessed
here. This seat generates no candidates in any verdict band, so
generated=0, unique=0, hits=0, glyph_claims=0 by construction;
a hit in any future pre-registered repair seat would print
`HIT` + family + role only — never a scalar, never a WIF.

Labels: **[PROVEN]** CI-checked in this repo or arithmetic ·
**[CLAIM]** author/community statement · **[INFERENCE]** follows
from labelled premises.

## Hypothesis

Seat 150 ranked this second because the single-transcription
conditional underlies every exact-form death, and seat 142 left
exactly three unblock routes open: derive `templates.json` under
the seat 106 contract and rerun seat 081 unchanged, land the
seat 142 independent second-stack transcription artifact, or
complete the seat 113 human adjudication sheet with named
verdicts. Exact `z` (seat 116) does not touch this conditional:
every row-identity/tone reading still rests on seat 002, with
seat 114 same-author (246/256 identical) and therefore not
independent **[PROVEN, 114/131/142]**. If any route's artifact
exists in the repo, this seat executes its contract check now.
If none exists, the honest deliverable is a machine-checked
certificate of that absence plus the executable contract that
decides the moment an artifact lands — not another census.

## Why no route executes to a verdict from this seat

Read/grep at HEAD `887b097` establishes all three inputs absent:

- **Route T:** `experiments/081-rendered-template-ground-truth/`
  `templates.json` still carries `"templates": []` with status
  `empty_no_rendered_reference_set_supplied` **[PROVEN, file]**.
  Deriving 240–1024 templates means fetching a pinned glyph set
  (Twemoji `v17.0.3` `assets/72x72/`, graphics CC BY 4.0; or
  Noto Emoji `2.057` `png/128/`, licence per asset class — seat
  106 pins), decoding and downsampling rendered PNGs, and
  validating the derivation: execution this seat is forbidden
  (no local execution; CI is checkout plus pure-stdlib Python
  with no fetch step, so `run.py` cannot download glyphs at run
  time either, and a live dependency would be non-reproducible).
- **Route I:** no `independent_transcription.json` exists beside
  seat 142's `run.py` **[PROVEN, directory listing]**; producing
  one needs the same pinned set plus blind matching of 256 cells.
- **Route H:** the seat 113 verdict log rows are blank
  **[PROVEN, file]**; owner verdicts cannot be manufactured,
  and the sheet's own protocol (controls first, blind) is the
  owner's to run.

Bitmaps, labels, margins or verdicts authored from memory would
be fabrication — worse than an honest invalid gate. The author's
actual font is also unproven, so even a populated set must earn
its verdict through seat 081 G1–G5 / seat 142 diff bands,
thresholds unlowered.

## Method (`run.py`, CI only, pure stdlib, deterministic)

Robust by design: repo state is **gated, never asserted** — a
missing, malformed or changed input prints as a counted gate
failure and exit stays 0. Only synthetic machinery controls
assert. All text matching is whitespace-normalised (case and
backticks too, for verdicts); no brittle count is asserted
unless proven (256 rows, sel9, 16 sheet rows). The verdict-log
parser scopes to the `## Verdict log` section, because the sheet
tables above it reuse the same `ROW-NNN` ids with different
columns and must never masquerade as verdicts (synthetic control
proves the scoping).

11 gates in four groups:

- **A — proven anchors.** A1 signature header 39, `s` bytes
  `5b890b292ba1abd9b1` all odd/distinct, sorted = sel9
  11, 41, 43, 91, 137, 161, 171, 177, 217; A2 CSV 256 rows,
  positions contiguous, arm parity odd=A/even=B, arms equal;
  A3 sel9 low-byte body (raw or FE0F-normalised) == H body
  `031dffd7…0d080f`, on-curve roundtrip, distinct from target;
  A4 suspects (9, 30, 52, 129, 196, 232, 244) disjoint from
  sel9, non-RGI 9/52/244 ⊆ suspects; A5 `puzzle.png` PNG
  signature + IHDR dimensions + sha256 equal to
  `data/puzzle.json`, emoji count claim 256.
- **T — template contract.** Seat 081 `templates.json` (plus an
  optional copy beside this seat, best distinct count wins)
  parsed defensively: T1 distinct valid coverage inside the G0
  window 240–1024; T2 schema clean (cps 1–16 in range, no
  surrogates/bools, `bits_hex` exactly 64 hex, aspect in
  (0.05, 20); invalid = duplicates = 0); T3 provenance tokens
  present after whitespace normalisation (exact pin `v17.0.3`
  or `2.057`, a licence token, derivation tokens
  `alpha >= 128` / `0.12` / `16x16` / `64`) with distinct > 0.
  Distinct row sequences, distractor shortfall against 240, and
  own-template coverage of sel9/suspect rows are printed,
  unasserted. T passing means **READY for seat 081 G1–G5
  unchanged** — coverage only, never a glyph claim here.
- **I — independent artifact.** Presence and basic schema of
  `independent_transcription.json` beside seat 142 or this seat
  (format `seat142-independent-transcription-v1`, 256 rows,
  numeric margin on every row — a bare label table cannot
  pass). Seat 142 I0–I6 and its pre-registered diff bands
  (margin ≥ 0.03, tone ≤ 8, total ≤ 16, uncertain ≤ 32) remain
  authoritative; this gate only certifies readiness for them.
- **H — human sheet.** Seat 113 verdict log parsed (vocabulary
  CONFIRM / DIFFER / UNSURE / CANNOT_LOCATE): H1 sheet rows ==
  sel9 controls + 7 suspects exactly; H2 all 16 **complete**
  (verdict in vocabulary + confidence 1–3 + non-empty blind
  description). Filled/complete counts split controls vs
  suspects and by verdict are printed. A complete log's content
  decides under seat 113's reading rules, not this seat.

Synthetic controls assert the normaliser, coverage boundaries
(239/240/1024/1025), template validator (1 valid, 7 invalid
shapes) and verdict parser (section scoping, blank row,
bad-confidence row). Machinery only, glyph_claims=0.

Verdict precedence: `READY_FOR_SEAT081_G1_G5` >
`READY_FOR_SEAT142_DIFF` > `HUMAN_VERDICTS_COMPLETE` >
`GATE invalid`. No oracle candidates in any band: seats
114/123/134 already re-ran the core forms a verified diff can
change (hits=0), and repair assemblies belong to a future
pre-registered seat against a passed gate.

## Counts (by construction; CI prints authoritative numbers)

| Quantity | Value |
|---|---:|
| Rows / arms / sel9 / suspects / non-RGI | 256 / 128+128 / 9 / 7 / 3 |
| Sheet rows (controls + suspects) | 16 (9 + 7) |
| Gates | 11 (A5 + T3 + I1 + H2) |
| Expected gate outcome | 6 PASS (A1–A5, H1); FAIL = T1–T3, I1, H2 |
| Templates at HEAD `887b097` | 0 (seat 081 file empty, re-counted by CI) |
| Independent artifact at HEAD `887b097` | absent |
| Human verdicts complete at HEAD `887b097` | 0/16 expected (log blank) |
| G0 coverage window | 240–1024 distinct valid templates |
| Oracle candidates generated / unique / hits | 0 / 0 / 0 |
| Glyph claims | 0 |
| Expected verdict | `GATE invalid`, `transcription_truth=NOT_ESTABLISHED`, exit 0 |

Runtime is bounded by 256 rows, ≤1024 template entries, one
image sha256 and one sheet parse — negligible against the seat
budget; elapsed is printed. No f-strings in `run.py`;
keyword-kwarg trap grep clean (verified by grep before
delivery).

## Verdict (expected, CI-pending)

**Expected: `GATE invalid`** (templates_0_no_rendered_set_in_repo,
independent_artifact_absent, human_verdicts_incomplete_0_of_16,
ci_stdlib_no_fetch_cannot_obtain_glyph_set,
seat_may_not_execute_derivation_locally,
owner_verdicts_cannot_be_manufactured), anchors and sheet
coverage passing, and **`transcription_truth=NOT_ESTABLISHED`**.
That means exactly this: all three unblock routes seat 142 left
open were checked against the actual tree at HEAD `887b097`,
none of their inputs exists, and the contract that will decide
each one is executable and boundary-tested — **and no
transcription evidence was produced**. The single-author
conditional stands at full strength. This seat must not be
cited as transcription confirmation, and its synthetic controls
are machinery validation, not glyph evidence.

Interpretation rules fixed in advance: any T/I/H gate failure
after an artifact lands is a contract defect — fix the artifact,
never the gate, never lower a threshold; T passing certifies
coverage/provenance only, seat 081 G1–G5 then decide (font
mismatch failing there is a legitimate outcome); I passing
hands over to seat 142's diff bands unchanged, including
`ANCHOR_CONFLICT` adjudicating sel9 rows first; H completing
hands over to seat 113's rules (controls clean + suspect DIFFER
names the repair axis verbatim, CSV unedited until ruled;
controls DIFFER/CANNOT_LOCATE triggers the stop rule; UNSURE
never rounds to CONFIRM).

## Next step (exact unblock, owned outside this seat)

Any **one** route, in seat 142's order of preference:

1. **Templates (integrator with execution rights):** fetch one
   pinned stack — Twemoji tag `v17.0.3` `assets/72x72/` (CC BY
   4.0 attribution recorded) or Noto Emoji `2.057` `png/128/`
   (licence per asset class); never `latest`. Candidate
   universe = every distinct row sequence plus pre-registered
   distractor RGI sequences totalling 240–1024 distinct
   (shortfall printed by CI), selection rule in provenance
   before any match is seen. Derive per seat 081/106 contract:
   ink alpha ≥ 128, ink bbox, 16×16 bins set iff occupancy
   > 0.12, `bits_hex` exactly 64 lowercase hex, aspect, exact
   cps, per-entry `source_file` + `source_sha256`; non-RGI
   9/52/244 logged missing, never substituted. Commit only the
   populated seat 081 `templates.json` (provenance updated to
   the exact pin — the current file says `v17.0`, which T3
   correctly rejects); CI reruns seat 081 G0–G5 and this seat
   unchanged.
2. **Independent artifact:** match all 256 cells blind to seat
   002/114 labels (cell geometry reuse only, spiral sign −1,
   ≥200 filled cells), thresholds frozen before the diff,
   per-row margins retained; commit
   `independent_transcription.json` beside seat 142's `run.py`
   with stack pin, licence, blind attestation and image
   sha256; seat 142 evaluates I0–I6 and the diff bands
   unchanged.
3. **Owner eyes:** fill the seat 113 verdict log — controls
   first, blind, then suspects — verdict, confidence 1–3 and
   blind description verbatim for all 16 rows; H2 flips at
   16/16 complete, and any DIFFER goes to the coordinator
   before any CSV edit or re-grind.

Until one artifact lands, spend no further seat budget on
internal censuses, descriptors or diff re-runs — seats
131/142/152 close that space; the open question is pixels from
a pinned second stack, or owner eyes, and both are one named
action away.
