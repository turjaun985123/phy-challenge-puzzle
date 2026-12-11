# Seat 075 — Exact CLDR keyword/annotation streams (Batch 08)

Status: **designed, CI-pending.** No local execution of `run.py` was
performed (CI-only law); `data.tsv` was derived by parsing the
official CLDR files named below. Counts are exact by construction
and asserted in `run.py`; verdicts become final only when CI prints
them on the integrating commit. A hit prints `HIT` plus family only
— never the scalar, never a WIF. Puzzle state entering this seat:
unsolved, hits 0 across all prior seats.

## Hypothesis

Seat 055 tested corpus-internal dictionary ids of emoji-*name*
tokens and named the global CLDR dictionary as its structural gap;
seat 061 tested exact CLDR group/subgroup/rank. Neither touched the
CLDR annotation text itself — each emoji's English keyword list
(the `default` annotation) and short name (the `tts` annotation).
An author generating the spiral from an emoji table with CLDR
annotations in hand may have read `k` (or `d`) off a per-row
reduction of that text: how many keywords, how long the first/last
keyword is, what letter it starts with, how long the annotation is
in total. Those reductions are untested; name initials (009),
name-token ids (055) and CLDR rank/group (061) are different data.

One honest overlap: `tts_len` equals the transcription name length
(tts *is* the name, see validation below), so that single channel
partly re-treads seat 040's name-length windows — this seat adds
reversed order, little-endian, fold, sorted and sel9 forms for it,
and the other seven channels are new.

## Table provenance and coverage (read before trusting a negative)

| Item | Fact |
|---|---|
| Source | `unicode-org/cldr-json`, **CLDR 49.0.0** (main commit `7d2b9cb11cec08f4d333ad73209deb3df0711c3b`, "49.0.0 release"): `cldr-annotations-full/annotations/en/annotations.json` (sha256 `6b6b6e0e…d360`) + `cldr-annotations-derived-full/annotationsDerived/en/annotations.json` (sha256 `7aad034f…dea3`); full hashes in `data.tsv` header |
| Version stability | Tags **48.0.0 and 47.0.0 give identical tts+keyword entries for every matched row** (checked 2026-12-12), so the table is exact for any author table in CLDR 47–49. CLDR 46 differs on 14 matched rows, CLDR 45 on most — a pre-47 table is **not** covered |
| Coverage | **253/256 known**: 77 from `annotations`, 176 from `annotationsDerived` (constructed skin-tone/gender entries, which carry full keyword lists) |
| Match rule | Exact codepoint sequence as CLDR key (166 rows), else sequence with U+FE0F stripped (87 rows; CLDR keys omit FE0F there, and no row has both forms) |
| Validation | `tts` equals the seat-002 transcription name (case-insensitive) for **253/253** matched rows. `run.py` re-derives every numeric channel from the embedded tts/keyword strings and asserts equality in CI, so a derivation typo turns CI red instead of silently weakening the negative |
| Unknown rows | **9, 52, 244** as transcribed (trailing `200D 1F430`) have no CLDR entry in 47/48/49 — the same three non-RGI rows seat 061 found. `known=0`, all primary channels **0, never faked** |
| Repair variant | `alt_*` columns hold the nearest-RGI entry for those three rows (trailing `200D 1F430` dropped; it exists in `annotationsDerived` and its tts equals the transcription name; kw_count 17/18/18). Tested as a separate family over only the windows covering those rows. It is a repair hypothesis, not exact data |
| Lengths | Character (codepoint) counts, not UTF-8 bytes. Only rows 81 and 121 contain a non-ASCII keyword character (curly apostrophe), so a byte-length table would differ on at most those two rows — stated residual |

Keyword-count range over known rows is 2–17; `total_kw_chars`
11–111; `joined_kw_len` 14–122; `tts_len` 3–66. All channel values
fit one byte. CI prints per-channel distinct/min/max over known
rows, so table behaviour is auditable from the log alone.

## Method

8 one-byte-per-row channels (`kw_count`, `first_kw_len`,
`first_kw_initial`, `last_kw_len`, `last_kw_initial`, `tts_len`,
`total_kw_chars`, `joined_kw_len`; keyword order is CLDR published
order, not re-sorted) over the seat-002 transcription. Every
unique candidate gets one `mul_jac`, checked as `k`
(`x(kG) mod n == r`, z-free) and as `d` (compressed point vs target
pubkey). Global dedup by scalar value; zero values skipped.

| Family | Construction | Generated |
|---|---|---:|
| `chan_window` | 8 channels × every 32-byte window over full (225) + arm A (97) + arm B (97) + reversed full (225), BE+LE | 10,304 |
| `interleaved` | glyph-aligned pairs (`kw_count,total_kw_chars`), (`first_kw_len,first_kw_initial`), (`tts_len,total_kw_chars`), (`kw_count,tts_len`) stride 2 (241 each) + quad (`kw_count,first_kw_len,tts_len,total_kw_chars`) stride 4 (121), BE+LE | 2,170 |
| `sel9` | sel9 channel bytes tiled / pad-right / pad-left, s-order + ascending + reversed s-order (3×8×3×2), plus pair/quad tiles in s/ascending order (2×5×2) | 164 |
| `sorted_lowbyte` | sort rows by `kw_count` / `total_kw_chars` / `tts_len` / `first_kw_initial` (ties by index), read base-codepoint low bytes, 4 × 225 × BE+LE | 1,800 |
| `whole_fold` | per channel over full/arm A/arm B: whole-stream integer BE+LE + XOR fold to 32 BE+LE (8×3×4) | 96 |
| `alt_window` | repair-table windows covering an unknown row only (146 starts per channel: full 54 + arm A 5 + arm B 33 + reversed 54), 8 × 146 × BE+LE | 2,336 |
| `alt_whole_fold` | `whole_fold` on the repair table | 96 |
| **Total** | asserted in code; unique ≤ generated, oracle muls = unique, well under the 25k cap | **16,966** |

Controls asserted only on proven invariants plus table integrity:
header 39, sel9 = [11, 41, 43, 91, 137, 161, 171, 177, 217], sel9
low bytes == H body, sel9 rows all known, arms 128/128,
`mul_jac(1) == G`, coverage 253/256 with unknown exactly
[9, 52, 244], and numeric channels re-derived from the embedded
strings. CI prints coverage, census by source×match, channel
stats, and generated/unique/hits per family and in total.
Expected: `hits=0`, exit 0. Keyword-kwarg trap grep over `run.py`
and this file: clean (trap literals deliberately not reproduced).

## Verdict

CI-pending. If CI prints `hits=0`, the exact CLDR 47–49 English
annotation reductions above — keyword count, first/last keyword
length and initial, annotation length, total and joined keyword
chars, over full/arm/reversed windows BE+LE, interleaved, sel9,
channel-sorted, whole/fold, with rows 9/52/244 zeroed and also
under the nearest-RGI repair — are dead as both `k` and `d`,
conditional on the transcription. That bound is the claim; it does
not extend to pre-47 CLDR tables, to other values for the three
unknown rows, or to the keyword-identity channels below.

## Next

- **Keyword identity, global dictionary**: ids of the CLDR keywords
  themselves (alphabetical or frequency over the full CLDR keyword
  vocabulary, first-keyword and keyword-sequence streams) — seat
  055's named gap, now with the exact table in `data.tsv` to build
  from. This seat deliberately tested reductions, not identity.
- **Full keyword ASCII stream**: the joined keyword text per row
  concatenated (with/without separators), windows BE+LE — the
  annotation analogue of seat 009's full-name ASCII.
- **Other reductions**: min/max/mean keyword length, vowel or
  letter-class counts over the keyword list, UTF-8 byte lengths
  (differs only at rows 81/121).
- **Pre-47 table**: re-derive `data.tsv` from CLDR 46 (14 rows
  differ) or 45 and re-run unchanged if an older author table is
  ever motivated.
- **Alt interleaved/sorted**: repair-table forms beyond windows and
  whole/fold, if rows 9/52/244 are ever adjudicated to the
  tail-dropped sequences.

Fix round (CI 48845989841 red): interleaved generated is 2,426
(not 2,170 as first asserted); total generated 17,222.
