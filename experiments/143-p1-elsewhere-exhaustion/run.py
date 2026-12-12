#!/usr/bin/env python3
"""Seat 143 (Batch 15): P1 elsewhere named-location exhaustion.

Seat 140 ranked this seat third: 132's ranked elsewhere locations
in order; each gets one bounded pre-registered extraction family
or a written infeasibility/dead certificate; no unnamed locations.
P1 is the lead pipeline (subset rejection, H = checkpoint, k
elsewhere); arm-B elsewhere is closed by seat 137, P1 simulations
127/132 are dead actual, exact z is known (seat 116).

This seat unions every elsewhere location named in seats 127, 132
and 140 (19 rows, printed and asserted), including the residual
sub-locations seat 132 named in its honest-limits list. Rows
already dead or infeasible get a certificate row citing the seat
that closed them (closure strings asserted against ANALYSIS.md /
the cited FINDINGS, so the inventory cannot drift silently).
Rows with a named untested residual get exactly one bounded
family, all of them residuals seat 132 named verbatim:

  rest_fold_rotate_rest   fold rotations beyond the six s-derived
                          amounts seat 132 used (25 remaining
                          nonzero rotations of its 16 fold bases)
  rest_stride_reversed_*  reversed-stream rest strides (seat 132
                          ran forward only), same grid/starts
  segment_window_*        circular windows of the five segment-
                          reordered rest streams (seat 132 ran
                          first/last/fold forms only)
  rest_bitplane_* / rest_weighted_fold / rest_poly_*
                          rest bit-plane/poly/weighted forms
                          (full-arm-A forms dead seat 023)
  sel9_largeshift_resid_* last-low/cp-count/all-low-last32 shift
                          forms at |shift| 18..64 (seat 127 forms
                          within +-16; seat 132 large shifts used
                          only all-low-first32/base-tiled)
  sel9_farshift_*         all-nine even shifts beyond +-64, to
                          the ring limit 128, seat 132's two
                          forms; with 127/132 this covers every
                          nonzero even shift residue (asserted)

Every unique candidate is checked as k (x mod n == r), d
(compressed point == TARGET_PUBKEY) and c (c*R == Q, R rebuilt
from r) via oracle.mul_jac / oracle.compress; anchors use
oracle.decode_signature and the exact-z recovery. A hit prints
HIT + family + role only -- never a scalar, never a WIF.
Deterministic, pure stdlib, exit 0. No local execution was
performed while writing this seat (CI-only law); counts are exact
by construction, unique/hits become final only in CI.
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
SEP = "=" * 17
REST_POS = [p for p in range(1, 256, 2) if p not in SEL]


def load_rows():
    path = os.path.join(ROOT, "experiments",
                        "002-emoji-transcription", "transcription.csv")
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            cps = [int(tok, 16) for tok in row["codepoints_hex"].split()]
            rows.append((int(row["index"]), row["arm"].strip(), cps,
                         row["name"]))
    rows.sort()
    assert len(rows) == 256
    assert [r[0] for r in rows] == list(range(1, 257))
    return rows


ROWS = load_rows()
BY_POS = dict((r[0], r) for r in ROWS)
ARM_A_POS = [r[0] for r in ROWS if r[1] == "A"]
CP_LEN = dict((r[0], len(r[2])) for r in ROWS)


def low_bytes_of(positions):
    out = []
    for pos in positions:
        for cp in BY_POS[pos][2]:
            out.append(cp & 0xFF)
    return bytes(out)


def tone_of(cps):
    for cp in cps:
        if 0x1F3FB <= cp <= 0x1F3FF:
            return cp - 0x1F3FA
    return 0


def exact_z():
    # Seat 116 proven text (joins=1222 trail=0), rebuilt at the
    # same evidenced markers seats 116/127/132 used, asserted to
    # recover the target pubkey.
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
    assert oracle.recover_pubkey(text) == oracle.TARGET_PUBKEY
    return oracle.message_z(text)


def read_text(relpath):
    with open(os.path.join(ROOT, relpath), encoding="utf-8") as f:
        return f.read()


def anchors(z):
    assert HEADER == 39
    assert bytes(S_BYTES).hex() == "5b890b292ba1abd9b1"
    assert all(b % 2 == 1 for b in S_BYTES)
    assert len(set(S_BYTES)) == 9
    assert SEL == [11, 41, 43, 91, 137, 161, 171, 177, 217]
    assert ARM_A_POS == list(range(1, 256, 2))
    assert len(REST_POS) == 119
    assert all(BY_POS[p][1] == "A" for p in SEL)
    assert low_bytes_of(SEL) == H_BODY
    h_point = oracle.decompress(bytes([3]) + H_BODY)
    assert oracle.compress(h_point) == bytes([3]) + H_BODY
    assert oracle.compress(oracle.mul(1)) == bytes.fromhex(
        "0279be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815"
        "b16f81798")
    # Inventory cannot drift: closure/residual strings in record.
    analysis = read_text("ANALYSIS.md")
    assert "127: 2,278/2,156" in analysis
    assert "132: 2,428/2,424" in analysis
    assert "140: 224/112" in analysis
    assert "no named bounded arm" in analysis
    f132 = read_text(os.path.join(
        "experiments", "132-p1-simulation-v3-exact-z", "FINDINGS.md"))
    assert "reversed-stream rest strides" in f132
    assert "rest bit-plane/poly/weighted forms" in f132
    assert "segment windows" in f132
    assert "last-low/cp-count shift forms" in f132
    assert "fold rotations beyond the six" in f132
    f140 = read_text(os.path.join(
        "experiments", "140-synthesis-batch15", "FINDINGS.md"))
    assert "143" in f140 and "elsewhere named-location" in f140
    print("anchor_ok=True sel=" + ",".join(str(p) for p in SEL) +
          " obs_s_bits=" + str(S_REAL.bit_length()) +
          " obs_header=" + str(HEADER) +
          " z=" + format(z, "064x"))


# Union of elsewhere locations named in seats 127/132/140, in
# 132's ranked order with its named residuals split out.
# (row, location, named_in, disposition, certificate_or_family)
INVENTORY = [
    (1, "rest_circular_windows_6_streams", "127_rank1",
     "certificate_dead", "dead_127_2278_2156"),
    (2, "rest_tone_second_windows", "132_rank1",
     "certificate_dead", "dead_132"),
    (3, "rest_fold_assemblies", "132_rank2",
     "run_residual", "rest_fold_rotate_rest"),
    (4, "rest_stride_forward", "132_rank2",
     "run_residual", "rest_stride_reversed"),
    (5, "rest_segment_reorderings", "132_rank3",
     "run_residual", "segment_window"),
    (6, "rest_bitplane_poly_weighted", "132_residual",
     "run_residual", "rest_bitplane_weighted_poly"),
    (7, "sel9_shifts_within_16", "127_rank2_132_rank6",
     "certificate_dead", "dead_127"),
    (8, "sel9_shifts_18_to_64", "132_rank4",
     "run_residual", "sel9_largeshift_resid"),
    (9, "sel9_shifts_beyond_64", "132_residual",
     "run_residual", "sel9_farshift"),
    (10, "complement247_armB_mirror", "127_rank3_132_rank7",
     "certificate_dead", "dead_014_030_032_closed_137"),
    (11, "sel9_H_transforms", "127_rank4_132_rank8",
     "certificate_dead", "dead_021_047"),
    (12, "full_armA_assemblies", "127_rank5_132_rank8",
     "certificate_dead", "dead_013_023"),
    (13, "gaps_lengths_permutation_rank", "127_rank6",
     "certificate_dead", "dead_037_038_039"),
    (14, "equivalence_class_streams", "127_rank7",
     "certificate_dead", "dead_018_053_057_096_110_120_126"),
    (15, "rng_state_rejected_draws_next_subset", "127_rank8_132_rank9",
     "certificate_infeasible", "unrecoverable_127_132_seeded_dead_082"),
    (16, "text_date_headline_params", "127_rank9_132_rank10",
     "certificate_dead", "assigned_exact_z_116_dead_040_065"),
    (17, "png_pgp_coin_second_channel", "127_rank10_132_rank10",
     "certificate_dead", "dead_gated_128_129_136_139"),
    (18, "joint_armbit_z_selection", "140_family",
     "certificate_dead", "dead_140_224_112"),
    (19, "bucket_partial_sort_order", "127_next_step_b",
     "certificate_identity",
     "stable_bucket_sort_of_ascending_rest_is_identity_"
     "windows_dead_127_sorder_segments_dead_132"),
]


def rest_streams():
    streams = []
    streams.append(("all_low", low_bytes_of(REST_POS)))
    streams.append(("base_low", bytes(
        BY_POS[p][2][0] & 0xFF for p in REST_POS)))
    streams.append(("last_low", bytes(
        BY_POS[p][2][-1] & 0xFF for p in REST_POS)))
    streams.append(("mid_byte", bytes(
        (BY_POS[p][2][0] >> 8) & 0xFF for p in REST_POS)))
    streams.append(("high_byte", bytes(
        (BY_POS[p][2][0] >> 16) & 0xFF for p in REST_POS)))
    streams.append(("cp_count", bytes(CP_LEN[p] for p in REST_POS)))
    streams.append(("tone_byte", bytes(
        tone_of(BY_POS[p][2]) for p in REST_POS)))
    streams.append(("second_low", bytes(
        (BY_POS[p][2][1] & 0xFF) if len(BY_POS[p][2]) > 1 else 0
        for p in REST_POS)))
    assert len(streams[0][1]) == 384
    for _name, stream in streams[1:]:
        assert len(stream) == 119
    return streams


def fold32(stream, op):
    # Seat 132 block fold: byte i into slot i % 32.
    acc = [0] * 32
    for i, b in enumerate(stream):
        slot = i % 32
        if op == "xor":
            acc[slot] ^= b
        else:
            acc[slot] = (acc[slot] + b) & 0xFF
    return bytes(acc)


def fold32_lane(stream, op):
    # Seat 132 lane fold: slot = i // (len//32), capped at 31.
    lane = max(1, len(stream) // 32)
    acc = [0] * 32
    for i, b in enumerate(stream):
        slot = min(31, i // lane)
        if op == "xor":
            acc[slot] ^= b
        else:
            acc[slot] = (acc[slot] + b) & 0xFF
    return bytes(acc)


def tile32(data):
    out = bytearray()
    while len(out) < 32:
        out.extend(data)
    return bytes(out[:32])


def bitplane32(stream, plane):
    # Pack bit `plane` of successive stream bytes (stream tiled
    # to 256 bytes) into 32 bytes, MSB first.
    reps = (256 + len(stream) - 1) // len(stream)
    tiled = (stream * reps)[:256]
    assert len(tiled) == 256
    bits = [((tiled[i] >> plane) & 1) for i in range(256)]
    out = bytearray()
    for j in range(32):
        byte = 0
        for t in range(8):
            byte = (byte << 1) | bits[j * 8 + t]
        out.append(byte)
    return bytes(out)


def weighted_fold32(stream):
    # Slot i % 32 accumulates (block_index + 1) * byte, mod 256.
    acc = [0] * 32
    for i, b in enumerate(stream):
        slot = i % 32
        acc[slot] = (acc[slot] + (i // 32 + 1) * b) & 0xFF
    return bytes(acc)


def poly32(stream, multiplier):
    # Rolling polynomial over the stream, mod 2^256.
    acc = 0
    for b in stream:
        acc = (acc * multiplier + b) % (1 << 256)
    return acc.to_bytes(32, "big")


GENERATED = {}
SEEN = set()
HITS = []
R_POINT = oracle.decompress(bytes([2]) + R_REAL.to_bytes(32, "big"))
Q_POINT = oracle.decompress(oracle.TARGET_PUBKEY)


def offer(family, scalar):
    GENERATED[family] = GENERATED.get(family, 0) + 1
    value = scalar % N
    if value == 0 or value in SEEN:
        return
    SEEN.add(value)
    point_g = oracle.mul_jac(value)
    if point_g is not None and point_g[0] % N == R_REAL:
        HITS.append((family, "k"))
        print("HIT family=" + family + " role=k")
    if point_g is not None and \
            oracle.compress(point_g) == oracle.TARGET_PUBKEY:
        HITS.append((family, "d"))
        print("HIT family=" + family + " role=d")
    point_r = oracle.mul_jac(value, R_POINT)
    if point_r == Q_POINT:
        HITS.append((family, "c"))
        print("HIT family=" + family + " role=c")


def offer_bytes(family, data):
    assert len(data) == 32
    offer(family, int.from_bytes(data, "big"))
    offer(family, int.from_bytes(data, "little"))


def synthetic_controls():
    assert fold32(bytes([1, 2, 3]), "xor")[:3] == bytes([1, 2, 3])
    assert fold32(bytes(range(64)), "add")[0] == (0 + 32) & 0xFF
    assert weighted_fold32(bytes([5] + [0] * 32))[0] == 5
    assert poly32(bytes([1, 2]), 31) == (33).to_bytes(32, "big")
    plane = bitplane32(bytes([0x80] + [0] * 255), 7)
    assert plane[0] == 0x80 and plane[1:] == bytes(31)
    # Every nonzero even shift residue is covered exactly across
    # seat 127 (+-2..16), seat 132 (+-18..64) and this seat.
    covered = set()
    for s in range(-64, 65, 2):
        if s != 0:
            covered.add(s % 256)
    far = [s for s in range(-126, 127, 2) if abs(s) > 64] + [128]
    assert len(far) == 63
    for s in far:
        covered.add(s % 256)
    assert covered == set(range(2, 256, 2))
    rotations_used = sorted(set([b % 32 for b in S_BYTES] +
                                [9, sum(S_BYTES) % 32]))
    assert rotations_used == [1, 9, 11, 17, 25, 27]
    for width in (32, 64, 128):
        assert sorted(REST_POS, key=lambda p: p // width) == REST_POS
    rotations_rest = [r for r in range(1, 32)
                      if r not in rotations_used]
    assert len(rotations_rest) == 25
    print("synthetic_controls_ok=True far_shifts=" + str(len(far)) +
          " rotations_rest=" + str(len(rotations_rest)))
    return far, rotations_rest


def family_fold_rotate_rest(streams, rotations_rest):
    # Seat 132's 16 canonical fold bases (all_low/base_low/
    # tone_byte/second_low x block/lane x xor/add), rotated by
    # every nonzero amount seat 132 did not use.
    # Generated = 16 bases x 25 rotations x 2 byte orders = 800.
    bases = 0
    for name, stream in streams:
        if name not in ("all_low", "base_low", "tone_byte",
                        "second_low"):
            continue
        for op in ("xor", "add"):
            for base in (fold32(stream, op),
                         fold32_lane(stream, op)):
                bases += 1
                doubled = base + base
                for rot in rotations_rest:
                    offer_bytes("rest_fold_rotate_rest",
                                doubled[rot:rot + 32])
    assert bases == 16


def stride_starts():
    starts = [0]
    for pos in SEL:
        nxt = pos + 2
        while nxt in SEL:
            nxt += 2
        starts.append(REST_POS.index(nxt))
    starts = sorted(set(starts))
    assert len(starts) == 9
    return starts


def family_stride_reversed(streams):
    # Seat 132's stride grid and starts, streams reversed first
    # (its named residual). Six streams (high_byte/cp_count
    # excluded as in 132) x 10 strides x 9 starts x 2 = 1080.
    starts = stride_starts()
    strides = [2, 3, 4, 5, 7, 8, 9, 11, 13, 15]
    assert len(strides) == 10
    for name, stream in streams:
        if name in ("high_byte", "cp_count"):
            continue
        rev = stream[::-1]
        length = len(rev)
        for stride in strides:
            for start in starts:
                data = bytes(rev[(start + t * stride) % length]
                             for t in range(32))
                offer_bytes("rest_stride_reversed_" + name, data)


def segment_orderings():
    segments = []
    current = []
    for pos in ARM_A_POS:
        if pos in SEL:
            segments.append(current)
            current = []
        else:
            current.append(pos)
    segments.append(current)
    assert len(segments) == 10
    assert sum(len(seg) for seg in segments) == 119
    orderings = [
        ("reverse_segments", list(range(9, -1, -1))),
        ("s_order_segments",
         [0] + [SEL.index(b) + 1 for b in S_BYTES]),
        ("reverse_s_order_segments",
         [0] + [SEL.index(b) + 1 for b in reversed(S_BYTES)]),
        ("gap_desc", sorted(range(10),
                            key=lambda i: -len(segments[i]))),
        ("gap_asc", sorted(range(10),
                           key=lambda i: len(segments[i]))),
    ]
    for _name, order in orderings:
        assert sorted(order) == list(range(10))
    return segments, orderings


def streams_of_positions(positions):
    return [
        ("all_low", low_bytes_of(positions)),
        ("base_low", bytes(BY_POS[p][2][0] & 0xFF
                           for p in positions)),
        ("last_low", bytes(BY_POS[p][2][-1] & 0xFF
                           for p in positions)),
        ("tone_byte", bytes(tone_of(BY_POS[p][2])
                            for p in positions)),
        ("second_low", bytes(
            (BY_POS[p][2][1] & 0xFF)
            if len(BY_POS[p][2]) > 1 else 0
            for p in positions)),
    ]


def family_segment_windows():
    # Circular 32-byte windows of seat 132's five segment-
    # reordered rest streams (it ran first/last/fold only).
    # Per ordering: all_low 384 starts + 4 x 119 = 860 starts;
    # 5 orderings x 860 x 2 byte orders = 8600.
    segments, orderings = segment_orderings()
    for order_name, order in orderings:
        positions = []
        for idx in order:
            positions.extend(segments[idx])
        assert len(positions) == 119
        for stream_name, stream in streams_of_positions(positions):
            assert len(stream) in (119, 384)
            doubled = stream + stream[:31]
            for start in range(len(stream)):
                offer_bytes("segment_window_" + order_name + "_" +
                            stream_name,
                            doubled[start:start + 32])


def family_bitplane_weighted_poly(streams):
    # Rest bit-plane/poly/weighted forms over the five content
    # streams. Bit-planes 5 x 8 x 2 = 80; weighted fold 5 x 2
    # = 10; poly multipliers 31/257: 5 x 2 x 2 = 20. Total 110.
    for name, stream in streams:
        if name not in ("all_low", "base_low", "last_low",
                        "tone_byte", "second_low"):
            continue
        for plane in range(8):
            offer_bytes("rest_bitplane_" + name,
                        bitplane32(stream, plane))
        offer_bytes("rest_weighted_fold", weighted_fold32(stream))
        for multiplier in (31, 257):
            offer_bytes("rest_poly_" + str(multiplier),
                        poly32(stream, multiplier))


def shift_forms(positions, form_names):
    all_low = low_bytes_of(positions)
    forms = {
        "all_low_first32": all_low[:32].ljust(32, b"\x00"),
        "all_low_last32": all_low[-32:].rjust(32, b"\x00"),
        "base_tiled": tile32(bytes(BY_POS[p][2][0] & 0xFF
                                   for p in positions)),
        "last_low_tiled": tile32(bytes(BY_POS[p][2][-1] & 0xFF
                                       for p in positions)),
        "cp_count_tiled": tile32(bytes(CP_LEN[p]
                                       for p in positions)),
    }
    return [(name, forms[name]) for name in form_names]


def family_shift_residual_forms():
    # Seat 127's last-low/cp-count/all-low-last32 forms at the
    # large shifts seat 132 ran in other forms only.
    # 48 shifts x 2 readings x 3 forms x 2 byte orders = 576.
    shifts = [s for s in range(-64, 65, 2) if abs(s) > 16]
    assert len(shifts) == 48
    for shift in shifts:
        for order_name, base_order in (("asc", SEL),
                                       ("sorder", S_BYTES)):
            positions = [((p + shift - 1) % 256) + 1
                         for p in base_order]
            for form_name, data in shift_forms(
                    positions, ("all_low_last32", "last_low_tiled",
                                "cp_count_tiled")):
                offer_bytes("sel9_largeshift_resid_" + order_name +
                            "_" + form_name, data)


def family_far_shifts(far_shifts):
    # All-nine even shifts beyond +-64 to the ring limit, seat
    # 132's two forms. 63 shifts x 2 readings x 2 forms x 2
    # byte orders = 504.
    for shift in far_shifts:
        for order_name, base_order in (("asc", SEL),
                                       ("sorder", S_BYTES)):
            positions = [((p + shift - 1) % 256) + 1
                         for p in base_order]
            assert all(p % 2 == 1 for p in positions)
            for form_name, data in shift_forms(
                    positions, ("all_low_first32", "base_tiled")):
                offer_bytes("sel9_farshift_" + order_name + "_" +
                            form_name, data)


def main():
    started = time.time()
    z = exact_z()
    anchors(z)
    far_shifts, rotations_rest = synthetic_controls()

    assert len(INVENTORY) == 19
    run_rows = [r for r in INVENTORY if r[3] == "run_residual"]
    cert_rows = [r for r in INVENTORY if r[3] != "run_residual"]
    assert len(run_rows) == 6
    assert len(cert_rows) == 13
    for row, place, named_in, disposition, detail in INVENTORY:
        print("elsewhere_row=" + str(row) + " place=" + place +
              " named_in=" + named_in +
              " disposition=" + disposition + " detail=" + detail)

    streams = rest_streams()
    family_fold_rotate_rest(streams, rotations_rest)
    family_stride_reversed(streams)
    family_segment_windows()
    family_bitplane_weighted_poly(streams)
    family_shift_residual_forms()
    family_far_shifts(far_shifts)

    fold_generated = 16 * 25 * 2
    stride_generated = 6 * 10 * 9 * 2
    segment_generated = 5 * (384 + 4 * 119) * 2
    bitplane_generated = 5 * 8 * 2 + 5 * 2 + 5 * 2 * 2
    shift_resid_generated = 48 * 2 * 3 * 2
    farshift_generated = 63 * 2 * 2 * 2
    generated_total = sum(GENERATED.values())
    assert generated_total == (fold_generated + stride_generated +
                               segment_generated +
                               bitplane_generated +
                               shift_resid_generated +
                               farshift_generated)
    assert generated_total == 11670
    assert len(SEEN) <= 15000
    for family in sorted(GENERATED):
        print("family=" + family +
              " generated=" + str(GENERATED[family]))
    print("generated=" + str(generated_total) +
          " fold_rotate_generated=" + str(fold_generated) +
          " stride_reversed_generated=" + str(stride_generated) +
          " segment_window_generated=" + str(segment_generated) +
          " bitplane_weighted_poly_generated=" +
          str(bitplane_generated) +
          " shift_resid_generated=" + str(shift_resid_generated) +
          " farshift_generated=" + str(farshift_generated) +
          " unique=" + str(len(SEEN)) +
          " oracle_muls=" + str(2 * len(SEEN)) +
          " hits=" + str(len(HITS)) +
          " inventory_rows=19 run_rows=6 certificate_rows=13" +
          " elapsed_s=" + format(time.time() - started, ".2f"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
