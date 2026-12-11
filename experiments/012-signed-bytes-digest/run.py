#!/usr/bin/env python3
"""Seat 012 (Batch 02): remaining digest constructions x best layouts,
plus PGP plaintext period+LF semantics as layout instructions.

Dead space NOT repeated: the 8192 standard-digest space/LF layouts
(CI run 48821213895) and seat 006 digest/recid checks (16 digests x 12
texts, recid 1..3 x standard z x 12 texts) are seeded into the dedup
set before any family runs, so any generated check landing on one of
those exact (recid, z) pairs is skipped and counted as skipped, never
recovery-tested again. Seat 006 standard-digest layout families are
avoided by construction where they overlap (see FINDINGS.md); bounded
residual overlap is documented there.

New space: core non-standard digests crossed over ALL 1024 segment
joiner masks; extended digest constructions (prefix casing/length-byte
variants, varint forms, triple/hexdigest/SHA-512-trunc/SHA3/BLAKE2s/
SHA1, byte-reversed z) crossed over prime layouts; BIP137 recid 1..3
crossed with standard+core digests over prime layouts (Electrum-style
prefix is byte-identical to the standard prefix, documented and
skipped, not re-tested); period+LF placements (LF+space / space+LF /
double-LF / CRLF after sentence periods, subsets), period+LF appended
/prepended/inserted, one extra LF at every intra-segment word boundary,
comma+LF subsets, LF after every period including the final one, and
core digests crossed over the period+LF layout set.

Recovery: Q = A - (z*r^-1)*G with A = r^-1*s*R precomputed per recid.
The scalar multiplication uses a fixed-base 5-bit window table over G
(Jacobian additions only, no per-check inversion; target x compared in
Jacobian form, parity resolved only on an x match). KATs verify the
window multiplier against oracle.mul_jac, the Jacobian hit test on a
synthetic target (including parity-flip rejection), and standard /
Electrum digest equivalence. The first 32 family checks are also
cross-checked against the slow oracle path. A KAT failure prints
KAT-FAILURE and no family verdict counts.

Never prints a hitting scalar: HIT + family + description + count
only. Deterministic, pure stdlib, no network, exit 0.
"""
import hashlib
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
import oracle  # noqa: E402

SEG = oracle.SEGMENTS
BASE = oracle.SIGNED_TEXT
HEADER, R, S = oracle.decode_signature()
R_INV = oracle.inv(R, oracle.N)
TARGET_X = int.from_bytes(oracle.TARGET_PUBKEY[1:], "big")
TARGET_PARITY = oracle.TARGET_PUBKEY[0] & 1
PREFIX = b"\x18Bitcoin Signed Message:\n"

SEEN = set()
GEN = {}
COUNTS = {}
SKIPPED = {}
HITS = 0
X_ONLY = 0
CROSS_DONE = 0
CROSS_BAD = 0


def h(data):
    return hashlib.sha256(data).digest()


def hd(data):
    return h(h(data))


def z_of(data):
    return int.from_bytes(data, "big")


def z_std(msg):
    return z_of(hd(PREFIX + oracle._varint(len(msg)) + msg))


def digest_core(msg):
    """8 core remaining constructions, crossed over all joiner masks."""
    v = oracle._varint(len(msg))
    return [
        ("sha256d-no-prefix", z_of(hd(msg))),
        ("sha256-single-no-prefix-raw", z_of(h(msg))),
        ("sha256d-prefix-no-varint", z_of(hd(PREFIX + msg))),
        ("sha256-single-prefix-no-varint", z_of(h(PREFIX + msg))),
        ("sha256-single-prefixed-varint", z_of(h(PREFIX + v + msg))),
        ("z-byte-reversed-standard", int.from_bytes(hd(PREFIX + v + msg), "little")),
        ("sha256d-varint-fe-le32", z_of(hd(PREFIX + b"\xfe" + len(msg).to_bytes(4, "little") + msg))),
        ("sha256d-len-byte-mod256", z_of(hd(PREFIX + bytes([len(msg) % 256]) + msg))),
    ]


def digest_ext(msg):
    """34 extended constructions, crossed over prime layouts only."""
    v = oracle._varint(len(msg))
    n = len(msg)
    return [
        ("triple-sha256-prefixed", z_of(h(hd(PREFIX + v + msg)))),
        ("triple-sha256-no-prefix", z_of(h(hd(msg)))),
        ("sha256-hexdigest-prefixed", z_of(h(h(PREFIX + v + msg).hex().encode()))),
        ("sha256d-hexdigest-no-prefix", z_of(hd(h(msg).hex().encode()))),
        ("sha512-first32-prefixed", z_of(hashlib.sha512(PREFIX + v + msg).digest()[:32])),
        ("sha512-last32-prefixed", z_of(hashlib.sha512(PREFIX + v + msg).digest()[32:])),
        ("sha512-first32-no-prefix", z_of(hashlib.sha512(msg).digest()[:32])),
        ("sha3-256-prefixed", z_of(hashlib.sha3_256(PREFIX + v + msg).digest())),
        ("sha3-256-no-prefix", z_of(hashlib.sha3_256(msg).digest())),
        ("blake2s-prefixed", z_of(hashlib.blake2s(PREFIX + v + msg).digest())),
        ("blake2s-no-prefix", z_of(hashlib.blake2s(msg).digest())),
        ("sha1-prefixed", z_of(hashlib.sha1(PREFIX + v + msg).digest())),
        ("sha1-no-prefix", z_of(hashlib.sha1(msg).digest())),
        ("prefix-lowercase-bitcoin", z_of(hd(b"\x18bitcoin Signed Message:\n" + v + msg))),
        ("prefix-lowercase-message", z_of(hd(b"\x18Bitcoin Signed message:\n" + v + msg))),
        ("prefix-all-lowercase", z_of(hd(b"\x18bitcoin signed message:\n" + v + msg))),
        ("prefix-len-byte-17", z_of(hd(b"\x17Bitcoin Signed Message:\n" + v + msg))),
        ("prefix-len-byte-19", z_of(hd(b"\x19Bitcoin Signed Message:\n" + v + msg))),
        ("prefix-len-byte-00", z_of(hd(b"\x00Bitcoin Signed Message:\n" + v + msg))),
        ("prefix-trailing-space", z_of(hd(b"\x18Bitcoin Signed Message: " + v + msg))),
        ("prefix-no-colon-len17", z_of(hd(b"\x17Bitcoin Signed Message\n" + v + msg))),
        ("varint-le32-no-fd", z_of(hd(PREFIX + n.to_bytes(4, "little") + msg))),
        ("varint-be16-no-fd", z_of(hd(PREFIX + n.to_bytes(2, "big") + msg))),
        ("varint-le16-no-fd", z_of(hd(PREFIX + n.to_bytes(2, "little") + msg))),
        ("varint-fd-be16", z_of(hd(PREFIX + b"\xfd" + n.to_bytes(2, "big") + msg))),
        ("varint-ff-le64", z_of(hd(PREFIX + b"\xff" + n.to_bytes(8, "little") + msg))),
        ("varint-ascii-len", z_of(hd(PREFIX + str(n).encode() + msg))),
        ("len-be64", z_of(hd(PREFIX + n.to_bytes(8, "big") + msg))),
        ("z-reversed-sha256d-no-prefix", int.from_bytes(hd(msg), "little")),
        ("z-reversed-sha256-single-no-prefix", int.from_bytes(h(msg), "little")),
        ("prefix-only-second-hash", z_of(h(PREFIX + v + h(msg)))),
        ("varint-of-prefixed-length", z_of(hd(PREFIX + oracle._varint(len(PREFIX) + n) + msg))),
        ("varint-after-msg", z_of(hd(PREFIX + msg + v))),
        ("electrum-identical-standard", z_std(msg)),
    ]


# --- fixed-base window multiplier over G (Jacobian, oracle helpers) ---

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


_A_CACHE = {}


def a_point(recid):
    if recid not in _A_CACHE:
        x = R + (recid // 2) * oracle.N
        y = pow((pow(x, 3, oracle.P) + 7) % oracle.P, (oracle.P + 1) // 4, oracle.P)
        if (y & 1) != (recid & 1):
            y = oracle.P - y
        _A_CACHE[recid] = oracle.mul_jac(S * R_INV % oracle.N, (x, y))
    return _A_CACHE[recid]


def hit_check_jac(q_jac, target_x, target_parity):
    """Return 2 for full hit, 1 for x-only match, 0 otherwise."""
    if q_jac is None:
        return 0
    x, y, z = q_jac
    if x % oracle.P != target_x * (z * z % oracle.P) % oracle.P:
        return 0
    affine = jac_to_affine(q_jac)
    if (affine[1] & 1) == target_parity:
        return 2
    return 1


def check_z(family, desc, z, recid=0):
    global HITS, X_ONLY, CROSS_DONE, CROSS_BAD
    GEN[family] = GEN.get(family, 0) + 1
    key = (recid, z)
    if key in SEEN:
        SKIPPED[family] = SKIPPED.get(family, 0) + 1
        return
    SEEN.add(key)
    COUNTS[family] = COUNTS.get(family, 0) + 1
    t = (-(z % oracle.N) * R_INV) % oracle.N
    a = a_point(recid)
    q_jac = oracle._jac_add((a[0], a[1], 1), window_mul(t))
    if CROSS_DONE < 32:
        CROSS_DONE += 1
        slow = oracle.add(a, oracle.mul_jac(t))
        fast = jac_to_affine(q_jac)
        if slow != fast:
            CROSS_BAD += 1
            print(f"KAT-FAILURE cross-check family={family} desc={desc}")
    verdict = hit_check_jac(q_jac, TARGET_X, TARGET_PARITY)
    if verdict == 2:
        HITS += 1
        print(f"HIT family={family} desc={desc} recid={recid} recovered={oracle.TARGET_PUBKEY.hex()} count={HITS}")
    elif verdict == 1:
        X_ONLY += 1
        print(f"X-ONLY family={family} desc={desc} recid={recid} count={X_ONLY}")


def check_text_std(family, desc, text):
    check_z(family, desc, oracle.message_z(text))


def build(joins, online_break=" ", segments=None):
    segs = SEG if segments is None else segments
    text = segs[0]
    for i, joiner in enumerate(joins):
        text += joiner + segs[i + 1]
    if online_break != " ":
        text = text.replace("would allow online ", "would allow online" + online_break, 1)
    return text


def prime_layouts():
    """48 best layouts: 4 join patterns x 3 online breaks x trailing x curly."""
    patterns = [
        ("all-space", [" "] * 10),
        ("all-lf", ["\n"] * 10),
        ("sep-own-line", [" ", " ", " ", " ", " ", "\n", "\n", " ", " ", " "]),
        ("all-double-lf", ["\n\n"] * 10),
    ]
    layouts = []
    for pname, joins in patterns:
        for online in (" ", "\n", "\n\n"):
            for trailing in ("", "\n"):
                for curly in (False, True):
                    text = build(joins, online)
                    if curly:
                        text = text.replace("here's", "here’s")
                    name = f"pattern={pname} online={online!r} trailing={trailing!r} curly={curly}"
                    layouts.append((name, text + trailing))
    return layouts


def seed_seen():
    """Seed dead space so it is skipped, never re-tested: 8192 standard
    layouts plus seat 006 digest/recid checks over its 12 texts."""
    for _name, text in oracle.layout_variants():
        SEEN.add((0, oracle.message_z(text)))
    texts = [
        BASE,
        build([" "] * 10, "\n"),
        build([" "] * 10, "\n\n"),
        build([" "] * 10, "\n\n") + "\n",
        BASE + "\n",
        build(["\n"] * 10, "\n"),
        build(["\r\n"] * 10, "\r\n"),
        build([" ", " ", " ", " ", " ", "\n", "\n", " ", " ", " "], "\n\n"),
        "Phy Challenge\n" + build([" "] * 10, "\n\n"),
        build([" "] * 10, "\n\n").replace("here's", "here’s"),
        BASE.replace(". ", ".  "),
        BASE[:-1],
    ]
    for text in texts:
        msg = text.encode()
        v = oracle._varint(len(msg))
        seat006_z = [
            z_of(h(PREFIX + v + msg)),
            z_of(hd(msg)),
            z_of(h(msg)),
            z_of(h(PREFIX + msg)),
            z_of(hd(PREFIX + msg)),
            z_of(hd(b"Bitcoin Signed Message:\n" + v + msg)),
            z_of(hd(b"\x18Bitcoin Signed Message:" + v + msg)),
            z_std(msg),
            z_of(hd(PREFIX + str(len(msg)).encode() + msg)),
            z_of(hd(PREFIX + len(msg).to_bytes(8, "little") + msg)),
            z_of(hd(PREFIX + len(msg).to_bytes(4, "big") + msg)),
            int.from_bytes(hd(PREFIX + v + msg), "little"),
            int.from_bytes(msg, "big") % oracle.N,
            z_of(msg[:32]),
            z_of(msg[-32:]),
            z_of(hd(PREFIX + oracle._varint(len(msg) + 1) + msg + b"\n")),
        ]
        for z in seat006_z:
            SEEN.add((0, z))
        for recid in (1, 2, 3):
            SEEN.add((recid, oracle.message_z(text)))
    print(f"seeded_dead_unique_keys={len(SEEN)}")


def kats():
    ok = True
    for scalar in (0, 1, 2, 3, 12345, oracle.N - 1, 0x5B890B292BA1ABD9B1):
        fast = jac_to_affine(window_mul(scalar))
        slow = oracle.mul_jac(scalar)
        good = fast == slow
        ok = ok and good
        print(f"KAT window-mul scalar_bits={scalar.bit_length()} result={'PASS' if good else 'FAIL'}")
    a = a_point(0)
    q_jac = oracle._jac_add((a[0], a[1], 1), window_mul(1234567))
    q_aff = jac_to_affine(q_jac)
    good = hit_check_jac(q_jac, q_aff[0], q_aff[1] & 1) == 2
    ok = ok and good
    print(f"KAT synthetic-hit result={'PASS' if good else 'FAIL'}")
    good = hit_check_jac(q_jac, q_aff[0], (q_aff[1] & 1) ^ 1) == 1
    ok = ok and good
    print(f"KAT parity-flip-x-only result={'PASS' if good else 'FAIL'}")
    good = z_std(BASE.encode()) == oracle.message_z(BASE)
    ok = ok and good
    print(f"KAT standard-digest result={'PASS' if good else 'FAIL'}")
    electrum = z_of(hd(b"\x18Bitcoin Signed Message:\n" + oracle._varint(len(BASE.encode())) + BASE.encode()))
    good = electrum == oracle.message_z(BASE)
    ok = ok and good
    print(f"KAT electrum-equals-standard result={'PASS' if good else 'FAIL'}")
    print(f"base_len={len(BASE)} base_varint_hex={oracle._varint(len(BASE.encode())).hex()}")
    print(f"period_space_sites={BASE.count('. ')} comma_space_sites={BASE.count(', ')}")
    if not ok:
        print("KAT-FAILURE verdict invalid, families not run")
    return ok


def family_digest_x_mask():
    for mask in range(1 << 10):
        joins = ["\n" if (mask >> i) & 1 else " " for i in range(10)]
        msg = build(joins, " ").encode()
        for dname, z in digest_core(msg):
            check_z("digest_x_mask", f"mask={mask:010b} digest={dname}", z)


def family_digest_ext_x_prime(layouts):
    for lname, text in layouts:
        for dname, z in digest_ext(text.encode()):
            if dname == "electrum-identical-standard":
                GEN["digest_ext_x_prime"] = GEN.get("digest_ext_x_prime", 0) + 1
                SKIPPED["digest_ext_x_prime"] = SKIPPED.get("digest_ext_x_prime", 0) + 1
                continue
            check_z("digest_ext_x_prime", f"layout={lname} digest={dname}", z)


def family_recid_x_digest_prime(layouts):
    for recid in (1, 2, 3):
        for lname, text in layouts:
            msg = text.encode()
            check_z("recid_x_digest_prime", f"layout={lname} digest=standard", z_std(msg), recid=recid)
            for dname, z in digest_core(msg):
                check_z("recid_x_digest_prime", f"layout={lname} digest={dname}", z, recid=recid)


def family_pgp_period_subsets():
    forms = [
        (".\n ", (" ", "\n", "\n\n")),
        (". \n", (" ", "\n", "\n\n")),
        (".\n\n", (" ", "\n")),
        (".\r\n", (" ", "\n", "\n\n")),
    ]
    for form, onlines in forms:
        for online in onlines:
            base = build([" "] * 10, online)
            sites = [i for i in range(len(base)) if base.startswith(". ", i)]
            for mask in range(1, 1 << len(sites)):
                chars = list(base)
                for j in range(len(sites) - 1, -1, -1):
                    if (mask >> j) & 1:
                        chars[sites[j]:sites[j] + 2] = list(form)
                text = "".join(chars)
                for trailing in ("", "\n"):
                    check_text_std("pgp_period_subsets", f"form={form!r} online={online!r} mask={mask:06b} trailing={trailing!r}", text + trailing)


def family_pgp_affix_insert():
    patterns = [
        ("all-space", [" "] * 10),
        ("all-lf", ["\n"] * 10),
        ("sep-own-line", [" ", " ", " ", " ", " ", "\n", "\n", " ", " ", " "]),
    ]
    affixes = [
        ("append", ".\n"),
        ("append", "\n.\n"),
        ("append", " .\n"),
        ("append", ".\n "),
        ("append", ".\r\n"),
        ("prepend", ".\n"),
        ("prepend", ".\n "),
        ("prepend", ".\n\n"),
        ("prepend", "\n.\n"),
    ]
    for pname, joins in patterns:
        for online in (" ", "\n", "\n\n"):
            for trailing in ("", "\n"):
                base = build(joins, online) + trailing
                for kind, affix in affixes:
                    text = base + affix if kind == "append" else affix + base
                    check_text_std("pgp_affix_insert", f"pattern={pname} online={online!r} trailing={trailing!r} kind={kind} affix={affix!r}", text)
    for i in range(10):
        joins = [" "] * 10
        joins[i] = " .\n "
        for online in (" ", "\n\n"):
            for trailing in ("", "\n"):
                check_text_std("pgp_affix_insert", f"insert_join={i} online={online!r} trailing={trailing!r}", build(joins, online) + trailing)


def family_pgp_extra_lf():
    boundaries = 0
    for seg_idx, seg in enumerate(SEG):
        for pos, ch in enumerate(seg):
            if ch == " " and not (seg_idx == 0 and seg[pos - 6:pos] == "online"):
                boundaries += 1
    print(f"intra_segment_word_boundaries_excl_online={boundaries}")
    for online in (" ", "\n\n"):
        for seg_idx, seg in enumerate(SEG):
            for pos, ch in enumerate(seg):
                if ch != " ":
                    continue
                if seg_idx == 0 and seg[pos - 6:pos] == "online":
                    continue
                for form in ("\n", "\n\n", " \n", "\n "):
                    segs = list(SEG)
                    segs[seg_idx] = seg[:pos] + form + seg[pos + 1:]
                    check_text_std("pgp_extra_lf_word", f"online={online!r} seg={seg_idx} pos={pos} form={form!r}", build([" "] * 10, online, segs))
    for online in (" ", "\n\n"):
        base = build([" "] * 10, online)
        sites = [i for i in range(len(base)) if base.startswith(", ", i)]
        for mask in range(1, 1 << len(sites)):
            chars = list(base)
            for j in range(len(sites) - 1, -1, -1):
                if (mask >> j) & 1:
                    chars[sites[j]:sites[j] + 2] = list(",\n")
            text = "".join(chars)
            for trailing in ("", "\n"):
                check_text_std("pgp_comma_subsets", f"online={online!r} mask={mask:06b} trailing={trailing!r}", text + trailing)


def sentence_layouts(finals, curlys):
    layouts = []
    for form in (".\n", ".\n ", ". \n", ".\n\n", ".\r\n"):
        for online in (" ", "\n", "\n\n"):
            for final in finals:
                for curly in curlys:
                    text = build([" "] * 10, online).replace(". ", form)
                    if curly:
                        text = text.replace("here's", "here’s")
                    layouts.append((f"form={form!r} online={online!r} final={final!r} curly={curly}", text + final))
    return layouts


def family_pgp_sentence_all():
    for lname, text in sentence_layouts(("", "\n", " ", "\n\n"), (False, True)):
        check_text_std("pgp_sentence_all", lname, text)


def family_digest_x_pgp():
    layouts = sentence_layouts(("", "\n"), (False,))
    base = build([" "] * 10, "\n\n")
    for kind, affix in [("append", ".\n"), ("append", "\n.\n"), ("append", " .\n"), ("append", ".\n "), ("append", ".\r\n"), ("prepend", ".\n"), ("prepend", ".\n "), ("prepend", ".\n\n"), ("prepend", "\n.\n")]:
        text = base + affix if kind == "append" else affix + base
        layouts.append((f"kind={kind} affix={affix!r} online=double-lf", text))
    for lname, text in layouts:
        for dname, z in digest_core(text.encode()):
            check_z("digest_x_pgp", f"layout={lname} digest={dname}", z)


def main():
    start = time.monotonic()
    build_table()
    if not kats():
        return 0
    seed_seen()
    layouts = prime_layouts()
    print(f"prime_layouts={len(layouts)} core_digests={len(digest_core(BASE.encode()))} ext_digests={len(digest_ext(BASE.encode()))}")
    family_digest_x_mask()
    family_digest_ext_x_prime(layouts)
    family_recid_x_digest_prime(layouts)
    family_pgp_period_subsets()
    family_pgp_affix_insert()
    family_pgp_extra_lf()
    family_pgp_sentence_all()
    family_digest_x_pgp()
    total_gen = 0
    total_unique = 0
    total_skipped = 0
    for family in sorted(GEN):
        print(f"family {family} generated={GEN[family]} unique_tried={COUNTS.get(family, 0)} skipped_seen={SKIPPED.get(family, 0)}")
        total_gen += GEN[family]
        total_unique += COUNTS.get(family, 0)
        total_skipped += SKIPPED.get(family, 0)
    elapsed = time.monotonic() - start
    print(f"total_generated={total_gen} total_unique_tried={total_unique} total_skipped_seen={total_skipped} hits={HITS} x_only={X_ONLY}")
    print(f"cross_checked={CROSS_DONE} cross_bad={CROSS_BAD} elapsed_s={elapsed:.2f}")
    print("HIT" if HITS else "hits=0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
