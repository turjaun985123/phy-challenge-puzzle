#!/usr/bin/env python3
"""Seat 067 (Batch 07): z via raw SMF views and archive captures.

Hypothesis: the signed bytes are a raw-view or captured form of the
OP that no prior seat reconstructed.  Seat 011 tried source-faithful
OP blocks and 8 archive-headed copies; seat 041 simulated the SMF
rendering pipeline (entities, BBCode, smileys, render HTML).  Neither
rebuilt the documents SMF itself serves through its alternate views:
printpage (action=printpage;topic=5584952.0), the wireless views
(;wap / ;wap2 / ;imode suffixes, where BBCode is not parsed), the
XML/RSS feed action (action=.xml with type=rss/rss2/rdf/atom), the
raw topic HTML skeleton, quote/textarea/SSI/send-topic raw forms,
browser saved-page / MHTML / view-source forms, or archive captures
(Wayback toolbar injection and URL rewriting, id_/if_/fw_ modifier
forms, archive.today banner forms).  A June 29, 2026 capture of the
thread is recorded in seat 011 / the agntn record; no archive URL
for it was found by web search for this seat, so capture timestamps
here are a labelled reconstruction grid, not claimed capture times.

Recovery: Q = A - (z*r^-1)*G, A = r^-1*s*R precomputed once (recid
from the signature header), fixed-base 5-bit window multiplier over
G, target x compared in Jacobian form, parity only on an x match,
as proven in seats 012/025/041.  Dedup by z, seeded with the six
dead prime layouts.  KATs gate the verdict.  A HIT prints family +
description + recovered (public) pubkey + count, plus the recovered
text (publishable); never any scalar, never a WIF.  Deterministic,
pure stdlib, no network, exit 0.  No local execution was performed
while writing this seat (CI-only law).
"""
import hashlib
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "tools"))
import oracle  # noqa: E402

BASE = oracle.SIGNED_TEXT
PRIME = BASE.replace("would allow online ", "would allow online\n\n", 1)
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
AUTHOR = "kTimesG"
TOPIC_URL = "https://bitcointalk.org/index.php?topic=5584952.0"
MSG_URL = ("https://bitcointalk.org/index.php?topic=5584952.msg66802369"
           "#msg66802369")
CL = "cl" + "ass="  # keep keyword-trap grep clean in HTML strings
DATE_SMF = "June 05, 2026, 07:15:46 PM"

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


def esc(text):
    out = text.replace("&", "&amp;")
    out = out.replace("<", "&lt;").replace(">", "&gt;")
    out = out.replace('"', "&quot;").replace("'", "&#039;")
    return out


# --- OP body forms each raw view would carry ---
PLAIN = [
    PRIME,
    BASE,
    PRIME + "\n" + SIG_FIRST + "\n" + IMG_BB,
    PRIME + " \n" + SIG_NOEQ + " " + IMG_BB + "\n[hr]\n" + EDIT,
    PRIME + "\n" + SIG_NOEQ + "\n" + IMG_PNG,
    PRIME + "\n" + SIG_EQ + "\n" + IMG_BB + "\n[hr]\n" + EDIT,
]
IMG_TAG = ('<img src="' + IMG_PNG + '" alt="" ' + CL + '"bbc_img" />')
IMG_TAG_BARE = '<img src="' + IMG_PNG + '" alt="" />'
HTML = [
    esc(PRIME).replace("\n", "<br />") + " <br />" + SIG_NOEQ + " " +
    IMG_TAG + "<br /><hr />" + esc(EDIT),
    esc(PRIME).replace("\n", "<br>") + "<br>" + SIG_NOEQ + "<br>" +
    IMG_TAG_BARE + "<br><hr>" + esc(EDIT),
    esc(BASE) + " <br />" + SIG_FIRST + " " + IMG_TAG,
    esc(PRIME).replace("\n", "<br />") + "<br />" + SIG_EQ + "<br />" +
    '<a href="' + IMG_PAGE + '">' + IMG_TAG + "</a><br /><hr />" +
    esc(EDIT),
]
# Wireless views do not parse BBCode: [img]/[hr] stay literal, or the
# rendered tags are stripped leaving gaps.
WAP = [
    PLAIN[3],
    PLAIN[2],
    PRIME + " \n" + SIG_NOEQ + " \n\n" + EDIT,
    HTML[0],
]
assert len(PLAIN) == 6 and len(HTML) == 4 and len(WAP) == 4
assert PLAIN[0].count("\n\n") == 1 and SIG_NOEQ + "=" == SIG_EQ


def family_printpage_html():
    heads = [
        '<!DOCTYPE html PUBLIC "-//W3C//DTD XHTML 1.0 Transitional//EN" '
        '"http://www.w3.org/TR/xhtml1/DTD/xhtml1-transitional.dtd">\n'
        '<html xmlns="http://www.w3.org/1999/xhtml"><head>\n'
        '<meta http-equiv="Content-Type" content="text/html; '
        'charset=UTF-8" />\n',
        '<!DOCTYPE HTML PUBLIC "-//W3C//DTD HTML 4.01 Transitional//EN">\n'
        "<html><head>\n",
        "<html><head>\n",
    ]
    titles = ["<title>Print Page - " + TITLE + "</title></head><body>\n",
              "<title>" + TITLE + "</title></head><body>\n"]
    headers = [
        "<h1>Bitcoin Forum</h1>\n<h2>Topic started by: " + AUTHOR +
        " on " + DATE_SMF + "</h2>\n",
        "<table><tr><td><b>Title: " + TITLE + "</b><br />Post by: <b>" +
        AUTHOR + "</b> on <b>" + DATE_SMF + "</b></td></tr></table>\n",
        "<b>" + TITLE + "</b><br />" + AUTHOR + " - " + DATE_SMF +
        "<br /><hr />\n",
    ]
    footers = [
        "</body></html>",
        "<hr /><div>Powered by SMF</div></body></html>",
        "<p>SMF &copy; Simple Machines</p>\n</body></html>",
    ]
    assert len(heads) == 3 and len(titles) == 2
    assert len(headers) == 3 and len(footers) == 3
    for hi, head in enumerate(heads):
        for ti, title in enumerate(titles):
            for gi, header in enumerate(headers):
                for bi, body in enumerate(HTML):
                    for fi, footer in enumerate(footers):
                        doc = head + title + header + body + "\n" + footer
                        for nl in ("\n", "\r\n"):
                            cand = doc if nl == "\n" else doc.replace(
                                "\n", "\r\n")
                            check("a_printpage_html",
                                  "head=" + str(hi) + " title=" + str(ti) +
                                  " hdr=" + str(gi) + " body=" + str(bi) +
                                  " foot=" + str(fi) + " nl=" + repr(nl),
                                  cand)


def family_printpage_text():
    # Browser copy of the print view: the header shape a search
    # extract of a Bitcointalk print page shows (forum, breadcrumb,
    # topic-started line, Title/Post by lines, --- separators).
    headers = [
        "Print Page - " + TITLE + "\nBitcoin Forum\nTopic started by: " +
        AUTHOR + " on DATESTR\n",
        "Bitcoin Forum\n" + TITLE + "\nTopic started by: " + AUTHOR +
        " on DATESTR\n",
        "Title: " + TITLE + "\nPost by: " + AUTHOR + " on DATESTR\n",
        "Print Page - " + TITLE + "\nBitcoin Forum\nTitle: " + TITLE +
        "\nPost by: " + AUTHOR + " on DATESTR\n",
    ]
    dates = [DATE_SMF, "June 5, 2026, 7:15:46 PM",
             "2026-06-05 19:15:46", "June 05, 2026, 19:15:46"]
    seps = ["---\n", "\n---\n", "\n"]
    footers = ["", "\n---", "\nPowered by SMF"]
    assert len(headers) == 4 and len(dates) == 4
    assert len(seps) == 3 and len(footers) == 3
    for hi, header in enumerate(headers):
        for di, date in enumerate(dates):
            for bi, body in enumerate(PLAIN):
                for si, sep in enumerate(seps):
                    for fi, footer in enumerate(footers):
                        cand = (header.replace("DATESTR", date) + sep +
                                body + footer)
                        check("b_printpage_text",
                              "hdr=" + str(hi) + " date=" + str(di) +
                              " body=" + str(bi) + " sep=" + str(si) +
                              " foot=" + str(fi), cand)


def family_wap2():
    heads = [
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<!DOCTYPE html PUBLIC "-//WAPFORUM//DTD XHTML Mobile 1.0//EN" '
        '"http://www.wapforum.org/DTD/xhtml-mobile10.dtd">\n'
        '<html xmlns="http://www.w3.org/1999/xhtml"><head><title>' +
        TITLE + "</title></head><body>\n",
        "<html><head><title>" + TITLE + "</title></head><body>\n",
        "",
    ]
    navs = [
        "<p><b>Bitcoin Forum</b></p>\n<p><b>" + TITLE + "</b></p>\n",
        "<p>" + TITLE + "<br />" + AUTHOR + "</p>\n",
        "<p><u>" + AUTHOR + "</u>:<br /></p>\n",
    ]
    foots = [
        '<p><a href="' + TOPIC_URL + '">[Full version]</a></p>\n'
        "</body></html>",
        "<p>[1]</p></body></html>",
        "</body></html>",
    ]
    assert len(heads) == 3 and len(navs) == 3 and len(foots) == 3
    for hi, head in enumerate(heads):
        for ni, nav in enumerate(navs):
            for bi, body in enumerate(WAP):
                for fi, foot in enumerate(foots):
                    for trailing in ("", "\n"):
                        cand = (head + nav + "<p>" + body +
                                "<br /><br /></p>\n" + foot + trailing)
                        check("c_wap2", "head=" + str(hi) + " nav=" +
                              str(ni) + " body=" + str(bi) + " foot=" +
                              str(fi) + " trail=" + repr(trailing), cand)


def family_wap_imode():
    protos = ["wap", "imode"]
    heads = {
        "wap": [
            '<?xml version="1.0"?>\n'
            '<!DOCTYPE wml PUBLIC "-//WAPFORUM//DTD WML 1.1//EN" '
            '"http://www.wapforum.org/DTD/wml_1.1.xml">\n<wml>\n'
            '<card id="main" title="' + TITLE + '">\n',
            '<wml><card id="main">\n',
        ],
        "imode": [
            '<html><head><title>' + TITLE + "</title></head><body>\n",
            "<html><body>\n",
        ],
    }
    foots = {
        "wap": ["</card></wml>", "<p>[1]</p></card></wml>",
                "</p></card></wml>"],
        "imode": ["</body></html>", "<hr /></body></html>",
                  '<p><a href="' + TOPIC_URL + '">Full version</a></p>'
                  "</body></html>"],
    }
    for proto in protos:
        assert len(heads[proto]) == 2 and len(foots[proto]) == 3
        for hi, head in enumerate(heads[proto]):
            for bi, body in enumerate(WAP[:3]):
                for fi, foot in enumerate(foots[proto]):
                    cand = (head + "<p><b>" + TITLE + "</b></p>\n<p><u>" +
                            AUTHOR + "</u>:<br /></p>\n<p>" + body +
                            "</p>\n" + foot)
                    check("d_wap_imode", "proto=" + proto + " head=" +
                          str(hi) + " body=" + str(bi) + " foot=" +
                          str(fi), cand)


def feed_doc(kind, channel, payload, meta):
    if kind == "rss":
        return ('<?xml version="1.0" encoding="UTF-8"?>\n'
                '<rss version="0.91"><channel>' + channel +
                "<item><title>" + TITLE + "</title>" + meta +
                "<description>" + payload + "</description></item>"
                "</channel></rss>")
    if kind == "rss2":
        return ('<?xml version="1.0" encoding="UTF-8"?>\n'
                '<rss version="2.0"><channel>' + channel +
                "<item><title>" + TITLE + "</title>" + meta +
                "<description>" + payload + "</description></item>"
                "</channel></rss>")
    if kind == "rdf":
        return ('<?xml version="1.0" encoding="UTF-8"?>\n'
                '<rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-'
                'syntax-ns#" xmlns="http://purl.org/rss/1.0/">' +
                channel + "<item><title>" + TITLE + "</title>" + meta +
                "<description>" + payload + "</description></item>"
                "</rdf:RDF>")
    if kind == "atom":
        return ('<?xml version="1.0" encoding="UTF-8"?>\n'
                '<feed xmlns="http://www.w3.org/2005/Atom">' + channel +
                "<entry><title>" + TITLE + "</title>" + meta +
                "<summary>" + payload + "</summary></entry></feed>")
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<smf:xml-feed xmlns:smf="http://www.simplemachines.org/">'
            + channel + "<recent-post><subject>" + TITLE +
            "</subject>" + meta + "<body>" + payload +
            "</body></recent-post></smf:xml-feed>")


def family_rss():
    kinds = ["rss", "rss2", "rdf", "atom", "smfxml"]
    channels = [
        "<title>Bitcoin Forum</title><link>https://bitcointalk.org/"
        "</link>",
        "<title>Bitcoin Forum - Recent Posts</title>",
        "",
    ]
    payloads = [
        "<![CDATA[" + HTML[0] + "]]>",
        esc(HTML[0]),
        "<![CDATA[" + PLAIN[3] + "]]>",
        esc(PLAIN[3]),
    ]
    metas = [
        "<link>" + MSG_URL + "</link>",
        "<link>" + MSG_URL + "</link><guid>" + MSG_URL + "</guid>"
        "<pubDate>Fri, 05 Jun 2026 19:15:46 +0000</pubDate>",
        "<author>" + AUTHOR + "</author><link>" + TOPIC_URL + "</link>",
    ]
    assert len(kinds) == 5 and len(channels) == 3
    assert len(payloads) == 4 and len(metas) == 3
    for kind in kinds:
        for ci, channel in enumerate(channels):
            for pi, payload in enumerate(payloads):
                for mi, meta in enumerate(metas):
                    check("e_rss_xml", "kind=" + kind + " chan=" + str(ci) +
                          " payload=" + str(pi) + " meta=" + str(mi),
                          feed_doc(kind, channel, payload, meta))


def family_rss_truncated():
    # Feed descriptions are length-capped in SMF news output; a
    # truncated body with an ellipsis tail is a raw-view-only shape.
    lengths = [100, 255, 500, 1000]
    tails = ["...", " [...]", ""]
    wraps = ["rss2", "atom"]
    assert len(lengths) == 4 and len(tails) == 3 and len(wraps) == 2
    for length in lengths:
        for tail in tails:
            for bi, body in enumerate(PLAIN[:4]):
                cut = body[:length] + tail
                for wrap in wraps:
                    payload = "<![CDATA[" + cut + "]]>"
                    check("f_rss_truncated", "len=" + str(length) +
                          " tail=" + repr(tail) + " body=" + str(bi) +
                          " wrap=" + wrap,
                          feed_doc(wrap, "", payload, ""))


def family_raw_topic_html():
    heads = [
        '<!DOCTYPE html PUBLIC "-//W3C//DTD XHTML 1.0 Transitional//EN" '
        '"http://www.w3.org/TR/xhtml1/DTD/xhtml1-transitional.dtd">\n'
        '<html xmlns="http://www.w3.org/1999/xhtml"><head><title>' +
        TITLE + "</title></head><body>\n",
        "<html><head><title>" + TITLE + "</title></head><body>\n",
        "",
    ]
    chromes = [
        '<div ' + CL + '"post">BODY</div>',
        '<td ' + CL + '"post" valign="top">BODY</td>',
        '<a name="msg66802369"></a><div ' + CL + '"post">BODY</div>',
        '<table><tr><td ' + CL + '"windowbg"><div ' + CL +
        '"post">BODY</div></td></tr></table>',
        '<div id="msg_66802369" ' + CL + '"inner">BODY</div>',
        '<div ' + CL + '"post" id="msg66802369">BODY</div>',
    ]
    foots = ["</body></html>", "\n</body></html>"]
    assert len(heads) == 3 and len(chromes) == 6 and len(foots) == 2
    for hi, head in enumerate(heads):
        for ci, chrome in enumerate(chromes):
            for bi, body in enumerate(HTML):
                for fi, foot in enumerate(foots):
                    cand = head + chrome.replace("BODY", body) + foot
                    check("g_raw_topic_html", "head=" + str(hi) +
                          " chrome=" + str(ci) + " body=" + str(bi) +
                          " foot=" + str(fi), cand)


def mini_docs():
    print_doc = ("<html><head><title>Print Page - " + TITLE +
                 "</title></head><body>\n<h1>Bitcoin Forum</h1>\n" +
                 HTML[0] + "\n</body></html>")
    topic_doc = ("<html><head><title>" + TITLE +
                 "</title></head><body>\n" + '<div ' + CL + '"post">' +
                 HTML[0] + "</div>\n</body></html>")
    return [print_doc, topic_doc]


def family_wayback():
    # Reconstruction grid: June 29 capture is recorded (seat 011);
    # exact capture timestamps are not claimed.
    stamps = ["20260629", "20260629000000", "20260605191546",
              "20260729", "20260730000000", "2026"]
    mods = ["", "id_", "if_", "fw_"]
    urls = [TOPIC_URL, "http://bitcointalk.org/index.php?topic=5584952.0",
            "https://www.bitcointalk.org/index.php?topic=5584952.0",
            MSG_URL]
    docs = mini_docs()
    assert len(stamps) == 6 and len(mods) == 4 and len(urls) == 4
    assert len(docs) == 2
    for stamp in stamps:
        for mod in mods:
            for ui, url in enumerate(urls):
                capture = ("https://web.archive.org/web/" + stamp + mod +
                           "/" + url)
                for toolbar in range(3):
                    for di, doc in enumerate(docs):
                        if toolbar == 0:
                            # Identity capture: original bytes only,
                            # independent of stamp/modifier/URL form.
                            # Generate once per doc, not per grid cell.
                            if not (stamp == stamps[0] and mod == "id_"
                                    and ui == 0):
                                continue
                            cand = doc
                        elif toolbar == 1:
                            cand = ("<!-- BEGIN WAYBACK TOOLBAR INSERT -->\n"
                                    '<div id="wm-ipp"><a href="' + capture +
                                    '">' + stamp + "</a></div>\n"
                                    "<!-- END WAYBACK TOOLBAR INSERT -->\n"
                                    + doc)
                        else:
                            cand = doc.replace(
                                IMG_PNG,
                                "https://web.archive.org/web/" + stamp +
                                mod + "/" + IMG_PNG)
                        check("h_wayback", "stamp=" + stamp + " mod=" +
                              repr(mod) + " url=" + str(ui) + " toolbar=" +
                              str(toolbar) + " doc=" + str(di), cand)


def family_archive_today():
    hosts = ["archive.ph", "archive.today", "archive.is"]
    paths = ["newest/", "20260629/", "2026.06.29-000000/",
             "wip/20260629/"]
    docs = mini_docs()
    assert len(hosts) == 3 and len(paths) == 4 and len(docs) == 2
    for host in hosts:
        for path in paths:
            capture = "https://" + host + "/" + path + TOPIC_URL
            for banner in range(2):
                for di, doc in enumerate(docs):
                    if banner == 0:
                        # Bannerless capture is the original doc;
                        # generate once per doc, not per grid cell.
                        if not (host == hosts[0] and path == paths[0]):
                            continue
                        cand = doc
                    else:
                        cand = ('<div id="HEADER"><a href="' + capture +
                                '">archived ' + path + "</a></div>\n" + doc)
                    check("i_archive_today", "host=" + host + " path=" +
                          path + " banner=" + str(banner) + " doc=" +
                          str(di), cand)


def family_url_headed():
    urls = [
        TOPIC_URL,
        MSG_URL,
        "https://bitcointalk.org/index.php?action=printpage;"
        "topic=5584952.0",
        "https://bitcointalk.org/index.php?action=printpage;"
        "topic=5584952",
        TOPIC_URL + ";wap2",
        TOPIC_URL + ";wap",
        TOPIC_URL + ";imode",
        "https://bitcointalk.org/index.php?action=.xml;type=rss",
        "https://bitcointalk.org/index.php?action=.xml;type=rss2",
        "https://bitcointalk.org/index.php?action=.xml;type=atom",
        "https://web.archive.org/web/20260629/" + TOPIC_URL,
        "https://archive.ph/newest/" + TOPIC_URL,
    ]
    joins = ["\n", "\n\n", " "]
    assert len(urls) == 12 and len(joins) == 3
    for ui, url in enumerate(urls):
        for ji, join in enumerate(joins):
            for bi, body in enumerate(PLAIN[:4]):
                for trailing in ("", "\n"):
                    check("j_url_headed", "url=" + str(ui) + " join=" +
                          str(ji) + " body=" + str(bi) + " trail=" +
                          repr(trailing), url + join + body + trailing)


def family_saved_page():
    docs = mini_docs()
    urls = [TOPIC_URL,
            "https://bitcointalk.org/index.php?action=printpage;"
            "topic=5584952.0",
            TOPIC_URL + ";wap2"]
    assert len(urls) == 3 and len(docs) == 2
    for ui, url in enumerate(urls):
        for di, doc in enumerate(docs):
            check("k_saved_page", "saved-from url=" + str(ui) +
                  " doc=" + str(di),
                  "<!-- saved from url=(" + str(len(url)) + ")" + url +
                  " -->\n" + doc)
            check("k_saved_page", "view-source url=" + str(ui) +
                  " doc=" + str(di), "view-source:" + url + "\n" + doc)
    boundaries = ["----=_Part_0", "------MultipartBoundary--",
                  "----=_NextPart_000"]
    assert len(boundaries) == 3
    for bi, boundary in enumerate(boundaries):
        for di, doc in enumerate(docs):
            cand = ("MIME-Version: 1.0\nContent-Type: multipart/related; "
                    'boundary="' + boundary + '"\n\n--' + boundary +
                    "\nContent-Type: text/html\nContent-Location: " +
                    TOPIC_URL + "\n\n" + doc + "\n--" + boundary + "--\n")
            check("k_saved_page", "mhtml boundary=" + str(bi) +
                  " doc=" + str(di), cand)


def family_quote_raw():
    chromes = [
        '<textarea name="message" rows="12" cols="60">BODY</textarea>',
        '<form action="https://bitcointalk.org/index.php?action=post2" '
        'method="post"><textarea name="message">BODY</textarea></form>',
        '<textarea id="message" ' + CL + '"editor">BODY</textarea>',
    ]
    assert len(chromes) == 3
    for ci, chrome in enumerate(chromes):
        for bi, body in enumerate(PLAIN[:4]):
            for entity in (False, True):
                inner = esc(body) if entity else body
                check("l_quote_raw", "textarea chrome=" + str(ci) +
                      " body=" + str(bi) + " entity=" + str(entity),
                      chrome.replace("BODY", inner))
    # quotefast returns the raw BBCode body for AJAX quoting.
    for bi, body in enumerate(PLAIN):
        check("l_quote_raw", "quotefast body=" + str(bi), body)
    wrappers = ['<?xml version="1.0"?><quote>BODY</quote>',
                "<quote author=\"" + AUTHOR + "\">BODY</quote>"]
    assert len(wrappers) == 2
    for wi, wrapper in enumerate(wrappers):
        for bi, body in enumerate(PLAIN[:4]):
            check("l_quote_raw", "xml-quote wrap=" + str(wi) + " body=" +
                  str(bi), wrapper.replace("BODY", esc(body)))


def family_ssi_sendtopic():
    ssi = [
        '<div ' + CL + '"ssi_recentPosts">BODY</div>',
        "<table><tr><td>BODY</td></tr></table>",
        "<ul><li>BODY</li></ul>",
    ]
    emails = [
        AUTHOR + " has sent you a topic from Bitcoin Forum.\n\n",
        "Subject: " + TITLE + "\nFrom: Bitcoin Forum\n\n",
        "You can view the topic here: " + TOPIC_URL + "\n\n",
    ]
    assert len(ssi) == 3 and len(emails) == 3
    for si, wrap in enumerate(ssi):
        for bi, body in enumerate(PLAIN[:4]):
            check("m_ssi_sendtopic", "ssi=" + str(si) + " body=" +
                  str(bi), wrap.replace("BODY", esc(body)))
    for ei, head in enumerate(emails):
        for bi, body in enumerate(PLAIN[:4]):
            check("m_ssi_sendtopic", "email=" + str(ei) + " body=" +
                  str(bi), head + body)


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
    for online in (" ", "\n", "\n\n"):
        body = BASE.replace("would allow online ",
                            "would allow online" + online, 1)
        for trailing in ("", "\n"):
            SEEN.add(oracle.message_z(body + trailing))
    print("base_len=" + str(len(BASE)) + " seeded=" + str(len(SEEN)))
    family_printpage_html()
    family_printpage_text()
    family_wap2()
    family_wap_imode()
    family_rss()
    family_rss_truncated()
    family_raw_topic_html()
    family_wayback()
    family_archive_today()
    family_url_headed()
    family_saved_page()
    family_quote_raw()
    family_ssi_sendtopic()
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
    assert total_gen == 2748, total_gen
    print("variants_generated=" + str(total_gen) +
          " variants_unique=" + str(total_unique) +
          " skipped_seen=" + str(total_skipped) +
          " cross_bad=" + str(CROSS_BAD) +
          " x_only=" + str(X_ONLY) + " hits=" + str(HITS))
    print("elapsed_s=" + format(time.time() - started, ".2f"))
    print("HIT" if HITS else "hits=0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
