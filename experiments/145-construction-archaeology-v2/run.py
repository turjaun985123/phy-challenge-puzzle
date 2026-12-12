#!/usr/bin/env python3
"""Seat 145 (Batch 15): construction-script archaeology, v2.

Seat 140 ranked this lane fifth: map the published prior-puzzle
solution structure step by step onto Phy artifacts; each step
gets one bounded candidate family (k/d/c oracle) or a written
certificate. Seats 049/092 already spent the generic author
prior (80-bit chunk at shift 361, OR-embed verified against the
prior pubkey, script itself unobtainable). What is new since
092, and what this seat spends, is exact z and the exact signed
text (seat 116, uniqueness seat 124): seat 092 closed naming a
flank built from the signed text as a surviving residual, and
no prior-transfer family has used z or text bytes as flank,
base, chunk, or normalisation value.

Prior solution steps (documented record, cited in FINDINGS.md):
  S0 announce + SHA-256 commitment to solving steps
  S1 publish address + interval (known flanks, unknown chunk)
  S2 expose pubkey in an unconfirmed spend; extract it
  S3 normalise in EC group: subtract minKey point, scale by
     inverse of 2^361
  S4 search the 80-bit chunk (Kangaroo)
  S5 reconstruct: minKey OR (chunk << 361), mod n
  S6 publish solving steps, then the generation script

Phy mapping: S0/S2/S4 are certificates (exact text/z already
recovered; Q/R/H already known points; no interval exists and
the author rejected Kangaroo, so the search step does not
transfer). S1/S3/S5/S6 are bounded families below, restricted
to quantities 049/092 could not use (z, exact text) wherever
the construction allows, so this is not a re-grid.

A hit prints HIT + family + role only, never a scalar, never a
WIF. Deterministic, pure stdlib, no network. No local
execution was performed in designing this seat (CI-only law).
"""
import csv
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
sys.path.insert(0, os.path.join(ROOT, "tools"))
import oracle  # noqa: E402

P, N = oracle.P, oracle.N
HEADER, R_REAL, S_REAL = oracle.decode_signature()
S_BYTES = list(S_REAL.to_bytes(9, "big"))
SEL = sorted(S_BYTES)
H_BODY = bytes.fromhex(
    "1dffd7ff0d400f0afcc3fdcefc0d400"
    "f0da10f3a390f77ff0d400f68fe0d080f")
TARGET_X = int.from_bytes(oracle.TARGET_PUBKEY[1:], "big")
SEP = "=" * 17

# Documented prior facts (FINDINGS.md citations; seat 092 set).
PRIOR_MIN = int(
    "659756abf6c17ca70e0000000000000000000140be6ddd93e441f8d4b4a85653"
    "b20b4cdcc5c748207a0daa16191d07a425d8080c276f9412472e0429e61bc355", 16)
PRIOR_MAX = int(
    "659756abf6c17ca70fffffffffffffffffffff40be6ddd93e441f8d4b4a85653"
    "b20b4cdcc5c748207a0daa16191d07a425d8080c276f9412472e0429e61bc355", 16)
PRIOR_CHUNK = int("2d56cbf370cbeef9e80a", 16)
PRIOR_PUBKEY = bytes.fromhex(
    "03a61fc84b6429f07fc0edf25265ef7a0ced3cd9a0edea85e9f58b50b5d73f66e7")
PRIOR_SHIFT = 361
PRIOR_WIDTH = 80
AUTHOR_SHIFTS = (37, 80, 128, 256, 361, 511)


def exact_signed_text():
    # Seat 116 construction, joins=1222 trail=0, as re-derived
    # and CI-proven by seats 130/140.
    base = oracle.SIGNED_TEXT
    assert base.count("would allow online ") == 1
    i = base.index("would allow online ")
    p0 = base[:i + len("would allow online")]
    rest = base[i + len("would allow online "):]
    assert rest.count("minimal structure. ") == 1
    j = rest.index("minimal structure. ")
    p1 = rest[:j + len("minimal structure.")]
    rest2 = rest[j + len("minimal structure. "):]
    assert rest2.startswith(SEP + " ")
    rest3 = rest2[len(SEP) + 1:]
    assert rest3.count("since 2022 ") == 1
    k = rest3.index("since 2022 ")
    head = rest3[:k + len("since 2022")]
    tail = rest3[k + len("since 2022 "):]
    assert p0.endswith("online") and p1.startswith("payments")
    assert head.startswith("The kTimesG 2026/06/05 Bitcoin")
    assert tail.startswith("looks bad") and tail.endswith("no hashing.")
    text = p0 + "\n" + p1 + "\n\n" + SEP + "\n\n" + head + "\n\n" + tail
    assert " ".join(text.split()) == base
    assert text.count("\n\n") == 3
    assert text.count("\n") == 7
    assert not text.endswith("\n")
    return text


EXACT_TEXT = exact_signed_text()
TEXT_BYTES = EXACT_TEXT.encode()
Z = oracle.message_z(EXACT_TEXT) % N
Z_BYTES = Z.to_bytes(32, "big")


def load_rows():
    path = os.path.join(ROOT, "experiments",
                        "002-emoji-transcription", "transcription.csv")
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            cps = [int(tok, 16) for tok in row["codepoints_hex"].split()]
            rows.append((int(row["index"]), row["arm"].strip(), cps))
    rows.sort(key=lambda r: r[0])
    assert len(rows) == 256
    assert [r[0] for r in rows] == list(range(1, 257))
    return rows


ROWS = load_rows()
BY_POS = dict((r[0], r) for r in ROWS)
ARM_A = [r for r in ROWS if r[1] == "A"]
ARM_B = [r for r in ROWS if r[1] == "B"]


def low_bytes(rows):
    return bytes(cp & 0xFF for r in rows for cp in r[2])


def pack(values, width):
    out = 0
    for v in values:
        assert 0 <= v < (1 << width)
        out = (out << width) | v
    return out, width * len(values)


H_POINT = oracle.decompress(bytes([3]) + H_BODY)
R_POINT = oracle.decompress(bytes([2]) + R_REAL.to_bytes(32, "big"))
Q_POINT = oracle.decompress(oracle.TARGET_PUBKEY)


def chunks():
    pos_asc, w_pos = pack(SEL, 8)
    pos_sorder, _w = pack(S_BYTES, 8)
    idx_asc, w_idx = pack([(p - 1) // 2 for p in SEL], 7)
    idx_sorder, _w2 = pack([(p - 1) // 2 for p in S_BYTES], 7)
    assert (w_pos, w_idx) == (72, 63)
    out = [
        ("s72", S_REAL, 72),
        ("pos8_asc72", pos_asc, 72),
        ("pos8_sorder72", pos_sorder, 72),
        ("idx7_asc63", idx_asc, 63),
        ("idx7_sorder63", idx_sorder, 63),
        ("h_head80", int.from_bytes(H_BODY[:10], "big"), 80),
        ("h_tail80", int.from_bytes(H_BODY[-10:], "big"), 80),
        ("s_shift9_80", S_REAL << 9, 80),
        ("z_head80", int.from_bytes(Z_BYTES[:10], "big"), 80),
        ("z_tail80", int.from_bytes(Z_BYTES[-10:], "big"), 80),
        ("text_head80", int.from_bytes(TEXT_BYTES[:10], "big"), 80),
        ("text_tail80", int.from_bytes(TEXT_BYTES[-10:], "big"), 80),
    ]
    for _name, value, width in out:
        assert 0 < value < (1 << width)
    assert len(out) == 12
    return out


def containers():
    h_int = int.from_bytes(H_BODY, "big")
    mid = len(TEXT_BYTES) // 2
    out = [
        ("text_head64", int.from_bytes(TEXT_BYTES[:64], "big")),
        ("text_tail64", int.from_bytes(TEXT_BYTES[-64:], "big")),
        ("text_mid64",
         int.from_bytes(TEXT_BYTES[mid - 32:mid + 32], "big")),
        ("z_h", (Z << 256) | h_int),
        ("h_z", (h_int << 256) | Z),
        ("z_r", (Z << 256) | R_REAL),
        ("r_z", (R_REAL << 256) | Z),
        ("z_targetx", (Z << 256) | TARGET_X),
        ("targetx_z", (TARGET_X << 256) | Z),
    ]
    for _name, value in out:
        assert 0 < value < (1 << 512)
    assert len(out) == 9
    return out


def anchors():
    # Prior interval + OR reconstruction, documented facts only.
    assert PRIOR_MIN.bit_length() == 511
    assert PRIOR_MAX.bit_length() == 511
    mask = ((1 << PRIOR_WIDTH) - 1) << PRIOR_SHIFT
    assert (PRIOR_MAX ^ PRIOR_MIN) == mask
    assert (PRIOR_MIN & mask) == 0
    assert (PRIOR_MAX & mask) == mask
    assert PRIOR_SHIFT % 8 != 0
    rebuilt = (PRIOR_MIN | (PRIOR_CHUNK << PRIOR_SHIFT)) % N
    assert oracle.compress(oracle.mul_jac(rebuilt)) == PRIOR_PUBKEY
    assert ((PRIOR_MIN | (PRIOR_CHUNK << PRIOR_SHIFT))
            - PRIOR_MIN) >> PRIOR_SHIFT == PRIOR_CHUNK
    # S1 min/max analog arithmetic: for every Phy container and
    # every chunk width, clearing vs filling the 361 field gives
    # a pair differing in exactly that field (interval shape).
    widths = sorted(set(w for _n, _v, w in chunks()))
    assert widths == [63, 72, 80]
    for _name, container in containers():
        for width in widths:
            field = ((1 << width) - 1) << PRIOR_SHIFT
            lo = container & ~field
            hi = lo | field
            assert (hi ^ lo) == field
            assert hi - lo == field
    # Phy anchors.
    assert HEADER == 39
    assert bytes(S_BYTES).hex() == "5b890b292ba1abd9b1"
    assert all(b % 2 == 1 for b in S_BYTES)
    assert len(set(S_BYTES)) == 9
    assert S_REAL.bit_length() == 71
    assert SEL == [11, 41, 43, 91, 137, 161, 171, 177, 217]
    assert all(BY_POS[p][1] == "A" for p in SEL)
    assert len(ARM_A) == 128 and len(ARM_B) == 128
    assert low_bytes([BY_POS[p] for p in SEL]) == H_BODY
    assert 0 not in H_BODY
    # S0 certificate anchor: exact text recovers Q, z known.
    assert oracle.recover_pubkey(EXACT_TEXT) == oracle.TARGET_PUBKEY
    assert Z != 0
    assert len(TEXT_BYTES) >= 128
    # S2 certificate anchors: Q, R, H are known points and the
    # signature identity holds; no extraction step remains.
    assert oracle.compress(H_POINT) == bytes([3]) + H_BODY
    assert R_POINT[0] == R_REAL and R_POINT[1] % 2 == 0
    assert oracle.compress(Q_POINT) == oracle.TARGET_PUBKEY
    lhs = oracle.add(oracle.mul_jac(S_REAL, R_POINT),
                     oracle.mul_jac(N - Z))
    rhs = oracle.mul_jac(R_REAL, Q_POINT)
    assert lhs == rhs
    # S4 certificate arithmetic: the prior chunk space size.
    assert (1 << PRIOR_WIDTH).bit_length() == PRIOR_WIDTH + 1
    print("anchor_ok=True prior_rebuild_pubkey_match=True "
          "cert_s0_exact_z=True cert_s2_points_known=True "
          "cert_s4_no_interval=True script_retrieved=False "
          "text_len=%d" % len(TEXT_BYTES))


# --- fixed-base window multiplication (seat 138 pattern) ---

WINDOW = 5
NWINDOWS = 52
TABLE_G = []
TABLE_R = []


def build_table(point):
    table = []
    base = (point[0], point[1], 1)
    for _w in range(NWINDOWS):
        row = [None] * (1 << WINDOW)
        cur = None
        for d in range(1, 1 << WINDOW):
            cur = oracle._jac_add(cur, base)
            row[d] = cur
        table.append(row)
        for _i in range(WINDOW):
            base = oracle._jac_double(base)
    return table


def window_mul(table, t):
    t %= N
    result = None
    mask = (1 << WINDOW) - 1
    for w in range(NWINDOWS):
        d = (t >> (WINDOW * w)) & mask
        if d:
            result = oracle._jac_add(result, table[w][d])
    return result


def jac_eq_affine(jac, affine):
    if jac is None:
        return False
    x, y, z = jac
    z2 = z * z % P
    return (x % P == affine[0] * z2 % P
            and y % P == affine[1] * z2 % P * z % P)


def jac_x_eq(jac, affine_x):
    if jac is None:
        return False
    x, _y, z = jac
    return x % P == affine_x * (z * z % P) % P


def kats():
    for scalar in (1, 2, 12345, N - 1):
        assert jac_eq_affine(window_mul(TABLE_G, scalar),
                             oracle.mul_jac(scalar, oracle.G))
        assert jac_eq_affine(window_mul(TABLE_R, scalar),
                             oracle.mul_jac(scalar, R_POINT))
    assert jac_eq_affine(window_mul(TABLE_G, 1), oracle.G)
    assert not jac_eq_affine(window_mul(TABLE_G, 2), oracle.G)
    # Embed control on a synthetic container/chunk.
    fake = embed((1 << 511) - 1, 0xABC, 12, PRIOR_SHIFT, "replace")
    assert (fake >> PRIOR_SHIFT) & ((1 << 12) - 1) == 0xABC
    print("kat_ok=True window_kat_ok=True embed_kat_ok=True")


STATS = {}
SEEN = set()
HITS = 0
EC_MULS = 0


def check(family, value):
    """Check one candidate as k, d, c (and negations).

    Two window multiplications per unique candidate: value*G
    decides k (point R) and d (point Q); value*R decides c.
    An x-only match reports the negated role. Never prints
    the scalar.
    """
    global HITS, EC_MULS
    gen, uniq, hits = STATS.get(family, (0, 0, 0))
    gen += 1
    value %= N
    if value == 0 or value in SEEN:
        STATS[family] = (gen, uniq, hits)
        return
    SEEN.add(value)
    uniq += 1
    EC_MULS += 2
    roles = []
    pt_g = window_mul(TABLE_G, value)
    if jac_eq_affine(pt_g, R_POINT):
        roles.append("k")
    elif jac_x_eq(pt_g, R_REAL):
        roles.append("k_negated")
    if jac_eq_affine(pt_g, Q_POINT):
        roles.append("d")
    elif jac_x_eq(pt_g, TARGET_X):
        roles.append("d_negated")
    pt_r = window_mul(TABLE_R, value)
    if jac_eq_affine(pt_r, Q_POINT):
        roles.append("c")
    elif jac_x_eq(pt_r, TARGET_X):
        roles.append("c_negated")
    for role in roles:
        hits += 1
        HITS += 1
        print("HIT family=%s role=%s" % (family, role))
    STATS[family] = (gen, uniq, hits)


def embed(container, chunk, width, shift, op):
    placed = chunk << shift
    if op == "replace":
        return (container & ~(((1 << width) - 1) << shift)) | placed
    if op == "xor":
        return container ^ placed
    return container + placed


def family_step1_flank_embed():
    # S1: known-flank interval analog. Containers are built
    # only from post-116 quantities (exact text slices, z
    # paired with H/r/target-x); chunks include z/text slices.
    # Literal shift 361 with replace/xor/add, then replace at
    # every shift fitting a 512-bit frame for three containers
    # and four chunks (the author-faithful OR form).
    for _cname, container in containers():
        for _kname, chunk, width in chunks():
            for op in ("replace", "xor", "add"):
                check("step1_flank361_" + op,
                      embed(container, chunk, width,
                            PRIOR_SHIFT, op))
    keep_c = ("text_head64", "text_tail64", "z_h")
    keep_k = ("s72", "pos8_asc72", "idx7_asc63", "z_head80")
    chosen_c = [(n, v) for n, v in containers() if n in keep_c]
    chosen_k = [(n, v, w) for n, v, w in chunks() if n in keep_k]
    assert len(chosen_c) == 3 and len(chosen_k) == 4
    for _cname, container in chosen_c:
        for _kname, chunk, width in chosen_k:
            for shift in range(0, 512 - width + 1):
                check("step1_flank_allshift_replace",
                      embed(container, chunk, width, shift,
                            "replace"))


def family_step3_ec_normalise():
    # S3: (X - Y) scaled by 2^shift or its inverse, author
    # shifts. Restricted to ordered pairs where at least one
    # value is post-116 (z, text head/tail, point y-coords);
    # seat 092 ran the old-value pairs. 14 values, 8 old,
    # 6 new: (14*13 - 8*7) = 126 pairs x 6 shifts x 2 forms.
    h_int = int.from_bytes(H_BODY, "big")
    arm_a32 = int.from_bytes(low_bytes(ARM_A)[:32], "big")
    pos_asc, _w = pack(SEL, 8)
    old = [h_int, R_REAL, TARGET_X, arm_a32,
           PRIOR_MIN % N, PRIOR_MAX % N, S_REAL, pos_asc]
    new = [Z,
           int.from_bytes(TEXT_BYTES[:32], "big"),
           int.from_bytes(TEXT_BYTES[-32:], "big"),
           H_POINT[1] % N, R_POINT[1] % N, Q_POINT[1] % N]
    assert len(old) == 8 and len(new) == 6
    values = [(v, False) for v in old] + [(v, True) for v in new]
    pairs = 0
    for i in range(len(values)):
        for j in range(len(values)):
            if i == j:
                continue
            if not (values[i][1] or values[j][1]):
                continue
            pairs += 1
            diff = values[i][0] - values[j][0]
            for shift in AUTHOR_SHIFTS:
                check("step3_ec_normalise",
                      diff * pow(1 << shift, -1, N))
                check("step3_ec_normalise", diff * (1 << shift))
    assert pairs == 126


def family_step5_reconstruct():
    # S5: base (minKey analog) combined with a scaled named
    # chunk, mod n. Bases are post-116 only (z, text slices,
    # H y-coordinate); forms add/subtract/xor at author shifts
    # plus shift 0. 4 bases x 6 chunks x 7 shifts x 3 forms.
    bases = [Z,
             int.from_bytes(TEXT_BYTES[:32], "big"),
             int.from_bytes(TEXT_BYTES[-32:], "big"),
             H_POINT[1] % N]
    assert len(bases) == 4
    keep_k = ("s72", "pos8_asc72", "idx7_asc63",
              "z_head80", "text_head80", "h_head80")
    chosen_k = [(n, v, w) for n, v, w in chunks() if n in keep_k]
    assert len(chosen_k) == 6
    for base in bases:
        for _kname, chunk, _width in chosen_k:
            for shift in (0,) + AUTHOR_SHIFTS:
                placed = chunk << shift
                check("step5_reconstruct_add", base + placed)
                check("step5_reconstruct_sub", base - placed)
                check("step5_reconstruct_xor", base ^ placed)


def family_step6_python_idiom():
    # S6: the generation script is unobtainable (049/092), so
    # script habits stay unscored; the one bounded idiom test
    # is byte order. Little-endian (byte-reversed) chunk
    # packings, replace-embedded at shifts {0, 37, 80, 128,
    # 256, 361, 431}, into prior-min and the two
    # post-116 containers. 6 chunks x 3 containers x 7 shifts.
    def rev_int(data):
        return int.from_bytes(data[::-1], "big")

    pos_asc_bytes = bytes(SEL)
    pos_sorder_bytes = bytes(S_BYTES)
    le_chunks = [
        ("s_rev72", rev_int(bytes(S_BYTES)), 72),
        ("pos_asc_rev72", rev_int(pos_asc_bytes), 72),
        ("pos_sorder_rev72", rev_int(pos_sorder_bytes), 72),
        ("h_head_rev80", rev_int(H_BODY[:10]), 80),
        ("z_head_rev80", rev_int(Z_BYTES[:10]), 80),
        ("text_head_rev80", rev_int(TEXT_BYTES[:10]), 80),
    ]
    for _name, value, width in le_chunks:
        assert 0 < value < (1 << width)
    assert len(le_chunks) == 6
    conts = [PRIOR_MIN]
    for name, value in containers():
        if name in ("z_h", "text_head64"):
            conts.append(value)
    assert len(conts) == 3
    for container in conts:
        for _kname, chunk, width in le_chunks:
            for shift in (0, 37, 80, 128, 256, 361, 431):
                assert shift + width <= 512
                check("step6_le_embed_replace",
                      embed(container, chunk, width, shift,
                            "replace"))


def main():
    started = time.time()
    TABLE_G.extend(build_table(oracle.G))
    TABLE_R.extend(build_table(R_POINT))
    anchors()
    kats()
    family_step1_flank_embed()
    family_step3_ec_normalise()
    family_step5_reconstruct()
    family_step6_python_idiom()
    total_gen = 0
    total_uniq = 0
    for family in sorted(STATS):
        gen, uniq, hits = STATS[family]
        total_gen += gen
        total_uniq += uniq
        print("family=%s generated=%d unique=%d hits=%d"
              % (family, gen, uniq, hits))
    # Exact generated counts by construction:
    # step1 361: 9 containers x 12 chunks x 3 ops = 324 (108/op)
    # step1 allshift: 3 x (441+441+450+433) = 5295
    # step3: 126 pairs x 6 shifts x 2 forms = 1512
    # step5: 4 x 6 x 7 x 3 = 504 (168/form)
    # step6: 6 x 3 x 7 = 126
    assert STATS["step1_flank361_replace"][0] == 108
    assert STATS["step1_flank361_xor"][0] == 108
    assert STATS["step1_flank361_add"][0] == 108
    assert STATS["step1_flank_allshift_replace"][0] == 5295
    assert STATS["step3_ec_normalise"][0] == 1512
    assert STATS["step5_reconstruct_add"][0] == 168
    assert STATS["step5_reconstruct_sub"][0] == 168
    assert STATS["step5_reconstruct_xor"][0] == 168
    assert STATS["step6_le_embed_replace"][0] == 126
    assert total_gen == 7761
    assert EC_MULS == 2 * total_uniq
    print("total_generated=%d total_unique=%d ec_muls=%d hits=%d "
          "elapsed=%.2fs" % (total_gen, total_uniq, EC_MULS, HITS,
                             time.time() - started))
    print("certificates=3 cert_generated=0 steps_mapped=7 "
          "steps_family=4 steps_certificate=3")
    if HITS:
        print("HIT")
    else:
        print("hits=0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
