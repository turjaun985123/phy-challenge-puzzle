# Seat 147 — Equivalence normalization ground-truth certificate (Batch 15)

Status: **designed, CI-pending.** No local execution was performed
(CI-only law; write + grep + parse only). Counts below are exact by
construction; census values not labelled proven, the branch taken
for the new form, and the unique count become final only when CI
prints them on the integrating commit. A hit prints `HIT` + family
+ role only — never the scalar, never a WIF.

Labels: **[PROVEN]** CI-checked in this repo or arithmetic ·
**[CLAIM]** author/community statement · **[INFERENCE]** follows
from labelled premises.

## Mission and verdict shape

Seat 140 ranked this seat seventh in Batch 15: pin the normalization
relation from the transcription data, certify which dead families
are normalization-sensitive, and state the revival condition if seat
142 (independent transcription, second renderer stack) produces
diffs. Q8 — the author's precise normalization **[CLAIM: "a much
easier and precise normalization than grayscale-to-tone exists"]** —
is unanswered. This seat does not guess Q8. It pins what every
candidate normalization does to every diff kind 142 could produce,
so a 142 diff revives exactly the families whose input it changes
and nothing else. One genuinely untested normalization form was
found and gets bounded candidate checks (below); everything else
here is certificate, `generated=0` outside that form.

## The normalization relation, pinned

Data: `experiments/002-emoji-transcription/transcription.csv`
(256 rows, arms 128/128 alternating, sel9/H anchor re-asserted).
`run.py` recomputes the class census for seat 005's 14
normalizations plus the new form, asserting only proven counts:

| Normalization | Distinct classes | Status |
|---|---:|---|
| raw | 256 | **[PROVEN]** zero exact duplicates (ANALYSIS.md) |
| strip_tone | 256 | **[PROVEN]** tone-stripped still all distinct |
| full_equivalence | 153 | **[PROVEN]** seats 005/018/053/056 |
| base_only | 141 | **[PROVEN]** seats 005/018/056 (task record) |
| base_gender_neutral | 129 | **[PROVEN]** seats 005/018/053/056 |
| strip_vs, strip_tone_vs, zwj_first, zwj_first_strip_tone_vs, zwj_components_sorted, gender_neutral, hair_strip, full_first_component, role_only, tone_vs_gender (new) | CI prints | printed, **not asserted** — no prior proven value is claimed here |

Definitions are seat 005's verbatim (tone U+1F3FB–U+1F3FF, VS
U+FE0E/U+FE0F, gender signs U+2640/U+2642 with preceding ZWJ plus
the 005 person map, hair U+1F9B0–U+1F9B3, direction U+27A1, each
segment stripped with its preceding ZWJ; ZWJ role structure
otherwise kept in `full_equivalence`).

Refinement lattice, asserted in CI where it holds by construction
(composition of strip functions / projection) and verified on the
data: raw refines strip_tone refines strip_tone_vs refines
tone_vs_gender (new) refines full_equivalence (153) refines
base_gender_neutral (129); base_only (141) refines
base_gender_neutral; strip_tone refines base_only; gender_neutral
refines full_equivalence; full_equivalence refines
full_first_component. Incomparability witnesses (full vs base_only,
new form vs base_only, new form vs gender_neutral) are printed, not
asserted. Consequence **[INFERENCE, arithmetic]**: the new form's
distinct count lies between 153 and the strip_tone_vs count; 129 =
128+1 stays coincidence (seat 018: pair deficit 176, 89 singletons,
one 66-member class **[PROVEN, ANALYSIS.md]**), and no normalization
in the lattice lands on a clean power of two at a proven count —
the census itself is not the precise normalization, which is why
the kernel matrix, not the census, is this seat's deliverable.

## Kernel matrix: what each 142 diff kind cannot change

Synthetic row pairs differing by exactly one diff kind, asserted in
CI against the exact invariance set. A diff in a normalization's
kernel leaves its key sequence byte-identical, hence every
partition-derived stream (class id, size, occurrence, novelty,
representative position, recurrence gap, cross-arm offset) under
that normalization is byte-identical — rerunning it regenerates the
dead candidate set exactly.

| Diff kind (142 could produce) | Invariant under | Changes |
|---|---|---|
| Tone substitution / insertion (default↔toned) | strip_tone, strip_tone_vs, tone_vs_gender, full, base_only, base_gender | raw |
| FE0F drop/add | strip_tone_vs, tone_vs_gender, full, base_only, base_gender | raw, strip_tone |
| Gender-sign swap (♂↔♀ segment) | tone_vs_gender, full, base_only, base_gender | raw, strip_tone, strip_tone_vs |
| Person-base swap (man↔woman) | tone_vs_gender, full, base_gender | raw, strip_tone, strip_tone_vs, base_only |
| Hair-segment drop/add | full, base_only, base_gender | raw, strip_tone, strip_tone_vs, **tone_vs_gender** |
| Direction-segment drop/add | full, base_only, base_gender | raw, strip_tone, strip_tone_vs, **tone_vs_gender** |
| Role-segment change (ZWJ tail identity) | base_only, base_gender | every sequence normalization |
| Pair-tail truncation (rows 9/52/244 shape) | base_only, base_gender | every sequence normalization |
| Base-identity change | — | every normalization |

Two rows deserve emphasis. Hair/direction diffs are the **only**
modifier diffs that separate the new form from full equivalence —
that is exactly the untested seam. And pair-tail truncation, the
known non-RGI suspect shape (seats 061/073/114/123/134), is
invisible to both base normalizations but changes every sequence
normalization, so it can revive sequence-key families and can never
revive base-key families.

## Sensitivity certificate: dead family × sensitive? × revival if 142 diffs

Encoded as a 19-row registry in `run.py`, printed in CI, with
ANALYSIS.md closure needles grep-asserted. "Sensitive" means a 142
diff of that kind can change the family's input stream; revival
always means a **bounded novelty rerun** (candidates not in the
baseline dead set, seat 123 precedent), never a whole-family re-grid.

| Family (seats) | Sensitive to | Invariant under | Revival condition if 142 diffs |
|---|---|---|---|
| Class-id streams, 14 norms (005) | Any diff changing that norm's key sequence | Kernel diffs of that norm | Key sequence changes under that norm |
| cid/size/occ, full153 + base129 (018, 056) | Role/base-identity/pair-tail (full); base/person (base) | Tone/FE0F/gender/hair/direction (full); all non-base diffs (base) | Partition change under full or base_gender; else streams identical |
| Tone-rank streams (018) | Tone diffs **even when partition invariant** | FE0F/role/base diffs keeping tones+classes | Any tone diff in a multi-member class; tone-rank streams only |
| Canonical/repair rerun (035) | Diffs outside its 22-variant neighbourhood | Diffs inside the neighbourhood (already rerun) | 142 diff kind/row no 035 variant covers |
| Arm-pair relation bits (043) | Diffs flipping a pair relation bit | Diffs preserving every pair relation | Relation bit flips; changed channels only |
| Novelty bitstreams (053) | Partition change at any of 6 levels | Kernel diffs of each level | First/last-occurrence pattern change |
| Representative-position streams (057) | Partition change moving first/last occurrence | Kernel diffs of full/base | Representative position change |
| Equivalence-graph edges (068) | **Every** modifier diff (edge = modifier difference) | Base-identity diffs creating/destroying no edge | Edge created/destroyed; changed-edge streams only |
| Modifier-position/component (076) | Syntax diffs (tone/VS/gender/direction position, segments) | Base-identity swap with identical syntax | Syntax-changing diff only |
| Unicode normalization forms (087) | Introduction of a decomposable codepoint | All tone/FE0F/gender/role diffs (changed_rows=0 **[PROVEN]**) | 142 row with NFC/NFD/NFKC/NFKD change; census first |
| Representative-glyph streams (096) | Representative member's glyph, incl. tone/FE0F | Non-representative kernel diffs | Diff on a representative row, or partition change |
| Recurrence-gap streams (110) | Partition change under its keys | Kernel diffs of its keys | Gap sequence change |
| Cross-arm offset, tone/gender keys (120) | Key change under tone-stripped/gender-neutral keys | Tone diffs (tone key); gender diffs (gender key) | Nearest-equivalent offset change |
| Cross-arm class-key, full/base (126) | Partition change under full153/base129 | Kernel diffs of full/base | Offset stream change; gated as in 126 |
| Raw low-byte / RGI / sel9 / arm assemblies (013, 017, 021–023, 026) | Any codepoint diff inside the read set; a sel9 diff breaks the H body | Diffs outside read windows; name-only diffs | New diff in read set (123/134 covered known diffs); H verdict first if sel9 |
| Tone/gender digit streams (005, 018, 029) | Tone/gender diffs | Base/role/FE0F diffs keeping tone/gender | Tone or gender digit change |
| Name/CLDR/Age streams (044, 055, 061, 075, 095, 118) | Base/role identity; pair truncation (rank/status) | Tone/FE0F diffs | Identity diff changing the channel |
| Geometry/grey/coin gated channels (016, 063, 078, 083, 085, 098, 117, 129, 136, 139) | Nothing in the transcription | **All** transcription/normalization diffs | **No revival via 142**; new named signal or author input only |
| z/meta/H algebra (116, 121, 122, 124, 130, 140) | Nothing in the transcription | **All** transcription/normalization diffs | **No revival via 142**; a sel9 diff reopens the H anchor only |

Revival rules, pre-registered for seat 142's diff report:

- **R1 (kernel rule).** If every 142 diff lies in a family's kernel
  (table above), its candidate set is byte-identical to the dead
  set. Rerunning is a re-grid and is forbidden; the family stays
  dead without a seat.
- **R2 (read-set rule).** A diff outside a family's read set
  (windows, sel9, representative rows, pair relations) revives
  nothing, even if the stream changes elsewhere.
- **R3 (novelty rule).** A genuinely changed stream revives only a
  bounded novelty rerun: candidates generated from the changed
  stream minus the baseline dead set, counted in advance, k/d/c
  oracle. Seat 123's single-diff/combined structure is the template;
  seat 134's whole-table rerun is the ceiling, not the default.
- **R4 (sel9 rule).** Any codepoint diff on a sel9 row changes that
  row's low-byte contribution and breaks the H body unless the
  replacement codepoint shares the low byte. H-anchor verdict comes
  before any family revival; a tone/FE0F/gender diff on sel9 is
  **not** harmless just because it is in full equivalence's kernel
  (seat 114 row 171 is the standing example).

Worked consequences **[INFERENCE from the matrix]**: a 142 report of
tone-only diffs revives only tone-rank (018), tone digit streams,
graph edges (068), representative glyph if a representative row is
hit (096), modifier position (076), and raw windows covering the
rows — every partition family stays dead by R1. FE0F-only diffs
revive strictly less (no tone-rank, no tone digits). A single
base-identity diff revives the widest set and is the only diff kind
that can revive base129 families. No 142 outcome revives the last
two registry rows.

## The one genuinely untested form, and its bounded checks

**`tone_vs_gender`**: strip skin tones, variation selectors, gender
signs (with preceding ZWJ) and person-map gendered bases; **keep
hair components and the facing-right component**. Why it is
genuinely untested, not a re-grid: seat 005's grid contains
gender_neutral (tone kept), strip_tone_vs (gender kept) and
full_equivalence (hair+direction also stripped) — never
tone+VS+gender/person with hair/direction kept; seat 035's
canon_tone_kept keeps tone; seat 053's neutral level strips the
gender sign without the person map and read novelty bits only, not
class-id/size/occurrence streams. Why it is motivated, not an
arbitrary ablation: it is the form closest to the author's stated
claims — tone and gender are the named dimensions ("grayscale-to-
tone", skin tones needed to reconstruct, equivalence under
normalization **[CLAIM]**); hair and facing direction are identity
features no author statement asks to strip. The remaining ablation
lattice (other strip combinations) has no such named motivation and
is **not** opened by this seat; naming it here is the certificate
that it stays closed without author input (Q8).

Bounded checks, gated on the partition actually differing from
full-153 (printed in CI, with partition equality against every other
normalization also printed):

| Family | Construction | Generated |
|---|---|---:|
| `window:{cid_first,cid_sorted,size,occ}:{full,armA,armB,rev}` | 4 streams × 644 windows × BE/LE | 5,152 |
| `sel9:{stream}:{asc,sorder,asc_rev,sorder_rev}` | 4 × 4 selections × BE/LE, 9 bytes tiled to 32 | 32 |
| `fold:{stream}:{full,armA,armB}:{xor,sum}` | 4 × 3 × 2 modes × BE/LE | 48 |
| **Total (partition-differs branch)** | asserted in code | **5,232** |

If the partition coincides with full-153, generated = **0** by
certificate: cid/size/occ streams would be byte-identical to dead
018/056 streams. Either branch is a result — coincidence proves
hair/direction never solely distinguish two rows under
tone+VS+gender/person, i.e. full equivalence's extra stripping is
partition-inert on this transcription; difference closes the last
author-motivated normalization seam at stream level. Every unique
scalar is checked as k (x(kG) mod n == r), d (compressed kG ==
target) and c (c·R == Q), 2 oracle multiplications per unique,
asserted. Expected: `hits=0`, exit 0, well under 60 s.

## Traps and honest limits

- **Transcription conditional.** Every count and the kernel
  certificate's application to real rows rest on the seat-002
  community transcription. The kernel matrix itself is
  transcription-free (synthetic pairs, true by construction); which
  rows a 142 diff touches is what 142 decides. This seat asserts no
  glyph identity.
- **Person map is seat 005's, ad hoc.** It maps 17 gendered/aged
  bases and no others (baby, deaf person, etc. are unmapped). A
  completed person neutralization is a different relation; it has
  no author motivation beyond 005's invention and is not opened
  here — Q8 or nothing.
- **Partition equality is not stream equality for every family.**
  The coincident-branch certificate covers cid/size/occ (this seat's
  streams). Representative-glyph (096) and graph-edge (068) streams
  can differ under equal partitions, as the registry states; this
  seat does not claim them for the new form.
- **Sensitivity is possibility, not likelihood.** "Sensitive" means
  the input can change, not that a changed input contains k. R3's
  novelty bound is what keeps a sensitive family from becoming an
  unbounded re-grid after 142.
- **No clean census.** Nothing here resurrects 129 = 128+1 or any
  power-of-two reading; seat 018's forensics stand.

Keyword-kwarg trap grep over `run.py`: clean (verified by grep
before delivery; parse-checked only, no local execution). No
f-strings in `run.py`.
