#!/usr/bin/env python3
"""Seat 108 (Batch 11): ZWJ segment-head/tail concatenated streams.

Hypothesis: k (or d, or the c = d/k ratio) is assembled from the
identity of the head and/or tail codepoint of every ZWJ segment
of the 256 transcribed emoji, flattened across rows -- head low
bytes, tail low bytes, head/tail interleavings, per-row segment
count prefixed/suffixed to those bytes, head/tail mid bytes and
head/tail UTF-8 bytes, concatenated in draw order (full set, each
arm, sel9, complement; ascending, reversed, and sel9 in s-byte
order) and read as 32-byte windows BE/LE or as a whole-stream
integer BE/LE. One assembly + one check, no hashing, consistent
with the ~4 ms claim.

Distinct from seat 097 (segment lengths, dead): 097 read only
segment *lengths* / UTF-8 lengths / modifier counts -- identity
blind, so two segments of equal length were indistinguishable.
Here segment length is never read except as the per-row segment
count in count-prefixed/suffixed forms; the data is which
codepoint heads and which tails each segment. Distinct from
seat 076 (modifier position / component, dead): 076 read one
byte per row -- second-segment head, last-segment head, second /
last codepoint -- so middle segments and every segment tail
were invisible. Here *every* segment contributes its head and
its tail to a flattened stream whose length is the total
segment count, not the row count.

Construction (exact counts asserted below):
  subsets   full256, armA, armB, sel9, complement247      (5)
  orders    draw asc, draw desc                           (2)
  streams   16 concatenated byte streams (below)
  packings  6 per stream: first-32 cyclic window BE/LE,
            last-32 cyclic window BE/LE, whole-stream
            integer BE/LE (mod n)
  main      5 x 2 x 16 x 6 = 960
  s_order   sel9 in s-byte order and reverse x 16 x 6 = 192
  windows   full/A/B x asc/desc x 6 streams (head low, tail
            low, head-tail, tail-head, count+head,
            count+tail) x 192 cyclic starts x 32-byte
            window BE/LE = 13824
  total generated = 14976, unique <= generated after global
  dedupe by scalar value (cap ~20k respected by construction).
  Each unique scalar is checked in three roles: k iff
  x(scalar*G) mod n == r, d iff compress(scalar*G) == target
  pubkey (one mul_jac serves both), c = d/k iff scalar*R == Q
  with R the header-39 (recid 0) signature point and Q the
  target point (second mul_jac). A hit prints HIT + family +
  role only, never the scalar. Deterministic, pure stdlib, no
  hashing, no network, exit 0 on a clean negative and on a hit.
  No local execution was performed; CI is the judge.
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

ZWJ = 0x200D


def load_rows():
    path = os.path.join(ROOT, "experiments",
                        "002-emoji-transcription", "transcription.csv")
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        # Read the header: the codepoints column is codepoints_hex.
        assert reader.fieldnames is not None
        assert "index" in reader.fieldnames
        assert "arm" in reader.fieldnames
        assert "codepoints_hex" in reader.fieldnames
        for row in reader:
            cps = [int(tok, 16)
                   for tok in row["codepoints_hex"].split()]
            rows.append((int(row["index"]), row["arm"].strip(), cps))
    rows.sort(key=lambda r: r[0])
    return rows


ROWS = load_rows()
BY_POS = dict((r[0], r) for r in ROWS)
ARM_A = [r for r in ROWS if r[1] == "A"]
ARM_B = [r for r in ROWS if r[1] == "B"]
SEL_ROWS = [BY_POS[p] for p in SEL]
COMPLEMENT = [r for r in ROWS if r[0] not in set(SEL)]
SUBSETS = [ROWS, ARM_A, ARM_B, SEL_ROWS, COMPLEMENT]


def segments(cps):
    # ZWJ-separated segments; the ZWJ itself belongs to no segment.
    # Leading/trailing/double ZWJ would yield an empty segment,
    # kept (head = tail = 0 sentinel) and counted in the census
    # rather than assumed away.
    out = [[]]
    for cp in cps:
        if cp == ZWJ:
            out.append([])
        else:
            out[-1].append(cp)
    return out


def head_cp(seg):
    return seg[0] if seg else 0


def tail_cp(seg):
    return seg[-1] if seg else 0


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


def controls():
    # Proven invariants only (ANALYSIS.md; seats 001/003/020/091).
    assert len(ROWS) == 256
    assert [r[0] for r in ROWS] == list(range(1, 257))
    assert all(r[1] == ("A" if r[0] % 2 == 1 else "B") for r in ROWS)
    assert HEADER == 39
    assert S_BYTES == [0x5B, 0x89, 0x0B, 0x29, 0x2B,
                       0xA1, 0xAB, 0xD9, 0xB1]
    assert SEL == [11, 41, 43, 91, 137, 161, 171, 177, 217]
    assert all(p % 2 == 1 for p in SEL)
    assert [len(s) for s in SUBSETS] == [256, 128, 128, 9, 247]
    assert low_bytes(SEL_ROWS) == H_BODY, "sel9 body anchor"
    assert on_curve_body(H_BODY), "H on curve anchor"
    assert oracle.mul_jac(1) == oracle.G
    assert not oracle.is_hit(1)
    # R point for the c = d/k role: header 39 means recid 0,
    # compressed prefix 02, x coordinate exactly r (seat 091).
    r_point = oracle.decompress(
        bytes([2]) + R_REAL.to_bytes(32, "big"))
    assert r_point[0] == R_REAL
    q_point = oracle.decompress(oracle.TARGET_PUBKEY)
    assert oracle.compress(q_point) == oracle.TARGET_PUBKEY
    # Census: printed, never asserted -- segment head/tail
    # structure of the transcription is what CI measures.
    seg_count_hist = {}
    total_segments = 0
    empty_segments = 0
    head_eq_tail = 0
    heads = set()
    tails = set()
    for row in ROWS:
        segs = segments(row[2])
        total_segments += len(segs)
        seg_count_hist[len(segs)] = seg_count_hist.get(len(segs), 0) + 1
        for seg in segs:
            if len(seg) == 0:
                empty_segments += 1
            if head_cp(seg) == tail_cp(seg):
                head_eq_tail += 1
            heads.add(head_cp(seg))
            tails.add(tail_cp(seg))
    full_streams = streams(sorted(ROWS, key=lambda r: r[0]))
    print("control_ok=True total_segments=%d empty_segments=%d "
          "head_eq_tail_segments=%d distinct_heads=%d "
          "distinct_tails=%d"
          % (total_segments, empty_segments, head_eq_tail,
             len(heads), len(tails)))
    print("census segment_count_hist=%s stream_lens_full_asc=%s"
          % (hist_text(seg_count_hist),
             ",".join(str(len(s)) for s in full_streams)))
    return r_point, q_point


# --- concatenated segment head/tail byte streams ----------------------

def streams(ordered):
    """16 byte streams for one ordered subset. Per-segment
    streams flatten every segment of every row in order, so
    their length tracks the subset's total segment count;
    count forms add one segment-count byte per row."""
    row_segs = [segments(r[2]) for r in ordered]
    head_low = bytearray()
    tail_low = bytearray()
    head_tail_low = bytearray()
    tail_head_low = bytearray()
    count_head_low = bytearray()
    head_low_count = bytearray()
    count_tail_low = bytearray()
    tail_low_count = bytearray()
    count_head_tail_low = bytearray()
    head_tail_low_count = bytearray()
    head_mid = bytearray()
    tail_mid = bytearray()
    head_utf8 = bytearray()
    tail_utf8 = bytearray()
    head_tail_utf8 = bytearray()
    row_ends_low = bytearray()
    for segs in row_segs:
        count = len(segs) % 256
        heads = [head_cp(seg) for seg in segs]
        tails = [tail_cp(seg) for seg in segs]
        for h, t in zip(heads, tails):
            head_low.append(h & 0xFF)
            tail_low.append(t & 0xFF)
            head_tail_low.append(h & 0xFF)
            head_tail_low.append(t & 0xFF)
            tail_head_low.append(t & 0xFF)
            tail_head_low.append(h & 0xFF)
            head_mid.append((h >> 8) & 0xFF)
            tail_mid.append((t >> 8) & 0xFF)
            head_utf8.extend(chr(h).encode("utf-8"))
            tail_utf8.extend(chr(t).encode("utf-8"))
            head_tail_utf8.extend(chr(h).encode("utf-8"))
            head_tail_utf8.extend(chr(t).encode("utf-8"))
        count_head_low.append(count)
        count_head_low.extend(h & 0xFF for h in heads)
        head_low_count.extend(h & 0xFF for h in heads)
        head_low_count.append(count)
        count_tail_low.append(count)
        count_tail_low.extend(t & 0xFF for t in tails)
        tail_low_count.extend(t & 0xFF for t in tails)
        tail_low_count.append(count)
        count_head_tail_low.append(count)
        for h, t in zip(heads, tails):
            count_head_tail_low.append(h & 0xFF)
            count_head_tail_low.append(t & 0xFF)
        for h, t in zip(heads, tails):
            head_tail_low_count.append(h & 0xFF)
            head_tail_low_count.append(t & 0xFF)
        head_tail_low_count.append(count)
        row_ends_low.append(heads[0] & 0xFF)
        row_ends_low.append(tails[-1] & 0xFF)
    out = [bytes(s) for s in (
        head_low, tail_low, head_tail_low, tail_head_low,
        count_head_low, head_low_count, count_tail_low,
        tail_low_count, count_head_tail_low, head_tail_low_count,
        head_mid, tail_mid, head_utf8, tail_utf8, head_tail_utf8,
        row_ends_low)]
    assert len(out) == 16
    assert all(len(s) >= 1 for s in out)
    return out


# --- candidate bookkeeping ----------------------------------------------

CANDIDATES = {}
GENERATED = [0]
FAMILY_GENERATED = {}


def add(family, scalar):
    GENERATED[0] += 1
    FAMILY_GENERATED[family] = FAMILY_GENERATED.get(family, 0) + 1
    scalar %= N
    if scalar == 0:
        return
    if scalar not in CANDIDATES:
        CANDIDATES[scalar] = family


def window(stream, start):
    """32 bytes read cyclically from `start` (may be negative)."""
    size = len(stream)
    return bytes(stream[(start + i) % size] for i in range(32))


def pack_stream(family, stream):
    """Exactly 6 candidates per byte stream."""
    assert stream
    first = window(stream, 0)
    last = window(stream, len(stream) - 32)
    add(family, int.from_bytes(first, "big"))
    add(family, int.from_bytes(first, "little"))
    add(family, int.from_bytes(last, "big"))
    add(family, int.from_bytes(last, "little"))
    add(family, int.from_bytes(stream, "big") % N)
    add(family, int.from_bytes(stream, "little") % N)


# --- families -------------------------------------------------------------

def family_main():
    # 5 subsets x 2 orders (asc, desc) x 16 streams x 6 = 960.
    for subset in SUBSETS:
        asc = sorted(subset, key=lambda r: r[0])
        for ordered in (asc, list(reversed(asc))):
            for stream in streams(ordered):
                pack_stream("main", stream)


def family_s_order():
    # sel9 in s-byte order and its reverse: 2 x 16 x 6 = 192.
    ordered = [BY_POS[p] for p in S_BYTES]
    for variant in (ordered, list(reversed(ordered))):
        for stream in streams(variant):
            pack_stream("s_order", stream)


def family_windows():
    # 32-byte cyclic windows at starts 0..191, BE and LE, over
    # head low / tail low / head-tail / tail-head / count+head /
    # count+tail (stream indices 0, 1, 2, 3, 4, 6) for full/A/B
    # in asc and desc order: 3 x 2 x 6 x 192 x 2 = 13824.
    for subset in (ROWS, ARM_A, ARM_B):
        asc = sorted(subset, key=lambda r: r[0])
        for ordered in (asc, list(reversed(asc))):
            all_streams = streams(ordered)
            for idx in (0, 1, 2, 3, 4, 6):
                stream = all_streams[idx]
                for start in range(192):
                    chunk = window(stream, start)
                    assert len(chunk) == 32
                    add("windows", int.from_bytes(chunk, "big"))
                    add("windows", int.from_bytes(chunk, "little"))


def main():
    started = time.time()
    r_point, q_point = controls()
    family_main()
    family_s_order()
    family_windows()
    # Exact by construction: 960 + 192 + 13824.
    assert GENERATED[0] == 14976, GENERATED[0]
    assert FAMILY_GENERATED == {"main": 960, "s_order": 192,
                                "windows": 13824}
    assert len(CANDIDATES) <= GENERATED[0]
    per_family = {}
    for fam in CANDIDATES.values():
        per_family[fam] = per_family.get(fam, 0) + 1
    for fam in sorted(FAMILY_GENERATED):
        print("family=%s generated=%d unique=%d"
              % (fam, FAMILY_GENERATED[fam], per_family.get(fam, 0)))
    hits = 0
    muls = 0
    for scalar in CANDIDATES:
        point = oracle.mul_jac(scalar)
        muls += 1
        if point is not None and point[0] % N == R_REAL:
            hits += 1
            print("HIT family=%s role=k" % CANDIDATES[scalar])
        if point is not None and \
                oracle.compress(point) == oracle.TARGET_PUBKEY:
            hits += 1
            print("HIT family=%s role=d" % CANDIDATES[scalar])
        c_point = oracle.mul_jac(scalar, r_point)
        muls += 1
        if c_point is not None and c_point == q_point:
            hits += 1
            print("HIT family=%s role=c_ratio" % CANDIDATES[scalar])
    print("generated=%d unique=%d oracle_muls=%d hits=%d"
          % (GENERATED[0], len(CANDIDATES), muls, hits))
    if hits:
        print("HIT count=%d" % hits)
    print("elapsed_s=%s" % round(time.time() - started, 2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
