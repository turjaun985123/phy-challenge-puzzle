#!/usr/bin/env python3
"""Seat 116 (Batch 12): wap2 OP reconstruction z lane.

Source text fetched 2026-12-11 via the SMF wap2 route proven in
seat 091: https://bitcointalk.org/index.php?topic=5584952.0;wap2
(cross-checked against the ;wap view and the normal .0 view).
The wap2 rendering of the OP shows two code blocks.  The first
contains the signed text with blank lines at four sites: after
"online", after "minimal structure.", after the 17-character
separator line, and after "since 2022" (headline / tail split).
The second code block contains the signature without its base64
padding character.  The image and any horizontal rule are absent
from the wireless rendering; the 2026-07-30 edit note follows.

No prior z seat used this source text: seat 067 modelled a wap2
document around the prime layout (blank line after "online"
only), and seat 011 tested one extra break at a time on top of
the online blank line, never all three further blank-line joins
simultaneously.  This seat tests the wap2 reconstruction and its
byte-layout neighbourhood for pubkey recovery.

Recovery: Q = A_recid - (z*r^-1)*G for recids 0 and 1 (header 39
gives recid 0; r + N >= P, so recids 2/3 have no curve point),
A_recid = r^-1*s*R_recid precomputed, fixed-base 5-bit window
multiplier over G, target x compared in Jacobian form, parity
only on an x match, as proven in seats 012/041/067.  Dedup by z,
seeded with the six dead prime layouts.  KATs gate the verdict,
including a cross-check of the fast path against
oracle.recover_pubkey on the exact wap2 core text.  A HIT prints
family + description + recid + the recovered text (publishable);
never any scalar, never a WIF.  Deterministic, pure stdlib, no
network, exit 0.  No local execution was performed while writing
this seat (CI-only law).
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
IMG_PNG = "https://www.talkimg.com/images/2026/06/05/UrS0Mq.png"
IMG_PAGE = "https://www.talkimg.com/image/UrS0Mq"
EDIT = '2026-07-30 edit: fixed BACKSPACE cat incident (missing "J" character)'
SEP = "=" * 17

# --- wap2 reconstruction, derived from BASE at evidenced markers ---
# wap2 block 1, line structure (blank lines shown as empty lines):
#   A purely P2P version of modular values would allow online
#
#   payments to be sent ... The network itself requires
#   minimal structure.
#
#   =================
#
#   The kTimesG 2026/06/05 Bitcoin has worst weekly fall since 2022
#
#   looks bad this bearish cycle around and no end is in sight,
#   so here's a puzzle for everyone, no loose ends, no hashing.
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

WAP2_CORE = P0 + "\n\n" + P1 + "\n\n" + SEP + "\n\n" + HEAD + "\n\n" + TAIL
# The reconstruction carries exactly the transcription's words:
# only the four blank-line joins are new information.
assert " ".join(WAP2_CORE.split()) == BASE
assert WAP2_CORE.count("\n\n") == 4
assert ("\n\n" + SEP + "\n\n") in WAP2_CORE

# Signature forms as displayed / corrected / first posted.  The
# wap2 and normal renderings both show the signature without the
# trailing padding character; the corrected form adds it back.
assert SIG_EQ.endswith("=") and SIG_NOEQ + "=" == SIG_EQ
assert SIG_FIRST == SIG_NOEQ[1:]

# Sentence split of P1 (five internal sentence joins) and the
# headline/tail internal joins, for families f and g.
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

SEEN = set()
GEN = {}
COUNTS = {}
SKIPPED = {}
HITS = 0
X_ONLY = 0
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
    GEN[family] = GEN.get(family, 0) + 1
    z = oracle.message_z(cand)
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


def core_with_joins(j0, j1, j2, j3):
    return P0 + j0 + P1 + j1 + SEP + j2 + HEAD + j3 + TAIL


def family_core_layouts():
    # The four wap2 blank-line sites, each joiner varied over the
    # space / single-LF / blank-line / CRLF-blank-line forms.
    # 4^4 joiner grids x 4 trailings = 1024.  The exact wap2 core
    # is the all-blank-line cell; single-join cells overlap dead
    # territory and are deduped or seeded away, never hidden.
    joins = [" ", "\n", "\n\n", "\r\n\r\n"]
    trailings = ["", "\n", " ", " \n"]
    assert len(joins) == 4 and len(trailings) == 4
    for a in range(4):
        for b in range(4):
            for c in range(4):
                for d in range(4):
                    text = core_with_joins(joins[a], joins[b],
                                           joins[c], joins[d])
                    for ti, trailing in enumerate(trailings):
                        check("a_core_layouts",
                              "joins=" + str(a) + str(b) + str(c) +
                              str(d) + " trail=" + str(ti),
                              text + trailing)


def family_code_wrappers():
    # Exact wap2 core inside the code-block chrome each view
    # shows: bare, BBCode source, wap2 "Code:" header, wap
    # "Code: --" header and "--" footer.  8 x 6 x 3 = 144.
    prefixes = ["", "[code]", "[code]\n", "[code]\n\n",
                "Code:\n", "Code:\n\n", "Code: ", "Code: --\n\n"]
    suffixes = ["", "[/code]", "\n[/code]", "\n\n[/code]",
                "\n--", "\n\n--"]
    trailings = ["", "\n", " "]
    assert len(prefixes) == 8 and len(suffixes) == 6
    assert len(trailings) == 3
    for pi, prefix in enumerate(prefixes):
        for si, suffix in enumerate(suffixes):
            for ti, trailing in enumerate(trailings):
                check("b_code_wrappers",
                      "prefix=" + str(pi) + " suffix=" + str(si) +
                      " trail=" + str(ti),
                      prefix + WAP2_CORE + suffix + trailing)


def family_full_op():
    # Whole-OP reconstruction: code block 1, signature block in
    # its three evidenced forms and four wrappings, image forms
    # (absent from wireless, present in the normal view), and
    # edit-note tails.  4 x 3 x 3 x 4 x 4 x 4 = 2304.
    code1 = [WAP2_CORE,
             "[code]\n" + WAP2_CORE + "\n[/code]",
             "Code:\n\n" + WAP2_CORE,
             WAP2_CORE + " "]
    joins = ["\n", "\n\n", " \n"]
    sigs = [SIG_NOEQ, SIG_EQ, SIG_FIRST]
    sig_wraps = ["SIG", "[code]SIG[/code]", "Code: SIG",
                 "Code:\n\nSIG"]
    imgs = ["", "\n[img]" + IMG_PNG + "[/img]", " " + IMG_PNG,
            "\n[img]" + IMG_PAGE + "[/img]"]
    tails = ["", "\n\n" + EDIT, "\n\n[hr]\n" + EDIT,
             "\n\n---\n" + EDIT]
    assert len(code1) == 4 and len(joins) == 3 and len(sigs) == 3
    assert len(sig_wraps) == 4 and len(imgs) == 4 and len(tails) == 4
    for ci, block in enumerate(code1):
        for ji, join in enumerate(joins):
            for gi, sig in enumerate(sigs):
                for wi, wrap in enumerate(sig_wraps):
                    sig_block = wrap.replace("SIG", sig)
                    for ii, img in enumerate(imgs):
                        for ti, tail in enumerate(tails):
                            check("c_full_op",
                                  "code1=" + str(ci) + " join=" +
                                  str(ji) + " sig=" + str(gi) +
                                  " wrap=" + str(wi) + " img=" +
                                  str(ii) + " tail=" + str(ti),
                                  block + join + sig_block + img + tail)


def family_wap2_copy():
    # Browser copy of the wap2 page's OP portion, chrome as
    # fetched: title, pagination, author line, Code headers.
    # 4 x 3 x 4 x 2 x 2 = 192.
    headers = ["Phy Challenge\n\n(1/25)\n\nkTimesG:\n\n",
               "kTimesG:\n\n",
               "Phy Challenge\n\nkTimesG:\n\n",
               ""]
    bodies = ["Code:\n\n" + WAP2_CORE,
              WAP2_CORE,
              "Code: --\n\n" + WAP2_CORE + "\n\n--"]
    afters = ["",
              "\n\nCode: " + SIG_NOEQ,
              "\n\nCode: --\n\n" + SIG_NOEQ + "\n\n--",
              "\n\n" + SIG_NOEQ]
    edits = ["", "\n\n" + EDIT]
    trailings = ["", "\n"]
    assert len(headers) == 4 and len(bodies) == 3
    assert len(afters) == 4 and len(edits) == 2
    for hi, header in enumerate(headers):
        for bi, body in enumerate(bodies):
            for ai, after in enumerate(afters):
                for ei, edit in enumerate(edits):
                    for ti, trailing in enumerate(trailings):
                        check("d_wap2_copy",
                              "header=" + str(hi) + " body=" +
                              str(bi) + " after=" + str(ai) +
                              " edit=" + str(ei) + " trail=" + str(ti),
                              header + body + after + edit + trailing)


def family_blankline_artifacts():
    # Copy artifacts around the four blank lines: a stray space
    # before, between, or after the line breaks, or CRLF breaks,
    # at every site simultaneously.  5^4 x 2 = 1250.
    joins = ["\n\n", "\n \n", " \n\n", "\n\n ", "\r\n\r\n"]
    trailings = ["", "\n"]
    assert len(joins) == 5 and len(trailings) == 2
    for a in range(5):
        for b in range(5):
            for c in range(5):
                for d in range(5):
                    text = core_with_joins(joins[a], joins[b],
                                           joins[c], joins[d])
                    for ti, trailing in enumerate(trailings):
                        check("e_blankline_artifacts",
                              "joins=" + str(a) + str(b) + str(c) +
                              str(d) + " trail=" + str(ti),
                              text + trailing)


def family_sentence_joins():
    # Residual inside block 1: if the code source put each
    # sentence on its own line, a text fetch could collapse the
    # single breaks to spaces.  Five sentence joins varied over
    # space / LF / blank line, wap2 joins elsewhere fixed.
    # 3^5 x 2 = 486.
    joins = [" ", "\n", "\n\n"]
    trailings = ["", "\n"]
    assert len(joins) == 3 and len(trailings) == 2
    for mask in range(3 ** 5):
        picks = []
        value = mask
        for _s in range(5):
            picks.append(value % 3)
            value //= 3
        body = SENTENCES[0]
        for si in range(5):
            body += joins[picks[si]] + SENTENCES[si + 1]
        text = (P0 + "\n\n" + body + "\n\n" + SEP + "\n\n" +
                HEAD + "\n\n" + TAIL)
        for ti, trailing in enumerate(trailings):
            check("f_sentence_joins",
                  "mask=" + str(mask) + " trail=" + str(ti),
                  text + trailing)


def family_head_tail_internal():
    # Headline and tail internal joins (date | Bitcoin, sight, |
    # so here's): the normal view collapses these to spaces and
    # wap2 shows each line whole, so a hidden single break at
    # either site is the residual.  4^2 x 4 = 64.
    joins = [" ", "\n", "\n\n", " \n"]
    trailings = ["", "\n", " ", " \n"]
    assert len(joins) == 4 and len(trailings) == 4
    for a in range(4):
        for b in range(4):
            text = (P0 + "\n\n" + P1 + "\n\n" + SEP + "\n\n" +
                    H0 + joins[a] + H1 + "\n\n" +
                    T0 + joins[b] + T1)
            for ti, trailing in enumerate(trailings):
                check("g_head_tail_internal",
                      "joins=" + str(a) + str(b) + " trail=" + str(ti),
                      text + trailing)


def kats():
    global KAT_BAD
    if z_bytes(BASE.encode("utf-8")) != oracle.message_z(BASE):
        KAT_BAD += 1
        print("KAT-FAILURE byte-z vs message_z")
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
    # Fast path vs the oracle's own recovery on the exact wap2
    # core: both must name the same recovered pubkey, hit or not.
    z = oracle.message_z(WAP2_CORE)
    t = (-(z % oracle.N) * R_INV) % oracle.N
    fast_q = oracle.add(A_POINTS[0], jac_to_affine(window_mul(t)))
    if oracle.compress(fast_q) != oracle.recover_pubkey(WAP2_CORE):
        KAT_BAD += 1
        print("KAT-FAILURE fast recovery vs oracle.recover_pubkey")
    print("kat_bad=" + str(KAT_BAD))


EXPECTED = {
    "a_core_layouts": 1024,
    "b_code_wrappers": 144,
    "c_full_op": 2304,
    "d_wap2_copy": 192,
    "e_blankline_artifacts": 1250,
    "f_sentence_joins": 486,
    "g_head_tail_internal": 64,
}


def main():
    started = time.time()
    build_table()
    A_POINTS.append(a_point(0))
    A_POINTS.append(a_point(1))
    kats()
    for online in (" ", "\n", "\n\n"):
        body = BASE.replace("would allow online ",
                            "would allow online" + online, 1)
        for trailing in ("", "\n"):
            SEEN.add(oracle.message_z(body + trailing))
    assert len(SEEN) == 6
    print("base_len=" + str(len(BASE)) +
          " wap2_core_len=" + str(len(WAP2_CORE)) +
          " sig_lens=" + str(len(SIG_NOEQ)) + "/" +
          str(len(SIG_EQ)) + "/" + str(len(SIG_FIRST)) +
          " seeded=" + str(len(SEEN)))
    family_core_layouts()
    family_code_wrappers()
    family_full_op()
    family_wap2_copy()
    family_blankline_artifacts()
    family_sentence_joins()
    family_head_tail_internal()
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
    assert total_gen == 5464, total_gen
    assert total_gen == total_unique + total_skipped
    assert RECOVERY_CHECKS == 2 * total_unique
    print("variants_generated=" + str(total_gen) +
          " variants_unique=" + str(total_unique) +
          " skipped_seen=" + str(total_skipped) +
          " recovery_checks=" + str(RECOVERY_CHECKS) +
          " cross_bad=" + str(CROSS_BAD) +
          " x_only=" + str(X_ONLY) + " hits=" + str(HITS))
    print("elapsed_s=" + format(time.time() - started, ".2f"))
    print("HIT" if HITS else "hits=0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
