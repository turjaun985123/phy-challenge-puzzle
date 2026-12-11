#!/usr/bin/env python3
"""Seat 006: exact signed-text bytes, NEW dimensions only.

Already dead (CI run 48821213895): all 8192 space/LF joiner layouts over
oracle.SEGMENTS x single-LF-after-online x trailing-LF x curly apostrophe.
This script does NOT repeat those. Every family below carries at least one
feature outside that space (double LF, CRLF/CR/tab joiners, separator count
!= 17 or non-space separator surroundings combined with double-LF-after-
online, punctuation/headline/date changes, non-standard digest, or
whitepaper-diff scalars).

Evidence fetched 2026-12-11 from https://bitcointalk.org/index.php?topic=5584952.0
OP (rendered): title "Phy Challenge"; first line ends "...would allow online",
then a BLANK LINE, then "payments to be sent ... no hashing. " then the
signature on the next line, then the image link. So the prime candidate is
double-LF after "online" (the "extra LF" that "cannot simply be removed"),
which the dead 8192 search never tried (it tried single LF there).

Recovery uses the Jacobian trick of oracle.find_signed_layout: precompute
A = r^-1 * s * R once per recid; per variant one mul_jac for (z*r^-1)*G.
Never prints a hitting scalar; prints HIT + description + count only.
Deterministic, pure stdlib, no network.
"""
import difflib
import hashlib
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "tools"))
import oracle  # noqa: E402

SEG = oracle.SEGMENTS
BASE = oracle.SIGNED_TEXT
HEADER, R, S = oracle.decode_signature()
R_INV = oracle.inv(R, oracle.N)
TARGET_X = int.from_bytes(oracle.TARGET_PUBKEY[1:], "big")
TARGET_PARITY = oracle.TARGET_PUBKEY[0] & 1

_A_CACHE = {}


def a_point(recid):
    """r^-1 * s * R for the given recovery id (cached; header 39 => recid 0)."""
    if recid not in _A_CACHE:
        x = R + (recid // 2) * oracle.N
        y = pow((pow(x, 3, oracle.P) + 7) % oracle.P,
                (oracle.P + 1) // 4, oracle.P)
        if (y & 1) != (recid & 1):
            y = oracle.P - y
        _A_CACHE[recid] = oracle.mul_jac(S * R_INV % oracle.N, (x, y))
    return _A_CACHE[recid]


SEEN = set()
COUNTS = {}
HITS = 0


def check_z(family, desc, z, recid=0):
    """Recover Q = A - (z*r^-1)*G; compare with target. Count unique tries."""
    key = (recid, z)
    if key in SEEN:
        return
    SEEN.add(key)
    COUNTS[family] = COUNTS.get(family, 0) + 1
    q = oracle.add(a_point(recid), oracle.mul_jac(oracle.N - (z * R_INV % oracle.N)))
    if q is not None and q[0] == TARGET_X and (q[1] & 1) == TARGET_PARITY:
        global HITS
        HITS += 1
        print(f"HIT family={family} desc={desc} recid={recid} "
              f"recovered={oracle.TARGET_PUBKEY.hex()} count={HITS}")


def check_text(family, desc, text):
    check_z(family, desc, oracle.message_z(text))


def build(joins, online_break=" ", segments=None):
    """Join segments with the given joiner list; set the break after 'online'."""
    segs = SEG if segments is None else segments
    text = segs[0]
    for i, joiner in enumerate(joins):
        text += joiner + segs[i + 1]
    if online_break != " ":
        text = text.replace("would allow online ",
                            "would allow online" + online_break, 1)
    return text


def family_prime():
    """Fetched-OP layout: blank line after 'online', tail/curly variants."""
    for online in ("\n\n", "\n\n ", " \n\n", "\r\n\r\n"):
        for trailing in ("", "\n", " ", " \n", "\n\n", "\r\n"):
            for curly in (False, True):
                text = build([" "] * 10, online)
                if curly:
                    text = text.replace("here's", "here’s")
                check_text("prime_op_layout",
                           f"online={online!r} trailing={trailing!r} curly={curly}",
                           text + trailing)


def family_a_joiners():
    joins_n = len(SEG) - 1
    # A1: double-LF paragraph breaks: each join space or \n\n, online=\n\n.
    for mask in range(1 << joins_n):
        joins = ["\n\n" if (mask >> i) & 1 else " " for i in range(joins_n)]
        check_text("a_doublelf_subsets", f"mask={mask:010b}",
                   build(joins, "\n\n"))
    # A2: single-LF vs double-LF paragraph joins, online=\n\n.
    for mask in range(1 << joins_n):
        joins = ["\n\n" if (mask >> i) & 1 else "\n" for i in range(joins_n)]
        check_text("a_lf_vs_doublelf_subsets", f"mask={mask:010b}",
                   build(joins, "\n\n"))
    # A3: CRLF joins: each join space or \r\n, online=\r\n\r\n (blank line).
    for mask in range(1 << joins_n):
        joins = ["\r\n" if (mask >> i) & 1 else " " for i in range(joins_n)]
        check_text("a_crlf_subsets", f"mask={mask:010b}",
                   build(joins, "\r\n\r\n"))
    # A4: other joiners (CR, tab, LF+space, space+LF, double space, LF+tab,
    # double CRLF): uniform, single deviation from all-space, single
    # deviation from all-LF. Online break fixed to evidenced \n\n.
    for joiner in ("\r", "\t", "\n ", " \n", "  ", "\n\t", "\r\n\r\n"):
        check_text("a_other_joiners", f"uniform {joiner!r}",
                   build([joiner] * joins_n, "\n\n"))
        for i in range(joins_n):
            joins = [" "] * joins_n
            joins[i] = joiner
            check_text("a_other_joiners", f"space-base join{i}={joiner!r}",
                       build(joins, "\n\n"))
            joins = ["\n"] * joins_n
            joins[i] = joiner
            check_text("a_other_joiners", f"lf-base join{i}={joiner!r}",
                       build(joins, "\n\n"))


def family_b_separator():
    """Separator '=' count 1..32 x surroundings x trailing, online=\n\n.

    Oracle text separator length is printed in main() for verification.
    """
    surroundings = [(" ", " "), ("\n", "\n"), (" ", "\n"), ("\n", " "),
                    ("", ""), ("\n\n", "\n\n"), (" ", "\n\n"), ("\n\n", " ")]
    for count in range(1, 33):
        segs = list(SEG)
        segs[6] = "=" * count
        for before, after in surroundings:
            joins = [" "] * 10
            joins[5] = before   # join before separator segment
            joins[6] = after    # join after separator segment
            for trailing in ("", "\n", " "):
                check_text("b_separator",
                           f"eq={count} before={before!r} after={after!r} "
                           f"trailing={trailing!r}",
                           build(joins, "\n\n", segs) + trailing)


def family_c_punctuation():
    online_double = build([" "] * 10, "\n\n")
    # C1: double-space-after-period subsets (internal '. ' sites), online=\n\n.
    sites = [i for i in range(len(online_double))
             if online_double.startswith(". ", i)]
    print(f"c1 double-space sites={len(sites)} at {sites}")
    for mask in range(1 << len(sites)):
        chars = list(online_double)
        # insert from the right so earlier indices stay valid
        for j in range(len(sites) - 1, -1, -1):
            if (mask >> j) & 1:
                chars.insert(sites[j] + 2, " ")
        for trailing in ("", "\n"):
            check_text("c_double_space_subsets",
                       f"mask={mask:b} trailing={trailing!r}",
                       "".join(chars) + trailing)
    # C2: end punctuation / period+LF hint, apostrophe and quote variants.
    endings = ["hashing.", "hashing", "hashing..", "hashing.\n", "hashing. ",
               "hashing \n", "hashing.\n\n", "hashing.\r\n", "hashing!",
               "hashing...", "hashing.\t"]
    for ending in endings:
        for online in (" ", "\n\n"):
            text = build([" "] * 10, online)
            text = text[: -len("hashing.")] + ending
            check_text("c_endings", f"online={online!r} ending={ending!r}", text)
    apostrophes = ["here's", "here’s", "here`s", "heres", "here‘s",
                   "hereʼs"]
    for apo in apostrophes:
        for online in (" ", "\n\n"):
            check_text("c_apostrophe", f"online={online!r} apo={apo!r}",
                       build([" "] * 10, online).replace("here's", apo))
    for wrap in (('"', '"'), ("“", "”"), ("'", "'"), ("[", "]")):
        for online in (" ", "\n\n"):
            check_text("c_wrapped", f"online={online!r} wrap={wrap!r}",
                       wrap[0] + build([" "] * 10, online) + wrap[1])
    # C3: headline prepended. Title 'Phy Challenge' is evidenced (fetched OP
    # title); exact joiner/casing variants are labelled guesses.
    headlines = ["Phy Challenge", "Phy challenge", "PHY CHALLENGE",
                 "Phy Challenge.", "[Phy Challenge]", "Phy Challenge:"]
    for head in headlines:
        for joiner in ("\n", "\n\n", " ", ": ", " - ", "\r\n"):
            for online in (" ", "\n\n"):
                check_text("c_headline",
                           f"head={head!r} joiner={joiner!r} online={online!r}",
                           head + joiner + build([" "] * 10, online))
    # C4: author/date line formats and kTimesG casing (guesses around the
    # evidenced 'The kTimesG 2026/06/05').
    author_lines = [
        "The kTimesG 2026-06-05", "The kTimesG 2026.06.05",
        "The kTimesG 05/06/2026", "The kTimesG 06/05/2026",
        "The kTimesG June 05, 2026", "The kTimesG June 5, 2026",
        "The kTimesG 2026/6/5", "The kTimesG 2026-6-5",
        "The kTimesG 2026/06/05 19:15:46", "kTimesG 2026/06/05",
        "- kTimesG 2026/06/05", "The KTimesG 2026/06/05",
        "The ktimesg 2026/06/05", "The kTimesG, 2026/06/05",
        "The kTimesG (2026/06/05)", "kTimesG", "The kTimesG",
        "2026/06/05", "The kTimesG 2026/05/06",
    ]
    for line in author_lines:
        segs = list(SEG)
        segs[7] = line
        for online in (" ", "\n\n"):
            check_text("c_author_date", f"line={line!r} online={online!r}",
                       build([" "] * 10, online, segs))
    # C5: appended signature / image markup (evidenced OP lines after the
    # text: corrected signature, then talkimg link). 'Complete text' could
    # include them; joiner variants are guesses.
    sig_fixed = oracle.PUZZLE["signature_b64_corrected"]
    sig_first = oracle.PUZZLE["signature_b64_as_first_posted"]
    appends = [sig_fixed, sig_fixed.rstrip("="), sig_first,
               "https://www.talkimg.com/image/UrS0Mq",
               "[img]https://www.talkimg.com/images/2026/06/05/UrS0Mq.png[/img]",
               sig_fixed + "\nhttps://www.talkimg.com/image/UrS0Mq"]
    for app in appends:
        for joiner in ("\n", " ", " \n", "\n\n"):
            for online in (" ", "\n\n"):
                check_text("c_appended", f"app={app[:24]!r} joiner={joiner!r} "
                           f"online={online!r}",
                           build([" "] * 10, online) + joiner + app)
    # C6: leading whitespace / BOM with online=\n\n.
    for lead in ("\n", " ", "\n\n", "\ufeff", "\t", "\r\n"):
        check_text("c_leading", f"lead={lead!r}", lead + online_double)
    # C7: truncation subsets: abstract only, headline part only, segment
    # prefixes/suffixes, under space/LF joins and online space/double-LF.
    spans = [(0, 6), (7, 11), (0, 7), (6, 11), (8, 11), (0, 1), (10, 11)]
    spans += [(0, k) for k in range(2, 11)]
    spans += [(k, 11) for k in range(1, 10)]
    for start, end in spans:
        for joiner in (" ", "\n", "\n\n"):
            for online in (" ", "\n\n"):
                text = joiner.join(SEG[start:end])
                if online != " " and "would allow online " in text:
                    text = text.replace("would allow online ",
                                        "would allow online" + online, 1)
                check_text("c_truncations",
                           f"span={start}:{end} joiner={joiner!r} "
                           f"online={online!r}", text)


def digest_variants(text):
    """Yield (name, z) for non-standard digest constructions."""
    msg = text.encode()
    prefix = b"\x18Bitcoin Signed Message:\n"

    def h(data):
        return hashlib.sha256(data).digest()

    def z_of(data):
        return int.from_bytes(data, "big")

    yield "single-sha256-prefixed", z_of(h(prefix + oracle._varint(len(msg)) + msg))
    yield "sha256d-no-prefix", z_of(h(h(msg)))
    yield "single-sha256-no-prefix", z_of(h(msg))
    yield "single-sha256-prefix-no-varint", z_of(h(prefix + msg))
    yield "sha256d-prefix-no-varint", z_of(h(h(prefix + msg)))
    yield "prefix-no-length-byte", z_of(h(h(b"Bitcoin Signed Message:\n"
                                            + oracle._varint(len(msg)) + msg)))
    yield "prefix-no-lf", z_of(h(h(b"\x18Bitcoin Signed Message:"
                                     + oracle._varint(len(msg)) + msg)))
    yield "prefix-electrum-style", z_of(h(h(b"\x18Bitcoin Signed Message:\n"
                                              + oracle._varint(len(msg)) + msg)))
    yield "varint-as-ascii-len", z_of(h(h(prefix + str(len(msg)).encode() + msg)))
    yield "len-le64", z_of(h(h(prefix + len(msg).to_bytes(8, "little") + msg)))
    yield "len-be32", z_of(h(h(prefix + len(msg).to_bytes(4, "big") + msg)))
    yield "digest-little-endian", int.from_bytes(
        h(h(prefix + oracle._varint(len(msg)) + msg)), "little")
    yield "raw-text-int-mod-n", int.from_bytes(msg, "big") % oracle.N
    yield "raw-first32", z_of(msg[:32])
    yield "raw-last32", z_of(msg[-32:])
    yield "sha256d-msg-plus-lf", z_of(h(h(prefix + oracle._varint(len(msg) + 1)
                                            + msg + b"\n")))


def family_d_digests():
    texts = [
        ("base-space", BASE),
        ("online-single-lf", build([" "] * 10, "\n")),
        ("online-double-lf", build([" "] * 10, "\n\n")),
        ("online-double-lf-trailing-lf", build([" "] * 10, "\n\n") + "\n"),
        ("trailing-lf", BASE + "\n"),
        ("all-lf-joins", build(["\n"] * 10, "\n")),
        ("all-crlf-joins", build(["\r\n"] * 10, "\r\n")),
        ("sep-own-line", build([" ", " ", " ", " ", " ", "\n", "\n",
                                " ", " ", " "], "\n\n")),
        ("headline-lf", "Phy Challenge\n" + build([" "] * 10, "\n\n")),
        ("curly-online-double",
         build([" "] * 10, "\n\n").replace("here's", "here’s")),
        ("double-space-periods", BASE.replace(". ", ".  ")),
        ("no-final-period", BASE[:-1]),
    ]
    for tname, text in texts:
        for dname, z in digest_variants(text):
            # electrum-style is byte-identical to standard: dedup by z will
            # skip it against earlier standard checks only if same z seen;
            # it is kept to document the equivalence explicitly.
            check_z("d_digests", f"text={tname} digest={dname}", z)
        # BIP137 header interpretations: same z, recid 0..3 (27..30 legacy
        # compressed and 31..34 / 35..38 / 39..42 all collapse to recid).
        z = oracle.message_z(text)
        for recid in (1, 2, 3):
            check_z("d_recid", f"text={tname} recid={recid}", z, recid=recid)


# Original whitepaper abstract, from memory of the Bitcoin whitepaper
# (Satoshi Nakamoto, 2008); labelled source, not fetched in this seat.
ORIGINAL_ABSTRACT = (
    "A purely peer-to-peer version of electronic cash would allow online "
    "payments to be sent directly from one party to another without going "
    "through a financial institution. Digital signatures provide part of "
    "the solution, but the main benefits are lost if a trusted third party "
    "is still required to prevent double-spending. We propose a solution to "
    "the problem using a peer-to-peer network. The network timestamps "
    "transactions by hashing them into an ongoing chain of hash-based "
    "proof-of-work, forming a record that cannot be changed without "
    "redoing the proof-of-work. The chain itself serves as proof of the "
    "sequence of events witnessed, and proof that it came from the largest "
    "pool of CPU power. As long as a majority of CPU power is controlled "
    "by nodes that are not cooperating to attack the network, they'll "
    "generate the longest chain and outpace attackers. The network "
    "requires minimal structure. Messages are broadcast on a best-effort "
    "basis, and nodes can leave and rejoin the network at will, accepting "
    "the longest proof-of-work chain as proof of what happened while they "
    "were gone."
)

PARODY_ABSTRACT = " ".join(SEG[:6])  # up to 'minimal structure.'


def letters(word):
    return sum(1 for ch in word if ch.isalpha())


def family_e_diff_scalars():
    orig_words = ORIGINAL_ABSTRACT.split()
    parody_words = PARODY_ABSTRACT.split()
    print(f"e original_words={len(orig_words)} parody_words={len(parody_words)}")
    matcher = difflib.SequenceMatcher(a=orig_words, b=parody_words,
                                      autojunk=False)
    swaps = []
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal":
            continue
        swaps.append((tag, i1, i2, j1, j2))
        print(f"e diff {tag} orig[{i1}:{i2}]={' '.join(orig_words[i1:i2])!r} "
              f"parody[{j1}:{j2}]={' '.join(parody_words[j1:j2])!r}")
    numbers = []
    phrases = []
    for tag, i1, i2, j1, j2 in swaps:
        o_phrase = " ".join(orig_words[i1:i2])
        p_phrase = " ".join(parody_words[j1:j2])
        phrases.append(p_phrase)
        numbers += [i1, j1, i2 - i1, j2 - j1,
                    sum(letters(w) for w in orig_words[i1:i2]),
                    sum(letters(w) for w in parody_words[j1:j2])]
        numbers += [letters(w) for w in parody_words[j1:j2]]
    numbers += [len(orig_words), len(parody_words), len(BASE),
                len(SEG[6]), len(swaps)]
    candidates = {}

    def add(name, value):
        if isinstance(value, int) and 1 <= value < oracle.N:
            candidates.setdefault(value, name)

    for idx, num in enumerate(numbers):
        add(f"number[{idx}]={num}", num)
    add("sum-numbers", sum(numbers))
    prod = 1
    for num in numbers:
        if num:
            prod = prod * num % oracle.N
    add("product-numbers-mod-n", prod)
    for name, seq in (("numbers-decimal-concat", numbers),
                      ("numbers-reversed-decimal-concat", numbers[::-1])):
        add(name, int("".join(str(n) for n in seq)) % oracle.N)
        add(name + "-bytes-be",
            int.from_bytes(bytes(n % 256 for n in seq), "big") % oracle.N)
        add(name + "-bytes-le",
            int.from_bytes(bytes(n % 256 for n in seq), "little") % oracle.N)
    for phrase in phrases:
        if phrase:
            add(f"ascii-int {phrase[:20]!r}",
                int.from_bytes(phrase.encode(), "big") % oracle.N)
            a1z26 = "".join(str(ord(ch.lower()) - 96) for ch in phrase
                            if ch.isalpha())
            if a1z26:
                add(f"a1z26 {phrase[:20]!r}", int(a1z26) % oracle.N)
    joined = " ".join(p for p in phrases if p)
    add("ascii-int-joined-swaps",
        int.from_bytes(joined.encode(), "big") % oracle.N)
    print(f"e scalar_candidates={len(candidates)}")
    # Check each candidate as d directly, and as k under two candidate z
    # values (base text; prime online-double-lf text). A k-hit under the
    # wrong z would be missed: labelled limitation, layout first.
    z_values = [oracle.message_z(BASE),
                oracle.message_z(build([" "] * 10, "\n\n"))]
    for value, name in sorted(candidates.items()):
        point = oracle.mul_jac(value)
        COUNTS["e_scalar_as_d"] = COUNTS.get("e_scalar_as_d", 0) + 1
        if (point is not None and point[0] == TARGET_X
                and (point[1] & 1) == TARGET_PARITY):
            print(f"HIT family=e_scalar_as_d desc={name} count=1")
            globals().__setitem__("HITS", HITS + 1)
        for zi, z in enumerate(z_values):
            derived = (S * value - z) * R_INV % oracle.N
            COUNTS["e_scalar_as_k"] = COUNTS.get("e_scalar_as_k", 0) + 1
            if derived == 0:
                continue
            point = oracle.mul_jac(derived)
            if (point is not None and point[0] == TARGET_X
                    and (point[1] & 1) == TARGET_PARITY):
                print(f"HIT family=e_scalar_as_k desc={name} z_index={zi} "
                      f"count=1")
                globals().__setitem__("HITS", HITS + 1)


def main():
    print(f"separator_len_in_oracle_segments={len(SEG[6])} "
          f"eq_count_in_signed_text={BASE.count('=')}")
    print(f"base_len={len(BASE)} segments={len(SEG)}")
    family_prime()
    family_a_joiners()
    family_b_separator()
    family_c_punctuation()
    family_d_digests()
    family_e_diff_scalars()
    total = 0
    for family in sorted(COUNTS):
        print(f"family {family} unique_tried={COUNTS[family]}")
        total += COUNTS[family]
    print(f"total_unique_tried={total} hits={HITS}")
    print("HIT" if HITS else "hits=0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
