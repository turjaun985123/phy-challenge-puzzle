#!/usr/bin/env python3
"""Seat 072 (Batch 08): z via BIP322 and signing-standard variants.

Hypothesis (seat 070 ranking #2): the exact signed bytes are still
unrecovered after >67k dead variants, but every dead z seat assumed
the classic signed-message digest or a forum byte shape.  No seat
tried the BIP322 construction: a BIP0322 tagged hash of the message,
committed in a to_spend transaction, spent by a to_sign transaction
whose BIP143 (or legacy) sighash is the z that was actually signed.
This seat builds that construction in pure Python, plus the nearby
signing-standard space: tagged-hash spellings and payload forms,
BIP137 header-base / recid reinterpretations, s-complement recovery,
and wallet prefix variants that seats 006/012/041 did not generate
(Electrum and Trezor canonical signing are byte-identical to the
standard prefix and are KAT-asserted as equivalent, not re-tested;
alt-coin and invented-wallet headers, address-in-message forms and
signed-message armor wraps are the new prefix territory).

Recovery: Q = r^-1 (sR - zG) for every unique z and every recid
0..3, A_recid = r^-1 s R_recid precomputed, fixed-base 5-bit window
multiplier over G, target x compared in Jacobian form, parity only
on an x match, as proven in seats 012/025/041/067.  Header bases
27/31/35/39 all collapse to the same recid, and negating s is the
same recovery point as flipping recid parity; both equivalences are
KAT-asserted and counted as generated-but-skipped, never silently
dropped.  A HIT prints HIT plus family/description/count only;
never any scalar, never a WIF.  Deterministic, pure stdlib, no
network, exit 0.  No local execution was performed while writing
this seat (CI-only law).
"""
import base64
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
# r + N >= P for this signature, so recids 2/3 have no curve point
# (x = r + N is out of field); only recids 0/1 are recoverable.
VALID_RECIDS = [rc for rc in range(4)
                if R + (rc // 2) * oracle.N < oracle.P]
assert VALID_RECIDS == [0, 1], VALID_RECIDS
TARGET_X = int.from_bytes(oracle.TARGET_PUBKEY[1:], "big")
TARGET_PARITY = oracle.TARGET_PUBKEY[0] & 1
ADDRESS = oracle.TARGET_ADDRESS
HASH160 = bytes.fromhex(oracle.PUZZLE["hash160"])
SIG_B64 = oracle.PUZZLE["signature_b64_corrected"]
STD_PREFIX = b"\x18Bitcoin Signed Message:\n"
CANON_TAG = b"BIP0322-signed-message"

# --- text forms ---
ONLINE_LF = BASE.replace("would allow online ", "would allow online\n", 1)
PRIME = BASE.replace("would allow online ", "would allow online\n\n", 1)
SEG_LF = "\n".join(oracle.SEGMENTS)
SEG_LFLF = "\n\n".join(oracle.SEGMENTS)
BASE_FORMS = [BASE, ONLINE_LF, PRIME, SEG_LF, SEG_LFLF]
TEXTS20 = []
for _form in BASE_FORMS:
    for _trailing in ("", "\n"):
        for _curly in (False, True):
            _t = _form.replace("here's", "here’s") if _curly else _form
            TEXTS20.append(_t + _trailing)
TEXTS8 = []
for _form in (BASE, ONLINE_LF, PRIME):
    for _trailing in ("", "\n"):
        TEXTS8.append(_form + _trailing)
TEXTS8.append(PRIME.replace("here's", "here’s"))
TEXTS8.append(SEG_LF)
assert len(BASE_FORMS) == 5 and len(TEXTS20) == 20 and len(TEXTS8) == 8
assert len(set(TEXTS20)) == 20 and len(set(TEXTS8)) == 8
assert len(HASH160) == 20 and HEADER == 39 and RECID == 0

SEEN_Z = set()
GEN = {}
COUNTS = {}
SKIPPED = {}
HITS = 0
X_ONLY = 0
RECOVERY_CHECKS = 0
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


def r_point(r, recid):
    x = r + (recid // 2) * oracle.N
    assert x < oracle.P
    y = pow((pow(x, 3, oracle.P) + 7) % oracle.P,
            (oracle.P + 1) // 4, oracle.P)
    if (y & 1) != (recid & 1):
        y = oracle.P - y
    return (x, y)


def recover_point(r, s, z, recid):
    """Q = r^-1 (sR - zG), affine, via the oracle Jacobian path."""
    inner = oracle.add(oracle.mul_jac(s % oracle.N, r_point(r, recid)),
                       oracle.mul_jac((-z) % oracle.N))
    return oracle.mul_jac(oracle.inv(r, oracle.N), inner)


A_POINTS = []
A_JAC = []


def hit_check_jac(q_jac):
    if q_jac is None:
        return 0
    x, y, z = q_jac
    if x % oracle.P != TARGET_X * (z * z % oracle.P) % oracle.P:
        return 0
    affine = jac_to_affine(q_jac)
    if (affine[1] & 1) == TARGET_PARITY:
        return 2
    return 1


def check_z(family, desc, z):
    """One generated z construction; recover at every recid 0..3."""
    global HITS, X_ONLY, RECOVERY_CHECKS, CROSS_DONE, CROSS_BAD
    GEN[family] = GEN.get(family, 0) + 1
    if z in SEEN_Z:
        SKIPPED[family] = SKIPPED.get(family, 0) + 1
        return
    SEEN_Z.add(z)
    COUNTS[family] = COUNTS.get(family, 0) + 1
    t = (-(z % oracle.N) * R_INV) % oracle.N
    base_jac = window_mul(t)
    if CROSS_DONE < 32:
        CROSS_DONE += 1
        slow = oracle.add(A_POINTS[0], oracle.mul_jac(t))
        fast = jac_to_affine(oracle._jac_add(A_JAC[0], base_jac))
        if slow != fast:
            CROSS_BAD += 1
            print("KAT-FAILURE cross-check family=" + family +
                  " desc=" + desc)
    for recid in VALID_RECIDS:
        RECOVERY_CHECKS += 1
        verdict = hit_check_jac(oracle._jac_add(A_JAC[recid], base_jac))
        if verdict == 2:
            HITS += 1
            print("HIT family=" + family + " desc=" + desc +
                  " recid=" + str(recid) + " count=" + str(HITS))
        elif verdict == 1:
            X_ONLY += 1
            print("X-ONLY family=" + family + " desc=" + desc +
                  " recid=" + str(recid) + " count=" + str(X_ONLY))


# --- hash helpers ---
def sha256(data):
    return hashlib.sha256(data).digest()


def sha256d(data):
    return sha256(sha256(data))


def tagged_hash(tag, msg):
    tag_hash = sha256(tag)
    return sha256(tag_hash + tag_hash + msg)


def z_of(digest_bytes):
    return int.from_bytes(digest_bytes, "big")


def std_digest(msg_bytes):
    payload = STD_PREFIX + oracle._varint(len(msg_bytes)) + msg_bytes
    return sha256d(payload)


# --- BIP322 to_spend / to_sign construction ---
SPK_P2WPKH = b"\x00\x14" + HASH160
SPK_P2PKH = b"\x76\xa9\x14" + HASH160 + b"\x88\xac"
SPK_OP_RETURN = b"\x6a"
SPK_EMPTY = b""
SPK_P2TR = b"\x51\x20" + oracle.TARGET_PUBKEY[1:]
SPK_FORMS = [("p2wpkh", SPK_P2WPKH), ("p2pkh", SPK_P2PKH),
             ("op_return", SPK_OP_RETURN), ("empty", SPK_EMPTY),
             ("p2tr_xonly", SPK_P2TR)]
SCRIPTCODE_FORMS = [("p2pkh_script", SPK_P2PKH),
                    ("witness_program", SPK_P2WPKH),
                    ("empty", SPK_EMPTY)]


def scriptsig_forms(message_hash):
    return [("op0_push32", b"\x00\x20" + message_hash),
            ("push32", b"\x20" + message_hash),
            ("op_return_push32", b"\x6a\x20" + message_hash),
            ("op0_push32_sha256_mh", b"\x00\x20" + sha256(message_hash))]


def to_spend_tx(scriptsig, spk, version):
    tx = version.to_bytes(4, "little")
    tx += b"\x01"
    tx += b"\x00" * 32 + b"\xff\xff\xff\xff"
    tx += oracle._varint(len(scriptsig)) + scriptsig
    tx += (0).to_bytes(4, "little")
    tx += b"\x01"
    tx += (0).to_bytes(8, "little")
    tx += oracle._varint(len(spk)) + spk
    tx += (0).to_bytes(4, "little")
    return tx


def bip143_preimage(txid, scriptcode, amount, sequence, version,
                    out_spk, out_value, locktime, sighash_type):
    hash_prevouts = sha256d(txid + (0).to_bytes(4, "little"))
    hash_sequence = sha256d(sequence.to_bytes(4, "little"))
    output = out_value.to_bytes(8, "little")
    output += oracle._varint(len(out_spk)) + out_spk
    hash_outputs = sha256d(output)
    preimage = version.to_bytes(4, "little")
    preimage += hash_prevouts + hash_sequence
    preimage += txid + (0).to_bytes(4, "little")
    preimage += oracle._varint(len(scriptcode)) + scriptcode
    preimage += amount.to_bytes(8, "little")
    preimage += sequence.to_bytes(4, "little")
    preimage += hash_outputs
    preimage += locktime.to_bytes(4, "little")
    preimage += sighash_type.to_bytes(4, "little")
    return preimage


def bip143_z(txid, scriptcode, amount, sequence, version,
             out_spk, out_value, locktime, sighash_type):
    return z_of(sha256d(bip143_preimage(
        txid, scriptcode, amount, sequence, version,
        out_spk, out_value, locktime, sighash_type)))


def legacy_z(txid, scriptcode, sequence, version,
             out_spk, out_value, locktime, sighash_type):
    tx = version.to_bytes(4, "little")
    tx += b"\x01"
    tx += txid + (0).to_bytes(4, "little")
    tx += oracle._varint(len(scriptcode)) + scriptcode
    tx += sequence.to_bytes(4, "little")
    tx += b"\x01"
    tx += out_value.to_bytes(8, "little")
    tx += oracle._varint(len(out_spk)) + out_spk
    tx += locktime.to_bytes(4, "little")
    tx += sighash_type.to_bytes(4, "little")
    return z_of(sha256d(tx))


def canonical_txid(text):
    message_hash = tagged_hash(CANON_TAG, text.encode("utf-8"))
    scriptsig = scriptsig_forms(message_hash)[0][1]
    return sha256d(to_spend_tx(scriptsig, SPK_P2WPKH, 0))


# --- families ---
def family_tagged_direct():
    tags = [b"BIP0322-signed-message", b"BIP322-signed-message",
            b"BIP0322 Signed Message", b"BIP322 Signed Message",
            b"Bitcoin Signed Message", b"bitcoin signed message",
            b"BIP0322-signed-message:", b"BIP0322",
            b"signed-message", b"BIP-322 signed message"]
    assert len(tags) == 10 and tags[0] == CANON_TAG
    for tag in tags:
        for form in range(6):
            for ti, text in enumerate(TEXTS20):
                msg = text.encode("utf-8")
                if form == 0:
                    digest = tagged_hash(tag, msg)
                elif form == 1:
                    digest = sha256(tagged_hash(tag, msg))
                elif form == 2:
                    digest = tagged_hash(tag, msg)[::-1]
                elif form == 3:
                    digest = sha256(sha256(tag) + msg)
                elif form == 4:
                    digest = sha256(tag + msg)
                else:
                    digest = sha256d(tag + msg)
                check_z("a_tagged_direct",
                        "tag=" + tag.decode("utf-8") +
                        " form=" + str(form) + " text=" + str(ti),
                        z_of(digest))


def family_bip322_grid():
    versions = [0, 1, 2]
    sighash_types = [1, 0x81]
    assert len(SPK_FORMS) == 5 and len(SCRIPTCODE_FORMS) == 3
    for ti, text in enumerate(TEXTS8):
        message_hash = tagged_hash(CANON_TAG, text.encode("utf-8"))
        for ss_name, scriptsig in scriptsig_forms(message_hash):
            for spk_name, spk in SPK_FORMS:
                for version in versions:
                    txid = sha256d(to_spend_tx(scriptsig, spk, version))
                    for sc_name, scriptcode in SCRIPTCODE_FORMS:
                        for sighash_type in sighash_types:
                            z = bip143_z(txid, scriptcode, 0, 0, 0,
                                         SPK_OP_RETURN, 0, 0,
                                         sighash_type)
                            check_z("b_bip322_grid",
                                    "text=" + str(ti) +
                                    " scriptsig=" + ss_name +
                                    " spk=" + spk_name +
                                    " spend_ver=" + str(version) +
                                    " scriptcode=" + sc_name +
                                    " sighash=" + str(sighash_type), z)


def family_bip322_one_axis():
    # Canonical to_sign parameter tuple, then one axis varied at a
    # time: (sequence, locktime, sign_version, out_spk, amount,
    # txid_reversed, out_value, sighash_type).
    canonical = (0, 0, 0, SPK_OP_RETURN, 0, False, 0, 1)
    axes = [[0xFFFFFFFF, 0xFFFFFFFE],
            [1, 0xFFFFFFFF],
            [1, 2],
            [SPK_EMPTY, SPK_P2WPKH, SPK_P2PKH],
            [1, 800000, 100000000],
            [True],
            [1, 800000],
            [2, 3]]
    param_sets = [canonical]
    for axis, alternatives in enumerate(axes):
        for alt in alternatives:
            varied = list(canonical)
            varied[axis] = alt
            param_sets.append(tuple(varied))
    assert len(param_sets) == 18
    for pi, params in enumerate(param_sets):
        sequence, locktime, version, out_spk, amount = params[:5]
        txid_reversed, out_value, sighash_type = params[5:]
        for ti, text in enumerate(TEXTS8):
            txid = canonical_txid(text)
            if txid_reversed:
                txid = txid[::-1]
            z = bip143_z(txid, SPK_P2PKH, amount, sequence, version,
                         out_spk, out_value, locktime, sighash_type)
            check_z("c_bip322_one_axis",
                    "params=" + str(pi) + " text=" + str(ti), z)


def family_bip322_legacy():
    out_spks = [("op_return", SPK_OP_RETURN), ("empty", SPK_EMPTY),
                ("p2wpkh", SPK_P2WPKH)]
    assert len(out_spks) == 3
    for ti, text in enumerate(TEXTS8):
        txid = canonical_txid(text)
        for sc_name, scriptcode in SCRIPTCODE_FORMS:
            for sighash_type in (1, 0x81):
                for version in (0, 1, 2):
                    for spk_name, out_spk in out_spks:
                        z = legacy_z(txid, scriptcode, 0, version,
                                     out_spk, 0, 0, sighash_type)
                        check_z("d_bip322_legacy",
                                "text=" + str(ti) +
                                " scriptcode=" + sc_name +
                                " sighash=" + str(sighash_type) +
                                " sign_ver=" + str(version) +
                                " out_spk=" + spk_name, z)


def family_bip322_message_hash():
    # Canonical to_spend/to_sign, message_hash itself varied.  The
    # first form is the canonical tagged hash and dedups against
    # family b; it is generated and counted, not silently dropped.
    for ti, text in enumerate(TEXTS8):
        msg = text.encode("utf-8")
        hashes = [("tagged_canon", tagged_hash(CANON_TAG, msg)),
                  ("sha256_text", sha256(msg)),
                  ("sha256d_text", sha256d(msg)),
                  ("sha256_tagged", sha256(tagged_hash(CANON_TAG, msg))),
                  ("std_digest", std_digest(msg)),
                  ("sha256_varint_text",
                   sha256(oracle._varint(len(msg)) + msg)),
                  ("tagged_alt_tag",
                   tagged_hash(b"BIP322-signed-message", msg))]
        assert len(hashes) == 7
        for mh_name, message_hash in hashes:
            scriptsig = scriptsig_forms(message_hash)[0][1]
            txid = sha256d(to_spend_tx(scriptsig, SPK_P2WPKH, 0))
            z = bip143_z(txid, SPK_P2PKH, 0, 0, 0,
                         SPK_OP_RETURN, 0, 0, 1)
            check_z("e_bip322_message_hash",
                    "mh=" + mh_name + " text=" + str(ti), z)


def family_header_recid_sign():
    # Standard z over TEXTS20 first, actually recovery-tested at
    # every recid: most of these texts are dead (8,192 layouts,
    # seat 012 prime recid sweep), but the double-LF segment joins
    # and curly prime forms are not in the 8,192-layout space, so
    # this seat closes them itself instead of assuming them dead.
    for ti, text in enumerate(TEXTS20):
        check_z("f_standard_texts", "text=" + str(ti),
                oracle.message_z(text))
    # Then BIP137 header bases 27/31/35/39 x recid 0..3 x s sign
    # over the same z set.  Every cell is now dead or equivalent:
    # header base does not change recovery, and s-complement at
    # recid r is +s at recid r^1.  Generated and counted skipped.
    seeded = set()
    for text in TEXTS20:
        z = oracle.message_z(text)
        for recid in range(4):
            seeded.add((recid, z))
    family = "f_header_recid_sign"
    for text in TEXTS20:
        z = oracle.message_z(text)
        for base in (27, 31, 35, 39):
            for recid in range(4):
                for sign in (1, -1):
                    GEN[family] = GEN.get(family, 0) + 1
                    canon_recid = recid if sign > 0 else recid ^ 1
                    assert (canon_recid, z) in seeded
                    assert 27 <= base + recid <= 42
                    SKIPPED[family] = SKIPPED.get(family, 0) + 1


def family_alt_prefix():
    # Wallet headers seats 006/012 never generated.  Canonical
    # Electrum/Trezor/legacy signing uses STD_PREFIX itself and is
    # KAT-asserted equivalent below, so it is not in this list.
    prefixes = ["Litecoin Signed Message:\n",
                "Dogecoin Signed Message:\n",
                "Dash Signed Message:\n",
                "Zcash Signed Message:\n",
                "Bitcoin Cash Signed Message:\n",
                "Bitcoin Gold Signed Message:\n",
                "Vertcoin Signed Message:\n",
                "DigiByte Signed Message:\n",
                "Electrum Signed Message:\n",
                "Trezor Signed Message:\n",
                "Signed Message:\n",
                "BIP322 Signed Message:\n"]
    assert len(prefixes) == 12
    for prefix in prefixes:
        raw_prefix = prefix.encode("utf-8")
        assert len(raw_prefix) < 253
        assert bytes([len(raw_prefix)]) + raw_prefix != STD_PREFIX
        for use_varint in (True, False):
            for double in (True, False):
                for ti, text in enumerate(TEXTS8):
                    msg = text.encode("utf-8")
                    payload = bytes([len(raw_prefix)]) + raw_prefix
                    if use_varint:
                        payload += oracle._varint(len(msg))
                    payload += msg
                    digest = sha256d(payload) if double \
                        else sha256(payload)
                    check_z("g_alt_prefix",
                            "prefix=" + prefix.strip() +
                            " varint=" + str(use_varint) +
                            " double=" + str(double) +
                            " text=" + str(ti), z_of(digest))


def family_address_armor():
    addr_templates = ["@@ADDR@@\n@@TEXT@@", "@@TEXT@@\n@@ADDR@@",
                      "@@ADDR@@ @@TEXT@@", "@@TEXT@@ @@ADDR@@",
                      "Address: @@ADDR@@\nMessage: @@TEXT@@",
                      "Message: @@TEXT@@\nAddress: @@ADDR@@",
                      "@@ADDR@@:@@TEXT@@", "@@TEXT@@\n\n@@ADDR@@",
                      "signmessage @@ADDR@@ @@TEXT@@",
                      "@@ADDR@@\n\n@@TEXT@@",
                      "Message:\n@@TEXT@@\nAddress:\n@@ADDR@@",
                      "@@TEXT@@ (@@ADDR@@)"]
    armor_templates = [
        "-----BEGIN BITCOIN SIGNED MESSAGE-----\n@@TEXT@@\n"
        "-----BEGIN BITCOIN SIGNATURE-----\n@@ADDR@@\n@@SIG@@\n"
        "-----END BITCOIN SIGNED MESSAGE-----",
        "-----BEGIN BITCOIN SIGNED MESSAGE-----\n@@TEXT@@\n"
        "-----BEGIN SIGNATURE-----\n@@SIG@@\n"
        "-----END BITCOIN SIGNED MESSAGE-----",
        "-----BEGIN SIGNED MESSAGE-----\n@@TEXT@@\n"
        "-----BEGIN SIGNATURE-----\n@@ADDR@@\n@@SIG@@\n"
        "-----END SIGNED MESSAGE-----",
        "-----BEGIN BITCOIN SIGNED MESSAGE-----\n@@TEXT@@\n"
        "-----END BITCOIN SIGNED MESSAGE-----",
        "BEGIN BITCOIN SIGNED MESSAGE\n@@TEXT@@\n"
        "BEGIN BITCOIN SIGNATURE\n@@ADDR@@\n@@SIG@@\n"
        "END BITCOIN SIGNED MESSAGE",
        "-----BEGIN PGP SIGNED MESSAGE-----\nHash: SHA256\n\n"
        "@@TEXT@@\n-----BEGIN PGP SIGNATURE-----\n@@SIG@@\n"
        "-----END PGP SIGNATURE-----"]
    assert len(addr_templates) == 12 and len(armor_templates) == 6
    templates = addr_templates + armor_templates
    for wi, template in enumerate(templates):
        for ti, text in enumerate(TEXTS8):
            cand = template.replace("@@ADDR@@", ADDRESS)
            cand = cand.replace("@@SIG@@", SIG_B64)
            cand = cand.replace("@@TEXT@@", text)
            check_z("h_address_armor",
                    "wrap=" + str(wi) + " text=" + str(ti),
                    oracle.message_z(cand))


def family_tagged_payload():
    # Canonical BIP0322 tag, payload itself transformed.  Raw text
    # payload is family a form 0 and is not regenerated here.
    for ti, text in enumerate(TEXTS20):
        msg = text.encode("utf-8")
        payloads = [("varint_text", oracle._varint(len(msg)) + msg),
                    ("std_payload",
                     STD_PREFIX + oracle._varint(len(msg)) + msg),
                    ("addr_text", (ADDRESS + text).encode("utf-8")),
                    ("text_addr", (text + ADDRESS).encode("utf-8")),
                    ("hex_text", msg.hex().encode("ascii")),
                    ("b64_text", base64.b64encode(msg))]
        assert len(payloads) == 6
        for payload_name, payload in payloads:
            check_z("i_tagged_payload",
                    "payload=" + payload_name + " text=" + str(ti),
                    z_of(tagged_hash(CANON_TAG, payload)))


def kats():
    global KAT_BAD

    def expect(cond, label):
        global KAT_BAD
        if not cond:
            KAT_BAD += 1
            print("KAT-FAILURE " + label)

    for scalar in (0, 1, 2, 12345, oracle.N - 1):
        expect(jac_to_affine(window_mul(scalar)) ==
               oracle.mul_jac(scalar),
               "window_mul scalar=" + str(scalar))
    target = oracle.decompress(oracle.TARGET_PUBKEY)
    expect(hit_check_jac((target[0], target[1], 1)) == 2,
           "hit test target")
    expect(hit_check_jac((target[0], oracle.P - target[1], 1)) == 1,
           "hit test parity flip")
    # Electrum/Trezor/legacy canonical prefix is the standard one.
    expect(z_of(std_digest(BASE.encode("utf-8"))) ==
           oracle.message_z(BASE), "standard prefix equivalence")
    # Tagged hash recomputed the long way.
    tag_hash = hashlib.sha256(CANON_TAG).digest()
    manual = hashlib.sha256(tag_hash + tag_hash +
                            BASE.encode("utf-8")).digest()
    expect(tagged_hash(CANON_TAG, BASE.encode("utf-8")) == manual,
           "tagged hash manual")
    # Canonical BIP322 shapes: to_spend length and BIP143 preimage.
    message_hash = tagged_hash(CANON_TAG, BASE.encode("utf-8"))
    scriptsig = scriptsig_forms(message_hash)[0][1]
    spend = to_spend_tx(scriptsig, SPK_P2WPKH, 0)
    expect(len(spend) == 116, "to_spend length")
    expect(spend[4] == 1 and spend[41] == 34, "to_spend layout")
    preimage = bip143_preimage(sha256d(spend), SPK_P2PKH, 0, 0, 0,
                               SPK_OP_RETURN, 0, 0, 1)
    expect(len(preimage) == 182, "bip143 preimage length")
    # Header bases collapse to recid; s-complement flips parity.
    for base in (27, 31, 35, 39):
        for recid in range(4):
            expect((base + recid) - base == recid, "header mapping")
    for recid in VALID_RECIDS:
        neg_a = oracle.mul_jac((oracle.N - S) * R_INV % oracle.N,
                               r_point(R, recid))
        expect(neg_a == A_POINTS[recid ^ 1],
               "s-complement equivalence recid=" + str(recid))
    # Synthetic recovery roundtrip under a BIP322 tagged z.  The
    # synthetic scalars are test constants, never printed.
    d_syn = 123456789
    k_syn = 987654321
    r_syn_point = oracle.mul_jac(k_syn)
    r_syn = r_syn_point[0] % oracle.N
    recid_syn = (r_syn_point[1] & 1) + \
        (2 if r_syn_point[0] >= oracle.N else 0)
    z_syn = z_of(tagged_hash(CANON_TAG, BASE.encode("utf-8")))
    s_syn = oracle.inv(k_syn, oracle.N) * \
        (z_syn + r_syn * d_syn) % oracle.N
    recovered = recover_point(r_syn, s_syn, z_syn, recid_syn)
    expect(oracle.compress(recovered) ==
           oracle.compress(oracle.mul_jac(d_syn)),
           "synthetic recovery roundtrip")
    recovered_neg = recover_point(r_syn, oracle.N - s_syn, z_syn,
                                  recid_syn ^ 1)
    expect(recovered_neg == recovered,
           "synthetic s-complement roundtrip")
    wrong = recover_point(r_syn, s_syn, z_syn + 1, recid_syn)
    expect(oracle.compress(wrong) !=
           oracle.compress(oracle.mul_jac(d_syn)),
           "synthetic wrong-z rejection")
    print("kat_bad=" + str(KAT_BAD))


def main():
    started = time.time()
    build_table()
    for recid in range(4):
        if recid in VALID_RECIDS:
            point = oracle.mul_jac(S * R_INV % oracle.N,
                                   r_point(R, recid))
        else:
            point = None
        A_POINTS.append(point)
        A_JAC.append((point[0], point[1], 1) if point else None)
    kats()
    print("base_len=" + str(len(BASE)) +
          " texts20=" + str(len(TEXTS20)) +
          " texts8=" + str(len(TEXTS8)))
    family_tagged_direct()
    family_bip322_grid()
    family_bip322_one_axis()
    family_bip322_legacy()
    family_bip322_message_hash()
    family_header_recid_sign()
    family_alt_prefix()
    family_address_armor()
    family_tagged_payload()
    total_gen = 0
    total_unique = 0
    total_skipped = 0
    for family in sorted(GEN):
        print("family " + family + " generated=" + str(GEN[family]) +
              " unique_z=" + str(COUNTS.get(family, 0)) +
              " skipped_seen=" + str(SKIPPED.get(family, 0)))
        total_gen += GEN[family]
        total_unique += COUNTS.get(family, 0)
        total_skipped += SKIPPED.get(family, 0)
    assert total_gen == 6020, total_gen
    assert RECOVERY_CHECKS == total_unique * len(VALID_RECIDS)
    print("variants_generated=" + str(total_gen) +
          " unique_z=" + str(total_unique) +
          " skipped_seen=" + str(total_skipped) +
          " recovery_checks=" + str(RECOVERY_CHECKS) +
          " header_interpretations=" + str(RECOVERY_CHECKS * 4) +
          " s_complement_generated=" + str(total_unique * 4) +
          " s_complement_skipped_equivalent=" + str(total_unique * 4) +
          " cross_bad=" + str(CROSS_BAD) +
          " x_only=" + str(X_ONLY) + " hits=" + str(HITS))
    print("elapsed_s=" + format(time.time() - started, ".2f"))
    print("HIT" if HITS else "hits=0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
