#!/usr/bin/env python3
"""Phy Challenge oracle: pure-Python secp256k1, no dependencies.

A candidate private key d solves the puzzle iff d*G compresses to
TARGET_PUBKEY. Scripts must never print a hitting d/WIF: print HIT only.
"""
import base64
import hashlib
import json
import os

P = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEFFFFFC2F
N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
G = (0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798,
     0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8)

_HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(_HERE, "..", "data", "puzzle.json")) as f:
    PUZZLE = json.load(f)

TARGET_PUBKEY = bytes.fromhex(PUZZLE["pubkey_compressed"])
TARGET_ADDRESS = PUZZLE["address"]


def inv(a, m):
    return pow(a % m, -1, m)


def add(p1, p2):
    if p1 is None:
        return p2
    if p2 is None:
        return p1
    x1, y1 = p1
    x2, y2 = p2
    if x1 == x2 and (y1 + y2) % P == 0:
        return None
    if p1 == p2:
        lam = (3 * x1 * x1) * inv(2 * y1, P) % P
    else:
        lam = (y2 - y1) * inv(x2 - x1, P) % P
    x3 = (lam * lam - x1 - x2) % P
    return (x3, (lam * (x1 - x3) - y1) % P)


def mul(k, point=G):
    k %= N
    result = None
    addend = point
    while k:
        if k & 1:
            result = add(result, addend)
        addend = add(addend, addend)
        k >>= 1
    return result


def compress(point):
    x, y = point
    return bytes([0x02 | (y & 1)]) + x.to_bytes(32, "big")


def decompress(data):
    assert len(data) == 33 and data[0] in (2, 3), "not a compressed point"
    x = int.from_bytes(data[1:], "big")
    y2 = (pow(x, 3, P) + 7) % P
    y = pow(y2, (P + 1) // 4, P)
    assert y * y % P == y2, "x is not on secp256k1"
    if (y & 1) != (data[0] & 1):
        y = P - y
    return (x, y)


def is_hit(d):
    """True iff candidate scalar d is the prize private key. Never print d."""
    if not (1 <= d < N):
        return False
    return compress(mul(d)) == TARGET_PUBKEY


def decode_signature():
    raw = base64.b64decode(PUZZLE["signature_b64_corrected"])
    assert len(raw) == 65
    header = raw[0]
    r = int.from_bytes(raw[1:33], "big")
    s = int.from_bytes(raw[33:65], "big")
    return header, r, s


def _varint(n):
    if n < 0xFD:
        return bytes([n])
    if n <= 0xFFFF:
        return b"\xfd" + n.to_bytes(2, "little")
    return b"\xfe" + n.to_bytes(4, "little")


def message_z(text):
    """Bitcoin signed-message digest as integer z."""
    msg = text.encode()
    prefix = b"\x18Bitcoin Signed Message:\n"
    payload = prefix + _varint(len(msg)) + msg
    digest = hashlib.sha256(hashlib.sha256(payload).digest()).digest()
    return int.from_bytes(digest, "big")


def recover_pubkey(text):
    """Recover compressed pubkey from the puzzle signature over `text`."""
    header, r, s = decode_signature()
    recid = header - 39  # BIP137 P2WPKH compressed
    assert 0 <= recid <= 3
    x = r + (recid // 2) * N
    assert x < P
    y2 = (pow(x, 3, P) + 7) % P
    y = pow(y2, (P + 1) // 4, P)
    if (y & 1) != (recid & 1):
        y = P - y
    r_point = (x, y)
    z = message_z(text)
    # Q = r^-1 (s*R - z*G)
    q = mul(inv(r, N), add(mul(s, r_point), mul(N - (z % N))))
    return compress(q)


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


def text_variants():
    """Documented byte-layout candidates for the signed text."""
    base = SIGNED_TEXT
    yield "single-space-paragraph", base
    yield "lf-after-online", base.replace("would allow online ", "would allow online\n", 1)
    yield "trailing-lf", base + "\n"
    yield "lf-after-online+trailing-lf", base.replace(
        "would allow online ", "would allow online\n", 1) + "\n"
    yield "double-space-after-periods", base.replace(". ", ".  ")


# --- Jacobian arithmetic for fast layout search (affine mul is the reference) ---

def _jac_double(pt):
    if pt is None:
        return None
    x, y, z = pt
    if y == 0:
        return None
    yy = y * y % P
    s_ = 4 * x * yy % P
    m = 3 * x * x % P
    x3 = (m * m - 2 * s_) % P
    return (x3, (m * (s_ - x3) - 8 * yy * yy) % P, 2 * y * z % P)


def _jac_add(p1, p2):
    if p1 is None:
        return p2
    if p2 is None:
        return p1
    x1, y1, z1 = p1
    x2, y2, z2 = p2
    z1z1 = z1 * z1 % P
    z2z2 = z2 * z2 % P
    u1 = x1 * z2z2 % P
    u2 = x2 * z1z1 % P
    s1 = y1 * z2 % P * z2z2 % P
    s2 = y2 * z1 % P * z1z1 % P
    if u1 == u2:
        if s1 != s2:
            return None
        return _jac_double(p1)
    h = (u2 - u1) % P
    r_ = (s2 - s1) % P
    hh = h * h % P
    hhh = h * hh % P
    x3 = (r_ * r_ - hhh - 2 * u1 * hh) % P
    return (x3, (r_ * (u1 * hh - x3) - s1 * hhh) % P, h * z1 % P * z2 % P)


def mul_jac(k, point=G):
    k %= N
    result = None
    addend = (point[0], point[1], 1)
    while k:
        if k & 1:
            result = _jac_add(result, addend)
        addend = _jac_double(addend)
        k >>= 1
    if result is None:
        return None
    x, y, z = result
    zi = inv(z, P)
    zi2 = zi * zi % P
    return (x * zi2 % P, y * zi2 % P * zi % P)


SEGMENTS = [
    "A purely P2P version of modular values would allow online payments to be "
    "sent directly from one party to another without going through the fractional "
    "reserve banking system.",
    "Digital signatures provide part of the solution, but the main benefits are "
    "lost if a trusted third party is still required to prevent private key "
    "recovery.",
    "We propose a solution to the problem using a peer-to-peer network.",
    "The network spacestamps information by carefully measuring it into an "
    "ongoing chain of phylo-based proof-of-equivalence, forming a record that "
    "cannot be changed without redoing the proof-of-equivalence.",
    "The chain not only serves as proof of the sequence of events witnessed, "
    "but proof that it serves the chain.",
    "The network itself requires minimal structure.",
    "=================",
    "The kTimesG 2026/06/05",
    "Bitcoin has worst weekly fall since 2022",
    "looks bad this bearish cycle around and no end is in sight,",
    "so here's a puzzle for everyone, no loose ends, no hashing.",
]


def layout_variants():
    """All space/LF joiner combinations over SEGMENTS, plus documented toggles.

    Yields (description, text). 2^10 joiners x lf-after-online x trailing-lf
    x curly-apostrophe = 8192 candidates; Jacobian recovery keeps CI fast.
    """
    joins = len(SEGMENTS) - 1
    for mask in range(1 << joins):
        text = SEGMENTS[0]
        for i in range(joins):
            text += ("\n" if (mask >> i) & 1 else " ") + SEGMENTS[i + 1]
        for lf_online in (False, True):
            t = text.replace("would allow online ", "would allow online\n", 1) \
                if lf_online else text
            for trailing in ("", "\n"):
                for curly in (False, True):
                    tt = t.replace("here's", "here’s") if curly else t
                    yield (f"mask={mask:010b} lf_online={lf_online} "
                           f"trailing_lf={bool(trailing)} curly={curly}",
                           tt + trailing)


def find_signed_layout():
    """Search layout_variants for the text recovering TARGET_PUBKEY."""
    header, r, s = decode_signature()
    recid = header - 39
    x = r + (recid // 2) * N
    y = pow((pow(x, 3, P) + 7) % P, (P + 1) // 4, P)
    if (y & 1) != (recid & 1):
        y = P - y
    r_inv = inv(r, N)
    a_point = mul_jac(s * r_inv % N, (x, y))  # r^-1 * s * R
    target_x = int.from_bytes(TARGET_PUBKEY[1:], "big")
    target_parity = TARGET_PUBKEY[0] & 1
    tried = 0
    for name, text in layout_variants():
        tried += 1
        z = message_z(text)
        q = add(a_point, mul_jac(N - (z * r_inv % N)))
        if q is not None and q[0] == target_x and (q[1] & 1) == target_parity:
            return name, text, tried
    return None, None, tried


if __name__ == "__main__":
    header, r, s = decode_signature()
    print(f"header={header} r={r:064x}")
    print(f"s={s:064x} significant_bytes={(s.bit_length() + 7) // 8}")
    for name, text in text_variants():
        got = recover_pubkey(text).hex()
        print(f"variant {name}: recovered={got} match={got == TARGET_PUBKEY.hex()}")
    print("layout search: run find_signed_layout() explicitly "
          "(8192 variants, none recovered the target on 2026-12-11; "
          "exact signed-text bytes remain an open experiment)")
