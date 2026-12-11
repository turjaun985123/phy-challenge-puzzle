#!/usr/bin/env python3
"""Seat 061 exact Age / exact CLDR streams (Batch 07).

Seat 044 tested metadata proxies only (reconstructed version eras,
keyword CLDR groups, within-set rank) and recorded exact-Age and
exact-CLDR channels as untested. This seat supplies real derived
tables and reads them as byte streams.

Table provenance (honest limits):
- CLDR group/subgroup ids, true rank among all 5034 emoji-test data
  lines and among 3773 fully-qualified lines, status and E-version
  tag per sequence: derived in data.tsv from emoji-test.txt
  Version 15.1 (2023-06-05, Unicode Consortium; sha256 in data.tsv).
  251 of 256 transcribed sequences are present there (249
  fully-qualified, 2 unqualified). The other five are post-15.1:
  rows 196 (ballet dancer) and 232 (distorted face) are
  fully-qualified E17.0 in emoji-test.txt Version 17.0
  (2025-08-04); rows 9/52/244 as transcribed (trailing 200D 1F430)
  are not RGI in 17.0, nearest RGI drops that tail. Their
  group/subgroup/E-version are supplemented from 17.0; their ranks
  are unknown and encoded 0, never faked. A negative therefore
  kills the 15.1-table channels (plus supplemented group/age), not
  a hypothetical 16.0/17.0/18.0 rank table, whose ranks shift by
  later insertions. Exact 17.0 ranks for all 256 were not obtainable
  in-seat (11k-line file, no local copy) and are not claimed.
- Age per codepoint: DerivedAge-15.1.0.txt (2023-07-28) values for
  all 178 distinct codepoints except U+1FAEA, supplemented 17.0
  (Emoji 17.0 distorted face, verified in 17.0 emoji-test).
  Age is exact and version-stable: a codepoint's Age never changes
  in later Unicode versions, so the Age channels are exact
  unconditionally, unlike CLDR rank.

Channels (one byte per glyph): age of base codepoint x10 and major,
max age x10 over the sequence, E-version x10, group id, subgroup
id, rank_all lo/hi, rank_fq lo/hi. Plus per-codepoint Age streams
and 2-byte big-endian rank_fq stream. Windows over full order,
arm A, arm B, reversed full (key channels), interleaved tuples,
metadata-sorted low-byte order, whole/fold forms, sel9 exact forms.

Every unique candidate: one mul_jac, checked as k (x mod n == r,
z-free) and as d (compress == target). A hit prints HIT + family
only, never the scalar, never a WIF. Deterministic, pure stdlib,
exit 0 on a clean negative. No local execution was performed
(CI-only law); generated counts are exact by construction.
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

# Age x10 per codepoint, DerivedAge-15.1.0.txt; 1FAEA=170 is the
# 17.0 supplement. 178 distinct codepoints in the transcription.
AGE_X10_TEXT = (
    "1F33E:60 1F373:60 1F37C:60 1F385:60 1F393:60 1F3A4:60 "
    "1F3A8:60 1F3C3:60 1F3CA:60 1F3CB:70 1F3CC:70 1F3EB:60 "
    "1F3ED:60 1F3FB:80 1F3FC:80 1F3FD:80 1F3FE:80 1F3FF:80 "
    "1F430:60 1F441:70 1F442:60 1F443:60 1F446:60 1F448:60 "
    "1F449:60 1F44B:60 1F44C:60 1F44D:60 1F44F:60 1F466:60 "
    "1F468:60 1F469:60 1F46E:60 1F470:60 1F471:60 1F472:60 "
    "1F473:60 1F475:60 1F477:60 1F478:60 1F47C:60 1F47F:60 "
    "1F481:60 1F482:60 1F483:60 1F485:60 1F486:60 1F487:60 "
    "1F497:60 1F49D:60 1F4A1:60 1F4A4:60 1F4AA:60 1F4AD:60 "
    "1F4BB:60 1F4BC:60 1F511:60 1F513:60 1F527:60 1F52C:60 "
    "1F574:70 1F575:70 1F590:70 1F595:70 1F596:70 1F5A4:90 "
    "1F608:60 1F609:60 1F614:60 1F619:61 1F61E:60 1F620:60 "
    "1F628:60 1F62A:60 1F62F:61 1F632:60 1F639:60 1F63A:60 "
    "1F642:70 1F645:60 1F646:60 1F647:60 1F64A:60 1F64B:60 "
    "1F64C:60 1F64D:60 1F64E:60 1F64F:60 1F680:60 1F692:60 "
    "1F6A3:60 1F6B4:60 1F6B5:60 1F6B6:60 1F90C:130 1F90F:120 "
    "1F918:80 1F919:90 1F91B:90 1F91C:90 1F91E:90 1F91F:100 "
    "1F926:90 1F928:100 1F92E:100 1F930:90 1F931:100 1F932:100 "
    "1F933:90 1F934:90 1F935:90 1F937:90 1F974:110 1F977:130 "
    "1F979:140 1F9AF:120 1F9B0:110 1F9B1:110 1F9B2:110 "
    "1F9B3:110 1F9B5:110 1F9B6:110 1F9B8:110 1F9B9:110 "
    "1F9BB:120 1F9BC:120 1F9BD:120 1F9CD:120 1F9CE:120 "
    "1F9CF:120 1F9D1:100 1F9D2:100 1F9D4:100 1F9D6:100 "
    "1F9D7:100 1F9D9:100 1F9DB:100 1F9DC:100 1F9DD:100 "
    "1F9DE:100 1F9DF:100 1F9E9:110 1F9EE:110 1FA70:120 "
    "1FA79:120 1FA99:130 1FAC3:140 1FAC4:140 1FAC5:140 "
    "1FAE1:140 1FAE8:150 1FAEA:170 1FAF1:140 1FAF2:140 "
    "1FAF3:140 1FAF4:140 1FAF5:140 1FAF6:140 1FAF7:150 "
    "1FAF8:150 200D:11 261D:11 2620:11 2639:11 2640:11 "
    "2642:11 2695:41 2696:41 26A0:40 26F9:52 2708:11 "
    "270A:60 270C:11 270D:11 2753:60 2764:11 27A1:11 FE0F:32")
AGE_X10 = {}
for _tok in AGE_X10_TEXT.split():
    _cp, _val = _tok.split(":")
    AGE_X10[int(_cp, 16)] = int(_val)


def load_rows():
    path = os.path.join(ROOT, "experiments",
                        "002-emoji-transcription", "transcription.csv")
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            cps = [int(tok, 16) for tok in row["codepoints_hex"].split()]
            rows.append([int(row["index"]), row["arm"].strip(), cps])
    rows.sort(key=lambda r: r[0])
    return rows


def load_cldr():
    table = {}
    with open(os.path.join(HERE, "data.tsv"), encoding="utf-8") as f:
        for line in f:
            if line.startswith("#") or not line.strip():
                continue
            parts = line.rstrip("\n").split("\t")
            idx = int(parts[0])
            table[idx] = {
                "group": int(parts[1]),
                "subgroup": int(parts[2]),
                "rank_all": int(parts[3]),
                "rank_fq": int(parts[4]),
                "status": parts[5],
                "e_version": parts[6],
                "source": parts[7],
            }
    return table


ROWS = load_rows()
CLDR = load_cldr()
BY_POS = dict((r[0], r) for r in ROWS)
ARM_A = [r for r in ROWS if r[1] == "A"]
ARM_B = [r for r in ROWS if r[1] == "B"]
AGE_MISSING = [0]


def age_x10(cp):
    if cp in AGE_X10:
        return AGE_X10[cp]
    AGE_MISSING[0] += 1
    return 255


def e_version_x10(row):
    text = CLDR.get(row[0], {}).get("e_version", "")
    if "." not in text:
        return 0
    major, minor = text.split(".")
    return int(major) * 10 + int(minor)


def channels(row):
    info = CLDR.get(row[0], {})
    rank_all = info.get("rank_all", 0)
    rank_fq = info.get("rank_fq", 0)
    base_age = age_x10(row[2][0])
    return {
        "age_base_x10": base_age,
        "age_base_major": base_age // 10,
        "age_max_x10": max(age_x10(cp) for cp in row[2]),
        "e_version_x10": e_version_x10(row),
        "group_id": info.get("group", 255),
        "subgroup_id": info.get("subgroup", 255),
        "rank_all_lo": rank_all & 0xFF,
        "rank_all_hi": (rank_all >> 8) & 0xFF,
        "rank_fq_lo": rank_fq & 0xFF,
        "rank_fq_hi": (rank_fq >> 8) & 0xFF,
    }


CHAN_NAMES = ["age_base_x10", "age_base_major", "age_max_x10",
              "e_version_x10", "group_id", "subgroup_id",
              "rank_all_lo", "rank_all_hi",
              "rank_fq_lo", "rank_fq_hi"]
CHAN = dict((r[0], channels(r)) for r in ROWS)


def stream(rows, name):
    return bytes(CHAN[r[0]][name] % 256 for r in rows)


def low_bytes(rows):
    return bytes(cp & 0xFF for r in rows for cp in r[2])


def anchors():
    assert HEADER == 39
    assert SEL == [11, 41, 43, 91, 137, 161, 171, 177, 217]
    assert low_bytes([BY_POS[p] for p in SEL]) == H_BODY
    print("anchor_ok=True sel=%s" % ",".join(str(p) for p in SEL))
    census = {}
    for row in ROWS:
        info = CLDR.get(row[0], {})
        key = (info.get("status", "absent"), info.get("source", "absent"))
        census[key] = census.get(key, 0) + 1
    print("rows=%d arm_a=%d arm_b=%d cldr_rows=%d age_table=%d "
          "age_missing_lookups=%d"
          % (len(ROWS), len(ARM_A), len(ARM_B), len(CLDR),
             len(AGE_X10), AGE_MISSING[0]))
    for key in sorted(census):
        print("census status=%s source=%s count=%d"
              % (key[0], key[1], census[key]))
    for name in CHAN_NAMES:
        vals = [CHAN[r[0]][name] for r in ROWS]
        print("channel=%s distinct=%d min=%d max=%d"
              % (name, len(set(vals)), min(vals), max(vals)))


STATS = {}
SEEN = set()
HITS = 0
MULS = 0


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
    MULS += 1
    point = oracle.mul_jac(value)
    is_k = (point[0] % N) == R_REAL
    is_d = oracle.compress(point) == oracle.TARGET_PUBKEY
    if is_k or is_d:
        hits += 1
        HITS += 1
        print("HIT family=%s as_k=%s as_d=%s" % (family, is_k, is_d))
    STATS[family] = (gen, uniq, hits)


def windows(family, data):
    for start in range(len(data) - 31):
        check(family, int.from_bytes(data[start:start + 32], "big"))


def tiled(data):
    if not data:
        return 0
    reps = (32 // len(data)) + 1
    return int.from_bytes((data * reps)[:32], "big")


def family_chan_window():
    for name in CHAN_NAMES:
        windows("chan_window", stream(ROWS, name))
        windows("chan_window", stream(ARM_A, name))
        windows("chan_window", stream(ARM_B, name))
    for name in ("age_base_x10", "e_version_x10",
                 "rank_fq_lo", "rank_fq_hi"):
        windows("chan_window_rev", stream(ROWS[::-1], name))


PAIRS = [("group_id", "subgroup_id"),
         ("rank_fq_hi", "rank_fq_lo"),
         ("rank_all_hi", "rank_all_lo"),
         ("age_base_x10", "e_version_x10")]


def family_interleaved():
    for first, second in PAIRS:
        data = bytes(v for r in ROWS
                     for v in (CHAN[r[0]][first] % 256,
                               CHAN[r[0]][second] % 256))
        for start in range(0, len(data) - 31, 2):
            check("interleaved", int.from_bytes(data[start:start + 32],
                                                "big"))
    quad = ("group_id", "subgroup_id", "rank_fq_hi", "rank_fq_lo")
    data = bytes(CHAN[r[0]][name] % 256 for r in ROWS for name in quad)
    for start in range(0, len(data) - 31, 4):
        check("interleaved", int.from_bytes(data[start:start + 32],
                                            "big"))


def family_sorted():
    def rank_key(name):
        def key(row):
            rank = CLDR.get(row[0], {}).get(name, 0)
            return (rank == 0, rank, row[0])
        return key

    sorts = [
        sorted(ROWS, key=lambda r: (CHAN[r[0]]["age_base_x10"], r[0])),
        sorted(ROWS, key=lambda r: (CHAN[r[0]]["e_version_x10"], r[0])),
        sorted(ROWS, key=rank_key("rank_fq")),
        sorted(ROWS, key=rank_key("rank_all")),
        sorted(ROWS, key=lambda r: (CHAN[r[0]]["group_id"],
                                    CHAN[r[0]]["subgroup_id"],
                                    CLDR.get(r[0], {}).get("rank_fq", 0),
                                    r[0])),
    ]
    for ordered in sorts:
        data = bytes(r[2][0] & 0xFF for r in ordered)
        windows("sorted_lowbyte", data)


def family_whole_fold():
    for name in CHAN_NAMES:
        for rows in (ROWS, ARM_A, ARM_B):
            data = stream(rows, name)
            check("whole_fold", int.from_bytes(data, "big"))
            folded = bytearray(32)
            for i, byte in enumerate(data):
                folded[i % 32] ^= byte
            check("whole_fold", int.from_bytes(bytes(folded), "big"))


def family_sel9():
    for positions in (SEL, S_BYTES):
        rows = [BY_POS[p] for p in positions]
        for name in CHAN_NAMES:
            check("sel9", tiled(stream(rows, name)))
        for first, second in PAIRS:
            data = bytes(v for r in rows
                         for v in (CHAN[r[0]][first] % 256,
                                   CHAN[r[0]][second] % 256))
            check("sel9", tiled(data))
        quad = ("group_id", "subgroup_id", "rank_fq_hi", "rank_fq_lo")
        data = bytes(CHAN[r[0]][name] % 256 for r in rows for name in quad)
        check("sel9", tiled(data))


def family_percp_age():
    def percp(rows, major_only):
        vals = []
        for r in rows:
            for cp in r[2]:
                val = age_x10(cp)
                vals.append(val // 10 if major_only else val)
        return bytes(v % 256 for v in vals)

    windows("percp_age", percp(ROWS, False))
    windows("percp_age", percp(ARM_A, False))
    windows("percp_age", percp(ARM_B, False))
    windows("percp_age", percp(ROWS, True))
    for positions in (SEL, S_BYTES):
        rows = [BY_POS[p] for p in positions]
        check("percp_age", tiled(percp(rows, False)))
        check("percp_age", tiled(percp(rows, True)))


def family_rank16():
    def rank_bytes(rows):
        out = bytearray()
        for r in rows:
            rank = CLDR.get(r[0], {}).get("rank_fq", 0)
            out.append((rank >> 8) & 0xFF)
            out.append(rank & 0xFF)
        return bytes(out)

    windows("rank16_window", rank_bytes(ROWS))
    windows("rank16_window", rank_bytes(ARM_A))
    windows("rank16_window", rank_bytes(ARM_B))


def main():
    started = time.time()
    anchors()
    family_chan_window()
    family_interleaved()
    family_sorted()
    family_whole_fold()
    family_sel9()
    family_percp_age()
    family_rank16()
    total_gen = 0
    total_uniq = 0
    for family in sorted(STATS):
        gen, uniq, hits = STATS[family]
        total_gen += gen
        total_uniq += uniq
        print("family=%s generated=%d unique=%d hits=%d"
              % (family, gen, uniq, hits))
    # Exact generated counts by construction (256 rows, arms 128/128,
    # 815 codepoints full / 416 arm A / 399 arm B in transcription):
    # chan_window:     10 channels x (225 + 97 + 97)       = 4190
    # chan_window_rev: 4 channels x 225                    =  900
    # interleaved:     4 pairs x 241 + 1 quad x 249        = 1213
    # sorted_lowbyte:  5 sorts x 225                       = 1125
    # whole_fold:      10 channels x 3 orders x 2          =   60
    # sel9:            2 orders x (10 + 4 + 1)             =   30
    # percp_age:       (784 + 385 + 368) + 784 + 4         = 2325
    # rank16_window:   481 + 225 + 225                     =  931
    assert STATS["chan_window"][0] == 4190
    assert STATS["chan_window_rev"][0] == 900
    assert STATS["interleaved"][0] == 1213
    assert STATS["sorted_lowbyte"][0] == 1125
    assert STATS["whole_fold"][0] == 60
    assert STATS["sel9"][0] == 30
    assert STATS["percp_age"][0] == 2325
    assert STATS["rank16_window"][0] == 931
    assert total_gen == 10774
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
