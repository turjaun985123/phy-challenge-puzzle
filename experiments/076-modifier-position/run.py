#!/usr/bin/env python3
"""Seat 076 modifier position / component streams (Batch 08).

Hypothesis: where each modifier sits inside its emoji sequence, and
what the sequence's components are, forms per-row byte streams whose
32-byte windows (or whole-stream exact scalars) contain k or d.
Seat 052 read presence bits only (has tone / ZWJ / VS16 / gender /
facing) and that lane is dead; position index and component identity
were never read as data (seat 070 ranking, item 6).

Encodings, one byte per row, 17 total:
- For each modifier class (skin tone U+1F3FB..U+1F3FF, ZWJ U+200D,
  gender U+2640/U+2642, VS16 U+FE0F, facing U+27A1): first-occurrence
  position index under two absent encodings -- (position+1, absent=0)
  and (position 0-based, absent=255). 10 streams.
- Component structure, components = ZWJ-separated segments:
  segment count, codepoint count, second-segment head low byte
  (0 if single segment), second-codepoint low byte (0 if length 1),
  last-segment head low byte, last-codepoint low byte, and a
  component-length pattern byte (segment lengths capped at 3, two
  bits each, first four segments). 7 streams.

Streams: full 256, arm A 128, arm B 128, reversed full 256 (row
order reversed, bytes unchanged). Every 32-byte window as BE and LE
scalars, plus each whole stream as an exact BE and LE scalar mod n.
Per encoding: (225+97+97+225) windows x 2 endian + 4 streams x 2
endian exact = 1296 generated; 17 encodings = 22032 generated,
unique <= 22032 < 25000 after global dedup.

Every unique candidate: one mul_jac, checked as k (x mod n == r,
z-free) and as d (compress == target). A hit prints HIT + family
only, never the scalar, never a WIF. Deterministic, pure stdlib,
exit 0 on a clean negative. No local execution was performed
(CI-only law); generated counts are exact by construction, census,
unique and hits are printed by CI.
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

TONE_LO, TONE_HI = 0x1F3FB, 0x1F3FF
ZWJ, VS16, FACING = 0x200D, 0xFE0F, 0x27A1
GENDER = (0x2640, 0x2642)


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
    assert all(len(r[2]) >= 1 for r in rows)
    return rows


ROWS = load_rows()
BY_POS = dict((r[0], r) for r in ROWS)
ARM_A = [r for r in ROWS if r[1] == "A"]
ARM_B = [r for r in ROWS if r[1] == "B"]
SEL_ROWS = [BY_POS[p] for p in SEL]


def is_tone(cp):
    return TONE_LO <= cp <= TONE_HI


def is_zwj(cp):
    return cp == ZWJ


def is_gender(cp):
    return cp in GENDER


def is_vs16(cp):
    return cp == VS16


def is_facing(cp):
    return cp == FACING


CLASSES = [("tone", is_tone), ("zwj", is_zwj), ("gender", is_gender),
           ("vs16", is_vs16), ("facing", is_facing)]


def first_pos(cps, pred):
    for i, cp in enumerate(cps):
        if pred(cp):
            return i
    return None


def segments(cps):
    # ZWJ-separated components; ZWJ itself belongs to no segment.
    out = [[]]
    for cp in cps:
        if cp == ZWJ:
            out.append([])
        else:
            out[-1].append(cp)
    return out


def make_pos_fn(pred, plus_one):
    def fn(row):
        pos = first_pos(row[2], pred)
        if plus_one:
            return 0 if pos is None else pos + 1
        return 255 if pos is None else pos
    return fn


def segment_count(row):
    return len(segments(row[2]))


def codepoint_count(row):
    return len(row[2])


def second_segment_low(row):
    segs = segments(row[2])
    if len(segs) < 2 or len(segs[1]) == 0:
        return 0
    return segs[1][0] & 0xFF


def second_codepoint_low(row):
    if len(row[2]) < 2:
        return 0
    return row[2][1] & 0xFF


def last_segment_low(row):
    segs = segments(row[2])
    if len(segs[-1]) == 0:
        return 0
    return segs[-1][0] & 0xFF


def last_codepoint_low(row):
    return row[2][-1] & 0xFF


def length_pattern(row):
    # Segment lengths capped at 3, two bits each, first four
    # segments; census prints rows with more segments / longer
    # segments so any truncation is visible in CI output.
    byte = 0
    for i, seg in enumerate(segments(row[2])[:4]):
        byte |= min(len(seg), 3) << (2 * i)
    return byte


ENCODINGS = []
for cls_name, pred in CLASSES:
    ENCODINGS.append((cls_name + "_pos_plus1_absent0",
                      make_pos_fn(pred, True)))
    ENCODINGS.append((cls_name + "_pos0_absent255",
                      make_pos_fn(pred, False)))
ENCODINGS += [
    ("segment_count", segment_count),
    ("codepoint_count", codepoint_count),
    ("second_segment_low", second_segment_low),
    ("second_codepoint_low", second_codepoint_low),
    ("last_segment_low", last_segment_low),
    ("last_codepoint_low", last_codepoint_low),
    ("length_pattern", length_pattern),
]


def stream(rows, byte_fn):
    return bytes(byte_fn(r) for r in rows)


def low_bytes(rows):
    return bytes(cp & 0xFF for r in rows for cp in r[2])


def on_curve_body(body):
    if len(body) != 32:
        return False
    x = int.from_bytes(body, "big")
    if x >= P:
        return False
    y2 = (pow(x, 3, P) + 7) % P
    y = pow(y2, (P + 1) // 4, P)
    return (y * y) % P == y2


def hist_text(hist):
    return ",".join("%d:%d" % (k, hist[k]) for k in sorted(hist))


def census():
    for cls_name, pred in CLASSES:
        present = 0
        multiple = 0
        hist = {}
        for row in ROWS:
            hits_at = [i for i, cp in enumerate(row[2]) if pred(cp)]
            if hits_at:
                present += 1
                hist[hits_at[0]] = hist.get(hits_at[0], 0) + 1
                if len(hits_at) > 1:
                    multiple += 1
        # Presence of every class is proven (seat 052 census, CI);
        # a constant class would make its position stream degenerate.
        assert 0 < present < 256, cls_name
        print("census class=%s present=%d absent=%d multiple=%d "
              "first_pos_hist=%s"
              % (cls_name, present, 256 - present, multiple,
                 hist_text(hist)))
    seg_hist = {}
    cp_hist = {}
    max_seg_len = 0
    over_four = 0
    long_seg = 0
    single_seg = 0
    len_one = 0
    for row in ROWS:
        segs = segments(row[2])
        seg_hist[len(segs)] = seg_hist.get(len(segs), 0) + 1
        cp_hist[len(row[2])] = cp_hist.get(len(row[2]), 0) + 1
        if len(segs) > 4:
            over_four += 1
        if len(segs) == 1:
            single_seg += 1
        if len(row[2]) == 1:
            len_one += 1
        for seg in segs:
            if len(seg) > max_seg_len:
                max_seg_len = len(seg)
            if len(seg) > 3:
                long_seg += 1
    print("census segment_count_hist=%s codepoint_count_hist=%s "
          "max_segment_len=%d rows_over_4_segments=%d "
          "segments_over_len3=%d single_segment_rows=%d "
          "len1_rows=%d"
          % (hist_text(seg_hist), hist_text(cp_hist), max_seg_len,
             over_four, long_seg, single_seg, len_one))
    for name, fn in ENCODINGS:
        values = [fn(r) for r in ROWS]
        assert all(0 <= v <= 255 for v in values), name
        print("census encoding=%s distinct=%d min=%d max=%d zeros=%d"
              % (name, len(set(values)), min(values), max(values),
                 values.count(0)))


def anchors():
    assert HEADER == 39
    assert SEL == [11, 41, 43, 91, 137, 161, 171, 177, 217]
    assert all(b % 2 == 1 for b in S_BYTES)
    assert len(set(S_BYTES)) == 9
    assert low_bytes(SEL_ROWS) == H_BODY, "sel9 body anchor"
    assert on_curve_body(H_BODY), "H on curve anchor"
    assert oracle.compress(oracle.mul_jac(1)) == bytes.fromhex(
        "0279be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798")
    assert len(ARM_A) == 128 and len(ARM_B) == 128
    assert all(BY_POS[p][1] == "A" for p in SEL)
    assert len(ENCODINGS) == 17
    print("anchor_ok=True sel=%s" % ",".join(str(p) for p in SEL))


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


def run_families():
    groups = [("full", ROWS), ("armA", ARM_A), ("armB", ARM_B),
              ("revfull", list(reversed(ROWS)))]
    assert [len(g[1]) for g in groups] == [256, 128, 128, 256]
    for name, fn in ENCODINGS:
        for group_name, rows in groups:
            data = stream(rows, fn)
            assert len(data) == len(rows)
            # Whole-stream exact scalar, both endians.
            check(name + ":exact", int.from_bytes(data, "big"))
            check(name + ":exact", int.from_bytes(data, "little"))
            # Every 32-byte window, both endians.
            for start in range(len(data) - 31):
                window = data[start:start + 32]
                check(name + ":window",
                      int.from_bytes(window, "big"))
                check(name + ":window",
                      int.from_bytes(window, "little"))


def main():
    started = time.time()
    anchors()
    census()
    run_families()
    total_gen = 0
    total_uniq = 0
    for family in sorted(STATS):
        gen, uniq, hits = STATS[family]
        total_gen += gen
        total_uniq += uniq
        print("family=%s generated=%d unique=%d hits=%d"
              % (family, gen, uniq, hits))
    # Exact generated counts by construction, per encoding:
    # windows (225 full + 97 armA + 97 armB + 225 revfull) x 2 = 1288
    # exact   4 streams x 2 endian                             =    8
    # 17 encodings x 1296                                      = 22032
    for name, fn in ENCODINGS:
        assert STATS[name + ":window"][0] == 1288, name
        assert STATS[name + ":exact"][0] == 8, name
    assert total_gen == 22032
    assert MULS == total_uniq <= total_gen < 25000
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
