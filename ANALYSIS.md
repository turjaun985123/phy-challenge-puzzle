# Analysis — proven / lead / dead

## Proven (CI-checked in this repo)

- Signature header 39, `r` full-width, `s` = 23 zero bytes + 9 significant
  bytes `5b890b292ba1abd9b1`. Constructed, not random.
- Community claim: the corrected signature over the complete OP text
  recovers pubkey `02425afd…6650eb` → the funded address. **Not yet
  reproduced here:** 8,192 space/LF layout variants of our transcription
  were searched in CI (run 48821213895, 2026-12-11) and none recovered the
  target. Either the exact signed bytes differ from our transcription
  (CRLF, extra LF, punctuation, title/image markup, separator count) or
  the digest construction differs. Recovery math itself is CI-proven by
  synthetic roundtrip. The candidate oracle (d·G vs target pubkey) does
  not depend on this and is exact.
- ECDSA: `s = k⁻¹(z + r·d) mod n`. Whoever knows any two of {k, d} plus the
  published (r, s, z) gets the third by direct algebra — milliseconds.
  The 4 ms hint fits algebra, not search.
- Backward construction is forced: to land a chosen tiny `s`, the author
  must have chosen some of {k, d, message} after fixing `s`, solving for
  the rest. Which quantity was solved for decides where the hidden data
  lives (image → k? image → d? text tweaks → z?).

## Batch 01 results (CI run 48822720424, green, head 1aaee28)

- **Inside-out point REPRODUCED byte-for-byte (seat 003, proven):** s-bytes
  as 1-based positions into the 256-emoji in-out A,B transcription, read in
  ascending draw order (11, 41, 43, 91, 137, 161, 171, 177, 217); each
  codepoint contributes its low byte; modifiers (skin tones, ZWJ+♀+VS16,
  facing-right) are load-bearing; 32-byte body + `03` prefix =
  `031dffd7…0d080f`, on-curve. 449,280 variants searched, 30 exact-match
  variant names (equivalent formulations). The point's algebraic role is
  still open; it is not R and not the target (seat 001).
- **PGP hint DECRYPTED (seat 007, proven):** AES-256 / SHA-512 S2K
  (65,011,712 octets), password `already mentioned`, plaintext `2e0a`
  (`.\n`), MDC verified, pure-Python OpenPGP implementation KAT-clean.
- **Construction order (seats 001+010, algebra):** only feasible order is
  author fixed k (image-encoded) + chose tiny s + fixed text, solved for
  d. So d is unstructured, k hides in the image, and candidate k is
  verifiable z-free via `x(k·G) mod n == r`. Extracting d from a found k
  still needs exact z.
- **Transcription census (seats 002+005, CI-printed):** 256/256 rows,
  arms 128/128 alternating, zero exact duplicates; tone-stripped sequences
  still all distinct (256); full-equivalence classes 153;
  base+gender-neutral classes 129. Tone histogram not clean (medium
  deficit: 23 vs 35–41) — consistent with grayscale reading error.
- **Negatives:** seat 006 searched 4,864 further text/digest variants
  (incl. double-LF after "online", CRLF, separator counts, headline,
  digest constructions) — exact signed bytes still not recovered.
  Seats 001/004/005/008/009/010 oracle-checked their structured candidate
  families — all hits=0. Meta-clue `gvonys fhelucrM kbZ` undecided,
  troll-leaning (seat 008); cracking face = U+1FAEB (Emoji 18.0).

## Leads (community, unconfirmed)

- 9 significant `s` bytes as indices into the 256-emoji spiral; the nine
  selected emojis' Unicode bytes read "inside-out" form a compressed point
  `031dffd7ff0d400f…f68fe0d080f` (NotATether). The point's byte pattern
  (repeated `0d40 0f` fragments) smells like reversed/nibble-flipped UTF-8
  of emoji + skin-tone modifiers — plausible, not proven, and its role
  (R? H = h·G? d itself?) is unknown.
- 256 emojis = 256 byte values; two spiral arms A/B; draw orders in/out.
- Phyllotaxis: golden-angle spiral, fractional parts of n·φ ("fractional",
  "modular values", "spacestamps… measuring", "phylo-").
- 🔀🔄 (deleted author post, reported second-hand): shuffle + rotate/repeat
  applied to the small-`s` observation.
- Skin-tone / gender / modifier stripping = "proof-of-equivalence":
  emojis equivalent under normalization; the precise normalization is
  easier than grayscale-to-tone.
- Meta-clue `gvonys fhelucrM kbZ`; "This is a hint." as a hint; cracking-face
  emoji; extra LF; PGP plaintext `.\n`.

## Dead (do not re-run)

- Kangaroo / interval DLP on the community point over ~80 bits: scanned
  almost entirely by NotATether, nothing; author says it was never hinted.
- Missing-char guesses E / A / H: it is `J`, settled.
- Treating the PGP plaintext as the missing character: author denied it.

## Open questions the batch must answer

1. Exact signed-text bytes (which LF layout recovers the pubkey in CI)?
2. Is the community emoji transcription correct, arm order included?
3. Do the 9 `s` bytes index emojis (0- or 1-based, which arm/order), and
   does "inside-out" reproduce the claimed point byte-for-byte?
4. What is that point algebraically — R, d·G variant, k·G, or coincidence?
5. Where does `k` (nonce) or `d` hide: emoji bytes, codepoints, positions,
   skin tones, equivalence classes, geometry?
6. PGP password (already mentioned where?) and what `.\n` instructs.
7. Meta-clue decoding; cracking face; "This is a hint."

## Batch 02 results (CI run 48826032648, green, head e953dc0; first push 48825584416 red, seat 019 base64 length bug, fix round green)

- **Key hits: 0** across ~140k counted attempts. Still UNSOLVED.
- **Signed bytes still not recovered (011+012):** +8,975 source-faithful
  variants (HTML/BBCode/markup/wrap/single-break/dash subsets) and +14,351
  digest×layout pairs (prefix/varint/single-hash/raw/reversed-z, PGP `.\n`
  LF semantics), all hits=0. Cumulative dead space now >36k variants.
- **k-stream windows dead (013+014+017+018):** every contiguous 32-byte
  low-byte window/rotation of full/arm streams (11,724 unique), complementary
  247 under shuffle/rotate families (9,401 attempts), RGI UTF-8/16/32 streams
  (1,978 unique), equivalence/class-id/tone-rank streams (3,268 unique) —
  none is k (r-match) or d (oracle), conditional on transcription fidelity.
- **H role: no small relation (015):** 3,996 bounded combos a·H+b·Q/R/G,
  scaled/small-shift/perturbation checks — notable=0. H is not checksum-like
  (zero redundancy, byte-local errors, ~50% on-curve under perturbation).
- **Geometry proven, tone-grey dead (016):** stdlib PNG decode; phyllotaxis
  sqrt spiral sign=-1 covers 240/256 cells, spearman(n, radius)=0.9978 —
  in-out draw order confirmed from pixels. But tone-vs-grey correlation is
  chance-level under all 6 order mappings (same-base concordance 0.493,
  quantile agreement 0.195 ≈ chance): mean grey does NOT encode skin tone
  simply, or transcription tones are largely wrong.
- **129-class pow2+1 dead (018):** pair deficit 176, 89 singletons, one
  66-member class — 129 = 128+1 is coincidence, not structure.
- **Meta-clue CLOSED AS BAIT (019):** pre-registered mechanical verdict,
  10,835 attempts, no trigger fired. Retire `gvonys fhelucrM kbZ`.
- **Construction fingerprint (020):** all 9 s-bytes odd ⇒ all s-selected
  emojis sit on arm A (p=2^-9 if uniform); H on-curve+32-byte length costs
  author ~33 rejection tries; sel9-transform and arm-A assembly families
  survive, fold/bit families are transcription-error-fragile.

## Batch 03 results (CI run 48829006570, green, head 05ffee0; first push 48827718548 red seat 026 count assert, fix round 48828322985 red seat 030 hex, fix green)

- **Key hits: 0** across ~97k headline attempts (028 relation evaluations
  681k counted separately). Still UNSOLVED.
- **Sel9/arm-A/strided/s-permutation families dead (021/022/023/026/027):**
  sel9 transforms 5,517 unique; 162 one-error perturbations x 8 assemblies
  (1,304 scalars, exact-H uniqueness holds); arm-A assemblies 8,112 unique;
  strided/diagonal/golden/prime/bit-plane/nibble 11,086 unique; s-permutation
  1,337 unique — all hits=0 as k and d, conditional on transcription.
- **Word-level z dead (025):** 17,665 unique word-substitution texts,
  hits=0. Cumulative signed-bytes dead space now >54k variants.
- **Filler checksum refuted (028):** 2,262 relations, real score 295 bits
  vs controls up to 422, strong=0, notable=False; 558 exploitation
  candidates hits=0.
- **Tone histograms dead (029):** pre-registered gate no_signal
  (cross-fit acc 0.259, perm p=0.070); grey shape does not encode CSV tone
  either. 733 candidates hits=0.
- **Glyph shape re-ID pipeline invalid (024):** same-tier distance ratio
  ~0.99 vs all-pairs, LOO NN accuracy 0.014-0.026, permutation control
  indistinguishable — descriptors/cell assignment do not identify glyphs;
  contradiction flags are not evidence. Transcription truth still open.
- **Arm-A sampling fingerprint strengthened (030):** rejection simulation
  30k samples/pool: arm-A pool expected tries 34.3, all-256 pool 35.2 but
  only 1/852 unrestricted successes all-odd. Author plausibly sampled
  9 arm-A positions until len-32 + on-curve; H = reading-rules checkpoint,
  k assembled elsewhere (mirror/gaps/lengths channels survive grid).
  795 new candidates hits=0.

## Batch 04 results (CI run 48831411641, green, head 9e01c71; first push 48830907204 red seat 032 sel9 list omitted 177, fix green)

- **Key hits: 0.** Still UNSOLVED. Headline scalar attempts ~78k unique
  (032 relation attempts 417,680 and 033 pair tests 209,605 counted
  separately).
- **PNG residual dead as scalar channel (031):** refit unmatched=4 cells
  (not 16 under this assignment), 4,961 attempts / 1,744 unique, hits=0;
  structure flag fired only on area-rank (tautological for area<20 set).
- **Mirror point: no relation (032):** pure pos-1 mirror body len 33,
  pos+1 len 19 (neither is a point); 2,184 on-curve neighbour-subset
  bodies, 417,680 relation attempts, notable=0, scalar unique 7,182 hits=0.
- **Second-channel d/z dead in tested pool (033):** z_unique 2,035 x
  k_unique 103 = 209,605 pair tests, hits_direct/k/pair all 0.
- **Walk exhaustive dead (034):** 27,324 generated / 26,964 unique, hits=0.
- **Canonicalization/repair rerun dead (035):** 22 variants, 3,504
  generated / 1,169 unique, hits=0.
- **Toolchain/font gate no_signal (036):** 24 analytic font models best
  rho=-0.107, perm p=0.9552, zero candidates derived; encoder ranking is
  hypothesis only (no direct container evidence).
- **Length/gap (037), permutation-rank (038), sorted-set gaps (039)
  dead:** 10,145 / 7,465 / 4,211 unique respectively, hits=0.
- **Role audit (040):** strict "no useless information" FALSIFIED
  conditional on dead list (4/15 elements unassigned: headline market
  sentence, date, coin, cracking face); 1,058 new candidates hits=0.
  Batch 05 ranking in experiments/040 FINDINGS.

## Batch 05 results (CI run 48833894758, green first push, head 4851453)

- **Key hits: 0.** Still UNSOLVED. Scalar/variant attempts ~84k unique
  (047 MITM neighbourhood 35,056,500 combos counted separately).
- **SMF/forum z dead (041):** 10,013 generated / 9,791 unique SMF-pipeline
  variants, hits=0. Cumulative signed-bytes dead space now >64k.
- **Ground truth census (042):** geometry fit covered 197/256 (below its
  200 trust gate, unscored); arm-A suspect>=2 rows: 2, watch 14, clean 112;
  sel9 suspect 0 / watch 1 / clean 8; tone concordance 0.329 (below chance).
  Repair assemblies 279 generated / 326 unique, hits=0. No glyph ID claimed.
- **Pair bits (043), metadata (044), point-algebra k (045), modal/centre
  grey (046), phrase spec (048), aggregate streams (050) dead:** unique
  6,590 / 6,902 / 10,021 / 6,993 / 6,190 / 1,263, all hits=0. Exact-Age and
  exact-CLDR channels remain untested (044 proxies only).
- **MITM error-tolerant dead (047):** 35,056,500 combos — sel9 assemblies
  dead under every simultaneous tone/gender error pattern in alphabet;
  suspect-row neighbourhoods in arm/full assemblies also hits=0.
- **Author corpus (049):** prior 80-bit challenge = 80-bit chunk embedded
  at bit shift 361 in 511-bit integer; 6 predictions PASS vs anchors,
  embed/affine families 9,528 unique hits=0; exact-bytes-recoverable
  prediction in tension with >64k dead variants.
- **Synthesis (050):** strict no-useless-info stays falsified (4/15
  unassigned); author-question + park pack drafted, author NOT contacted;
  Batch 06 ranking in experiments/050 FINDINGS.

## Batch 06 results (CI run 48836733640, green first push, head bf1b115)

- **Key hits: 0.** Still UNSOLVED. ~84k generated candidates this batch.
- **Dead families:** H y-coordinate closure (051: 6,006 generated /
  5,261 unique), structural bitmask (052: 5,878/4,572), novelty
  bitstreams (053: 6,057/3,312; class counts 153/129 confirmed),
  r/hash160/pubx selectors+pads (054: 5,538 raw/1,888 unique),
  name-token dictionary ids (055: 3,968/2,792), class-size stream
  (056: 20,928/10,245), class-representative stream (057:
  20,880/10,518), PGP packet selectors/pads (058: 11,428/6,359),
  quantized coordinate streams (060: 5,276/4,438) — all hits=0 as
  k and d, conditional on transcription where applicable.
- **Transcription adjudication (059):** full-256 internal census;
  suspects arm A=2, arm B=5, sel9 all clean; repair assemblies
  1,156 generated / 1,096 unique hits=0. Remaining error, if any,
  would be coherent (invisible internally); no glyph-ID claim.
- **Synthesis (060):** 4/15 elements still unassigned, P1 lead,
  P5 weakened, P6 strengthened; park criteria not met and owner
  standing order overrides parking. Batch 07 ranking in
  experiments/060 FINDINGS.

## Batch 07 results (CI run 48840305795, green first push, head d76f4ec)

- **Key hits: 0.** Still UNSOLVED. 85,539 generated / 69,332 unique
  checks this batch; all 70 experiments ran.
- **Dead families:** exact Age/CLDR streams (061: 10,774/10,191;
  Age exact, CLDR rank table 15.1 with 17.0 supplement, 5 ranks
  unknown=0), alternate reading orders (062: 204/167; only baseline
  reproduces H), centroid residuals (063: 15,921 unique,
  structured_flag=False, perm p>=0.18), coin interior (064:
  19,184 attempts/17,989 unique), headline/date parameters (065:
  8,712 unique), generation-script rank transforms (066: 7,812/
  5,176; ordered slice/sorted/library REJECTED, max |rho|=0.2074
  name_alpha weak signal), raw-view/archive z (067: 2,748 variants/
  2,563 unique; cumulative signed dead >67k), equivalence graph
  (068: 7,900/5,255; 100 edges, tone/vs edges 0), PNG filter/IDAT
  (069: 7,844/2,140), H-selector iteration (070: 4,440/1,218).
- **Transcription facts:** no independent second transcription
  obtainable (062; source anchors 16/16 agree, sel9 9/9); rows
  9/52/244 as transcribed are not RGI in Emoji 17.0 (061), matching
  their reconstructed-unverified notes.
- **PNG facts:** IHDR 2048x2048 RGBA8 non-interlaced; chunks =
  IHDR + 412 IDAT + IEND only (no ancillary chunks); every one of
  2048 scanlines uses filter type 2 (Up), entropy 0 (063/064/069).
- **Synthesis (070, now unconditional):** strict no-useless-info
  FALSIFIED, 4/15 unassigned (headline, date, coin, cracking face),
  coin/headline/date repairs exhausted; pipeline order P1 > P6 > P5
  (P5/P6 swap executed); park not triggered and standing order
  overrides. Batch 08 ranking in experiments/070 FINDINGS.

## Batch 08 results (CI run 48847537898, green, head 4096624; reds 48843992305 seat 072 recid out-of-field, 48845989841 seat 075 count assert, fix rounds green)

- **Key hits: 0.** Still UNSOLVED. 367,406 generated (seat 073 repair
  cross-product 210,576 counted in) / ~123k unique checks; all 80
  experiments ran.
- **Dead families:** codepoint deltas (071: 29,492/15,868), BIP322/
  signing-standard z (072: 6,020 generated / 5,353 unique z, recids
  0/1 only since r+N>=P; cumulative signed dead >73k), non-RGI rows
  9/52/244 repair core families (073: 153 repairs, 351
  transcriptions, 19,562 unique), 16-bit formula coords (074:
  23,152/19,192), CLDR keywords (075: 17,222 generated, coverage
  253/256 exact CLDR 47-49, rows 9/52/244 unknown), modifier
  position/component (076: 22,032/13,669), author-census parameters
  (077: 24 posts censused, 9,160/8,852), mean-grey stream (078:
  21,624/10,444, cells 252/256), H-selector depth3 capped +
  arm depths (079: 20,400/9,928), prefix-integral streams (080:
  7,728/7,728) — all hits=0.
- **New author statement (077):** "The third one helps as well."
  opens the 2026-09-15 post (msg67146555); referent not in
  obtainable record. Census complete over obtainable record only
  (thread pages 3-7 uncensused); cracking face still open.
- **Synthesis (080):** 4/15 unassigned, P1 > P6 > P5 stands, park
  not triggered and standing order overrides. Batch 09 ranking in
  experiments/080 FINDINGS.

## Batch 09 results (CI run 48852690883, green first push, head 46571bf)

- **Key hits: 0.** Still UNSOLVED. 157,501 generated / ~95,735 unique
  scalar checks + 3,047 unique wallet-format z (6,094 recovery checks);
  all 90 experiments ran.
- **Template ground truth gate INVALID (081):** templates.json ships
  empty (no rendered set in-repo, CI stdlib/no-fetch, derivation needs
  forbidden local execution); GATE invalid, generated=0, glyph_claims=0.
  Geometry half passed (filled 252/256, anchors filled). Transcription
  truth remains open; seat must not be cited for/against any row.
  Unblock: derive templates.json from pinned Twemoji/Noto set per the
  contract in that file, commit as data, rerun unchanged run.py.
- **Seeded RNG no signal (082):** 43,362 order trials, best |rho|=0.2682
  below pre-registered 0.35 signal threshold (control max 0.2251/2000);
  best fixed/adj 7 < 12; verdict SEEDED_ORDER_NO_SIGNAL; scalars
  10,732 generated / 10,688 unique hits=0.
- **Dead families:** bbox corner/dimension/aspect (083: 38,522/22,862,
  structured_flag=True only from lag1_width perm p=0.0020), H/h_y
  bitmask + controls (084: 19,452/17,132; H popcount 134, h_y 140),
  colour channels (085: 28,832/5,377; grey R=G=B on 99.47% px,
  sat_of_mean=0 in 249/252 cells — colour dead by capacity),
  geometric arm pairing (086: 15,104/14,737; mutual 74/126,
  partner_other=126/126, top delta -21 — genuinely new correspondence,
  still hits=0), Unicode normalization (087: census changed_rows=0 all
  four forms, Python 3.12 tables; 2,960/2,374), wallet-format z
  (088: 3,496 generated, 224 equivalence-skipped, 3,047 unique z,
  6,094 recovery checks hits=0; cumulative signed dead >76k),
  angular sector/turn (089: 34,539/20,419), third-position streams
  (090: 3,864/2,146).
- **Synthesis (090):** 4/15 unassigned, P1 > P6 > P5 stands, park not
  triggered and standing order overrides. Third-one: 12 hypotheses,
  most literal (quoted-list/third-hint) UNTESTABLE_RECORD; third-emoji
  CHRONOLOGY_DEAD; add Q10 (referent) to unposted author pack.
  Batch 10 ranking in experiments/090 FINDINGS.

## Batch 10 results (CI run 48869482104, green, head 25e4eee; reds 48858911004 + 48861352489 seat 091 meta-clue 17-letter count, 48864285388 seat 093 swap_bit_pairs7 not a permutation, 48866366662 seat 093 C_arm_sel9 count)

- **Key hits: 0.** Still UNSOLVED. 143,589 generated / 122,378 unique
  checks; all 100 experiments ran.
- **Quoted context RECOVERED (091):** SMF wap2 view returns full text
  replies 40-120 (thread 121 posts, 3 deleted). msg67146555 quotes
  KarTonP "This phrase provides two clues right away" re meta-clue:
  "The third one helps as well" = meta-clue phrase provides three
  step-clues; seat 019 close-as-bait reopens on its own condition.
  Pages 3-7 census complete: 8 author posts, 1 new (2026-09-06 slop
  post, no hint), census 16->17, no author post after 2026-11-18.
  "This is a hint." (2026-09-23) immediately follows detechs c-ratio
  post (c=d/k, test c*R==Q) — c as encoded unknown untested as role.
  Seat candidates 210 generated / 178 unique hits=0 (k/d/c roles).
- **Dead families:** prior-puzzle script transfer (092: script
  unobtainable, OR-embed form verified vs prior pubkey in CI,
  12,617/12,542), bitrev/Gray index reads (093: 14,528/13,462),
  matrix transpose/anti-diagonal (094: 21,564/18,358), name alpha
  rank (095: 8,904/7,885; rho full -0.2074), class-representative
  glyph (096: 28,492/27,360), ZWJ segment lengths (097:
  12,592/7,548), ink coverage (098: 18,054/12,017, cells 252/256),
  three-artifact combination (099: 16,324/16,324, z_hits=0),
  prime-modulus residues (100: 10,304/6,704) — all hits=0.
- **Synthesis (100):** 4/15 unassigned, P1 > P6 > P5 stands, park
  not triggered and standing order overrides. Batch 11 ranking in
  experiments/100 FINDINGS — note seat 091 leads (meta-clue three
  step-clues, c-role) postdate that ranking and should pre-empt.

## Batch 11 results (CI run 48876328033, green first push, head 870a1c7; all 110 experiments ran, 19m12s)

- **Key hits: 0.** Still UNSOLVED. 163,217 generated (seat 104 base
  count; 173,074 with its c/c^-1/-c expansion) / 90,257 unique checks
  (104 counted expanded). Meta/c leads pre-empted per seat 091.
- **Phrase shape corrected:** `gvonys fhelucrM kbZ` is 17 letters,
  words **6-8-3**, not 6-7-3/16 as seats 008/019 prose stated (their
  code used the real string; 6-7-3 trigram/anagram arithmetic needs
  re-reading). Capitals word-final M=13, Z=26; rot13 swaps capitals.
- **Dead families:** meta steps1-2 reversal x half/rot operations
  (101: 2,940/2,705, k/d/c), meta third-step 3-step pipelines
  (102: 1,868/1,868, k/d/c), c-role core dead-k families
  (103: 9,316/8,118, c/-c/c^-1/-c^-1), c-role sel9/arm-A/H
  (104: 5,959 base/5,272, expanded 15,207 unique vs R), meta
  extraction parameters (105: 14,214/12,800, k/d/c),
  second-difference streams (107: 74,480/14,584, k/d/c), ZWJ
  segment-head/tail (108: 14,976/14,796, k/d/c), adjacent-row
  edit-distance (109: 31,736/15,234, k/d/c), equivalence
  recurrence-gap (110: 7,728/4,945, k/d/c) — all hits=0.
- **Template gate still invalid (106):** derivation infeasible under
  seat constraints (no local execution, CI stdlib/no-fetch); pinned
  licensed sources Twemoji v17.0.3 (CC BY 4.0 graphics) and Noto
  Emoji 2.057 (OFL/Apache split) + exact rerun contract shipped;
  glyph_claims=0. Transcription truth remains open.
- **Synthesis (110):** 4/15 unassigned, P1 > P6 > P5 stands with
  secret roles k/d/c + meta-step overlay; meta/c verdict criteria
  pre-registered (neither retired by Batch 11 negatives alone);
  park not triggered, standing order overrides. Batch 12 ranking
  in experiments/110 FINDINGS (111 c-role H-selector/bitmask
  residue, 112 meta-letter arm interleavings first).

## Batch 12 results (CI run 48884705933, green first push, head abf7bca; all 120 experiments ran, 22m15s)

- **Key hits: 0. Still UNSOLVED** — but one major proven sub-result.
  100,294 generated / 67,354 unique scalar checks + 5,211 unique z.
- **EXACT SIGNED TEXT RECOVERED (116, PROVEN in CI):** wap2 OP
  reconstruction; variant joins=1222 trail=0 recid=0 recovers target
  pubkey `02425afd…6650eb`, hits=1 (z hit, not key). Four blank-line
  joins (after `online`, after `minimal structure.`, after 17-`=`
  separator, after `since 2022`), single LF inside first paragraph
  after `online`, no trailing newline; headline/date line and final
  sentence included. Exact `z` is now known: any found k yields d by
  direct algebra, and P6 second-channel-z necessity is dead.
  5,464 generated / 5,211 unique z / 10,422 recovery checks.
- **Second transcription obtained (114):** SecretAdmirere's own
  GitHub CSV (same author, NOT independent): 246/256 identical,
  10 diffs (4 tone, 4 FE0F convention incl. sel9 row 171, pair
  truncation at non-RGI 9/52/244, name-only); sel9/arm-A survive;
  bounded re-run 2,804/1,122 hits=0. H rests on seat-002 FE0F
  standardisation at row 171.
- **Dead families:** c-role H-selector/bitmask residue (111:
  44,292/28,278, c/-c/k/d all 0 — c-retirement criterion component
  met), meta-letter arm interleavings (112: 11,496/9,105 k/d/c),
  grey distinct/entropy (117: 16,632/10,436, cells 252/256),
  name token-length (118: 18,054/17,636), cross-arm equivalence
  offset (120: 1,552/777) — all hits=0.
- **Measurement/pack seats:** adjudication sheet 16 rows/40 prompts
  generated=0 (113, no glyph claims, no crops committed); author
  pack v2 post-ready 12 entries/11 live/Q10 answered, generated=0,
  NOT posted (115); coin tick census: no primary detector under
  pre-registered rule, gate fail, attempts=0 (119) — 34-tick claim
  not measured as stated.
- **Synthesis (120, conditional statements now actual):** meta
  CONTINUE one seat (op-triple exhaustion certificate owed, 121),
  c RETIRED AS LEAD (standard k/d/c oracle henceforth), 4/15
  unassigned, P1 > P6 > P5 (P6 z-necessity now dead via 116),
  park not triggered, standing order overrides. Batch 13 ranking
  in experiments/120 FINDINGS — note 116 z recovery postdates it
  and should re-aim seats 124/128.

## Batch 13 results (CI run 48898206923, green, head 646ad8f; red 48893608302 seat 128 SEIPD header 0x37; all 130 experiments ran)

- **Key hits: 0. Still UNSOLVED.** 91,898 generated / 41,266 unique
  scalar checks + 5,323 generated / 5,243 unique z variants.
- **Meta RETIRED as steps-exhausted (121):** declared 25-op set,
  triple space 15,625 + typed 6,760 = 22,385 generated / 9,249
  unique, k/d/c hits=0. Scope: declared ops/surfaces/BE/assemblies
  only; revival needs op outside set or author Q10b.
- **z-uniqueness certificate (124):** 5,323 generated / 5,243 unique
  residual variants, known_hit=1, equiv_distinct=0, new_hits=0,
  total_distinct_recovering=1 within axes a-k.
- **Dead families:** z-exploitation algebra cross-role/affine/pair/
  triple (122: 12,262/11,875, pair_zero=0 triple_zero=0),
  transcription-diff reruns (123: 38,054/9,656, H keep 13/break 4
  via row 171 FE0F), cross-arm 153/129 class-key gated pass
  (126: 1,552/1,552), P1 sim v2 rest-of-arm-A + neighbour shifts
  (127: 2,278/2,156, 131,000 sim trials), second-channel residuals
  (128: 9,692/6,594, closure conditional on dead list), exact-z
  selection/algebra (130: 352/184) — all hits=0.
- **Signal gates (129):** NO_SIGNAL_CERTIFICATE, 9 channels,
  24 tests, 15,992 permutation shuffles, gated=0, generated=0.
  Grey/coin/name measurement retired-as-data at these gates.
- **Author pack (125):** Q4 answered by record (116) beside Q10;
  12 entries / 10 live, short post = Q10b+Q11, defer-after-121
  recommended, NOT posted.
- **Synthesis (130):** unassigned 4/15 -> 2/15 (coin, cracking
  face; headline/date/separator/extra-LF z-assigned), pipelines
  P1 > P5 > P6-d, park not triggered (standing order overrides),
  Batch 14 ranking in experiments/130 FINDINGS.

## Batch 14 results (CI run 48918456867, green, head e5e4a6c; reds 48906947557 seat 132 rotations, 48909893106/48912324361 seat 136 impulse control, 48915781908 seat 140 needle; all 140 experiments ran)

- **Key hits: 0. Still UNSOLVED.** 33,198 generated / 27,058 unique
  scalar checks.
- **Transcription truth still NOT established (131):** template gate
  invalid (coverage/anchor/human-verdict gates fail; 17 gates pass,
  5 fail), glyph_claims=0, generated=0. Diff-kind/tier gates also
  fail on row 9 classification; sel9 diff only row 171 stands.
- **Coin + cracking face RETIRE_AS_FLAVOUR_BOTH (136):** new rim
  signals (edge_sat/edge_dark/grad_mag/rb_balance) no primary
  detector, coin gate fail, coin_generated=0; cracking-face forms
  556 generated / 394 unique hits=0; certificate revival only via
  author input or new named signal. Pointer readings not retired.
- **Arm-B correspondence closure (137):** residuals 15,222
  generated / 11,510 unique hits=0; no named bounded arm
  correspondence remains (tested-dead, run here, retired, blocked,
  or unbounded) — P5 falsifier discharged, P1 elsewhere cannot
  silently mean arm B.
- **Dead families:** P1 sim v3 rest windows/fold/stride/segment/
  shifts (132: 2,428/2,424, exact-z construction orders simulated),
  exact-z selection expansion (133: 1,136/698 — z-selection lane
  closes with seat 130), alternate-transcription core rerun
  (134: 1,294/1,126, author sel9 body 31 bytes not H),
  construction-order algebra (138: 12,312 equations, 12,338
  generated / 10,794 unique), joint arm-bit z selection
  (140: 224/112) — all hits=0.
- **Gated/pack seats:** image-channel assignment v2 STABLE,
  covered 252/256, 6 channels gated=0, NO_GATE_CERTIFICATE,
  generated=0 (139); author short pack Q10b/Q11/Q7/Q5 post-ready,
  Q4/Q10 struck answered, generated=0, NOT posted (135).
- **Synthesis (140):** meta RETIRED_STEPS_EXHAUSTED final, c retired,
  unassigned 2/15 now flavour-certified conditional on 136 actual,
  pipelines P1 > P5 > P6-d (P5 collapses toward P1 post-137),
  park NOT triggered (standing order overrides), Batch 15 ranking
  in experiments/140 FINDINGS, park re-eval seat 150 pre-registered.

## Batch 15 results (CI run 48941992676, green, head e410536; reds 48924651408 seat 141 needle, 48926862350 seat 142 trim, 48930074115 seats 145/146 slices, 48933205897 seat 146 rest2, 48935820477 seat 146 stride count, 48938974482 seat 146 filters; all 150 experiments ran)

- **Key hits: 0. Still UNSOLVED.** ~27,901 generated / ~23,535 unique
  scalar checks (146 subset trials 11,049 + controls 4,000 separate).
- **Author pack GO (141):** recommendation GO_POST_SHORT, 5 questions
  (Q10b/Q11/Q7/Q5/Q9), options priced, draft only, NOT posted.
- **Independent transcription gate invalid (142):** contract + diff
  engine executable, artifact absent, gates 3 pass/8 fail,
  transcription_truth=NOT_ESTABLISHED, generated=0.
- **P1 elsewhere exhaustion (143):** 19 named rows, 6 run residuals
  11,670/9,620 hits=0, 13 certified; elsewhere survives only unnamed,
  author Q7, or transcription diff.
- **Dead families:** joint arm-bit expansion (144: 704/352),
  prior-puzzle transfer v2 text/z flanks (145: 7,761/7,629, lane
  retires absent script retrieval), complement checkpoint oracle
  (146: 151 candidates, on-curve 151/295 vs 147.5 expected null,
  2,414 unique scalars), tone_vs_gender equivalence form
  (147: 5,232/3,432; distinct=163), known-quantity faro/bit-transpose
  permutations (150: 120/88) — all hits=0.
- **Certificates:** equivalence sensitivity registry 19 families
  revival rules R1-R4 (147); flavour final, strict no-useless
  FALSIFIED by 2/15, unassigned_strict 0/15 (148, generated=0);
  dead-list registry 131 entries, 1,226 checks, discrepancies
  X1-X11 pinned not fixed (149, generated=0).
- **Synthesis (150):** pipelines P1 > P6-d, P5 collapsed into P1,
  park NOT triggered under pre-registered triggers (standing order
  overrides), Batch 16 ranking in experiments/150 FINDINGS.
