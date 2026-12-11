# Seat 002 — Emoji transcription: findings

## Hypothesis

The community transcription posted by SecretAdmirere (Bitcointalk topic
5584952, page 2, 2026-08-22) contains all 256 emojis with arm, glyph
identity and skin tone, in a form precise enough to ship as
machine-readable data for the other seats — provided it is labelled a
community claim, not ground truth about the image.

## Method

- Fetched https://bitcointalk.org/index.php?topic=5584952.20 with
  browser.open (page crawled 2026-12-11). The first post on page 2 is
  SecretAdmirere's transcription post. It contains 8 draw orders of the
  same 256 rows; this seat ships draw order **"1 - in-out A,B"**
  (position = draw_order = index 1..256, side alternating A/B).
- Cross-checked consistency by eye against order 2 ("in-out B,A", the
  same rows pair-swapped), order 3 ("arms in-out A then B") and the
  final reversed order in the same post: glyph, name and tone agree per
  draw_order in every row spot-checked. This was a spot check, not an
  exhaustive machine diff of all 8 orders.
- Also fetched https://puzzles.agntn.dev/collections/phy — it carries
  no transcription, only the hint record (author, 2026-08-22: "You got
  pretty close with 97% of the recoloring… a much easier and precise
  normalization than grayscale-to-tone exists"). That author reply was
  not in the fetched thread text; the quote is taken from HINTS.md /
  the agntn record and labelled a claim.
- `transcription.csv` columns: index, arm, glyph, codepoints_hex,
  name, skin_tone, confidence, notes. The **glyph column preserves
  SecretAdmirere's notation verbatim** (e.g. `u1F468_u2696.2`) so no
  information is lost or invented; `codepoints_hex` is this seat's
  reconstruction of the Unicode sequence:
  - tone digit `.1`–`.5` → U+1F3FB..U+1F3FF (light … dark);
    `.0` → default, no modifier (skin_tone=`default`);
    no digit → skin_tone=`none` (faces/objects, genie/zombie);
  - `.W` / `.M` → ZWJ U+2640 / U+2642 + U+FE0F;
  - `.u27A1` → ZWJ U+27A1 U+FE0F (facing right);
  - `_` → ZWJ joining a profession/hair component, tone modifier on
    the person component (e.g. man judge = 1F468 1F3FC 200D 2696 FE0F);
  - U+FE0F added where the standard RGI sequence carries it
    (2695/2696/2708 components, 26A0, 2639, 2764, 2620, 1F441,
    mending heart); flagged `fe0f-standard` in notes where standalone.
- `run.py` (CI only, stdlib, no network) loads the CSV, asserts row
  count / contiguous indices / arm counts / arm-index parity /
  tone-column-vs-codepoints agreement, and prints arm, confidence,
  skin-tone, codepoint-length and UTF-8 byte-length distributions,
  duplicate stats (glyph, codepoint sequence, name, first codepoint,
  tone/gender/direction-stripped normalized sequence) and the
  byte-encoding checks. It generates no key candidates: hits=0 by
  construction, attempts = 256 rows validated.

## Exact counts (hand-tallied from the fetched post; CI re-derives)

- Coverage: **256 / 256 rows extracted, 0 missing.** No row was
  invented; every glyph/name/tone below is as posted, except the two
  inferred names flagged medium (below).
- Arms: **A = 128, B = 128**, strictly alternating with index parity
  (odd = A, even = B) in draw order 1.
- Confidence (extraction/decoding confidence, **not** image truth):
  **high = 249, medium = 4, low = 3.**
  - high: source notation and name agree; standard RGI reconstruction.
  - medium: index 30 (`u26F9.1.W`) and 129 (`u1F3CB.0.M`) — source
    name field equals the notation, name inferred (woman bouncing
    ball: light; man lifting weights, default); index 196 ballet
    dancer (`u1F9D1_u1FA70.1`) and 232 distorted face (`u1FAEA`) —
    possible Emoji 17.0 sequences/codepoint, unverified against the
    Unicode 17 tables in this seat.
  - low: indices 9, 52, 244 — bunny-ears pairs
    (`u1F9D1.u1F430.2.L+u1F9D1.u1F430.5.R` etc.). Reconstructed as
    person/man/woman + tone + ZWJ U+1F430, the two halves ZWJ-joined;
    the true RGI form (if any) is unverified. Handshake at 235
    (`u1FAF1.4.L+u1FAF2.3.R` → 1FAF1 1F3FE 200D 1FAF2 1F3FD) is a
    standard sequence and stays high.
- Skin tone, per row (primary tone; pair rows counted once):
  default (.0) = 34, light = 40, medium-light = 39, medium = 23,
  medium-dark = 41, dark = 35, none = 44. Sum = 256.
  Counting both halves of the 4 pair rows (9, 52, 235, 244), tone
  tokens total 182: light 40, medium-light 39, medium 25,
  medium-dark 42, dark 36.
  - Observation: **medium is under-represented** (23 primary rows vs
    35–41 for every other tone state including default). Either the
    design is non-uniform, or medium is being misread as default /
    medium-light under grayscale. Flagged for the normalization seat;
    not resolved here.
- Duplicates (manual scan of all 256 glyph notations; `run.py` prints
  the authoritative groups in CI):
  - **Exact glyph duplicates: 0.** All 256 notations are distinct,
    and the reconstructed codepoint sequences are likewise distinct.
  - Same base, different tone/gender/facing: common. E.g. walking
    U+1F6B6 at indices 14, 31, 58, 131, 151, 246 (6 rows); gesturing
    NO U+1F645 at 3, 56, 192; swimming U+1F3CA at 117, 200, 205;
    genie U+1F9DE at 88, 101, 181. Stripping tone/gender/facing
    (run.py's normalized view) therefore collapses rows — the exact
    normalized-unique count is printed by CI, and it is < 256.

## Byte-encoding analysis

- By **index**: 256 rows trivially carry bytes 0–255 (index−1). This
  needs no property of the emojis at all.
- By **glyph identity**: possible in principle, since all 256 glyphs
  are unique — but the mapping glyph→byte would be arbitrary unless
  an ordering (codepoint sort, Unicode emoji order, arm-then-index…)
  is independently motivated. Uniqueness alone is weak evidence: a
  set sampled without replacement from a large emoji pool looks the
  same.
- By **normalized identity** (tone/gender/facing stripped, the
  "proof-of-equivalence" view): **not** possible — collisions exist
  (above), so a normalized glyph cannot uniquely encode a byte.
  Tone/gender/facing, or position, must carry the extra information.
- Arms split the set 128/128, so arm + 7 bits, or index within arm,
  are also candidate byte layouts. Nothing here selects among them.

## Source reliability

- The transcriber explicitly warns against trusting it: identifying
  all 256 was "extremely difficult" (Emoji 17.0 set), "dont trust any
  color, because its heavily obscured when you apply grayscale to
  them, Rec.709 or Rec.601", and readers should "take all of this as
  a false info and do your own analysis". Skin tones are therefore
  the least reliable field, exactly the field the author says
  matters.
- Author claim (2026-08-22, via HINTS.md/agntn): the recoloring was
  "97% close" and a precise normalization easier than
  grayscale-to-tone exists. If 97% is literal, ~8 of 256 rows have a
  wrong tone (or identity). Which rows is unknown.
- Internal consistency is good: 8 draw orders in one post agree on
  the row set (spot-checked), arms alternate cleanly, tone digits
  always match the tone words in the name field (run.py asserts the
  equivalent check against codepoints_hex).

## What could not be verified without image analysis

- Whether any glyph identity, arm assignment, spiral order/direction
  (in-out vs out-in), or skin tone actually matches `assets/puzzle.png`
  pixels. This seat did no image work.
- Whether `.0` rows are truly default-yellow in the original string,
  or a tone the transcriber could not determine.
- Whether the author's original emoji string contained U+FE0F where
  this seat added it, and the true sequences for indices 9, 52, 196,
  232, 244.
- Whether the centre coin is a 257th element (transcriber counts
  "256 emojis… 257 if we count the bitcoin logo") — the CSV ships
  the 256 only.

## Verdict

**Proven:** a complete 256-row community transcription exists and is
now shipped machine-readably (`transcription.csv`, 128 A / 128 B, 0
exact duplicates, confidence 249 high / 4 medium / 3 low as
extraction confidence).
**Open:** whether it is correct against the image — especially skin
tones (~97% recoloring claim), the medium-tone deficit, and the
3 low-confidence pair sequences. Treat every downstream result that
depends on exact tones as conditional on this claim.

## Next step

Batch 02 image-side extraction seat: independently re-derive the
transcription from `assets/puzzle.png` (locate the 256 spiral cells,
template-match against an Emoji 17.0 set, measure per-cell colour
before/after grayscale), diff against this CSV row by row, and
publish the disagreement list — that diff, plus the author's
"precise normalization" hint, is what can promote tones from claim
to fact. In parallel, verify indices 9/52/196/232/244 against the
Unicode 17 emoji-sequences data.
