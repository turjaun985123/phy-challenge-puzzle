# Seat 044 — Emoji metadata channels (Batch 05)

Status: **designed, CI-pending.** No local execution was performed
(CI-only law). Counts below are exact by construction and asserted
in `run.py`; verdicts become final only when CI prints them on the
integrating commit. A hit prints `HIT` plus a count only — never
the scalar, never a WIF.

## Hypothesis

Seat 040's Batch 05 ranking #4: an author generating the spiral
from an emoji table had each glyph's metadata in hand — Unicode
version introduced, CLDR group/order, general category, block,
name — and may have read the scalar `k` (or `d`) off one of those
channels instead of off codepoint bytes. This survives the dead
list because the dead channels are different data: codepoint
low-byte and RGI UTF-8/16/32 streams (013/017), equivalence
class-ids and tone/gender streams (005/018), and CSV name-length /
word-count windows alone (040). Metadata values per glyph were
never read as a stream by any seat.

## Table provenance and limits (read before trusting a negative)

| Channel source | Provenance | Limit |
|---|---|---|
| `category_id`, `combining`, `bidi_id`, `eaw_id`, `name_len_uni` | stdlib `unicodedata` on the base (first) codepoint; CI prints `unidata_version` | Exact for that UCD version. Codepoints newer than the CI Python's UCD report category `Cn` and raise on name lookup; those rows are counted (`cn_count`, `unknown_name`) and fall back to the CSV name for length. Suspect rows 196/232 (possible Emoji-17 codepoints) are the expected cases. |
| `block_id` | Embedded standard Unicode block boundaries for the 10 blocks present (General Punctuation … Symbols and Pictographs Extended-A) | Exact boundaries; unknown codepoints get sentinel 255 and are counted (`block_unknown`, expected 0), never dropped. |
| `version_era` | Embedded codepoint-range landmarks of Unicode releases, reconstructed from release history (e.g. skin-tone modifiers = 8.0, U+1F9D0–U+1F9E6 = 10, U+1F9E7–U+1F9FF = 11, U+1FAF7/8 = 15, U+1FAEA = 17 per the CSV note); era 0 = pre-6.0 legacy BMP, else major − 5 | **Proxy, not DerivedAge.txt** (stdlib does not carry it). Individual glyphs may be off by one or more versions, especially inside the broad 1F300–1F6FF default-6.0 and 1F900–1F9FF default-10 ranges. A negative kills this era stream, not an exact-Age stream. |
| `group_id`, `subgroup_id` | Keyword rules over the CSV name, groups in CLDR top-level order (Smileys & Emotion, People & Body, Component, Animals & Nature, Food & Drink, Travel & Places, Activities, Objects, Symbols, Flags); 27 subgroups | **Proxy, not emoji-test.txt** (stdlib does not carry it). Coarse: e.g. standing/kneeling land in person-sport, deaf/feeding-baby in person-activity, face subgroups are keyword-bucketed. Group census is printed by CI so misclassification mass is visible. |
| `cldr_rank` | Rank of the glyph within this 256-set sorted by (group, subgroup, base codepoint, index) — a permutation of 0..255 | **CLDR-order proxy only.** The true CLDR sequence interleaves glyphs not in this set and orders within subgroups by its own table, so true CLDR rank/order streams are *not* tested here and remain open if a coordinator supplies emoji-test.txt. |
| `name_len_csv`, `name_words`, `name_first_letter` | Seat 002 CSV name (community transcription, ~97% per author) | 040 already killed name-length/word-count windows alone; retained only in interleaved/sorted/sel9 combinations and beside the untested `name_len_uni` variant. First-letter is a hash-free encoding (a=0..z=25); no hashing anywhere (author: "no hashing"). |

Metadata is per base codepoint, except the per-codepoint family
(modifiers/ZWJ/gender signs included) and the CSV name channels
(full glyph name). All channels are single bytes, asserted 0..255.

## Method

13 channels (`version_era`, `block_id`, `category_id`, `combining`,
`bidi_id`, `eaw_id`, `group_id`, `subgroup_id`, `cldr_rank`,
`name_len_csv`, `name_len_uni`, `name_words`, `name_first_letter`)
over the seat 002 transcription (256 rows, arms 128/128 asserted;
sel9 low bytes asserted byte-equal to the proven H body, so the
transcription anchor is re-checked before any candidate runs).
Every unique candidate gets one `mul_jac`, checked as `k`
(`x(kG) mod n == r`, z-free) and as `d` (compressed point vs
target pubkey). Global dedup by scalar value.

| Family | Construction | Generated |
|---|---|---:|
| `meta_window` | 13 channels × every 32-byte window over full (225) + arm A (97) + arm B (97) | 5,447 |
| `meta_window_rev` | reversed full order, 3 key channels (`version_era`, `group_id`, `cldr_rank`) × 225 | 675 |
| `meta_interleaved` | metadata tuples per glyph, glyph-aligned windows, full order: 4 width-2 combos × 241 + 1 width-4 combo (`version_era, block_id, category_id, group_id`) × 249 | 1,213 |
| `meta_sorted_lowbyte` | metadata as permutation: sort glyphs by `version_era` / `group_id` / `name_len_csv`, read base low bytes, 3 × 225 windows | 675 |
| `meta_whole_fold` | per channel: whole-stream integer mod n + XOR fold to 32, over full/arm A/arm B: 13 × 6 | 78 |
| `meta_sel9` | sel9 exact forms tiled to 32, ascending + s-order: 13 channels × 2 + 5 combos × 2 | 36 |
| `meta_percp` | per-codepoint `version_era`/`block_id`/`category_id`: sel9 asc + s-order tiled, arm A first-32 + last-32: 3 × 4 | 12 |
| **Total** | asserted in code; unique ≤ generated, oracle muls = unique | **8,136** |

Controls asserted: header 39, s bytes odd/distinct, sel9 body ==
H, `mul_jac(1)` == generator, block/version/classifier synthetic
vectors (labelled synthetic), `cldr_rank` is a permutation of
0..255, every channel value in byte range. CI prints per-channel
distinct/min/max/census (census omitted when distinct > 40), the
`unidata_version`, and the unknown-name / Cn / block-unknown
counts, so the proxy tables' behaviour on the real transcription
is auditable from the log alone.

Expected: `hits=0`, exit 0, inside the 45 s seat budget
(≤8,136 Jacobian muls; seat 013 ran ~10.7k). Keyword-kwarg trap
grep over `run.py`: clean (checked before delivery; the trap
literals are deliberately not reproduced in this file). No
f-strings, no base64 in `run.py`.

## Verdict

Pending CI. A negative closes, conditional on the transcription:
metadata byte streams/windows (full/arm/reversed), interleaved
metadata tuples, metadata-sorted low-byte order, whole/fold forms,
sel9 metadata exact forms, and per-codepoint metadata — for the
exact stdlib channels (category/combining/bidi/east-asian-width/
unicodedata name length/block) unconditionally on table choice,
and for version/CLDR only as the documented proxies above.

## Next step

1. Coordinator: run CI; paste `anchor_ok`, channel censuses and
   family counts here. If `cn_count`/`unknown_name` exceed the
   two suspect rows, the CI Python's UCD is older than expected —
   note it before reading the category/name channels as exact.
2. If negative and metadata still looks live, the honest upgrade
   is data, not more windows: supply DerivedAge.txt +
   emoji-test.txt as repo data and re-run with exact Age and exact
   CLDR order/group. Until then, exact-version and exact-CLDR
   channels must be reported as **untested**, not dead.
3. Do not re-run name-length/word-count windows alone (040) or
   class-id streams (018) under a metadata label.
