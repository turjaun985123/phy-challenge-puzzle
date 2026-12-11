#!/usr/bin/env python3
"""Seat 110 synthesis + Batch 12 ranking (Batch 11).

Batches 01-10 are closed negative in ANALYSIS.md (hits=0; Batch 10
CI 48869482104 green, head 25e4eee, 143,589 generated / 122,378
unique). Batch 10 changed the board in two ways that postdate seat
100's Batch 11 ranking and pre-empt it. First, seat 091 recovered
the quoted context of msg67146555 via the SMF wap2 view: "The
third one helps as well" answers KarTonP's "This phrase provides
two clues right away" about the meta-clue, so the meta-clue phrase
provides three step-clues; seat 019's close-as-bait verdict reopens
on its own stated condition. Second, seat 091 recovered the context
of "This is a hint." (2026-09-23): it immediately follows detechs'
c-ratio post (c = d/k, test c*R == Q), so c is a candidate encoded
role no earlier seat tested; every dead family is dead as k and as
d, not as c. Batch 11 seats 101-109 are parallel work NOT in this
tree at HEAD d2e857e, on these named lanes: meta-clue step
enumeration, third-step identification, c-role re-run of core
streams, c-role re-run of sel9 streams, meta-clue parameter
streams, template data derivation, second-difference streams,
concatenated ZWJ segment-head stream, adjacent-row edit-distance
stream. Every synthesis statement here is conditional on those
lanes closing negative; any live lead from them -- above all a
meta-clue step identification or a c-role hit -- pre-empts this
pack and the Batch 12 ranking. Lane titles are as briefed; if a
parallel seat's actual lane differs, the conditional statements
attach to the lane as named, not to the seat number.

This seat also tests one new bounded family not in the dead list:
equivalence recurrence-gap streams. Per row, the distance back to
the previous row equivalent under a named key (tone-stripped
codepoint tuple; first codepoint; gender-neutral stripped tuple),
sentinel 0 or 255 at first occurrence, over full / reversed /
arm-A / arm-B orders, every 32-byte window big- and little-endian.
Why it survives the ANALYSIS dead list: seat 053 read novelty bits
(first occurrence or not), seat 057 first/last occurrence positions
and class representatives, seat 056 class sizes, seat 018
class-id streams, seat 043 A/B pair relation bits, seat 071 value
deltas, seat 037 length/gap of assemblies and seat 039 sorted-set
gaps -- none read the gap to the previous equivalent row itself as
the stream. The signed text says the network "spacestamps
information by carefully measuring it" into "phylo-based
proof-of-equivalence": spacing between equivalent emojis is the
literal quantity that phrase names. It does not overlap the
101-109 lanes: second differences are value arithmetic, edit
distance is neighbour-sequence distance, ZWJ heads are segment
content, and the meta/c lanes use other artifacts or other
candidate sets (this family is new; checking it in the c role as
well as k/d is the standard oracle, not the c-role core lane).
Construction is exact: 3 keys x 2 sentinels x (225 + 225 + 97 +
97) windows x 2 byte orders = 6 x 1,288 = 7,728 generated,
asserted in code. Unique candidates are at most the generated
count, under the ~15k cap by construction; each unique gets two
oracle multiplications (against G for k/d, against R for c).
Census values (distinct keys, first occurrences beyond the
identity first_occurrences == distinct_keys) are printed, never
asserted with guessed numbers.

Park evaluation is honest but does not stop the programme: the
owner's standing order is to continue until solved, and that order
overrides the park criteria. This seat therefore ranks Batch 12
instead of parking.

Every unique candidate: checked as k (x(kG) mod n == r, z-free),
as d (compress(kG) == target) and as c (c*R == Q). A hit prints
HIT + family + role only, never the scalar, never a WIF.
Deterministic, pure stdlib, exit 0 on a clean negative. No local
execution was performed (CI-only law); counts are exact by
construction.
"""
import csv
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
sys.path.insert(0, os.path.join(ROOT, "tools"))
import oracle  # noqa: E402

P, N = oracle.P, oracle.N
HEADER, R_REAL, S_REAL = oracle.decode_signature()
S_BYTES = list(S_REAL.to_bytes(9, "big"))
SEL = sorted(S_BYTES)
H_BODY = bytes.fromhex(
    "1dffd7ff0d400f0afcc3fdcefc0d400"
    "f0da10f3a390f77ff0d400f68fe0d080f")
META_WORDS = ("gvonys", "fhelucrM", "kbZ")
TONES = (0x1F3FB, 0x1F3FC, 0x1F3FD, 0x1F3FE, 0x1F3FF)


def load_rows():
    path = os.path.join(ROOT, "experiments",
                        "002-emoji-transcription", "transcription.csv")
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            cps = [int(tok, 16) for tok in row["codepoints_hex"].split()]
            rows.append((int(row["index"]), row["arm"].strip(), cps,
                         row["name"]))
    rows.sort(key=lambda r: r[0])
    assert len(rows) == 256
    assert [r[0] for r in rows] == list(range(1, 257))
    return rows


ROWS = load_rows()
BY_POS = dict((r[0], r) for r in ROWS)
ARM_A = [r for r in ROWS if r[1] == "A"]
ARM_B = [r for r in ROWS if r[1] == "B"]


def low_bytes(rows):
    return bytes(cp & 0xFF for r in rows for cp in r[2])


def read_text(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return f.read()


def anchors():
    analysis = read_text("ANALYSIS.md")
    hints = read_text("HINTS.md")
    assert HEADER == 39
    assert bytes(S_BYTES).hex() == "5b890b292ba1abd9b1"
    assert all(b % 2 == 1 for b in S_BYTES), "s bytes all odd"
    assert len(set(S_BYTES)) == 9
    assert SEL == [11, 41, 43, 91, 137, 161, 171, 177, 217]
    assert low_bytes([BY_POS[p] for p in SEL]) == H_BODY
    h_point = oracle.decompress(bytes([3]) + H_BODY)
    assert oracle.compress(h_point) == bytes([3]) + H_BODY
    assert 0 not in H_BODY, "H has no zero byte"
    assert oracle.compress(oracle.mul_jac(1)) == bytes.fromhex(
        "0279be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798")
    assert len(ARM_A) == 128 and len(ARM_B) == 128
    assert all(BY_POS[p][1] == "A" for p in SEL), "sel9 all arm A"
    # R and Q points for the c role: header 39 means recid 0,
    # compressed prefix 02, x coordinate exactly r.
    r_point = oracle.decompress(bytes([2]) + R_REAL.to_bytes(32, "big"))
    assert r_point[0] == R_REAL
    q_point = oracle.decompress(oracle.TARGET_PUBKEY)
    assert oracle.compress(q_point) == oracle.TARGET_PUBKEY
    # Meta-clue shape, exact: 3 words, lengths 6-8-3, 17 letters,
    # all distinct case-insensitively, capitals M and Z only.
    assert [len(w) for w in META_WORDS] == [6, 8, 3]
    meta = "".join(META_WORDS)
    assert len(meta) == 17
    assert len(set(meta.lower())) == 17
    assert [ch for ch in meta if ch.isupper()] == ["M", "Z"]
    # Batch 10 closure anchors, exact strings from ANALYSIS.md.
    for needle in ("Batch 10 results (CI run 48869482104, green, "
                   "head 25e4eee",
                   "143,589 generated / 122,378 unique",
                   "Quoted context RECOVERED (091)",
                   "meta-clue phrase provides three",
                   "c as encoded unknown untested as role",
                   "prior-puzzle script transfer (092: script",
                   "bitrev/Gray index reads (093: 14,528/13,462)",
                   "matrix transpose/anti-diagonal (094: 21,564/18,358)",
                   "name alpha",
                   "class-representative",
                   "ZWJ segment lengths (097:",
                   "ink coverage (098: 18,054/12,017, cells 252/256)",
                   "three-artifact combination (099: 16,324/16,324, "
                   "z_hits=0)",
                   "prime-modulus residues (100: 10,304/6,704)",
                   "4/15 unassigned, P1 > P6 > P5 stands",
                   "step-clues, c-role) postdate that ranking and "
                   "should pre-empt"):
        assert needle in analysis, needle
    for needle in ("The third one helps as well.",
                   "This phrase provides two clues right away",
                   "This is a hint.",
                   "c=d/k, test c*R==Q"):
        assert needle in hints, needle
    print("anchor_ok=True sel=%s batch10_closed=True meta_words=6,8,3"
          % ",".join(str(p) for p in SEL))
    return r_point, q_point


# Batch 11 lanes 101-109, parallel, not in this tree. Synthesis is
# conditional on each closing negative; a live lead pre-empts.
CONDITIONAL_LANES = [
    "meta-clue step enumeration (what three operations the phrase "
    "exhibits, applied to the s-to-H pipeline and neighbours)",
    "third-step identification (the step beyond reversal and the "
    "denied rot13, named and tested as its own mechanism)",
    "c-role re-run of core streams (strongest dead streams checked "
    "as c = d/k via c*R == Q)",
    "c-role re-run of sel9 streams (sel9 transforms and assemblies "
    "checked in the c role)",
    "meta-clue parameter streams (word lengths 6-8-3, case pattern, "
    "missing-letter set and letter values as stream parameters)",
    "template data derivation (pinned rendered set, seat 081 rerun, "
    "per-row glyph verdicts)",
    "second-difference streams (seat 071 named residue)",
    "concatenated ZWJ segment-head stream",
    "adjacent-row edit-distance stream",
]

# element, status, delta after Batch 10 (+ conditional Batch 11)
ROLE_TABLE = [
    ("headline_market_sentence", "UNASSIGNED_STRICT",
     "three-artifact combination (099) dead unconditional, so the "
     "signed text as a combined stream assigns nothing; seeded-RNG "
     "seeds already dead (082); wording still z-fodder only, "
     "bounded repairs exhausted; no conditional Batch 11 lane "
     "addresses the sentence"),
    ("headline_tail_no_loose_ends_no_hashing", "POINTER",
     "unchanged; excludes hash constructions; meta step-clues and "
     "the c ratio are algebra and reading rules, not hashing, and "
     "are consistent with the pointer"),
    ("date_2026_06_05", "UNASSIGNED_STRICT",
     "no Batch 10 or conditional Batch 11 lane assigns the digits; "
     "date-derived seeds dead (082); still no proven role and no "
     "named repair"),
    ("separator_17_equals", "Z_FODDER",
     "unchanged; boundary assigned, count 17 arbitrary -- and now "
     "also the meta-clue letter count, a coincidence no seat has "
     "promoted to a mechanism; conditional meta parameter lane "
     "assumed negative on it"),
    ("extra_LF", "ASSIGNED",
     "three-artifact z checks dead (099, z_hits=0) on top of "
     "wallet-format census (088); cumulative signed dead past 76k "
     "variants; exact signed bytes still unpinned, the z fork is "
     "the hardest open fact; no conditional Batch 11 lane is a z "
     "lane"),
    ("coin", "UNASSIGNED_STRICT",
     "coin interior (064) and colour (085) dead; ink coverage "
     "(098) measured emoji cells, not the coin; coin retired as "
     "data completely; tick-alignment census is the one unrun "
     "image measurement, ranked in Batch 12 as measurement, not "
     "role hunting"),
    ("pgp_period_LF", "POINTER",
     "unchanged; packet selectors/pads dead (058); pointer at "
     "period+LF layout only; three-artifact lane (099) spent the "
     "PGP artifact as stream data and died"),
    ("this_is_a_hint", "POINTER_C_RATIO",
     "context recovered (091): immediately follows detechs c-ratio "
     "post, most plausibly endorses c = d/k as the encoded "
     "unknown; upgraded from bare meta-pointer to a named role "
     "pointer, still inference, not author-confirmed; conditional "
     "c-role lanes assumed negative"),
    ("cracking_face", "UNASSIGNED_STRICT",
     "record recovery (091) complete over the thread and assigns "
     "no referent; template gate still INVALID (081) with "
     "conditional derivation lane assumed to close without a "
     "verdict either way; referent unidentified; human "
     "adjudication sheet still unrun and ranked in Batch 12"),
    ("shuffle_rotate", "POINTER",
     "bit-reversed/Gray-code (093) and matrix transpose (094) dead "
     "unconditional, spending the last exact-permutation "
     "mechanisms after seeded shuffle (082); meta step-clues are "
     "the remaining named home for a shuffle/rotate reading, "
     "conditional lanes assumed negative; referent unidentified"),
    ("skin_tones", "ASSIGNED",
     "class-representative glyph (096) and ZWJ segment lengths "
     "(097) dead unconditional; tones stay load-bearing (003) and "
     "unconfirmed by glyph; conditional template lane is the only "
     "route that could confirm them, assumed no verdict"),
    ("count_256", "ASSIGNED",
     "prior-puzzle script unobtainable (092), OR-embed form "
     "verified against the prior pubkey in CI and transfer dead; "
     "how the 256 were selected and ordered stays unknown; "
     "conditional template lane checks glyphs, not selection"),
    ("arm_structure", "ASSIGNED",
     "matrix transpose (094) and ink coverage (098) dead "
     "unconditional on top of geometric pairing (086); arm B "
     "still unproven as data; recurrence-gap family in this seat "
     "reads arm subsequences as orders, not as a new arm "
     "correspondence"),
    ("point_H", "ASSIGNED",
     "unchanged; checkpoint reading stands, H-as-operation dead "
     "in selector (070, 079) and bitmask (084) forms as k/d; "
     "those forms in the c role are untested and ranked in "
     "Batch 12, conditional c core/sel9 lanes assumed negative"),
    ("s_byte_order", "EXPLAINED_TRACE",
     "unchanged; sampling-order trace under P1; explained is not "
     "useful; meta step-clues could in principle re-read the "
     "order, conditional lanes assumed negative"),
]

# Author question pack. Q1-Q9 drafted seat 050, Q10 added seat 090
# and ANSWERED BY RECORD at seat 091 (third one = meta-clue third
# step-clue), so Q10 retires and is replaced by Q10b (which three
# steps) and Q11 (c-ratio endorsement). None posted.
AUTHOR_PACK = [
    ("Q1_coin", "coin role",
     "UNPOSTED; interior (064) and colour (085) dead; a flavour "
     "answer retires the row, a data answer needs a mechanism no "
     "seat has named"),
    ("Q2_headline_date", "headline/date payload vs flavour",
     "UNPOSTED; seeds dead (082), three-artifact stream dead "
     "(099); both rows stay unassigned strict"),
    ("Q3_cracking_face", "cracking-face referent",
     "UNPOSTED; full thread census (091) assigns no referent; "
     "template gate invalid (081)"),
    ("Q4_signed_bytes", "exact z; P6 necessity",
     "UNPOSTED; cumulative signed dead past 76k; still the "
     "highest-value either/or in the pack"),
    ("Q5_arm_b", "P1 vs P5; arm B role",
     "UNPOSTED; pairing (086), transpose (094) and ink (098) "
     "dead; arm B has no surviving data correspondence"),
    ("Q6_point_h", "H checkpoint intent (P1 core)",
     "UNPOSTED; H-operation dead as k/d (070, 079, 084); c-role "
     "forms untested, ranked Batch 12"),
    ("Q7_k_d_or_c", "construction order; which unknown is encoded",
     "UNPOSTED; widened by seat 091 from k-or-d to k, d or c; "
     "decides which oracle lane matters"),
    ("Q8_normalization", "equivalence relation definition",
     "UNPOSTED; normalization census changed_rows=0 (087); "
     "recurrence-gap keys in this seat are named candidates, not "
     "the author's relation"),
    ("Q9_shuffle_rotate", "shuffle/rotate referent",
     "UNPOSTED; seeded (082), bitrev/Gray (093) and transpose "
     "(094) mechanisms dead; meta steps are the remaining home"),
    ("Q10_third_one", "third-one referent (msg67146555)",
     "ANSWERED_BY_RECORD seat 091: meta-clue phrase provides "
     "three step-clues; retired, replaced by Q10b"),
    ("Q10b_three_steps", "which three steps the meta-clue exhibits",
     "UNPOSTED; reversal guessed in-thread, rot13 guessed then "
     "denied by KarTonP; conditional Batch 11 lanes assumed "
     "negative"),
    ("Q11_c_endorsement", "does This-is-a-hint endorse c = d/k",
     "UNPOSTED; adjacency inference only (091); a yes promotes "
     "the c role to author-confirmed, a no retires it to one "
     "role among three"),
]

PIPELINES = [
    (1, "P1_subset_rejection_H_checkpoint_secret_elsewhere",
     "lead, unweakened and widened: all-odd s fingerprint, H "
     "length+on-curve cost, unsorted s, sel9 clean (059); secret "
     "elsewhere now has three named roles (k, d, c after seat "
     "091) and one named extraction overlay (meta-clue three "
     "step-clues); conditional meta/c lanes assumed negative, so "
     "the widening is a larger falsifiable surface, not evidence; "
     "honest weakness unchanged: elsewhere is the least "
     "falsifiable clause and every exact-form death is "
     "conditional on one transcription",
     "an extraction needing arm-B/non-arm-A data, ground-truth "
     "proof sel9/arm-A rows are wrong, or exhaustion of the "
     "meta/c verdict criteria below with no hit"),
    (2, "P6_second_channel_d_or_z",
     "second on necessity: z unrecovered past 76k variants, "
     "three-artifact combination dead (099) removing the last "
     "all-artifacts-as-data form; named second channels keep "
     "dying (coin 064, PNG 069, PGP 058, r/hash160 054, colour "
     "085); promotion stays relative, not evidential; note a c "
     "hit would not need z to verify (c*R == Q is z-free), which "
     "lowers P6 necessity if the c role is real",
     "recovery of exact signed bytes, or a c-role hit, removes "
     "its necessity"),
    (3, "P5_armA_assembly_armB_filler_or_second",
     "third, no named extraction left: assemblies (023), walks "
     "(034), length/gap (037), rank (038), sorted gaps (039), "
     "pair bits (043), MITM (047), parameter grid (065), graph "
     "(068), delta (071), CLDR (075), modifier (076), mean grey "
     "(078), prefix-integral (080), pairing (086), transpose "
     "(094), ink (098) and prime residues (100) dead; a hit in "
     "any Batch 12 stream lane is a P1 completion, not a P5 "
     "re-promotion",
     "any new named arm-A extraction with a prior the dead list "
     "does not already cover re-promotes it; unnamed grinding "
     "does not"),
]

# Pre-registered verdict criteria for the two live leads. A lead is
# not declared dead by one negative batch; each criterion names
# the exhaustion that would retire it and the event that confirms
# it, so Batch 12+ cannot move the goalposts either way.
META_C_CRITERIA = [
    ("meta_confirmed",
     "a candidate generated by applying an enumerated operation "
     "triple to a named pipeline hits in any role, or the author "
     "names the three steps (Q10b) and the named steps reproduce "
     "a hit; step identification without a hit is progress, not "
     "confirmation"),
    ("meta_retired",
     "all three of: conditional step-enumeration and third-step "
     "lanes negative, Batch 12 meta-letter arm interleaving "
     "negative, and the enumerated operation-triple space over "
     "the s-to-H pipeline printed with its size and exhausted; "
     "only then does close-as-bait (019) re-close, and it "
     "re-closes as steps-exhausted, not as bait"),
    ("meta_not_retired_by",
     "decoding failures to English (KarTonP framing, endorsed "
     "without correction, is steps not alphabet), rot13 denial "
     "alone, or any single negative parameter grid"),
    ("c_confirmed",
     "a candidate hits via c*R == Q in any seat, or the author "
     "answers Q11 yes; adjacency of This-is-a-hint alone never "
     "confirms"),
    ("c_retired",
     "all of: conditional c core and c sel9 lanes negative, "
     "Batch 12 c-role H-selector/bitmask residue negative, and "
     "every stream family generated from Batch 12 onward checked "
     "in the c role as standard oracle; retirement means c joins "
     "k/d as a checked role with no hit, not that the algebra "
     "was wrong"),
    ("c_not_retired_by",
     "k/d deaths of any family (they never tested c), or a "
     "negative in one c sub-lane while other named c residues "
     "remain unrun"),
]

PARK_EVAL = [
    ("criterion_1_batches_negative_no_proven_subresult",
     "NOT_MET_AS_WRITTEN: Batches 05-09 closed negative with no "
     "role-changing proven sub-result, but Batch 10 produced two "
     "proven record recoveries (091 quoted contexts) that changed "
     "two roles (meta-clue reopened, this-is-a-hint upgraded) -- "
     "a proven sub-result by seat 050's definition, so the "
     "criterion resets; conditional Batch 11 assumed negative"),
    ("criterion_2_author_unanswered",
     "NOT_MET: pack Q1-Q11 drafted, Q10 answered by record, "
     "nothing posted; posting remains the owner's call and the "
     "one actionable park item; Batch 12 seat 115 makes the "
     "revised pack post-ready without posting it"),
    ("criterion_3_two_batches_no_lead_no_reduction",
     "NOT_MET: Batch 10 produced two live leads (meta three "
     "step-clues, c role) and Batch 11 is aimed at them; the "
     "pipeline set {P1, P6, P5} has not reduced, but live leads "
     "exist, so the criterion does not fire"),
    ("verdict",
     "PARK_NOT_TRIGGERED on criteria alone (all three unmet "
     "after Batch 10); and in any case the owner standing order "
     "to continue until solved OVERRIDES parking, so Batch 12 "
     "is ranked and the programme continues regardless"),
]

# seat, title, falsifiable deliverable, why not already dead
BATCH12 = [
    (111, "c-role H-selector and H-bitmask residue",
     "seats 070/079 selector forms and seat 084 bitmask forms "
     "re-run checking c*R == Q only, counts exact, scope printed "
     "against the conditional c core/sel9 lanes so overlap is "
     "zero by construction",
     "H-as-operation is dead as k and as d (070, 079, 084) and "
     "untested as c; conditional Batch 11 c lanes cover core and "
     "sel9 streams, not H-derived selections; first seat because "
     "the c lead is live and this is its cheapest named residue"),
    (112, "meta-letter-indexed arm interleavings",
     "meta letters as interleave pattern between arm-A and arm-B "
     "streams: letter values and case pattern select arm, offset "
     "and run length in pre-registered bounded forms, windows "
     "counted, checked k/d/c",
     "conditional meta lanes cover step enumeration, third step "
     "and parameters; using the phrase as an arm-interleave "
     "program is a different mechanism, and arm interleaving "
     "itself is not in the dead list (transpose 094 and pairing "
     "086 are other correspondences)"),
    (113, "human adjudication sheet for suspect rows",
     "cell coordinates and decision sheet for adjudication "
     "suspects (arm A 2, arm B 5, seat 059), non-RGI rows "
     "9/52/244 and sel9 controls; crops to the owner out of "
     "repo, never committed; verdicts recorded verbatim",
     "displaced from seat 100's ranking by the meta/c pre-emption "
     "and still unrun; glyph re-ID (024) and template gate (081) "
     "failed as machines and the conditional template lane is "
     "assumed to close without verdicts; owner eyes are the "
     "remaining adjudicator"),
    (114, "second transcription fetch and verification",
     "fetch SecretAdmirere's uploaded data (thread replies "
     "116-119, seat 091), diff row-by-row against our "
     "transcription, print diff census; only verified diffs "
     "feed a bounded re-run of core families",
     "seat 062 found no second transcription; seat 091 found "
     "this candidate in the recovered record; no seat has "
     "fetched or diffed it; it is the only route besides "
     "templates that can break the single-transcription "
     "conditional"),
    (115, "author pack Q1-Q11 post-ready decision pack v2",
     "final wording with Q10 retired as answered-by-record, "
     "Q10b and Q11 added, fork map updated after Batch 10, "
     "short version Q4/Q10b/Q11; seat does not post it",
     "pack changed shape at seat 091 (one answered, two new) and "
     "has never been post-ready in its current form; park "
     "criterion 2 cannot fire until the owner can post in one "
     "step"),
    (116, "wap2 OP reconstruction z lane",
     "reconstruct the OP text from the SMF wap2 rendering "
     "(route proven seat 091) and test its byte-layout variants "
     "for pubkey recovery, variant count exact",
     "cumulative signed dead past 76k variants all derive from "
     "our transcription of the OP; the wap2 rendering is a new "
     "source text no z seat used, and exact z remains the "
     "highest-value non-hit event (P6 falsifier)"),
    (117, "per-cell distinct-grey and grey-entropy streams",
     "distinct grey-level count and grey histogram entropy per "
     "image cell quantized at pre-registered scales, draw and "
     "arm orders, windows counted, census first, checked k/d/c",
     "displaced seat 100 proposal, still unrun; mean grey (078), "
     "modal grey (046), colour (085) and ink fraction (098) are "
     "other quantities; distinct count and entropy are "
     "transcription-immune measured quantities"),
    (118, "name token-length concatenated stream",
     "every name token length in draw order, one byte per "
     "token, arm subsequences, token census printed first so "
     "stream length is derived, windows counted, checked k/d/c",
     "displaced seat 100 proposal, still unrun; token ids (055), "
     "whole-name length (040) and whole-name rank (095) dead; "
     "concatenated token lengths are a longer stream no seat "
     "read; ranked low honestly, name prior is weak"),
    (119, "coin tick alignment census",
     "measure the 34 coin-rim ticks from the PNG (community "
     "count, seat 091 record), print tick angles and nearest-"
     "emoji alignment census against a rotation control; "
     "scalars only if alignment beats control at a "
     "pre-registered threshold",
     "coin interior (064) and colour (085) dead, but tick "
     "geometry was never measured in-repo; 17 separators is "
     "half of 34, the one numeric coin coincidence on record; "
     "measurement first, no role hunting without signal"),
    (120, "synthesis and Batch 13 ranking",
     "role table re-audit after Batch 12, meta/c verdict "
     "criteria applied as pre-registered at seat 110, pipeline "
     "re-rank, park re-evaluated under the standing order; "
     "Batch 13 ranked with falsifiers",
     "synthesis seats 030-110 each re-tested the verdict against "
     "new batches; 120 is where the meta/c criteria first come "
     "due for a retire-or-continue ruling"),
]

DEAD_NOT_PROPOSED = [
    "coin, headline, date and cracking-face role hunting: repairs "
    "exhausted (064, 065, 077, 082, 085, 091, 099); seats 113-115 "
    "are adjudication, second transcription and author routes, "
    "and 119 is a gated measurement, not role hunting",
    "arm-A assembly re-runs, unnamed sel9 transforms, geometric "
    "pairing and transpose re-grids (086, 094 dead), prime-"
    "modulus re-grids (100 dead), recurrence-gap re-grids beyond "
    "the three keys and two sentinels tested here",
    "Kangaroo/interval DLP, hash grinding, tone-mean re-tests, "
    "contiguous low-byte windows (013 dead), r/hash160/PGP/H "
    "byte selectors as k/d (054/058/070/079/084 dead; c-role "
    "forms are seat 111, the named exception)",
    "meta-clue English decoding: the endorsed framing is steps, "
    "not alphabet; decoding grids are dead (019) and stay dead "
    "even though the step-clue reading reopened",
]


def synthesis_pack():
    assert len(CONDITIONAL_LANES) == 9
    for lane in CONDITIONAL_LANES:
        assert lane
        print("conditional_lane_101_109 %s" % lane)
    print("conditional_on_101_109_negative=True "
          "meta_c_live_lead_preempts=True")
    counts = {}
    for name, status, delta in ROLE_TABLE:
        assert name and status and delta
        counts[status] = counts.get(status, 0) + 1
        print("role element=%s status=%s" % (name, status))
    assert len(ROLE_TABLE) == 15
    unassigned = [r[0] for r in ROLE_TABLE
                  if r[1] == "UNASSIGNED_STRICT"]
    assert unassigned == ["headline_market_sentence",
                          "date_2026_06_05", "coin", "cracking_face"]
    print("role_counts=%s elements=%d unassigned=%s"
          % (sorted(counts.items()), len(ROLE_TABLE),
             ",".join(unassigned)))
    print("verdict_strict_no_useless=FALSIFIED_CONDITIONAL "
          "unassigned=4_of_15 meta_reopened=True c_role_live=True")
    assert [q[0] for q in AUTHOR_PACK] == [
        "Q1_coin", "Q2_headline_date", "Q3_cracking_face",
        "Q4_signed_bytes", "Q5_arm_b", "Q6_point_h", "Q7_k_d_or_c",
        "Q8_normalization", "Q9_shuffle_rotate", "Q10_third_one",
        "Q10b_three_steps", "Q11_c_endorsement"]
    for qid, fork, status in AUTHOR_PACK:
        assert fork and status
        print("author_question id=%s fork=%s status=%s"
              % (qid, fork, status.split(";")[0]))
    answered = [q[0] for q in AUTHOR_PACK
                if q[2].startswith("ANSWERED_BY_RECORD")]
    assert answered == ["Q10_third_one"]
    print("author_pack entries=12 answered_by_record=1 posted=0")
    assert [p[0] for p in PIPELINES] == [1, 2, 3]
    assert PIPELINES[1][1].startswith("P6")
    assert PIPELINES[2][1].startswith("P5")
    for rank, name, basis, falsifier in PIPELINES:
        assert basis and falsifier
        print("pipeline rank=%d name=%s" % (rank, name))
    print("pipeline_order=P1,P6,P5 secret_roles=k,d,c "
          "meta_overlay=three_step_clues")
    assert [c[0] for c in META_C_CRITERIA] == [
        "meta_confirmed", "meta_retired", "meta_not_retired_by",
        "c_confirmed", "c_retired", "c_not_retired_by"]
    for key, text in META_C_CRITERIA:
        assert text
        print("meta_c_criterion %s=%s" % (key, text))
    assert len(PARK_EVAL) == 4
    for key, verdict in PARK_EVAL:
        assert verdict
        print("park_eval %s=%s" % (key, verdict))
    print("standing_order_overrides_park=True programme_continues=True")
    assert [s[0] for s in BATCH12] == list(range(111, 121))
    for seat, title, deliverable, survives in BATCH12:
        assert title and deliverable and survives
        print("batch12 seat=%03d title=%s" % (seat, title))
    for line in DEAD_NOT_PROPOSED:
        print("not_proposed %s" % line)


STATS = {}
SEEN = set()
HITS = 0
MULS = 0
R_POINT = None
Q_POINT = None


def check(family, value):
    global HITS, MULS
    gen, uniq, hits = STATS.get(family, (0, 0, 0))
    gen += 1
    value %= N
    if value == 0 or value in SEEN:
        STATS[family] = (gen, uniq, hits)
        return
    SEEN.add(value)
    uniq += 1
    MULS += 2
    point = oracle.mul_jac(value)
    is_k = point is not None and (point[0] % N) == R_REAL
    is_d = point is not None and oracle.compress(point) == oracle.TARGET_PUBKEY
    c_point = oracle.mul_jac(value, R_POINT)
    is_c = c_point is not None and c_point == Q_POINT
    for role, flag in (("k", is_k), ("d", is_d), ("c", is_c)):
        if flag:
            hits += 1
            HITS += 1
            print("HIT family=%s role=%s" % (family, role))
    STATS[family] = (gen, uniq, hits)


def key_tone_stripped(row):
    return tuple(cp for cp in row[2]
                 if cp not in TONES and cp != 0xFE0F)


def key_first_cp(row):
    return row[2][0]


def key_gender_neutral(row):
    drop = TONES + (0xFE0F, 0x200D, 0x2640, 0x2642)
    return tuple(cp for cp in row[2] if cp not in drop)


def gap_stream(rows, key_fn, sentinel):
    last = {}
    out = []
    firsts = 0
    for i, row in enumerate(rows):
        key = key_fn(row)
        if key in last:
            gap = i - last[key]
            assert 1 <= gap <= 255
            out.append(gap)
        else:
            firsts += 1
            out.append(sentinel)
        last[key] = i
    # Identity, not a guessed census: first occurrences are exactly
    # the distinct keys in this order.
    assert firsts == len(last)
    return bytes(out), len(last), firsts


def family_recurrence_gaps():
    orders = (("full", ROWS), ("rev", list(reversed(ROWS))),
              ("armA", ARM_A), ("armB", ARM_B))
    assert [len(o[1]) for o in orders] == [256, 256, 128, 128]
    # Synthetic control: known key sequence, known gaps.
    fake = [(0, "A", [10], ""), (0, "A", [20], ""),
            (0, "A", [10], ""), (0, "A", [30], ""),
            (0, "A", [20], "")]
    stream0, distinct0, firsts0 = gap_stream(fake, key_first_cp, 0)
    assert list(stream0) == [0, 0, 2, 0, 3]
    assert distinct0 == 3 and firsts0 == 3
    stream255, distinct255, firsts255 = gap_stream(
        fake, key_first_cp, 255)
    assert list(stream255) == [255, 255, 2, 255, 3]
    assert distinct255 == 3 and firsts255 == 3
    print("gap_controls_ok=True")
    key_forms = (("tone_stripped", key_tone_stripped),
                 ("first_cp", key_first_cp),
                 ("gender_neutral", key_gender_neutral))
    for key_name, key_fn in key_forms:
        for sentinel in (0, 255):
            family = "gap_%s_s%d" % (key_name, sentinel)
            for order_name, rows in orders:
                stream, distinct, firsts = gap_stream(
                    rows, key_fn, sentinel)
                assert len(stream) == len(rows)
                assert max(stream) <= 255
                # Census printed, never asserted with guessed
                # numbers: distinct-key counts are unknown before
                # CI.
                print("gap_census family=%s order=%s distinct=%d "
                      "firsts=%d" % (family, order_name, distinct,
                                     firsts))
                for start in range(len(stream) - 31):
                    body = stream[start:start + 32]
                    assert len(body) == 32
                    check(family, int.from_bytes(body, "big"))
                    check(family, int.from_bytes(body, "little"))


def main():
    global R_POINT, Q_POINT
    started = time.time()
    R_POINT, Q_POINT = anchors()
    synthesis_pack()
    family_recurrence_gaps()
    total_gen = 0
    total_uniq = 0
    for family in sorted(STATS):
        gen, uniq, hits = STATS[family]
        total_gen += gen
        total_uniq += uniq
        print("family=%s generated=%d unique=%d hits=%d"
              % (family, gen, uniq, hits))
    # Exact generated counts by construction: per family,
    # (225 + 225 + 97 + 97) windows x 2 byte orders = 1,288.
    # Six families (3 keys x 2 sentinels): 7,728 total, unique
    # under the ~15k cap by construction.
    assert len(STATS) == 6
    for family in STATS:
        assert STATS[family][0] == 1288, family
    assert total_gen == 7728
    assert total_uniq <= total_gen
    assert total_uniq < 15000
    assert MULS == 2 * total_uniq
    print("total_generated=%d total_unique=%d oracle_muls=%d hits=%d "
          "elapsed=%.2fs" % (total_gen, total_uniq, MULS, HITS,
                             time.time() - started))
    if HITS:
        print("HIT")
    else:
        print("hits=0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
