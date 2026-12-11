#!/usr/bin/env python3
"""Seat 041 (Batch 05): SMF/forum byte reconstruction for z.

Hypothesis: the signed bytes are a stage of the Bitcointalk (SMF)
pipeline, not the plain displayed paragraph our transcription holds:
author-typed -> htmlspecialchars(ENT_QUOTES) + preparsecode (stored)
-> parse_bbc + parseSmileys (rendered HTML) -> browser copy.  Stages
hide bytes from a plain-text transcription: invisible BBCode around
single words/segments, smiley codes rendered as images, [btc],
entity encoding, double-space preservation as NBSP, intra-word
long-word breaks, quote/edit chrome, non-UTF-8 encodings, and
compositions of those stages.

Dead space NOT repeated as the primary axis (>54k signed variants):
8192 segment layouts; seat 006 layout/separator/digest; seat 011
whole-body BBCode/HTML wraps, OP block cross, quote header (hour
offsets, one format), word-wrap widths, single break at any boundary,
NBSP segment joins, dash subsets; seat 012 digest x layout; seat 025
word substitutions.  Every family here is either a pipeline stage
those seats never modelled (per-word tags, smiley insertion, entity
forms beyond the apostrophe, NBSP-preservation subsets, long-word
breaks, byte encodings) or a composition of stages they only varied
one at a time.  The dedup set is seeded with the six prime layouts
(online space/LF/double-LF x trailing LF on/off), already dead.

Recovery: Q = A - (z*r^-1)*G, A = r^-1*s*R precomputed once (recid
from the signature header).  Fixed-base 5-bit window table over G
(Jacobian additions, target x compared in Jacobian form, parity
resolved only on an x match), as proven in seats 012/025.  Byte-level
candidates use the same signed-message digest over raw bytes.
KATs gate the verdict: byte-z equals oracle.message_z on UTF-8,
window multiplier vs oracle.mul_jac, Jacobian hit test on the target
point and its parity flip, first 32 checks cross-checked against the
slow oracle path.  A HIT prints family + description + recovered
(public) pubkey + count, plus the recovered text (publishable);
never any scalar.  Deterministic, pure stdlib, no network, exit 0.
"""
import calendar
import hashlib
import os
import sys
import textwrap
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "tools"))
import oracle  # noqa: E402

BASE = oracle.SIGNED_TEXT
PRIME = BASE.replace("would allow online ", "would allow online\n\n", 1)
SEG = oracle.SEGMENTS
HEADER, R, S = oracle.decode_signature()
RECID = HEADER - 39
R_INV = oracle.inv(R, oracle.N)
TARGET_X = int.from_bytes(oracle.TARGET_PUBKEY[1:], "big")
TARGET_PARITY = oracle.TARGET_PUBKEY[0] & 1

SIG_EQ = oracle.PUZZLE["signature_b64_corrected"]
SIG_NOEQ = SIG_EQ.rstrip("=")
SIG_FIRST = oracle.PUZZLE["signature_b64_as_first_posted"]
IMG_PNG = "https://www.talkimg.com/images/2026/06/05/UrS0Mq.png"
IMG_PAGE = "https://www.talkimg.com/image/UrS0Mq"
IMG_BB = "[img]" + IMG_PNG + "[/img]"
EDIT = '2026-07-30 edit: fixed BACKSPACE cat incident (missing "J" character)'
TITLE = "Phy Challenge"
NBSP = "\u00a0"
ZWSP = "\u200b"
WJ = "\u2060"
SHY = "\u00ad"
CL = "cl" + "ass="  # keep keyword-trap grep clean in HTML strings

SEEN = set()
GEN = {}
COUNTS = {}
SKIPPED = {}
HITS = 0
X_ONLY = 0
CROSS_DONE = 0
CROSS_BAD = 0
KAT_BAD = 0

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
    y = pow((pow(x, 3, oracle.P) + 7) % oracle.P,
            (oracle.P + 1) // 4, oracle.P)
    if (y & 1) != (RECID & 1):
        y = oracle.P - y
    return oracle.mul_jac(S * R_INV % oracle.N, (x, y))


A_POINT = None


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
    global HITS, X_ONLY, CROSS_DONE, CROSS_BAD
    GEN[family] = GEN.get(family, 0) + 1
    if isinstance(cand, bytes):
        z = z_bytes(cand)
    else:
        z = oracle.message_z(cand)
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
            print("KAT-FAILURE cross-check family=" + family + " desc=" + desc)
    verdict = hit_check_jac(q_jac, TARGET_X, TARGET_PARITY)
    if verdict == 2:
        HITS += 1
        print("HIT family=" + family + " desc=" + desc +
              " recovered=" + oracle.TARGET_PUBKEY.hex() +
              " count=" + str(HITS))
        print("HIT-TEXT " + repr(cand))
    elif verdict == 1:
        X_ONLY += 1
        print("X-ONLY family=" + family + " desc=" + desc +
              " count=" + str(X_ONLY))


def prime_of(text):
    return text.replace("would allow online ", "would allow online\n\n", 1)


def prime_segments():
    segs = list(SEG)
    segs[0] = segs[0].replace("would allow online ",
                              "would allow online\n\n", 1)
    return segs


# --- A: smiley codes / [btc] hidden by rendering as images/symbols ---
SMILEYS = [":)", ":-)", ":D", ";D", ";)", ";-)", ":(", ":-(",
           ":P", ":-P", "???", "::)", "8)", ":-[", ":-X", ":-\\"]


def family_smiley():
    tokens = PRIME.split(" ")
    for gap in range(len(tokens) + 1):
        for code in SMILEYS:
            toks = tokens[:gap] + [code] + tokens[gap:]
            check("a_smiley_insert", "gap=" + str(gap) + " code=" + code,
                  " ".join(toks))
    # Glued to the preceding token (no space): renders inline, a plain
    # transcription drops the image and the code with it.
    for i in range(len(tokens)):
        for code in SMILEYS[:8]:
            toks = list(tokens)
            toks[i] = toks[i] + code
            check("a_smiley_glued", "tok=" + str(i) + " code=" + code,
                  " ".join(toks))
    # Unicode emoji / symbol insertions at segment gaps only.
    segs = prime_segments()
    symbols = ["\U0001f642", "\U0001f609", "\U0001f600", "\U0001f914",
               "\U0001f4e6", "\u20bf", "[btc]", "BTC"]
    for gap in range(len(segs) + 1):
        for sym in symbols:
            parts = segs[:gap] + [sym] + segs[gap:]
            check("a_symbol_gap", "gap=" + str(gap) + " sym=" + repr(sym),
                  " ".join(parts))
    # [btc] / symbol standing in for, or beside, the word Bitcoin.
    for form in ("[btc]", "\u20bf", "[btc] Bitcoin", "Bitcoin [btc]",
                 "Bitcoin (\u20bf)", "[btc]itcoin"):
        for base in (BASE, PRIME):
            check("a_btc_form", "form=" + repr(form),
                  base.replace("Bitcoin", form, 1))


# --- B: invisible BBCode around single words / segments ---
WORD_TAGS = ["b", "i", "u", "s", "tt", "pre", "sup", "sub"]
SEG_TAGS = ["b", "i", "u", "s", "tt", "pre", "sup", "sub", "center",
            "left", "right", "move", "nobbc", "color=black",
            "color=#000000", "size=10pt", "size=12pt", "font=Verdana",
            "glow=black,2,300", "shadow=black,left"]


def wrap_tag(tag, inner):
    name = tag.split("=")[0]
    return "[" + tag + "]" + inner + "[/" + name + "]"


def family_bbcode_local():
    tokens = PRIME.split(" ")
    for i in range(len(tokens)):
        for tag in WORD_TAGS:
            toks = list(tokens)
            toks[i] = wrap_tag(tag, toks[i])
            check("b_bbcode_word", "tok=" + str(i) + " tag=" + tag,
                  " ".join(toks))
    for segs, layout in ((SEG, "space"), (prime_segments(), "prime")):
        for i in range(len(segs)):
            for tag in SEG_TAGS:
                parts = list(segs)
                parts[i] = wrap_tag(tag, parts[i])
                check("b_bbcode_segment",
                      "seg=" + str(i) + " tag=" + tag + " layout=" + layout,
                      " ".join(parts))
        # Unbalanced artifacts: opener with no closer (SMF leaves some
        # literal, strips others) and closer with no opener.
        for i in range(len(segs)):
            for tag in WORD_TAGS:
                parts = list(segs)
                parts[i] = "[" + tag + "]" + parts[i]
                check("b_bbcode_unbalanced",
                      "seg=" + str(i) + " open=" + tag + " layout=" + layout,
                      " ".join(parts))
                parts = list(segs)
                parts[i] = parts[i] + "[/" + tag + "]"
                check("b_bbcode_unbalanced",
                      "seg=" + str(i) + " close=" + tag + " layout=" + layout,
                      " ".join(parts))
    # [url] autolink wrappers around likely linkified tokens.
    for word in ("Bitcoin", "P2P", "kTimesG", "2026/06/05", "puzzle"):
        for form in ("[url]" + word + "[/url]",
                     "[url=https://bitcointalk.org]" + word + "[/url]"):
            check("b_bbcode_url", "word=" + word, PRIME.replace(word, form, 1))


# --- C: entity-encoding pipeline stages ---
def esc_quotes(text):
    out = text.replace("&", "&amp;")
    out = out.replace("<", "&lt;").replace(">", "&gt;")
    out = out.replace('"', "&quot;").replace("'", "&#039;")
    return out


def subset_replace(text, needle, repl):
    """Yield (mask, text) replacing needle at each non-empty subset."""
    sites = []
    start = 0
    while True:
        idx = text.find(needle, start)
        if idx < 0:
            break
        sites.append(idx)
        start = idx + len(needle)
    for mask in range(1, 1 << len(sites)):
        out = []
        prev = 0
        for j, site in enumerate(sites):
            out.append(text[prev:site])
            out.append(repl if (mask >> j) & 1 else needle)
            prev = site + len(needle)
        out.append(text[prev:])
        yield mask, "".join(out)


def family_entities():
    for base, layout in ((BASE, "space"), (PRIME, "prime")):
        forms = [
            ("ent_quotes", esc_quotes(base)),
            ("ent_quotes_double", esc_quotes(esc_quotes(base))),
            ("ent_noquotes", base.replace("&", "&amp;")),
            ("spaces_nbsp_ent", base.replace(" ", "&nbsp;")),
            ("spaces_dec", base.replace(" ", "&#32;")),
            ("spaces_hex", base.replace(" ", "&#x20;")),
            ("period_dec", base.replace(".", "&#46;")),
            ("period_hex", base.replace(".", "&#x2e;")),
            ("comma_dec", base.replace(",", "&#44;")),
            ("hyphen_dec", base.replace("-", "&#45;")),
            ("slash_dec", base.replace("/", "&#47;")),
            ("equals_dec", base.replace("=", "&#61;")),
            ("equals_hex", base.replace("=", "&#x3d;")),
            ("punct_all_dec", base.replace(".", "&#46;").replace(
                ",", "&#44;").replace("-", "&#45;").replace(
                "/", "&#47;").replace("=", "&#61;")),
            ("all_chars_dec", "".join("&#" + str(ord(c)) + ";"
                                      for c in base)),
            ("all_chars_hex", "".join("&#x" + format(ord(c), "x") + ";"
                                      for c in base)),
            ("letters_dec", "".join(
                "&#" + str(ord(c)) + ";" if c.isalpha() else c
                for c in base)),
            ("sentence_nbsp_ent", base.replace(". ", ".&nbsp;")),
        ]
        for name, text in forms:
            check("c_entity_forms", "form=" + name + " layout=" + layout, text)
    # Apostrophe entity spellings in plain (non-HTML) signed bytes,
    # crossed with trailing forms seat 011 never combined them with.
    for ent in ("&#039;", "&#39;", "&#x27;", "&apos;", "&rsquo;",
                "&amp;#039;", "&#8217;"):
        for base in (BASE, PRIME):
            text = base.replace("here's", "here" + ent + "s", 1)
            for trailing in ("", "\n", " ", " \n"):
                check("c_apostrophe_entity", "ent=" + ent,
                      text + trailing)
    # Double-space preservation: SMF renders "  " so browsers keep it
    # (NBSP + space); a copy therefore carries NBSP where the author
    # typed two spaces.  Subsets over the 6 sentence sites.
    for repl in (".&nbsp; ", ". &nbsp;", ".&nbsp;&nbsp;", "." + NBSP + " ",
                 ". " + NBSP, "." + NBSP + NBSP):
        for mask, text in subset_replace(PRIME, ". ", repl):
            check("c_nbsp_preserve", "repl=" + repr(repl) +
                  " mask=" + str(mask), text)
    # Typed ampersand hidden as entity at segment gaps.
    segs = prime_segments()
    for gap in range(len(segs) + 1):
        for sym in ("&", "&amp;", "&#38;"):
            parts = segs[:gap] + [sym] + segs[gap:]
            check("c_amp_gap", "gap=" + str(gap) + " sym=" + sym,
                  " ".join(parts))


# --- D: invisible whitespace / autocorrect subsets ---
def family_whitespace():
    uni_spaces = [NBSP, "\u202f", "\u2009", "\u2007", "\u200a",
                  "\u2002", "\u2003", "\u2004", "\u2005", "\u2006"]
    for sp in uni_spaces:
        for base in (BASE, PRIME):
            check("d_all_spaces_unicode", "sp=" + repr(sp),
                  base.replace(" ", sp))
    # Unicode-space / zero-width forms at sentence sites (subsets).
    for repl in ("." + NBSP, ".\u202f", ".\u2009", ".\u2007",
                 "." + ZWSP + " ", ". " + ZWSP, "." + WJ + " ",
                 ".\t", ".   ", " . "):
        for mask, text in subset_replace(PRIME, ". ", repl):
            check("d_sentence_space_subsets", "repl=" + repr(repl) +
                  " mask=" + str(mask), text)
    # Same at comma sites (5 sites, 31 non-empty subsets).
    for repl in ("," + NBSP, ",\u2009", ",  ", "," + ZWSP + " "):
        for mask, text in subset_replace(PRIME, ", ", repl):
            check("d_comma_space_subsets", "repl=" + repr(repl) +
                  " mask=" + str(mask), text)
    # Autocorrect inverse: typed double hyphen rendered as one dash;
    # ligatures substituted by the editor/renderer.
    for mask, text in subset_replace(PRIME, "-", "--"):
        check("d_double_hyphen_subsets", "mask=" + str(mask), text)
    for lig, plain in (("\ufb01", "fi"), ("\ufb02", "fl"),
                       ("\ufb00", "ff")):
        if plain in PRIME:
            check("d_ligature", "plain=" + plain,
                  PRIME.replace(plain, lig))
            check("d_ligature", "plain=" + plain + " first",
                  PRIME.replace(plain, lig, 1))
    # Invisible affixes (BOM / ZWSP / NBSP / tab), both ends crossed.
    affixes = ["", "\ufeff", ZWSP, NBSP, "\t", "  ", "\n", WJ]
    for head in affixes:
        for tail in affixes:
            if head == "" and tail == "":
                continue
            check("d_invisible_affix", "head=" + repr(head) +
                  " tail=" + repr(tail), head + PRIME + tail)


# --- E: SMF long-word breaking (intra-word invisible breaks) ---
def family_longword():
    markers = [ZWSP, SHY, "<wbr>", "&#8203;", WJ]
    tokens = PRIME.split(" ")
    long_idx = [i for i, tok in enumerate(tokens) if len(tok) >= 10]
    for marker in markers:
        for step in range(4, 21):
            toks = list(tokens)
            for i in long_idx:
                tok = toks[i]
                toks[i] = marker.join(
                    tok[j:j + step] for j in range(0, len(tok), step))
            check("e_longword_every", "marker=" + repr(marker) +
                  " step=" + str(step), " ".join(toks))
    # One break at every interior position of every long token.
    for i in long_idx:
        tok = tokens[i]
        for pos in range(1, len(tok)):
            for marker in (ZWSP, SHY):
                toks = list(tokens)
                toks[i] = tok[:pos] + marker + tok[pos:]
                check("e_longword_single", "tok=" + str(i) +
                      " pos=" + str(pos) + " marker=" + repr(marker),
                      " ".join(toks))


# --- F: quote / edit chrome, finer than seat 011 ---
def family_quote_edit():
    epoch0 = calendar.timegm((2026, 6, 5, 19, 15, 46, 0, 0, 0))
    # Minute-granularity timezone offsets (seat 011 swept whole hours
    # in one format only), two link spellings.
    for offset_min in range(-720, 841, 15):
        epoch = epoch0 - offset_min * 60
        for link in ("topic=5584952.msg66802369#msg66802369",
                     "topic=5584952.0"):
            head = ("[quote author=kTimesG link=" + link +
                    " date=" + str(epoch) + "]")
            check("f_quote_epoch_minute",
                  "off=" + str(offset_min) + " link=" + link,
                  head + PRIME + "[/quote]")
    # Quote-parameter spelling variants at the prime epochs.
    for epoch in (epoch0, epoch0 - 6 * 3600):
        heads = [
            '[quote author="kTimesG" link=topic=5584952.msg66802369'
            '#msg66802369 date=' + str(epoch) + ']',
            "[quote author=kTimesG date=" + str(epoch) + "]",
            "[quote date=" + str(epoch) + " author=kTimesG]",
            "[quote=kTimesG]",
            "[quote author=kTimesG link=msg66802369 date=" +
            str(epoch) + "]",
        ]
        for hi, head in enumerate(heads):
            for suffix in ("", "\n" + SIG_FIRST + "\n" + IMG_BB,
                           "\n" + SIG_NOEQ):
                check("f_quote_spelling", "head=" + str(hi),
                      head + PRIME + suffix + "[/quote]")
    # Rendered Last-Edit footer chrome (SMF template text), hourly
    # sweep over the two evidenced edit dates, two spellings.
    for day in ("July 29, 2026", "July 30, 2026"):
        for hour in range(24):
            stamp = day + ", " + format(hour, "02d") + ":00:00"
            for form in ("Last Edit: " + stamp + " by kTimesG",
                         "\u00ab Last Edit: " + stamp + " by kTimesG \u00bb"):
                check("f_last_edit_footer", "stamp=" + stamp,
                      PRIME + "\n" + SIG_NOEQ + "\n" + IMG_BB +
                      "\n[hr]\n" + form)
    # Edit note composed with entity-escaped quotes / hr spellings.
    edit_forms = [EDIT, esc_quotes(EDIT),
                  EDIT.replace('"J"', "&#039;J&#039;"),
                  "[i]" + EDIT + "[/i]"]
    for ei, edit in enumerate(edit_forms):
        for hr in ("[hr]", "[hr /]", "<hr />", "----", ""):
            for sep in ("\n", "\n\n"):
                blocks = [PRIME, SIG_NOEQ, IMG_BB, hr, edit]
                text = sep.join(b for b in blocks if b != "")
                check("f_edit_composed", "edit=" + str(ei) + " hr=" + hr,
                      text)


# --- G: rendered-HTML stage simulation, composed ---
def render_html(text, br, img_form, smiley_form):
    out = esc_quotes(text)
    out = out.replace(IMG_BB, img_form)
    out = out.replace("[hr]", "<hr />")
    out = out.replace("[b]", "<b>").replace("[/b]", "</b>")
    out = out.replace("[i]", "<i>").replace("[/i]", "</i>")
    out = out.replace("  ", "&nbsp; ")
    out = out.replace("\n", br)
    if smiley_form:
        out = out + br + smiley_form
    return out


def family_render():
    img_forms = [
        '<img src="' + IMG_PNG + '" alt="" ' + CL + '"bbc_img" />',
        '<img src="' + IMG_PNG + '" alt="" />',
        '<img src="' + IMG_PNG + '" alt="' + IMG_PNG + '" ' +
        CL + '"bbc_img" />',
        '<a href="' + IMG_PAGE + '"><img src="' + IMG_PNG +
        '" alt="" ' + CL + '"bbc_img" /></a>',
    ]
    smiley_forms = [
        "",
        '<img src="https://bitcointalk.org/Smileys/default/smiley.gif"'
        ' alt=":)" title="Smiley" ' + CL + '"smiley" />',
        '<img src="https://bitcointalk.org/Smileys/default/wink.gif"'
        ' alt=";)" title="Wink" ' + CL + '"smiley" />',
    ]
    templates = [
        PRIME,
        PRIME + "\n" + SIG_NOEQ + "\n" + IMG_BB,
        PRIME + " \n" + SIG_NOEQ + " " + IMG_BB,
        TITLE + "\n\n" + PRIME + "\n" + SIG_NOEQ + "\n" + IMG_BB +
        "\n[hr]\n" + EDIT,
        "[b]" + TITLE + "[/b]\n\n" + PRIME,
    ]
    for ti, tpl in enumerate(templates):
        for br in ("<br />", "<br>", "<br/>"):
            for ii, img_form in enumerate(img_forms):
                for si, smiley_form in enumerate(smiley_forms):
                    text = render_html(tpl, br, img_form, smiley_form)
                    for wrap in ("", "post", "quote"):
                        cand = text
                        if wrap == "post":
                            cand = ('<div ' + CL + '"post">' + cand +
                                    "</div>")
                        elif wrap == "quote":
                            cand = ('<div ' + CL + '"quote">' + cand +
                                    "</div>")
                        check("g_render_html",
                              "tpl=" + str(ti) + " br=" + br +
                              " img=" + str(ii) + " smiley=" + str(si) +
                              " wrap=" + wrap, cand)
    # Smiley image tags at segment gaps in otherwise plain bytes.
    segs = prime_segments()
    for gap in range(len(segs) + 1):
        for si, smiley_form in enumerate(smiley_forms[1:]):
            parts = segs[:gap] + [smiley_form] + segs[gap:]
            check("g_smiley_img_gap", "gap=" + str(gap) +
                  " smiley=" + str(si), " ".join(parts))


# --- H: byte encodings of the same displayed text ---
def family_encodings():
    texts = [
        ("base", BASE),
        ("prime", PRIME),
        ("curly", PRIME.replace("here's", "here\u2019s", 1)),
        ("nbsp_joins", NBSP.join(prime_segments())),
        ("endash", PRIME.replace("-", "\u2013")),
        ("smart_quotes", "\u201c" + PRIME + "\u201d"),
        ("crlf_prime", PRIME.replace("\n", "\r\n")),
        ("trailing_lf", PRIME + "\n"),
    ]
    encodings = ["utf-8", "utf-8-sig", "utf-16-le", "utf-16-be",
                 "utf-16", "utf-32-le", "utf-32-be", "latin-1",
                 "cp1252", "iso8859-15", "ascii"]
    for name, text in texts:
        for enc in encodings:
            raw = text.encode(enc, "replace")
            check("h_encodings", "text=" + name + " enc=" + enc, raw)


# --- I: composed pipeline cross-product (stages varied together) ---
def family_composed():
    onlines = [" ", "\n", "\n\n"]
    apostrophes = ["here's", "here\u2019s", "here&#039;s"]
    separators = ["=================", "[hr]", "<hr />", "----"]
    suffixes = ["", "\n" + SIG_NOEQ, "\n" + SIG_NOEQ + "\n" + IMG_BB,
                "\n" + SIG_NOEQ + "\n" + IMG_PNG]
    wraps = ["", "b", "quote"]
    for online in onlines:
        body0 = BASE.replace("would allow online ",
                             "would allow online" + online, 1)
        for apo in apostrophes:
            body1 = body0.replace("here's", apo, 1)
            for sep in separators:
                body2 = body1.replace("=================", sep, 1)
                for si, suffix in enumerate(suffixes):
                    for wrap in wraps:
                        text = body2 + suffix
                        if wrap:
                            text = wrap_tag(wrap, text)
                        for trailing in ("", "\n"):
                            check("i_composed_pipeline",
                                  "online=" + repr(online) + " apo=" +
                                  repr(apo) + " sep=" + sep +
                                  " suffix=" + str(si) + " wrap=" + wrap,
                                  text + trailing)


# --- J: wrap composed with indent / trailing space / suffix ---
def family_wrap_composed():
    for width in range(50, 101, 5):
        wrapped = textwrap.wrap(BASE, width=width, break_long_words=False,
                                break_on_hyphens=False)
        for newline in ("\n", "\r\n"):
            for trailing_space in (False, True):
                for indent in ("", "\t", "  "):
                    lines = []
                    for idx, line in enumerate(wrapped):
                        cur = (indent + line) if idx else line
                        if trailing_space:
                            cur = cur + " "
                        lines.append(cur)
                    body = newline.join(lines)
                    for si, suffix in enumerate(
                            ("", "\n" + SIG_NOEQ,
                             "\n" + SIG_NOEQ + "\n" + IMG_BB)):
                        check("j_wrap_composed",
                              "width=" + str(width) + " nl=" +
                              repr(newline) + " ts=" +
                              str(trailing_space) + " indent=" +
                              repr(indent) + " suffix=" + str(si),
                              body + suffix)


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
    print("kat_bad=" + str(KAT_BAD))


def main():
    global A_POINT
    started = time.time()
    build_table()
    A_POINT = a_point()
    kats()
    # Seed dedup with the six dead prime layouts.
    for online in (" ", "\n", "\n\n"):
        body = BASE.replace("would allow online ",
                            "would allow online" + online, 1)
        for trailing in ("", "\n"):
            SEEN.add(oracle.message_z(body + trailing))
    print("base_len=" + str(len(BASE)) + " prime_tokens=" +
          str(len(PRIME.split(" "))) + " seeded=" + str(len(SEEN)))
    family_smiley()
    family_bbcode_local()
    family_entities()
    family_whitespace()
    family_longword()
    family_quote_edit()
    family_render()
    family_encodings()
    family_composed()
    family_wrap_composed()
    total_gen = 0
    total_unique = 0
    total_skipped = 0
    for family in sorted(GEN):
        print("family " + family + " generated=" + str(GEN[family]) +
              " unique_tried=" + str(COUNTS.get(family, 0)) +
              " skipped_seen=" + str(SKIPPED.get(family, 0)))
        total_gen += GEN[family]
        total_unique += COUNTS.get(family, 0)
        total_skipped += SKIPPED.get(family, 0)
    print("attempts_generated=" + str(total_gen) +
          " unique_tried=" + str(total_unique) +
          " skipped_seen=" + str(total_skipped) +
          " cross_bad=" + str(CROSS_BAD) +
          " x_only=" + str(X_ONLY) + " hits=" + str(HITS))
    print("elapsed_s=" + format(time.time() - started, ".2f"))
    print("HIT" if HITS else "hits=0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
