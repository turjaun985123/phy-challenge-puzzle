#!/usr/bin/env python3
"""Seat 124 (Batch 13): z uniqueness / residual-axes certificate.

Seat 116 recovered the exact signed text in CI: family
a_core_layouts, joins=1222, trail=0, recid=0.  The joins digits
index seat 116's joiner list [space, LF, blank line, CRLF blank
line] at its four sites (after "online", after
"minimal structure.", after the 17-character separator, after
"since 2022"), so the exact text is: single LF after "online",
blank lines at the other three sites, no trailing newline.

This seat re-derives that text from oracle.SIGNED_TEXT at the
same evidenced markers, asserts oracle.recover_pubkey on it
equals the target pubkey, seeds its z as the one known hit
(counted separately, never re-tested), then exhausts the
residual axes around the exact text that seat 116 families a-g
did not cover, because those families were built around the
all-blank-line wap2 core or around single sites only:

  a  single break substituted at every remaining word boundary
     of the exact text (seat 116's named residual: arbitrary
     boundaries crossed with the wap2 joins, here the exact
     joins), 8 break forms x 2 trailings;
  b  leading whitespace crossed with extended trailing
     whitespace (116 varied trailing only, 4 forms, no leading);
  c  per-site exact / CRLF / CR join subsets (116 had no
     single-CRLF or CR-only join at the "online" site);
  d  code-wrapper residues around the exact text (116 b wrapped
     the all-blank core, never the exact text);
  e  per-line indent / trailing-whitespace transforms;
  f  single-site join-residue forms outside 116 a/e grids;
  g  separator-line residues (116 never varied the separator);
  h  exact text plus signature-block / edit-note tails (116 c
     appended these to the all-blank core);
  i  sentence joins inside the paragraph around the exact
     joins (116 f sat on the all-blank core);
  j  headline / tail internal joins around the exact joins
     (116 g sat on the all-blank core);
  k  simultaneous blank-line-artifact grid around the exact
     joins (116 e sat on the all-blank core).

Certificate scope: uniqueness is certified only inside these
enumerated axes.  A generated variant whose z equals the known
z is counted as equivalence-class (byte-identical construction
vs distinct text with the same z, the latter printed in full);
any other unique variant recovering the target is a new hit
and is printed with its text.  Expected: exactly the known
hit, no distinct same-z text, no new hit.  The z / text are
publishable; no scalar is ever printed, never a WIF.

Recovery, window multiplier, Jacobian x-compare and KATs as
proven in seats 012/041/067/116.  Dedup by z.  Deterministic,
pure stdlib, no network, exit 0.  No local execution was
performed while writing this seat (CI-only law).
"""
import hashlib
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "tools"))
import oracle  # noqa: E402

BASE = oracle.SIGNED_TEXT
HEADER, R, S = oracle.decode_signature()
RECID = HEADER - 39
R_INV = oracle.inv(R, oracle.N)
TARGET_X = int.from_bytes(oracle.TARGET_PUBKEY[1:], "big")
TARGET_PARITY = oracle.TARGET_PUBKEY[0] & 1

SIG_EQ = oracle.PUZZLE["signature_b64_corrected"]
SIG_NOEQ = SIG_EQ[:-1]
SIG_FIRST = oracle.PUZZLE["signature_b64_as_first_posted"]
EDIT = '2026-07-30 edit: fixed BACKSPACE cat incident (missing "J" character)'
SEP = "=" * 17

# --- exact text re-derivation, same markers as seat 116 ---
assert BASE.count("would allow online ") == 1
_i = BASE.index("would allow online ")
P0 = BASE[:_i + len("would allow online")]
_rest = BASE[_i + len("would allow online "):]
assert _rest.count("minimal structure. ") == 1
_j = _rest.index("minimal structure. ")
P1 = _rest[:_j + len("minimal structure.")]
_rest2 = _rest[_j + len("minimal structure. "):]
assert _rest2.startswith(SEP + " ")
_rest3 = _rest2[len(SEP) + 1:]
assert _rest3.count("since 2022 ") == 1
_k = _rest3.index("since 2022 ")
HEAD = _rest3[:_k + len("since 2022")]
TAIL = _rest3[_k + len("since 2022 "):]
assert P0.endswith("online") and P1.startswith("payments")
assert HEAD.startswith("The kTimesG 2026/06/05 Bitcoin")
assert TAIL.startswith("looks bad") and TAIL.endswith("no hashing.")

PARTS = [P0, P1, SEP, HEAD, TAIL]
# joins=1222 decoded: LF, blank line, blank line, blank line.
EXACT_JOINS = ["\n", "\n\n", "\n\n", "\n\n"]
CRLF_JOINS = ["\r\n", "\r\n\r\n", "\r\n\r\n", "\r\n\r\n"]
CR_JOINS = ["\r", "\r\r", "\r\r", "\r\r"]
EXACT = (P0 + EXACT_JOINS[0] + P1 + EXACT_JOINS[1] + SEP +
         EXACT_JOINS[2] + HEAD + EXACT_JOINS[3] + TAIL)
assert " ".join(EXACT.split()) == BASE
assert EXACT.count("\n\n") == 3
assert EXACT.count("\n") == 7
assert EXACT.count("\r") == 0
assert EXACT.startswith("A purely P2P")
assert not EXACT.endswith("\n") and not EXACT.endswith(" ")
assert "  " not in EXACT
assert SIG_EQ.endswith("=") and SIG_NOEQ + "=" == SIG_EQ
assert SIG_FIRST == SIG_NOEQ[1:]

# The known hit, asserted against the oracle's own recovery.
Z_EXACT = oracle.message_z(EXACT)
assert oracle.recover_pubkey(EXACT) == oracle.TARGET_PUBKEY

# Remaining single-space word boundaries of the exact text.
BOUNDARIES = [idx for idx in range(len(EXACT)) if EXACT[idx] == " "]
assert len(BOUNDARIES) == EXACT.count(" ")
for _idx in BOUNDARIES:
    assert EXACT[_idx - 1] not in " \t\r\n"
    assert EXACT[_idx + 1] not in " \t\r\n"

# Sentence split of P1 and headline/tail internal splits, as 116.
SENTENCES = [part + "." for part in P1[:-1].split(". ")]
assert len(SENTENCES) == 6
assert " ".join(SENTENCES) == P1
assert HEAD.count("2026/06/05 ") == 1
_h = HEAD.index("2026/06/05 ")
H0 = HEAD[:_h + len("2026/06/05")]
H1 = HEAD[_h + len("2026/06/05 "):]
assert TAIL.count("in sight, ") == 1
_t = TAIL.index("in sight, ")
T0 = TAIL[:_t + len("in sight,")]
T1 = TAIL[_t + len("in sight, "):]
assert H0 + " " + H1 == HEAD and T0 + " " + T1 == TAIL

BREAK_FORMS = ["\n", "\n\n", " \n", "\n ", "\r\n", "\r\n\r\n",
               "\t", "  "]
LEADING = ["", "\n", "\n\n", " ", "  ", "\t", "\r\n", " \n", "\n "]
TRAILING_WS = ["", "\n", "\n\n", " ", "  ", "\t", "\r\n", " \n",
               "\n ", " \n\n", "\n\n\n"]
WRAP_PREFIXES = ["[code]", "[code]\n", "[code]\r\n", "[code] ",
                 "Code:\n", "Code:\n\n", "Code: ", "Code: --\n\n",
                 "```", "```\n", "```text\n", "<pre>", "<pre>\n",
                 "<code>", "[quote]\n", "--\n"]
WRAP_SUFFIXES = ["", "[/code]", "\n[/code]", "\r\n[/code]",
                 " [/code]", "\n--", "\n\n--", "```", "\n```",
                 "</pre>", "\n</pre>", "</code>", "[/quote]",
                 "\n[/quote]"]
JOIN_RESIDUES = ["\n\n\n", "\n\n\n\n", " \n ", "\n \n\n", "\t\n",
                 "\n\t", "\r\n\n", "\n\r\n", "  \n\n", "\n\n  "]
SEP_FORMS = ["=", "===", "=" * 16, "=" * 18, "=" * 34,
             " " + SEP, SEP + " ", SEP + "\t", "-" * 17, "_" * 17]
assert len(BREAK_FORMS) == 8
assert len(LEADING) == 9 and len(TRAILING_WS) == 11
assert len(WRAP_PREFIXES) == 16 and len(WRAP_SUFFIXES) == 14
assert len(JOIN_RESIDUES) == 10 and len(SEP_FORMS) == 10
for _form in JOIN_RESIDUES:
    assert _form not in EXACT_JOINS
for _form in SEP_FORMS:
    assert _form != SEP
for _form in BREAK_FORMS:
    assert _form != " "

_LINES = EXACT.split("\n")
assert len(_LINES) == 8
TRANSFORMS = [
    ("indent1_nonempty",
     "\n".join(" " + ln if ln else ln for ln in _LINES)),
    ("indent2_nonempty",
     "\n".join("  " + ln if ln else ln for ln in _LINES)),
    ("indent4_nonempty",
     "\n".join("    " + ln if ln else ln for ln in _LINES)),
    ("indent_tab_nonempty",
     "\n".join("\t" + ln if ln else ln for ln in _LINES)),
    ("indent1_all", "\n".join(" " + ln for ln in _LINES)),
    ("indent4_all", "\n".join("    " + ln for ln in _LINES)),
    ("trail_space_nonempty",
     "\n".join(ln + " " if ln else ln for ln in _LINES)),
    ("trail_space_all", "\n".join(ln + " " for ln in _LINES)),
    ("trail_tab_nonempty",
     "\n".join(ln + "\t" if ln else ln for ln in _LINES)),
    ("first_indent4", "    " + EXACT),
    ("last_indent4",
     "\n".join(_LINES[:-1] + ["    " + _LINES[-1]])),
    ("blank_space", EXACT.replace("\n\n", "\n \n")),
    ("blank_tab", EXACT.replace("\n\n", "\n\t\n")),
    ("blank_4space", EXACT.replace("\n\n", "\n    \n")),
    ("space_before_each_lf", EXACT.replace("\n", " \n")),
    ("tab_before_each_lf", EXACT.replace("\n", "\t\n")),
]
assert len(TRANSFORMS) == 16
for _name, _text in TRANSFORMS:
    assert _text != EXACT

SEEN = set()
GEN = {}
COUNTS = {}
SKIPPED = {}
KNOWN_HIT = 1
HITS = 0
X_ONLY = 0
EQUIV_GEN = 0
EQUIV_IDENTICAL = 0
EQUIV_DISTINCT = 0
CROSS_DONE = 0
CROSS_BAD = 0
KAT_BAD = 0
RECOVERY_CHECKS = 0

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
        for _i2 in range(WINDOW):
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


def a_point(recid):
    x = R + (recid // 2) * oracle.N
    y = pow((pow(x, 3, oracle.P) + 7) % oracle.P,
            (oracle.P + 1) // 4, oracle.P)
    if (y & 1) != (recid & 1):
        y = oracle.P - y
    return oracle.mul_jac(S * R_INV % oracle.N, (x, y))


A_POINTS = []


def hit_check_jac(q_jac, target_x, target_parity):
    if q_jac is None:
        return 0
    x, y, z = q_jac
    if x % oracle.P != target_x * (z * z % oracle.P) % oracle.P:
        return 0
    affine = jac_to_affine(q_jac)
    if (affine[1] & 1) == target_parity:
        return 2
    return 1


def z_bytes(raw):
    prefix = b"\x18Bitcoin Signed Message:\n"
    payload = prefix + oracle._varint(len(raw)) + raw
    digest = hashlib.sha256(hashlib.sha256(payload).digest()).digest()
    return int.from_bytes(digest, "big")


def check(family, desc, cand):
    global HITS, X_ONLY, CROSS_DONE, CROSS_BAD, RECOVERY_CHECKS
    global EQUIV_GEN, EQUIV_IDENTICAL, EQUIV_DISTINCT
    GEN[family] = GEN.get(family, 0) + 1
    z = oracle.message_z(cand)
    if z == Z_EXACT:
        EQUIV_GEN += 1
        if cand == EXACT:
            EQUIV_IDENTICAL += 1
        else:
            EQUIV_DISTINCT += 1
            print("EQUIV-DISTINCT family=" + family + " desc=" +
                  desc + " count=" + str(EQUIV_DISTINCT))
            print("EQUIV-DISTINCT-TEXT " + repr(cand))
        SKIPPED[family] = SKIPPED.get(family, 0) + 1
        return
    if z in SEEN:
        SKIPPED[family] = SKIPPED.get(family, 0) + 1
        return
    SEEN.add(z)
    COUNTS[family] = COUNTS.get(family, 0) + 1
    t = (-(z % oracle.N) * R_INV) % oracle.N
    t_point = window_mul(t)
    if CROSS_DONE < 32:
        CROSS_DONE += 1
        slow = oracle.add(A_POINTS[0], oracle.mul_jac(t))
        fast = jac_to_affine(
            oracle._jac_add((A_POINTS[0][0], A_POINTS[0][1], 1), t_point))
        if slow != fast:
            CROSS_BAD += 1
            print("KAT-FAILURE cross-check family=" + family +
                  " desc=" + desc)
    for recid in (0, 1):
        RECOVERY_CHECKS += 1
        q_jac = oracle._jac_add(
            (A_POINTS[recid][0], A_POINTS[recid][1], 1), t_point)
        verdict = hit_check_jac(q_jac, TARGET_X, TARGET_PARITY)
        if verdict == 2:
            HITS += 1
            print("HIT family=" + family + " desc=" + desc +
                  " recid=" + str(recid) +
                  " recovered=" + oracle.TARGET_PUBKEY.hex() +
                  " count=" + str(HITS))
            print("HIT-TEXT " + repr(cand))
        elif verdict == 1:
            X_ONLY += 1
            print("X-ONLY family=" + family + " desc=" + desc +
                  " recid=" + str(recid) + " count=" + str(X_ONLY))


def join_parts(joins):
    text = PARTS[0]
    for site in range(4):
        text += joins[site] + PARTS[site + 1]
    return text


def family_word_boundary_breaks():
    # a: one break substituted at each remaining word boundary
    # of the exact text, exact joins elsewhere.  The sentence
    # and headline/tail boundaries re-enter 116 f/g territory
    # only at the extra forms and on the exact joins.
    trailings = ["", "\n"]
    for bi, idx in enumerate(BOUNDARIES):
        for fi, form in enumerate(BREAK_FORMS):
            text = EXACT[:idx] + form + EXACT[idx + 1:]
            for ti, trailing in enumerate(trailings):
                check("a_word_boundary_breaks",
                      "boundary=" + str(bi) + " form=" + str(fi) +
                      " trail=" + str(ti),
                      text + trailing)


def family_leading_trailing():
    # b: leading whitespace crossed with extended trailing
    # whitespace around the exact text.
    for li, leading in enumerate(LEADING):
        for ti, trailing in enumerate(TRAILING_WS):
            check("b_leading_trailing",
                  "lead=" + str(li) + " trail=" + str(ti),
                  leading + EXACT + trailing)


def family_join_crlf_cr():
    # c: each exact join site independently kept, converted to
    # CRLF, or converted to CR-only; trailing LF/CRLF/CR forms.
    options = [EXACT_JOINS, CRLF_JOINS, CR_JOINS]
    trailings = ["", "\n", "\r\n", "\r"]
    for a in range(3):
        for b in range(3):
            for c in range(3):
                for d in range(3):
                    picks = [a, b, c, d]
                    joins = [options[picks[site]][site]
                             for site in range(4)]
                    text = join_parts(joins)
                    for ti, trailing in enumerate(trailings):
                        check("c_join_crlf_cr",
                              "picks=" + str(a) + str(b) + str(c) +
                              str(d) + " trail=" + str(ti),
                              text + trailing)


def family_code_wrappers_exact():
    # d: code-wrapper residues around the exact text, including
    # the 116 b chrome (which wrapped the all-blank core) plus
    # fence / HTML / quote residues 116 never generated.
    trailings = ["", "\n"]
    for pi, prefix in enumerate(WRAP_PREFIXES):
        for si, suffix in enumerate(WRAP_SUFFIXES):
            for ti, trailing in enumerate(trailings):
                check("d_code_wrappers_exact",
                      "prefix=" + str(pi) + " suffix=" + str(si) +
                      " trail=" + str(ti),
                      prefix + EXACT + suffix + trailing)


def family_line_whitespace():
    # e: per-line indent / trailing-whitespace transforms of
    # the exact text (browser copy / code-indent artifacts).
    trailings = ["", "\n"]
    for name, text in TRANSFORMS:
        for ti, trailing in enumerate(trailings):
            check("e_line_whitespace",
                  "transform=" + name + " trail=" + str(ti),
                  text + trailing)


def family_join_residues():
    # f: one join site at a time replaced by a residue form
    # outside the 116 a/e joiner grids, exact joins elsewhere.
    trailings = ["", "\n", " "]
    for site in range(4):
        for fi, form in enumerate(JOIN_RESIDUES):
            joins = list(EXACT_JOINS)
            joins[site] = form
            text = join_parts(joins)
            for ti, trailing in enumerate(trailings):
                check("f_join_residues",
                      "site=" + str(site) + " form=" + str(fi) +
                      " trail=" + str(ti),
                      text + trailing)


def family_separator_residues():
    # g: separator line varied, exact joins elsewhere.
    trailings = ["", "\n"]
    for fi, form in enumerate(SEP_FORMS):
        text = (P0 + EXACT_JOINS[0] + P1 + EXACT_JOINS[1] + form +
                EXACT_JOINS[2] + HEAD + EXACT_JOINS[3] + TAIL)
        for ti, trailing in enumerate(trailings):
            check("g_separator_residues",
                  "form=" + str(fi) + " trail=" + str(ti),
                  text + trailing)


def family_exact_plus_sig():
    # h: exact text plus signature block and edit-note tails,
    # the 116 c full-OP axis re-based on the exact text.
    joins = ["\n", "\n\n", " ", " \n"]
    sigs = [SIG_NOEQ, SIG_EQ, SIG_FIRST]
    wraps = ["SIG", "[code]SIG[/code]", "Code: SIG", "Code:\n\nSIG"]
    tails = ["", "\n", "\n\n" + EDIT]
    assert len(joins) == 4 and len(sigs) == 3
    assert len(wraps) == 4 and len(tails) == 3
    for ji, join in enumerate(joins):
        for gi, sig in enumerate(sigs):
            for wi, wrap in enumerate(wraps):
                sig_block = wrap.replace("SIG", sig)
                for ti, tail in enumerate(tails):
                    check("h_exact_plus_sig",
                          "join=" + str(ji) + " sig=" + str(gi) +
                          " wrap=" + str(wi) + " tail=" + str(ti),
                          EXACT + join + sig_block + tail)


def family_sentence_joins_exact():
    # i: five sentence joins inside the paragraph varied over
    # space / LF / blank line, exact joins elsewhere (116 f
    # sat on the all-blank core).
    joins = [" ", "\n", "\n\n"]
    trailings = ["", "\n"]
    for mask in range(3 ** 5):
        picks = []
        value = mask
        for _s in range(5):
            picks.append(value % 3)
            value //= 3
        body = SENTENCES[0]
        for si in range(5):
            body += joins[picks[si]] + SENTENCES[si + 1]
        text = (P0 + EXACT_JOINS[0] + body + EXACT_JOINS[1] + SEP +
                EXACT_JOINS[2] + HEAD + EXACT_JOINS[3] + TAIL)
        for ti, trailing in enumerate(trailings):
            check("i_sentence_joins_exact",
                  "mask=" + str(mask) + " trail=" + str(ti),
                  text + trailing)


def family_head_tail_exact():
    # j: headline / tail internal joins around the exact joins
    # (116 g sat on the all-blank core).
    joins = [" ", "\n", "\n\n", " \n"]
    trailings = ["", "\n", " ", " \n"]
    for a in range(4):
        for b in range(4):
            text = (P0 + EXACT_JOINS[0] + P1 + EXACT_JOINS[1] + SEP +
                    EXACT_JOINS[2] + H0 + joins[a] + H1 +
                    EXACT_JOINS[3] + T0 + joins[b] + T1)
            for ti, trailing in enumerate(trailings):
                check("j_head_tail_exact",
                      "joins=" + str(a) + str(b) +
                      " trail=" + str(ti),
                      text + trailing)


def family_join_artifact_grid():
    # k: simultaneous stray-space / CRLF artifact forms at all
    # four join sites around the exact joins (116 e sat on the
    # all-blank core; site 0 options are LF-site forms here).
    site0 = ["\n", " \n", "\n ", "\r\n", "\n\n"]
    blank = ["\n\n", "\n \n", " \n\n", "\n\n ", "\r\n\r\n"]
    trailings = ["", "\n"]
    assert len(site0) == 5 and len(blank) == 5
    for a in range(5):
        for b in range(5):
            for c in range(5):
                for d in range(5):
                    text = join_parts([site0[a], blank[b], blank[c],
                                       blank[d]])
                    for ti, trailing in enumerate(trailings):
                        check("k_join_artifact_grid",
                              "joins=" + str(a) + str(b) + str(c) +
                              str(d) + " trail=" + str(ti),
                              text + trailing)


def kats():
    global KAT_BAD
    if z_bytes(BASE.encode("utf-8")) != oracle.message_z(BASE):
        KAT_BAD += 1
        print("KAT-FAILURE byte-z vs message_z")
    if z_bytes(EXACT.encode("utf-8")) != Z_EXACT:
        KAT_BAD += 1
        print("KAT-FAILURE byte-z vs exact z")
    for scalar in (0, 1, 2, 12345, oracle.N - 1):
        got = jac_to_affine(window_mul(scalar))
        want = oracle.mul_jac(scalar)
        if got != want:
            KAT_BAD += 1
            print("KAT-FAILURE window_mul scalar=" + str(scalar))
    target = oracle.decompress(oracle.TARGET_PUBKEY)
    if hit_check_jac((target[0], target[1], 1),
                     TARGET_X, TARGET_PARITY) != 2:
        KAT_BAD += 1
        print("KAT-FAILURE hit test target")
    flipped = (target[0], oracle.P - target[1], 1)
    if hit_check_jac(flipped, TARGET_X, TARGET_PARITY) != 1:
        KAT_BAD += 1
        print("KAT-FAILURE hit test parity flip")
    if HEADER != 39 or RECID != 0:
        KAT_BAD += 1
        print("KAT-FAILURE header/recid")
    if R + oracle.N < oracle.P:
        KAT_BAD += 1
        print("KAT-FAILURE recid 2/3 unexpectedly valid")
    if S != int(oracle.PUZZLE["signature_s_significant_hex"], 16):
        KAT_BAD += 1
        print("KAT-FAILURE s significant bytes")
    # Fast path vs the oracle's own recovery on the exact text:
    # both must name the target pubkey (the known hit).
    t = (-(Z_EXACT % oracle.N) * R_INV) % oracle.N
    fast_q = oracle.add(A_POINTS[0], jac_to_affine(window_mul(t)))
    if oracle.compress(fast_q) != oracle.TARGET_PUBKEY:
        KAT_BAD += 1
        print("KAT-FAILURE fast recovery of exact text vs target")
    if oracle.recover_pubkey(EXACT) != oracle.TARGET_PUBKEY:
        KAT_BAD += 1
        print("KAT-FAILURE oracle recovery of exact text vs target")
    print("kat_bad=" + str(KAT_BAD))


EXPECTED = {
    "a_word_boundary_breaks": len(BOUNDARIES) * len(BREAK_FORMS) * 2,
    "b_leading_trailing": len(LEADING) * len(TRAILING_WS),
    "c_join_crlf_cr": 3 ** 4 * 4,
    "d_code_wrappers_exact": len(WRAP_PREFIXES) * len(WRAP_SUFFIXES) * 2,
    "e_line_whitespace": len(TRANSFORMS) * 2,
    "f_join_residues": 4 * len(JOIN_RESIDUES) * 3,
    "g_separator_residues": len(SEP_FORMS) * 2,
    "h_exact_plus_sig": 4 * 3 * 4 * 3,
    "i_sentence_joins_exact": 3 ** 5 * 2,
    "j_head_tail_exact": 4 * 4 * 4,
    "k_join_artifact_grid": 5 ** 4 * 2,
}


def main():
    started = time.time()
    build_table()
    A_POINTS.append(a_point(0))
    A_POINTS.append(a_point(1))
    kats()
    SEEN.add(Z_EXACT)
    print("base_len=" + str(len(BASE)) +
          " exact_len=" + str(len(EXACT)) +
          " boundaries=" + str(len(BOUNDARIES)) +
          " known_hit=" + str(KNOWN_HIT) +
          " seeded=" + str(len(SEEN)))
    print("EXACT-TEXT " + repr(EXACT))
    family_word_boundary_breaks()
    family_leading_trailing()
    family_join_crlf_cr()
    family_code_wrappers_exact()
    family_line_whitespace()
    family_join_residues()
    family_separator_residues()
    family_exact_plus_sig()
    family_sentence_joins_exact()
    family_head_tail_exact()
    family_join_artifact_grid()
    total_gen = 0
    total_unique = 0
    total_skipped = 0
    for family in sorted(GEN):
        print("family " + family + " generated=" + str(GEN[family]) +
              " unique_tried=" + str(COUNTS.get(family, 0)) +
              " skipped_seen=" + str(SKIPPED.get(family, 0)))
        assert GEN[family] == EXPECTED[family], family
        total_gen += GEN[family]
        total_unique += COUNTS.get(family, 0)
        total_skipped += SKIPPED.get(family, 0)
    assert total_gen == sum(EXPECTED.values()), total_gen
    assert total_gen == total_unique + total_skipped
    assert RECOVERY_CHECKS == 2 * total_unique
    assert EQUIV_GEN == EQUIV_IDENTICAL + EQUIV_DISTINCT
    total_recovering = KNOWN_HIT + HITS + EQUIV_DISTINCT
    print("variants_generated=" + str(total_gen) +
          " variants_unique=" + str(total_unique) +
          " skipped_seen=" + str(total_skipped) +
          " recovery_checks=" + str(RECOVERY_CHECKS) +
          " cross_bad=" + str(CROSS_BAD) +
          " x_only=" + str(X_ONLY))
    print("known_hit=" + str(KNOWN_HIT) +
          " equiv_generated=" + str(EQUIV_GEN) +
          " equiv_identical=" + str(EQUIV_IDENTICAL) +
          " equiv_distinct=" + str(EQUIV_DISTINCT) +
          " new_hits=" + str(HITS) +
          " total_distinct_recovering=" + str(total_recovering))
    print("certificate_scope=residual-axes-a-k-around-exact-text" +
          " uniqueness_within_scope=" +
          ("yes" if total_recovering == 1 else "no"))
    print("elapsed_s=" + format(time.time() - started, ".2f"))
    print("HIT" if (HITS or EQUIV_DISTINCT) else "new_hits=0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
