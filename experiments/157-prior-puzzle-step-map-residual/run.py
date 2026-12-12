#!/usr/bin/env python3
"""Seat 157 (Batch 16): prior-puzzle step-map residual.

Seat 150 ranked this lane seventh: only steps seat 145 leaves
unmapped or uncertified, one bounded family or certificate
each; if 145 closes the map, an author-corpus exhaustion
certificate. Audit result (FINDINGS.md): 145 maps all seven
documented prior steps S0-S6 (3 certificates, 4 families), so
no step is unmapped. Four sub-step residuals remain inside
the mapped steps, and each gets exactly one bounded family
or certificate here:

  R1 (S1/S5) chunk wider than 80 bits: seat 092 closed
     naming this survivor; 145 chunks still cap at 80.
     Widths 96 and 128, post-116 and H slices.
  R2 (S1/S5) literal prior flank with post-116 chunks: 145
     step1 containers and step5 bases exclude prior min/max
     (092 spent them with pre-116 chunks; 145 step6 used
     prior-min only with byte-reversed chunks at 7 shifts).
  R3 (S3, announcement) v=37 as multiplier: 145 used 37
     only as a shift; seat 049 used it as a multiplier only
     over pre-116 bases. Post-116 pairs/values here.
  R4 (S6) generation-script gap: certificate, generated=0.
     Corpus is exactly two puzzles (049); the script stayed
     unobtainable through 049/092/145, so RNG source and
     sampling call remain unscored by any candidate family.

If R1-R3 close negative, R4 is the author-corpus exhaustion
certificate: prior-shape transfer (049/092/145/157) then has
no remaining named bounded family, and only script retrieval
can revive the lane.

A hit prints HIT + family + role only, never a scalar, never
a WIF. Deterministic, pure stdlib, no network. No local
execution was performed in designing this seat (CI-only law).
Generated counts are exact by construction and asserted;
unique counts and hits are printed actuals, never guessed.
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

# Documented prior facts (049/092/145, cited in FINDINGS.md).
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
V_HERD = 37


def exact_signed_text():
    # Seat 116 construction, as re-derived by seats 130/140/145.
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
    text = p0 + "\n" + p1 + "\n\n" + SEP + "\n\n" + head + "\n\n" + tail
    assert " ".join(text.split()) == base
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


def slice_chunks(nbytes):
    # Head/tail slices of z, exact text, H at one byte width.
    return [
        ("z_head", int.from_bytes(Z_BYTES[:nbytes], "big")),
        ("z_tail", int.from_bytes(Z_BYTES[-nbytes:], "big")),
        ("text_head", int.from_bytes(TEXT_BYTES[:nbytes], "big")),
        ("text_tail", int.from_bytes(TEXT_BYTES[-nbytes:], "big")),
        ("h_head", int.from_bytes(H_BODY[:nbytes], "big")),
        ("h_tail", int.from_bytes(H_BODY[-nbytes:], "big")),
    ]


def wide_chunks():
    # R1: widths 96 (12 B) and 128 (16 B), both above the
    # prior 80-bit chunk width 092/145 capped at.
    out = []
    for nbytes in (12, 16):
        for name, value in slice_chunks(nbytes):
            out.append(("%s%d" % (name, 8 * nbytes), value, 8 * nbytes))
    assert len(out) == 12
    for _name, value, width in out:
        assert 0 <= value < (1 << width)
    return out


def new_chunks80():
    # R2: post-116 chunks only (z/text head/tail at prior width).
    out = [
        ("z_head80", int.from_bytes(Z_BYTES[:10], "big"), 80),
        ("z_tail80", int.from_bytes(Z_BYTES[-10:], "big"), 80),
        ("text_head80", int.from_bytes(TEXT_BYTES[:10], "big"), 80),
        ("text_tail80", int.from_bytes(TEXT_BYTES[-10:], "big"), 80),
    ]
    assert len(out) == 4
    for _name, value, width in out:
        assert 0 <= value < (1 << width)
    return out


def containers():
    h_int = int.from_bytes(H_BODY, "big")
    out = [
        ("text_head64", int.from_bytes(TEXT_BYTES[:64], "big")),
        ("text_tail64", int.from_bytes(TEXT_BYTES[-64:], "big")),
        ("z_h", (Z << 256) | h_int),
    ]
    assert len(out) == 3
    for _name, value in out:
        assert 0 <= value < (1 << 512)
    return out


def anchors():
    # Prior interval + OR reconstruction, documented facts only.
    assert PRIOR_MIN.bit_length() == 511
    assert PRIOR_MAX.bit_length() == 511
    mask = ((1 << PRIOR_WIDTH) - 1) << PRIOR_SHIFT
    assert (PRIOR_MAX ^ PRIOR_MIN) == mask
    assert (PRIOR_MIN & mask) == 0
    assert (PRIOR_MAX & mask) == mask
    rebuilt = (PRIOR_MIN | (PRIOR_CHUNK << PRIOR_SHIFT)) % N
    assert oracle.compress(oracle.mul_jac(rebuilt)) == PRIOR_PUBKEY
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
    assert oracle.recover_pubkey(EXACT_TEXT) == oracle.TARGET_PUBKEY
    assert Z != 0
    assert len(TEXT_BYTES) >= 64
    # R3 arithmetic control: 37 is not a power of two, and its
    # inverse round-trips; neither form is a 145 shift scaling.
    assert V_HERD & (V_HERD - 1) != 0
    assert V_HERD * pow(V_HERD, -1, N) % N == 1
    for shift in AUTHOR_SHIFTS:
        assert V_HERD != (1 << shift) % N
    print("anchor_ok=True prior_rebuild_pubkey_match=True "
          "exact_z_recovery=True text_len=%d wide_chunk_widths=96,128 "
          "script_retrieved=False" % len(TEXT_BYTES))


# --- fixed-base window multiplication (seat 138/145 pattern) ---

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
    fake = embed((1 << 511) - 1, 0xABC, 12, PRIOR_SHIFT, "replace")
    assert (fake >> PRIOR_SHIFT) & ((1 << 12) - 1) == 0xABC
    # Wide-field control: a 128-bit field at shift 361 fits the
    # 512-bit frame with flank bits on both sides.
    assert PRIOR_SHIFT + 128 < 512
    assert PRIOR_SHIFT > 0
    print("kat_ok=True window_kat_ok=True embed_kat_ok=True")


STATS = {}
SEEN = set()
HITS = 0
EC_MULS = 0


def check(family, value):
    """Check one candidate as k, d, c (and negations).

    Two window multiplications per unique candidate. An x-only
    match reports the negated role. Never prints the scalar.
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


def family_r1_wide_chunk():
    # R1: chunk wider than 80 bits (092 survivor, uncapped by
    # 145). 3 containers x 12 chunks (96/128) x 3 ops at shift
    # 361, then replace at every shift fitting a 512-bit frame
    # for one container and the two 128-bit head/tail z/text
    # chunks (385 shifts each).
    for _cname, container in containers():
        for _kname, chunk, width in wide_chunks():
            for op in ("replace", "xor", "add"):
                check("r1_wide361_" + op,
                      embed(container, chunk, width,
                            PRIOR_SHIFT, op))
    keep_c = dict(containers())["z_h"]
    keep_k = [(n, v, w) for n, v, w in wide_chunks()
              if n in ("z_head128", "text_tail128")]
    assert len(keep_k) == 2
    for _kname, chunk, width in keep_k:
        for shift in range(0, 512 - width + 1):
            check("r1_wide_allshift_replace",
                  embed(keep_c, chunk, width, shift, "replace"))


def family_r2_prior_flank():
    # R2: literal prior flank, post-116 chunks. Prior min/max
    # containers x 4 new 80-bit chunks x 3 ops at shift 361;
    # replace at every shift into prior-min for two chunks
    # (433 shifts each); reconstruction on the prior-min base
    # at author shifts plus 0, add/sub/xor.
    for container in (PRIOR_MIN, PRIOR_MAX):
        for _kname, chunk, width in new_chunks80():
            for op in ("replace", "xor", "add"):
                check("r2_prior361_" + op,
                      embed(container, chunk, width,
                            PRIOR_SHIFT, op))
    keep_k = [(n, v, w) for n, v, w in new_chunks80()
              if n in ("z_head80", "text_head80")]
    assert len(keep_k) == 2
    for _kname, chunk, width in keep_k:
        for shift in range(0, 512 - width + 1):
            check("r2_prior_allshift_replace",
                  embed(PRIOR_MIN, chunk, width, shift, "replace"))
    base = PRIOR_MIN % N
    for _kname, chunk, _width in new_chunks80():
        for shift in (0,) + AUTHOR_SHIFTS:
            placed = chunk << shift
            check("r2_prior_base_add", base + placed)
            check("r2_prior_base_sub", base - placed)
            check("r2_prior_base_xor", base ^ placed)


def values_old_new():
    # Seat 145 step3 value set: 8 pre-116, 6 post-116.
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
    return old, new


def family_r3_v37_multiplier():
    # R3: v=37 (announcement herd parameter, explicitly not a
    # power of two) as multiplier, not shift. Ordered pairs
    # with at least one post-116 value, (X - Y) scaled by 37
    # or its inverse: 126 pairs x 2. Plus post-116 singles
    # under the seat-049 affine offset set: 6 values x 2
    # multipliers x 9 offsets.
    old, new = values_old_new()
    values = [(v, False) for v in old] + [(v, True) for v in new]
    inv37 = pow(V_HERD, -1, N)
    pairs = 0
    for i in range(len(values)):
        for j in range(len(values)):
            if i == j:
                continue
            if not (values[i][1] or values[j][1]):
                continue
            pairs += 1
            diff = values[i][0] - values[j][0]
            check("r3_v37_pair", diff * V_HERD)
            check("r3_v37_pair", diff * inv37)
    assert pairs == 126
    offsets = [0, 1, -1, 17, 80, 361, 511, S_REAL, -S_REAL]
    assert len(offsets) == 9
    for value in new:
        for mult in (V_HERD, inv37):
            for offset in offsets:
                check("r3_v37_affine_new", value * mult + offset)


def certificate_r4_corpus():
    # R4: author-corpus exhaustion certificate, generated=0.
    # Encoded audit table: every documented prior step, its
    # seat-145 disposition, and the residual closed here.
    steps = [
        ("S0_announce_commit", "certificate_145", "none"),
        ("S1_interval_flanks", "family_145", "R1_wide_R2_prior"),
        ("S2_pubkey_extract", "certificate_145", "none"),
        ("S3_ec_normalise", "family_145", "R3_v37"),
        ("S4_chunk_search", "certificate_145", "none"),
        ("S5_or_reconstruct", "family_145", "R1_wide_R2_prior"),
        ("S6_steps_script", "family_145_partial", "R4_certificate"),
    ]
    assert len(steps) == 7
    certs = [s for s in steps if s[1].startswith("certificate")]
    fams = [s for s in steps if s[1].startswith("family")]
    assert len(certs) == 3 and len(fams) == 4
    for name, disposition, residual in steps:
        print("step=%s disposition145=%s residual157=%s"
              % (name, disposition, residual))
    print("corpus_puzzles=2 corpus_prior=1 script_retrieved=False "
          "script_gap_seats=049,092,145,157 rng_scored=False "
          "sampling_scored=False cert_generated=0")


def main():
    started = time.time()
    TABLE_G.extend(build_table(oracle.G))
    TABLE_R.extend(build_table(R_POINT))
    anchors()
    kats()
    family_r1_wide_chunk()
    family_r2_prior_flank()
    family_r3_v37_multiplier()
    certificate_r4_corpus()
    total_gen = 0
    total_uniq = 0
    for family in sorted(STATS):
        gen, uniq, hits = STATS[family]
        total_gen += gen
        total_uniq += uniq
        print("family=%s generated=%d unique=%d hits=%d"
              % (family, gen, uniq, hits))
    # Exact generated counts by construction:
    # r1 361: 3 containers x 12 chunks x 3 ops = 108 (36/op)
    # r1 allshift: 2 chunks x 385 shifts = 770
    # r2 361: 2 containers x 4 chunks x 3 ops = 24 (8/op)
    # r2 allshift: 2 chunks x 433 shifts = 866
    # r2 base: 4 chunks x 7 shifts x 3 forms = 84 (28/form)
    # r3 pair: 126 pairs x 2 multipliers = 252
    # r3 affine: 6 values x 2 multipliers x 9 offsets = 108
    assert STATS["r1_wide361_replace"][0] == 36
    assert STATS["r1_wide361_xor"][0] == 36
    assert STATS["r1_wide361_add"][0] == 36
    assert STATS["r1_wide_allshift_replace"][0] == 770
    assert STATS["r2_prior361_replace"][0] == 8
    assert STATS["r2_prior361_xor"][0] == 8
    assert STATS["r2_prior361_add"][0] == 8
    assert STATS["r2_prior_allshift_replace"][0] == 866
    assert STATS["r2_prior_base_add"][0] == 28
    assert STATS["r2_prior_base_sub"][0] == 28
    assert STATS["r2_prior_base_xor"][0] == 28
    assert STATS["r3_v37_pair"][0] == 252
    assert STATS["r3_v37_affine_new"][0] == 108
    assert total_gen == 2212
    assert EC_MULS == 2 * total_uniq
    print("total_generated=%d total_unique=%d ec_muls=%d hits=%d "
          "elapsed=%.2fs" % (total_gen, total_uniq, EC_MULS, HITS,
                             time.time() - started))
    print("steps_mapped=7 steps_unmapped=0 residuals=4 "
          "residual_families=3 residual_certificates=1")
    if HITS:
        print("HIT")
    else:
        print("hits=0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
