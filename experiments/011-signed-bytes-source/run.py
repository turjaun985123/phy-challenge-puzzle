#!/usr/bin/env python3
"""Seat 011: exact signed-text bytes via SOURCE-FAITHFUL variants.

Already dead, NOT repeated here as plain-text searches:
- 8192 space/LF joiner layouts over oracle.SEGMENTS (CI 48821213895).
- Seat 006: 4864 variants (double-LF after online, CRLF subsets, separator
  counts, headline alone, appended sig/img alone, digest constructions).
Seat 006 never crossed title x signature x image x rule x edit-note as one
OP block, never tried BBCode/HTML/quote-wrapper source forms, word-wrap
line breaks at arbitrary word boundaries, or unicode punctuation crosses.

Source evidence (fetched 2026-12-11, bitcointalk topic 5584952.0, OP
msg66802369, posted June 05 2026 07:15:46 PM, last edit July 29 2026):
title "Phy Challenge"; first line ends "would allow online", blank line,
then "payments ... no hashing. " (trailing space in render); next line the
signature WITHOUT "=" padding, with the talkimg image on the same rendered
line; then a horizontal rule; then the edit note
2026-07-30 edit: fixed BACKSPACE cat incident (missing "J" character)
A 2026-06-29 Wayback capture of the thread exists (pre-edit form: signature
without J, no edit note); direct fetch returned 403, so pre-edit forms are
reconstructed from the thread quotes, labelled as such.
agntn record: signature "signs the whole text above it", "=" padding is
what "the post leaves off", no trailing newline (community claim).

Recovery: Jacobian trick, precompute r^-1*s*R once, one mul_jac per unique
z. Prints HIT + family + description + count only; never any scalar.
Deterministic, pure stdlib, no network.
"""
import calendar
import os
import sys
import textwrap

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "tools"))
import oracle  # noqa: E402

SEG = oracle.SEGMENTS
BASE = oracle.SIGNED_TEXT
HEADER, R, S = oracle.decode_signature()
R_INV = oracle.inv(R, oracle.N)
TARGET_X = int.from_bytes(oracle.TARGET_PUBKEY[1:], "big")
TARGET_PARITY = oracle.TARGET_PUBKEY[0] & 1

SIG_EQ = oracle.PUZZLE["signature_b64_corrected"]
SIG_NOEQ = SIG_EQ.rstrip("=")
SIG_FIRST = oracle.PUZZLE["signature_b64_as_first_posted"]
IMG_PNG = "https://www.talkimg.com/images/2026/06/05/UrS0Mq.png"
IMG_PAGE = "https://www.talkimg.com/image/UrS0Mq"
EDIT = '2026-07-30 edit: fixed BACKSPACE cat incident (missing "J" character)'
TITLE = "Phy Challenge"


def _a_point():
    x = R
    y = pow((pow(x, 3, oracle.P) + 7) % oracle.P,
            (oracle.P + 1) // 4, oracle.P)
    if (y & 1) != 0:
        y = oracle.P - y
    return oracle.mul_jac(S * R_INV % oracle.N, (x, y))


A_POINT = _a_point()
SEEN = set()
COUNTS = {}
GENERATED = {}
HITS = 0


def check(family, desc, text):
    GENERATED[family] = GENERATED.get(family, 0) + 1
    z = oracle.message_z(text)
    if z in SEEN:
        return
    SEEN.add(z)
    COUNTS[family] = COUNTS.get(family, 0) + 1
    q = oracle.add(A_POINT, oracle.mul_jac(oracle.N - (z * R_INV % oracle.N)))
    if q is not None and q[0] == TARGET_X and (q[1] & 1) == TARGET_PARITY:
        global HITS
        HITS += 1
        print(f"HIT family={family} desc={desc} count={HITS}")


def core(online=" "):
    if online == " ":
        return BASE
    return BASE.replace("would allow online ",
                        "would allow online" + online, 1)


def join_blocks(blocks, sep):
    return sep.join(b for b in blocks if b != "")


# --- A: full OP block cross-product (title x core x sig x img x hr/edit) ---
def family_op_block():
    titles = ["", TITLE + "\n", TITLE + "\n\n", TITLE + " "]
    onlines = [" ", "\n", "\n\n"]
    sigs = [SIG_NOEQ, SIG_EQ, SIG_FIRST]
    imgs = ["", "[img]" + IMG_PNG + "[/img]", IMG_PNG, IMG_PAGE,
            "[url=" + IMG_PAGE + "][img]" + IMG_PNG + "[/img][/url]"]
    tails = ["", "[hr]" + "\n" + EDIT, "---" + "\n" + EDIT]
    seps = ["\n", "\n\n", " \n"]
    for ti, title in enumerate(titles):
        for online in onlines:
            body = core(online)
            for si, sig in enumerate(sigs):
                for ii, img in enumerate(imgs):
                    for tai, tail in enumerate(tails):
                        for sep in seps:
                            text = title + join_blocks(
                                [body, sig, img, tail], sep)
                            for trailing in ("", "\n"):
                                desc = f"title={ti} online={online!r} sig={si} img={ii} tail={tai} sep={sep!r} trailing={trailing!r}"
                                check("a_op_block", desc, text + trailing)


# --- B: BBCode source forms + SMF quote wrappers ---
def family_bbcode():
    img_bb = "[img]" + IMG_PNG + "[/img]"
    for online in (" ", "\n\n"):
        body = core(online)
        templates = [
            "[quote]" + body + "[/quote]",
            "[code]" + body + "[/code]",
            "[b]" + body + "[/b]",
            "[i]" + body + "[/i]",
            "[center]" + body + "[/center]",
            "[size=12pt]" + body + "[/size]",
            "[size=10pt]" + body + "[/size]",
            "[font=Verdana]" + body + "[/font]",
            "[quote][code]" + body + "[/code][/quote]",
            body + "\n[code]" + SIG_NOEQ + "[/code]",
            body + "\n[code]" + SIG_NOEQ + "[/code]\n" + img_bb,
            body + " \n" + SIG_NOEQ + "\n[center]" + img_bb + "[/center]",
            body + "\n" + SIG_NOEQ + "\n[center]" + img_bb + "[/center]",
            "[center]" + img_bb + "[/center]\n" + body,
            body + "\n" + SIG_NOEQ + " " + img_bb,
            body + "\n" + SIG_NOEQ + img_bb,
            body + "\n" + SIG_NOEQ + "\n[img width=2048 height=2048]"
            + IMG_PNG + "[/img]",
            body + "\n" + SIG_NOEQ + "\n[img width=1024]" + IMG_PNG + "[/img]",
            body + "\n" + SIG_NOEQ + "\n[img height=2048]" + IMG_PNG
            + "[/img]",
            body + "\n" + SIG_NOEQ + "\n" + img_bb + "\n[hr]\n" + EDIT,
            body + "\n" + SIG_NOEQ + "\n" + img_bb + "\n[hr /]\n" + EDIT,
            body + "\n" + SIG_NOEQ + "\n" + img_bb + "\n----\n" + EDIT,
            body + "\n" + SIG_NOEQ + "\n" + img_bb + "\n[hr]" + EDIT,
            "[b]" + TITLE + "[/b]\n\n" + body,
            "[b]" + TITLE + "[/b]\n" + body + "\n" + SIG_NOEQ + "\n" + img_bb,
            "[size=14pt][b]" + TITLE + "[/b][/size]\n\n" + body,
            "[url]" + IMG_PAGE + "[/url]\n" + body,
            body + "\n[url=" + IMG_PAGE + "]" + IMG_PAGE + "[/url]",
            body + "\n[url]" + IMG_PNG + "[/url]",
            "[quote]" + body + "\n" + SIG_NOEQ + "\n" + img_bb + "[/quote]",
            "[quote]" + body + "\n" + SIG_FIRST + "\n" + img_bb + "[/quote]",
        ]
        for idx, text in enumerate(templates):
            for trailing in ("", "\n", " "):
                check("b_bbcode", f"online={online!r} tpl={idx} trailing={trailing!r}", text + trailing)
    # SMF quote header with author/link/date epoch; forum timestamp is
    # 2026-06-05 19:15:46, timezone unknown, sweep UTC offsets -12..+14.
    epoch0 = calendar.timegm((2026, 6, 5, 19, 15, 46, 0, 0, 0))
    for offset in range(-12, 15):
        epoch = epoch0 - offset * 3600
        head = "[quote author=kTimesG link=topic=5584952.msg66802369#msg66802369 date=" + str(epoch) + "]"
        for online in (" ", "\n\n"):
            body = core(online)
            for suffix in ("", "\n" + SIG_FIRST + "\n[img]" + IMG_PNG
                           + "[/img]", "\n" + SIG_NOEQ):
                text = head + body + suffix + "[/quote]"
                check("b_quote_header", f"offset={offset} online={online!r} suffix_len={len(suffix)}", text)
    # Rendered quote header lines (browser copy of a quote block).
    headers = [
        "Quote from: kTimesG on June 05, 2026, 07:15:46 PM",
        "Quote from: kTimesG on June 05, 2026, 19:15:46",
        "kTimesG\nJune 05, 2026, 07:15:46 PM",
        TITLE + "\nkTimesG\nJune 05, 2026, 07:15:46 PM",
        TITLE + "\n\nkTimesG",
        "kTimesG: " + TITLE,
    ]
    for hi, head in enumerate(headers):
        for online in (" ", "\n\n"):
            for joiner in ("\n", "\n\n"):
                for suffix in ("", "\n" + SIG_NOEQ + "\n" + IMG_PNG):
                    text = head + joiner + core(online) + suffix
                    check("b_copy_header", f"head={hi} online={online!r} joiner={joiner!r} suffix={bool(suffix)}", text)


# --- C: rendered HTML source forms (SMF) ---
def family_html():
    brs = ["<br />", "<br>", "<br/>"]
    entities = ["here's", "here&#039;s", "here&#39;s", "here&apos;s",
                "here&rsquo;s"]
    for br in brs:
        for ent in entities:
            for online_br in (1, 2):
                body = BASE.replace("here's", ent)
                body = body.replace("would allow online ",
                                    "would allow online" + br * online_br, 1)
                img_tag = '<img src="' + IMG_PNG + '" alt="" class="bbc_img" />'
                img_plain = '<img src="' + IMG_PNG + '" alt="" />'
                suffixes = [
                    "",
                    br + SIG_NOEQ,
                    " " + br + SIG_NOEQ + " " + img_tag,
                    br + SIG_NOEQ + br + img_tag,
                    br + SIG_NOEQ + br + img_plain + br + "<hr />" + br + EDIT,
                    br + SIG_NOEQ + " " + img_plain,
                ]
                for si, suffix in enumerate(suffixes):
                    for wrap in ("", "post", "div"):
                        text = body + suffix
                        if wrap == "post":
                            text = '<div class="post">' + text + "</div>"
                        elif wrap == "div":
                            text = "<div>" + text + "</div>"
                        for trailing in ("", "\n"):
                            desc = f"br={br!r} ent={ent!r} online_br={online_br} suffix={si} wrap={wrap!r} trailing={trailing!r}"
                            check("c_html", desc, text + trailing)


# --- D: word-wrap line breaks (author file / browser copy at a width) ---
def wrap_text(text, width, newline):
    lines = textwrap.wrap(text, width=width, break_long_words=False,
                          break_on_hyphens=False)
    return newline.join(lines)


def family_wrap():
    for width in range(40, 121):
        for newline in ("\n", "\r\n"):
            wrapped = wrap_text(BASE, width, newline)
            for trailing in ("", "\n", " "):
                check("d_wrap", f"width={width} nl={newline!r} trailing={trailing!r}", wrapped + trailing)
            # Blank line after "online" preserved, rest wrapped.
            head = "A purely P2P version of modular values would allow online"
            rest = BASE[len(head) + 1:]
            text = head + newline + newline + wrap_text(rest, width, newline)
            check("d_wrap_online_blank", f"width={width} nl={newline!r}", text)
            # Trailing space on every wrapped line (forum render artifact).
            spaced = newline.join(line + " " for line in
                                  wrap_text(BASE, width, "\n").split("\n"))
            check("d_wrap_trailing_spaces", f"width={width} nl={newline!r}", spaced)
    for width in range(40, 121, 2):
        for newline in ("\n", "\r\n"):
            with_sig = wrap_text(BASE, width, newline) + newline + SIG_NOEQ
            check("d_wrap_sig", f"width={width} nl={newline!r}", with_sig)
            with_title = TITLE + newline + wrap_text(BASE, width, newline)
            check("d_wrap_title", f"width={width} nl={newline!r}", with_title)
    for width in (60, 72, 80, 100):
        for indent in ("  ", "    ", "\t"):
            lines = textwrap.wrap(BASE, width=width, break_long_words=False,
                                  break_on_hyphens=False,
                                  subsequent_indent=indent)
            check("d_wrap_indent", f"width={width} indent={indent!r}", "\n".join(lines))


# --- E: single break / whitespace change at ANY word boundary ---
def family_single_break():
    # Segment-join boundary indices (space positions) already covered for
    # pure LF by the dead 8192 search; skip those for that one type.
    seg_joins = set()
    pos = 0
    for seg in SEG[:-1]:
        pos += len(seg)
        seg_joins.add(pos)
        pos += 1
    online_pos = BASE.index("would allow online ") + len("would allow online")
    breaks = ["\n", "\n\n", " \n", "\n ", "\r\n", "\r\n\r\n", "\t", "  ",
              " ", "​"]
    spaces = [i for i, ch in enumerate(BASE) if ch == " "]
    for i in spaces:
        for br in breaks:
            if br == "\n" and i in seg_joins:
                continue
            if i == online_pos and br in ("\n", "\n\n", " \n", "\r\n\r\n"):
                continue
            text = BASE[:i] + br + BASE[i + 1:]
            check("e_single_break", f"pos={i} br={br!r}", text)
        # Deleted space (cat/backspace class), and space moved after period
        # is already the same string, so only deletion here.
        check("e_space_deleted", f"pos={i}", BASE[:i] + BASE[i + 1:])
    # Same single break, but with the evidenced blank line after online.
    body = core("\n\n")
    spaces2 = [i for i, ch in enumerate(body) if ch == " "]
    for i in spaces2:
        for br in ("\n", "\n\n"):
            text = body[:i] + br + body[i + 1:]
            check("e_single_break_online_blank", f"pos={i} br={br!r}", text)


# --- F: unicode punctuation crosses (dash/apostrophe/date x suffix) ---
def family_unicode():
    hyphen_sites = [i for i, ch in enumerate(BASE) if ch == "-"]
    for dash in ("–", "—", "−"):
        for mask in range(1 << len(hyphen_sites)):
            if mask == 0:
                continue
            chars = list(BASE)
            for j, site in enumerate(hyphen_sites):
                if (mask >> j) & 1:
                    chars[site] = dash
            for online in (" ", "\n\n"):
                text = "".join(chars)
                if online != " ":
                    text = text.replace("would allow online ",
                                        "would allow online" + online, 1)
                check("f_dash_subsets", f"dash={dash!r} mask={mask:b} online={online!r}", text)
    suffixes = ["", "\n" + SIG_NOEQ, "\n" + SIG_NOEQ + "\n[img]" + IMG_PNG
                + "[/img]", "\n" + SIG_FIRST + "\n" + IMG_PNG]
    for apo in ("here’s", "here‘s", "hereʼs", "here`s"):
        for online in (" ", "\n\n"):
            for si, suffix in enumerate(suffixes):
                text = core(online).replace("here's", apo) + suffix
                check("f_apostrophe_cross", f"apo={apo!r} online={online!r} suffix={si}", text)
    dates = ["2026-06-05", "2026.06.05", "05/06/2026", "June 05, 2026",
             "2026/6/5", "2026/06/05 19:15:46"]
    for date in dates:
        for online in (" ", "\n\n"):
            for si, suffix in enumerate(suffixes):
                text = core(online).replace("2026/06/05", date) + suffix
                check("f_date_cross", f"date={date!r} online={online!r} suffix={si}", text)
    # Non-breaking / narrow spaces at segment joins, crossed with suffix.
    for joiner in (" ", " ", " "):
        text = joiner.join(SEG)
        for si, suffix in enumerate(suffixes):
            check("f_nbsp_joins", f"joiner={joiner!r} suffix={si}", text + suffix)


# --- G: pre-edit (archive) vs post-edit forms, edit-note text variants ---
def family_edit_forms():
    edits = [
        EDIT,
        EDIT + ".",
        "2026-07-30 edit: fixed BACKSPACE cat incident (missing 'J' character)",
        "2026-07-30 edit: fixed BACKSPACE cat incident (missing “J” character)",
        "Edit: fixed BACKSPACE cat incident (missing \"J\" character)",
        "2026-07-30: fixed BACKSPACE cat incident (missing \"J\" character)",
        "[i]" + EDIT + "[/i]",
        "[size=8pt]" + EDIT + "[/size]",
    ]
    img_bb = "[img]" + IMG_PNG + "[/img]"
    for ei, edit in enumerate(edits):
        for online in (" ", "\n", "\n\n"):
            for sep in ("\n", "\n\n", " \n"):
                for hr in ("[hr]", "---", ""):
                    blocks = [core(online), SIG_NOEQ, img_bb, hr, edit]
                    text = join_blocks(blocks, sep)
                    for trailing in ("", "\n"):
                        desc = f"edit={ei} online={online!r} sep={sep!r} hr={hr!r} trailing={trailing!r}"
                        check("g_edit_note", desc, text + trailing)
    # Pre-edit OP as in the 2026-06-29 capture era: first-posted signature,
    # image, no rule, no edit note; title crossed in.
    for title in ("", TITLE + "\n", TITLE + "\n\n"):
        for online in (" ", "\n", "\n\n"):
            for sep in ("\n", "\n\n", " \n", " "):
                for img in (img_bb, IMG_PNG, IMG_PAGE):
                    text = title + join_blocks(
                        [core(online), SIG_FIRST, img], sep)
                    check("g_pre_edit", f"title_len={len(title)} online={online!r} sep={sep!r} img_len={len(img)}", text)
    # Archive-URL-headed copies (labelled weak: a signed text is unlikely
    # to carry the archive banner; included for completeness, tiny count).
    archive = "https://web.archive.org/web/20260629174249/https://bitcointalk.org/index.php?topic=5584952.0"
    for head in (archive, TITLE + "\n" + archive):
        for online in (" ", "\n\n"):
            for joiner in ("\n", "\n\n"):
                check("g_archive_head", f"head_len={len(head)} online={online!r} joiner={joiner!r}", head + joiner + core(online))


# --- H: per-line trailing/leading space artifacts on prime OP templates ---
def family_line_artifacts():
    img_bb = "[img]" + IMG_PNG + "[/img]"
    templates = [
        core("\n\n") + "\n" + SIG_NOEQ + "\n" + img_bb,
        core("\n\n") + " \n" + SIG_NOEQ + "\n" + img_bb + "\n[hr]\n" + EDIT,
        TITLE + "\n" + core("\n\n") + "\n" + SIG_NOEQ,
        core(" ") + "\n" + SIG_NOEQ + "\n" + img_bb,
        core("\n") + "\n" + SIG_FIRST + "\n" + img_bb,
    ]
    for ti, text in enumerate(templates):
        lines = text.split("\n")
        variants = [
            "\n".join(line + " " for line in lines),
            "\n".join(line + "  " for line in lines),
            "\n".join(" " + line for line in lines),
            "\n".join("  " + line for line in lines),
            "\n".join("\t" + line for line in lines),
            text.replace("\n", "\r\n"),
            text.replace("\n", " \r\n"),
        ]
        for vi, variant in enumerate(variants):
            for trailing in ("", "\n", " ", " \n"):
                check("h_line_artifacts", f"tpl={ti} variant={vi} trailing={trailing!r}", variant + trailing)


def main():
    print(f"base_len={len(BASE)} sig_noeq_len={len(SIG_NOEQ)} sig_eq_len={len(SIG_EQ)}")
    family_op_block()
    family_bbcode()
    family_html()
    family_wrap()
    family_single_break()
    family_unicode()
    family_edit_forms()
    family_line_artifacts()
    total = 0
    for family in sorted(COUNTS):
        print(f"family {family} generated={GENERATED[family]} unique_tried={COUNTS[family]}")
        total += COUNTS[family]
    print(f"total_unique_tried={total} hits={HITS}")
    print("HIT" if HITS else "hits=0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
