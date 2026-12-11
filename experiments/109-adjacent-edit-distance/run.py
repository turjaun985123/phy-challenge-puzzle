#!/usr/bin/env python3
"""Seat 109 (Batch 11): adjacent-row edit-distance streams.

Hypothesis: the scalar (k most plausibly, d secondarily, c = d/k
ratio third) is read from a stream of EDIT-DISTANCE bytes between
consecutive emoji rows' codepoint sequences. If the author script
generated the spiral by mutating one emoji into the next (or graded
neighbour similarity while laying out the arms), the per-step
distance sequence is a natural byte channel: one small integer per
adjacent pair, 255 values in draw order, 127 per arm.

Distinction from dead lanes: seat 071 tested arithmetic deltas of
codepoint VALUES between rows; seat 037 tested row length/gap
channels; seat 097 tested ZWJ segment lengths within a row. None
computed a sequence-similarity metric between neighbouring rows.
Edit distance is not a value delta (it is invariant to which
codepoints differ, only to the pattern of equality) and not a
length channel (equal-length rows can have any distance), so those
negatives do not cover this family.

Orders (6): draw (rows 1..256), draw reversed, arm A, arm A
reversed, arm B, arm B reversed. Adjacent pairs per order: 255,
255, 127, 127, 127, 127. For symmetric metrics the reversed stream
is the exact reverse of the forward stream, so its raw BE/LE
windows duplicate forward LE/BE windows and dedup collapses them;
the reversed orders still add distinct candidates through the
nibble-packed phase and through the two directional metrics.

Metrics (14), each mapping an adjacent pair of codepoint tuples to
one byte:
  Symmetric, full codepoints (8): lev (Levenshtein, sub/ins/del
  cost 1), osa (optimal string alignment, adds adjacent
  transposition), indel (len_a + len_b - 2*LCS), hamming_pad
  (mismatches over the shorter length plus the length difference),
  common_prefix, common_suffix, lcs_len, symdiff_set
  (|set(a) symmetric-difference set(b)|).
  Directional, full codepoints (2): a_minus_b (multiset count of
  codepoints in a beyond their multiplicity in b),
  len_delta_signed ((len_b - len_a) mod 256, a signed byte).
  Symmetric, low-byte alphabet (4): lev_low, hamming_pad_low,
  common_prefix_low, common_suffix_low, computed on codepoint
  low bytes, where distinct codepoints sharing a low byte count
  as equal (the seat 003 encoding's equality relation).

Candidate families (generated counts exact by construction,
asserted below; total 31,736):
  A_raw_allwin: all 14 metrics x 6 orders, raw distance bytes,
    every 32-byte window (224 starts on 255-byte draw streams,
    96 on 127-byte arm streams), big- and little-endian:
    14 x (2x224 + 4x96) x 2 = 23,296.
  B_nibble_allwin: the 10 full-codepoint metrics x 6 orders,
    values packed two per byte, high nibble first (value mod 16),
    every 32-byte window of the packed stream (128 bytes / 97
    starts draw, 64 bytes / 33 starts arm), BE+LE:
    10 x (2x97 + 4x33) x 2 = 6,520.
  C_ascii_structured: 10 metrics x 6 orders, byte = value + 48
    (mod 256, the ASCII-digit rendering), 8 evenly spaced
    structured starts, BE+LE: 960.
  D_tile16_structured: 10 metrics x 6 orders, raw bytes, the
    16-byte segment at each of 8 structured starts tiled twice
    to 32 bytes, BE+LE: 960.

Checks, two oracle.mul_jac per unique candidate serving all three
roles: k-hit iff point_G.x mod n == r (z-free, covers k and -k);
d-hit iff the compressed point_G equals the target pubkey,
confirmed with oracle.is_hit; c-hit iff point_R == Q where R is
the signature point (header 39, recid 0, prefix 02, x = r) and
Q is the target pubkey point, i.e. candidate == d/k mod n. A hit
prints HIT, the family name and the role only: never the scalar,
never the metric/order/start metadata that would reconstruct it.
Exit 0 on a clean negative. Deterministic, pure stdlib, no
network. Results are conditional on seat 002's transcription.
"""
import csv
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "tools"))
import oracle  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(HERE, "..", "002-emoji-transcription",
                        "transcription.csv")
WINDOW = 32
UNIQUE_CAP = 20000
EXPECTED_GENERATED = {
    "A_raw_allwin": 23296,
    "B_nibble_allwin": 6520,
    "C_ascii_structured": 960,
    "D_tile16_structured": 960,
}


def load_rows():
    with open(CSV_PATH, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    rows.sort(key=lambda row: int(row["index"]))
    assert len(rows) == 256, "expected 256 transcription rows"
    parsed = []
    for pos, row in enumerate(rows, start=1):
        assert int(row["index"]) == pos, "indices must be contiguous 1..256"
        arm = row["arm"].strip()
        assert arm == ("A" if pos % 2 == 1 else "B"), "arm parity broken"
        cps = tuple(int(tok, 16) for tok in row["codepoints_hex"].split())
        assert cps, "row without codepoints"
        parsed.append((pos, arm, cps))
    assert sum(1 for r in parsed if r[1] == "A") == 128
    assert sum(1 for r in parsed if r[1] == "B") == 128
    return parsed


def lev(a, b):
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, start=1):
        cur = [i]
        for j, cb in enumerate(b, start=1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1,
                           prev[j - 1] + (0 if ca == cb else 1)))
        prev = cur
    return prev[len(b)]


def osa(a, b):
    la, lb = len(a), len(b)
    d = [[0] * (lb + 1) for _ in range(la + 1)]
    for i in range(la + 1):
        d[i][0] = i
    for j in range(lb + 1):
        d[0][j] = j
    for i in range(1, la + 1):
        for j in range(1, lb + 1):
            cost = 0 if a[i - 1] == b[j - 1] else 1
            best = min(d[i - 1][j] + 1, d[i][j - 1] + 1,
                       d[i - 1][j - 1] + cost)
            if (i > 1 and j > 1 and a[i - 1] == b[j - 2]
                    and a[i - 2] == b[j - 1]):
                best = min(best, d[i - 2][j - 2] + 1)
            d[i][j] = best
    return d[la][lb]


def lcs_len(a, b):
    prev = [0] * (len(b) + 1)
    for ca in a:
        cur = [0]
        for j, cb in enumerate(b, start=1):
            if ca == cb:
                cur.append(prev[j - 1] + 1)
            else:
                cur.append(max(prev[j], cur[j - 1]))
        prev = cur
    return prev[len(b)]


def indel(a, b):
    return len(a) + len(b) - 2 * lcs_len(a, b)


def hamming_pad(a, b):
    short = min(len(a), len(b))
    mismatches = sum(1 for i in range(short) if a[i] != b[i])
    return mismatches + abs(len(a) - len(b))


def common_prefix(a, b):
    n = 0
    for ca, cb in zip(a, b):
        if ca != cb:
            break
        n += 1
    return n


def common_suffix(a, b):
    n = 0
    for ca, cb in zip(reversed(a), reversed(b)):
        if ca != cb:
            break
        n += 1
    return n


def symdiff_set(a, b):
    return len(set(a) ^ set(b))


def a_minus_b(a, b):
    counts = {}
    for cb in b:
        counts[cb] = counts.get(cb, 0) + 1
    extra = 0
    for ca in a:
        if counts.get(ca, 0) > 0:
            counts[ca] -= 1
        else:
            extra += 1
    return extra


def len_delta_signed(a, b):
    return (len(b) - len(a)) % 256


# (name, function, alphabet) -- alphabet "cp" full codepoints,
# "low" codepoint low bytes. First 10 are the full-codepoint set
# used by families B/C/D; all 14 are used by family A.
METRICS = [
    ("lev", lev, "cp"),
    ("osa", osa, "cp"),
    ("indel", indel, "cp"),
    ("hamming_pad", hamming_pad, "cp"),
    ("common_prefix", common_prefix, "cp"),
    ("common_suffix", common_suffix, "cp"),
    ("lcs_len", lcs_len, "cp"),
    ("symdiff_set", symdiff_set, "cp"),
    ("a_minus_b", a_minus_b, "cp"),
    ("len_delta_signed", len_delta_signed, "cp"),
    ("lev_low", lev, "low"),
    ("hamming_pad_low", hamming_pad, "low"),
    ("common_prefix_low", common_prefix, "low"),
    ("common_suffix_low", common_suffix, "low"),
]
CORE_METRIC_COUNT = 10


def pack_nibbles(values):
    out = bytearray()
    for i in range(0, len(values), 2):
        hi = values[i] & 0x0F
        lo = values[i + 1] & 0x0F if i + 1 < len(values) else 0
        out.append((hi << 4) | lo)
    return bytes(out)


def structured_starts(length, width):
    last = length - width
    assert last >= 7
    starts = [round(i * last / 7) for i in range(8)]
    assert len(set(starts)) == 8
    assert starts[0] == 0 and starts[-1] == last
    return starts


def main():
    start_time = time.monotonic()
    rows = load_rows()
    header, r, s = oracle.decode_signature()
    s_sig = s.to_bytes((s.bit_length() + 7) // 8, "big")
    print("rows=256 armA=128 armB=128 header=" + str(header))
    print("s_significant_bytes=" + str(len(s_sig)) + " s_sig=" + s_sig.hex())
    assert header == 39
    assert sorted(s_sig) == [11, 41, 43, 91, 137, 161, 171, 177, 217]

    # Metric controls on synthetic tuples (exact, hand-checked).
    assert lev((1, 2, 3), (1, 3)) == 1
    assert lev((1, 2), (2, 1)) == 2
    assert osa((1, 2), (2, 1)) == 1
    assert osa((1, 2, 3), (1, 3)) == 1
    assert lcs_len((1, 2, 3, 4), (2, 4, 5)) == 2
    assert indel((1, 2, 3), (1, 3)) == 1
    assert hamming_pad((1, 2, 3), (1, 9)) == 2
    assert common_prefix((1, 2, 3), (1, 2, 9)) == 2
    assert common_suffix((1, 2, 3), (9, 2, 3)) == 2
    assert symdiff_set((1, 1, 2), (2, 3)) == 2
    assert a_minus_b((1, 1, 2), (1, 3)) == 2
    assert a_minus_b((1, 3), (1, 1, 2)) == 1
    assert len_delta_signed((1, 2, 3), (1,)) == 254
    assert pack_nibbles([1, 2, 3]) == bytes([0x12, 0x30])
    assert structured_starts(255, 32)[-1] == 223
    assert structured_starts(127, 16)[-1] == 111

    # Oracle controls, including the c-ratio points.
    assert oracle.mul_jac(1) == oracle.G
    assert oracle.mul_jac(2) == oracle.mul(2)
    assert oracle.G[0] % oracle.N != r
    assert not oracle.is_hit(1)
    r_point = oracle.decompress(bytes([2]) + r.to_bytes(32, "big"))
    assert r_point[0] == r
    q_point = oracle.decompress(oracle.TARGET_PUBKEY)
    assert oracle.compress(q_point) == oracle.TARGET_PUBKEY
    assert oracle.mul_jac(1, r_point) == r_point
    assert r_point != q_point
    print("control_ok=True")

    draw = [cps for _pos, _arm, cps in rows]
    arm_a = [cps for _pos, arm, cps in rows if arm == "A"]
    arm_b = [cps for _pos, arm, cps in rows if arm == "B"]
    orders = [
        ("draw", draw),
        ("draw_rev", list(reversed(draw))),
        ("armA", arm_a),
        ("armA_rev", list(reversed(arm_a))),
        ("armB", arm_b),
        ("armB_rev", list(reversed(arm_b))),
    ]
    assert [len(seqs) for _name, seqs in orders] == [256, 256, 128, 128,
                                                     128, 128]

    # Build every metric stream for every order.
    streams = {}
    for metric_name, fn, alphabet in METRICS:
        for order_name, seqs in orders:
            if alphabet == "low":
                use = [tuple(cp & 0xFF for cp in seq) for seq in seqs]
            else:
                use = seqs
            values = [fn(use[i], use[i + 1])
                      for i in range(len(use) - 1)]
            assert len(values) == len(seqs) - 1
            assert all(0 <= v <= 255 for v in values)
            streams[(metric_name, order_name)] = bytes(values)
    assert len(streams) == 14 * 6
    for metric_name, _fn, _alphabet in METRICS:
        draw_stream = streams[(metric_name, "draw")]
        assert len(draw_stream) == 255
        print("metric " + metric_name
              + " draw_min=" + str(min(draw_stream))
              + " draw_max=" + str(max(draw_stream))
              + " draw_zeros=" + str(draw_stream.count(0))
              + " armA_len=" + str(len(streams[(metric_name, "armA")])))

    candidates = {}
    family_generated = {}
    skipped_zero = 0

    def offer_scalar(scalar, family):
        nonlocal skipped_zero
        family_generated[family] = family_generated.get(family, 0) + 1
        scalar %= oracle.N
        if scalar == 0:
            skipped_zero += 1
        elif scalar not in candidates:
            candidates[scalar] = family

    def offer_bytes(data, family):
        assert len(data) == WINDOW
        offer_scalar(int.from_bytes(data, "big"), family)
        offer_scalar(int.from_bytes(data, "little"), family)

    def offer_windows(data, family):
        for start in range(len(data) - WINDOW + 1):
            offer_bytes(data[start:start + WINDOW], family)

    # A: raw distance bytes, every window, all metrics and orders.
    for metric_name, _fn, _alphabet in METRICS:
        for order_name, _seqs in orders:
            offer_windows(streams[(metric_name, order_name)],
                          "A_raw_allwin")

    # B/C/D: full-codepoint metrics only.
    for metric_name, _fn, _alphabet in METRICS[:CORE_METRIC_COUNT]:
        for order_name, _seqs in orders:
            raw = streams[(metric_name, order_name)]
            packed = pack_nibbles(list(raw))
            assert len(packed) == (len(raw) + 1) // 2
            offer_windows(packed, "B_nibble_allwin")
            ascii_stream = bytes((v + 48) & 0xFF for v in raw)
            for start in structured_starts(len(raw), WINDOW):
                offer_bytes(ascii_stream[start:start + WINDOW],
                            "C_ascii_structured")
            for start in structured_starts(len(raw), 16):
                segment = raw[start:start + 16]
                assert len(segment) == 16
                offer_bytes(segment + segment, "D_tile16_structured")

    total_generated = 0
    for family in sorted(EXPECTED_GENERATED):
        got = family_generated.get(family, 0)
        assert got == EXPECTED_GENERATED[family], (
            "generated count mismatch in " + family)
        total_generated += got
        print("family " + family + " generated=" + str(got))
    assert total_generated == 31736
    unique = len(candidates)
    muls = 2 * unique + 4
    print("generated=" + str(total_generated) + " unique=" + str(unique)
          + " skipped_zero=" + str(skipped_zero))
    print("oracle_muls=" + str(muls) + " unique_cap=" + str(UNIQUE_CAP))
    assert unique <= UNIQUE_CAP, "unique budget exceeded"

    hits_k = 0
    hits_d = 0
    hits_c = 0
    for scalar, family in candidates.items():
        point_g = oracle.mul_jac(scalar)
        if point_g is not None and point_g[0] % oracle.N == r:
            hits_k += 1
            print("HIT family=" + family + " role=k")
        if (point_g is not None
                and oracle.compress(point_g) == oracle.TARGET_PUBKEY):
            if oracle.is_hit(scalar):
                hits_d += 1
                print("HIT family=" + family + " role=d")
        point_r = oracle.mul_jac(scalar, r_point)
        if point_r is not None and point_r == q_point:
            hits_c += 1
            print("HIT family=" + family + " role=c")
    hits = hits_k + hits_d + hits_c
    elapsed = time.monotonic() - start_time
    print("attempts=" + str(unique) + " hits_k=" + str(hits_k)
          + " hits_d=" + str(hits_d) + " hits_c=" + str(hits_c)
          + " hits=" + str(hits))
    print("elapsed_s=" + format(elapsed, ".1f"))
    if hits == 0:
        print("verdict=clean_negative: no tested adjacent-row "
              "edit-distance window is k, d or c")
    else:
        print("verdict=HIT reported privately to owner; value withheld")
    return 0


if __name__ == "__main__":
    sys.exit(main())
