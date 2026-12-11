#!/usr/bin/env python3
"""Seat 088 (Batch 09): wallet signing-format z census (non-BIP).

Hypothesis (seat 080 ranking #8): exact signed bytes are still
unrecovered after >73k dead variants (seats 006/011/012/025/041/
067/072), and every dead z seat modelled the classic digest, the
forum pipeline, raw captures, or BIP standards.  No seat censused
non-BIP wallet software formats.  This seat does two things.

(1) Equivalence census: the modelled canonical payload of each
named wallet (Bitcoin Core RPC, Electrum, Trezor/KeepKey, Ledger,
Coldcard, SeedSigner, Passport, Jade, BitBox, Sparrow, Specter,
BlueWallet, Coinomi, Mycelium, Trust WalletCore, Exodus, Keystone)
is byte-identical to the standard signed-message payload, hence
its z is the dead standard z of seat 072 family f.  Those cells
are generated, payload equality is asserted, and they are counted
skipped-equivalent, never recovery-tested again.  Header-base /
address-type / s-sign interpretations collapse the same way.
The census proves equivalence of the modelled payload; it does
not prove any vendor implementation, which is why deviations are
tested below rather than assumed away.

(2) Recovery-checked deviations a wallet could plausibly produce:
serialized sign-message requests hashed as bytes (Trezor/KeepKey
protobuf SignMessage grid, generic protobuf field forms, Ledger
APDU chunk serialization, Jade CBOR-RPC, Cardano COSE
Sig_structure), Electrum/Core JSON-RPC and CLI serializations,
message input encodings (hex/base64/base32/JSON literal signed as
literal text), multi-coin prefixes (generic alt-chain signed
message headers beyond seat 072, EIP-191 / TRON / Stellar /
Algorand / Polkadot / Cosmos ADR-36 / Tezos special forms),
length encodings seat 012 did not generate (protobuf LEB128,
ascii-with-separator, char-count, off-by-one, NUL-terminated),
wallet-name tagged hashes, hardware chunk-hash / merkle forms,
textbox truncation and first-part forms, GUI sign-dialog wraps,
SLIP-0019-style proof-of-ownership templates (reconstructed), and
multisig cosigner templates.

Text subset, justified: TEXTS8 (base, online-LF, prime
online-double-LF, each with/without trailing LF, curly prime,
segment-LF) for cheap families, TEXTS4 (base, prime, prime+LF,
segment-LF) for wide grids, PRIME only for serialization grids
(the evidenced blank line after "online").  Word-level text
difference under a wallet format is a named residual, not covered.

Recovery: Q = A_recid - (z*r^-1)*G, recids 0/1 only (r+N >= P,
proven seat 072, re-asserted), A precomputed, fixed-base 5-bit
window multiplier over G, target x compared in Jacobian form,
parity only on an x match, as in seats 012/041/067/072.  Dedup
by z, seeded with the 8 dead standard z of TEXTS8.  A HIT prints
HIT plus family/description/recid/count only; never any scalar,
never a WIF.  Deterministic, pure stdlib, no network, exit 0.
No local execution was performed while writing this seat
(CI-only law).
"""
import base64
import hashlib
import json
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "tools"))
import oracle  # noqa: E402

BASE = oracle.SIGNED_TEXT
HEADER, R, S = oracle.decode_signature()
R_INV = oracle.inv(R, oracle.N)
# r + N >= P for this signature, so recids 2/3 have no curve point
# (x = r + N is out of field); only recids 0/1 are recoverable.
VALID_RECIDS = [rc for rc in range(4)
                if R + (rc // 2) * oracle.N < oracle.P]
assert VALID_RECIDS == [0, 1], VALID_RECIDS
assert HEADER == 39
TARGET_X = int.from_bytes(oracle.TARGET_PUBKEY[1:], "big")
TARGET_PARITY = oracle.TARGET_PUBKEY[0] & 1
ADDRESS = oracle.TARGET_ADDRESS
HASH160 = bytes.fromhex(oracle.PUZZLE["hash160"])
SIG_B64 = oracle.PUZZLE["signature_b64_corrected"]
STD_PREFIX = b"\x18Bitcoin Signed Message:\n"
HARD = 0x80000000

# --- text forms ---
ONLINE_LF = BASE.replace("would allow online ", "would allow online\n", 1)
PRIME = BASE.replace("would allow online ", "would allow online\n\n", 1)
SEG_LF = "\n".join(oracle.SEGMENTS)
TEXTS8 = []
for _form in (BASE, ONLINE_LF, PRIME):
    for _trailing in ("", "\n"):
        TEXTS8.append(_form + _trailing)
TEXTS8.append(PRIME.replace("here's", "here’s"))
TEXTS8.append(SEG_LF)
TEXTS4 = [TEXTS8[0], TEXTS8[4], TEXTS8[5], TEXTS8[7]]
assert len(TEXTS8) == 8 and len(set(TEXTS8)) == 8
assert len(TEXTS4) == 4 and len(set(TEXTS4)) == 4
assert TEXTS4[1] == PRIME and len(HASH160) == 20

# --- hash / payload helpers ---
def sha256(data):
    return hashlib.sha256(data).digest()


def sha256d(data):
    return sha256(sha256(data))


def z_of(digest_bytes):
    return int.from_bytes(digest_bytes, "big")


def std_payload(msg):
    return STD_PREFIX + oracle._varint(len(msg)) + msg


def std_digest(msg):
    return sha256d(std_payload(msg))


def tagged_hash(tag, msg):
    tag_hash = sha256(tag)
    return sha256(tag_hash + tag_hash + msg)


def leb128(n):
    out = b""
    while True:
        byte = n & 0x7F
        n >>= 7
        if n:
            out += bytes([byte | 0x80])
        else:
            out += bytes([byte])
            return out


def leb128_signed(n):
    out = b""
    while True:
        byte = n & 0x7F
        n >>= 7
        if (n == 0 and not (byte & 0x40)) or \
                (n == -1 and (byte & 0x40)):
            out += bytes([byte])
            return out
        out += bytes([byte | 0x80])


def proto_varint_field(field, value):
    return leb128((field << 3) | 0) + leb128(value)


def proto_bytes_field(field, data):
    return leb128((field << 3) | 2) + leb128(len(data)) + data


def cbor_head(major, n):
    if n < 24:
        return bytes([(major << 5) | n])
    if n < 256:
        return bytes([(major << 5) | 24, n])
    if n < 65536:
        return bytes([(major << 5) | 25]) + n.to_bytes(2, "big")
    return bytes([(major << 5) | 26]) + n.to_bytes(4, "big")


def cbor_encode(value):
    if isinstance(value, bool):
        raise ValueError("bool not modelled")
    if isinstance(value, int):
        if value >= 0:
            return cbor_head(0, value)
        return cbor_head(1, -1 - value)
    if isinstance(value, bytes):
        return cbor_head(2, len(value)) + value
    if isinstance(value, str):
        raw = value.encode("utf-8")
        return cbor_head(3, len(raw)) + raw
    if isinstance(value, list):
        out = cbor_head(4, len(value))
        for item in value:
            out += cbor_encode(item)
        return out
    raise ValueError("unsupported cbor type")


def cbor_map(pairs):
    out = cbor_head(5, len(pairs))
    for key, value in pairs:
        out += cbor_encode(key)
        out += cbor_encode(value)
    return out


# --- recovery machinery (seats 012/041/067/072 pattern) ---
SEEN_Z = set()
for _text in TEXTS8:
    SEEN_Z.add(oracle.message_z(_text))
SEEDED_DEAD = len(SEEN_Z)
assert SEEDED_DEAD == 8
GEN = {}
COUNTS = {}
SKIPPED = {}
EQUIV = {}
HITS = 0
X_ONLY = 0
RECOVERY_CHECKS = 0
CROSS_DONE = 0
CROSS_BAD = 0
KAT_BAD = 0

WINDOW = 5
NWINDOWS = 52
TABLE = []
A_POINTS = []
A_JAC = []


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


def r_point(recid):
    x = R + (recid // 2) * oracle.N
    assert x < oracle.P
    y = pow((pow(x, 3, oracle.P) + 7) % oracle.P,
            (oracle.P + 1) // 4, oracle.P)
    if (y & 1) != (recid & 1):
        y = oracle.P - y
    return (x, y)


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
    """One generated z construction; recover at recids 0/1 only."""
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


def count_equiv(family, desc, payload, msg):
    """Generated cell proven equivalent to the dead standard z.

    Payload equality with the standard payload is asserted, and
    the resulting z must be one of the seeded dead standard z.
    Counted skipped-equivalent, never recovery-tested.
    """
    GEN[family] = GEN.get(family, 0) + 1
    assert payload == std_payload(msg), desc
    assert z_of(sha256d(payload)) in SEEN_Z, desc
    SKIPPED[family] = SKIPPED.get(family, 0) + 1
    EQUIV[family] = EQUIV.get(family, 0) + 1


# --- families ---
def family_equiv_census():
    wallets = ["bitcoin-core-signmessage",
               "bitcoin-core-signmessagewithprivkey",
               "electrum-signmessage",
               "electrum-hardware-signmessage",
               "trezor-signmessage-device",
               "keepkey-signmessage-device",
               "ledger-bitcoin-signmessage-device",
               "coldcard-sign-message-file",
               "seedsigner-sign-message",
               "passport-sign-message",
               "jade-sign-message-device",
               "bitbox-sign-message-device",
               "sparrow-legacy-sign-verify",
               "specter-sign-message",
               "bluewallet-bitcoinjs-message",
               "coinomi-sign-message",
               "mycelium-sign-message",
               "trust-walletcore-bitcoin",
               "exodus-sign-message",
               "keystone-sign-message"]
    assert len(wallets) == 20
    for name in wallets:
        for ti, text in enumerate(TEXTS8):
            msg = text.encode("utf-8")
            # Modelled canonical device/wallet digest payload.
            count_equiv("a_equiv_census",
                        name + " text=" + str(ti),
                        std_payload(msg), msg)
    # Header base / address type / s-sign collapse to recid 0/1.
    for base in (27, 31, 35, 39):
        for recid in VALID_RECIDS:
            for sign in (1, -1):
                canon = recid if sign > 0 else recid ^ 1
                assert canon in VALID_RECIDS
                assert 27 <= base + recid <= 40
                for ti, text in enumerate(TEXTS4):
                    msg = text.encode("utf-8")
                    count_equiv("a_header_equiv",
                                "base=" + str(base) +
                                " recid=" + str(recid) +
                                " sign=" + str(sign) +
                                " text=" + str(ti),
                                std_payload(msg), msg)


PATHS6 = [(44 | HARD, 0 | HARD, 0 | HARD, 0, 0),
          (49 | HARD, 0 | HARD, 0 | HARD, 0, 0),
          (84 | HARD, 0 | HARD, 0 | HARD, 0, 0),
          (86 | HARD, 0 | HARD, 0 | HARD, 0, 0),
          (84 | HARD, 0 | HARD, 0 | HARD, 1, 0),
          (0, 0)]


def trezor_signmessage(path, msg, coin, script_type, packed, order):
    fields = {}
    if packed:
        body = b""
        for elem in path:
            body += leb128(elem)
        fields[1] = proto_bytes_field(1, body)
    else:
        body = b""
        for elem in path:
            body += proto_varint_field(1, elem)
        fields[1] = body
    fields[2] = proto_bytes_field(2, msg)
    if coin is not None:
        fields[3] = proto_bytes_field(3, coin)
    if script_type is not None:
        fields[4] = proto_varint_field(4, script_type)
    orders = [[1, 2, 3, 4], [2, 1, 3, 4], [1, 3, 4, 2]]
    out = b""
    for field in orders[order]:
        if field in fields:
            out += fields[field]
    return out


DIGEST3 = ["sha256d", "sha256", "std"]


def digest_of(name, payload):
    if name == "sha256d":
        return sha256d(payload)
    if name == "sha256":
        return sha256(payload)
    return std_digest(payload)


def family_protobuf_trezor():
    coins = [None, b"Bitcoin", b"bitcoin"]
    scripts = [None, 3, 4, 0]
    assert len(PATHS6) == 6 and len(coins) == 3 and len(scripts) == 4
    msg = PRIME.encode("utf-8")
    for pi, path in enumerate(PATHS6):
        for ci, coin in enumerate(coins):
            for si, script_type in enumerate(scripts):
                for packed in (False, True):
                    for order in range(3):
                        payload = trezor_signmessage(
                            path, msg, coin, script_type, packed, order)
                        for dname in DIGEST3:
                            check_z("b_protobuf_trezor",
                                    "path=" + str(pi) +
                                    " coin=" + str(ci) +
                                    " script=" + str(si) +
                                    " packed=" + str(packed) +
                                    " order=" + str(order) +
                                    " digest=" + dname,
                                    z_of(digest_of(dname, payload)))
    # Canonical-ish cell over the wider text subset; the PRIME
    # cells dedup against the grid above and are counted skipped.
    for ti, text in enumerate(TEXTS8):
        payload = trezor_signmessage(PATHS6[2], text.encode("utf-8"),
                                     b"Bitcoin", 3, False, 0)
        for dname in DIGEST3:
            check_z("b_protobuf_texts8",
                    "text=" + str(ti) + " digest=" + dname,
                    z_of(digest_of(dname, payload)))


def family_protobuf_generic():
    msg = PRIME.encode("utf-8")
    path_str = b"m/84'/0'/0'/0/0"
    for msg_field in (1, 2, 3, 4):
        for coin_enum in (None, 0, 1):
            for with_path in (False, True):
                for msg_last in (False, True):
                    parts = []
                    if coin_enum is not None:
                        parts.append(proto_varint_field(5, coin_enum))
                    if with_path:
                        parts.append(proto_bytes_field(6, path_str))
                    msg_part = proto_bytes_field(msg_field, msg)
                    if msg_last:
                        payload = b"".join(parts) + msg_part
                    else:
                        payload = msg_part + b"".join(parts)
                    for dname in ("sha256d", "std"):
                        check_z("c_protobuf_generic",
                                "msg_field=" + str(msg_field) +
                                " coin=" + str(coin_enum) +
                                " path=" + str(with_path) +
                                " msg_last=" + str(msg_last) +
                                " digest=" + dname,
                                z_of(digest_of(dname, payload)))


def family_ledger_apdu():
    paths = [PATHS6[0], PATHS6[1], PATHS6[2]]
    msg = PRIME.encode("utf-8")
    for pi, path in enumerate(paths):
        path_bytes = bytes([len(path)])
        for elem in path:
            path_bytes += elem.to_bytes(4, "big")
        for chunk_size in (32, 64, 128):
            chunks = [msg[i:i + chunk_size]
                      for i in range(0, len(msg), chunk_size)]
            len_encs = [oracle._varint(len(msg)), leb128(len(msg)),
                        len(msg).to_bytes(2, "little"),
                        len(msg).to_bytes(2, "big")]
            assert len(len_encs) == 4
            for li, len_enc in enumerate(len_encs):
                for scheme in (0, 1):
                    for with_headers in (True, False):
                        serialized = b""
                        for idx, chunk in enumerate(chunks):
                            if idx == 0:
                                data = path_bytes + len_enc + chunk
                            else:
                                data = chunk
                            assert len(data) < 256
                            if scheme == 0:
                                p1 = 0 if idx == 0 else 1
                            else:
                                p1 = 1 if idx == 0 else 0
                            if with_headers:
                                serialized += bytes(
                                    [0xE0, 0x4E, p1, 0x00, len(data)])
                            serialized += data
                        for dname in ("sha256d", "sha256"):
                            check_z("d_ledger_apdu",
                                    "path=" + str(pi) +
                                    " chunk=" + str(chunk_size) +
                                    " len_enc=" + str(li) +
                                    " scheme=" + str(scheme) +
                                    " headers=" + str(with_headers) +
                                    " digest=" + dname,
                                    z_of(digest_of(dname, serialized)))


def family_jade_cbor():
    for ti, text in enumerate(TEXTS4):
        for path_form in range(2):
            if path_form == 0:
                path_value = [84 | HARD, 0 | HARD, 0 | HARD, 0, 0]
            else:
                path_value = "m/84'/0'/0'/0/0"
            for msg_as_bytes in (False, True):
                msg_value = text.encode("utf-8") if msg_as_bytes else text
                params = cbor_map([("path", path_value),
                                   ("message", msg_value)])
                # params is pre-encoded; embed via raw pair below.
                for id_value in (None, 1, "1"):
                    for method in ("sign_message", "signMessage"):
                        pairs = [("method", method)]
                        out = cbor_head(5, len(pairs) + 1 +
                                        (0 if id_value is None else 1))
                        out += cbor_encode("method")
                        out += cbor_encode(method)
                        out += cbor_encode("params")
                        out += params
                        if id_value is not None:
                            out += cbor_encode("id")
                            out += cbor_encode(id_value)
                        for dname in ("sha256", "sha256d"):
                            check_z("e_jade_cbor",
                                    "text=" + str(ti) +
                                    " path_form=" + str(path_form) +
                                    " msg_bytes=" + str(msg_as_bytes) +
                                    " id=" + str(id_value) +
                                    " method=" + method +
                                    " digest=" + dname,
                                    z_of(digest_of(dname, out)))


def family_cose():
    protected_forms = [b"", cbor_map([(1, -8)]), cbor_map([(1, -7)])]
    aad_forms = [b"", ADDRESS.encode("utf-8")]
    assert len(protected_forms) == 3 and len(aad_forms) == 2
    for ti, text in enumerate(TEXTS4):
        msg = text.encode("utf-8")
        for pi, protected in enumerate(protected_forms):
            for ai, aad in enumerate(aad_forms):
                for payload_form in range(2):
                    payload = msg if payload_form == 0 else \
                        msg.hex().encode("ascii")
                    structure = cbor_encode(
                        ["Signature1", protected, aad, payload])
                    digests = [sha256(structure),
                               hashlib.blake2b(structure,
                                               digest_size=32).digest()]
                    for di, digest in enumerate(digests):
                        check_z("f_cose_sig_structure",
                                "text=" + str(ti) +
                                " protected=" + str(pi) +
                                " aad=" + str(ai) +
                                " payload_form=" + str(payload_form) +
                                " hash=" + str(di),
                                z_of(digest))


def family_rpc_cli():
    for ti, text in enumerate(TEXTS4):
        rpc_forms = [
            json.dumps({"id": 0, "method": "signmessage",
                        "params": [ADDRESS, text]},
                       separators=(",", ":")),
            json.dumps({"id": 0, "method": "signmessage",
                        "params": [ADDRESS, text]}),
            json.dumps({"method": "signmessage",
                        "params": [ADDRESS, text]},
                       separators=(",", ":")),
            json.dumps({"id": 1, "method": "signmessage",
                        "params": {"address": ADDRESS,
                                   "message": text}},
                       separators=(",", ":")),
            json.dumps({"id": 0, "method": "signmessagewithprivkey",
                        "params": [ADDRESS, text]},
                       separators=(",", ":")),
            json.dumps({"id": 0, "method": "signmessage",
                        "params": {"message": text,
                                   "address": ADDRESS}},
                       separators=(",", ":")),
        ]
        assert len(rpc_forms) == 6
        for fi, form in enumerate(rpc_forms):
            payload = form.encode("utf-8")
            for dname in ("std", "sha256d"):
                check_z("g_rpc_json",
                        "text=" + str(ti) + " form=" + str(fi) +
                        " digest=" + dname,
                        z_of(digest_of(dname, payload)))
        dq = json.dumps(text)
        sq = "'" + text.replace("'", "'\\''") + "'"
        cli_forms = [
            "electrum signmessage " + ADDRESS + " " + dq,
            "electrum signmessage " + ADDRESS + " " + sq,
            "electrum signmessage " + ADDRESS + " " + text,
            "bitcoin-cli signmessage " + ADDRESS + " " + dq,
            "bitcoin-cli -named signmessage address=" + ADDRESS +
            " message=" + dq,
            "bitcoin-cli signmessagewithprivkey <private-key> " + dq,
            "sparrow signmessage " + ADDRESS + " " + dq,
            "bluewallet signmessage " + ADDRESS + " " + dq,
        ]
        assert len(cli_forms) == 8
        for fi, form in enumerate(cli_forms):
            payload = form.encode("utf-8")
            for dname in ("std", "sha256d"):
                check_z("g_cli",
                        "text=" + str(ti) + " form=" + str(fi) +
                        " digest=" + dname,
                        z_of(digest_of(dname, payload)))


def wrap_lines(raw, width):
    parts = [raw[i:i + width] for i in range(0, len(raw), width)]
    return "\n".join(parts)


def family_input_encoding():
    for ti, text in enumerate(TEXTS8):
        msg = text.encode("utf-8")
        b64 = base64.b64encode(msg).decode("ascii")
        forms = [msg.hex(),
                 msg.hex().upper(),
                 b64,
                 wrap_lines(b64, 64),
                 wrap_lines(b64, 76),
                 base64.b32encode(msg).decode("ascii"),
                 base64.urlsafe_b64encode(msg).decode("ascii"),
                 json.dumps(text)]
        assert len(forms) == 8
        for fi, form in enumerate(forms):
            check_z("h_input_encoding",
                    "text=" + str(ti) + " form=" + str(fi),
                    z_of(std_digest(form.encode("utf-8"))))


def family_altchain():
    chains = ["Decred", "Namecoin", "Peercoin", "Feathercoin",
              "Viacoin", "Groestlcoin", "Qtum", "Ravencoin",
              "Komodo", "Horizen", "Blackcoin", "Bitcoin SV",
              "eCash", "PIVX", "Syscoin", "Stratis", "Neblio",
              "Blocknet", "Energi", "Firo"]
    assert len(chains) == 20
    for chain in chains:
        prefix = (chain + " Signed Message:\n").encode("utf-8")
        assert len(prefix) < 253
        for use_varint in (True, False):
            for double in (True, False):
                for ti, text in enumerate(TEXTS4):
                    msg = text.encode("utf-8")
                    payload = bytes([len(prefix)]) + prefix
                    if use_varint:
                        payload += oracle._varint(len(msg))
                    payload += msg
                    digest = sha256d(payload) if double else \
                        sha256(payload)
                    check_z("i_altchain_prefix",
                            "chain=" + chain +
                            " varint=" + str(use_varint) +
                            " double=" + str(double) +
                            " text=" + str(ti),
                            z_of(digest))
    for ti, text in enumerate(TEXTS8):
        msg = text.encode("utf-8")
        dec = str(len(msg)).encode("ascii")
        adr36 = json.dumps(
            {"chain_id": "", "account_number": "0", "sequence": "0",
             "fee": {"amount": [], "gas": "0"},
             "msgs": [{"type": "sign/MsgSignData",
                       "value": {"signer": ADDRESS,
                                 "data": base64.b64encode(
                                     msg).decode("ascii")}}],
             "memo": ""}, separators=(",", ":")).encode("utf-8")
        forms = [
            sha256(b"\x19Ethereum Signed Message:\n" + dec + msg),
            sha256d(b"\x19Ethereum Signed Message:\n" + dec + msg),
            sha256(b"\x19\x45Ethereum Signed Message:\n" + dec + msg),
            sha256(b"\x19\x00" + HASH160 + msg),
            sha256(b"\x19TRON Signed Message:\n" + dec + msg),
            sha256d(b"\x19TRON Signed Message:\n" + dec + msg),
            sha256(b"Stellar Signed Message:\n" + msg),
            sha256(b"Stellar Signed Message:\n" +
                   oracle._varint(len(msg)) + msg),
            hashlib.sha512(b"MX" + msg).digest()[:32],
            sha256(b"<Bytes>" + msg + b"</Bytes>"),
            hashlib.sha512(msg).digest()[:32],
            sha256(b"\x01\x00\x00\x00" + msg),
            sha256(adr36),
            hashlib.blake2b(b"\x05\x01" +
                            len(msg).to_bytes(4, "big") + msg,
                            digest_size=32).digest(),
        ]
        assert len(forms) == 14
        for fi, digest in enumerate(forms):
            check_z("i_special_multicoin",
                    "text=" + str(ti) + " form=" + str(fi),
                    z_of(digest))


def family_length_encodings():
    for ti, text in enumerate(TEXTS4):
        msg = text.encode("utf-8")
        n = len(msg)
        dec = str(n).encode("ascii")
        len_forms = [leb128(n),
                     leb128_signed(n),
                     dec + b":",
                     dec + b" ",
                     dec + b"\n",
                     b"(" + dec + b")",
                     b"[" + dec + b"]",
                     n.to_bytes(8, "little"),
                     n.to_bytes(8, "big"),
                     leb128(n + len(STD_PREFIX)),
                     leb128(n + 1),
                     leb128(n - 1),
                     str(len(text)).encode("ascii"),
                     oracle._varint(n),
                     leb128(n),
                     str(float(n)).encode("ascii")]
        assert len(len_forms) == 16
        for li, len_enc in enumerate(len_forms):
            body = msg + b"\x00" if li in (13, 14) else msg
            for prefix in (STD_PREFIX, STD_PREFIX[1:]):
                payload = prefix + len_enc + body
                for double in (True, False):
                    digest = sha256d(payload) if double else \
                        sha256(payload)
                    check_z("j_length_encodings",
                            "text=" + str(ti) +
                            " len_form=" + str(li) +
                            " prefix_len_byte=" +
                            str(len(prefix) == len(STD_PREFIX)) +
                            " double=" + str(double),
                            z_of(digest))


def family_tagged_wallet():
    tags = [b"Trezor", b"Ledger", b"Electrum", b"Sparrow",
            b"BlueWallet", b"Coinomi", b"Mycelium", b"Trust Wallet",
            b"Exodus", b"Coldcard", b"Jade", b"BitBox"]
    assert len(tags) == 12
    for tag in tags:
        for ti, text in enumerate(TEXTS4):
            msg = text.encode("utf-8")
            digests = [tagged_hash(tag, msg),
                       sha256d(tag + msg),
                       sha256(tag + b":" + msg)]
            assert len(digests) == 3
            for fi, digest in enumerate(digests):
                check_z("k_tagged_wallet",
                        "tag=" + tag.decode("utf-8") +
                        " text=" + str(ti) + " form=" + str(fi),
                        z_of(digest))


def family_chunk_merkle():
    for ti, text in enumerate(TEXTS4):
        msg = text.encode("utf-8")
        for chunk_size in (32, 64, 128, 255, 512):
            chunks = [msg[i:i + chunk_size]
                      for i in range(0, len(msg), chunk_size)]
            leaves = [sha256(chunk) for chunk in chunks]
            level = list(leaves)
            while len(level) > 1:
                nxt = []
                for i in range(0, len(level), 2):
                    left = level[i]
                    right = level[i + 1] if i + 1 < len(level) else left
                    nxt.append(sha256d(left + right))
                level = nxt
            digests = [
                sha256d(b"".join(leaves)),
                level[0],
                sha256(b"".join(
                    sha256(bytes([idx % 256]) + chunk)
                    for idx, chunk in enumerate(chunks))),
                sha256d(b"".join(std_digest(chunk)
                                 for chunk in chunks)),
            ]
            assert len(digests) == 4
            for fi, digest in enumerate(digests):
                check_z("l_chunk_merkle",
                        "text=" + str(ti) +
                        " chunk=" + str(chunk_size) +
                        " form=" + str(fi),
                        z_of(digest))


def family_truncation():
    trunc_lens = [16, 32, 64, 100, 128, 200, 255, 256, 512, 768, 1024]
    assert len(trunc_lens) == 11
    for ti, text in enumerate(TEXTS4):
        for limit in trunc_lens:
            check_z("m_truncation",
                    "text=" + str(ti) + " limit=" + str(limit),
                    z_of(std_digest(text[:limit].encode("utf-8"))))
        parts = [text.split("\n")[0],
                 oracle.SEGMENTS[0],
                 oracle.SEGMENTS[-1]]
        assert len(parts) == 3
        for fi, part in enumerate(parts):
            check_z("m_first_part",
                    "text=" + str(ti) + " form=" + str(fi),
                    z_of(std_digest(part.encode("utf-8"))))


def fill_template(template, text):
    out = template.replace("@@ADDR@@", ADDRESS)
    out = out.replace("@@SIG@@", SIG_B64)
    out = out.replace("@@TEXT@@", text)
    return out


def family_gui_wrap():
    templates = [
        "Address: @@ADDR@@\nMessage: @@TEXT@@\nSignature: @@SIG@@",
        "Message: @@TEXT@@\nSignature: @@SIG@@\nAddress: @@ADDR@@",
        '{"address": "@@ADDR@@", "message": "@@TEXT@@", '
        '"signature": "@@SIG@@"}',
        "Signed by @@ADDR@@: @@TEXT@@",
        "@@TEXT@@\n\nSigned by: @@ADDR@@",
        "Bitcoin message signed by @@ADDR@@\n@@TEXT@@",
        "Verify message\nAddress: @@ADDR@@\nMessage: @@TEXT@@",
        "@@ADDR@@ signed:\n@@TEXT@@",
        "Message signed with @@ADDR@@\n\n@@TEXT@@\n\n@@SIG@@",
        "-----BEGIN MESSAGE-----\n@@TEXT@@\n"
        "-----BEGIN ADDRESS-----\n@@ADDR@@\n-----END MESSAGE-----",
        "signmessage\n@@ADDR@@\n@@TEXT@@",
        "Wallet: Sparrow\nAddress: @@ADDR@@\nMessage: @@TEXT@@",
    ]
    assert len(templates) == 12
    for wi, template in enumerate(templates):
        for ti, text in enumerate(TEXTS4):
            cand = fill_template(template, text)
            check_z("n_gui_wrap",
                    "wrap=" + str(wi) + " text=" + str(ti),
                    z_of(std_digest(cand.encode("utf-8"))))


def family_proof_multisig():
    proof_templates = [
        "Proof of ownership\nAddress: @@ADDR@@\nMessage: @@TEXT@@",
        "Proof of Ownership: @@ADDR@@\n@@TEXT@@",
        "@@ADDR@@ proves ownership: @@TEXT@@",
        "SLIP-0019 proof\n@@ADDR@@\n@@TEXT@@",
        "Ownership proof for @@ADDR@@\n\n@@TEXT@@",
        "I own @@ADDR@@\n@@TEXT@@",
        "proof-of-ownership @@ADDR@@ @@TEXT@@",
        "@@TEXT@@\nProof of ownership: @@ADDR@@",
    ]
    assert len(proof_templates) == 8
    for wi, template in enumerate(proof_templates):
        for ti, text in enumerate(TEXTS4):
            payload = fill_template(template, text).encode("utf-8")
            for dname in ("std", "sha256d"):
                check_z("o_slip19_proof_recon",
                        "wrap=" + str(wi) + " text=" + str(ti) +
                        " digest=" + dname,
                        z_of(digest_of(dname, payload)))
    multisig_templates = [
        "2-of-3 multisig\nAddress: @@ADDR@@\nMessage: @@TEXT@@",
        "Cosigner 1 of 3\n@@ADDR@@\n@@TEXT@@",
        "Multisig signmessage @@ADDR@@ @@TEXT@@",
        "Electrum multisig\n@@ADDR@@\n@@TEXT@@",
        "Sparrow multisig\nAddress: @@ADDR@@\nMessage: @@TEXT@@",
        "@@TEXT@@\nMultisig address: @@ADDR@@",
    ]
    assert len(multisig_templates) == 6
    for wi, template in enumerate(multisig_templates):
        for ti, text in enumerate(TEXTS4):
            cand = fill_template(template, text)
            check_z("p_multisig_cosigner",
                    "wrap=" + str(wi) + " text=" + str(ti),
                    z_of(std_digest(cand.encode("utf-8"))))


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
    expect(z_of(std_digest(BASE.encode("utf-8"))) ==
           oracle.message_z(BASE), "standard payload equivalence")
    expect(leb128(300) == bytes([0xAC, 0x02]), "leb128 300")
    expect(leb128_signed(63) == bytes([63]), "leb128 signed 63")
    expect(leb128_signed(64) == bytes([0xC0, 0x00]),
           "leb128 signed 64")
    expect(proto_bytes_field(2, b"abc") ==
           bytes([0x12, 0x03]) + b"abc", "protobuf message field")
    expect(proto_varint_field(4, 3) == bytes([0x20, 0x03]),
           "protobuf varint field")
    expect(cbor_map([("a", 1)]) == bytes.fromhex("a1616101"),
           "cbor map")
    expect(cbor_encode([1, 2]) == bytes.fromhex("820102"),
           "cbor list")
    expect(cbor_encode("abc") == bytes.fromhex("63616263"),
           "cbor text")
    expect(cbor_encode(300) == bytes.fromhex("19012c"), "cbor uint")
    expect(cbor_encode(-8) == bytes.fromhex("27"), "cbor negint")
    # s-complement at recid r is +s at recid r^1 (recids 0/1 only).
    for recid in VALID_RECIDS:
        neg_a = oracle.mul_jac((oracle.N - S) * R_INV % oracle.N,
                               r_point(recid))
        expect(neg_a == A_POINTS[recid ^ 1],
               "s-complement equivalence recid=" + str(recid))
    # Synthetic recovery roundtrip under a wallet-format z
    # (protobuf SignMessage payload, double SHA256).  Synthetic
    # scalars are test constants, never printed.
    d_syn = 123456789
    k_syn = 987654321
    r_syn_point = oracle.mul_jac(k_syn)
    r_syn = r_syn_point[0] % oracle.N
    recid_syn = (r_syn_point[1] & 1) + \
        (2 if r_syn_point[0] >= oracle.N else 0)
    payload_syn = trezor_signmessage(PATHS6[2], PRIME.encode("utf-8"),
                                     b"Bitcoin", 3, False, 0)
    z_syn = z_of(sha256d(payload_syn))
    s_syn = oracle.inv(k_syn, oracle.N) * \
        (z_syn + r_syn * d_syn) % oracle.N
    inner = oracle.add(
        oracle.mul_jac(s_syn, r_point_syn(r_syn, recid_syn)),
        oracle.mul_jac((-z_syn) % oracle.N))
    recovered = oracle.mul_jac(oracle.inv(r_syn, oracle.N), inner)
    expect(oracle.compress(recovered) ==
           oracle.compress(oracle.mul_jac(d_syn)),
           "synthetic wallet-z recovery roundtrip")
    inner_bad = oracle.add(
        oracle.mul_jac(s_syn, r_point_syn(r_syn, recid_syn)),
        oracle.mul_jac((-(z_syn + 1)) % oracle.N))
    recovered_bad = oracle.mul_jac(oracle.inv(r_syn, oracle.N),
                                   inner_bad)
    expect(oracle.compress(recovered_bad) !=
           oracle.compress(oracle.mul_jac(d_syn)),
           "synthetic wrong-z rejection")
    print("kat_bad=" + str(KAT_BAD))


def r_point_syn(r_value, recid):
    x = r_value + (recid // 2) * oracle.N
    y = pow((pow(x, 3, oracle.P) + 7) % oracle.P,
            (oracle.P + 1) // 4, oracle.P)
    if (y & 1) != (recid & 1):
        y = oracle.P - y
    return (x, y)


def main():
    started = time.time()
    build_table()
    for recid in VALID_RECIDS:
        point = oracle.mul_jac(S * R_INV % oracle.N, r_point(recid))
        A_POINTS.append(point)
        A_JAC.append((point[0], point[1], 1))
    kats()
    print("base_len=" + str(len(BASE)) +
          " texts8=" + str(len(TEXTS8)) +
          " texts4=" + str(len(TEXTS4)) +
          " seeded_dead_z=" + str(SEEDED_DEAD) +
          " valid_recids=0,1")
    family_equiv_census()
    family_protobuf_trezor()
    family_protobuf_generic()
    family_ledger_apdu()
    family_jade_cbor()
    family_cose()
    family_rpc_cli()
    family_input_encoding()
    family_altchain()
    family_length_encodings()
    family_tagged_wallet()
    family_chunk_merkle()
    family_truncation()
    family_gui_wrap()
    family_proof_multisig()
    total_gen = 0
    total_unique = 0
    total_skipped = 0
    total_equiv = 0
    for family in sorted(GEN):
        print("family " + family + " generated=" + str(GEN[family]) +
              " unique_z=" + str(COUNTS.get(family, 0)) +
              " skipped_seen=" + str(SKIPPED.get(family, 0)) +
              " equiv_skipped=" + str(EQUIV.get(family, 0)))
        total_gen += GEN[family]
        total_unique += COUNTS.get(family, 0)
        total_skipped += SKIPPED.get(family, 0)
        total_equiv += EQUIV.get(family, 0)
    assert total_gen == 3496, total_gen
    assert total_equiv == 224, total_equiv
    assert RECOVERY_CHECKS == total_unique * len(VALID_RECIDS)
    assert RECOVERY_CHECKS <= 8000, RECOVERY_CHECKS
    print("equivalence_census equiv_skipped=" + str(total_equiv) +
          " seeded_dead_z=" + str(SEEDED_DEAD))
    print("variants_generated=" + str(total_gen) +
          " unique_z=" + str(total_unique) +
          " skipped_seen=" + str(total_skipped) +
          " recovery_checks=" + str(RECOVERY_CHECKS) +
          " cross_bad=" + str(CROSS_BAD) +
          " x_only=" + str(X_ONLY) + " hits=" + str(HITS))
    print("elapsed_s=" + format(time.time() - started, ".2f"))
    print("HIT" if HITS else "hits=0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
