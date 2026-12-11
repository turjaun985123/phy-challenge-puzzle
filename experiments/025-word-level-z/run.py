#!/usr/bin/env python3
"""Seat 025 (Batch 03): word-level substitutions for signed-text recovery.

Dead space not repeated as the primary axis: >36k layout/digest/source
variants (8192 segment layouts; seat 006 4864; seat 011 9178 generated;
seat 012 14504 generated) recovered nothing, so the signed bytes most
plausibly differ from our transcription at WORD level, or z is not a
hash of this text at all. This seat holds the digest at the standard
Bitcoin signed-message construction and the layout at a small prime set
(online break space/LF/double-LF, trailing LF on/off, separator-own-line
for single deviations), and varies the WORDS:

  a_single_site        one deviation at a parody point (whitepaper-
                       original wording first), headline word, author/
                       date form, or apostrophe form, x 8 layouts
  b_canonical_subsets  subsets of the 13 canonical original-wording
                       reverts, sizes 2/3/10/11/12/13, x 2 layouts
  c_two_deviation      pairs of main sites (first 3 alts each) and
                       canonical-abstract x headline/author crosses
  d_token_mutations    per-token delete/duplicate/lower/upper/plural,
                       adjacent swap, adjacent pair delete, x 2 layouts
  e_vocab_replace      each abstract token replaced by each of 85
                       whitepaper-abstract vocabulary words (trailing
                       punctuation preserved), prime layout
  f_insertions         the two deleted whitepaper sentences (majority
                       CPU power / longest chain; Messages broadcast
                       tail) inserted at 4 positions, longest-chain /
                       CPU-power phrase variants, full-original
                       reconstruction, x 4 layouts
  g_punct_subsets      comma-removal, period-to-comma, period-to-
                       semicolon subsets (6 sites each); hyphen-to-
                       space and hyphen-delete subsets (7 hyphen sites)
  h_case               sentence-start lowercase subsets, whole-text and
                       headline case variants

Recovery: Q = A - (z*r^-1)*G, A = r^-1*s*R precomputed once (recid from
the signature header, as in oracle.recover_pubkey). Fixed-base 5-bit
window table over G (Jacobian additions, no per-check inversion; target
x compared in Jacobian form, parity resolved only on an x match).
KATs gate the verdict: window multiplier vs oracle.mul_jac, Jacobian
hit test on the target point and its parity flip, and the first 32
family checks cross-checked against the slow oracle path. The dedup set
is seeded with the base text at every layout used here (already dead),
so no generated check landing on a seeded z is recovery-tested again.
Residual overlap with seats 006/011 is bounded to some author/date and
apostrophe forms at layouts they also covered (documented in
FINDINGS.md); every word substitution itself is new.

A HIT prints family + description + recovered (public) pubkey + the
recovered text (publishable) + count only. No scalar is ever printed.
Deterministic, pure stdlib, no network, exit 0.
"""
import itertools
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
import oracle  # noqa: E402

BASE = oracle.SIGNED_TEXT
HEADER, R, S = oracle.decode_signature()
RECID = HEADER - 39
R_INV = oracle.inv(R, oracle.N)
TARGET_X = int.from_bytes(oracle.TARGET_PUBKEY[1:], "big")
TARGET_PARITY = oracle.TARGET_PUBKEY[0] & 1

SEEN = set()
GEN = {}
COUNTS = {}
SKIPPED = {}
HITS = 0
X_ONLY = 0
CROSS_DONE = 0
CROSS_BAD = 0
OVERLAP_SKIPS = 0

# --- fixed-base window multiplier over G (Jacobian, oracle helpers) ---

WINDOW = 5
NWINDOWS = 52
TABLE = []


def jac_to_affine(pt):
    if pt is None:
        return None
    x, y, z = pt
    zi = oracle.inv(z, oracle.P)
    zi2 = zi * zi % oracle.P
    return (x * zi2 % oracle.P, y * zi2 % oracle.P * zi % oracle.P)


def build_table():
    base = (oracle.G[0], oracle.G[1], 1)
    for _w in range(NWINDOWS):
        row = [None] * (1 << WINDOW)
        cur = None
        for d in range(1, 1 << WINDOW):
            cur = oracle._jac_add(cur, base)
            row[d] = jac_to_affine(cur)
        TABLE.append(row)
        for _i in range(WINDOW):
            base = oracle._jac_double(base)


def window_mul(t):
    t %= oracle.N
    result = None
    mask = (1 << WINDOW) - 1
    for w in range(NWINDOWS):
        d = (t >> (WINDOW * w)) & mask
        if d:
            px, py = TABLE[w][d]
            result = oracle._jac_add(result, (px, py, 1))
    return result


def a_point():
    x = R + (RECID // 2) * oracle.N
    y = pow((pow(x, 3, oracle.P) + 7) % oracle.P, (oracle.P + 1) // 4, oracle.P)
    if (y & 1) != (RECID & 1):
        y = oracle.P - y
    return oracle.mul_jac(S * R_INV % oracle.N, (x, y))


A_POINT = None


def hit_check_jac(q_jac, target_x, target_parity):
    """Return 2 for full hit, 1 for x-only match, 0 otherwise."""
    if q_jac is None:
        return 0
    x, y, z = q_jac
    if x % oracle.P != target_x * (z * z % oracle.P) % oracle.P:
        return 0
    affine = jac_to_affine(q_jac)
    if (affine[1] & 1) == target_parity:
        return 2
    return 1


def check_text(family, desc, text):
    global HITS, X_ONLY, CROSS_DONE, CROSS_BAD
    GEN[family] = GEN.get(family, 0) + 1
    z = oracle.message_z(text)
    if z in SEEN:
        SKIPPED[family] = SKIPPED.get(family, 0) + 1
        return
    SEEN.add(z)
    COUNTS[family] = COUNTS.get(family, 0) + 1
    t = (-(z % oracle.N) * R_INV) % oracle.N
    q_jac = oracle._jac_add((A_POINT[0], A_POINT[1], 1), window_mul(t))
    if CROSS_DONE < 32:
        CROSS_DONE += 1
        slow = oracle.add(A_POINT, oracle.mul_jac(t))
        if slow != jac_to_affine(q_jac):
            CROSS_BAD += 1
            print(f"KAT-FAILURE cross-check family={family} desc={desc}")
    verdict = hit_check_jac(q_jac, TARGET_X, TARGET_PARITY)
    if verdict == 2:
        HITS += 1
        print(f"HIT family={family} desc={desc} recovered={oracle.TARGET_PUBKEY.hex()} count={HITS}")
        print(f"HIT-TEXT {text!r}")
    elif verdict == 1:
        X_ONLY += 1
        print(f"X-ONLY family={family} desc={desc} count={X_ONLY}")


# --- layouts: (online_break, trailing, separator_own_line) ---

ONLINE_NAME = {" ": "space", "\n": "lf", "\n\n": "lf2"}
L6 = [(online, trailing, False) for online in (" ", "\n", "\n\n") for trailing in ("", "\n")]
L_SEP = [("\n\n", trailing, True) for trailing in ("", "\n")]
L4 = [(online, trailing, False) for online in (" ", "\n\n") for trailing in ("", "\n")]
L2 = [(" ", "", False), ("\n\n", "", False)]
L1 = [("\n\n", "", False)]


def apply_layout(text, layout):
    online, trailing, sep_line = layout
    if sep_line:
        text = text.replace(" ================= ", "\n=================\n", 1)
    if online != " ":
        text = text.replace("would allow online ", "would allow online" + online, 1)
    return text + trailing


def layout_desc(layout):
    online, trailing, sep_line = layout
    return f"online={ONLINE_NAME[online]} trailing_lf={bool(trailing)} sep_line={sep_line}"


def check_layouts(family, desc, text, layouts):
    for layout in layouts:
        check_text(family, desc + " " + layout_desc(layout), apply_layout(text, layout))


# --- deviation sites: (name, parody phrase, occurrence, alternatives) ---
# First alternative is the whitepaper-original wording where one exists.

MAIN_SITES = [
    ("p2p", "P2P", 1, ["peer-to-peer", "Peer-to-Peer", "peer to peer", "p2p"]),
    ("modular-values", "modular values", 1,
     ["electronic cash", "electronic money", "digital cash", "modular value",
      "electronic values", "modular cash"]),
    ("fractional-reserve", "fractional reserve banking system", 1,
     ["financial institution", "financial institutions", "fractional reserve banking",
      "banking system", "fractional-reserve banking system"]),
    ("private-key-recovery", "private key recovery", 1,
     ["double-spending", "double spending", "double-spend", "private-key recovery",
      "key recovery"]),
    ("spacestamps", "spacestamps", 1,
     ["timestamps", "timestamp", "space-stamps", "spacestamp", "time-stamps"]),
    ("information", "information", 1,
     ["transactions", "transaction", "data", "informations"]),
    ("measuring", "carefully measuring it", 1,
     ["hashing them", "hashing it", "carefully measuring them", "measuring it",
      "carefully hashing it", "hashing"]),
    ("phylo-based", "phylo-based", 1,
     ["hash-based", "phylo based", "hash based", "phyllo-based", "phylo"]),
    ("proof-of-equivalence-1", "proof-of-equivalence", 1,
     ["proof-of-work", "proof of equivalence", "proofs-of-equivalence"]),
    ("proof-of-equivalence-2", "proof-of-equivalence", 2,
     ["proof-of-work", "proof of equivalence", "proofs-of-equivalence"]),
    ("not-only", "not only", 1, ["itself", "only", "itself only", "not"]),
    ("but-proof", "but proof that it serves the chain", 1,
     ["and proof that it came from the largest pool of CPU power",
      "but proof that it came from the largest pool of CPU power",
      "and proof that it serves the chain",
      "but proof that it serves the longest chain",
      "and proof that it serves the longest chain"]),
    ("events-witnessed", "events witnessed", 1, ["events observed", "witnessed events"]),
    ("itself-requires", "itself requires", 1,
     ["requires", "itself require", "requires itself"]),
    ("minimal-structure", "minimal structure", 1,
     ["minimal structures", "minimum structure", "minimal-structure"]),
    ("peer-to-peer-network", "peer-to-peer", 1, ["P2P", "peer to peer", "Peer-to-Peer"]),
    ("digital-signatures", "Digital signatures", 1,
     ["digital signatures", "Digital signature", "Electronic signatures"]),
    ("trusted-third-party", "trusted third party", 1,
     ["trusted third-party", "third party", "trusted party"]),
    ("propose", "We propose a solution to the problem", 1,
     ["We propose a solution to this problem", "We proposed a solution to the problem",
      "We propose the solution to the problem"]),
    ("ongoing-chain", "ongoing chain", 1, ["longest chain", "ongoing chains", "chain"]),
]

# Canonical original-wording reverts: parody points where the original
# abstract wording differs. Indices into MAIN_SITES.
CANON = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 13]

HEAD_SITES = [
    ("bitcoin-has", "Bitcoin has", 1, ["Bitcoin's", "BTC has", "bitcoin has", "Bitcoin had"]),
    ("worst-weekly-fall", "worst weekly fall", 1,
     ["worst weekly drop", "worst week fall", "biggest weekly fall",
      "worst weekly decline", "worst weekly crash"]),
    ("since-2022", "since 2022", 1, ["since 2023", "since 2021", "since 2020", "since '22"]),
    ("looks-bad", "looks bad", 1, ["looks worse", "is bad", "looking bad", "look bad"]),
    ("bearish-cycle", "bearish cycle", 1,
     ["bear cycle", "bear market", "bearish trend", "bearish cycles"]),
    ("no-end-in-sight", "around and no end is in sight", 1,
     ["around, and no end is in sight", "around with no end in sight",
      "around and no end in sight", "around and there's no end in sight"]),
    ("heres-a-puzzle", "here's a puzzle", 1,
     ["here is a puzzle", "heres a puzzle", "here's the puzzle", "here's a challenge"]),
    ("for-everyone", "for everyone", 1, ["for everybody", "for all"]),
    ("no-loose-ends", "no loose ends", 1, ["no loose end", "no loose-ends", "loose ends"]),
    ("no-hashing", "no hashing", 1, ["no hash", "no hashes", "not hashing"]),
    ("puzzle-tail", "puzzle for everyone, no loose ends, no hashing", 1,
     ["puzzle for everyone, no loose ends and no hashing",
      "puzzle for everyone. No loose ends, no hashing"]),
]

AUTHOR_SITE = ("author-date", "The kTimesG 2026/06/05", 1, [
    "kTimesG 2026/06/05",
    "The kTimesG 2026-06-05",
    "kTimesG 2026-06-05",
    "The kTimesG 05/06/2026",
    "The kTimesG 06/05/2026",
    "The kTimesG June 5, 2026",
    "The kTimesG June 05, 2026",
    "The kTimesG 5 June 2026",
    "The kTimesG 2026/6/5",
    "The kTimesG 2026.06.05",
    "by kTimesG 2026/06/05",
    "kTimesG, 2026/06/05",
    "The kTimesG, 2026/06/05",
    "@kTimesG 2026/06/05",
    "The ktimesg 2026/06/05",
    "The KTimesG 2026/06/05",
    "The kTimesG on 2026/06/05",
    "The kTimesG (2026/06/05)",
    "kTimesG 2026/06/05.",
    "The kTimesG 2026/06/05.",
    "The Times 2026/06/05",
    "Times kTimesG 2026/06/05",
    "The kTimesG 2026-06-05 19:15:46",
    "kTimesG 2026/06/05 19:15:46",
])

APOSTROPHE_SITE = ("heres-apostrophe", "here's", 1, ["here’s", "heres", "here`s"])

ALL_SINGLE_SITES = MAIN_SITES + HEAD_SITES + [AUTHOR_SITE, APOSTROPHE_SITE]


def site_span(site):
    name, phrase, occurrence, alts = site
    start = -1
    for _ in range(occurrence):
        start = BASE.find(phrase, start + 1)
        assert start >= 0, f"phrase not found for site {name}"
    return start


def apply_devs(devs):
    """Apply (site, alt) deviations to BASE by descending span start.

    Returns None if a span was destroyed by an overlapping deviation.
    """
    global OVERLAP_SKIPS
    ordered = sorted(devs, key=lambda dev: site_span(dev[0]), reverse=True)
    text = BASE
    for site, alt in ordered:
        name, phrase, occurrence, alts = site
        start = site_span(site)
        if text[start:start + len(phrase)] != phrase:
            OVERLAP_SKIPS += 1
            return None
        text = text[:start] + alt + text[start + len(phrase):]
    return text


# --- deleted whitepaper sentences and phrase variants ---

MAJORITY_SENTENCES = [
    "As long as a majority of CPU power is controlled by nodes that are not "
    "cooperating to attack the network, they'll generate the longest chain "
    "and outpace attackers.",
    "As long as a majority of CPU power is controlled by nodes that are not "
    "cooperating to attack the network, they will generate the longest chain "
    "and outpace attackers.",
    "As long as a majority of CPU power is controlled by nodes that are not "
    "cooperating to attack the network, they'll generate the longest "
    "proof-of-work chain and outpace attackers.",
    "As long as a majority of CPU power is controlled by nodes that are not "
    "cooperating to attack the network, they'll generate the longest "
    "proof-of-equivalence chain and outpace attackers.",
    "As long as a majority of the CPU power is controlled by nodes that are "
    "not cooperating to attack the network, they'll generate the longest "
    "chain and outpace attackers.",
    "As long as a majority of hashing power is controlled by nodes that are "
    "not cooperating to attack the network, they'll generate the longest "
    "chain and outpace attackers.",
]

TAIL_SENTENCES = [
    "Messages are broadcast on a best effort basis, and nodes can leave and "
    "rejoin the network at will, accepting the longest proof-of-work chain "
    "as proof of what happened while they were gone.",
    "Messages are broadcast on a best effort basis, and nodes can leave and "
    "rejoin the network at will, accepting the longest proof-of-equivalence "
    "chain as proof of what happened while they were gone.",
    "Messages are broadcast on a best-effort basis, and nodes can leave and "
    "rejoin the network at will, accepting the longest proof-of-work chain "
    "as proof of what happened while they were gone.",
    "Messages are broadcast on a best effort basis, and nodes can leave and "
    "re-join the network at will, accepting the longest proof-of-work chain "
    "as proof of what happened while they were gone.",
]

CHAIN_PHRASES = [
    "serves the longest chain.",
    "serves as proof of the longest chain.",
    "came from the largest pool of CPU power.",
    "serves the chain with CPU power.",
    "is the longest chain.",
    "serves the longest proof-of-work chain.",
    "serves the longest proof-of-equivalence chain.",
    "outpaces attackers.",
]

VOCAB = [
    "purely", "peer-to-peer", "version", "electronic", "cash", "allow",
    "online", "payments", "sent", "directly", "party", "another", "without",
    "going", "through", "financial", "institution", "Digital", "signatures",
    "provide", "part", "solution", "main", "benefits", "lost", "trusted",
    "third", "required", "prevent", "double-spending", "propose", "problem",
    "using", "network", "timestamps", "transactions", "hashing", "them",
    "into", "ongoing", "chain", "hash-based", "proof-of-work", "forming",
    "record", "cannot", "changed", "redoing", "itself", "serves", "proof",
    "sequence", "events", "witnessed", "came", "from", "largest", "pool",
    "CPU", "power", "long", "majority", "controlled", "nodes", "cooperating",
    "attack", "generate", "longest", "outpace", "attackers", "requires",
    "minimal", "structure", "Messages", "broadcast", "best", "effort",
    "basis", "leave", "rejoin", "will", "accepting", "happened", "while",
    "gone",
]


def insert_sentence(text, sentence, position):
    if position == "after-structure":
        return text.replace("minimal structure. =================",
                            "minimal structure. " + sentence + " =================", 1)
    if position == "after-separator":
        return text.replace("================= The kTimesG",
                            "================= " + sentence + " The kTimesG", 1)
    if position == "after-chain":
        return text.replace("serves the chain. The network itself",
                            "serves the chain. " + sentence + " The network itself", 1)
    if position == "replace-headline-block":
        cut = text.index("minimal structure.") + len("minimal structure.")
        return text[:cut] + " " + sentence
    raise ValueError(position)


def plural_toggle(token):
    if token.endswith("s"):
        return token[:-1]
    if token[-1] in ".,":
        return token[:-1] + "s" + token[-1]
    return token + "s"


def main():
    global A_POINT
    started = time.time()
    build_table()
    A_POINT = a_point()

    # KATs
    kat_bad = 0
    for scalar in (0, 1, 2, 12345, oracle.N - 1):
        if jac_to_affine(window_mul(scalar)) != oracle.mul_jac(scalar):
            kat_bad += 1
            print(f"KAT-FAILURE window-mul scalar={scalar}")
    target_point = oracle.decompress(oracle.TARGET_PUBKEY)
    if hit_check_jac((target_point[0], target_point[1], 1), TARGET_X, TARGET_PARITY) != 2:
        kat_bad += 1
        print("KAT-FAILURE hit-test target")
    flipped = (target_point[0], oracle.P - target_point[1], 1)
    if hit_check_jac(flipped, TARGET_X, TARGET_PARITY) != 1:
        kat_bad += 1
        print("KAT-FAILURE hit-test parity-flip")
    print(f"KAT window-mul and hit-test bad={kat_bad}")

    tokens = BASE.split(" ")
    sep_index = tokens.index("=================")
    print(f"tokens={len(tokens)} abstract_tokens={sep_index} vocab={len(VOCAB)}")
    print(f"main_sites={len(MAIN_SITES)} head_sites={len(HEAD_SITES)} canon_sites={len(CANON)}")

    # Seed dedup with the base text at every layout used (already dead).
    seeded = 0
    for layout in L6 + L_SEP:
        z = oracle.message_z(apply_layout(BASE, layout))
        if z not in SEEN:
            SEEN.add(z)
            seeded += 1
    print(f"seeded_base_layouts={seeded}")

    # a_single_site: 144 alternatives x (6 layouts + 2 separator-line)
    for site in ALL_SINGLE_SITES:
        name, phrase, occurrence, alts = site
        for alt in alts:
            text = apply_devs([(site, alt)])
            if text is not None:
                check_layouts("a_single_site", f"site={name} alt={alt!r}", text, L6 + L_SEP)

    # b_canonical_subsets: sizes 2/3/10/11/12/13 of 13 canonical reverts
    for size in (2, 3, 10, 11, 12, 13):
        for combo in itertools.combinations(CANON, size):
            devs = [(MAIN_SITES[i], MAIN_SITES[i][3][0]) for i in combo]
            text = apply_devs(devs)
            names = "+".join(MAIN_SITES[i][0] for i in combo)
            if text is not None:
                check_layouts("b_canonical_subsets", f"size={size} sites={names}", text, L2)

    # c_two_deviation: main-site pairs, first 3 alts each, prime layout
    for first, second in itertools.combinations(MAIN_SITES, 2):
        for alt_first in first[3][:3]:
            for alt_second in second[3][:3]:
                text = apply_devs([(first, alt_first), (second, alt_second)])
                if text is not None:
                    desc = f"pair={first[0]}:{alt_first!r}+{second[0]}:{alt_second!r}"
                    check_layouts("c_two_deviation", desc, text, L1)
    # canonical abstract revert x headline / author deviation
    for i in CANON:
        site = MAIN_SITES[i]
        for other in HEAD_SITES + [AUTHOR_SITE]:
            for alt in other[3]:
                text = apply_devs([(site, site[3][0]), (other, alt)])
                if text is not None:
                    desc = f"canon={site[0]}+{other[0]}:{alt!r}"
                    check_layouts("c_two_deviation", desc, text, L1)

    # d_token_mutations
    for i, token in enumerate(tokens):
        variants = [
            ("delete", tokens[:i] + tokens[i + 1:]),
            ("duplicate", tokens[:i + 1] + [token] + tokens[i + 1:]),
            ("lower", tokens[:i] + [token.lower()] + tokens[i + 1:]),
            ("upper", tokens[:i] + [token.upper()] + tokens[i + 1:]),
            ("plural", tokens[:i] + [plural_toggle(token)] + tokens[i + 1:]),
        ]
        for op, mutated in variants:
            check_layouts("d_token_mutations", f"op={op} index={i} token={token!r}",
                          " ".join(mutated), L2)
    for i in range(len(tokens) - 1):
        swapped = tokens[:i] + [tokens[i + 1], tokens[i]] + tokens[i + 2:]
        check_layouts("d_token_mutations", f"op=swap index={i}", " ".join(swapped), L2)
        deleted = tokens[:i] + tokens[i + 2:]
        check_layouts("d_token_mutations", f"op=delete-pair index={i}",
                      " ".join(deleted), L2)

    # e_vocab_replace: abstract tokens x whitepaper vocabulary, prime layout
    for i in range(sep_index):
        token = tokens[i]
        suffix = token[-1] if token[-1] in ".," else ""
        for word in VOCAB:
            mutated = tokens[:i] + [word + suffix] + tokens[i + 1:]
            check_layouts("e_vocab_replace", f"index={i} token={token!r} word={word!r}",
                          " ".join(mutated), L1)

    # f_insertions
    positions = ["after-structure", "after-separator", "after-chain",
                 "replace-headline-block"]
    for label, sentences in (("majority", MAJORITY_SENTENCES), ("tail", TAIL_SENTENCES)):
        for j, sentence in enumerate(sentences):
            for position in positions:
                text = insert_sentence(BASE, sentence, position)
                check_layouts("f_insertions", f"sentence={label}{j} pos={position}",
                              text, L4)
    for j, majority in enumerate((MAJORITY_SENTENCES[0], MAJORITY_SENTENCES[3])):
        for k, tail in enumerate((TAIL_SENTENCES[0], TAIL_SENTENCES[1])):
            if j != k:
                continue
            for position in ("after-structure", "replace-headline-block"):
                text = insert_sentence(BASE, majority + " " + tail, position)
                check_layouts("f_insertions", f"sentence=both{j} pos={position}", text, L4)
    for phrase in CHAIN_PHRASES:
        text = BASE.replace("serves the chain.", phrase, 1)
        check_layouts("f_insertions", f"chain-phrase={phrase!r}", text, L4)
    canon_text = apply_devs([(MAIN_SITES[i], MAIN_SITES[i][3][0]) for i in CANON])
    if canon_text is not None:
        both = MAJORITY_SENTENCES[0] + " " + TAIL_SENTENCES[0]
        for position in ("after-structure", "replace-headline-block"):
            text = insert_sentence(canon_text, both, position)
            check_layouts("f_insertions", f"sentence=full-original pos={position}",
                          text, L4)

    # g_punct_subsets
    comma_sites = [i for i, ch in enumerate(BASE) if BASE.startswith(", ", i)]
    period_sites = [i for i, ch in enumerate(BASE) if BASE.startswith(". ", i)]
    hyphen_sites = [i for i, ch in enumerate(BASE) if ch == "-"]
    print(f"comma_sites={len(comma_sites)} period_sites={len(period_sites)} "
          f"hyphen_sites={len(hyphen_sites)}")

    def punct_subset(sites, replacement, mask):
        chars = list(BASE)
        for bit, pos in enumerate(sites):
            if (mask >> bit) & 1:
                chars[pos] = replacement
        return "".join(chars)

    for mask in range(1, 1 << len(comma_sites)):
        check_layouts("g_punct_subsets", f"comma-remove mask={mask}",
                      punct_subset(comma_sites, "", mask), L2)
    for mask in range(1, 1 << len(period_sites)):
        check_layouts("g_punct_subsets", f"period-to-comma mask={mask}",
                      punct_subset(period_sites, ",", mask), L2)
        check_layouts("g_punct_subsets", f"period-to-semicolon mask={mask}",
                      punct_subset(period_sites, ";", mask), L2)
    for mask in range(1, 1 << len(hyphen_sites)):
        check_layouts("g_punct_subsets", f"hyphen-to-space mask={mask}",
                      punct_subset(hyphen_sites, " ", mask), L2)
        check_layouts("g_punct_subsets", f"hyphen-delete mask={mask}",
                      punct_subset(hyphen_sites, "", mask), L1)

    # h_case
    starts = [i for i, token in enumerate(tokens)
              if token[0].isalpha() and token[0].isupper()
              and (i == 0 or tokens[i - 1].endswith("."))]
    print(f"sentence_starts={len(starts)}")
    for mask in range(1, 1 << len(starts)):
        mutated = list(tokens)
        for bit, i in enumerate(starts):
            if (mask >> bit) & 1:
                mutated[i] = mutated[i][0].lower() + mutated[i][1:]
        check_layouts("h_case", f"sentence-lower mask={mask}", " ".join(mutated), L1)
    for label, text in (("all-lower", BASE.lower()), ("all-upper", BASE.upper()),
                        ("all-title", BASE.title())):
        check_layouts("h_case", label, text, L2)
    headline = "Bitcoin has worst weekly fall since 2022"
    for label, variant in (("headline-title", headline.title()),
                           ("headline-upper", headline.upper()),
                           ("headline-lower", headline.lower())):
        check_layouts("h_case", label, BASE.replace(headline, variant, 1), L2)

    total_gen = 0
    total_unique = 0
    total_skipped = 0
    for family in sorted(GEN):
        print(f"family={family} generated={GEN[family]} "
              f"unique_tried={COUNTS.get(family, 0)} skipped_seen={SKIPPED.get(family, 0)}")
        total_gen += GEN[family]
        total_unique += COUNTS.get(family, 0)
        total_skipped += SKIPPED.get(family, 0)
    print(f"total_generated={total_gen} total_unique_tried={total_unique} "
          f"total_skipped_seen={total_skipped} overlap_skips={OVERLAP_SKIPS}")
    print(f"cross_checked={CROSS_DONE} cross_bad={CROSS_BAD} kat_bad={kat_bad}")
    print(f"hits={HITS} x_only={X_ONLY} elapsed={time.time() - started:.1f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
