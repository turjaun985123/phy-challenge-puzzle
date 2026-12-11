# Seat 006 — exact signed-text bytes (new dimensions only)

## Hypothesis

The dead 8192 search (CI run 48821213895) covered space/LF joiners over
`oracle.SEGMENTS` × **single**-LF-after-`online` × trailing-LF × curly
apostrophe. It never tried a **blank line** (double LF) after `online`.
Fetched OP (2026-12-11, https://bitcointalk.org/index.php?topic=5584952.0,
rendered text): title `Phy Challenge`; first line ends `...would allow
online`, then a blank line, then `payments to be sent ... no hashing. `
(trailing space in render), signature on the next line, then the talkimg
image link. Claim (labelled): that blank line is the author's "extra LF"
that "cannot simply be removed / fixed" (2026-08-28), and the PGP hint
`.\n` (period + LF) points at line-ending structure. Prime candidate:
`online\n\npayments ... hashing.` with no trailing newline — exactly the
community "complete text, no trailing newline, verifies" claim, with the
blank line our transcription collapsed.

## Method

`run.py`: deterministic, pure stdlib, no network. Recovery via the Jacobian
trick of `oracle.find_signed_layout` (precompute `r^-1·s·R` once per recid,
one `mul_jac` per variant), dedup by `(recid, z)`, counts printed per family
as `unique_tried` (generated counts below; dedup can only lower them).
HIT prints family + description + recovered (public) pubkey + count only;
no scalar is ever printed. Separator length in oracle text is printed by
the script for verification (expected 17 in `SEGMENTS[6]` and in
`SIGNED_TEXT`).

## Families searched (generated counts)

| Family | Dimension | Generated |
|---|---|---:|
| `prime_op_layout` | online break `\n\n` / `\n\n ` / ` \n\n` / `\r\n\r\n` × trailing `""`,`\n`,` `,` \n`,`\n\n`,`\r\n` × curly on/off | 48 |
| `a_doublelf_subsets` | each of 10 joins space or `\n\n`, online=`\n\n` | 1024 |
| `a_lf_vs_doublelf_subsets` | each join `\n` or `\n\n`, online=`\n\n` | 1024 |
| `a_crlf_subsets` | each join space or `\r\n`, online=`\r\n\r\n` | 1024 |
| `a_other_joiners` | joiners `\r`,`\t`,`\n `,` \n`,`  `,`\n\t`,`\r\n\r\n`: uniform + single deviation from all-space + single deviation from all-LF, online=`\n\n` | 147 |
| `b_separator` | `=` count 1..32 × 8 surroundings (space/LF/double-LF/none combos, separator on own line) × trailing `""`,`\n`,` `, online=`\n\n` | 768 |
| `c_double_space_subsets` | double-space-after-period subsets over the 6 internal `. ` sites × trailing `""`,`\n`, online=`\n\n` | 128 |
| `c_endings` | final `hashing` endings: `.`, none, `..`, `.\n`, `. `, ` \n`, `.\n\n`, `.\r\n`, `!`, `...`, `.\t` × online space/`\n\n` | 22 |
| `c_apostrophe` | `here's` apostrophe variants (straight, curly, backtick, none, left-quote, modifier) × online | 12 |
| `c_wrapped` | whole text wrapped in `"…"`, `“…”`, `'…'`, `[…]` × online | 8 |
| `c_headline` | prepended headline (`Phy Challenge` evidenced as thread title; casing/joiner variants are guesses) × 6 joiners × online | 72 |
| `c_author_date` | author/date line formats (`2026-06-05`, `05/06/2026`, `June 05, 2026`, with time, `kTimesG` casing, no-`The`, …) × online | 38 |
| `c_appended` | appended corrected/first-posted signature and/or talkimg image URL/`[img]` markup (evidenced OP lines; joiners guessed) × online | 48 |
| `c_leading` | leading `\n`,` `,`\n\n`,BOM,`\t`,`\r\n`, online=`\n\n` | 6 |
| `c_truncations` | segment spans (abstract only, headline part only, prefixes, suffixes) × joiner space/`\n`/`\n\n` × online | 150 |
| `d_digests` | 12 representative texts × 16 digest constructions: single SHA256, SHA256d/single without prefix, prefix without varint/length-byte/LF, ascii/LE64/BE32 length, little-endian digest, raw-text-int/first32/last32 as z, msg+LF. Electrum-style is byte-identical to the standard Bitcoin prefix construction and is included only to document that equivalence | 192 |
| `d_recid` | same 12 texts, standard z, recid 1/2/3 (BIP137 header interpretations collapse to recid) | 36 |
| `e_scalar_as_d` / `e_scalar_as_k` | whitepaper-diff numeric candidates (below), checked as `d`, and as `k` under z(base) and z(online-double-LF) | printed by script |

Total generated text/digest variants: 4747, plus the diff-scalar checks
(count printed). Well under the ~20000 bound; one `mul_jac` each.

## Word-level diff vs original whitepaper abstract

Original abstract embedded in `run.py` from memory of the Bitcoin whitepaper
(Satoshi Nakamoto, 2008) — labelled source, not fetched in this seat;
`run.py` prints the exact `difflib` opcodes and word counts in CI.
Parody abstract = `SEGMENTS[:6]` (up to `minimal structure.`).
Manual diff table (word counts; letter counts alpha-only):

| # | Original | Parody | Words orig→parody | Letters orig→parody |
|---|---|---|---:|---:|
| 1 | peer-to-peer | P2P | 1→1 | 10→2 |
| 2 | electronic cash | modular values | 2→2 | 14→13 |
| 3 | financial institution | fractional reserve banking system | 2→4 | 20→30 |
| 4 | double-spending | private key recovery | 1→3 | 14→18 |
| 5 | timestamps transactions | spacestamps information | 2→2 | 22→22 |
| 6 | hashing them | carefully measuring it | 2→3 | 11→20 |
| 7 | hash-based | phylo-based | 1→1 | 9→10 |
| 8 | proof-of-work (×2) | proof-of-equivalence (×2) | 1→1 each | 11→18 each |
| 9 | itself … and proof that it came from the largest pool of CPU power | not only … but proof that it serves the chain | — | — |
| 10 | As long as a majority of CPU power … outpace attackers. (whole sentence) | deleted | 28→0 | — |
| 11 | The network requires minimal structure. | The network **itself** requires minimal structure. | +1 | +6 |
| 12 | Messages are broadcast … while they were gone. (tail) | deleted; replaced by separator + headline sentence | 31→0 | — |
| 13 | — | `=================` (17 `=`) + `The kTimesG 2026/06/05` + `Bitcoin has worst weekly fall since 2022 looks bad this bearish cycle around and no end is in sight, so here's a puzzle for everyone, no loose ends, no hashing.` | 0→30 (headline sentence) | — |

Notable numeric/structural features (claims labelled as observations, not
instructions): swap 5 is letter-count preserving (22→22,
timestamps→spacestamps, transactions→information); swaps 2, 7 are near-
preserving (14→13, 9→10); separator is 17 `=`; date digits `2026/06/05`;
headline sentence is 30 words; two whole original sentences/tail deleted.
`run.py` derives bounded candidate scalars from every diff opcode (word
indices, word/letter counts per swap, totals, decimal/byte concatenations,
sum, product mod n, ascii-int and a1z26 of swapped phrases) and oracle-checks
each as `d` and as `k` (k-checks are conditional on the two candidate z
values — labelled limitation; layout must be settled first).

## Verdict

**Pending CI** (no local execution per laws). Per-family verdict is whatever
CI prints: a `HIT family=... desc=...` line names the exact layout; absence
means not found in that family. This file must be updated by the coordinator
with the CI verdict and the printed `unique_tried` counts before any
"not found" claim is made.

## Most likely remaining byte-layout explanation (ranked, labelled guesses)

1. Blank line after `online` (`\n\n`) — evidenced in rendered OP, untested
   by the dead 8192 search. If prime family hits, done.
2. Signed text includes material outside the paragraph: thread title,
   signature line, or image markup (families `c_headline`, `c_appended`).
3. Separator count/surroundings differ from transcription (`b_separator`),
   or CRLF throughout from a Windows wallet (`a_crlf_subsets`).
4. A word-level transcription error (one word different from OP) — no
   joiner search can fix that; next step would be single-word substitutions
   from the whitepaper original at each swapped phrase.
5. Community "verifies" claim is wrong or was over a text we do not have
   (e.g. BBCode source of the OP); next step: fetch OP BBCode-equivalent
   variants (`[b]`, `[img]`, `[url]`) and single-word diff substitutions.

## Next step

Coordinator: run in CI, record per-family `unique_tried` + HIT/hits=0 here.
If hits=0, Batch 02 seat: BBCode-source layouts + single-word substitutions
at swapped phrases + separator/headline cross-product with the prime layout.
