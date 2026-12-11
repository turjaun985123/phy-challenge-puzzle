#!/usr/bin/env python3
"""Seat 007: PGP hint decryption, pure stdlib.

Implements OpenPGP armor decode (base64 + CRC24), packet parsing
(SKESK tag 3, SEIPD tag 18 / SED tag 9), S2K (simple / salted /
iterated+salted), AES-128/192/256 encrypt+decrypt in pure Python
(S-box generated from GF(2^8) arithmetic, no transcribed tables),
OpenPGP CFB with prefix check bytes (plain CFB for SEIPD tag 18,
resync variant for SED tag 9), and MDC (SHA1) verification. Tries a
bounded, prioritised list of candidate passphrases drawn from
phrases already mentioned in the first post and the author hints.

Cost note: the packet (hand-decoded, confirmed by the printout below)
uses iterated+salted S2K with a large octet count, so every candidate
costs tens of MB of hashing. The candidate list is therefore capped
at 224 and fanned out over up to 4 worker processes; hashlib does the
hashing at C speed and the AES work per candidate is a few blocks.

A found passphrase is a puzzle-public phrase, so it may be printed.
No key material is ever printed. Exit status is always 0; a failed
known-answer self-test prints a loud FAIL line and invalidates the
verdict (see FINDINGS.md).
"""
import base64
import hashlib
import json
import os
import time

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "..", "..", "data", "puzzle.json"),
          encoding="utf-8") as fh:
    PUZZLE = json.load(fh)

MAX_CANDIDATES = 224

# ---------------------------------------------------------------- CRC24

def crc24(data):
    crc = 0xB704CE
    for byte in data:
        crc ^= byte << 16
        for _ in range(8):
            crc <<= 1
            if crc & 0x1000000:
                crc ^= 0x1864CFB
    return crc & 0xFFFFFF


def armor_decode(text):
    lines = [ln.strip() for ln in text.strip().splitlines()]
    body_lines = []
    checksum = None
    in_body = False
    for ln in lines:
        if ln.startswith("-----BEGIN"):
            continue
        if ln.startswith("-----END"):
            break
        if not in_body:
            if ln == "":
                in_body = True
            continue  # armor headers
        if ln.startswith("="):
            checksum = base64.b64decode(ln[1:])
        elif ln:
            body_lines.append(ln)
    raw = base64.b64decode("".join(body_lines))
    crc_ok = None
    if checksum is not None and len(checksum) == 3:
        crc_ok = crc24(raw) == int.from_bytes(checksum, "big")
    return raw, crc_ok, checksum

# ---------------------------------------------------------------- AES
# S-box is generated, not transcribed: multiplicative inverse in
# GF(2^8) mod x^8+x^4+x^3+x+1, then the AES affine transform.

def _gf_mul(a, b):
    result = 0
    while b:
        if b & 1:
            result ^= a
        a = ((a << 1) ^ 0x11B) & 0xFF if a & 0x80 else a << 1
        b >>= 1
    return result


def _gf_inv(a):
    if a == 0:
        return 0
    result = 1
    base = a
    exp = 254
    while exp:
        if exp & 1:
            result = _gf_mul(result, base)
        base = _gf_mul(base, base)
        exp >>= 1
    return result


def _rotl8(x, n):
    return ((x << n) | (x >> (8 - n))) & 0xFF


SBOX = []
for _v in range(256):
    _inv = _gf_inv(_v)
    SBOX.append(_inv ^ _rotl8(_inv, 1) ^ _rotl8(_inv, 2)
                ^ _rotl8(_inv, 3) ^ _rotl8(_inv, 4) ^ 0x63)
INV_SBOX = [0] * 256
for _i, _v in enumerate(SBOX):
    INV_SBOX[_v] = _i


def _xtime(a):
    return ((a << 1) ^ 0x11B) & 0xFF if a & 0x80 else a << 1


class AES:
    """AES block cipher; state index is col*4+row (FIPS-197 layout)."""

    def __init__(self, key):
        if len(key) not in (16, 24, 32):
            raise ValueError("bad AES key length")
        nk = len(key) // 4
        self.nr = nk + 6
        words = [list(key[4 * i:4 * i + 4]) for i in range(nk)]
        rcon = 1
        for i in range(nk, 4 * (self.nr + 1)):
            temp = list(words[i - 1])
            if i % nk == 0:
                temp = [SBOX[temp[1]] ^ rcon, SBOX[temp[2]],
                        SBOX[temp[3]], SBOX[temp[0]]]
                rcon = _xtime(rcon)
            elif nk > 6 and i % nk == 4:
                temp = [SBOX[b] for b in temp]
            words.append([words[i - nk][j] ^ temp[j] for j in range(4)])
        self.round_keys = []
        for rnd in range(self.nr + 1):
            rk = []
            for col in range(4):
                rk.extend(words[4 * rnd + col])
            self.round_keys.append(rk)

    def _add_rk(self, state, rnd):
        rk = self.round_keys[rnd]
        return [state[i] ^ rk[i] for i in range(16)]

    @staticmethod
    def _shift_rows(state):
        out = [0] * 16
        for row in range(4):
            for col in range(4):
                out[col * 4 + row] = state[((col + row) % 4) * 4 + row]
        return out

    @staticmethod
    def _inv_shift_rows(state):
        out = [0] * 16
        for row in range(4):
            for col in range(4):
                out[col * 4 + row] = state[((col - row) % 4) * 4 + row]
        return out

    @staticmethod
    def _mix_columns(state):
        out = [0] * 16
        for col in range(4):
            a = state[col * 4:col * 4 + 4]
            out[col * 4 + 0] = _xtime(a[0]) ^ (_xtime(a[1]) ^ a[1]) ^ a[2] ^ a[3]
            out[col * 4 + 1] = a[0] ^ _xtime(a[1]) ^ (_xtime(a[2]) ^ a[2]) ^ a[3]
            out[col * 4 + 2] = a[0] ^ a[1] ^ _xtime(a[2]) ^ (_xtime(a[3]) ^ a[3])
            out[col * 4 + 3] = (_xtime(a[0]) ^ a[0]) ^ a[1] ^ a[2] ^ _xtime(a[3])
        return out

    @staticmethod
    def _inv_mix_columns(state):
        out = [0] * 16
        for col in range(4):
            a = state[col * 4:col * 4 + 4]
            out[col * 4 + 0] = (_gf_mul(a[0], 14) ^ _gf_mul(a[1], 11)
                                ^ _gf_mul(a[2], 13) ^ _gf_mul(a[3], 9))
            out[col * 4 + 1] = (_gf_mul(a[0], 9) ^ _gf_mul(a[1], 14)
                                ^ _gf_mul(a[2], 11) ^ _gf_mul(a[3], 13))
            out[col * 4 + 2] = (_gf_mul(a[0], 13) ^ _gf_mul(a[1], 9)
                                ^ _gf_mul(a[2], 14) ^ _gf_mul(a[3], 11))
            out[col * 4 + 3] = (_gf_mul(a[0], 11) ^ _gf_mul(a[1], 13)
                                ^ _gf_mul(a[2], 9) ^ _gf_mul(a[3], 14))
        return out

    def encrypt_block(self, block):
        state = self._add_rk(list(block), 0)
        for rnd in range(1, self.nr):
            state = [SBOX[b] for b in state]
            state = self._shift_rows(state)
            state = self._mix_columns(state)
            state = self._add_rk(state, rnd)
        state = [SBOX[b] for b in state]
        state = self._shift_rows(state)
        state = self._add_rk(state, self.nr)
        return bytes(state)

    def decrypt_block(self, block):
        state = self._add_rk(list(block), self.nr)
        for rnd in range(self.nr - 1, 0, -1):
            state = self._inv_shift_rows(state)
            state = [INV_SBOX[b] for b in state]
            state = self._add_rk(state, rnd)
            state = self._inv_mix_columns(state)
        state = self._inv_shift_rows(state)
        state = [INV_SBOX[b] for b in state]
        state = self._add_rk(state, 0)
        return bytes(state)

# ---------------------------------------------------------------- packets

CIPHER_INFO = {7: ("AES-128", 16, 16), 8: ("AES-192", 24, 16),
               9: ("AES-256", 32, 16)}
HASH_NAMES = {1: "md5", 2: "sha1", 3: "ripemd160", 8: "sha256",
              9: "sha384", 10: "sha512", 11: "sha224"}


def parse_packets(raw):
    """Return list of (tag, body). Handles old/new format headers,
    definite and partial body lengths."""
    packets = []
    pos = 0
    while pos < len(raw):
        first = raw[pos]
        pos += 1
        if not first & 0x80:
            raise ValueError("packet header bit 7 clear at %d" % (pos - 1))
        if first & 0x40:  # new format
            tag = first & 0x3F
            body = b""
            while True:
                length_octet = raw[pos]
                pos += 1
                if length_octet < 192:
                    length = length_octet
                    partial = False
                elif length_octet < 224:
                    length = ((length_octet - 192) << 8) + raw[pos] + 192
                    pos += 1
                    partial = False
                elif length_octet == 255:
                    length = int.from_bytes(raw[pos:pos + 4], "big")
                    pos += 4
                    partial = False
                else:
                    length = 1 << (length_octet & 0x1F)
                    partial = True
                body += raw[pos:pos + length]
                pos += length
                if not partial:
                    break
        else:  # old format
            tag = (first >> 2) & 0x0F
            length_type = first & 0x03
            if length_type == 0:
                length = raw[pos]
                pos += 1
            elif length_type == 1:
                length = int.from_bytes(raw[pos:pos + 2], "big")
                pos += 2
            elif length_type == 2:
                length = int.from_bytes(raw[pos:pos + 4], "big")
                pos += 4
            else:
                length = len(raw) - pos
            body = raw[pos:pos + length]
            pos += length
        packets.append((tag, body))
    return packets


def parse_skesk(body):
    """SKESK (tag 3): version, cipher algo, S2K specifier, optional
    encrypted session key."""
    version = body[0]
    cipher_algo = body[1]
    s2k_type = body[2]
    hash_algo = body[3]
    pos = 4
    salt = b""
    count = None
    if s2k_type in (1, 3):
        salt = body[pos:pos + 8]
        pos += 8
    if s2k_type == 3:
        coded = body[pos]
        pos += 1
        count = (16 + (coded & 15)) << ((coded >> 4) + 6)
    encrypted_session_key = body[pos:]
    return {
        "version": version, "cipher_algo": cipher_algo,
        "s2k_type": s2k_type, "hash_algo": hash_algo,
        "salt": salt, "count": count,
        "encrypted_session_key": encrypted_session_key,
    }

# ---------------------------------------------------------------- S2K

def s2k_derive(pw_bytes, s2k_type, hash_name, salt, count, key_len):
    """OpenPGP S2K key derivation (RFC 4880 section 3.7.1).

    Iterated+salted hashes salt+pw repeated to `count` octets total
    (at least one full copy). Later hash contexts are preloaded with
    1, 2, ... zero octets. The repeated material is fed to hashlib in
    ~1 MiB blocks whose length is a multiple of the pattern length, so
    repetition alignment is preserved across block boundaries.
    """
    out = b""
    context = 0
    while len(out) < key_len:
        digest = hashlib.new(hash_name)
        if context:
            digest.update(b"\x00" * context)
        if s2k_type == 0:
            digest.update(pw_bytes)
        elif s2k_type == 1:
            digest.update(salt + pw_bytes)
        elif s2k_type == 3:
            pattern = salt + pw_bytes
            total = max(count, len(pattern))
            reps = max(1, (1 << 20) // len(pattern))
            block = pattern * reps
            remaining = total
            while remaining >= len(block):
                digest.update(block)
                remaining -= len(block)
            if remaining:
                digest.update(block[:remaining])
        else:
            raise ValueError("unsupported S2K type %d" % s2k_type)
        out += digest.digest()
        context += 1
    return out[:key_len]

# ---------------------------------------------------------------- CFB

def cfb_decrypt_openpgp(cipher, ciphertext, block_size, resync):
    """OpenPGP CFB decryption (RFC 4880 sections 5.13 and 13.9).

    Returns (check_ok, prefix_plaintext, rest_plaintext). The first
    block_size+2 plaintext octets are a random prefix whose last two
    octets repeat as check bytes. The two data packet types differ:
    SEIPD (tag 18) does NO resynchronization -- the whole stream is
    plain CFB with a zero IV. SED (tag 9) resynchronizes after the
    prefix: the check bytes use keystream from encrypting the first
    ciphertext block, then the feedback register for the data is
    ciphertext[2:2+block_size] and the block boundary resets.
    """
    if len(ciphertext) < block_size + 2:
        return False, b"", b""
    if not resync:
        plain = cfb_decrypt_plain(cipher, ciphertext, block_size)
        prefix = plain[:block_size + 2]
        check_ok = prefix[block_size:] == \
            prefix[block_size - 2:block_size]
        if not check_ok:
            return False, prefix, b""
        return True, prefix, plain[block_size + 2:]
    keystream = cipher.encrypt_block(bytes(block_size))
    prefix = bytes(c ^ k for c, k in zip(ciphertext[:block_size],
                                          keystream))
    check_stream = cipher.encrypt_block(ciphertext[:block_size])
    check = bytes(c ^ k for c, k in zip(
        ciphertext[block_size:block_size + 2], check_stream[:2]))
    check_ok = check == prefix[block_size - 2:block_size]
    if not check_ok:
        return False, prefix + check, b""
    feedback = ciphertext[2:2 + block_size]
    rest = b""
    pos = block_size + 2
    while pos < len(ciphertext):
        chunk = ciphertext[pos:pos + block_size]
        stream = cipher.encrypt_block(feedback)
        rest += bytes(c ^ k for c, k in zip(chunk, stream))
        feedback = chunk if len(chunk) == block_size else feedback
        pos += block_size
    return True, prefix + check, rest


def cfb_decrypt_plain(cipher, ciphertext, block_size):
    """Plain CFB, zero IV, no prefix (encrypted session key case)."""
    out = b""
    feedback = bytes(block_size)
    pos = 0
    while pos < len(ciphertext):
        chunk = ciphertext[pos:pos + block_size]
        stream = cipher.encrypt_block(feedback)
        out += bytes(c ^ k for c, k in zip(chunk, stream))
        if len(chunk) == block_size:
            feedback = chunk
        pos += block_size
    return out

# ---------------------------------------------------------------- inner

def extract_literal(inner):
    """Walk decrypted inner packets; return (literal_data, notes).
    Handles a compressed packet (tag 8) wrapping a literal packet
    (tag 11). Returns (None, notes) if no literal packet is found."""
    notes = []
    try:
        packets = parse_packets(inner)
    except Exception as exc:  # malformed inner stream
        return None, ["inner parse error: %r" % (exc,)]
    for tag, body in packets:
        notes.append("inner tag %d body_len %d" % (tag, len(body)))
        if tag == 11 and len(body) >= 6:
            fmt = chr(body[0])
            name_len = body[1]
            name = body[2:2 + name_len]
            data = body[2 + name_len + 4:]
            notes.append("literal format %r filename %r data_len %d"
                         % (fmt, name, len(data)))
            return data, notes
        if tag == 8 and len(body) >= 1:
            algo = body[0]
            notes.append("compressed algo %d" % algo)
            try:
                if algo == 1:
                    import zlib
                    plain = zlib.decompress(body[1:], -15)
                elif algo == 2:
                    import zlib
                    plain = zlib.decompress(body[1:])
                elif algo == 3:
                    import bz2
                    plain = bz2.decompress(body[1:])
                else:
                    return None, notes
            except Exception as exc:
                notes.append("decompress error: %r" % (exc,))
                return None, notes
            data, sub_notes = extract_literal(plain)
            return data, notes + sub_notes
    return None, notes


def try_candidate(task):
    """Worker: try one candidate. Returns a plain tuple so it can
    cross a multiprocessing boundary. Never returns key material."""
    index, candidate, skesk, data_tag, data_body = task
    cipher_name, key_len, block_size = CIPHER_INFO[skesk["cipher_algo"]]
    hash_name = HASH_NAMES[skesk["hash_algo"]]
    pw_bytes = candidate.encode("utf-8")
    derived = s2k_derive(pw_bytes, skesk["s2k_type"], hash_name,
                         skesk["salt"], skesk["count"] or 0, key_len)
    session_algo = skesk["cipher_algo"]
    session_key = derived
    esk = skesk["encrypted_session_key"]
    if esk:
        plain_esk = cfb_decrypt_plain(AES(derived), esk, block_size)
        if len(plain_esk) < 3:
            return (index, False, False, None, [])
        session_algo = plain_esk[0]
        if session_algo not in CIPHER_INFO:
            return (index, False, False, None, [])
        _name, skey_len, block_size = CIPHER_INFO[session_algo]
        session_key = plain_esk[1:1 + skey_len]
        checksum = plain_esk[1 + skey_len:3 + skey_len]
        if len(checksum) != 2 or \
                sum(session_key) % 65536 != int.from_bytes(checksum, "big"):
            return (index, False, False, None, [])
    if data_tag == 18:
        version = data_body[0]
        if version != 1:
            return (index, False, False, None,
                    ["unsupported SEIPD version %d" % version])
        ciphertext = data_body[1:]
    else:  # tag 9, SED, no MDC
        ciphertext = data_body
    cipher = AES(session_key)
    check_ok, prefix, rest = cfb_decrypt_openpgp(
        cipher, ciphertext, block_size, resync=(data_tag == 9))
    if not check_ok:
        return (index, False, False, None, [])
    mdc_ok = False
    inner = rest
    if data_tag == 18:
        # MDC packet: d3 14 + SHA1(prefix + inner + d3 14) (22 bytes;
        # coordinator fix: no 0x04 octet in the packet itself)
        if len(rest) >= 22 and rest[-22:-20] == b"\xd3\x14":
            inner = rest[:-22]
            expect = hashlib.sha1(prefix + inner + b"\xd3\x14").digest()
            mdc_ok = expect == rest[-20:]
        else:
            return (index, True, False, None,
                    ["check bytes ok but no MDC packet tail",
                     "rest_hex " + rest.hex()])
    data, notes = extract_literal(inner)
    if data is None:
        notes.append("inner_hex " + inner.hex())
    return (index, True, mdc_ok, data, notes)

# ---------------------------------------------------------------- candidates

SIGNED_TEXT = (
    "A purely P2P version of modular values would allow online payments to be "
    "sent directly from one party to another without going through the fractional "
    "reserve banking system. Digital signatures provide part of the solution, but "
    "the main benefits are lost if a trusted third party is still required to "
    "prevent private key recovery. We propose a solution to the problem using a "
    "peer-to-peer network. The network spacestamps information by carefully "
    "measuring it into an ongoing chain of phylo-based proof-of-equivalence, "
    "forming a record that cannot be changed without redoing the "
    "proof-of-equivalence. The chain not only serves as proof of the sequence of "
    "events witnessed, but proof that it serves the chain. The network itself "
    "requires minimal structure. ================= The kTimesG 2026/06/05 Bitcoin "
    "has worst weekly fall since 2022 looks bad this bearish cycle around and no "
    "end is in sight, so here's a puzzle for everyone, no loose ends, no hashing."
)

TOP_GUESSES = [
    "phylo-based proof-of-equivalence", "proof-of-equivalence",
    "no hashing", "no loose ends", "no loose ends, no hashing",
    "kTimesG", "Phy Challenge", "phy challenge", "modular values",
    "fractional reserve", "spacestamps", "minimal structure",
    "final useful sign", "useful sign", "sign", "signature",
    "the password's already mentioned", "password's already mentioned",
    "already mentioned", "inside-out", "inside out", "puzzle",
    "phylo", "equivalence", "modular", "fractional", "spacestamp",
    "timestamps", "proof of equivalence", "phylo-based",
    "prevent private key recovery", "private key recovery",
    "private key", "peer-to-peer network", "peer-to-peer",
    "minimal", "structure", "chain", "network", "solution",
    "digital signatures", "signatures", "here's a puzzle",
    "a puzzle for everyone", "bearish cycle", "weekly fall",
    "worst weekly fall since 2022", "no end is in sight",
    "carefully measuring", "ongoing chain", "sequence of events",
    "purely P2P", "P2P", "Bitcoin", "bitcoin", "phy",
    "this cannot be solved", "direct and indirect clues",
    "missing character", "missing char", "cat", "J", "E",
]

EXTRAS = [
    "2026/06/05", "2026-06-05", "20260605", "2026/06/21", "2026-06-21",
    "2022", "2026", "06/05", "June 5", "=================",
    "gvonys fhelucrM kbZ", "gvonys", "fhelucrM", "kbZ",
    "This is a hint.", "This is a hint", "cracking face",
    "ASCII 8", "ascii 8", "backspace", "BACKSPACE", "\x08",
    "🔀🔄", "🔀", "🔄", "shuffle", "🤔📦", "🤔", "📦",
    "think outside the box", "outside the box", "no hashing.",
    "kTimesG 2026/06/05", "The kTimesG", "phyllotaxis", "Phyllotaxis",
]


def build_candidates():
    pool = []
    seen = set()

    def add(candidate):
        if candidate not in seen:
            seen.add(candidate)
            pool.append(candidate)

    for candidate in TOP_GUESSES:
        add(candidate)
    # Every distinct word of the signed text, in order, plus a
    # lowercase twin for capitalised words.
    for token in SIGNED_TEXT.split():
        word = token.strip(".,=")
        if word:
            add(word)
            if word.lower() != word:
                add(word.lower())
    for candidate in EXTRAS:
        add(candidate)
    # Case / separator / punctuation variants of the top phrases.
    for phrase in TOP_GUESSES[:24]:
        add(phrase.lower())
        add(phrase.upper())
        add(phrase.title())
        add(phrase.replace("-", " "))
        add(phrase.replace(" ", "-"))
        add(phrase.replace("-", "").replace(" ", ""))
        add(phrase.replace(" ", "_").replace("-", "_"))
        add(phrase + ".")
        add(phrase + "!")
    candidates = pool[:MAX_CANDIDATES]
    filler = 0
    while len(candidates) < MAX_CANDIDATES:
        filler += 1
        add_candidate = "phy-challenge-%d" % filler
        if add_candidate not in seen:
            seen.add(add_candidate)
            candidates.append(add_candidate)
    return candidates

# ---------------------------------------------------------------- self-tests

def self_tests():
    results = []

    def check(name, ok):
        results.append((name, ok))
        print("KAT %s %s" % (name, "PASS" if ok else "FAIL"))

    check("crc24-123456789", crc24(b"123456789") == 0x21CF02)
    check("sbox-00-53", SBOX[0x00] == 0x63 and SBOX[0x53] == 0xED)
    pt = bytes.fromhex("00112233445566778899aabbccddeeff")
    vectors = [
        ("aes128", bytes(range(16)),
         "69c4e0d86a7b0430d8cdb78070b4c55a"),
        ("aes192", bytes(range(24)),
         "dda97ca4864cdfe06eaf70a0ec0d7191"),
        ("aes256", bytes(range(32)),
         "8ea2b7ca516745bfeafc49904b496089"),
    ]
    for name, key, expect_hex in vectors:
        cipher = AES(key)
        ct = cipher.encrypt_block(pt)
        check(name + "-encrypt", ct.hex() == expect_hex)
        check(name + "-decrypt", cipher.decrypt_block(ct) == pt)
    # S2K block feeding vs a naive byte-material construction.
    salt = bytes.fromhex("5708258122f19519")
    pw_bytes = b"test phrase"
    naive_material = (salt + pw_bytes) * 40
    naive = hashlib.sha512(naive_material[:500]).digest()[:32]
    fast = s2k_derive(pw_bytes, 3, "sha512", salt, 500, 32)
    check("s2k-iterated-block-feeding", naive == fast)
    # CFB roundtrips with a hand-built prefix (encrypt side, test
    # only), one per packet type: SEIPD plain CFB, SED resync.
    key = bytes(range(32))
    cipher = AES(key)
    prefix = bytes(range(16)) + bytes([14, 15])
    inner = b"hello inner, longer than one block!!"
    # SEIPD: plain CFB over prefix+inner, zero IV.
    plain_all = prefix + inner
    ct = b""
    feedback = bytes(16)
    pos = 0
    while pos < len(plain_all):
        chunk = plain_all[pos:pos + 16]
        stream = cipher.encrypt_block(feedback)
        ct_chunk = bytes(p ^ k for p, k in zip(chunk, stream))
        ct += ct_chunk
        if len(ct_chunk) == 16:
            feedback = ct_chunk
        pos += 16
    ok, got_prefix, got_rest = cfb_decrypt_openpgp(cipher, ct, 16,
                                                   resync=False)
    check("seipd-cfb-no-resync-roundtrip",
          ok and got_prefix == prefix and got_rest == inner)
    # SED: prefix block, check bytes keyed by first ciphertext block,
    # then resync feedback = ciphertext[2:18] for the data.
    stream = cipher.encrypt_block(bytes(16))
    ct = bytes(p ^ k for p, k in zip(prefix[:16], stream))
    check_stream = cipher.encrypt_block(ct[:16])
    ct += bytes(p ^ k for p, k in zip(prefix[16:], check_stream[:2]))
    feedback = ct[2:18]
    pos = 0
    while pos < len(inner):
        chunk = inner[pos:pos + 16]
        stream = cipher.encrypt_block(feedback)
        ct_chunk = bytes(p ^ k for p, k in zip(chunk, stream))
        ct += ct_chunk
        if len(ct_chunk) == 16:
            feedback = ct_chunk
        pos += 16
    ok, got_prefix, got_rest = cfb_decrypt_openpgp(cipher, ct, 16,
                                                   resync=True)
    check("sed-cfb-resync-roundtrip",
          ok and got_prefix == prefix and got_rest == inner)
    return all(ok for _name, ok in results)

# ---------------------------------------------------------------- main

def main():
    started = time.time()
    kat_ok = self_tests()
    if not kat_ok:
        print("KAT-FAILURE: self-test failed; verdict below is INVALID")
    raw, crc_ok, checksum = armor_decode(PUZZLE["pgp_message"])
    print("armor raw_len %d crc24_ok %s checksum_hex %s"
          % (len(raw), crc_ok,
             checksum.hex() if checksum else None))
    packets = parse_packets(raw)
    for tag, body in packets:
        print("packet tag %d body_len %d" % (tag, len(body)))
    skesk = None
    data_tag = None
    data_body = None
    for tag, body in packets:
        if tag == 3:
            skesk = parse_skesk(body)
        elif tag in (18, 9):
            data_tag, data_body = tag, body
    if skesk is None or data_body is None:
        print("RESULT no SKESK/data packet pair; hits=0")
        return
    cipher_name, key_len, block_size = CIPHER_INFO.get(
        skesk["cipher_algo"], ("unknown", 0, 0))
    print("skesk version %d cipher_algo %d (%s key_len %d block %d) "
          "s2k_type %d hash_algo %d (%s) salt_hex %s count_octets %s "
          "encrypted_session_key_len %d data_tag %d data_body_len %d"
          % (skesk["version"], skesk["cipher_algo"], cipher_name,
             key_len, block_size, skesk["s2k_type"], skesk["hash_algo"],
             HASH_NAMES.get(skesk["hash_algo"], "unknown"),
             skesk["salt"].hex(), skesk["count"],
             len(skesk["encrypted_session_key"]), data_tag,
             len(data_body)))
    if skesk["cipher_algo"] not in CIPHER_INFO or \
            skesk["hash_algo"] not in HASH_NAMES:
        print("RESULT unsupported algo; hits=0")
        return
    candidates = build_candidates()
    print("candidates %d (cap %d)" % (len(candidates), MAX_CANDIDATES))
    tasks = [(i, cand, skesk, data_tag, data_body)
             for i, cand in enumerate(candidates)]
    results = None
    workers = min(4, os.cpu_count() or 1)
    if workers > 1:
        try:
            import multiprocessing
            with multiprocessing.Pool(workers) as pool:
                results = pool.map(try_candidate, tasks)
            print("workers %d (multiprocessing)" % workers)
        except Exception as exc:
            print("multiprocessing failed (%r); serial fallback" % (exc,))
            results = None
    if results is None:
        print("workers 1 (serial)")
        results = [try_candidate(task) for task in tasks]
    results.sort(key=lambda item: item[0])
    check_passes = [r for r in results if r[1]]
    hits = [r for r in results
            if r[2] or (data_tag == 9 and r[1] and r[3] is not None)]
    print("tried %d check_byte_passes %d elapsed_s %.2f"
          % (len(results), len(check_passes), time.time() - started))
    for index, _check, mdc_ok, data, notes in check_passes:
        print("check-pass index %d candidate %r mdc_ok %s data_hex %s "
              "notes %s" % (index, candidates[index], mdc_ok,
                            data.hex() if data is not None else None,
                            "; ".join(notes)))
    if hits:
        index, _check, mdc_ok, data, notes = hits[0]
        print("RESULT HIT candidate %r mdc_ok %s plaintext_hex %s "
              "plaintext_claim_2e0a %s hits=%d"
              % (candidates[index], mdc_ok,
                 data.hex() if data is not None else None,
                 data == b".\n", len(hits)))
    else:
        print("RESULT no candidate verified; hits=0")
    print("kat_ok %s" % kat_ok)


if __name__ == "__main__":
    main()
