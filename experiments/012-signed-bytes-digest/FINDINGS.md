# Seat 012 — signed-bytes digest constructions × best layouts + PGP `.\n` semantics

## Hypothesis

Batch 01 left two coupled unknowns: the exact signed-text bytes and the
digest construction. The 8,192 standard-digest layouts (CI 48821213895)
and seat 006's 4,864 variants (incl. 16 digests × 12 texts, recid 1–3 ×
standard z × 12 texts) recovered nothing. This seat tests the cross
product that neither covered: **remaining digest constructions over the
full layout mask space and prime layouts**, plus the PGP plaintext
`.\n` (seat 007, MDC-verified) read as a layout instruction in placements
the earlier searches did not put it: LF kept alongside the space after a
sentence period (`.␊␣`, `.␣␊`), double-LF/CRLF after periods under
online-breaks seat 006 did not combine them with, `.\n` appended /
prepended / inserted as its own token, one extra LF at every
intra-segment word boundary (the author's "extra LF" need not sit at a
segment join), and LF after every period including the final one.

Two equivalences shrink the space and are documented, not re-tested:
Electrum-style message signing uses the byte-identical
`\x18Bitcoin Signed Message:\n` + varint prefix, so "Electrum variant"
= standard digest (KAT-asserted in `run.py`, then skipped in the cross
product); BIP137 header interpretations collapse to recid 0–3, and
negating `s` is the same recovery point as flipping recid parity
(`(-s)·R = s·(-R)`), so recid 1–3 × digests covers all sign/header
readings for both `x = r` and `x = r + n`.

## Method

`run.py`: deterministic, pure stdlib, no network, exit 0. Recovery
`Q = A − (z·r⁻¹)·G`, `A = r⁻¹·s·R` precomputed per recid. The scalar
multiplication is a fixed-base 5-bit window table over `G` (Jacobian
additions only, no per-check inversion; target x compared in Jacobian
form, parity resolved only on an x match, x-only matches counted
separately). KATs gate the verdict: window multiplier vs
`oracle.mul_jac` on 7 scalars (incl. 0 and `n−1`), synthetic-hit and
parity-flip rejection for the Jacobian hit test, standard/Electrum
digest equivalence; the first 32 family checks are cross-checked
against the slow oracle path. Any KAT failure prints `KAT-FAILURE` and
invalidates the verdict.

**No-repeat guarantee:** before any family runs, the dedup set is seeded
with the exact `(recid, z)` keys of the dead 8,192 standard layouts and
seat 006's digest/recid checks over its 12 texts; generated checks
landing on a seeded key are skipped and counted (`skipped_seen`), never
recovery-tested. Seat 006's standard-digest layout families are avoided
by construction (e.g. `.\n\n` period subsets only under online
space/single-LF, since seat 006 covered them under online double-LF);
residual overlap is O(10) checks inside `pgp_sentence_all` all-on forms.
A HIT prints family + description + recid + recovered (public) pubkey +
count only; no scalar is ever printed.

Layout sets: **mask layouts** = all 1,024 space/LF joiner combinations
over the 10 segment joins (online space, no trailing, straight
apostrophe); **prime layouts** = 48 = 4 join patterns (all-space,
all-LF, separator-own-line, all-double-LF) × online break
(space/`\n`/`\n\n`) × trailing (`""`/`\n`) × curly apostrophe.
The base text is longer than 252 bytes (exact length and varint bytes
printed by the script), so the canonical varint is the 3-byte
`fd`+LE16 form — which is why single-byte/ascii/LE32/BE16 varint
mis-encodings are genuinely distinct constructions here.

## Families searched (generated counts; unique printed by CI)

| Family | Dimension | Generated |
|---|---|---:|
| `digest_x_mask` | 8 core digests × 1,024 joiner masks. Core: SHA256d no prefix, single SHA256 raw text, SHA256d prefix-no-varint, single prefix-no-varint, single prefixed+varint, z byte-reversed (standard), varint `fe`+LE32, length byte mod 256 | 8,192 |
| `digest_ext_x_prime` | 34 extended digests × 48 prime layouts: triple SHA256 (prefixed/bare), SHA256-of-hexdigest forms, SHA-512 first/last-32 truncations, SHA3-256, BLAKE2s, SHA1, prefix casing variants, wrong prefix length bytes (`17`/`19`/`00`), prefix trailing-space / no-colon, varint forms (LE32/BE16/LE16 no-`fd`, `fd`+BE16, `ff`+LE64, ascii, BE64), byte-reversed z (bare double/single), prefix-only-in-second-hash, varint-of-prefixed-length, varint-after-msg, Electrum-identical (48 generated, all skipped as equivalent) | 1,632 |
| `recid_x_digest_prime` | recid 1,2,3 × (standard + 8 core digests) × 48 prime layouts | 1,296 |
| `pgp_period_subsets` | sentence-period forms `.\n␣`, `.␣\n`, `.\n\n`, `.\r\n` over subsets of the 6 internal `.␣` sites (63 non-empty masks) × online breaks (3/3/2/3 per form, see Method) × trailing `""`/`\n`, standard digest | 1,386 |
| `pgp_affix_insert` | `.\n` appended (5 affix forms) / prepended (4) × 3 join patterns × 3 online × 2 trailing = 162, plus `␣.\n␣` inserted at each of 10 segment joins × online space/double-LF × trailing = 40, standard digest | 202 |
| `pgp_extra_lf_word` | one extra LF at each intra-segment word boundary (139 by manual count, printed by script; the after-`online` boundary excluded as covered) × 4 forms (replace space with `\n` / `\n\n`, insert LF after / before the space) × online space/double-LF, standard digest | 1,112 |
| `pgp_comma_subsets` | `,\n` subsets over the 6 comma sites (63 masks) × online space/double-LF × trailing, standard digest | 252 |
| `pgp_sentence_all` | LF form after **every** internal period (5 forms incl. plain `.\n`) × online 3 × final-period tail (`""`/`\n`/`␣`/`\n\n`) × curly on/off, standard digest | 120 |
| `digest_x_pgp` | 8 core digests × 39 period+LF layouts (sentence-all forms × online × final `""`/`\n`, plus append/prepend affixes on the online-double-LF base) | 312 |

Total generated: **14,504** checks before dedup/seeding; the script
prints per-family `generated`, `unique_tried`, `skipped_seen`, totals,
cross-check count, and elapsed seconds. Attempt count for the record is
`total_unique_tried` from CI.

## Verdict

**Pending CI** (no local execution per laws). Read the CI printout as:
all `KAT … PASS` lines plus `cross_bad=0` and a `HIT family=… desc=…`
line names the exact digest construction + layout that recovers the
target pubkey — that settles `z` exactly, which is the missing input
for extracting `d` from any image-derived `k`. KATs green with
`hits=0` excludes every construction/layout pair above (unique count as
printed) and, combined with Batch 01, makes "standard digest, text
bytes differ at word level" or "z derived from non-text material" the
leading explanations. Any `KAT-FAILURE` invalidates the run; fix round
first. This file must be updated by the coordinator with the CI verdict
and printed counts before any "not found" claim is made.

## Next step

If hits=0 with KATs green: stop widening digest constructions over this
transcription — the remaining probability mass is word-level text
difference (seat 011 source/BBCode territory) or a `z` that is not a
hash of the text at all (e.g. author solved for the message bytes, per
seat 001/010 construction-order algebra). Cheap leftovers if a future
seat wants them: swapped `r`/`s` recovery, prefix containing an
address, RIPEMD-160/HASH160 (skipped here: `hashlib` availability is
platform-dependent, which would make counts non-deterministic), and
core digests over the full word-boundary extra-LF set.
