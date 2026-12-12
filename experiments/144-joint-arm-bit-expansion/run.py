#!/usr/bin/env python3
"""Seat 144: joint arm-bit selector expansion, gated (Batch 15).

Seat 140 named this seat and its gate exactly: only forms outside
seat 140's grid -- H-body and r joint arm-bit scopes, z joint
scopes with class-id picks. Seat 140 tested joint arm-bit z
selection (224 generated / 112 unique, ANALYSIS.md Batch 14) with
the seven row byte picks; that grid is dead and is NOT re-run
here. Seat 133 tested z-selected class ids under the canonical
full_plus1 / full_or256 scopes only; those scopes are not re-run
here either.

Pre-registered grid (FINDINGS.md; nothing outside it is built):

  A/B  joint_{hbody,hbodyrev,r,rrev}_{4 joint scopes}_{7 row
       picks}_{srcorder,sortedpos}, scalar big+little.
       The four joint scopes, seven picks, two orders and two
       byte orders are seat 140's conventions verbatim, applied
       to the two named selector quantities seat 140 did not
       test: the 32-byte H body and the 32-byte big-endian r,
       each also reversed (seat 140's z/zrev convention).
  C    zjointcid_{z,zrev}_{4 joint scopes}_{full153,base129}_
       {cid,cid_plus1,class_size,rank_in_class}_
       {zorder,sortedpos}, scalar big+little.
       Seat 140's z joint scopes with seat 133's class-id picks
       (equivalence classes of seats 005/018/126, class id by
       first appearance in draw order). No row byte pick is
       applied to a z joint selection here.

Explicitly not built: z joint scopes with row picks (140 dead),
H-body/r class-id picks (not named), H-body/r canonical scopes,
any other selector quantity, any other scope/pick/order.

Counts are computed in code from the grid tuple lengths, never
hardcoded from a guess; unique candidates are deduplicated by
scalar across all families and printed. Every unique candidate
is checked as k (x(kG) mod n == r), d (compress(kG) == target)
and c (c*R == Q). A hit prints HIT + family + role only, never
the scalar, never a WIF. Deterministic, pure stdlib, exit 0 on
clean negative. No local execution (CI-only law).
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
TONES = (0x1F3FB, 0x1F3FC, 0x1F3FD, 0x1F3FE, 0x1F3FF)
VS = (0xFE0E, 0xFE0F)
HAIR = (0x1F9B0, 0x1F9B1, 0x1F9B2, 0x1F9B3)
GENDER_SIGNS = (0x2640, 0x2642)
ZWJ = 0x200D
DIRECTION = 0x27A1
SEP = "=" * 17
# Person-equivalence map, identical to seats 005/018/126/133.
PERSON_MAP = {
    0x1F468: 0x1F9D1, 0x1F469: 0x1F9D1,
    0x1F474: 0x1F9D3, 0x1F475: 0x1F9D3,
    0x1F466: 0x1F9D2, 0x1F467: 0x1F9D2,
    0x1F934: 0x1FAC5, 0x1F478: 0x1FAC5,
    0x1F471: 0x1F9D1,
    0x1F9D4: 0x1F9D1,
    0x1F483: 0x1F57A,
    0x1F930: 0x1FAC4, 0x1FAC3: 0x1FAC4,
    0x1F385: 0x1F9D1, 0x1F936: 0x1F9D1,
    0x1F470: 0x1F9D1, 0x1F935: 0x1F9D1,
}


def exact_signed_text():
    # Seat 116 construction, variant joins=1222 trail=0, as
    # re-derived and CI-proven by seats 130/133/140.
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
    assert ("\n\n" + SEP + "\n\n") in text
    assert "online\npayments" in text
    assert "online\n\npayments" not in text
    return text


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


def low_bytes(rows):
    return bytes(cp & 0xFF for r in rows for cp in r[2])


def read_text(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return f.read()


def anchors():
    analysis = read_text("ANALYSIS.md")
    seat140 = read_text(os.path.join(
        "experiments", "140-synthesis-batch15", "FINDINGS.md"))
    assert HEADER == 39
    assert bytes(S_BYTES).hex() == "5b890b292ba1abd9b1"
    assert all(b % 2 == 1 for b in S_BYTES), "s bytes all odd"
    assert len(set(S_BYTES)) == 9
    assert SEL == [11, 41, 43, 91, 137, 161, 171, 177, 217]
    assert low_bytes([BY_POS[p] for p in SEL]) == H_BODY
    assert len(H_BODY) == 32
    assert 0 not in H_BODY, "H has no zero byte"
    h_point = oracle.decompress(bytes([3]) + H_BODY)
    assert oracle.compress(h_point) == bytes([3]) + H_BODY
    assert oracle.compress(oracle.mul_jac(1)) == bytes.fromhex(
        "0279be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798")
    assert len(ARM_A) == 128 and len(ARM_B) == 128
    assert [r[0] for r in ARM_A] == list(range(1, 257, 2))
    assert [r[0] for r in ARM_B] == list(range(2, 257, 2))
    assert all(BY_POS[p][1] == "A" for p in SEL), "sel9 all arm A"
    r_bytes = R_REAL.to_bytes(32, "big")
    assert len(r_bytes) == 32
    assert int.from_bytes(r_bytes, "big") == R_REAL
    r_point = oracle.decompress(bytes([2]) + r_bytes)
    assert r_point[0] == R_REAL
    q_point = oracle.decompress(oracle.TARGET_PUBKEY)
    assert oracle.compress(q_point) == oracle.TARGET_PUBKEY
    # Exact-z recovery via the seat 116 construction (joins=1222).
    text = exact_signed_text()
    assert oracle.recover_pubkey(text) == oracle.TARGET_PUBKEY
    z = oracle.message_z(text)
    assert 0 < z < 2 ** 256
    print("exact_z_recovered=True joins=1222 trail=0 recid=0 "
          "text_len=%d" % len(text))
    # Programme state and the gate, exact strings.
    for needle in ("## Batch 14 results (CI run 48918456867, green, "
                   "head e5e4a6c;",
                   "33,198 generated / 27,058 unique",
                   "exact-z selection expansion (133: 1,136/698",
                   "(140: 224/112)"):
        assert needle in analysis, needle
    for needle in ("144 \u2014 Joint arm-bit selector expansion, "
                   "gated.** Only forms\n"
                   "   outside this seat's grid: H-body and `r` joint "
                   "arm-bit scopes,\n"
                   "   z joint scopes with class-id picks."):
        assert needle in seat140, needle
    print("anchor_ok=True sel=%s batch14_closed=True "
          "gate=seat140_named_forms_only"
          % ",".join(str(p) for p in SEL))
    return r_point, q_point, z, r_bytes


# --- equivalence classes (seats 005/018/126/133 definitions) ---------------
def strip_tone(cps):
    return tuple(c for c in cps if c not in TONES)


def strip_vs(cps):
    return tuple(c for c in cps if c not in VS)


def strip_gender(cps):
    out = []
    for c in cps:
        if c in GENDER_SIGNS:
            if out and out[-1] == ZWJ:
                out.pop()
            continue
        out.append(PERSON_MAP.get(c, c))
    return tuple(out)


def strip_hair(cps):
    out = []
    for c in cps:
        if c in HAIR:
            if out and out[-1] == ZWJ:
                out.pop()
            continue
        out.append(c)
    return tuple(out)


def strip_direction(cps):
    out = []
    for c in cps:
        if c == DIRECTION:
            if out and out[-1] == ZWJ:
                out.pop()
            continue
        out.append(c)
    return tuple(out)


def full_equivalence(cps):
    return strip_direction(strip_hair(strip_gender(
        strip_vs(strip_tone(cps)))))


def base_gender_neutral(cps):
    return (PERSON_MAP.get(cps[0], cps[0]),)


def class_data(norm_fn, expected):
    # Class id by first appearance in draw order over all 256 rows.
    # Returns (cid_by_pos, size_by_cid, rank_by_pos, reps_by_cid).
    ids = {}
    cid_by_pos = {}
    reps = {}
    rank_by_pos = {}
    for row in ROWS:
        norm_key = norm_fn(row[2])
        if norm_key not in ids:
            ids[norm_key] = len(ids)
            reps[ids[norm_key]] = []
        cid = ids[norm_key]
        cid_by_pos[row[0]] = cid
        rank_by_pos[row[0]] = len(reps[cid])
        reps[cid].append(row)
    assert len(ids) == expected, (len(ids), expected)
    assert sorted(ids.values()) == list(range(expected))
    assert sorted(reps.keys()) == list(range(expected))
    sizes = dict((cid, len(reps[cid])) for cid in reps)
    assert sum(sizes.values()) == 256
    # Byte-range proof by arithmetic: every class is non-empty, so
    # the largest class has at most 256 - (expected - 1) rows;
    # cid, cid+1, class_size and rank are therefore all < 256.
    assert max(sizes.values()) <= 256 - (expected - 1)
    assert expected < 256
    for row in ROWS:
        cid = cid_by_pos[row[0]]
        assert 0 <= cid < expected
        assert 0 <= rank_by_pos[row[0]] < sizes[cid]
        assert reps[cid][rank_by_pos[row[0]]] is row
    return cid_by_pos, sizes, rank_by_pos, reps


# --- candidate checking ------------------------------------------------------
STATS = {}
SEEN = set()
HITS = 0
MULS = 0
R_POINT = None
Q_POINT = None


def check(family, value):
    global HITS, MULS
    gen, uniq, hits = STATS.get(family, (0, 0, 0))
    gen += 1
    value %= N
    if value == 0 or value in SEEN:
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
            print("HIT family=%s role=%s" % (family, role))
    STATS[family] = (gen, uniq, hits)


def check_body(family, body):
    assert len(body) == 32
    for byte_order in BYTE_ORDERS:
        check(family, int.from_bytes(body, byte_order))


# --- row byte picks (seat 140 set, verbatim) ---------------------------------
def pick_first(row):
    return row[2][0] & 0xFF


def pick_last(row):
    return row[2][-1] & 0xFF


def pick_second(row):
    return row[2][1] & 0xFF if len(row[2]) > 1 else row[2][0] & 0xFF


def pick_sum(row):
    return sum(cp & 0xFF for cp in row[2]) & 0xFF


def pick_xor(row):
    out = 0
    for cp in row[2]:
        out ^= cp & 0xFF
    return out


def pick_name_len(row):
    return len(row[3]) & 0xFF


def pick_tone(row):
    for cp in row[2]:
        if cp in TONES:
            return cp - 0x1F3FB + 1
    return 0


PICKS = (("first", pick_first), ("last", pick_last),
         ("second", pick_second), ("sum", pick_sum),
         ("xor", pick_xor), ("namelen", pick_name_len),
         ("tone", pick_tone))

SCOPES = ("armbit_hi", "armbit_hi_swap",
          "armbit_parity", "armbit_parity_swap")

ORDER_NAMES = ("srcorder", "sortedpos")
BYTE_ORDERS = ("big", "little")


def joint_scope_row(scope, byte):
    # One byte = arm choice + within-arm index (128 rows per arm).
    # Seat 140 definitions, verbatim.
    assert 0 <= byte <= 255
    if scope == "armbit_hi":
        return ARM_B[byte & 127] if byte >= 128 else ARM_A[byte & 127]
    if scope == "armbit_hi_swap":
        return ARM_A[byte & 127] if byte >= 128 else ARM_B[byte & 127]
    if scope == "armbit_parity":
        return ARM_B[byte // 2] if byte % 2 == 1 else ARM_A[byte // 2]
    assert scope == "armbit_parity_swap"
    # Odd byte -> arm A: the proven s-byte parity structure.
    return ARM_A[byte // 2] if byte % 2 == 1 else ARM_B[byte // 2]


def ordered_rows(selected, order_name):
    assert len(selected) == 32
    if order_name == "srcorder":
        return list(selected)
    assert order_name == "sortedpos"
    return sorted(selected, key=lambda r: r[0])


def controls():
    # Synthetic controls: joint scope mapping at all boundaries,
    # every row pick on a known fake row, tone index.
    assert joint_scope_row("armbit_hi", 0) is ARM_A[0]
    assert joint_scope_row("armbit_hi", 127) is ARM_A[127]
    assert joint_scope_row("armbit_hi", 128) is ARM_B[0]
    assert joint_scope_row("armbit_hi", 255) is ARM_B[127]
    assert joint_scope_row("armbit_hi_swap", 0) is ARM_B[0]
    assert joint_scope_row("armbit_hi_swap", 127) is ARM_B[127]
    assert joint_scope_row("armbit_hi_swap", 128) is ARM_A[0]
    assert joint_scope_row("armbit_hi_swap", 255) is ARM_A[127]
    assert joint_scope_row("armbit_parity", 0) is ARM_A[0]
    assert joint_scope_row("armbit_parity", 1) is ARM_B[0]
    assert joint_scope_row("armbit_parity", 254) is ARM_A[127]
    assert joint_scope_row("armbit_parity", 255) is ARM_B[127]
    assert joint_scope_row("armbit_parity_swap", 0) is ARM_B[0]
    assert joint_scope_row("armbit_parity_swap", 1) is ARM_A[0]
    assert joint_scope_row("armbit_parity_swap", 254) is ARM_B[127]
    assert joint_scope_row("armbit_parity_swap", 255) is ARM_A[127]
    # Every byte value lands in the arm its scope names.
    for byte in range(256):
        assert joint_scope_row("armbit_hi", byte)[1] == (
            "B" if byte >= 128 else "A")
        assert joint_scope_row("armbit_parity_swap", byte)[1] == (
            "A" if byte % 2 == 1 else "B")
    fake = (0, "A", [0x1F600, 0x1F3FD, 0x200D], "abcde")
    assert pick_first(fake) == 0x00
    assert pick_last(fake) == 0x0D
    assert pick_second(fake) == 0xFD
    assert pick_sum(fake) == (0x00 + 0xFD + 0x0D) & 0xFF
    assert pick_xor(fake) == (0x00 ^ 0xFD ^ 0x0D)
    assert pick_name_len(fake) == 5
    assert pick_tone(fake) == 3
    assert pick_tone((0, "A", [0x1F600], "x")) == 0
    assert pick_second((0, "A", [0x1F600], "x")) == 0x00
    print("joint_arm_controls_ok=True scopes=%d picks=%d"
          % (len(SCOPES), len(PICKS)))


def family_h_r_joint(r_bytes):
    # Named forms A/B: H-body and r joint arm-bit scopes.
    sources = (("hbody", H_BODY), ("hbodyrev", H_BODY[::-1]),
               ("r", r_bytes), ("rrev", r_bytes[::-1]))
    for src_name, src in sources:
        assert len(src) == 32
    expected_families = (len(sources) * len(SCOPES) * len(PICKS)
                         * len(ORDER_NAMES))
    expected_generated = expected_families * len(BYTE_ORDERS)
    for src_name, src in sources:
        for scope in SCOPES:
            selected = [joint_scope_row(scope, b) for b in src]
            assert len(selected) == 32
            for order_name in ORDER_NAMES:
                ordered = ordered_rows(selected, order_name)
                for pick_name, pick_fn in PICKS:
                    body = bytes(pick_fn(r) for r in ordered)
                    family = "joint_%s_%s_%s_%s" % (
                        src_name, scope, pick_name, order_name)
                    check_body(family, body)
    print("h_r_joint_expected families=%d generated=%d"
          % (expected_families, expected_generated))
    return expected_families, expected_generated


def class_pick_byte(enc, row, cid_by_pos, sizes, rank_by_pos):
    cid = cid_by_pos[row[0]]
    if enc == "cid":
        value = cid
    elif enc == "cid_plus1":
        value = cid + 1
    elif enc == "class_size":
        value = sizes[cid]
    else:
        assert enc == "rank_in_class"
        value = rank_by_pos[row[0]]
    assert 0 <= value <= 255
    return value


def family_z_joint_class(z, classes):
    # Named form C: z joint scopes with class-id picks.
    z_bytes = z.to_bytes(32, "big")
    assert len(z_bytes) == 32
    sources = (("z", z_bytes), ("zrev", z_bytes[::-1]))
    encodings = ("cid", "cid_plus1", "class_size", "rank_in_class")
    for kind_name, count, cid_by_pos, sizes, rank_by_pos, reps in classes:
        # Representative rows really carry their class id, and the
        # four encodings are byte-valued on every row.
        for cid in range(count):
            assert cid_by_pos[reps[cid][0][0]] == cid
            assert cid_by_pos[reps[cid][-1][0]] == cid
        for row in ROWS:
            for enc in encodings:
                class_pick_byte(enc, row, cid_by_pos, sizes,
                                rank_by_pos)
    print("z_joint_class_controls_ok=True kinds=%s encodings=%d"
          % (",".join(c[0] for c in classes), len(encodings)))
    expected_families = (len(sources) * len(SCOPES) * len(classes)
                         * len(encodings) * len(ORDER_NAMES))
    expected_generated = expected_families * len(BYTE_ORDERS)
    for src_name, src in sources:
        for scope in SCOPES:
            selected = [joint_scope_row(scope, b) for b in src]
            assert len(selected) == 32
            for order_name in ORDER_NAMES:
                # zorder is seat 140's name for source order.
                z_order = "zorder" if order_name == "srcorder" \
                    else order_name
                ordered = ordered_rows(selected, order_name)
                for kind_name, count, cid_by_pos, sizes, \
                        rank_by_pos, reps in classes:
                    for enc in encodings:
                        body = bytes(
                            class_pick_byte(enc, r, cid_by_pos,
                                            sizes, rank_by_pos)
                            for r in ordered)
                        family = "zjointcid_%s_%s_%s_%s_%s" % (
                            src_name, scope, kind_name, enc, z_order)
                        check_body(family, body)
    print("z_joint_class_expected families=%d generated=%d"
          % (expected_families, expected_generated))
    return expected_families, expected_generated


def main():
    global R_POINT, Q_POINT
    started = time.time()
    R_POINT, Q_POINT, z, r_bytes = anchors()
    controls()
    # Each entry: (kind_name, count, cid_by_pos, sizes,
    # rank_by_pos, reps), class_data supplying the last four.
    classes = (("full153", 153) + class_data(full_equivalence, 153),
               ("base129", 129) + class_data(base_gender_neutral, 129))
    fam_a, gen_a = family_h_r_joint(r_bytes)
    fam_c, gen_c = family_z_joint_class(z, classes)
    expected_families = fam_a + fam_c
    expected_generated = gen_a + gen_c
    total_gen = 0
    total_uniq = 0
    for family in sorted(STATS):
        gen, uniq, hits = STATS[family]
        total_gen += gen
        total_uniq += uniq
        print("family=%s generated=%d unique=%d hits=%d"
              % (family, gen, uniq, hits))
    # Counts asserted only against values computed from the grid
    # tuple lengths above; unique is deduplicated and printed,
    # never asserted to a guessed value.
    assert len(STATS) == expected_families, (len(STATS),
                                             expected_families)
    for family in STATS:
        assert family.startswith("joint_") or \
            family.startswith("zjointcid_"), family
        assert STATS[family][0] == len(BYTE_ORDERS), family
    assert total_gen == expected_generated, (total_gen,
                                             expected_generated)
    assert total_uniq <= total_gen
    assert total_uniq == len(SEEN)
    assert MULS == 2 * total_uniq
    print("total_generated=%d total_unique=%d oracle_muls=%d hits=%d "
          "elapsed=%.2fs" % (total_gen, total_uniq, MULS, HITS,
                             time.time() - started))
    if HITS:
        print("HIT")
    else:
        print("hits=0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
