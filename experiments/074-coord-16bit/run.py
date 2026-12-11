#!/usr/bin/env python3
"""Seat 074: 16-bit formula coordinate quantization (Batch 08).

Seat 070 ranked this seat fourth in Batch 08. Seat 060 quantized
the phyllotaxis formula coordinates at byte scale only and named
16-bit quantization plus reversed / little-endian windows as its
residual. Seat 063 read measured pixel centroids, a different
quantity. This seat executes exactly the seat 060 residual.

Formula definitions are seat 060's, reimplemented here: for
n = 1..256, theta = sign * n * golden angle, golden angle =
pi * (3 - sqrt(5)); radius = sqrt(n / 256) in disc mode or 1 in
unit mode; x = 0.5 + 0.5 * radius * cos(theta), y likewise with
sin(theta). The only change is the quantization scale, the direct
16-bit analogue of seat 060's byte rule: q = min(65535,
int(coord * 65536)), where seat 060 used min(255, int(coord *
256)). A control asserts the high byte of every 16-bit value
equals seat 060's byte, tying this run to the dead byte family.

Streams: sign x mode x endian (big / little) x coordinate form
(x, y, xy-interleaved per cell) x order (full draw order, arm A
= odd positions, arm B = even positions). Windows are 32 bytes,
cell-aligned: start offsets step 2 bytes for x / y streams (16
coordinates per window) and step 4 bytes for interleaved streams
(8 cells per window). Every window is read forward and reversed
(the reversed stream's aligned windows are exactly the
byte-reversed forward windows). Unaligned (odd-offset) windows
are NOT covered; they are named as residual in FINDINGS.md.
Exact 32-byte forms add arm-concatenated orders, x-then-y and
y-then-x concatenations, stride-selected cells and sel9 cells.

Every unique candidate: one mul_jac, checked as k (x mod n == r,
z-free) and as d (compress == target pubkey). A hit prints HIT
plus family only, never the scalar, never a WIF, never the
candidate bytes. Deterministic, pure stdlib, exit 0 on a clean
negative. No local execution was performed (CI-only law);
generated counts are exact by construction and asserted.
"""
import csv
import math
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
GOLDEN_ANGLE = math.pi * (3.0 - math.sqrt(5.0))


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


def on_curve_body(body):
    if len(body) != 32:
        return False
    x = int.from_bytes(body, "big")
    if x >= P:
        return False
    y2 = (pow(x, 3, P) + 7) % P
    y = pow(y2, (P + 1) // 4, P)
    return (y * y) % P == y2


def read_text(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return f.read()


def ranks(values):
    order = sorted(range(len(values)), key=lambda i: values[i])
    out = [0.0] * len(values)
    for rank, idx in enumerate(order):
        out[idx] = float(rank)
    return out


def pearson(xs, ys):
    mx = sum(xs) / len(xs)
    my = sum(ys) / len(ys)
    num = sum((a - mx) * (b - my) for a, b in zip(xs, ys))
    den = math.sqrt(sum((a - mx) ** 2 for a in xs) *
                    sum((b - my) ** 2 for b in ys))
    return num / den


def coord_cells(sign, disc):
    """Seat 060 formula coordinates, quantized at 16-bit scale.

    Returns (cells, radii): cells are (qx, qy) 16-bit pairs for
    n = 1..256 in draw order; radii are the formula radii.
    """
    cells = []
    radii = []
    for n in range(1, 257):
        theta = sign * n * GOLDEN_ANGLE
        radius = math.sqrt(n / 256.0) if disc else 1.0
        x = 0.5 + 0.5 * radius * math.cos(theta)
        y = 0.5 + 0.5 * radius * math.sin(theta)
        qx = min(65535, int(x * 65536.0))
        qy = min(65535, int(y * 65536.0))
        # Control: high byte must reproduce seat 060's byte rule
        # min(255, int(coord * 256)) for the same coordinate.
        assert qx >> 8 == min(255, int(x * 256.0))
        assert qy >> 8 == min(255, int(y * 256.0))
        assert 0 <= qx <= 65535 and 0 <= qy <= 65535
        cells.append((qx, qy))
        radii.append(radius)
    assert len(cells) == 256
    return cells, radii


def anchors():
    analysis = read_text("ANALYSIS.md")
    assert HEADER == 39
    assert all(b % 2 == 1 for b in S_BYTES), "s bytes all odd"
    assert len(set(S_BYTES)) == 9
    assert SEL == [11, 41, 43, 91, 137, 161, 171, 177, 217]
    assert low_bytes([BY_POS[p] for p in SEL]) == H_BODY
    assert on_curve_body(H_BODY), "H on curve"
    assert oracle.compress(oracle.mul_jac(1)) == bytes.fromhex(
        "0279be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798")
    assert len(ARM_A) == 128 and len(ARM_B) == 128
    assert all(BY_POS[p][1] == "A" for p in SEL), "sel9 all arm A"
    # Arm orders below split by position parity; that split is the
    # arm split only if odd positions are arm A throughout.
    assert all(BY_POS[p][1] == "A" for p in range(1, 257, 2))
    assert all(BY_POS[p][1] == "B" for p in range(2, 257, 2))
    # Geometry anchors: seat 016 proved the sqrt spiral from
    # pixels (sign=-1, 240/256 cells, spearman(n, radius)=0.9978);
    # seat 060 closed byte-scale formula coordinates; seat 063
    # read measured centroids. Exact strings from ANALYSIS.md.
    for needle in ("spearman(n, radius)=0.9978",
                   "quantized coordinate streams (060: 5,276/4,438)",
                   "centroid residuals (063:"):
        assert needle in analysis, needle
    # Formula geometry control, loose by design: disc radius is
    # strictly increasing in n, so spearman(n, radius) is 1 for
    # the formula; assert only the loose proven-shaped bound.
    cells, radii = coord_cells(-1, True)
    assert all(radii[i] < radii[i + 1] for i in range(255))
    rho = pearson(ranks([float(n) for n in range(1, 257)]),
                  ranks(radii))
    assert rho > 0.99, rho
    print("anchor_ok=True sel=%s geometry_rho=%.4f proven_rho=0.9978"
          % (",".join(str(p) for p in SEL), rho))
    print("golden_angle=%.12f disc_radius_first=%.6f last=%.6f"
          % (GOLDEN_ANGLE, radii[0], radii[-1]))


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


def check_bytes(family, blob):
    assert len(blob) == 32, len(blob)
    check(family, int.from_bytes(blob, "big"))


def stream_bytes(values, endian):
    return b"".join(v.to_bytes(2, endian) for v in values)


def streams_of(cells, endian):
    """(x stream, y stream, xy-interleaved stream) as bytes."""
    xs = [c[0] for c in cells]
    ys = [c[1] for c in cells]
    inter = []
    for qx, qy in cells:
        inter.append(qx)
        inter.append(qy)
    return (stream_bytes(xs, endian), stream_bytes(ys, endian),
            stream_bytes(inter, endian))


def windows(family, stream, step):
    # Forward windows, then reversed-stream windows at the same
    # alignment (exactly the byte-reversed forward windows).
    for blob in (stream, stream[::-1]):
        for start in range(0, len(blob) - 31, step):
            check_bytes(family, blob[start:start + 32])


def exact_forms(cells, endian):
    family = "coord16_exact"
    arm_a = cells[0::2]
    arm_b = cells[1::2]
    # Arm-concatenated orders: first, last and reversed-first
    # 32-byte forms of the x, y and interleaved streams.
    for ordered in (arm_a + arm_b, arm_b + arm_a):
        for stream in streams_of(ordered, endian):
            check_bytes(family, stream[:32])
            check_bytes(family, stream[-32:])
            check_bytes(family, stream[::-1][:32])
    # x-then-y and y-then-x concatenations over the full order:
    # first, last, middle (byte 256) and reversed-first forms.
    xs = [c[0] for c in cells]
    ys = [c[1] for c in cells]
    for values in (xs + ys, ys + xs):
        stream = stream_bytes(values, endian)
        assert len(stream) == 1024
        check_bytes(family, stream[:32])
        check_bytes(family, stream[-32:])
        check_bytes(family, stream[256:288])
        check_bytes(family, stream[::-1][:32])
    # Stride-selected cells: 16 cells at stride 16 (x and y,
    # offsets 0 and 8) and 8 cells at stride 32 (interleaved,
    # offsets 0 and 16), each also byte-reversed.
    for offset in (0, 8):
        picked = cells[offset::16]
        assert len(picked) == 16
        for stream in streams_of(picked, endian)[:2]:
            assert len(stream) == 32
            check_bytes(family, stream)
            check_bytes(family, stream[::-1])
    for offset in (0, 16):
        picked = cells[offset::32]
        assert len(picked) == 8
        stream = streams_of(picked, endian)[2]
        assert len(stream) == 32
        check_bytes(family, stream)
        check_bytes(family, stream[::-1])
    # sel9 cells: interleaved xy and yx streams are 36 bytes;
    # first, last and reversed-first 32-byte forms.
    sel_cells = [cells[p - 1] for p in SEL]
    xy = streams_of(sel_cells, endian)[2]
    yx_values = []
    for qx, qy in sel_cells:
        yx_values.append(qy)
        yx_values.append(qx)
    yx = stream_bytes(yx_values, endian)
    for stream in (xy, yx):
        assert len(stream) == 36
        check_bytes(family, stream[:32])
        check_bytes(family, stream[-32:])
        check_bytes(family, stream[::-1][:32])


def family_coordinates():
    for sign in (1, -1):
        for disc in (True, False):
            cells, radii = coord_cells(sign, disc)
            distinct_x = len(set(c[0] for c in cells))
            distinct_y = len(set(c[1] for c in cells))
            print("config sign=%d disc=%s distinct_qx=%d "
                  "distinct_qy=%d" % (sign, disc, distinct_x,
                                      distinct_y))
            orders = (cells, cells[0::2], cells[1::2])
            for endian in ("big", "little"):
                for order_index, ordered in enumerate(orders):
                    x_stream, y_stream, xy_stream = streams_of(
                        ordered, endian)
                    if order_index == 0:
                        assert len(x_stream) == 512
                        assert len(xy_stream) == 1024
                        windows("coord16_window", x_stream, 2)
                        windows("coord16_window", y_stream, 2)
                        windows("coord16_interleave", xy_stream, 4)
                    else:
                        assert len(x_stream) == 256
                        assert len(xy_stream) == 512
                        windows("coord16_arm_window", x_stream, 2)
                        windows("coord16_arm_window", y_stream, 2)
                        windows("coord16_interleave_arm",
                                xy_stream, 4)
                exact_forms(cells, endian)


def main():
    started = time.time()
    anchors()
    family_coordinates()
    total_gen = 0
    total_uniq = 0
    for family in sorted(STATS):
        gen, uniq, hits = STATS[family]
        total_gen += gen
        total_uniq += uniq
        print("family=%s generated=%d unique=%d hits=%d"
              % (family, gen, uniq, hits))
    # Exact generated counts by construction. There are
    # 4 (sign x mode) configs x 2 endians = 8 stream sets, and
    # every window family counts forward + reversed (x2).
    # coord16_window:          8 x 2 coords x 241 starts x 2 = 7712
    # coord16_arm_window:      8 x 2 coords x 2 arms x 113 x 2
    #                          = 7232
    # coord16_interleave:      8 x 249 starts x 2             = 3984
    # coord16_interleave_arm:  8 x 2 arms x 121 starts x 2    = 3872
    # coord16_exact:           8 x 44 forms                   = 352
    assert STATS["coord16_window"][0] == 7712
    assert STATS["coord16_arm_window"][0] == 7232
    assert STATS["coord16_interleave"][0] == 3984
    assert STATS["coord16_interleave_arm"][0] == 3872
    assert STATS["coord16_exact"][0] == 352
    assert total_gen == 23152
    assert total_uniq <= total_gen < 25000
    assert MULS == total_uniq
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
