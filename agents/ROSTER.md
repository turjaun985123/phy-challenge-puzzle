# Agent roster — Batch 01 (10 seats)

One coordinator, ten seats, exclusive file ownership: seat N writes only
under `experiments/NNN-*/` (`run.py` + `FINDINGS.md`). Coordinator integrates,
pushes once, watches CI, one consolidated fix round if red.

Laws for every seat: CI-only verification (no local builds/tests), never
print/commit a hitting key (print `HIT` + count only), record attempt counts,
label community claims as claims, grep scripts for keyword-kwarg traps
(`pass=` etc.) before push.

| Seat | Directory | Mission |
|---|---|---|
| 001 | `experiments/001-signature-algebra/` | Backward-construction algebra: which of k/d/z was solved for; candidate k/d formulas from published constants (φ, dates, s, r); nonce-recovery equations ready for any k candidate |
| 002 | `experiments/002-emoji-transcription/` | Validate/re-derive the 256-emoji transcription (arms A/B, order, skin tones, duplicates); ship machine-readable CSV with confidence flags |
| 003 | `experiments/003-s-index-selection/` | 9 s-bytes as indices (0/1-based, arm/order variants); reproduce or refute the claimed inside-out point byte-for-byte |
| 004 | `experiments/004-phyllotaxis-geometry/` | Spiral geometry: golden angle, fractional parts of n·φ, measuring positions, 🔀🔄 shuffle/rotate permutations |
| 005 | `experiments/005-equivalence-normalization/` | Skin-tone/gender/modifier stripping as proof-of-equivalence; equivalence-class counts → byte streams; the "precise normalization" |
| 006 | `experiments/006-text-parody-diff/` | Word-by-word diff vs whitepaper abstract; swapped phrases as instructions/numbers; extra LF; `=================`; headline |
| 007 | `experiments/007-pgp-hint/` | PGP symmetric decryption: password candidates already mentioned; verify `.\n`; what period+LF instructs; ASCII 8 / J incident |
| 008 | `experiments/008-meta-clues/` | `gvonys fhelucrM kbZ`, "This is a hint.", cracking-face emoji, 🤔📦, deleted 🔀🔄 post |
| 009 | `experiments/009-candidate-grind/` | Structured candidate generation (emoji bytes/codepoints/positions → k or d), bounded, counted, oracle-checked in CI |
| 010 | `experiments/010-adversarial-synthesis/` | Audit dead ends (Kangaroo), 4 ms constraint, author's plausible 3-day construction, rank Batch 02 |

## Batch 02 (seats 011–020, ordered 2026-12-11)

| Seat | Directory | Mission |
|---|---|---|
| 011 | `experiments/011-signed-bytes-source/` | Source-faithful signed-text variants (HTML/BBCode/archives/markup) |
| 012 | `experiments/012-signed-bytes-digest/` | Digest constructions × layouts; PGP `.\n` LF semantics |
| 013 | `experiments/013-k-from-image-streams/` | Full/arm low-byte streams, windows/rotations as k/d |
| 014 | `experiments/014-k-complementary-247/` | Complementary 247 stream, shuffle/rotate permutations |
| 015 | `experiments/015-inside-out-point-role/` | H point arithmetic relations, perturbation sensitivity |
| 016 | `experiments/016-image-reextraction/` | Stdlib PNG decode, spiral geometry fit, tone diff vs CSV |
| 017 | `experiments/017-canonical-rgi-grind/` | True RGI sequences, UTF-8/16/32 streams as k/d |
| 018 | `experiments/018-equivalence-streams/` | 129-class structure, tone-as-index streams |
| 019 | `experiments/019-meta-clue-closure/` | Meta-clue closure: bait or decoding, with evidence |
| 020 | `experiments/020-construction-simulation/` | Simulate author's construction; rank Batch 03 |

## Batch 03 (seats 021–030, standing order "dont stop until its solved", 2026-12-11)

| Seat | Directory | Mission |
|---|---|---|
| 021 | `experiments/021-sel9-transform/` | Complete sel9 transform family -> k/d |
| 022 | `experiments/022-sel9-error-neighbourhood/` | 1-glyph/1-tone perturbations of sel9 rows |
| 023 | `experiments/023-arm-a-assemblies/` | Arm-A streams/strides/folds as k/d |
| 024 | `experiments/024-glyph-reidentification/` | Per-cell glyph re-ID vs transcription CSV |
| 025 | `experiments/025-word-level-z/` | Word substitutions for signed-text recovery |
| 026 | `experiments/026-strided-reads/` | Strided/diagonal/bit-plane reads as k/d |
| 027 | `experiments/027-s-permutation/` | s order as data (Lehmer/rank/inversions) |
| 028 | `experiments/028-filler-checksum/` | 247 complement as checksum over payloads |
| 029 | `experiments/029-tone-histograms/` | Tone from grey histogram shape |
| 030 | `experiments/030-synthesis/` | Construction audit, rank Batch 04 |

## Batch 04 (seats 031–040, standing order "dont stop until its solved", 2026-12-11)

| Seat | Directory | Mission |
|---|---|---|
| 031 | `experiments/031-png-residual-channel/` | 16 unmatched cells, grey-rank/LSB scalars as k/d |
| 032 | `experiments/032-mirror-point-algebra/` | Arm-B mirror point vs H bounded relations |
| 033 | `experiments/033-second-channel-dz/` | Image encodes d or z directly (P6) |
| 034 | `experiments/034-walk-extraction/` | Variable-step walks, all 256 starts |
| 035 | `experiments/035-error-robust-canonicalization/` | Dead families on repaired transcription variants |
| 036 | `experiments/036-toolchain-font-fingerprint/` | Per-glyph grey lookup, font rendering models |
| 037 | `experiments/037-length-gap-channel/` | Mixed-radix cp-length + sel9-gap assemblies |
| 038 | `experiments/038-permutation-rank/` | Lehmer windows, class/grey order ranks |
| 039 | `experiments/039-sorted-set-gaps/` | Distinct base codepoints, presence bitsets |
| 040 | `experiments/040-adversarial-synthesis/` | Role-assignment audit, rank Batch 05 |

## Batch 05 (seats 041–050, standing order "dont stop until its solved", 2026-12-11)

| Seat | Directory | Mission |
|---|---|---|
| 041 | `experiments/041-smf-forum-z/` | SMF/forum byte reconstruction for z |
| 042 | `experiments/042-sel9-arm-a-ground-truth/` | Sel9+arm-A transcription ground truth |
| 043 | `experiments/043-arm-pair-bitstream/` | Arm-pair relation bitstream as k/d |
| 044 | `experiments/044-emoji-metadata/` | Emoji metadata channels as k/d |
| 045 | `experiments/045-point-algebra-k/` | Point-algebra k derivation |
| 046 | `experiments/046-modal-centre-grey/` | Modal/centre grey stream as k/d |
| 047 | `experiments/047-error-tolerant-assembly/` | MITM error-tolerant assembly search |
| 048 | `experiments/048-swapped-phrase-spec/` | Swapped phrases as literal algorithm spec |
| 049 | `experiments/049-author-corpus-style/` | kTimesG prior-challenge construction priors |
| 050 | `experiments/050-synthesis-author-pack/` | Synthesis, author-question/park pack, rank Batch 06 |

## Batch 06 (seats 051–060, standing order "dont stop until its solved", 2026-12-11)

| Seat | Directory | Mission |
|---|---|---|
| 051 | `experiments/051-h-y-coordinate/` | H y-coordinate scalars as k/d |
| 052 | `experiments/052-structural-bitmask/` | Structural bitmask byte stream as k/d |
| 053 | `experiments/053-novelty-bitstreams/` | Novelty/first-occurrence bitstreams as k/d |
| 054 | `experiments/054-r-hash160-selectors/` | r/hash160 bytes as position selectors/pads |
| 055 | `experiments/055-name-token-stream/` | Name-token dictionary-id stream as k/d |
| 056 | `experiments/056-class-size-stream/` | Equivalence class-size stream as k/d |
| 057 | `experiments/057-class-representative-stream/` | Class representative position stream as k/d |
| 058 | `experiments/058-pgp-packet-selectors/` | PGP packet bytes as selectors/pads |
| 059 | `experiments/059-transcription-adjudication/` | Full-256 transcription adjudication census |
| 060 | `experiments/060-synthesis-batch07/` | Synthesis, park evaluation, rank Batch 07 |

## Batch 07 (seats 061–070, standing order "dont stop until its solved", 2026-12-11)

| Seat | Directory | Mission |
|---|---|---|
| 061 | `experiments/061-exact-age-cldr/` | Exact Age/CLDR data streams as k/d |
| 062 | `experiments/062-second-transcription/` | Second transcription source cross-check |
| 063 | `experiments/063-centroid-residuals/` | Measured centroid residual coordinate quantization |
| 064 | `experiments/064-coin-interior/` | Coin-interior pixel channel |
| 065 | `experiments/065-headline-date-params/` | Headline/date as extraction parameters, pre-registered grid |
| 066 | `experiments/066-generation-script/` | Author generation-script reconstruction |
| 067 | `experiments/067-z-raw-views/` | z via raw SMF views/archive captures |
| 068 | `experiments/068-equivalence-graph/` | Equivalence-graph edge/degree streams |
| 069 | `experiments/069-png-filter-idat/` | PNG scanline-filter/IDAT byte streams |
| 070 | `experiments/070-synthesis-batch08/` | Synthesis, P5/P6 re-rank, rank Batch 08 |

## Batch 08 (seats 071–080, standing order "dont stop until its solved", 2026-12-11)

| Seat | Directory | Mission |
|---|---|---|
| 071 | `experiments/071-codepoint-deltas/` | Consecutive codepoint delta streams as k/d |
| 072 | `experiments/072-z-bip322/` | z via BIP322/signing-standard variants |
| 073 | `experiments/073-nonrgi-repair/` | Rows 9/52/244 non-RGI repair assemblies (rescoped; no ancillary PNG chunks) |
| 074 | `experiments/074-coord-16bit/` | 16-bit formula coordinate quantization streams |
| 075 | `experiments/075-cldr-keywords/` | Exact CLDR keyword/annotation streams |
| 076 | `experiments/076-modifier-position/` | Modifier position/component streams |
| 077 | `experiments/077-author-post-census/` | Complete author-post census, missed-clue audit |
| 078 | `experiments/078-mean-grey-stream/` | Per-cell mean-grey byte stream |
| 079 | `experiments/079-h-selector-depth3/` | H-selector depth 3 and arm-restricted forms |
| 080 | `experiments/080-synthesis-batch09/` | Synthesis, prefix-integral family, rank Batch 09 |

## Batch 09 (seats 081–090, standing order "dont stop until its solved", 2026-12-11)

| Seat | Directory | Mission |
|---|---|---|
| 081 | `experiments/081-rendered-template-ground-truth/` | Rendered-template transcription ground truth, gated |
| 082 | `experiments/082-seeded-rng-generation/` | Seeded RNG generation-script reconstruction |
| 083 | `experiments/083-bbox-streams/` | Bbox corner/dimension quantized streams |
| 084 | `experiments/084-h-bitmask-selection/` | H-bitmask subset selection |
| 085 | `experiments/085-colour-channel-streams/` | Per-channel colour mean streams |
| 086 | `experiments/086-geometric-arm-pairing/` | Geometric nearest-neighbour arm pairing |
| 087 | `experiments/087-unicode-normalization/` | Unicode normalization-form streams |
| 088 | `experiments/088-wallet-format-z/` | Wallet signing-format z census (non-BIP) |
| 089 | `experiments/089-angular-sector-streams/` | Angular sector/turn-index streams |
| 090 | `experiments/090-synthesis-batch10/` | Synthesis, third-one audit, rank Batch 10 |

## Batch 10 (seats 091–100, standing order "dont stop until its solved", 2026-12-11)

| Seat | Directory | Mission |
|---|---|---|
| 091 | `experiments/091-quoted-context-recovery/` | Quoted-context recovery msg67146555 + thread pages 3-7 census |
| 092 | `experiments/092-prior-puzzle-script-transfer/` | Prior-puzzle generation-script retrieval + transfer |
| 093 | `experiments/093-bitrev-gray-index-reads/` | Bit-reversed/Gray-code index reads |
| 094 | `experiments/094-matrix-transpose-reads/` | Matrix transpose/anti-diagonal reads |
| 095 | `experiments/095-name-alpha-rank-stream/` | Emoji name alphabetical rank stream |
| 096 | `experiments/096-class-representative-glyph/` | Equivalence-class representative glyph stream |
| 097 | `experiments/097-zwj-segment-lengths/` | Concatenated ZWJ segment-length stream |
| 098 | `experiments/098-ink-coverage-streams/` | Ink-coverage/dark-ink fraction streams |
| 099 | `experiments/099-three-artifact-combination/` | Three-artifact combination stream |
| 100 | `experiments/100-synthesis-batch11/` | Synthesis, prime-modulus residues, rank Batch 11 |

## Batch 11 (seats 101–110, standing order "dont stop until its solved", 2026-12-11; meta/c pre-empted by seat 091 leads)

| Seat | Directory | Mission |
|---|---|---|
| 101 | `experiments/101-meta-steps12/` | Meta-clue steps 1-2 reconstruction (reversal/rot13 as operations) |
| 102 | `experiments/102-meta-third-step/` | Meta-clue third step hunt, 3-step pipelines |
| 103 | `experiments/103-c-role-core/` | c=d/k role, core dead k families as c |
| 104 | `experiments/104-c-role-sel9-arm-h/` | c-role sel9/arm-A/H assemblies |
| 105 | `experiments/105-meta-extraction-params/` | Meta phrase as extraction parameters |
| 106 | `experiments/106-template-derivation/` | Template data derivation + 081 rerun contract, gated |
| 107 | `experiments/107-second-difference-streams/` | Second-difference streams |
| 108 | `experiments/108-zwj-segment-head/` | ZWJ segment-head/tail streams |
| 109 | `experiments/109-adjacent-edit-distance/` | Adjacent-row edit-distance streams |
| 110 | `experiments/110-synthesis-batch12/` | Synthesis, recurrence-gap family, rank Batch 12 |

## Batch 12 (seats 111–120, standing order "dont stop until its solved", 2026-12-11)

| Seat | Directory | Mission |
|---|---|---|
| 111 | `experiments/111-c-role-h-residue/` | c-role H-selector/H-bitmask residue |
| 112 | `experiments/112-meta-arm-interleavings/` | Meta-letter-indexed arm interleavings |
| 113 | `experiments/113-human-adjudication-sheet/` | Human adjudication sheet, suspect rows |
| 114 | `experiments/114-second-transcription/` | Second transcription fetch/diff |
| 115 | `experiments/115-author-pack-v2/` | Author pack Q1-Q11 post-ready v2 (draft only) |
| 116 | `experiments/116-wap2-op-z/` | wap2 OP reconstruction z lane |
| 117 | `experiments/117-grey-entropy-streams/` | Per-cell distinct-grey/grey-entropy streams |
| 118 | `experiments/118-name-token-length/` | Name token-length stream |
| 119 | `experiments/119-coin-tick-census/` | Coin tick alignment census |
| 120 | `experiments/120-synthesis-batch13/` | Synthesis, meta/c criteria, rank Batch 13 |

## Batch 13 (seats 121–130, standing order "dont stop until its solved", 2026-12-11; exact z recovered seat 116)

| Seat | Directory | Mission |
|---|---|---|
| 121 | `experiments/121-meta-op-triple-certificate/` | Meta op-triple exhaustion certificate |
| 122 | `experiments/122-z-exploitation-algebra/` | z-exploitation algebra, candidate families via z/s/r |
| 123 | `experiments/123-transcription-diff-exploitation/` | Transcription-diff (114) core reruns |
| 124 | `experiments/124-z-uniqueness-certificate/` | z uniqueness/residual axes certificate |
| 125 | `experiments/125-author-pack-decision/` | Author pack posting decision (draft only) |
| 126 | `experiments/126-cross-arm-class-key-residual/` | Cross-arm 153/129 class-key residual, gated |
| 127 | `experiments/127-p1-construction-simulation-v2/` | P1 construction simulation v2 with known z |
| 128 | `experiments/128-second-channel-closure-audit/` | Second-channel inventory closure audit |
| 129 | `experiments/129-signal-gated-residuals/` | Grey/coin/name signal-gated residuals |
| 130 | `experiments/130-synthesis-batch14/` | Synthesis, park re-eval, rank Batch 14 |

## Batch 14 (seats 131–140, standing order "dont stop until its solved", 2026-12-12; exact z known, meta/c retired)

| Seat | Directory | Mission |
|---|---|---|
| 131 | `experiments/131-transcription-truth-execution/` | Transcription truth execution, template gate honest |
| 132 | `experiments/132-p1-simulation-v3-exact-z/` | P1 simulation v3 with exact z |
| 133 | `experiments/133-exact-z-selection-expansion/` | Exact-z selection expansion, gated named forms |
| 134 | `experiments/134-alternate-transcription-core-rerun/` | Alternate-transcription (114 CSV) core rerun |
| 135 | `experiments/135-author-pack-short-posting/` | Author pack short posting pack (draft only) |
| 136 | `experiments/136-coin-cracking-face-disposition/` | Coin/cracking-face disposition certificate |
| 137 | `experiments/137-arm-b-correspondence-closure/` | Arm-B correspondence closure certificate |
| 138 | `experiments/138-construction-order-algebra-exact-z/` | Construction-order algebra with exact z |
| 139 | `experiments/139-image-channel-gated-residual/` | Image-channel gated residual, cell-assignment v2 |
| 140 | `experiments/140-synthesis-batch15/` | Synthesis, park re-eval, rank Batch 15 |

## Batch 15 (seats 141–150, standing order "dont stop until its solved", 2026-12-12; exact z known, meta/c retired, flavour certified)

| Seat | Directory | Mission |
|---|---|---|
| 141 | `experiments/141-author-pack-go-nogo/` | Author pack posting go/no-go (draft only) |
| 142 | `experiments/142-independent-transcription/` | Independent transcription, second renderer stack, honest gate |
| 143 | `experiments/143-p1-elsewhere-exhaustion/` | P1 elsewhere named-location exhaustion |
| 144 | `experiments/144-joint-arm-bit-expansion/` | Joint arm-bit selector expansion, gated |
| 145 | `experiments/145-construction-archaeology-v2/` | Construction script archaeology, prior transfer v2 |
| 146 | `experiments/146-sel9-complement-checkpoint/` | Sel9 complement checkpoint search, bounded |
| 147 | `experiments/147-equivalence-certificate/` | Equivalence normalization ground-truth certificate |
| 148 | `experiments/148-flavour-final-certificate/` | Flavour disposition final certificate |
| 149 | `experiments/149-dead-list-registry/` | Dead-list audit + revival-gate registry |
| 150 | `experiments/150-synthesis-batch16/` | Synthesis, park triggers, rank Batch 16 |

## Batch 16 (seats 151–160, standing order "dont stop until its solved", 2026-12-12; exact z known, meta/c retired)

| Seat | Directory | Mission |
|---|---|---|
| 151 | `experiments/151-author-pack-silence-protocol/` | Author pack silence protocol (draft only, owner-gated) |
| 152 | `experiments/152-transcription-truth-unblock/` | Transcription truth unblock execution, honest gate |
| 153 | `experiments/153-p1-simulation-v4-fingerprint/` | P1 simulation v4 fingerprint fit |
| 154 | `experiments/154-second-checkpoint-absence/` | Second-checkpoint absence certificate, gated |
| 155 | `experiments/155-known-quantity-permutation-expansion/` | Known-quantity permutation expansion, gated |
| 156 | `experiments/156-normalization-sensitivity-closure/` | Normalization sensitivity exploitation/closure |
| 157 | `experiments/157-prior-puzzle-step-map-residual/` | Prior-puzzle step-map residual/corpus certificate |
| 158 | `experiments/158-png-encoder-fingerprint/` | PNG encoder fingerprint re-encode test |
| 159 | `experiments/159-dead-list-registry-v2/` | Dead-list registry v2 + revival audit |
| 160 | `experiments/160-synthesis-batch17/` | Synthesis, park re-eval, rank Batch 17 |
