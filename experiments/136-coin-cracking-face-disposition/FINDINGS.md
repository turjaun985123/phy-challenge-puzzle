# Seat 136 — Coin and cracking-face disposition certificate

Status: **designed, CI-pending.** No local execution was performed
(CI-only law). Counts below are exact by construction; measured
values (geometry, detector rows, gate, hits) become final only
when CI prints them on the integrating commit. A hit prints
`HIT` + family + role only — never the scalar, never a stream,
never a WIF.

Labels: **[PROVEN]** CI-checked in this repo or arithmetic ·
**[CLAIM]** author/community statement · **[INFERENCE]** follows
from labelled premises.

## Hypothesis

Seat 130 ranked this sixth in Batch 14: *"136 — Coin and
cracking-face disposition certificate. Last two unassigned
elements: any unspent bounded measurement named and run, else
formal retire-as-flavour certificate with evidence list.
Survives: 2/15 unassigned is now the whole strict-verdict
residue; closure prevents perpetual role hunting."*

The two elements are UNASSIGNED_STRICT (130) **[PROVEN,
ANALYSIS.md]**: headline/date/separator/extra-LF left the set
when seat 116 recovered the exact signed text, leaving coin and
cracking face as the whole residue of the strict "no useless
information" falsification. This seat does not re-grind dead
lanes. It runs the measurements that are still unspent and named,
then issues or withholds a retire-as-flavour certificate under
rules fixed in advance:

- **Coin:** interior sector/colour/LSB forms dead (064:
  19,184 attempts / 17,989 unique), colour channels dead by
  capacity (085: 28,832 / 5,377), rim-tick alignment census no
  primary detector, gate fail, attempts=0 (119), grey/coin/name
  gated residuals NO_SIGNAL_CERTIFICATE (129) — all **[PROVEN,
  ANALYSIS.md]**. Seat 119 named its own residuals: signals other
  than its five (lum/spread/dark_frac/sat_frac/alpha), e.g. hue,
  radial-gradient magnitude, edge-radius profile. Those are the
  unspent coin measurements, and this seat runs them.
- **Cracking face:** U+1FAEB identified in seat 008, Emoji 18.0
  approved September 2026, author post 2026-10-07, literal
  codepoint/keyword byte forms tested — but against the
  pre-exact-z oracle context (old z variants, no c role). The
  unspent parts are the chronology/presence certificate and the
  role forms under the post-116 oracle (exact-z k→d derivation
  and c), which seat 008 could not run.

Prior expectation, stated honestly: both elements retire. The
coin is a rendered gold disc whose every measured channel has
been decoration-shaped, and the cracking face postdates the
image it would have to be encoded in. The certificate, not a
discovery, is the expected result — and it is the useful one,
because it converts two perpetual role-hunting targets into a
closed evidence list with named revival conditions.

## Method (`run.py`, CI only, pure stdlib, deterministic)

- **Anchors asserted (proven only):** header 39; 9 significant
  `s` bytes all odd, sorted = sel9 {11, 41, 43, 91, 137, 161,
  171, 177, 217} all arm A; sel9 codepoint low bytes == H body;
  `mul_jac(1)` = G; R/Q roundtrips; exact-z recovery via the
  seat-116 construction (`recover_pubkey == TARGET_PUBKEY`);
  k→d algebra identity on a synthetic k. **Evidence audit:**
  8 exact strings asserted present across ANALYSIS.md, HINTS.md,
  seat 008 and seat 130 FINDINGS (064/085/119/129 deaths, 2/15
  residue, cracking-face post date, U+1FAEB/Emoji 18.0
  identification, this seat's ranking) — the certificate's
  evidence list is machine-checked, not re-typed from memory.
  Synthetic controls asserted: planted 34-cycle sinusoid
  recovered both signs at 0.5σ (seat-119 form; a sinusoid peak
  is ~0.95 robust σ, so 4σ would be a false control), planted
  34 impulse ticks recovered at 4σ after detrend, smooth m=2
  shading gives 0 peaks at 4σ, constant series σ=0, shuffle is
  a permutation, tile/pad forms. **No geometry, tick count,
  statistic or hit count is asserted** — all print.
- **Coin location + geometry:** seat-064 route copied (stdlib
  PNG decode with CRC, sha256 vs `data/puzzle.json`; saturated
  pixels spread > 40, bbox centre/radius). Geometry evidence
  printed: centre, radius, diameter, bbox, aspect, fill ratio,
  centroid offset, centre offset from image centre, saturated
  second-moment axis ratio/angle, distinct saturated colours and
  top-colour share, and distance of cx/cy/radius/diameter to
  the nearest multiple of 1/8/16/32/64/128/256 (nice-number
  census). **Geometry generates no scalars** — that lane is
  refused in advance as numerology; it is disposition evidence
  only. A 44-ring radial profile (0–1.10R: mean luminance, mean
  spread, saturated fraction per ring) prints the disc/symbol/
  rim structure in one pass. Extraction failure is a printed
  diagnostic, exit 0, certificate withheld for the coin.
- **New rim signals (the unspent measurement):** 720 angle bins
  (0.5°, image coordinates), radial ray scan 0.70–1.12R at
  0.5 px steps, four signals none of which seat 119 computed:
  `edge_sat` (outermost saturated radius, in R units — the
  edge-radius profile), `edge_dark` (outermost dark-outline
  radius lum<100 in 0.85–1.10R), `grad_mag` (mean |Δlum| per
  radial step in 0.88–1.04R — radial-gradient magnitude),
  `rb_balance` (mean (R−B)/(spread+1) in 0.90–1.00R — a
  colour-balance/hue proxy). Missing-edge bin counts print.
  Detrend (61-bin circular moving average), 3-bin smooth, peak
  detector (3/4/5 robust σ, 4° minimum separation), Fourier
  census m=8..64 with amp34 and amp34/median(m24..44) are
  seat-119 machinery copied unchanged, so rows are comparable:
  8 detector rows (4 signals × 2 signs), all printed.
  Amp34 bin-shuffle permutation (999 deterministic xorshift
  shuffles) prints for `edge_sat` and `grad_mag` as a
  **diagnostic only — it can neither open nor close the gate**
  (seat-129 rule: no goalpost movement after a negative).
- **Primary detector + gate (pre-registered):** primary by the
  seat-119 strength rule (4σ, 20–60 peaks, highest median peak
  strength, ties by signal/sign order; does not target 34).
  Scalars only if the gate passes **in full**: primary count
  30–38, spacing CV ≤ 0.20, Fourier amp at m=count ≥ 2× median
  amp over m=24..44 (excluding count), and bin-shuffle
  permutation p ≤ 0.001 (999 shuffles, i.e. zero exceedances)
  for that amp. Rationale: count/CV inherit seat 119's window;
  the amp-ratio + permutation pair replaces 119's emoji-alignment
  test with a periodicity test appropriate to edge signals,
  at equal or greater stringency, so decoration cannot buy a
  grind through a second door. Gate checks print individually;
  the permutation runs only if the first three checks pass.
- **Coin scalar lane (only on gate pass):** four byte streams
  in tick-angular order — angle byte, spacing byte
  (`round(spacing_deg·16)` capped), edge-radius byte
  (`round((edge_sat−0.70)·500)` clamped), peak-strength byte
  (`round(strength_σ·16)` capped). Each: every contiguous
  32-byte window, tile, reversed-tile, pad-right, all BE+LE.
  Count ≤ 38 ⇒ ≤ 20 generated per stream, **≤ 80 total**
  (asserted).
- **Cracking-face chronology:** date arithmetic asserted and
  printed: puzzle 2026-06-05 **[PROVEN, HINTS.md]**; Emoji 18.0
  approval September 2026 **[web via seat 008]**, bounded
  2026-09-01..09-30 so no exact approval day is invented;
  author post 2026-10-07 **[PROVEN, HINTS.md]**. Gaps:
  puzzle→approval 88–117 days, puzzle→post 124 days,
  approval→post 7–36 days. The face therefore cannot be in the
  image as an approved glyph with a platform rendering
  **[INFERENCE]** from the dates; draft/proposal designs
  existing earlier (seat 008) keep this from being a proof that
  the author had never seen the concept — the certificate
  claims postdating, not authorial ignorance.
- **Cracking-face presence census:** transcription codepoint
  counts for the face family (U+1FAEB cracking, U+1FAEA
  distorted, U+1FAE8 shaking, U+1FAE0 melting, U+1FAE9 bags)
  with positions; U+1FAEB count asserted 0 in the community
  transcription (a fact of the current tree, so a future
  transcription change goes red rather than silently voiding
  the certificate). Face-name rows (name contains "face"):
  count, positions, arm split, sel9 overlap printed — the
  "pointing at a face already in the spiral" reading (seat 008
  hypothesis (a)) gets its census.
- **Cracking-face role forms:** 54 base byte strings — 5
  face-family codepoints × 6 encodings (UTF-8, UTF-16BE,
  3-byte BE, 4-byte BE, decimal, hex) = 30; 13 phrase forms
  (the name, CLDR keywords breaking/crumbling/masking/
  resilience/reveal/tension/transformation, case and
  separator variants); 4 shuffle/repeat sequences with
  U+1F500/U+1F504; 7 chronology strings (post date, approval
  month, "Emoji 18.0", "1FAEB", "U+1FAEB") — each expanded
  tile32 / pad-right / pad-left / reversed-tile / raw integer,
  BE+LE = 10 per base = 540. Plus 2 face-row streams
  (positions mod 256, first-codepoint low bytes) × 8 forms
  (tile/pad-right/pad-left/reversed-tile, BE+LE) = 16.
  **Cracking generated = 556 exactly** (asserted). Overlap
  with seat 008's literal forms is deliberate and labelled:
  the delta is the oracle context — every unique scalar is
  checked as **k** (`x(kG) mod n == r`), **d** (compressed
  `dG` == target), **c** (`c·R == Q`) and **k_to_d**
  (`d = (s·k − z)·r⁻¹ mod n` with exact z, then d-oracle),
  exactly 3 oracle multiplications per unique valid scalar
  (asserted), duplicates/invalid counted, never rechecked.
  Coin gate-pass scalars go through the same checker.

## Counts

Exact by construction (asserted identities in code):

| Item | Count |
|---|---:|
| Evidence-audit strings | 8 |
| Coin detector rows | 4 signals × 2 signs = 8 (× 3 thresholds) |
| Radial profile rings | 44 |
| Diagnostic amp34 permutations | 2 × 999 shuffles (cannot gate) |
| Gate permutation | 999 shuffles, only if count/CV/ratio pass |
| Cracking bases × expansions | 54 × 10 = 540 |
| Face-row streams | 2 × 8 = 16 |
| **Cracking generated** | **556** |
| Coin generated | 0 unless gate passes, then ≤ 80 |
| **Maximum generated** | **636** (asserted bound) |
| **Expected generated** | **556** (gate expected to fail) |

Unique ≤ generated; oracle multiplications exactly 3 × unique
(asserted). Budget: PNG decode + bounded disc/rim passes are
seat-064/119 cost, permutations are 720-bin series, ≤ ~1,900
Jacobian multiplications worst case; elapsed prints in SUMMARY,
budget < 60 s, exit 0 either way. Prefixes: `ANCHOR`,
`EVIDENCE`, `SELFTEST`, `CHRONOLOGY`, `PRESENCE`, `CRACKING`,
`PNG`, `COIN`, `GEOMETRY`, `RADIAL`, `RIMNEW`, `FOURIER`,
`DETECTOR`, `PERM`, `TICKS`, `GATE`, `FAMILY`, `CERTIFICATE`,
`CANDIDATES`, `SUMMARY`.

## Verdict (CI-pending)

Certificate rule, fixed in advance:

- **Hits=0 and coin gate fails** → `RETIRE_AS_FLAVOUR_BOTH`:
  coin and cracking face are retired as data channels in every
  form tested across 064/085/119/129/008 and this seat, and
  stand as flavour-or-pointer only. The strict
  "no useless information" claim stays falsified by these 2/15
  elements, now with a closed evidence list instead of an open
  hunt. Revival requires author input (e.g. an author-pack
  answer naming either element) or a genuinely new named
  signal — not another reading of the same measurements.
  Seat 140's role table should record both as
  RETIRED_AS_FLAVOUR with this seat as the certificate.
- **Coin gate passes, hits=0** → `COIN_NOT_RETIRED_GATE_ANOMALY`:
  edge/gradient periodicity is anomalous at the pre-registered
  level but the four named tick streams are dead as k/d/c/k_to_d.
  The anomaly (which signal, count, CV, amp ratio, p) is the
  result and names exactly one bounded follow-up (e.g. tick
  angles against emoji angles under seat 119's alignment gate,
  now justified). Cracking face still retires on chronology +
  presence + role-form evidence. Do not widen the stream grid
  without that named reason.
- **Hit (any family/role)** → that element is assigned and
  carries the unknown in the named form; family + role print
  only, recovery is the owner's under the standing law (never
  commit a hitting WIF/privkey). Certificate withheld.
- **Coin extraction diagnostic** → certificate withheld for the
  coin (`CERTIFICATE_WITHHELD_COIN_EXTRACTION`); cracking-face
  results still stand. Fix location first; do not claim the
  negative.

Evidence list the certificate rests on (all machine-audited or
printed by this seat): coin interior dead (064), coin colour
dead by capacity (085), rim-tick alignment no primary detector
and gate fail (119), grey/coin/name no-signal certificate
(129), new edge/dark/gradient/colour-balance rim census with
planted controls (this seat), coin geometry + radial profile
(this seat), cracking-face chronology postdating the image
(008 + this seat), U+1FAEB absent from the transcription with
face-family census (this seat), cracking role forms dead under
k/d/c/k_to_d with exact z (this seat, expected).

Residual gaps, named so no future seat over-claims: coin
signals beyond the nine now measured (119's five + this seat's
four), e.g. true hue angle, texture/OCR of the coin symbol as
a glyph, rim bands inside 0.70R as angular series (radial
profile covers them radially only); detrend widths/thresholds
other than 61-bin and 3/4/5σ; tick-to-emoji alignment for the
new signals (only owed if the gate passes); cracking-face
readings that are pure pointer semantics ("masking → reveal"
as an instruction about normalization) — those are not data
channels and this certificate does not retire them as
*interpretations*, only as encodings; transcription conditional
(U+1FAEB absence and face rows inherit the single community
transcription, rows 9/52/244 suspect; seat 131 is the route
that weakens that conditional). None of these is a lead unless
this seat's printed statistics show structure.

## Next

Integrator: run CI, paste `EVIDENCE`, `CHRONOLOGY`, `PRESENCE`,
`GEOMETRY`, `RIMNEW`, `FOURIER`, `DETECTOR`, `PERM`, `GATE`,
`CERTIFICATE`, `CANDIDATES` and `SUMMARY` lines here. If the
certificate prints, seat 140 records coin + cracking face as
RETIRED_AS_FLAVOUR and Batch 15 allocates neither element a
seat without author input. If the coin gate passes, the
follow-up is the one named by the anomaly — not a general
re-grind.

## Traps and honest limits

- **No local execution, build or test** (CI-only law); counts
  are by construction, measured values are CI's to print.
- **No guessed asserts:** coin geometry, tick count, every
  statistic, gate outcome and hit count print as diagnostics
  with exit 0; asserts cover proven anchors, the evidence
  strings, synthetic controls, the U+1FAEB transcription fact
  and arithmetic identities only.
- **Sinusoid-control trap avoided:** a pure sinusoid peak is
  ~0.95 robust σ, so the planted-34 control runs at 0.5σ both
  signs (seat-119 form) plus impulse ticks at the gate's 4σ —
  a naive 4σ sinusoid assert would have gone red in CI and
  been misread as a detector failure.
- **Gate cannot be reached by cherry-picking:** signals,
  primary rule, thresholds, amp-ratio and permutation levels
  and seeds are fixed in `run.py` before CI; the amp34
  permutations are diagnostic-only in both directions;
  geometry nice-numbers generate no scalars however round
  they print.
- **Chronology honesty:** approval is bounded to September
  2026, not an invented exact day; postdating proves the
  approved glyph is not in the image, not that the author
  never saw a draft — the pointer/flavour readings survive
  the certificate, the encoding readings do not.
- **Overlap labelled:** cracking literal forms partly repeat
  seat 008 by design; the new content is exact-z k_to_d, the
  c role, chronology/presence census and face-row streams.
  A negative closes the role forms under the current oracle
  context, which is the form any future claim would need.
- Keyword-argument trap grep over `run.py`: clean (no
  keyword-named kwargs; the Batch 04/06 SyntaxError class).
  No f-strings, no base64, no `random` module in `run.py`.
  Hitting scalar and raw streams are never printed; tick
  angles and face-row positions print because they are the
  ordered census, and both are public geometry/transcription
  facts, not candidate material.
