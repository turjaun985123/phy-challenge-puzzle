# Seat 116 (Batch 12) — wap2 OP reconstruction `z` lane

Status: **designed, CI-pending.** No local execution was performed
(CI-only law; write + grep + parse only). Counts are exact by
construction; the verdict becomes final only when CI prints it on
the integrating commit. A hit prints `HIT` + family/description/
recid and the recovered text (publishable) — never a scalar,
never a WIF.

Labels: **[PROVEN]** fetched verbatim this seat or arithmetic ·
**[CLAIM]** author/community statement · **[INFERENCE]** follows
from labelled premises · **[RECON]** reconstructed byte shape,
not observed bytes.

## Fetch record (2026-12-11, page-text fetch only, no live browser)

Route proven by seat 091 (wap2 returns full text where normal
pages 3–7 render header-only). This seat fetched the OP itself:

- `https://bitcointalk.org/index.php?topic=5584952.0;wap2` —
  full OP text (below), 5 posts on the page, pagination `(1/25)`.
- `https://bitcointalk.org/index.php?topic=5584952.0;wap` —
  same OP structure, code blocks bracketed by `--` lines.
- `https://bitcointalk.org/index.php?topic=5584952.0` — normal
  view: OP msg66802369, June 05, 2026, 07:15:46 PM, last edit
  July 29, 2026, 03:48:43 PM by kTimesG; talkimg image link
  after the signature; edit note after a horizontal rule.

## Archived reconstruction [PROVEN as rendered; joins INFERENCE]

The wap2 rendering of the OP, verbatim in structure (blank lines
are blank lines in the fetch; the long paragraph wraps in the
fetch at extractor width, not at source breaks):

```text
kTimesG:

Code:

A purely P2P version of modular values would allow online

payments to be sent directly from one party to another without
going through the fractional reserve banking system. Digital
signatures provide part of the solution, but the main benefits
are lost if a trusted third party is still required to prevent
private key recovery. We propose a solution to the problem
using a peer-to-peer network. The network spacestamps
information by carefully measuring it into an ongoing chain of
phylo-based proof-of-equivalence, forming a record that cannot
be changed without redoing the proof-of-equivalence. The chain
not only serves as proof of the sequence of events witnessed,
but proof that it serves the chain. The network itself requires
minimal structure.

=================

The kTimesG 2026/06/05 Bitcoin has worst weekly fall since 2022

looks bad this bearish cycle around and no end is in sight, so
here's a puzzle for everyone, no loose ends, no hashing.

Code: J0d1vHyLWQXkQWZBhfQmZWu8jgXA54DgLx+bPJQNBrL4AAAAAAAAAAAAAAAAAAAAAAAAAAAAAABbiQspK6Gr2bE

2026-07-30 edit: fixed BACKSPACE cat incident (missing "J" character)
```

The `;wap` view shows the identical structure with `Code: --`
headers and `--` footers around both code blocks, the signature
on its own line inside the second block. The normal view
collapses the separator and headline joins to spaces in text
fetch but preserves the blank line after `online`, shows a
trailing space after `no hashing.`, the signature **without**
its padding character, the talkimg image on the signature line,
a horizontal rule, then the edit note.

## What is new here, and what is not

New source facts **[PROVEN]**:

1. The signed text sits in a **code block**, and the signature
   in a second code block. No prior `z` seat had this as
   evidence; seat 011 tested `[code]` wraps as one guess among
   many, seat 067 modelled a wap2 document around the prime
   layout (blank line after `online` only) without fetching it.
2. **Four blank-line joins**, not one: after `online`, after
   `minimal structure.`, after the 17-character separator line,
   and after `since 2022`. The normal-view transcription every
   dead variant derives from collapsed the last three joins to
   spaces. Seat 011's `e_single_break_online_blank` tested one
   extra break at a time on top of the online blank line; the
   simultaneous three further blank-line joins were never
   generated. The exact wap2 core (all four joins blank-line,
   no trailing newline) is therefore a genuinely untested
   candidate for the community claim that the complete text
   with no trailing newline verifies **[CLAIM]**.
3. The headline and the tail are separate lines/paragraphs in
   the source, split after `since 2022` — the oracle
   `SEGMENTS` boundary guesses (date | Bitcoin, sight, |
   so here's) are *inside* those lines, not at their ends.

Not new: the signature displayed without padding (seat 011
already recorded it; both views reconfirm), the trailing space
after `no hashing.` in the normal render (seat 011), the image
URL and edit note (seats 011/067 constants reused).

Honest scope limits:

- This is the **current edited OP** (signature with `J`, edit
  note present), fetched 2026-12-11. The June original differed
  at least in the signature; family `c_full_op` carries the
  first-posted signature form, but a pre-edit OP without the
  edit note and with original joins is covered only through
  the tail/signature grid, not observed.
- A text fetch may collapse single line breaks inside the
  paragraph to spaces and strip the image/rule in wireless
  views **[INFERENCE from the normal-vs-wap2 collapse]**. The
  blank-line joins survive fetch in both views, so they are
  the load-bearing reconstruction; single-break residuals are
  modelled in families `f`/`g`, not observed.
- Whether the signed bytes are the code-block *content*, the
  BBCode source, or a browser copy of either rendering is
  unknown; families `b`/`c`/`d` span those three readings.
- `z` may still not be a hash of post-derived text at all
  (author solved for the message bytes, seats 001/010). A
  negative here does not touch that fork.

## Method

`run.py` (deterministic, pure stdlib, no network): the wap2 core
is derived from `oracle.SIGNED_TEXT` at the four evidenced
markers, with asserts that the markers are unique, the
whitespace-normalized core equals the transcription word for
word, the core has exactly four blank-line joins, and the
separator is 17 characters — so the only new information over
the transcription is the joins, and any word-level typo would
fail the assert in CI rather than silently test wrong bytes.
Recovery `Q = A_recid − (z·r⁻¹)·G` for recids 0 and 1 (header
39 gives recid 0; `r + N >= P` asserted, so recids 2/3 have no
curve point), fixed-base 5-bit window multiplier, Jacobian
x-compare, parity on x-match only, as proven in seats
012/041/067. Dedup by `z`, seeded with the six dead prime
layouts (online space/LF/blank-line × trailing LF), skipped and
counted, never re-tested. KATs gate the verdict: byte-`z` vs
`oracle.message_z`, window multiplier vs `oracle.mul_jac`
(5 scalars incl. 0 and `n−1`), Jacobian hit test on the target
and its parity flip, header/recid, `s` significant bytes vs the
record, fast-path recovery vs `oracle.recover_pubkey` on the
exact wap2 core, first 32 unique checks cross-checked against
the slow oracle path. Any `KAT-FAILURE` / `kat_bad>0` /
`cross_bad>0` invalidates the run. Per-family generated counts
and the total are asserted in code; `recovery_checks` is
asserted to equal twice the unique count.

## Families (generated counts, exact by construction)

| Family | Construction | Generated |
|---|---|---:|
| `a_core_layouts` | 4 wap2 join sites × joiner (space / LF / blank line / CRLF blank line) = 256 × trailing (`""` / LF / space / space+LF) | 1,024 |
| `b_code_wrappers` | exact wap2 core × prefix (bare / `[code]` forms / `Code:` forms / wap `Code: --`) 8 × suffix (`[/code]` forms / wap `--`) 6 × trailing 3 | 144 |
| `c_full_op` | code block 1 form 4 × join to signature block 3 × signature form (displayed no-padding / corrected / first-posted) 3 × signature wrapping (bare / `[code]` / `Code:` inline / `Code:` block) 4 × image form (none / `[img]` png / bare png / `[img]` page) 4 × tail (none / edit / `[hr]`+edit / `---`+edit) 4 | 2,304 |
| `d_wap2_copy` | browser copy of the wap2 OP: header chrome 4 × body form 3 × signature after-block 4 × edit note 2 × trailing 2 | 192 |
| `e_blankline_artifacts` | stray-space/CRLF forms of the blank line at all 4 sites simultaneously, 5^4 × trailing 2 | 1,250 |
| `f_sentence_joins` | 5 sentence joins inside the paragraph (space / LF / blank line), wap2 joins elsewhere fixed, 3^5 × trailing 2 | 486 |
| `g_head_tail_internal` | headline/tail internal joins (date \| Bitcoin, sight, \| so here's) 4^2 × trailing 4, wap2 joins elsewhere fixed | 64 |

Total generated **5,464** (asserted); unique tried ≤ that after
dedup/seeding, printed per family by CI with
`variants_generated`, `variants_unique`, `skipped_seen`,
`recovery_checks` (= 2 × unique, both valid recids),
`cross_bad`, `x_only`, `hits`, elapsed. Expected on a negative:
`kat_bad=0`, `cross_bad=0`, `hits=0`, exit 0.

Residual overlap, bounded and deliberate: single-join cells of
family `a` re-enter dead territory (8192 segment layouts,
seat 011 single breaks) but only as cells of the simultaneous
grid, with seeded forms skipped by dedup; `[code]` wraps recur
from seat 011 only around the wap2 core, never around the prime
layout it used. Everything else is a byte shape no prior seat
generated, because no prior seat had the wap2 source text.

Keyword-kwarg trap grep over `run.py` and this file: clean
(verified by grep before delivery). No f-strings in `run.py`.

## Verdict (CI-pending)

Read the CI printout as: KATs clean plus a `HIT family=…
desc=… recid=…` line (with `HIT-TEXT`) names the exact bytes
that recover the target pubkey — that settles `z` exactly, the
highest-value non-hit event in the programme, and hands `z` to
the `k`-extraction seats (`d` then follows by algebra once `k`
is known). KATs clean with `hits=0` excludes the wap2
reconstruction and its modelled neighbourhood above (unique
count as printed): the signed bytes are then not the wap2 code
content, its BBCode source, a wap2/wap browser copy, or the
full-OP forms at the crossed granularity — leaving (1) a
pre-edit OP shape outside the signature/tail grid, (2) single
breaks inside the paragraph at sites families `f`/`g` did not
vary (arbitrary word boundaries, seat 011 territory, but now
crossed with the wap2 joins — the named residual), (3) chrome
details outside the modelled variants, or (4) non-text `z`
**[INFERENCE]**. Coordinator: record per-family `unique_tried`
+ HIT/`hits=0` here after the CI run before any "not found"
claim; if HIT, record the recovered text in ANALYSIS.md and
never print or commit a hitting key.

## Next step

If `hits=0` with KATs clean: the one named residual worth a
future seat is seat 011's arbitrary-boundary single break
crossed with the wap2 joins (150 boundaries × break forms,
bounded), since every prior arbitrary-break test sat on the
prime layout. Beyond that, do not widen wap2 chrome grids;
exact `z` then rests on the author question pack (Q4) or on a
`c`-role hit bypassing `z` entirely. Either way the wap2 OP
structure above is now the archived source text for any future
`z` seat, replacing the collapsed normal-view transcription.
