# Dead-list registry v2 — revival gates (seat 159)

Source of truth is the `REGISTRY` data in `run.py` in this
directory (141 entries, ids 1–141, through Batch 15),
machine-checked in CI against `ANALYSIS.md` scoped to
before any `## Batch 16 results` section, needles
whitespace-normalized. This file is the human gate
rulebook; it deliberately does **not** duplicate the 141
rows, so the two cannot drift. Seat 149's v1 rulebook is
superseded by this file (entry 140).

## The gate rule

A registered family may be re-run **only** when its named
revival condition has fired. "Same family, small tweak" is
a re-grid and is out of bounds. A form provably outside
the declared scope is a *new* family: pre-register it
(scope, counts, role) in the new seat's FINDINGS before
running, and add a registry entry when it closes. Seats
144/150 are the worked example: pre-registered outside
forms, run, dead, registered as entries 134/141.

## Statuses (counts by construction, CI-asserted)

| Status | Count | Meaning |
|---|---|---|
| DEAD | 109 | tested in declared scope, hits=0 |
| SUPERSEDED | 8 | closure replaced by a later seat (mostly exact-z, 116) |
| INVALID | 8 | gate/pipeline invalid; no evidence either way (new: 142, entry 132) |
| REFUTED | 5 | claim refuted (checksum, 129-class, strict no-useless, missing-char, PGP-as-char) |
| RETIRED | 4 | lead retired by criterion (meta 121, c 120, flavour 136, grey/coin/name 129) |
| CERTIFIED | 7 | closure certificate (z-uniqueness 124, arm-B 137, image 139, elsewhere 143, sensitivity 147, flavour-final 148, registry-v1 149) |

## Revival codes (counts by construction, CI-asserted)

| Code | Count | Fires when | Batch 15 audit |
|---|---|---|---|
| R-TRANSCRIPTION | 37 | independent transcription diff in rows the family reads; rerun diffed rows only | NOT fired (142 artifact absent) |
| R-OUTSIDE | 35 | form provably outside declared scope, pre-registered as new family | exercised legitimately (144/150 → entries 134/141) |
| R-GATE | 22 | named signal gate fires first (129/139 grey/coin/name/image; 147 rules R1–R4) | NOT fired (146 null-consistent) |
| R-SUPERSEDED | 19 | already revived/replaced; status lives under the named later entry | fired for registry v1 only (entry 140) |
| R-NEW-DATA | 14 | named missing artifact/data arrives, then unchanged contract | NOT fired (142/145 artifacts absent) |
| R-AUTHOR | 8 | author answer (named Q) or new author statement naming the channel | NOT fired (pack NOT posted) |
| R-NONE | 6 | never: author denial, arithmetic, or exact-z + uniqueness | unchanged |

Net Batch 15 verdict: **revival_gates_fired=0.**

## How the machine check works

1. **Scope:** all checks run on ANALYSIS text before any
   `## Batch 16 results` section, so appending Batch 16
   cannot break counts (seat 149 self-reference lesson).
2. **Forward:** every entry's needle is a
   whitespace-normalized substring of scoped ANALYSIS.
3. **Reverse:** scoped ANALYSIS parses to 103 bullets;
   `BULLET_MAP` claims each bullet exactly once (registry
   ids or a named non-dead reason) and each registry id
   exactly once.
4. **Seat coverage:** seats 001–150 each in the registry
   or in `NON_DEAD_SEATS` (002, 003, 007, 020, 113, 115,
   116, 125, 135, 141) with a reason; registry seats have
   experiment directories on disk.
5. **Discrepancies X1–X14** pinned by normalized needle
   (see FINDINGS.md). Fixing ANALYSIS breaks the pin on
   purpose: re-audit, then update the pin.
6. **Revival audit:** one evidence-pinned row per code,
   fired or not, asserted in CI.

## Adding a closure (registry v3, after Batch 16)

Copy this directory, move the scope split to
`## Batch 17 results`, append entries with ids 142+, add
bullet-map rows for the Batch 16 bullets, extend seat
coverage to 160, bump pinned counts (entries, bullets,
map rows, histograms) and re-audit every revival code
against Batch 16 actuals — all in the same commit. If CI
fails on a needle, the needle is wrong or ANALYSIS
changed — never weaken the assertion to pass.
