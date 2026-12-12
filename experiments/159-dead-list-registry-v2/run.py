#!/usr/bin/env python3
"""Seat 159 dead-list registry v2 + revival audit (Batch 16).

Mission (seat 150 ranking, item 9): seat 149 registry extended
with the Batch 15 closures (seats 141-150 actuals as ANALYSIS.md
states them; Batch 15 CI 48941992676 green, head e410536, all
150 experiments ran, key hits=0), machine-checked against
ANALYSIS.md, every revival condition re-audited for a fired
gate. ANALYSIS.md is NOT edited by this seat.

SCOPE, explicitly through Batch 15: every ANALYSIS check runs
on the text before any "## Batch 16 results" section, so
appending Batch 16 results cannot break counts here (the seat
149 self-reference lesson). No count asserted in this file
depends on post-Batch-15 ANALYSIS content. Batch 16 closures
belong to a future registry v3, scoped the same way.

Needles are whitespace-normalized: both needle and scoped
ANALYSIS text are collapsed with " ".join(text.split()) before
the substring check, so line-wrap position in ANALYSIS is not
load-bearing; wording, punctuation, bold markers and numbers
still are.

Checks, all exact, all in CI (no local execution, CI-only law):
1. Forward: every registry needle is a whitespace-normalized
   substring of scoped ANALYSIS.md.
2. Reverse: scoped ANALYSIS.md parses into (section, bullet)
   pairs; every one of the 103 bullets maps to exactly one
   BULLET_MAP row, and every registry id is claimed by exactly
   one bullet row.
3. Seat coverage: seats 001-150 are each in the registry or in
   NON_DEAD_SEATS with a reason; registry seats have an
   experiment directory on disk.
4. Discrepancies X1-X14 pinned by normalized needle.
5. Revival audit: one row per revival code, fired or not,
   each pinned to a normalized evidence needle in scoped
   ANALYSIS.md (Batch 15 actuals).

generated=0, hits=0: no scalar candidates are generated. The
printed registry_checks count is in units of needle / bullet /
seat / discrepancy checks, NOT scalar attempts, and must never
be added to attempt totals. Deterministic, pure stdlib.
"""
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
sys.path.insert(0, os.path.join(ROOT, "tools"))
import oracle  # noqa: E402

# Revival codes. A dead family may be re-run ONLY when its named
# condition fires; "try again with a tweak" is a re-grid.
REVIVAL = {
    "R-NONE": "no revival: settled by author denial, arithmetic, "
              "or exact-z recovery + uniqueness (116/124)",
    "R-TRANSCRIPTION": "independent transcription diff in rows "
                       "this family reads (131/134/142 route), "
                       "then rerun on the diffed rows only",
    "R-AUTHOR": "author answer (named Q) or new author statement "
                "naming this channel",
    "R-GATE": "the named signal gate fires first (129/139 gates "
              "govern grey/coin/name/image channels)",
    "R-OUTSIDE": "a form provably outside the declared scope, "
                 "pre-registered as a new family before running",
    "R-NEW-DATA": "new artifact/data the closure lacked (named "
                  "in the entry), then the unchanged contract",
    "R-SUPERSEDED": "already revived/replaced by the named later "
                    "seat; current status lives under that entry",
}

STATUSES = ("DEAD", "RETIRED", "REFUTED", "INVALID",
            "SUPERSEDED", "CERTIFIED")

# Registry entry: (id, seats, status, family, exact scope,
# revival "CODE: note", needle exact in ANALYSIS.md).
# Scope counts/roles/conditionals are as ANALYSIS states them;
# where ANALYSIS bundles, the bundle is the scope (see X4).
REGISTRY = [
    # Pre-batch "Dead (do not re-run)" section.
    (1, (), "DEAD", "kangaroo-interval-dlp",
     "~80-bit interval DLP on community point, scanned almost "
     "entirely by NotATether; author says never hinted",
     "R-NONE: DLP law + author denial",
     "Kangaroo / interval DLP on the community point over ~80 bits"),
    (2, (), "REFUTED", "missing-char-E-A-H",
     "missing character is J, settled",
     "R-NONE: settled",
     "Missing-char guesses E / A / H: it is `J`, settled."),
    (3, (), "REFUTED", "pgp-plaintext-as-missing-char",
     "PGP plaintext treated as the missing character",
     "R-NONE: author denied it",
     "Treating the PGP plaintext as the missing character: "
     "author denied it."),
    # Batch 01.
    (4, (6,), "SUPERSEDED", "signed-layout-variants-006",
     "4,864 text/digest variants (seat 006) on top of 8,192 "
     "layout variants; exact bytes not recovered then",
     "R-SUPERSEDED: exact z recovered seat 116, unique seat 124",
     "seat 006 searched 4,864 further text/digest variants"),
    (5, (1, 4, 5, 8, 9, 10), "DEAD", "batch01-structured-bundle",
     "structured candidate families of seats 001/004/005/008/"
     "009/010 oracle-checked, hits=0; families NOT individually "
     "named in ANALYSIS (discrepancy X4)",
     "R-OUTSIDE: named form outside each seat's own FINDINGS "
     "scope; ANALYSIS alone cannot scope a rerun",
     "Seats 001/004/005/008/009/010 oracle-checked their "
     "structured candidate"),
    # Batch 02.
    (6, (11, 12), "SUPERSEDED", "signed-bytes-source-digest",
     "+8,975 source-faithful variants and +14,351 digest x "
     "layout pairs, hits=0; cumulative dead >36k then",
     "R-SUPERSEDED: exact z recovered seat 116",
     "**Signed bytes still not recovered (011+012):**"),
    (7, (13,), "DEAD", "k-stream-contiguous-windows",
     "every contiguous 32-byte low-byte window/rotation of "
     "full/arm streams, 11,724 unique, k and d roles, "
     "conditional on transcription fidelity",
     "R-TRANSCRIPTION: diff in read rows",
     "every contiguous 32-byte"),
    (8, (14,), "DEAD", "complementary-247-shuffle-rotate",
     "complementary 247 under shuffle/rotate families, 9,401 "
     "attempts, conditional on transcription",
     "R-TRANSCRIPTION: diff in read rows",
     "complementary\n  247 under shuffle/rotate families "
     "(9,401 attempts)"),
    (9, (17,), "DEAD", "rgi-utf-streams",
     "RGI UTF-8/16/32 streams, 1,978 unique, conditional on "
     "transcription",
     "R-TRANSCRIPTION: diff in read rows",
     "RGI UTF-8/16/32 streams"),
    (10, (18,), "DEAD", "equivalence-class-tone-streams",
     "equivalence/class-id/tone-rank streams, 3,268 unique, "
     "conditional on transcription",
     "R-TRANSCRIPTION: diff in read rows",
     "equivalence/class-id/tone-rank streams (3,268 unique)"),
    (11, (15,), "DEAD", "h-small-relation",
     "3,996 bounded combos a*H+b*Q/R/G, scaled/small-shift/"
     "perturbation checks, notable=0; H not checksum-like",
     "R-OUTSIDE: relation outside the declared coefficient "
     "bounds (unbounded search is DLP, see entry 1)",
     "**H role: no small relation (015):** 3,996 bounded combos"),
    (12, (16,), "DEAD", "tone-vs-grey",
     "mean grey vs tone chance-level under all 6 order "
     "mappings (concordance 0.493, quantile 0.195)",
     "R-GATE: grey channel gate fires; or R-TRANSCRIPTION "
     "tones proven wrong",
     "tone-vs-grey correlation is"),
    (13, (18,), "REFUTED", "class129-pow2",
     "129-class pow2+1 structure: pair deficit 176, 89 "
     "singletons, one 66-member class; coincidence",
     "R-NONE: census arithmetic",
     "**129-class pow2+1 dead (018):**"),
    (14, (19,), "SUPERSEDED", "meta-closed-as-bait",
     "pre-registered mechanical verdict, 10,835 attempts, no "
     "trigger fired; retire meta phrase (as bait)",
     "R-SUPERSEDED: reopened seat 091 (three step-clues), "
     "retired seat 121 entry 114",
     "**Meta-clue CLOSED AS BAIT (019):**"),
    # Batch 03.
    (15, (21,), "DEAD", "sel9-transforms",
     "sel9 transforms, 5,517 unique, k and d, conditional on "
     "transcription",
     "R-TRANSCRIPTION: sel9 row diff (row 171 FE0F is the "
     "known live diff, seats 114/123)",
     "sel9 transforms 5,517 unique"),
    (16, (22,), "DEAD", "sel9-one-error-neighbourhood",
     "162 one-error perturbations x 8 assemblies, 1,304 "
     "scalars; exact-H uniqueness holds",
     "R-TRANSCRIPTION: two-error or coherent diff proven",
     "162 one-error perturbations x 8 assemblies"),
    (17, (23,), "DEAD", "arm-a-assemblies",
     "arm-A assemblies, 8,112 unique, k and d, conditional on "
     "transcription",
     "R-TRANSCRIPTION: arm-A row diff",
     "arm-A assemblies 8,112 unique"),
    (18, (26,), "DEAD", "strided-diagonal-golden-prime",
     "strided/diagonal/golden/prime/bit-plane/nibble reads, "
     "11,086 unique, conditional on transcription",
     "R-TRANSCRIPTION: diff in read rows",
     "strided/diagonal/golden/prime/bit-plane/nibble 11,086 "
     "unique"),
    (19, (27,), "DEAD", "s-permutation",
     "s-permutation families, 1,337 unique",
     "R-OUTSIDE: permutation rule outside declared set",
     "s-permutation\n  1,337 unique"),
    (20, (25,), "SUPERSEDED", "word-level-z",
     "17,665 unique word-substitution texts, hits=0; "
     "cumulative signed dead >54k then",
     "R-SUPERSEDED: exact z recovered seat 116",
     "**Word-level z dead (025):** 17,665 unique"),
    (21, (28,), "REFUTED", "filler-checksum",
     "2,262 relations, real 295 bits vs controls up to 422, "
     "strong=0; 558 exploitation candidates hits=0",
     "R-GATE: relation beating controls under pre-registered "
     "rule",
     "**Filler checksum refuted (028):**"),
    (22, (29,), "DEAD", "tone-histograms",
     "gate no_signal (cross-fit acc 0.259, perm p=0.070); "
     "733 candidates hits=0",
     "R-GATE: tone gate fires on new measurement",
     "**Tone histograms dead (029):** pre-registered gate "
     "no_signal"),
    (23, (24,), "INVALID", "glyph-shape-reid",
     "same-tier distance ratio ~0.99, LOO NN acc 0.014-0.026, "
     "permutation control indistinguishable; flags are not "
     "evidence, transcription truth open",
     "R-NEW-DATA: templates.json derivation contract "
     "(seats 081/106) executed and committed as data",
     "**Glyph shape re-ID pipeline invalid (024):**"),
    (24, (30,), "DEAD", "arm-a-sampling-candidates",
     "795 new candidates hits=0 beside the strengthened "
     "arm-A sampling fingerprint (simulation 30k/pool)",
     "R-OUTSIDE: assembly outside seat 030 declared families",
     "795 new candidates hits=0."),
    # Batch 04.
    (25, (31,), "DEAD", "png-residual-scalar",
     "refit unmatched=4 cells, 4,961 attempts / 1,744 unique, "
     "hits=0",
     "R-GATE: image-channel gate fires (139 governs)",
     "**PNG residual dead as scalar channel (031):**"),
    (26, (32,), "DEAD", "mirror-point-relation",
     "pure mirror bodies len 33/19 not points; 2,184 on-curve "
     "neighbour bodies, 417,680 relation attempts, notable=0, "
     "scalar unique 7,182 hits=0",
     "R-OUTSIDE: relation outside declared bounds",
     "**Mirror point: no relation (032):**"),
    (27, (33,), "DEAD", "second-channel-dz-pool",
     "z_unique 2,035 x k_unique 103 = 209,605 pair tests, "
     "hits_direct/k/pair all 0, in tested pool only",
     "R-SUPERSEDED: z half moot post-116; d half under "
     "entries 122/128/139 gates",
     "**Second-channel d/z dead in tested pool (033):**"),
    (28, (34,), "DEAD", "walk-extraction",
     "27,324 generated / 26,964 unique, hits=0, exhaustive "
     "in declared walk space",
     "R-OUTSIDE: walk rule outside declared space",
     "**Walk exhaustive dead (034):** 27,324 generated / "
     "26,964 unique, hits=0."),
    (29, (35,), "DEAD", "canonicalization-repair-rerun",
     "22 variants, 3,504 generated / 1,169 unique, hits=0",
     "R-TRANSCRIPTION: proven diff variant outside the 22",
     "**Canonicalization/repair rerun dead (035):**"),
    (30, (36,), "INVALID", "toolchain-font-gate",
     "24 analytic font models best rho=-0.107, perm p=0.9552, "
     "zero candidates derived; ranking is hypothesis only",
     "R-NEW-DATA: direct container/font evidence",
     "**Toolchain/font gate no_signal (036):**"),
    (31, (37,), "DEAD", "length-gap",
     "10,145 unique, hits=0",
     "R-TRANSCRIPTION: diff changing lengths/gaps read",
     "**Length/gap (037), permutation-rank (038), sorted-set "
     "gaps (039)"),
    (32, (38,), "DEAD", "permutation-rank",
     "7,465 unique, hits=0",
     "R-TRANSCRIPTION: diff changing the permutation read",
     "permutation-rank (038)"),
    (33, (39,), "DEAD", "sorted-set-gaps",
     "4,211 unique, hits=0",
     "R-TRANSCRIPTION: diff changing the sorted set read",
     "sorted-set gaps (039)"),
    (34, (40,), "DEAD", "role-audit-candidates",
     "1,058 new candidates hits=0 (seat 040 family)",
     "R-OUTSIDE: form outside seat 040 declared families",
     "1,058 new candidates hits=0."),
    (35, (40,), "REFUTED", "strict-no-useless-information",
     "strict reading falsified conditional on dead list: "
     "4/15 unassigned then, 2/15 from Batch 13, flavour-"
     "certified Batch 14 (entry 124)",
     "R-AUTHOR: author assigns coin/cracking-face roles",
     "strict \"no useless information\" FALSIFIED"),
    # Batch 05.
    (36, (41,), "SUPERSEDED", "smf-forum-z",
     "10,013 generated / 9,791 unique SMF-pipeline variants, "
     "hits=0; cumulative signed dead >64k then",
     "R-SUPERSEDED: exact z via wap2 reconstruction seat 116 "
     "(the SMF route, different joins)",
     "**SMF/forum z dead (041):** 10,013 generated / 9,791 "
     "unique"),
    (37, (42,), "INVALID", "ground-truth-census-042",
     "geometry fit 197/256 below 200 trust gate, unscored; "
     "repair assemblies 279 generated / 326 unique hits=0 "
     "(count/unit anomaly, discrepancy X5); no glyph ID",
     "R-NEW-DATA: fit at/above trust gate or templates "
     "contract executed",
     "**Ground truth census (042):** geometry fit covered "
     "197/256"),
    (38, (43,), "DEAD", "arm-pair-bits",
     "6,590 unique, hits=0",
     "R-TRANSCRIPTION: diff in paired rows",
     "**Pair bits (043), metadata (044), point-algebra k "
     "(045), modal/centre"),
    (39, (44,), "DEAD", "emoji-metadata-proxies",
     "6,902 unique, hits=0; exact Age/CLDR untested here "
     "(proxies only), later dead seat 061 entry 56",
     "R-SUPERSEDED: exact channels under entry 56",
     "metadata (044)"),
    (40, (45,), "DEAD", "point-algebra-k",
     "10,021 unique, hits=0",
     "R-OUTSIDE: algebra form outside declared set",
     "point-algebra k (045)"),
    (41, (46,), "DEAD", "modal-centre-grey",
     "6,993 unique, hits=0",
     "R-GATE: grey gate fires (129/139 govern)",
     "modal/centre\n  grey (046)"),
    (42, (48,), "DEAD", "swapped-phrase-spec",
     "phrase spec forms, 6,190 unique, hits=0; scope is the "
     "spec forms only, meta itself later reopened (091) and "
     "retired (121)",
     "R-SUPERSEDED: meta status under entry 114",
     "phrase spec (048)"),
    (43, (50,), "DEAD", "aggregate-streams-050",
     "1,263 unique, hits=0 (synthesis seat family)",
     "R-OUTSIDE: aggregate outside declared set",
     "aggregate streams (050) dead"),
    (44, (47,), "DEAD", "mitm-error-tolerant",
     "35,056,500 combos: sel9 assemblies dead under every "
     "simultaneous tone/gender error pattern in alphabet; "
     "suspect-row neighbourhoods hits=0",
     "R-TRANSCRIPTION: error pattern outside the alphabet "
     "proven",
     "**MITM error-tolerant dead (047):** 35,056,500 combos"),
    (45, (49,), "DEAD", "author-corpus-embed-affine",
     "embed/affine families 9,528 unique hits=0; 6 predictions "
     "PASS vs anchors; exact-bytes prediction in tension with "
     ">64k dead variants then, resolved by seat 116",
     "R-OUTSIDE: corpus form outside embed/affine families",
     "**Author corpus (049):**"),
    # Batch 06.
    (46, (51,), "DEAD", "h-y-coordinate",
     "6,006 generated / 5,261 unique, hits=0 k and d",
     "R-OUTSIDE: y-derived form outside declared set",
     "H y-coordinate closure (051: 6,006 generated /"),
    (47, (52,), "DEAD", "structural-bitmask",
     "5,878 generated / 4,572 unique, hits=0",
     "R-TRANSCRIPTION: diff changing mask inputs",
     "structural bitmask (052: 5,878/4,572)"),
    (48, (53,), "DEAD", "novelty-bitstreams",
     "6,057 generated / 3,312 unique, hits=0; class counts "
     "153/129 confirmed",
     "R-TRANSCRIPTION: diff changing novelty order",
     "novelty\n  bitstreams (053: 6,057/3,312;"),
    (49, (54,), "DEAD", "r-hash160-pubx-selectors",
     "5,538 raw / 1,888 unique, hits=0",
     "R-OUTSIDE: selector source outside r/hash160/pubx set",
     "r/hash160/pubx selectors+pads (054: 5,538 raw/1,888 "
     "unique)"),
    (50, (55,), "DEAD", "name-token-dictionary-ids",
     "3,968 generated / 2,792 unique, hits=0",
     "R-TRANSCRIPTION: name diff in read rows",
     "name-token dictionary ids (055: 3,968/2,792)"),
    (51, (56,), "DEAD", "class-size-stream",
     "20,928 generated / 10,245 unique, hits=0",
     "R-TRANSCRIPTION: diff changing class sizes",
     "class-size stream\n  (056: 20,928/10,245)"),
    (52, (57,), "DEAD", "class-representative-stream",
     "20,880 generated / 10,518 unique, hits=0",
     "R-TRANSCRIPTION: diff changing representatives",
     "class-representative stream (057:"),
    (53, (58,), "DEAD", "pgp-packet-selectors",
     "11,428 generated / 6,359 unique, hits=0",
     "R-OUTSIDE: packet field outside declared selectors",
     "PGP packet selectors/pads (058: 11,428/6,359)"),
    (54, (60,), "DEAD", "quantized-coordinate-streams",
     "5,276 generated / 4,438 unique, hits=0 (synthesis seat "
     "family)",
     "R-GATE: image-channel gate fires (139 governs)",
     "quantized coordinate streams (060: 5,276/4,438)"),
    (55, (59,), "DEAD", "adjudication-repair-assemblies",
     "repair assemblies 1,156 generated / 1,096 unique "
     "hits=0; suspects arm A=2 arm B=5 sel9 clean; coherent "
     "error would be invisible internally",
     "R-TRANSCRIPTION: independent transcription (142 route)",
     "repair assemblies\n  1,156 generated / 1,096 unique "
     "hits=0."),
    # Batch 07.
    (56, (61,), "DEAD", "exact-age-cldr-streams",
     "10,774 generated / 10,191 unique; Age exact, CLDR rank "
     "15.1 + 17.0 supplement, 5 ranks unknown=0; rows 9/52/244 "
     "not RGI in Emoji 17.0",
     "R-NEW-DATA: CLDR/Age table version author plausibly "
     "used, named in advance",
     "exact Age/CLDR streams (061: 10,774/10,191;"),
    (57, (62,), "DEAD", "alternate-reading-orders",
     "204 generated / 167 unique; only baseline reproduces H; "
     "no independent second transcription obtainable then "
     "(dir name says second-transcription, discrepancy X6)",
     "R-TRANSCRIPTION: independent transcription obtained "
     "(114 same-author, 142 independent route)",
     "alternate reading orders (062: 204/167; only baseline\n"
     "  reproduces H)"),
    (58, (63,), "DEAD", "centroid-residuals",
     "15,921 unique, structured_flag=False, perm p>=0.18",
     "R-GATE: image-channel gate fires",
     "centroid residuals (063: 15,921 unique,"),
    (59, (64,), "DEAD", "coin-interior",
     "19,184 attempts / 17,989 unique, hits=0",
     "R-GATE: coin gate fires or author input (136 governs)",
     "coin interior (064:"),
    (60, (65,), "DEAD", "headline-date-parameters",
     "8,712 unique, hits=0; headline/date later z-assigned "
     "(116), parameter-channel scope only",
     "R-OUTSIDE: parameter outside declared set",
     "headline/date parameters (065:"),
    (61, (66,), "DEAD", "generation-script-rank-transforms",
     "7,812 generated / 5,176 unique; ordered slice/sorted/"
     "library REJECTED, max |rho|=0.2074 name_alpha weak",
     "R-NEW-DATA: author generation script or named library "
     "version",
     "generation-script rank transforms (066: 7,812/"),
    (62, (67,), "SUPERSEDED", "raw-view-archive-z",
     "2,748 variants / 2,563 unique; cumulative signed dead "
     ">67k then",
     "R-SUPERSEDED: exact z recovered seat 116",
     "raw-view/archive z (067: 2,748 variants/"),
    (63, (68,), "DEAD", "equivalence-graph",
     "7,900 generated / 5,255 unique; 100 edges, tone/vs "
     "edges 0",
     "R-TRANSCRIPTION: diff changing graph edges",
     "equivalence graph\n  (068: 7,900/5,255; 100 edges,"),
    (64, (69,), "DEAD", "png-filter-idat",
     "7,844 generated / 2,140 unique; IHDR 2048x2048 RGBA8, "
     "412 IDAT, no ancillary chunks, all filter type 2",
     "R-NEW-DATA: different container artifact from author",
     "PNG filter/IDAT\n  (069: 7,844/2,140)"),
    (65, (70,), "DEAD", "h-selector-iteration",
     "4,440 generated / 1,218 unique, hits=0 (synthesis seat "
     "family)",
     "R-OUTSIDE: selector iteration outside declared depth/"
     "rule set (depth3 entry 74)",
     "H-selector iteration (070: 4,440/1,218)"),
    # Batch 08.
    (66, (71,), "DEAD", "codepoint-deltas",
     "29,492 generated / 15,868 unique, hits=0",
     "R-TRANSCRIPTION: diff in read rows",
     "codepoint deltas (071: 29,492/15,868)"),
    (67, (72,), "SUPERSEDED", "bip322-signing-standard-z",
     "6,020 generated / 5,353 unique z, recids 0/1 only; "
     "cumulative signed dead >73k then",
     "R-SUPERSEDED: exact z recovered seat 116",
     "BIP322/\n  signing-standard z (072: 6,020 generated / "
     "5,353 unique z,"),
    (68, (73,), "DEAD", "nonrgi-rows-repair-core",
     "153 repairs, 351 transcriptions, 19,562 unique, hits=0; "
     "rows 9/52/244 core families",
     "R-TRANSCRIPTION: proven repair outside the 153",
     "non-RGI rows\n  9/52/244 repair core families (073: 153 "
     "repairs,"),
    (69, (74,), "DEAD", "coord-16bit-formula",
     "23,152 generated / 19,192 unique, hits=0",
     "R-GATE: image-channel gate fires",
     "16-bit formula coords (074:"),
    (70, (75,), "DEAD", "cldr-keywords",
     "17,222 generated, coverage 253/256 exact CLDR 47-49, "
     "rows 9/52/244 unknown, hits=0",
     "R-NEW-DATA: named CLDR version outside 47-49",
     "CLDR keywords (075: 17,222 generated, coverage\n"
     "  253/256 exact CLDR 47-49,"),
    (71, (76,), "DEAD", "modifier-position-component",
     "22,032 generated / 13,669 unique, hits=0",
     "R-TRANSCRIPTION: modifier diff in read rows",
     "modifier\n  position/component (076: 22,032/13,669)"),
    (72, (77,), "DEAD", "author-census-parameters",
     "24 posts censused then, 9,160 generated / 8,852 unique, "
     "hits=0; census later completed seat 091",
     "R-AUTHOR: new author post naming a parameter",
     "author-census parameters\n  (077: 24 posts censused, "
     "9,160/8,852)"),
    (73, (78,), "DEAD", "mean-grey-stream",
     "21,624 generated / 10,444 unique, cells 252/256, hits=0",
     "R-GATE: grey gate fires (129/139 govern)",
     "mean-grey stream (078:"),
    (74, (79,), "DEAD", "h-selector-depth3",
     "20,400 generated / 9,928 unique, depth3 capped + arm "
     "depths, hits=0",
     "R-OUTSIDE: depth/rule outside declared cap, "
     "pre-registered with cost bound",
     "H-selector depth3 capped +\n  arm depths (079: "
     "20,400/9,928)"),
    (75, (80,), "DEAD", "prefix-integral-streams",
     "7,728 generated / 7,728 unique, hits=0 (synthesis seat "
     "family)",
     "R-TRANSCRIPTION: diff in read rows",
     "prefix-integral streams (080:"),
    # Batch 09.
    (76, (81,), "INVALID", "template-ground-truth-gate",
     "templates.json ships empty, GATE invalid, generated=0, "
     "glyph_claims=0; geometry half passed 252/256; must not "
     "be cited for/against any row",
     "R-NEW-DATA: derive templates.json from pinned Twemoji/"
     "Noto set per contract, commit as data, rerun unchanged",
     "**Template ground truth gate INVALID (081):**"),
    (77, (82,), "DEAD", "seeded-rng-order",
     "43,362 order trials, best |rho|=0.2682 below 0.35 "
     "threshold (control max 0.2251/2000); scalars 10,732 "
     "generated / 10,688 unique hits=0; SEEDED_ORDER_NO_SIGNAL",
     "R-GATE: order statistic beating pre-registered "
     "threshold on new data",
     "**Seeded RNG no signal (082):**"),
    (78, (83,), "DEAD", "bbox-streams",
     "38,522 generated / 22,862 unique; structured_flag=True "
     "only from lag1_width perm p=0.0020, hits=0",
     "R-GATE: image-channel gate fires",
     "bbox corner/dimension/aspect (083: 38,522/22,862,"),
    (79, (84,), "DEAD", "h-hy-bitmask",
     "19,452 generated / 17,132 unique; H popcount 134, "
     "h_y 140, hits=0",
     "R-OUTSIDE: mask rule outside declared set",
     "H/h_y\n  bitmask + controls (084: 19,452/17,132;"),
    (80, (85,), "DEAD", "colour-channels",
     "28,832 generated / 5,377 unique; grey R=G=B on 99.47% "
     "px, sat_of_mean=0 in 249/252 cells; dead by capacity",
     "R-NONE: capacity arithmetic on this artifact; new "
     "artifact is R-NEW-DATA",
     "colour channels (085: 28,832/5,377;"),
    (81, (86,), "DEAD", "geometric-arm-pairing",
     "15,104 generated / 14,737 unique; mutual 74/126, "
     "partner_other=126/126, top delta -21; new "
     "correspondence, still hits=0",
     "R-OUTSIDE: pairing rule outside declared geometric set "
     "(arm-B closure entry 125 governs)",
     "geometric arm pairing (086: 15,104/14,737;"),
    (82, (87,), "DEAD", "unicode-normalization",
     "census changed_rows=0 all four forms, Python 3.12 "
     "tables; 2,960 generated / 2,374 unique, hits=0",
     "R-NEW-DATA: normalization table/version where rows "
     "change, named (seat 147 certificate route)",
     "Unicode normalization (087: census changed_rows=0 all"),
    (83, (88,), "SUPERSEDED", "wallet-format-z",
     "3,496 generated, 224 equivalence-skipped, 3,047 unique "
     "z, 6,094 recovery checks hits=0; cumulative >76k then",
     "R-SUPERSEDED: exact z recovered seat 116",
     "wallet-format z\n  (088: 3,496 generated, 224 "
     "equivalence-skipped, 3,047 unique z,"),
    (84, (89,), "DEAD", "angular-sector-turn",
     "34,539 generated / 20,419 unique, hits=0",
     "R-GATE: image-channel gate fires",
     "angular sector/turn (089: 34,539/20,419)"),
    (85, (90,), "DEAD", "third-position-streams",
     "3,864 generated / 2,146 unique, hits=0 (synthesis seat "
     "family; third-one referent later recovered seat 091)",
     "R-SUPERSEDED: referent is meta three step-clues, "
     "entry 114",
     "third-position streams\n  (090: 3,864/2,146)"),
    # Batch 10.
    (86, (91,), "DEAD", "quoted-context-candidates",
     "210 generated / 178 unique hits=0 k/d/c beside the "
     "recovered quoted context (third-one = meta three "
     "step-clues; c-role opened)",
     "R-SUPERSEDED: meta/c status under entries 114/113",
     "Seat candidates 210 generated / 178 unique hits=0 "
     "(k/d/c roles)."),
    (87, (92,), "DEAD", "prior-puzzle-script-transfer",
     "script unobtainable, OR-embed form verified vs prior "
     "pubkey in CI, 12,617 generated / 12,542 unique, hits=0",
     "R-NEW-DATA: prior-puzzle script obtained, or step-level "
     "map pre-registered (seat 145 route)",
     "prior-puzzle script transfer (092: script"),
    (88, (93,), "DEAD", "bitrev-gray-index-reads",
     "14,528 generated / 13,462 unique, hits=0",
     "R-TRANSCRIPTION: diff in read rows",
     "bitrev/Gray index reads (093: 14,528/13,462)"),
    (89, (94,), "DEAD", "matrix-transpose-antidiagonal",
     "21,564 generated / 18,358 unique, hits=0",
     "R-TRANSCRIPTION: diff in read rows",
     "matrix transpose/anti-diagonal (094: 21,564/18,358)"),
    (90, (95,), "DEAD", "name-alpha-rank",
     "8,904 generated / 7,885 unique; rho full -0.2074, hits=0",
     "R-GATE: name gate fires (129 governs)",
     "name alpha\n  rank (095: 8,904/7,885; rho full -0.2074)"),
    (91, (96,), "DEAD", "class-representative-glyph",
     "28,492 generated / 27,360 unique, hits=0",
     "R-TRANSCRIPTION: diff changing representatives",
     "class-representative\n  glyph (096: 28,492/27,360)"),
    (92, (97,), "DEAD", "zwj-segment-lengths",
     "12,592 generated / 7,548 unique, hits=0",
     "R-TRANSCRIPTION: ZWJ diff in read rows",
     "ZWJ segment lengths (097:"),
    (93, (98,), "DEAD", "ink-coverage",
     "18,054 generated / 12,017 unique, cells 252/256, hits=0",
     "R-GATE: image-channel gate fires",
     "ink coverage (098: 18,054/12,017, cells 252/256)"),
    (94, (99,), "DEAD", "three-artifact-combination",
     "16,324 generated / 16,324 unique, z_hits=0",
     "R-SUPERSEDED: z half moot post-116; combination forms "
     "outside declared set are R-OUTSIDE",
     "three-artifact combination (099: 16,324/16,324, "
     "z_hits=0)"),
    (95, (100,), "DEAD", "prime-modulus-residues",
     "10,304 generated / 6,704 unique, hits=0 (synthesis seat "
     "family)",
     "R-OUTSIDE: modulus/residue rule outside declared set",
     "prime-modulus residues (100: 10,304/6,704)"),
    # Batch 11.
    (96, (101,), "DEAD", "meta-steps12-reversal",
     "2,940 generated / 2,705 unique, k/d/c hits=0; steps1-2 "
     "reversal x half/rot operations",
     "R-SUPERSEDED: meta retired entry 114 (121 op set)",
     "meta steps1-2 reversal x half/rot operations"),
    (97, (102,), "DEAD", "meta-third-step-pipelines",
     "1,868 generated / 1,868 unique, k/d/c hits=0",
     "R-SUPERSEDED: meta retired entry 114",
     "meta third-step 3-step pipelines"),
    (98, (103,), "DEAD", "c-role-core",
     "9,316 generated / 8,118 unique, c/-c/c^-1/-c^-1 hits=0; "
     "dead-k families rechecked as c",
     "R-AUTHOR: Q11 yes is the only c resurrection route",
     "c-role core dead-k families"),
    (99, (104,), "DEAD", "c-role-sel9-arm-h",
     "5,959 base / 5,272 unique, expanded 15,207 unique vs R, "
     "hits=0",
     "R-AUTHOR: Q11 yes only",
     "c-role sel9/arm-A/H"),
    (100, (105,), "DEAD", "meta-extraction-parameters",
     "14,214 generated / 12,800 unique, k/d/c hits=0",
     "R-SUPERSEDED: meta retired entry 114",
     "meta\n  extraction parameters (105: 14,214/12,800, "
     "k/d/c)"),
    (101, (107,), "DEAD", "second-difference-streams",
     "74,480 generated / 14,584 unique, k/d/c hits=0",
     "R-TRANSCRIPTION: diff in read rows",
     "second-difference streams (107: 74,480/14,584, k/d/c)"),
    (102, (108,), "DEAD", "zwj-segment-head-tail",
     "14,976 generated / 14,796 unique, k/d/c hits=0",
     "R-TRANSCRIPTION: ZWJ diff in read rows",
     "ZWJ\n  segment-head/tail (108: 14,976/14,796, k/d/c)"),
    (103, (109,), "DEAD", "adjacent-edit-distance",
     "31,736 generated / 15,234 unique, k/d/c hits=0",
     "R-TRANSCRIPTION: diff changing adjacencies",
     "adjacent-row\n  edit-distance (109: 31,736/15,234, "
     "k/d/c)"),
    (104, (110,), "DEAD", "equivalence-recurrence-gap",
     "7,728 generated / 4,945 unique, k/d/c hits=0 (synthesis "
     "seat family)",
     "R-TRANSCRIPTION: diff changing recurrence gaps",
     "equivalence\n  recurrence-gap (110: 7,728/4,945, k/d/c)"),
    (105, (106,), "INVALID", "template-derivation-infeasible",
     "derivation infeasible under seat constraints (no local "
     "execution, CI stdlib/no-fetch); pinned Twemoji v17.0.3 "
     "and Noto Emoji 2.057 + rerun contract; glyph_claims=0",
     "R-NEW-DATA: templates committed as data under the "
     "shipped contract, rerun unchanged",
     "**Template gate still invalid (106):**"),
    # Batch 12.
    (106, (111,), "DEAD", "c-role-h-selector-bitmask-residue",
     "44,292 generated / 28,278 unique, c/-c/k/d all 0; "
     "c-retirement criterion component met",
     "R-AUTHOR: Q11 yes only",
     "c-role H-selector/bitmask residue (111:"),
    (107, (112,), "DEAD", "meta-letter-arm-interleavings",
     "11,496 generated / 9,105 unique k/d/c, hits=0",
     "R-SUPERSEDED: meta retired entry 114",
     "meta-letter arm interleavings (112: 11,496/9,105 k/d/c)"),
    (108, (117,), "DEAD", "grey-distinct-entropy",
     "16,632 generated / 10,436 unique, cells 252/256, hits=0",
     "R-GATE: grey gate fires (129/139 govern)",
     "grey distinct/entropy (117: 16,632/10,436, cells "
     "252/256)"),
    (109, (118,), "DEAD", "name-token-length",
     "18,054 generated / 17,636 unique, hits=0",
     "R-GATE: name gate fires (129 governs)",
     "name token-length (118: 18,054/17,636)"),
    (110, (120,), "DEAD", "cross-arm-equivalence-offset",
     "1,552 generated / 777 unique, hits=0 (synthesis seat "
     "family)",
     "R-OUTSIDE: offset rule outside declared set; arm-B "
     "closure entry 125 governs",
     "cross-arm equivalence\n  offset (120: 1,552/777)"),
    (111, (114,), "DEAD", "second-transcription-rerun",
     "same-author CSV 246/256 identical, 10 diffs incl sel9 "
     "row 171 FE0F; bounded re-run 2,804 generated / 1,122 "
     "unique hits=0; H rests on seat-002 FE0F standardisation",
     "R-TRANSCRIPTION: independent (not same-author) "
     "transcription, seat 142 route",
     "bounded re-run 2,804/1,122 hits=0."),
    (112, (119,), "INVALID", "coin-tick-census",
     "no primary detector under pre-registered rule, gate "
     "fail, attempts=0; 34-tick claim not measured as stated",
     "R-GATE: primary detector under pre-registered rule, or "
     "author input (136 governs)",
     "coin tick census: no primary detector under"),
    (113, (120,), "RETIRED", "c-role-lead",
     "c RETIRED AS LEAD (Batch 12 synthesis, actual); "
     "standard k/d/c oracle henceforth at no seat cost",
     "R-AUTHOR: Q11 yes is the only resurrection route",
     "c RETIRED AS LEAD (standard k/d/c oracle henceforth)"),
    # Batch 13.
    (114, (121,), "RETIRED", "meta-steps-exhausted",
     "declared 25-op set, triple space 15,625 + typed 6,760 = "
     "22,385 generated / 9,249 unique, k/d/c hits=0; scope "
     "declared ops/surfaces/BE/assemblies only",
     "R-OUTSIDE: operation outside the 25-op set, "
     "pre-registered; or R-AUTHOR Q10b answer",
     "**Meta RETIRED as steps-exhausted (121):** declared "
     "25-op set,"),
    (115, (124,), "CERTIFIED", "z-uniqueness",
     "5,323 generated / 5,243 unique residual variants, "
     "known_hit=1, equiv_distinct=0, new_hits=0, exactly one "
     "recovering variant within axes a-k",
     "R-NONE: within axes a-k; axis outside a-k is R-OUTSIDE "
     "and must name the axis",
     "**z-uniqueness certificate (124):** 5,323 generated / "
     "5,243 unique"),
    (116, (122,), "DEAD", "z-exploitation-algebra",
     "12,262 generated / 11,875 unique, pair_zero=0 "
     "triple_zero=0, cross-role/affine/pair/triple, hits=0",
     "R-OUTSIDE: algebra form outside declared cross-role/"
     "affine/pair/triple set",
     "z-exploitation algebra cross-role/affine/pair/"),
    (117, (123,), "DEAD", "transcription-diff-reruns",
     "38,054 generated / 9,656 unique; H keep 13 / break 4 "
     "via row 171 FE0F, hits=0",
     "R-TRANSCRIPTION: new diff rows beyond the 114 ten",
     "transcription-diff reruns (123: 38,054/9,656,"),
    (118, (126,), "DEAD", "cross-arm-class-key",
     "153/129 class-key gated pass, 1,552 generated / 1,552 "
     "unique, hits=0",
     "R-OUTSIDE: class-key form outside gated set; arm-B "
     "closure entry 125 governs",
     "cross-arm 153/129 class-key gated pass"),
    (119, (127,), "DEAD", "p1-sim-v2-elsewhere",
     "rest-of-arm-A + neighbour shifts, 2,278 generated / "
     "2,156 unique, 131,000 sim trials, hits=0",
     "R-OUTSIDE: named elsewhere location outside sim v2/v3 "
     "locations (seat 143 route)",
     "P1 sim v2 rest-of-arm-A + neighbour shifts"),
    (120, (128,), "DEAD", "second-channel-residuals",
     "9,692 generated / 6,594 unique, hits=0, closure "
     "conditional on dead list",
     "R-GATE: image/second-channel gate fires (139 governs)",
     "second-channel residuals"),
    (121, (130,), "DEAD", "exact-z-selection-algebra-130",
     "352 generated / 184 unique, hits=0 (synthesis seat "
     "family); z as full positions / fixed-arm indices",
     "R-OUTSIDE: z form outside 130/133/140 scopes, named in "
     "advance (144 gated expansion route)",
     "exact-z\n  selection/algebra (130: 352/184)"),
    (122, (129,), "RETIRED", "grey-coin-name-measurement",
     "NO_SIGNAL_CERTIFICATE, 9 channels, 24 tests, 15,992 "
     "permutation shuffles, gated=0, generated=0; measurement "
     "retired-as-data at these gates",
     "R-GATE: a channel gate fires under the certificate's "
     "own rules",
     "NO_SIGNAL_CERTIFICATE, 9 channels,"),
    # Batch 14.
    (123, (131,), "INVALID", "transcription-truth-gate",
     "template gate invalid (coverage/anchor/human-verdict "
     "gates fail; 17 pass, 5 fail), glyph_claims=0, "
     "generated=0; sel9 diff only row 171 stands",
     "R-NEW-DATA: human verdicts on the 113 sheet or "
     "templates contract executed; seat 142 independent route",
     "**Transcription truth still NOT established (131):**"),
    (124, (136,), "RETIRED", "coin-cracking-face-flavour",
     "RETIRE_AS_FLAVOUR_BOTH: rim signals no primary "
     "detector, coin gate fail, coin_generated=0; cracking-"
     "face forms 556 generated / 394 unique hits=0; pointer "
     "readings not retired",
     "R-AUTHOR: author input or new named signal (ANALYSIS "
     "wording)",
     "**Coin + cracking face RETIRE_AS_FLAVOUR_BOTH (136):**"),
    (125, (137,), "CERTIFIED", "arm-b-correspondence-closure",
     "residuals 15,222 generated / 11,510 unique hits=0; no "
     "named bounded arm correspondence remains (tested-dead, "
     "run here, retired, blocked, or unbounded); P5 falsifier "
     "discharged",
     "R-OUTSIDE: a named bounded arm correspondence not in "
     "the certificate's census",
     "**Arm-B correspondence closure (137):** residuals "
     "15,222"),
    (126, (132,), "DEAD", "p1-sim-v3-elsewhere",
     "rest windows/fold/stride/segment/shifts, 2,428 "
     "generated / 2,424 unique, exact-z construction orders "
     "simulated, hits=0",
     "R-OUTSIDE: named elsewhere location outside sim v2/v3 "
     "(seat 143 route)",
     "P1 sim v3 rest windows/fold/stride/segment/"),
    (127, (133,), "DEAD", "exact-z-selection-expansion",
     "1,136 generated / 698 unique, hits=0; z-selection lane "
     "closes with seat 130 (joint arm-bit form entry 130)",
     "R-OUTSIDE: z form outside 130/133/140 scopes, named",
     "exact-z selection expansion (133: 1,136/698"),
    (128, (134,), "DEAD", "alternate-transcription-core-rerun",
     "1,294 generated / 1,126 unique, author sel9 body 31 "
     "bytes not H, hits=0",
     "R-TRANSCRIPTION: independent transcription (142 route)",
     "alternate-transcription core rerun\n  (134: 1,294/1,126,"),
    (129, (138,), "DEAD", "construction-order-algebra",
     "12,312 equations, 12,338 generated / 10,794 unique, "
     "hits=0, exact-z construction orders",
     "R-OUTSIDE: construction order/equation form outside "
     "declared set",
     "construction-order algebra (138: 12,312 equations,"),
    (130, (140,), "DEAD", "joint-arm-bit-z-selection",
     "224 generated / 112 unique, hits=0 (synthesis seat "
     "family); z byte split arm + within-arm index, declared "
     "scopes/picks/orders only",
     "R-OUTSIDE: H-body/r joint scopes or z joint class-id "
     "picks (seat 144 gated route)",
     "joint arm-bit z selection\n  (140: 224/112)"),
    (131, (139,), "CERTIFIED", "image-channel-no-gate",
     "assignment v2 STABLE, covered 252/256, 6 channels "
     "gated=0, NO_GATE_CERTIFICATE, generated=0",
     "R-GATE: a channel gate fires under v2 assignment rules",
     "image-channel assignment v2 STABLE,"),
    # Batch 15 (entries 132-141; seat 141 is the author-pack
    # go/no-go, NON_DEAD_SEATS, generated=0, NOT posted).
    (132, (142,), "INVALID", "independent-transcription-gate",
     "contract + diff engine executable, artifact absent, "
     "gates 3 pass/8 fail, transcription_truth="
     "NOT_ESTABLISHED, generated=0; no evidence either way "
     "on transcription truth (extends entry 123)",
     "R-NEW-DATA: the independent-transcription artifact "
     "arrives, then the unchanged contract + diff engine; "
     "a diff in read rows then fires R-TRANSCRIPTION for "
     "the 37 conditional families",
     "**Independent transcription gate invalid (142):** "
     "contract + diff engine executable, artifact absent, "
     "gates 3 pass/8 fail, transcription_truth="
     "NOT_ESTABLISHED, generated=0."),
    (133, (143,), "CERTIFIED", "p1-elsewhere-exhaustion",
     "19 named elsewhere rows, 6 run residuals 11,670 "
     "generated / 9,620 unique hits=0, 13 certified; "
     "elsewhere survives only unnamed, author Q7, or "
     "transcription diff",
     "R-OUTSIDE: a named elsewhere location outside the 19 "
     "rows, pre-registered; or R-AUTHOR Q7 answer naming "
     "the location; or R-TRANSCRIPTION diff",
     "**P1 elsewhere exhaustion (143):** 19 named rows, 6 "
     "run residuals 11,670/9,620 hits=0, 13 certified; "
     "elsewhere survives only unnamed, author Q7, or "
     "transcription diff."),
    (134, (144,), "DEAD", "joint-arm-bit-expansion",
     "704 generated / 352 unique, hits=0; gated expansion "
     "of entry 130 (seat 140 joint arm-bit z selection) "
     "into the forms seat 140 named in advance",
     "R-OUTSIDE: joint form outside 130/144 scopes, named "
     "in advance; z-selection lane otherwise closed",
     "joint arm-bit expansion (144: 704/352)"),
    (135, (145,), "DEAD", "prior-puzzle-transfer-v2",
     "text/z flanks 7,761 generated / 7,629 unique, "
     "hits=0; lane retires absent script retrieval",
     "R-NEW-DATA: author construction script retrieved; "
     "absent that the lane stays retired",
     "prior-puzzle transfer v2 text/z flanks (145: "
     "7,761/7,629, lane retires absent script retrieval)"),
    (136, (146,), "DEAD", "complement-checkpoint-oracle",
     "151 candidates, on-curve 151/295 vs 147.5 expected "
     "null, 2,414 unique scalars, hits=0; no second "
     "checkpoint in the complement forms tested",
     "R-OUTSIDE: 9-row subset rule outside the tested "
     "complement forms, pre-registered (seat 154 gated "
     "certificate route); on-curve excess alone is not a "
     "gate firing (151 vs 147.5 null)",
     "complement checkpoint oracle (146: 151 candidates, "
     "on-curve 151/295 vs 147.5 expected null, 2,414 "
     "unique scalars)"),
    (137, (147,), "DEAD", "tone-vs-gender-equivalence-form",
     "5,232 generated / 3,432 unique, hits=0, "
     "distinct=163 under the tone_vs_gender relation",
     "R-OUTSIDE: equivalence relation outside "
     "tone_vs_gender, governed by entry 138 sensitivity "
     "registry rules R1-R4",
     "tone_vs_gender equivalence form (147: 5,232/3,432; "
     "distinct=163)"),
    (138, (147,), "CERTIFIED",
     "equivalence-sensitivity-registry",
     "19 families with revival rules R1-R4 under alternate "
     "equivalence relations; certificate, generated=0 "
     "for the registry itself",
     "R-GATE: a rule R1-R4 fires for a named family "
     "(certified alternate relation + named scope), then "
     "rerun that family only, pre-registered (seat 156 "
     "route)",
     "equivalence sensitivity registry 19 families "
     "revival rules R1-R4 (147)"),
    (139, (148,), "CERTIFIED", "flavour-final-certificate",
     "flavour final, strict no-useless FALSIFIED by 2/15, "
     "unassigned_strict 0/15, generated=0; closes entry "
     "124 conditionality (discrepancy X10 spent)",
     "R-AUTHOR: author input naming a coin/cracking-face "
     "signal, or a new named signal gate; grinding stays "
     "out of bounds",
     "flavour final, strict no-useless FALSIFIED by 2/15, "
     "unassigned_strict 0/15 (148, generated=0)"),
    (140, (149,), "CERTIFIED", "dead-list-registry-v1",
     "131 entries through Batch 14, 1,226 checks, "
     "discrepancies X1-X11 pinned not fixed, generated=0",
     "R-SUPERSEDED: this seat 159 registry v2 (141 "
     "entries through Batch 15); v1 scope discipline "
     "carries forward unchanged",
     "dead-list registry 131 entries, 1,226 checks, "
     "discrepancies X1-X11 pinned not fixed (149, "
     "generated=0)"),
    (141, (150,), "DEAD", "known-quantity-permutations",
     "faro-shuffle + bit-matrix-transpose permutations of "
     "exact z, r, H body, target Q x, 120 generated / 88 "
     "unique, hits=0 (synthesis seat family, as entries "
     "121/130); transcription-free",
     "R-OUTSIDE: only the expansion forms seat 150 named "
     "in advance (H y, Q y, s zero-padded, hash160 "
     "zero-extended; seat 155 route), pre-registered",
     "known-quantity faro/bit-transpose permutations "
     "(150: 120/88)"),
]

# Seats with no dead family in ANALYSIS, with reason. Every
# seat 001-150 is in REGISTRY or here (asserted).
NON_DEAD_SEATS = {
    2: "transcription census (proven input)",
    3: "inside-out point reproduced (proven)",
    7: "PGP hint decrypted (proven)",
    20: "construction fingerprint (proven; candidate family "
        "is seat 030 entry 24)",
    113: "human adjudication sheet, generated=0",
    115: "author pack v2, generated=0, not posted",
    116: "exact signed text recovered (proven, z hit not key)",
    125: "author pack decision, generated=0, not posted",
    135: "author short pack, generated=0, not posted",
    141: "author pack GO_POST_SHORT, 5 questions "
         "Q10b/Q11/Q7/Q5/Q9, draft only, NOT posted, "
         "generated=0",
}

# Known ANALYSIS discrepancies, pinned by exact needle. This
# seat reports them; it does not edit ANALYSIS.md. If a pin
# stops matching, ANALYSIS changed and the registry must be
# re-audited before CI goes green again.
DISCREPANCIES = [
    ("X1", "**Not yet",
     "Proven section still says exact signed bytes NOT "
     "reproduced (8,192 variants); superseded by seat 116 "
     "exact recovery + seat 124 uniqueness, no forward "
     "pointer in that bullet"),
    ("X2", "1. Exact signed-text bytes (which LF layout "
           "recovers the pubkey in CI)?",
     "Open-questions list is stale: Q1/Q2/Q3/Q6 answered or "
     "transformed by seats 003/007/116/124, list unmarked"),
    ("X3", "Meta-clue `gvonys fhelucrM kbZ`; \"This is a "
           "hint.\" as a hint; cracking-face",
     "Leads section stale: meta retired (121), c retired "
     "(120), coin/cracking-face flavour-certified (136), "
     "leads unmarked"),
    ("X4", "Seats 001/004/005/008/009/010 oracle-checked "
           "their structured candidate",
     "Batch 01 closure bundles six seats' families without "
     "naming them; registry entry 5 scope cannot be made "
     "exact from ANALYSIS alone (seat FINDINGS govern)"),
    ("X5", "Repair assemblies 279 generated / 326 unique",
     "count/unit anomaly: unique exceeds generated, "
     "impossible if unique is a subset; units must differ "
     "or a number is wrong (seat 042)"),
    ("X6", "no independent second transcription",
     "seat 062 directory is named second-transcription but "
     "ANALYSIS closure is alternate reading orders + no "
     "independent second transcription obtainable; name "
     "overclaims the content"),
    ("X7", "**Meta-clue CLOSED AS BAIT (019):**",
     "Batch 02 bullet still reads CLOSED AS BAIT with no "
     "forward pointer; reopened seat 091, retired seat 121 "
     "(registry entry 14 SUPERSEDED)"),
    ("X8", "not 6-7-3/16 as seats 008/019 prose stated",
     "seats 008/019 prose phrase shape 6-7-3/16 was wrong "
     "(code used the real string); trigram/anagram "
     "arithmetic in those seats needs re-reading at 6-8-3/17"),
    ("X9", "k-stream windows dead (013+014+017+018)",
     "seat 018 carries two closures (equivalence streams "
     "entry 10 and 129-class entry 13); seat-counting by "
     "closure bullet double-counts it"),
    ("X10", "flavour-certified conditional on 136 actual",
     "Batch 14 synthesis still says conditional on 136 "
     "actual although 136 closed actual in the same batch; "
     "conditional wording stale"),
    ("X11", "## Dead (do not re-run)",
     "the Dead section lists only 3 pre-batch items; the "
     "~130 batch dead families live only in batch bullets, "
     "which is the scope-creep risk this registry closes"),
    ("X12", "tone_vs_gender equivalence form (147:",
     "seat 147 carries two closures in two Batch 15 "
     "bullets (dead form entry 137, sensitivity registry "
     "entry 138); counting closures by bullet "
     "double-counts it, as X9 for seat 018"),
    ("X13", "~27,901 generated / ~23,535 unique",
     "Batch 15 headline counts are approximate (~) unlike "
     "earlier exact headlines, and seat 146 subset trials "
     "11,049 + controls 4,000 are stated separate; batch "
     "totals cannot be summed exactly from ANALYSIS"),
    ("X14", "known-quantity faro/bit-transpose "
     "permutations (150: 120/88)",
     "synthesis seat 150 carries its dead family inside "
     "the Batch 15 dead bullet, not its synthesis bullet "
     "(X9 pattern again); registry records it as entry "
     "141 under seat 150"),
]

# Reverse map: every ANALYSIS bullet -> class + registry ids
# (or named non-dead reason). Key = (section, bullet prefix).
# Prefix is the exact start of the bullet text after "- ".
BULLET_MAP = [
    ("Proven", "Signature header 39", "PROVEN", (),
     "signature shape anchor"),
    ("Proven", "Community claim:", "STALE", (),
     "discrepancy X1: not-reproduced wording superseded "
     "by 116/124"),
    ("Proven", "ECDSA:", "PROVEN", (), "algebra identity"),
    ("Proven", "Backward construction is forced:", "PROVEN",
     (), "construction-order forcing; refined seat 138"),
    ("Batch 01", "**Inside-out point REPRODUCED", "PROVEN",
     (), "seat 003 proven point H"),
    ("Batch 01", "**PGP hint DECRYPTED", "PROVEN", (),
     "seat 007 proven plaintext"),
    ("Batch 01", "**Construction order", "PROVEN", (),
     "seats 001+010 algebra"),
    ("Batch 01", "**Transcription census", "FACT", (),
     "seats 002+005 census"),
    ("Batch 01", "**Negatives:**", "DEAD", (4, 5), ""),
    ("Leads", "9 significant", "STALE", (),
     "proven seat 003; role assigned checkpoint"),
    ("Leads", "256 emojis = 256 byte values", "STALE", (),
     "arm structure assigned; closure entry 125"),
    ("Leads", "Phyllotaxis:", "STALE", (),
     "geometry proven seat 016; channels dead entries "
     "58/69/84"),
    ("Leads", "\U0001f500\U0001f504", "STALE", (),
     "shuffle/rotate pointer-process post-121 (seat 140)"),
    ("Leads", "Skin-tone / gender / modifier stripping",
     "STALE", (), "equivalence families dead entries "
     "10/48/63/82/104"),
    ("Leads", "Meta-clue `gvonys fhelucrM kbZ`;", "STALE",
     (), "discrepancy X3"),
    ("Dead", "Kangaroo / interval DLP", "DEAD", (1,), ""),
    ("Dead", "Missing-char guesses", "DEAD", (2,), ""),
    ("Dead", "Treating the PGP plaintext", "DEAD", (3,), ""),
    ("Batch 02", "**Key hits: 0** across ~140k", "KEY", (),
     "batch headline hits=0"),
    ("Batch 02", "**Signed bytes still not recovered",
     "DEAD", (6,), ""),
    ("Batch 02", "**k-stream windows dead", "DEAD",
     (7, 8, 9, 10), ""),
    ("Batch 02", "**H role: no small relation", "DEAD",
     (11,), ""),
    ("Batch 02", "**Geometry proven, tone-grey dead",
     "MIXED", (12,), "geometry proven in same bullet"),
    ("Batch 02", "**129-class pow2+1 dead", "DEAD", (13,),
     ""),
    ("Batch 02", "**Meta-clue CLOSED AS BAIT", "DEAD",
     (14,), ""),
    ("Batch 02", "**Construction fingerprint", "PROVEN",
     (), "seat 020 fingerprint"),
    ("Batch 03", "**Key hits: 0** across ~97k", "KEY", (),
     "batch headline hits=0"),
    ("Batch 03", "**Sel9/arm-A/strided/s-permutation",
     "DEAD", (15, 16, 17, 18, 19), ""),
    ("Batch 03", "**Word-level z dead", "DEAD", (20,), ""),
    ("Batch 03", "**Filler checksum refuted", "DEAD",
     (21,), ""),
    ("Batch 03", "**Tone histograms dead", "DEAD", (22,),
     ""),
    ("Batch 03", "**Glyph shape re-ID pipeline invalid",
     "DEAD", (23,), ""),
    ("Batch 03", "**Arm-A sampling fingerprint", "MIXED",
     (24,), "fingerprint strengthened in same bullet"),
    ("Batch 04", "**Key hits: 0.** Still UNSOLVED. "
     "Headline", "KEY", (), "batch headline hits=0"),
    ("Batch 04", "**PNG residual dead", "DEAD", (25,), ""),
    ("Batch 04", "**Mirror point: no relation", "DEAD",
     (26,), ""),
    ("Batch 04", "**Second-channel d/z dead", "DEAD",
     (27,), ""),
    ("Batch 04", "**Walk exhaustive dead", "DEAD", (28,),
     ""),
    ("Batch 04", "**Canonicalization/repair rerun dead",
     "DEAD", (29,), ""),
    ("Batch 04", "**Toolchain/font gate no_signal",
     "DEAD", (30,), ""),
    ("Batch 04", "**Length/gap (037)", "DEAD",
     (31, 32, 33), ""),
    ("Batch 04", "**Role audit (040):**", "DEAD", (34, 35),
     ""),
    ("Batch 05", "**Key hits: 0.** Still UNSOLVED. "
     "Scalar/variant", "KEY", (), "batch headline hits=0"),
    ("Batch 05", "**SMF/forum z dead", "DEAD", (36,), ""),
    ("Batch 05", "**Ground truth census", "DEAD", (37,),
     ""),
    ("Batch 05", "**Pair bits (043)", "DEAD",
     (38, 39, 40, 41, 42, 43), ""),
    ("Batch 05", "**MITM error-tolerant dead", "DEAD",
     (44,), ""),
    ("Batch 05", "**Author corpus (049):**", "DEAD", (45,),
     ""),
    ("Batch 05", "**Synthesis (050):**", "SYNTH", (),
     "ranking + author pack draft, not posted"),
    ("Batch 06", "**Key hits: 0.** Still UNSOLVED. ~84k",
     "KEY", (), "batch headline hits=0"),
    ("Batch 06", "**Dead families:** H y-coordinate",
     "DEAD", (46, 47, 48, 49, 50, 51, 52, 53, 54), ""),
    ("Batch 06", "**Transcription adjudication", "MIXED",
     (55,), "census facts in same bullet"),
    ("Batch 06", "**Synthesis (060):**", "SYNTH", (),
     "ranking; seat family entry 54 in dead bullet"),
    ("Batch 07", "**Key hits: 0.** Still UNSOLVED. 85,539",
     "KEY", (), "batch headline hits=0"),
    ("Batch 07", "**Dead families:** exact Age/CLDR",
     "DEAD", (56, 57, 58, 59, 60, 61, 62, 63, 64, 65), ""),
    ("Batch 07", "**Transcription facts:**", "FACT", (),
     "no second transcription then; rows 9/52/244 non-RGI"),
    ("Batch 07", "**PNG facts:**", "FACT", (),
     "container facts; channel entry 64"),
    ("Batch 07", "**Synthesis (070,", "SYNTH", (),
     "ranking; seat family entry 65 in dead bullet"),
    ("Batch 08", "**Key hits: 0.** Still UNSOLVED. "
     "367,406", "KEY", (), "batch headline hits=0"),
    ("Batch 08", "**Dead families:** codepoint deltas",
     "DEAD", (66, 67, 68, 69, 70, 71, 72, 73, 74, 75), ""),
    ("Batch 08", "**New author statement", "FACT", (),
     "third-one statement; referent recovered seat 091"),
    ("Batch 08", "**Synthesis (080):**", "SYNTH", (),
     "ranking; seat family entry 75 in dead bullet"),
    ("Batch 09", "**Key hits: 0.** Still UNSOLVED. "
     "157,501", "KEY", (), "batch headline hits=0"),
    ("Batch 09", "**Template ground truth gate INVALID",
     "DEAD", (76,), ""),
    ("Batch 09", "**Seeded RNG no signal", "DEAD", (77,),
     ""),
    ("Batch 09", "**Dead families:** bbox", "DEAD",
     (78, 79, 80, 81, 82, 83, 84, 85), ""),
    ("Batch 09", "**Synthesis (090):**", "SYNTH", (),
     "ranking; seat family entry 85 in dead bullet"),
    ("Batch 10", "**Key hits: 0.** Still UNSOLVED. "
     "143,589", "KEY", (), "batch headline hits=0"),
    ("Batch 10", "**Quoted context RECOVERED", "MIXED",
     (86,), "context recovery proven in same bullet"),
    ("Batch 10", "**Dead families:** prior-puzzle", "DEAD",
     (87, 88, 89, 90, 91, 92, 93, 94, 95), ""),
    ("Batch 10", "**Synthesis (100):**", "SYNTH", (),
     "ranking pre-dates seat 091 leads"),
    ("Batch 11", "**Key hits: 0.** Still UNSOLVED. "
     "163,217", "KEY", (), "batch headline hits=0"),
    ("Batch 11", "**Phrase shape corrected:**", "FACT", (),
     "6-8-3/17 correction; discrepancy X8"),
    ("Batch 11", "**Dead families:** meta steps1-2",
     "DEAD", (96, 97, 98, 99, 100, 101, 102, 103, 104), ""),
    ("Batch 11", "**Template gate still invalid", "DEAD",
     (105,), ""),
    ("Batch 11", "**Synthesis (110):**", "SYNTH", (),
     "verdict criteria pre-registered"),
    ("Batch 12", "**Key hits: 0. Still UNSOLVED**", "KEY",
     (), "batch headline hits=0, proven sub-result follows"),
    ("Batch 12", "**EXACT SIGNED TEXT RECOVERED",
     "PROVEN", (), "seat 116 exact z, z hit not key"),
    ("Batch 12", "**Second transcription obtained",
     "MIXED", (111,), "transcription obtained in same "
     "bullet"),
    ("Batch 12", "**Dead families:** c-role H-selector",
     "DEAD", (106, 107, 108, 109, 110), ""),
    ("Batch 12", "**Measurement/pack seats:**", "MIXED",
     (112,), "113 sheet + 115 pack generated=0 same bullet"),
    ("Batch 12", "**Synthesis (120,", "MIXED", (113,),
     "meta continue one seat; ranking"),
    ("Batch 13", "**Key hits: 0. Still UNSOLVED.** 91,898",
     "KEY", (), "batch headline hits=0"),
    ("Batch 13", "**Meta RETIRED as steps-exhausted",
     "DEAD", (114,), ""),
    ("Batch 13", "**z-uniqueness certificate", "DEAD",
     (115,), ""),
    ("Batch 13", "**Dead families:** z-exploitation",
     "DEAD", (116, 117, 118, 119, 120, 121), ""),
    ("Batch 13", "**Signal gates (129):**", "DEAD",
     (122,), ""),
    ("Batch 13", "**Author pack (125):**", "PACK", (),
     "generated=0, not posted"),
    ("Batch 13", "**Synthesis (130):**", "SYNTH", (),
     "2/15 unassigned; ranking"),
    ("Batch 14", "**Key hits: 0. Still UNSOLVED.** 33,198",
     "KEY", (), "batch headline hits=0"),
    ("Batch 14", "**Transcription truth still NOT",
     "DEAD", (123,), ""),
    ("Batch 14", "**Coin + cracking face", "DEAD", (124,),
     ""),
    ("Batch 14", "**Arm-B correspondence closure",
     "DEAD", (125,), ""),
    ("Batch 14", "**Dead families:** P1 sim v3", "DEAD",
     (126, 127, 128, 129, 130), ""),
    ("Batch 14", "**Gated/pack seats:**", "MIXED", (131,),
     "135 short pack generated=0 same bullet"),
    ("Batch 14", "**Synthesis (140):**", "SYNTH", (),
     "Batch 15 ranking; discrepancy X10"),
    ("Batch 15", "**Key hits: 0. Still UNSOLVED.** ~27,901",
     "KEY", (), "batch headline hits=0; discrepancy X13"),
    ("Batch 15", "**Author pack GO (141):**", "PACK", (),
     "GO_POST_SHORT, draft only, NOT posted, generated=0"),
    ("Batch 15", "**Independent transcription gate invalid",
     "DEAD", (132,), ""),
    ("Batch 15", "**P1 elsewhere exhaustion (143):**",
     "DEAD", (133,), ""),
    ("Batch 15", "**Dead families:** joint arm-bit "
     "expansion", "DEAD", (134, 135, 136, 137, 141), ""),
    ("Batch 15", "**Certificates:**", "DEAD",
     (138, 139, 140), ""),
    ("Batch 15", "**Synthesis (150):**", "SYNTH", (),
     "P1 > P6-d, P5 collapsed, park NOT triggered, "
     "Batch 16 ranking; seat family entry 141 in dead "
     "bullet (X14)"),
]

# Revival-gate re-audit at Batch 15 actuals: one row per
# revival code. fired=False means no family under that code
# may be re-run on Batch 15 evidence. R-OUTSIDE is the one
# exercised route: seats 144/150 ran forms named in advance
# outside prior scopes (entries 130/--), died, and are now
# registered as entries 134/141 -- legitimate exercise, not
# a revival of a dead family. R-SUPERSEDED fired only for
# registry v1 itself (entry 140 -> this v2). Evidence needle
# is whitespace-normalized in scoped ANALYSIS.md.
REVIVAL_AUDIT = [
    ("R-TRANSCRIPTION", False,
     "transcription_truth=NOT_ESTABLISHED",
     "142 gate invalid, artifact absent; no transcription "
     "diff exists, so none of the 37 conditional families "
     "revives"),
    ("R-AUTHOR", False,
     "draft only, NOT posted",
     "141 GO_POST_SHORT but pack NOT posted; no author "
     "answer, no R-AUTHOR family revives (Q7/Q9/Q10b/Q11 "
     "all unspent)"),
    ("R-GATE", False,
     "on-curve 151/295 vs 147.5 expected null",
     "no signal gate fired in Batch 15: 146 on-curve "
     "count is null-consistent, 147/148/149 are "
     "certificates, grey/coin/name/image gates (129/139) "
     "unchanged"),
    ("R-NEW-DATA", False,
     "artifact absent",
     "142 artifact absent and 145 script not retrieved "
     "(lane retires absent retrieval); no named missing "
     "artifact arrived"),
    ("R-OUTSIDE", True,
     "joint arm-bit expansion (144: 704/352)",
     "exercised legitimately: 144 (entry 134) and 150 "
     "(entry 141) ran pre-registered forms outside prior "
     "scopes, hits=0, now registered; no dead family was "
     "re-gridded"),
    ("R-SUPERSEDED", True,
     "dead-list registry 131 entries",
     "fired only for registry v1 (entry 140), superseded "
     "by this v2; no dead family superseded in Batch 15"),
    ("R-NONE", False,
     "flavour final, strict no-useless FALSIFIED by 2/15",
     "nothing settled by denial/arithmetic changed; 148 "
     "finalizes flavour (entry 139) without reviving "
     "coin/cracking-face grinding"),
]


H_BODY = bytes.fromhex(
    "1dffd7ff0d400f0afcc3fdcefc0d400"
    "f0da10f3a390f77ff0d400f68fe0d080f")

CHECKS = [0]


def check(cond, msg):
    CHECKS[0] += 1
    assert cond, msg


def norm(text):
    return " ".join(text.split())


def read_text(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return f.read()


def anchors():
    header, r_real, s_real = oracle.decode_signature()
    s_bytes = list(s_real.to_bytes(9, "big"))
    check(header == 39, header)
    check(bytes(s_bytes).hex() == "5b890b292ba1abd9b1", s_bytes)
    check(all(b % 2 == 1 for b in s_bytes), "s bytes all odd")
    check(sorted(s_bytes) == [11, 41, 43, 91, 137, 161, 171,
                              177, 217], "sel9")
    check(0 not in H_BODY, "H no zero byte")
    h_point = oracle.decompress(bytes([3]) + H_BODY)
    check(oracle.compress(h_point) == bytes([3]) + H_BODY,
          "H on curve")
    check(r_real > 0, "r nonzero")
    print("anchor_ok=True header=39 sel9=11,41,43,91,137,161,"
          "171,177,217 H_on_curve=True")


def parse_bullets(analysis):
    bullets = []
    section = None
    for line in analysis.split("\n"):
        if line.startswith("## "):
            head = line[3:]
            if head.startswith("Batch "):
                section = " ".join(head.split(" ")[:2])
            else:
                section = head.split(" ")[0]
        elif line.startswith("- "):
            check(section is not None, line)
            bullets.append((section, line[2:]))
    return bullets


def main():
    started = time.time()
    anchors()
    analysis = read_text("ANALYSIS.md")
    # Scope explicitly through Batch 15: appending a Batch 16
    # results section must not change any count asserted here.
    scoped = analysis.split("## Batch 16 results")[0]
    scoped_norm = norm(scoped)
    check("## Batch 15 results" in scoped,
          "Batch 15 section in scope")

    # Registry shape + forward needle assertion
    # (whitespace-normalized on both sides).
    check(len(REGISTRY) == 141, len(REGISTRY))
    ids = [e[0] for e in REGISTRY]
    check(ids == list(range(1, 142)), "ids sequential 1..141")
    needles = [norm(e[6]) for e in REGISTRY]
    check(len(set(needles)) == len(needles), "needles unique")
    status_hist = {}
    revival_hist = {}
    for eid, seats, status, family, scope, revival, needle \
            in REGISTRY:
        check(status in STATUSES, (eid, status))
        check(family and scope and revival, eid)
        code = revival.split(":")[0]
        check(code in REVIVAL, (eid, code))
        check(list(seats) == sorted(set(seats)), (eid, seats))
        check(all(1 <= s <= 150 for s in seats), (eid, seats))
        check(norm(needle) in scoped_norm, (eid, needle))
        status_hist[status] = status_hist.get(status, 0) + 1
        revival_hist[code] = revival_hist.get(code, 0) + 1
    print("registry_entries=%d needles_asserted=%d"
          % (len(REGISTRY), len(needles)))
    for status in STATUSES:
        print("status_%s=%d" % (status, status_hist.get(
            status, 0)))
    for code in sorted(REVIVAL):
        print("revival_%s=%d" % (code, revival_hist.get(
            code, 0)))

    # Reverse: every scoped ANALYSIS bullet mapped exactly
    # once, every registry id claimed exactly once. Scope is
    # through Batch 15 (see scoped split above); Batch 16
    # bullets, when appended, are registry-v3 territory and
    # are excluded here by construction, not by count luck.
    bullets = parse_bullets(scoped)
    check(len(bullets) == 103, len(bullets))
    check(len(BULLET_MAP) == 103, len(BULLET_MAP))
    matched = [0] * len(bullets)
    claimed = []
    for section, prefix, klass, entry_ids, reason \
            in BULLET_MAP:
        hits = [i for i, (sec, text) in enumerate(bullets)
                if sec == section and text.startswith(prefix)]
        check(len(hits) == 1, (section, prefix, hits))
        matched[hits[0]] += 1
        if entry_ids:
            claimed.extend(entry_ids)
        else:
            check(bool(reason), (section, prefix))
        if klass == "DEAD":
            check(bool(entry_ids), (section, prefix))
    check(all(m == 1 for m in matched),
          "every bullet mapped exactly once")
    check(sorted(claimed) == ids,
          "every registry id claimed exactly once")
    print("analysis_bullets=%d bullet_map_rows=%d "
          "unmapped_bullets=0 unclaimed_entries=0"
          % (len(bullets), len(BULLET_MAP)))

    # Seat coverage 001-150 + experiment dirs on disk.
    registry_seats = set()
    for entry in REGISTRY:
        registry_seats.update(entry[1])
    check(not (registry_seats & set(NON_DEAD_SEATS)),
          "non-dead seats disjoint from registry seats")
    check(registry_seats | set(NON_DEAD_SEATS)
          == set(range(1, 151)), "seat coverage 1..150")
    exp_dirs = os.listdir(os.path.join(ROOT, "experiments"))
    for seat in sorted(registry_seats):
        prefix = "%03d-" % seat
        check(any(d.startswith(prefix) for d in exp_dirs),
              prefix)
    print("seats_covered=150 registry_seats=%d "
          "non_dead_seats=%d"
          % (len(registry_seats), len(NON_DEAD_SEATS)))

    # Pinned discrepancies: reported, ANALYSIS not edited.
    check(len(DISCREPANCIES) == 14, len(DISCREPANCIES))
    for xid, needle, _desc in DISCREPANCIES:
        check(norm(needle) in scoped_norm, (xid, needle))
        print("discrepancy=%s pinned=True" % xid)
    # X6 second half: the misnamed directory itself.
    check(os.path.isdir(os.path.join(
        ROOT, "experiments", "062-second-transcription")),
        "062 dir name")

    # Exact histograms (141 entries; Batch 15 added DEAD 5,
    # INVALID 1, CERTIFIED 4 over seat 149 v1).
    check(status_hist == {"DEAD": 109, "SUPERSEDED": 8,
                          "INVALID": 8, "REFUTED": 5,
                          "RETIRED": 4, "CERTIFIED": 7},
          status_hist)
    check(revival_hist == {"R-TRANSCRIPTION": 37,
                           "R-OUTSIDE": 35, "R-GATE": 22,
                           "R-SUPERSEDED": 19,
                           "R-NEW-DATA": 14, "R-AUTHOR": 8,
                           "R-NONE": 6}, revival_hist)

    # Revival-gate re-audit: every code exactly once, fired
    # flag pinned, evidence needle in scoped ANALYSIS.
    check(len(REVIVAL_AUDIT) == len(REVIVAL), REVIVAL_AUDIT)
    check(sorted(row[0] for row in REVIVAL_AUDIT)
          == sorted(REVIVAL), "audit covers every code")
    fired = []
    for code, did_fire, evidence, _note in REVIVAL_AUDIT:
        check(norm(evidence) in scoped_norm, (code, evidence))
        if did_fire:
            fired.append(code)
        print("revival_audit=%s fired=%s" % (code, did_fire))
    check(sorted(fired) == ["R-OUTSIDE", "R-SUPERSEDED"],
          fired)
    print("revival_gates_fired=0 exercised=R-OUTSIDE,"
          "R-SUPERSEDED(registry-v1-only)")

    print("generated=0 hits=0 registry_checks=%d "
          "(units: needle/bullet/seat/discrepancy checks, "
          "not scalar attempts) elapsed=%.2fs"
          % (CHECKS[0], time.time() - started))
    print("hits=0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
