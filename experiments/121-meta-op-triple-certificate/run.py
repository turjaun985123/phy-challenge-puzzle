#!/usr/bin/env python3
"""Seat 121 (Batch 13) -- meta operation-triple exhaustion certificate.

Seat 110 pre-registered meta retirement as three conjuncts; seat 120
found conjuncts 1-2 met (101/102 negative, 112 negative) and
conjunct 3 unmet: no seat had printed the enumerated
operation-triple space over the s-to-H pipeline with its size and
exhausted it. This seat is that certificate, and only that.

Declared finite operation set (25 ops, union of the named readings
in seats 101/102, grouped by type):

  order (13): identity, reverse, within6, within8, within3,
    blocks6, blocks8, blocks3, centre_out, outside_in, evens_odds,
    odds_evens, riffle_shuffle
  rotate/value (12): rot_pos13, rot_pos_minus13, rot_half, rot128,
    byte_add13, byte_sub13, byte_xor13, byte_atbash, alpha_rot13,
    rot13_mixed, atbash_mixed, xor_mz_mask

Exhaustion, two families, every candidate checked as k, d and c:

  triple_H_body: all ordered triples with repetition from the
    25-op set applied to the 32-byte H body (the s-to-H pipeline
    output), read big-endian. 25**3 = 15,625 generated.
  typed_<stream>: typed triples (order op x value op x assembly)
    over 8 named pipeline surfaces: s bytes in draw order, sel9
    sorted positions, H body, full first-codepoint low bytes,
    arm A / arm B first-codepoint low bytes, full all-codepoint
    low bytes, meta a1z26 values. Value slot is identity plus the
    12 rotate/value ops (13); assemblies are first32, last32,
    centre32, fractional_sample, equivalence_dedupe_tile (5).
    13*13*5 = 845 per stream, 6,760 generated.

Total generated 22,385, exact by construction and asserted.
Unique/hits/elapsed are printed by CI, never guessed-asserted.
A hit prints HIT + generating label + role only, never the
scalar, never a WIF. Deterministic, pure stdlib, no hashing of
candidates, exit 0 on a clean negative. No local execution was
performed (CI-only law).

Scope honesty: a negative exhausts exactly the declared 25-op
set in the forms above. It does not exhaust operations outside
the set (keyed shuffles, geometric spiral orderings, Caesar
shifts other than 13, affine maps, strides, masks, parameter
extraction -- seats 101/102/105 covered named subspaces of
those), other assemblies, little-endian reads, or streams
outside the 8 named surfaces. Retirement, if CI is negative,
is steps-exhausted within this declared set, per seat 110.
"""
import csv
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
sys.path.insert(0, os.path.join(ROOT, "tools"))
import oracle  # noqa: E402

N = oracle.N
HEADER, R_REAL, S_REAL = oracle.decode_signature()
S_BYTES = list(S_REAL.to_bytes(9, "big"))
SEL = sorted(S_BYTES)
H_BODY = bytes.fromhex(
    "1dffd7ff0d400f0afcc3fdcefc0d400f"
    "0da10f3a390f77ff0d400f68fe0d080f")
META_WORDS = ("gvonys", "fhelucrM", "kbZ")
META = "".join(META_WORDS)


def load_rows():
    path = os.path.join(ROOT, "experiments",
                        "002-emoji-transcription", "transcription.csv")
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            cps = [int(tok, 16) for tok in row["codepoints_hex"].split()]
            rows.append((int(row["index"]), row["arm"].strip(), cps,
                         row["name"]))
    rows.sort(key=lambda r: r[0])
    assert len(rows) == 256
    assert [r[0] for r in rows] == list(range(1, 257))
    return rows


ROWS = load_rows()
BY_POS = dict((r[0], r) for r in ROWS)
ARM_A = [r for r in ROWS if r[1] == "A"]
ARM_B = [r for r in ROWS if r[1] == "B"]


def first_bytes(rows):
    return bytes(r[2][0] & 0xFF for r in rows)


def all_bytes(rows):
    return bytes(cp & 0xFF for r in rows for cp in r[2])


STREAMS = (
    ("s_draw", bytes(S_BYTES)),
    ("sel9_sorted", bytes(SEL)),
    ("H_body", H_BODY),
    ("full_first", first_bytes(ROWS)),
    ("armA_first", first_bytes(ARM_A)),
    ("armB_first", first_bytes(ARM_B)),
    ("full_allcp", all_bytes(ROWS)),
    ("meta_a1z26", bytes(ord(ch.lower()) - 96 for ch in META)),
)
STREAM_BY_NAME = dict(STREAMS)


def anchors():
    assert HEADER == 39
    assert bytes(S_BYTES).hex() == "5b890b292ba1abd9b1"
    assert all(b % 2 == 1 for b in S_BYTES), "s bytes all odd"
    assert len(set(S_BYTES)) == 9
    assert SEL == [11, 41, 43, 91, 137, 161, 171, 177, 217]
    assert all(BY_POS[p][1] == "A" for p in SEL), "sel9 all arm A"
    assert len(ARM_A) == 128 and len(ARM_B) == 128
    # Proven s-to-H pipeline (seat 003): sel9 rows, all codepoint
    # low bytes in ascending position order, are the H body.
    assert all_bytes([BY_POS[p] for p in SEL]) == H_BODY
    assert len(H_BODY) == 32
    assert 0 not in H_BODY, "H has no zero byte"
    h_point = oracle.decompress(bytes([3]) + H_BODY)
    assert oracle.compress(h_point) == bytes([3]) + H_BODY
    assert oracle.mul_jac(1) == oracle.G
    assert oracle.compress(oracle.mul_jac(1)) == bytes.fromhex(
        "0279be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798")
    r_point = oracle.decompress(bytes([2]) + R_REAL.to_bytes(32, "big"))
    assert r_point[0] == R_REAL and r_point[1] % 2 == 0
    q_point = oracle.decompress(oracle.TARGET_PUBKEY)
    assert oracle.compress(q_point) == oracle.TARGET_PUBKEY
    # Phrase surface (seats 101/102/105 correction): 6-8-3, 17
    # distinct letters, capitals M/Z word-final.
    assert [len(w) for w in META_WORDS] == [6, 8, 3]
    assert len(META) == 17
    assert len(set(META.lower())) == 17
    caps = [(i, ch) for i, ch in enumerate(META) if ch.isupper()]
    assert caps == [(13, "M"), (16, "Z")]
    # Stream shapes, construction-exact.
    assert len(STREAM_BY_NAME["s_draw"]) == 9
    assert len(STREAM_BY_NAME["sel9_sorted"]) == 9
    assert len(STREAM_BY_NAME["H_body"]) == 32
    assert len(STREAM_BY_NAME["full_first"]) == 256
    assert len(STREAM_BY_NAME["armA_first"]) == 128
    assert len(STREAM_BY_NAME["armB_first"]) == 128
    assert len(STREAM_BY_NAME["full_allcp"]) > 256
    assert len(STREAM_BY_NAME["meta_a1z26"]) == 17
    print("anchor_ok=True sel=%s full_allcp_len=%d meta_words=6,8,3"
          % (",".join(str(p) for p in SEL),
             len(STREAM_BY_NAME["full_allcp"])))
    return r_point, q_point


# --- Declared operation set -------------------------------------------
# Order ops: reversal family (seat 101 step 1) plus riffle shuffle
# (seat 102, the shuffle half of the deleted shuffle/rotate post).
def within_block(data, size):
    out = []
    for i in range(0, len(data), size):
        out.extend(reversed(data[i:i + size]))
    return bytes(out)


def block_order(data, size):
    blocks = [data[i:i + size] for i in range(0, len(data), size)]
    return b"".join(reversed(blocks))


def centre_out(data):
    mid = (len(data) - 1) // 2
    idx = [mid]
    step = 1
    while len(idx) < len(data):
        if mid - step >= 0:
            idx.append(mid - step)
        if len(idx) < len(data) and mid + step < len(data):
            idx.append(mid + step)
        step += 1
    assert sorted(idx) == list(range(len(data)))
    return bytes(data[i] for i in idx)


def outside_in(data):
    idx = []
    lo, hi = 0, len(data) - 1
    while lo <= hi:
        idx.append(lo)
        if hi != lo:
            idx.append(hi)
        lo += 1
        hi -= 1
    assert sorted(idx) == list(range(len(data)))
    return bytes(data[i] for i in idx)


def riffle_shuffle(data):
    half = len(data) // 2
    left, right = data[:half], data[half:]
    out = bytearray()
    for i in range(len(right)):
        if i < len(left):
            out.append(left[i])
        out.append(right[i])
    assert len(out) == len(data)
    return bytes(out)


ORDER_OPS = (
    ("identity", lambda d: d),
    ("reverse", lambda d: d[::-1]),
    ("within6", lambda d: within_block(d, 6)),
    ("within8", lambda d: within_block(d, 8)),
    ("within3", lambda d: within_block(d, 3)),
    ("blocks6", lambda d: block_order(d, 6)),
    ("blocks8", lambda d: block_order(d, 8)),
    ("blocks3", lambda d: block_order(d, 3)),
    ("centre_out", centre_out),
    ("outside_in", outside_in),
    ("evens_odds", lambda d: d[0::2] + d[1::2]),
    ("odds_evens", lambda d: d[1::2] + d[0::2]),
    ("riffle_shuffle", riffle_shuffle),
)

# Rotate/value ops: half/rot family (seat 101 step 2) plus seat 102
# value variants (rot13/atbash acting on non-alpha bytes too, and
# the cycling M/Z xor mask from the capitals).
def rotate(data, k):
    if not data:
        return data
    k %= len(data)
    return data[k:] + data[:k]


def alpha_rot13(data):
    out = []
    for b in data:
        if 97 <= b <= 122:
            out.append((b - 97 + 13) % 26 + 97)
        elif 65 <= b <= 90:
            out.append((b - 65 + 13) % 26 + 65)
        else:
            out.append(b)
    return bytes(out)


def rot13_mixed(data):
    out = bytearray()
    for b in data:
        if 97 <= b <= 122:
            out.append((b - 97 + 13) % 26 + 97)
        elif 65 <= b <= 90:
            out.append((b - 65 + 13) % 26 + 65)
        else:
            out.append((b + 13) & 0xFF)
    return bytes(out)


def atbash_mixed(data):
    out = bytearray()
    for b in data:
        if 97 <= b <= 122:
            out.append(122 - (b - 97))
        elif 65 <= b <= 90:
            out.append(90 - (b - 65))
        else:
            out.append(255 - b)
    return bytes(out)


def xor_mz_mask(data):
    mask = (ord("M"), ord("Z"))
    return bytes(b ^ mask[i % 2] for i, b in enumerate(data))


VALUE_OPS = (
    ("identity", lambda d: d),
    ("rot_pos13", lambda d: rotate(d, 13)),
    ("rot_pos_minus13", lambda d: rotate(d, -13)),
    ("rot_half", lambda d: rotate(d, len(d) // 2)),
    ("rot128", lambda d: rotate(d, 128)),
    ("byte_add13", lambda d: bytes((b + 13) & 0xFF for b in d)),
    ("byte_sub13", lambda d: bytes((b - 13) & 0xFF for b in d)),
    ("byte_xor13", lambda d: bytes(b ^ 13 for b in d)),
    ("byte_atbash", lambda d: bytes(255 - b for b in d)),
    ("alpha_rot13", alpha_rot13),
    ("rot13_mixed", rot13_mixed),
    ("atbash_mixed", atbash_mixed),
    ("xor_mz_mask", xor_mz_mask),
)

# The declared set for ordered triples: order ops (identity
# included) plus the 12 non-identity rotate/value ops = 25.
OPS = ORDER_OPS + VALUE_OPS[1:]


# --- Assemblies to exactly 32 bytes (seat 102 set) --------------------
def tile32(data):
    assert len(data) >= 1
    return bytes(data[i % len(data)] for i in range(32))


def assemble_first(data):
    return tile32(data)


def assemble_last(data):
    if len(data) >= 32:
        return data[-32:]
    return tile32(data)


def assemble_centre(data):
    if len(data) >= 32:
        start = (len(data) - 32) // 2
        return data[start:start + 32]
    return tile32(data)


def assemble_fractional(data):
    ln = len(data)
    if ln == 1:
        return tile32(data)
    return bytes(data[(i * (ln - 1)) // 31] for i in range(32))


def assemble_dedupe(data):
    seen = set()
    uniq = bytearray()
    for b in data:
        if b not in seen:
            seen.add(b)
            uniq.append(b)
    return tile32(bytes(uniq))


ASSEMBLIES = (
    ("first32", assemble_first),
    ("last32", assemble_last),
    ("centre32", assemble_centre),
    ("fractional_sample", assemble_fractional),
    ("equivalence_dedupe_tile", assemble_dedupe),
)

# Expected generated counts, exact by construction.
EXP_TRIPLE = len(OPS) ** 3
EXP_TYPED_PER_STREAM = len(ORDER_OPS) * len(VALUE_OPS) * len(ASSEMBLIES)
EXP_TYPED = EXP_TYPED_PER_STREAM * len(STREAMS)
EXP_TOTAL = EXP_TRIPLE + EXP_TYPED


def op_controls():
    assert len(ORDER_OPS) == 13
    assert len(VALUE_OPS) == 13
    assert len(OPS) == 25
    assert len(ASSEMBLIES) == 5
    assert len(set(name for name, _fn in OPS)) == 25
    assert EXP_TRIPLE == 15625
    assert EXP_TYPED_PER_STREAM == 845
    assert EXP_TYPED == 6760
    assert EXP_TOTAL == 22385
    by_name = dict(OPS)
    probe = b"abcde"
    assert by_name["reverse"](probe) == b"edcba"
    assert by_name["centre_out"](probe) == b"cbdae"
    assert by_name["outside_in"](probe) == b"aebdc"
    assert by_name["riffle_shuffle"](b"abcd") == b"acbd"
    assert by_name["within3"](b"abcdef") == b"cbafed"
    assert by_name["blocks3"](b"abcdef") == b"defabc"
    assert by_name["evens_odds"](probe) == b"acebd"
    assert by_name["odds_evens"](probe) == b"bdace"
    assert by_name["rot_pos13"](bytes(range(32)))[:3] == bytes([13, 14, 15])
    assert by_name["rot_half"](b"abcd") == b"cdab"
    # rot128 is the identity on a 32-byte stream: a declared
    # degeneracy of the H triple space, counted, not hidden.
    assert by_name["rot128"](H_BODY) == H_BODY
    assert by_name["alpha_rot13"](b"MZaz09") == b"ZMnm09"
    assert by_name["rot13_mixed"](b"AZaz09") == b"NMnm=F"
    assert by_name["atbash_mixed"](b"AZaz") == b"ZAza"
    assert by_name["byte_atbash"](bytes([0, 255])) == bytes([255, 0])
    assert by_name["xor_mz_mask"](b"\x00\x00\x00") == b"MZM"
    assert by_name["byte_add13"](by_name["byte_sub13"](probe)) == probe
    # Every order op is a permutation of its input.
    for _name, fn in ORDER_OPS:
        assert sorted(fn(probe)) == sorted(probe)
        assert sorted(fn(H_BODY)) == sorted(H_BODY)
    print("op_controls_ok=True ops=25 order_ops=13 value_ops=13 "
          "assemblies=5")
    print("CERTIFICATE declared_ops=%s"
          % ",".join(name for name, _fn in OPS))
    print("CERTIFICATE triple_space_H=%d typed_per_stream=%d "
          "typed_streams=%d typed_space=%d total_generated=%d roles=k,d,c"
          % (EXP_TRIPLE, EXP_TYPED_PER_STREAM, len(STREAMS),
             EXP_TYPED, EXP_TOTAL))


STATS = {}
SEEN = set()
HITS = 0
HITS_BY_ROLE = {"k": 0, "d": 0, "c": 0}
MULS = 0
SKIPPED_ZERO = 0
R_POINT = None
Q_POINT = None


def check(family, label, value):
    global HITS, MULS, SKIPPED_ZERO
    gen, uniq, hits = STATS.get(family, (0, 0, 0))
    gen += 1
    value %= N
    if value == 0:
        SKIPPED_ZERO += 1
        STATS[family] = (gen, uniq, hits)
        return
    if value in SEEN:
        STATS[family] = (gen, uniq, hits)
        return
    SEEN.add(value)
    uniq += 1
    MULS += 2
    point = oracle.mul_jac(value)
    is_k = point is not None and (point[0] % N) == R_REAL
    is_d = point is not None and oracle.compress(point) == oracle.TARGET_PUBKEY
    c_point = oracle.mul_jac(value, R_POINT)
    is_c = c_point is not None and c_point == Q_POINT
    for role, flag in (("k", is_k), ("d", is_d), ("c", is_c)):
        if flag:
            hits += 1
            HITS += 1
            HITS_BY_ROLE[role] += 1
            print("HIT family=%s role=%s" % (label, role))
    STATS[family] = (gen, uniq, hits)


def family_triple_h():
    # All ordered triples with repetition from the declared 25-op
    # set, applied left to right to the H body, read big-endian.
    for name1, fn1 in OPS:
        data1 = fn1(H_BODY)
        assert len(data1) == 32
        for name2, fn2 in OPS:
            data2 = fn2(data1)
            assert len(data2) == 32
            for name3, fn3 in OPS:
                data3 = fn3(data2)
                assert len(data3) == 32
                label = "triple_H_body:%s+%s+%s" % (name1, name2, name3)
                check("triple_H_body", label,
                      int.from_bytes(data3, "big"))


def family_typed_streams():
    # Typed triples (order x value x assembly) over every named
    # pipeline surface, read big-endian.
    for stream_name, stream in STREAMS:
        family = "typed_" + stream_name
        for order_name, order_fn in ORDER_OPS:
            ordered = order_fn(stream)
            assert len(ordered) == len(stream)
            for value_name, value_fn in VALUE_OPS:
                valued = value_fn(ordered)
                assert len(valued) == len(stream)
                for assembly_name, assembly_fn in ASSEMBLIES:
                    body = assembly_fn(valued)
                    assert len(body) == 32
                    label = "%s:%s+%s+%s" % (family, order_name,
                                              value_name, assembly_name)
                    check(family, label, int.from_bytes(body, "big"))


def main():
    global R_POINT, Q_POINT
    started = time.time()
    R_POINT, Q_POINT = anchors()
    op_controls()
    family_triple_h()
    family_typed_streams()
    total_gen = 0
    total_uniq = 0
    for family in sorted(STATS):
        gen, uniq, hits = STATS[family]
        total_gen += gen
        total_uniq += uniq
        print("family=%s generated=%d unique=%d hits=%d"
              % (family, gen, uniq, hits))
    assert len(STATS) == 1 + len(STREAMS)
    assert STATS["triple_H_body"][0] == EXP_TRIPLE
    for stream_name, _stream in STREAMS:
        assert STATS["typed_" + stream_name][0] == EXP_TYPED_PER_STREAM
    assert total_gen == EXP_TOTAL
    assert total_uniq <= total_gen
    assert total_uniq == len(SEEN)
    assert MULS == 2 * total_uniq
    print("total_generated=%d total_unique=%d duplicates=%d "
          "skipped_zero=%d oracle_muls=%d hits_k=%d hits_d=%d "
          "hits_c=%d hits=%d elapsed=%.2fs"
          % (total_gen, total_uniq,
             total_gen - total_uniq - SKIPPED_ZERO, SKIPPED_ZERO,
             MULS, HITS_BY_ROLE["k"], HITS_BY_ROLE["d"],
             HITS_BY_ROLE["c"], HITS, time.time() - started))
    if HITS:
        print("HIT")
    else:
        print("hits=0")
        print("CERTIFICATE_RESULT meta_steps_exhausted_declared_op_set")
    return 0


if __name__ == "__main__":
    sys.exit(main())
