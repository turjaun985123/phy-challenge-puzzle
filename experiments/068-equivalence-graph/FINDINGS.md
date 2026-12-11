# Seat 068 — Equivalence graph edge stream (Batch 07)

Status: **designed, CI-pending.** No local execution was performed
(CI-only law). Edge counts, unique counts and hits are printed by
CI; nothing below claims them in advance. A hit prints `HIT` +
family labels only — never the scalar, never a WIF.

## Hypothesis

Seat 060 ranked this lane eighth for Batch 07: seats 005/018 read
equivalence **class** ids, occurrence and tone-rank streams, seat
056 class sizes, seat 057 class representatives — all dead
(hits=0, ANALYSIS.md Batches 01–06). The pairwise structure the
phrase "phylo-based proof-of-equivalence" literally names was
never read as data: the graph over the 256 transcription rows
joining rows that differ by exactly one modifier unit. If `k`
(or `d`) was assembled from that structure, it should appear in
the degree stream or the edge-endpoint streams in draw order,
without hashing (author: "no hashing"), checked as `k` z-free
(`x(k·G) mod n == r`) and as `d` (target pubkey) with one
`oracle.mul_jac` per unique scalar.

## Method

Data: `experiments/002-emoji-transcription/transcription.csv`
codepoint tuples, draw order 1..256, arm A odd / arm B even
(community transcription, conditional as everywhere; anchors
re-asserted: header 39, `s` 9 significant all-odd bytes, sel9
positions all arm A, sel9 low bytes == H body byte-for-byte and
on-curve, `mul_jac(1)` == generator, 256 distinct rows, full
equivalence 153 classes, base+gender-neutral 129 classes).

**Edge definition (precise; `classify()` in `run.py` is the
definition, 20 synthetic cases asserted, symmetry included).**
A row splits into ZWJ parts at U+200D: part 0 is the base
component, parts ≥ 1 are ZWJ components. Modifier units attach
after the base codepoint, never before it. Two distinct rows
have an edge iff exactly one single-unit difference separates
them, finer type winning when several descriptions fit (one
edge, one type):

- **tone** — one skin-tone codepoint (U+1F3FB..U+1F3FF)
  substituted, inserted, or deleted; rest identical.
- **gender** — gender sign U+2640 ↔ U+2642 substituted; a gender
  segment (ZWJ + sign, optional VS) inserted/deleted; or one
  base substituted within a gender group (man/woman/person, old
  man/woman/older person, boy/girl/child, prince/princess/crown
  person, pregnant woman/man/person, woman/man dancing,
  Santa/Mrs Claus, veil/tuxedo). Blond/bearded person are not
  gender variants here — they differ by more than gender.
- **direction** — a facing-right segment (ZWJ + U+27A1, optional
  VS; seat 005's direction component) inserted or deleted.
- **vs** — one variation selector U+FE0E/U+FE0F inserted,
  deleted, or substituted. A VS inside an inserted
  gender/direction segment belongs to that segment.
- **zwj_part** — exactly one whole ZWJ component (part index
  ≥ 1: role, hair, second person, …) substituted, inserted, or
  deleted, all other parts identical. The component is one unit,
  so a role swap whose parts also differ in VS (U+2696 U+FE0F vs
  U+1F692) is one `zwj_part` difference; if the parts differ only
  by tone/gender/direction/VS, the finer type claims the edge.

A part-0 difference that is not tone/gender/VS is never an edge,
and two differences (tone+gender, tone+role, …) are never an
edge. Asserted consequences, proven by construction: every edge
lies inside one base129 class, and every non-`zwj_part` edge
lies inside one full153 class — components refine the 129
classes, and only role/component swaps cross full-equivalence
classes.

**Graph census printed before any candidate work:** edges total
and by type, nodes touched by type, degree min/max/mean and
distribution, isolated positions, component count / largest /
size distribution, triangles, edge arm placement (AA/BB/AB),
sel9 degrees and neighbours, edges within vs crossing full153
classes (crossing by type).

**Streams (draw order):**

- Degree: total degree and per-type degree (5), 256 bytes each,
  one byte per row (degree ≤ 255 asserted).
- Endpoints, edges sorted by (lo, hi) 1-based positions:
  `lo-1`, `hi-1`, interleaved lo/hi and hi/lo, `hi-lo`, type
  code 0..4, per-type interleaved lo/hi (empty types skipped and
  printed), plus adjacency in draw order — neighbour-1 flattened
  over rows 1..256 (neighbours ascending) and directed
  (row-1, neighbour-1) pairs flattened the same way. Position
  256 encodes as 255, never wrapping to 0.

**Windows + exact forms:** degree streams get every contiguous
32-byte window over full / arm-A / arm-B scopes; endpoint
streams get 32-byte windows at a pre-registered stride (smallest
power of two keeping total window starts ≤ 2500, last start
always included) so the mul count is bounded whatever the edge
count is. Exact forms per stream: whole stream (mod n),
first/last 32 bytes (tiled if shorter), sel9 byte picks
(s-byte values as indices modulo stream length, s order and
ascending; degree streams also pick the proven sel9 row
positions) tiled to 32 and exact 9 bytes, cyclic xor/add column
folds to 32 — all big- and little-endian. Reversed windows are
not generated (a reversed window BE is the forward window LE;
dedup would collapse them).

## Counts

Exact by construction; CI prints the rest (`edges=…`,
`total_unique=…`, `oracle_muls=…`, `k_matches=…`, `hits=…`):

| family | generated |
|---|---|
| degree windows | 6 streams × (225 + 97 + 97) starts × 2 endians = **5,028** |
| endpoint windows | endpoint starts × 2 endians, starts ≤ ~2,527 by the stride rule |
| exact forms | 16 per stream + 4 extra per degree stream (24); ≤ 19 streams ⇒ ≤ **328** |
| **total** | asserted **≤ 11,000** generated; unique ≤ generated; muls = unique |

Runtime is a few thousand Jacobian muls plus 32,640 pairwise
classifications — well inside the 45 s seat limit, stdlib only,
exit 0 on a clean negative. The edge count itself is deliberately
**not** asserted: it is the census result CI exists to print,
and any pre-registered number here would be invented.

How to read the census on green: a graph that is mostly isolated
nodes plus small tone/gender cliques says one-modifier adjacency
is sparse and the endpoint streams are thin (a negative then
refutes little beyond the exact forms); a large `zwj_part`
component says role-swap cliques dominate and degree mostly
measures role-family size; sel9 nodes with degree 0 or uniform
degree would be a (weak) structural fact about the checkpoint
rows either way. Isolated positions are the rows with no
one-modifier neighbour at all — the graph analogue of seat 018's
singletons, and worth comparing against them.

## Verdict

Pending CI. Established without execution: the edge definition
is total, symmetric and synthetic-tested by construction; the
containment asserts (all edges inside base129, non-`zwj_part`
inside full153) follow from the definition, so a CI failure
there indicts `classify()`, not the puzzle. Expected `hits=0`
by base rate; a negative closes degree/endpoint/adjacency
streams under this exact one-modifier definition, conditional
on the transcription — it does not close weighted graphs
(edge type as digit in other bases), graph traversals/walks
(seat 034 covered row walks, not graph walks), or a wider
modifier alphabet (hair as its own type, blond/bearded as
gender, facing-left).

## Next step

1. Coordinator: integrate, run CI, paste the census lines
   (`graph …`, `degree …`, `components=…`, `sel9_degrees=…`)
   and final counts here; report the CI verdict either way.
2. If hits=0 and the census is unremarkable, retire the
   equivalence-graph lane with the class-stream lanes
   (005/018/056/057) — equivalence will have been read as
   classes, sizes, representatives and pairwise graph.
3. If the census shows structure (a dominant component, sel9
   degree anomaly, isolated set matching a known special set),
   the follow-up is a graph-walk / spanning-tree stream seat,
   pre-registered from the printed census — not more windows
   over these streams.
4. If `HIT` prints: stop, do not print or commit the scalar;
   hand the family label to the coordinator for the `k`→`d`
   algebra (which still needs exact `z`).

## Traps avoided

- Keyword-kwarg trap (killed seats in Batches 04/06): grep over
  `run.py` and this file clean before delivery;
  no f-strings, no base64, no hashing of candidates.
- No unproven asserts: edge/component/degree counts are printed,
  never asserted; asserts cover only anchors, synthetic
  classification, partition/containment identities and
  generated-count formulas.
- Ambiguous segment alignment (repeated codepoints) tries every
  insertion position; finer type wins, so a gender/direction
  segment is never double-counted as VS + ZWJ-part.
- Position-256 byte wrap avoided by minus-1 endpoint encoding;
  degree fits a byte by the 255-neighbour bound, asserted.
- Empty per-type endpoint streams are skipped and printed, not
  tiled from nothing; the stride rule bounds muls even if
  `zwj_part` cliques make the edge count large.
- Hitting scalar never printed or written; `HIT` + family only.
