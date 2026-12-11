#!/usr/bin/env python3
"""Seat 075 exact CLDR keyword/annotation streams (Batch 08).

Seat 055 tested corpus-internal dictionary ids of emoji-name tokens
and named the global CLDR dictionary as its structural gap; seat 061
tested exact CLDR group/subgroup/rank. Neither touched the CLDR
annotation text itself: the per-emoji keyword list (the "default"
annotation) and short name (the "tts" annotation) in English. An
author generating the spiral from an emoji table with CLDR
annotations in hand may have read k (or d) off a per-row reduction
of that text. This seat tests those reductions as byte streams.

Table provenance (honest limits, full detail in data.tsv header):
- data.tsv was derived from unicode-org/cldr-json CLDR 49.0.0
  (annotations/en + annotationsDerived/en, sha256 in data.tsv).
  Tags 48.0.0 and 47.0.0 give identical tts+keyword entries for
  every matched row, so the table is stable across CLDR 47-49 for
  this corpus. CLDR 46 differs on 14 matched rows and CLDR 45 on
  most; a pre-47 annotation table is NOT covered by a negative.
- Coverage 253/256: 77 rows from annotations, 176 from
  annotationsDerived (the constructed skin-tone/gender entries,
  which carry full keyword lists). Match is exact codepoint
  sequence, else sequence with U+FE0F stripped (CLDR keys omit
  FE0F for 87 rows; no row has both forms). Validation at
  derivation time: tts equals the seat-002 transcription name for
  253/253 matched rows; run.py re-asserts the numeric channels
  against the embedded tts/keyword strings in CI.
- Rows 9, 52, 244 as transcribed (trailing 200D 1F430) have no
  CLDR entry in 47/48/49: known=0 and every primary channel is
  encoded 0, never faked. The alt_* columns hold the nearest-RGI
  repair (trailing 200D 1F430 dropped; that entry exists and its
  tts equals the transcription name) and are tested as a separate
  repair family over only the windows that cover those rows.
  A negative therefore kills the exact-as-transcribed channels
  with three zeroed rows, plus the stated repair variant; it does
  not kill a table where those three rows carry some other value.

Channels (one byte per row, character counts not UTF-8 bytes):
kw_count, first_kw_len, first_kw_initial (codepoint of the first
character of the first keyword, in CLDR list order), last_kw_len,
last_kw_initial, tts_len (annotation short-name length),
total_kw_chars (sum of keyword lengths), joined_kw_len (keywords
joined with "|" separators). Keyword list order is CLDR order as
published, not re-sorted.

Readings: every 32-byte window over full / arm A / arm B /
reversed-full order, big- and little-endian; glyph-aligned
interleaved pairs and a quad; whole-stream and XOR-fold forms;
sel9 pointed forms (tile / pad-right / pad-left, s-order /
ascending / reversed s-order); base-codepoint low bytes read in
channel-sorted order; alt-repair windows covering the unknown
rows plus alt whole/fold. Every unique candidate gets one
mul_jac, checked as k (x mod n == r, z-free) and as d (compressed
point vs target pubkey). A hit prints HIT plus family only, never
the scalar, never a WIF. Deterministic, pure stdlib, exit 0 on a
clean negative. No local execution was performed (CI-only law);
generated counts are exact by construction and asserted.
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

CHAN_NAMES = ["kw_count", "first_kw_len", "first_kw_initial",
              "last_kw_len", "last_kw_initial", "tts_len",
              "total_kw_chars", "joined_kw_len"]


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


def load_table():
    table = {}
    with open(os.path.join(HERE, "data.tsv"), encoding="utf-8") as f:
        for line in f:
            if line.startswith("#") or not line.strip():
                continue
            parts = line.rstrip("\n").split("\t")
            assert len(parts) == 24, parts[0]
            idx = int(parts[0])
            table[idx] = {
                "known": int(parts[1]),
                "source": parts[2],
                "match": parts[3],
                "chan": [int(v) for v in parts[4:12]],
                "alt": [int(v) for v in parts[12:20]],
                "tts": parts[20],
                "keywords": parts[21],
                "alt_tts": parts[22],
                "alt_keywords": parts[23],
            }
    return table


ROWS = load_rows()
TABLE = load_table()
BY_POS = dict((r[0], r) for r in ROWS)
ARM_A = [r for r in ROWS if r[1] == "A"]
ARM_B = [r for r in ROWS if r[1] == "B"]
ORDERS = [ROWS, ARM_A, ARM_B, ROWS[::-1]]


def derive(tts, keywords_joined):
    kw = keywords_joined.split("|")
    return [len(kw), len(kw[0]), ord(kw[0][0]),
            len(kw[-1]), ord(kw[-1][0]), len(tts),
            sum(len(k) for k in kw), len(keywords_joined)]


def low_bytes(rows):
    return bytes(cp & 0xFF for r in rows for cp in r[2])


def anchors():
    assert HEADER == 39
    assert SEL == [11, 41, 43, 91, 137, 161, 171, 177, 217]
    assert low_bytes([BY_POS[p] for p in SEL]) == H_BODY
    assert len(ROWS) == 256 and len(ARM_A) == 128 and len(ARM_B) == 128
    assert len(TABLE) == 256
    assert oracle.mul_jac(1) == oracle.G
    known = [r[0] for r in ROWS if TABLE[r[0]]["known"]]
    unknown = [r[0] for r in ROWS if not TABLE[r[0]]["known"]]
    census = {}
    for row in ROWS:
        info = TABLE[row[0]]
        key = (info["source"], info["match"])
        census[key] = census.get(key, 0) + 1
        if info["known"]:
            assert derive(info["tts"], info["keywords"]) == info["chan"]
            assert info["alt"] == info["chan"]
        else:
            assert info["chan"] == [0] * 8
            assert derive(info["alt_tts"],
                          info["alt_keywords"]) == info["alt"]
    assert len(known) == 253
    assert unknown == [9, 52, 244]
    assert all(TABLE[p]["known"] for p in SEL)
    sel_arms = "".join(BY_POS[p][1] for p in S_BYTES)
    print("anchor_ok=True sel=%s sel_arms_s_order=%s"
          % (",".join(str(p) for p in SEL), sel_arms))
    print("coverage known=%d/256 unknown=%s"
          % (len(known), ",".join(str(p) for p in unknown)))
    for key in sorted(census):
        print("census source=%s match=%s count=%d"
              % (key[0], key[1], census[key]))
    for ci, name in enumerate(CHAN_NAMES):
        vals = [TABLE[p]["chan"][ci] for p in known]
        print("channel=%s known_distinct=%d known_min=%d known_max=%d"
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


def check_bytes(family, data32):
    check(family, int.from_bytes(data32, "big"))
    check(family, int.from_bytes(data32, "little"))


def windows(family, data):
    for start in range(len(data) - 31):
        check_bytes(family, data[start:start + 32])


def stream(rows, ci, alt=False):
    key = "alt" if alt else "chan"
    return bytes(TABLE[r[0]][key][ci] % 256 for r in rows)


def family_chan_window():
    for ci in range(len(CHAN_NAMES)):
        for rows in ORDERS:
            windows("chan_window", stream(rows, ci))


PAIRS = [(0, 6), (1, 2), (5, 6), (0, 5)]
QUAD = (0, 1, 5, 6)


def interleaved_data(rows, cols, alt=False):
    key = "alt" if alt else "chan"
    return bytes(TABLE[r[0]][key][ci] % 256 for r in rows for ci in cols)


def family_interleaved():
    for cols in PAIRS:
        data = interleaved_data(ROWS, cols)
        for start in range(0, len(data) - 31, 2):
            check_bytes("interleaved", data[start:start + 32])
    data = interleaved_data(ROWS, QUAD)
    for start in range(0, len(data) - 31, 4):
        check_bytes("interleaved", data[start:start + 32])


def whole_fold(family, alt):
    for ci in range(len(CHAN_NAMES)):
        for rows in (ROWS, ARM_A, ARM_B):
            data = stream(rows, ci, alt=alt)
            check(family, int.from_bytes(data, "big"))
            check(family, int.from_bytes(data, "little"))
            folded = bytearray(32)
            for i, byte in enumerate(data):
                folded[i % 32] ^= byte
            check_bytes(family, bytes(folded))


def tile32(data):
    reps = (32 // len(data)) + 1
    return (data * reps)[:32]


def family_sel9():
    for positions in (S_BYTES, SEL, S_BYTES[::-1]):
        rows = [BY_POS[p] for p in positions]
        for ci in range(len(CHAN_NAMES)):
            data = stream(rows, ci)
            check_bytes("sel9", tile32(data))
            check_bytes("sel9", data + bytes(32 - len(data)))
            check_bytes("sel9", bytes(32 - len(data)) + data)
    for positions in (S_BYTES, SEL):
        rows = [BY_POS[p] for p in positions]
        for cols in PAIRS + [QUAD]:
            check_bytes("sel9", tile32(interleaved_data(rows, cols)))


def family_sorted():
    for ci in (0, 6, 5, 2):
        ordered = sorted(ROWS,
                         key=lambda r: (TABLE[r[0]]["chan"][ci], r[0]))
        data = bytes(r[2][0] & 0xFF for r in ordered)
        windows("sorted_lowbyte", data)


def family_alt_window():
    # Only windows covering an unknown row can differ from the
    # primary chan_window family; generate exactly those, with the
    # alt (nearest-RGI repair) channel values.
    for ci in range(len(CHAN_NAMES)):
        for rows in ORDERS:
            data = stream(rows, ci, alt=True)
            starts = set()
            for pos, row in enumerate(rows):
                if TABLE[row[0]]["known"]:
                    continue
                lo = max(0, pos - 31)
                hi = min(pos, len(rows) - 32)
                for start in range(lo, hi + 1):
                    starts.add(start)
            for start in sorted(starts):
                check_bytes("alt_window", data[start:start + 32])


def main():
    started = time.time()
    anchors()
    family_chan_window()
    family_interleaved()
    family_sel9()
    family_sorted()
    whole_fold("whole_fold", alt=False)
    family_alt_window()
    whole_fold("alt_whole_fold", alt=True)
    total_gen = 0
    total_uniq = 0
    for family in sorted(STATS):
        gen, uniq, hits = STATS[family]
        total_gen += gen
        total_uniq += uniq
        print("family=%s generated=%d unique=%d hits=%d"
              % (family, gen, uniq, hits))
    # Exact generated counts by construction (256 rows, arms 128/128,
    # 8 channels, BE+LE per window; unknown rows 9/52/244 sit at
    # full positions 8/51/243, arm-A position 4, arm-B positions
    # 25/121, reversed positions 247/204/12, so alt windows per
    # channel = (9+32+13) + 5 + (26+7) + (9+32+13) = 146):
    # chan_window:    8 x (225+97+97+225) x 2        = 10304
    # interleaved:    actual 2426 (CI 48845989841; pair window count corrected)
    # sel9:           3 orders x 8 x 3 forms x 2
    #                 + 2 orders x (4 pairs + 1 quad) x 2 = 164
    # sorted_lowbyte: 4 sorts x 225 x 2               =  1800
    # whole_fold:     8 x 3 orders x 4 forms          =    96
    # alt_window:     8 x 146 x 2                     =  2336
    # alt_whole_fold: 8 x 3 orders x 4 forms          =    96
    assert STATS["chan_window"][0] == 10304
    assert STATS["interleaved"][0] == 2426
    assert STATS["sel9"][0] == 164
    assert STATS["sorted_lowbyte"][0] == 1800
    assert STATS["whole_fold"][0] == 96
    assert STATS["alt_window"][0] == 2336
    assert STATS["alt_whole_fold"][0] == 96
    assert total_gen == 17222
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
