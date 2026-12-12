# Dead-list registry — revival gates (seat 149)

Source of truth is the `REGISTRY` data in `run.py` in this
directory (131 entries, ids 1–131), machine-checked in CI
against `ANALYSIS.md`. This file is the human gate rulebook; it
deliberately does **not** duplicate the 131 rows, so the two
cannot drift. To read a family's exact scope and revival
condition, read its `run.py` entry; CI asserts its needle is an
exact substring of `ANALYSIS.md`.

## The gate rule

A registered family may be re-run **only** when its named
revival condition has fired. "Same family, small tweak" is a
re-grid and is out of bounds. A form provably outside the
declared scope is a *new* family: pre-register it (scope,
counts, role) in the new seat's FINDINGS before running, and
add a registry entry when it closes.

## Statuses (counts by construction, CI-printed)

| Status | Count | Meaning |
|---|---|---|
| DEAD | 104 | tested in declared scope, hits=0 |
| SUPERSEDED | 8 | closure replaced by a later seat (mostly exact-z, 116) |
| INVALID | 7 | gate/pipeline invalid; no evidence either way |
| REFUTED | 5 | claim refuted (checksum, 129-class, strict no-useless, missing-char, PGP-as-char) |
| RETIRED | 4 | lead retired by criterion (meta 121, c 120, flavour 136, grey/coin/name measurement 129) |
| CERTIFIED | 3 | closure certificate (z-uniqueness 124, arm-B 137, image no-gate 139) |

## Revival codes (counts by construction, CI-printed)

| Code | Count | Fires when |
|---|---|---|
| R-TRANSCRIPTION | 37 | independent transcription diff in rows the family reads (131/134/142 route); rerun diffed rows only |
| R-OUTSIDE | 30 | form provably outside declared scope, pre-registered as new family |
| R-GATE | 21 | named signal gate fires first (129/139 govern grey/coin/name/image) |
| R-SUPERSEDED | 18 | already revived/replaced; status lives under the named later entry |
| R-NEW-DATA | 12 | named missing artifact/data arrives (templates contract, scripts, table versions) |
| R-AUTHOR | 7 | author answer (named Q) or new author statement naming the channel |
| R-NONE | 6 | never: author denial, arithmetic, or exact-z + uniqueness |

## How the machine check works

1. **Forward:** every entry's needle is an exact substring of
   `ANALYSIS.md` (bold markers and line wraps included).
2. **Reverse:** `ANALYSIS.md` parses to 96 bullets;
   `BULLET_MAP` claims each bullet exactly once (registry ids
   or a named non-dead reason) and each registry id exactly
   once. A new closure bullet with no registry entry fails CI;
   a registry entry claimed by no bullet fails CI.
3. **Seat coverage:** seats 001–140 are each in the registry
   or in `NON_DEAD_SEATS` (002, 003, 007, 020, 113, 115, 116,
   125, 135) with a reason; registry seats have experiment
   directories on disk.
4. **Discrepancies X1–X11** are pinned by exact needle (see
   FINDINGS.md). Fixing `ANALYSIS.md` breaks the pin on
   purpose: re-audit the registry, then update the pin.

## Adding a closure (future batches)

Append entries with the next ids, add the bullet-map row for
the new `ANALYSIS.md` bullet, extend seat coverage, and bump
the pinned counts (entries, bullets, map rows) in `run.py` in
the same commit. If CI fails on a needle, the needle is wrong
or `ANALYSIS.md` changed — never weaken the assertion to pass.
