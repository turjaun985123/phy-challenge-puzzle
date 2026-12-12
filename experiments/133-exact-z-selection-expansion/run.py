#!/usr/bin/env python3
"""Seat 133: exact-z selection expansion, gated (Batch 14).

Seat 130 ranked this seat and named the gate: only forms outside
seat 130's grid -- z bytes as offsets from sel9 positions,
z-selected equivalence-class ids, z byte pairs as 16-bit positions
mod 256. Seat 130's own zsel/zalgebra grid (352 generated / 184
unique, ANALYSIS.md Batch 13) is dead and is not re-run here: no
direct z/zrev row selection with a row byte pick, no z algebra
scalar. Every family below changes the selection index, the
output byte, or both, relative to that grid. Close variants are
pre-registered in FINDINGS.md and enumerated in code; nothing
outside the enumerated list is generated.

Exact z is seat 116's construction (joins=1222, trail=0, recid=0),
re-derived and asserted by pubkey recovery before any candidate
is built. Equivalence classes are the seats 005/018/126 keys:
full equivalence (153 classes) and base+gender-neutral (129),
asserted against the transcription.

Families (generated, exact by construction; see FINDINGS.md):
  zoffsel   336  z byte as offset from a cyclic sel9 anchor
  zoffcum   168  cumulative z-offset walk from a sel9 start
  zcid_row   64  z-selected row -> class id / size / rank byte
  zcid_rep  112  z byte mod class-count -> representative row pick
  zcid_direct 16 z byte mod class-count as the byte itself
  zpair16   160  16 non-overlapping z byte pairs -> 16 rows,
                 two bytes per row
  zpair32   280  32 wrap-overlapping z byte pairs -> 32 rows
Total generated 1136. The literal 16-bit mod-256 position is
degenerate (big-endian it is the low byte, little-endian the high
byte; asserted over all 65536 pair values), so the pair families
also carry the pre-registered pair-sensitive folds mod255,
mod257, byte-sum and byte-xor. That degeneracy is stated, not
hidden: the literal form is tested in assemblies seat 130 did
not generate (16 rows x 2 bytes; rotated overlapping selection).

Every unique candidate is checked as k (x(kG) mod n == r), d
(compress(kG) == target) and c (c*R == Q). A hit prints HIT +
family + role only, never the scalar, never a WIF. Deterministic,
pure stdlib, exit 0. No local execution (CI-only law).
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
# Person-equivalence map, identical to seats 005/018/126.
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
    # Seat 116 construction, variant joins=1222 trail=0: single LF
    # after "online", blank lines after "minimal structure.", after
    # the 17-= separator and after "since 2022", no trailing LF.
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
    seat130 = read_text(os.path.join(
        "experiments", "130-synthesis-batch14", "FINDINGS.md"))
    assert HEADER == 39
    assert bytes(S_BYTES).hex() == "5b890b292ba1abd9b1"
    assert all(b % 2 == 1 for b in S_BYTES), "s bytes all odd"
    assert len(set(S_BYTES)) == 9
    assert SEL == [11, 41, 43, 91, 137, 161, 171, 177, 217]
    assert low_bytes([BY_POS[p] for p in SEL]) == H_BODY
    h_point = oracle.decompress(bytes([3]) + H_BODY)
    assert oracle.compress(h_point) == bytes([3]) + H_BODY
    assert 0 not in H_BODY, "H has no zero byte"
    assert oracle.compress(oracle.mul_jac(1)) == bytes.fromhex(
        "0279be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798")
    assert len(ARM_A) == 128 and len(ARM_B) == 128
    assert all(BY_POS[p][1] == "A" for p in SEL), "sel9 all arm A"
    # Arms alternate from position 1, so sel9 arm-A indices are exact.
    assert [r[0] for r in ARM_A] == list(range(1, 257, 2))
    assert [r[0] for r in ARM_B] == list(range(2, 257, 2))
    r_point = oracle.decompress(bytes([2]) + R_REAL.to_bytes(32, "big"))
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
    # Programme state this seat is gated by, exact strings.
    for needle in ("Batch 13 results (CI run 48898206923, green, "
                   "head 646ad8f",
                   "Key hits: 0. Still UNSOLVED.** 91,898 generated",
                   "Meta RETIRED as steps-exhausted (121)",
                   "z-uniqueness certificate (124)",
                   "selection/algebra (130: 352/184)",
                   "Batch 14 ranking in experiments/130 FINDINGS"):
        assert needle in analysis, needle
    for needle in ("133 — Exact-z selection expansion, gated.",
                   "z bytes as offsets from sel9",
                   "z-selected equivalence-class ids, z byte pairs",
                   "as 16-bit positions mod 256"):
        assert needle in seat130, needle
    print("anchor_ok=True sel=%s seat130_grid_dead=352/184 "
          "gate=seat130_named_forms" % ",".join(str(p) for p in SEL))
    return r_point, q_point, z


# --- equivalence classes (seats 005/018/126 definitions) -------------------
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
    # Returns (cid_by_pos, size_by_cid, rank_by_pos, reps_by_cid)
    # where rank is the 0-based occurrence index within the class
    # and reps are the class rows in draw order.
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
    check(family, int.from_bytes(body, "big"))
    check(family, int.from_bytes(body, "little"))


# --- row byte picks (seat 130 set, for continuity of assembly) --------------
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


def emit_rows(family_prefix, selected):
    assert len(selected) == 32
    for pick_name, pick_fn in PICKS:
        body = bytes(pick_fn(r) for r in selected)
        check_body(family_prefix + "_" + pick_name, body)


# --- form A: z bytes as offsets from sel9 positions -------------------------
def signed_byte(b):
    return b - 256 if b >= 128 else b


def offset_position(anchor, b, mode):
    # anchor is a sel9 position (odd, arm A). Full modes wrap over
    # all 256 positions; armA modes wrap inside arm A only, using
    # the exact arm index (anchor - 1) // 2.
    assert anchor in SEL
    assert 0 <= b <= 255
    if mode == "full_fwd":
        return BY_POS[(anchor - 1 + b) % 256 + 1]
    if mode == "full_signed":
        return BY_POS[(anchor - 1 + signed_byte(b)) % 256 + 1]
    if mode == "full_back":
        return BY_POS[(anchor - 1 - b) % 256 + 1]
    arm_idx = (anchor - 1) // 2
    if mode == "armA_fwd":
        return ARM_A[(arm_idx + b) % 128]
    if mode == "armA_signed":
        return ARM_A[(arm_idx + signed_byte(b)) % 128]
    assert mode == "armA_back"
    return ARM_A[(arm_idx - b) % 128]


OFFSET_MODES = ("full_fwd", "full_signed", "full_back",
                "armA_fwd", "armA_signed", "armA_back")


def family_z_offsets(z_bytes):
    # Synthetic controls on known anchors/bytes.
    assert signed_byte(0) == 0
    assert signed_byte(127) == 127
    assert signed_byte(128) == -128
    assert signed_byte(255) == -1
    assert offset_position(11, 0, "full_fwd")[0] == 11
    assert offset_position(11, 1, "full_fwd")[0] == 12
    assert offset_position(217, 40, "full_fwd")[0] == 1
    assert offset_position(11, 255, "full_signed")[0] == 10
    assert offset_position(11, 128, "full_signed")[0] == 139
    assert offset_position(11, 1, "full_back")[0] == 10
    assert offset_position(11, 0, "armA_fwd")[0] == 11
    assert offset_position(11, 1, "armA_fwd")[0] == 13
    assert offset_position(11, 255, "armA_signed")[0] == 9
    assert offset_position(11, 1, "armA_back")[0] == 9
    assert offset_position(217, 128, "armA_fwd")[0] == 217
    print("z_offset_controls_ok=True")
    sources = (("z", z_bytes), ("zrev", z_bytes[::-1]))
    anchor_orders = (("selsorted", SEL), ("selsorder", S_BYTES))
    for src_name, src in sources:
        for anchor_name, anchors_seq in anchor_orders:
            assert sorted(anchors_seq) == SEL
            for mode in OFFSET_MODES:
                # Byte i is offset from anchor i mod 9, cyclically.
                selected = [offset_position(anchors_seq[i % 9], src[i],
                                            mode)
                            for i in range(32)]
                emit_rows("zoffsel_%s_%s_%s" % (src_name, anchor_name,
                                                mode), selected)


def family_z_offset_walk(z_bytes):
    # Close variant: cumulative walk. Position i is the start
    # anchor displaced by the prefix sum of z bytes 0..i (signed
    # prefix sum in the signed mode), wrapping as in form A.
    starts = (("sel11", SEL[0]), ("sel91", S_BYTES[0]))
    assert SEL[0] == 11 and S_BYTES[0] == 91
    walk_modes = ("cum_full_fwd", "cum_full_signed", "cum_armA_fwd")
    # Synthetic control: bytes 1, 2, 3 from anchor 11.
    probe = [11]
    total = 0
    for b in (1, 2, 3):
        total += b
        probe.append((11 - 1 + total) % 256 + 1)
    assert probe == [11, 12, 14, 17]
    sources = (("z", z_bytes), ("zrev", z_bytes[::-1]))
    for src_name, src in sources:
        for start_name, start in starts:
            for mode in walk_modes:
                selected = []
                total = 0
                for b in src:
                    if mode == "cum_full_signed":
                        total += signed_byte(b)
                        pos = (start - 1 + total) % 256 + 1
                        selected.append(BY_POS[pos])
                    elif mode == "cum_full_fwd":
                        total += b
                        pos = (start - 1 + total) % 256 + 1
                        selected.append(BY_POS[pos])
                    else:
                        assert mode == "cum_armA_fwd"
                        total += b
                        selected.append(
                            ARM_A[((start - 1) // 2 + total) % 128])
                emit_rows("zoffcum_%s_%s_%s" % (src_name, start_name,
                                                mode), selected)


# --- form B: z-selected equivalence-class ids --------------------------------
def family_z_class_ids(z_bytes, classes):
    # classes: tuple of (kind_name, count, cid_by_pos, sizes,
    # rank_by_pos, reps). Counts asserted in class_data.
    for kind_name, count, cid_by_pos, sizes, rank_by_pos, reps in classes:
        assert count in (153, 129)
        assert max(sizes.values()) <= 256
        # Representative rows really carry their class id.
        for cid in range(count):
            assert cid_by_pos[reps[cid][0][0]] == cid
            assert cid_by_pos[reps[cid][-1][0]] == cid
    print("z_class_controls_ok=True kinds=full153,base129")
    sources = (("z", z_bytes), ("zrev", z_bytes[::-1]))
    # B1: z byte selects a row (canonical scopes only); the output
    # byte is a class quantity of that row, never a row byte pick
    # from seat 130's set.
    scopes = ("full_plus1", "full_or256")
    encodings = ("cid", "cid_plus1", "class_size", "rank_in_class")
    for src_name, src in sources:
        for scope in scopes:
            if scope == "full_plus1":
                selected = [BY_POS[b + 1] for b in src]
            else:
                selected = [BY_POS[b if b != 0 else 256] for b in src]
            for kind_name, count, cid_by_pos, sizes, rank_by_pos, reps \
                    in classes:
                for enc in encodings:
                    out = []
                    for row in selected:
                        cid = cid_by_pos[row[0]]
                        if enc == "cid":
                            out.append(cid)
                        elif enc == "cid_plus1":
                            out.append(cid + 1)
                        elif enc == "class_size":
                            out.append(sizes[cid])
                        else:
                            assert enc == "rank_in_class"
                            out.append(rank_by_pos[row[0]])
                    assert len(out) == 32
                    assert all(0 <= v <= 255 for v in out)
                    check_body("zcid_row_%s_%s_%s_%s" % (
                        src_name, scope, kind_name, enc), bytes(out))
    # B2: z byte, reduced mod the class count, selects a class;
    # the first or last representative row of that class is picked
    # with the standard row byte picks.
    for src_name, src in sources:
        for kind_name, count, cid_by_pos, sizes, rank_by_pos, reps \
                in classes:
            for rep_name, rep_idx in (("firstrep", 0),
                                      ("lastrep", -1)):
                selected = [reps[b % count][rep_idx] for b in src]
                emit_rows("zcid_rep_%s_%s_%s" % (src_name, kind_name,
                                                 rep_name), selected)
    # B3: the reduced class id itself is the output byte.
    for src_name, src in sources:
        for kind_name, count, cid_by_pos, sizes, rank_by_pos, reps \
                in classes:
            for enc in ("cid", "cid_plus1"):
                if enc == "cid":
                    out = [b % count for b in src]
                else:
                    out = [b % count + 1 for b in src]
                assert all(0 <= v <= 255 for v in out)
                check_body("zcid_direct_%s_%s_%s" % (src_name, kind_name,
                                                     enc), bytes(out))


# --- form C: z byte pairs as 16-bit positions --------------------------------
def pair_position(hi, lo, endian, mode):
    assert 0 <= hi <= 255 and 0 <= lo <= 255
    if endian == "be":
        value = hi * 256 + lo
    else:
        assert endian == "le"
        value = lo * 256 + hi
    if mode == "mod256":
        return BY_POS[value % 256 + 1]
    if mode == "mod255":
        return BY_POS[value % 255 + 1]
    if mode == "mod257":
        pos = value % 257
        return BY_POS[pos if pos != 0 else 256]
    if mode == "bytesum":
        return BY_POS[(hi + lo) % 256 + 1]
    assert mode == "bytexor"
    return BY_POS[(hi ^ lo) + 1]


PAIR_MODES = ("mod256", "mod255", "mod257", "bytesum", "bytexor")


def family_z_pairs(z_bytes):
    # Degeneracy of the literal form, asserted over every pair
    # value: mod 256 keeps only the low byte of the 16-bit value.
    for value in range(65536):
        assert value % 256 == value & 0xFF
    assert pair_position(0x12, 0x34, "be", "mod256")[0] == 0x34 + 1
    assert pair_position(0x12, 0x34, "le", "mod256")[0] == 0x12 + 1
    assert pair_position(1, 0, "be", "mod255")[0] == 2
    assert pair_position(1, 1, "be", "mod257")[0] == 256
    assert pair_position(200, 100, "be", "bytesum")[0] == 45
    assert pair_position(0xFF, 0x0F, "be", "bytexor")[0] == 0xF0 + 1
    print("z_pair_controls_ok=True mod256_degenerate=True")
    sources = (("z", z_bytes), ("zrev", z_bytes[::-1]))
    # C1: 16 non-overlapping pairs select 16 rows; two named pick
    # bytes per row assemble the 32-byte candidate.
    pick_pairs = (("first_last", pick_first, pick_last),
                  ("last_first", pick_last, pick_first),
                  ("first_sum", pick_first, pick_sum),
                  ("sum_xor", pick_sum, pick_xor))
    for src_name, src in sources:
        pairs = [(src[2 * i], src[2 * i + 1]) for i in range(16)]
        assert len(pairs) == 16
        for endian in ("be", "le"):
            for mode in PAIR_MODES:
                selected = [pair_position(hi, lo, endian, mode)
                            for hi, lo in pairs]
                assert len(selected) == 16
                for pair_name, pick_a, pick_b in pick_pairs:
                    out = []
                    for row in selected:
                        out.append(pick_a(row))
                        out.append(pick_b(row))
                    check_body("zpair16_%s_%s_%s_%s" % (
                        src_name, endian, mode, pair_name), bytes(out))
    # C2: 32 wrap-overlapping pairs (byte i, byte i+1 mod 32)
    # select 32 rows; standard row byte picks assemble.
    for src_name, src in sources:
        pairs = [(src[i], src[(i + 1) % 32]) for i in range(32)]
        assert len(pairs) == 32
        for endian in ("be", "le"):
            for mode in PAIR_MODES:
                selected = [pair_position(hi, lo, endian, mode)
                            for hi, lo in pairs]
                emit_rows("zpair32_%s_%s_%s" % (src_name, endian, mode),
                          selected)


def main():
    global R_POINT, Q_POINT
    started = time.time()
    R_POINT, Q_POINT, z = anchors()
    z_bytes = z.to_bytes(32, "big")
    assert len(z_bytes) == 32
    classes = (
        ("full153", 153) + class_data(full_equivalence, 153),
        ("base129", 129) + class_data(base_gender_neutral, 129),
    )
    print("class_counts full153=153 base129=129")
    family_z_offsets(z_bytes)
    family_z_offset_walk(z_bytes)
    family_z_class_ids(z_bytes, classes)
    family_z_pairs(z_bytes)
    total_gen = 0
    total_uniq = 0
    prefix_gen = {}
    for family in sorted(STATS):
        gen, uniq, hits = STATS[family]
        total_gen += gen
        total_uniq += uniq
        prefix = family.split("_")[0] + "_" + family.split("_")[1]
        prefix_gen[prefix] = prefix_gen.get(prefix, 0) + gen
        print("family=%s generated=%d unique=%d hits=%d"
              % (family, gen, uniq, hits))
    # Exact by construction (FINDINGS.md table):
    # zoffsel 2 src x 2 anchors x 6 modes x 7 picks x 2 orders.
    # zoffcum 2 x 2 starts x 3 modes x 7 x 2.
    # zcid_row 2 x 2 scopes x 2 kinds x 4 encodings x 2.
    # zcid_rep 2 x 2 kinds x 2 reps x 7 picks x 2.
    # zcid_direct 2 x 2 kinds x 2 encodings x 2.
    # zpair16 2 x 2 endians x 5 modes x 4 pick-pairs x 2.
    # zpair32 2 x 2 x 5 x 7 picks x 2. Total 1136.
    expected = {"zoffsel_z": 168, "zoffsel_zrev": 168,
                "zoffcum_z": 84, "zoffcum_zrev": 84,
                "zcid_row": 64, "zcid_rep": 112,
                "zcid_direct": 16, "zpair16_z": 80,
                "zpair16_zrev": 80, "zpair32_z": 140,
                "zpair32_zrev": 140}
    assert prefix_gen == expected, prefix_gen
    assert total_gen == 1136
    assert total_uniq <= total_gen
    assert total_uniq < 15000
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
