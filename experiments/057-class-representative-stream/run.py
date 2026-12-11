#!/usr/bin/env python3
"""Seat 057: class representative position stream (Batch 06).

Hypothesis: the secret scalar is assembled from where each row's
equivalence class is represented in the 256-emoji spiral, rather
than from the class identity itself.  Seat 018 read class-id,
occurrence and tone-rank streams; seat 039 read sorted-set gaps;
seat 056 (parallel) reads class size.  None read, per row, the
position of that row's class representative: the first-occurrence
position, the last-occurrence position, the representative's
arm-relative index, or the row's distance to its representative.

Normalizations are the seat 005 / 018 definitions, reimplemented
here so the seat is self-contained: full equivalence (strip skin
tone, variation selector, gender sign + person map, hair and
facing direction; 153 classes in prior seats) and base +
gender-neutral (person-mapped first codepoint only; 129 classes
in prior seats).  The actual distinct counts are printed, not
asserted, so CI reports what this transcription really gives.

Per normalization, six core byte streams get contiguous 32-byte
windows over the full, arm-A, arm-B and reversed scopes, read
big- and little-endian.  Six further representative variants
join the core six for the sel9 forms and the 32-byte column
folds.  Position encodings cover both byte conventions for a
1-based position p in 1..256: p - 1 (0..255) and p mod 256
(position 256 wraps to byte 0).

Every unique scalar in 1..n-1 gets one oracle.mul_jac, checked
as k (x mod n == r, z-free) and as d (compressed point equals
the target pubkey).  A hit prints HIT plus its family labels
only, never the scalar, never a WIF.  Deterministic, pure
stdlib, no hashing of candidates, exit 0 on a clean negative.
No local execution was performed (CI-only law); generated counts
are exact by construction and CI prints unique / hits / elapsed.
"""
import csv
import os
import sys
import time
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
sys.path.insert(0, os.path.join(ROOT, "tools"))
import oracle  # noqa: E402

P, N = oracle.P, oracle.N
HEADER, R_REAL, S_REAL = oracle.decode_signature()
S_BYTES = list(S_REAL.to_bytes(9, "big"))
SEL = sorted(S_BYTES)

ZWJ = 0x200D
VS = (0xFE0E, 0xFE0F)
TONES = range(0x1F3FB, 0x1F400)
HAIR = (0x1F9B0, 0x1F9B1, 0x1F9B2, 0x1F9B3)
GENDER_SIGNS = (0x2640, 0x2642)
DIRECTION = 0x27A1
# Person-equivalence map, identical to seats 005 / 018.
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


# --- transcription ---------------------------------------------------------
def load_rows():
    path = os.path.join(ROOT, "experiments",
                        "002-emoji-transcription", "transcription.csv")
    rows = []
    with open(path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            cps = tuple(int(tok, 16)
                        for tok in row["codepoints_hex"].split())
            rows.append((int(row["index"]), row["arm"].strip(), cps))
    rows.sort(key=lambda r: r[0])
    assert len(rows) == 256, len(rows)
    assert [r[0] for r in rows] == list(range(1, 257))
    assert all(r[1] == ("A" if i % 2 == 0 else "B")
               for i, r in enumerate(rows))
    assert all(len(r[2]) >= 1 for r in rows)
    return rows


ROWS = load_rows()
BY_POS = dict((r[0], r) for r in ROWS)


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


def anchors():
    """H controls: the proven sel9 reading must reproduce exactly."""
    sel_rows = [BY_POS[p] for p in SEL]
    claimed_h = bytes.fromhex(oracle.PUZZLE["community_point_claim"])
    assert HEADER == 39, HEADER
    assert len(S_BYTES) == 9 and len(set(S_BYTES)) == 9
    assert all(b % 2 == 1 for b in S_BYTES), "s bytes all odd"
    assert all(BY_POS[p][1] == "A" for p in SEL), "sel9 all arm A"
    assert len(claimed_h) == 33 and claimed_h[0] in (2, 3)
    body = low_bytes(sel_rows)
    assert len(body) == 32, len(body)
    assert body == claimed_h[1:], "sel9 body equals claimed H body"
    assert on_curve_body(body), "H body on curve"
    assert oracle.compress(oracle.decompress(claimed_h)) == claimed_h
    assert oracle.mul_jac(1) == oracle.G
    assert oracle.compress(oracle.mul_jac(1)) == bytes.fromhex(
        "0279be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798")
    assert not oracle.is_hit(1)
    print("anchor_ok=True sel=%s h_body_len=32 h_on_curve=True"
          % ",".join(str(p) for p in SEL))


# --- normalizations (seat 005 / 018 definitions) ---------------------------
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


NORMS = [
    ("full", full_equivalence, 153),
    ("base_gender", base_gender_neutral, 129),
]

CORE_KINDS = (
    "first_minus1", "first_mod256",
    "last_minus1", "last_mod256",
    "rep_arm_idx0", "dist_to_first",
)
EXTRA_KINDS = (
    "rep_arm_idx1", "last_rep_arm_idx0", "last_rep_arm_idx1",
    "dist_to_last", "signed_dist_first_mod256",
    "signed_dist_last_mod256",
)


def representative_streams(norm_name, fn, prior_distinct):
    """Return {kind: 256-byte stream} for one normalization.

    For the row at 1-based position p whose class occurs at
    positions members (ascending), first = members[0] is the
    representative and last = members[-1].  The representative
    arm-relative index is (first - 1) // 2: arm A holds the odd
    positions and arm B the even ones, so this is the index of
    the representative within its own arm, 0-based.
    """
    keys = [fn(r[2]) for r in ROWS]
    groups = defaultdict(list)
    for i, key in enumerate(keys):
        groups[key].append(i + 1)
    assert sorted(p for members in groups.values() for p in members) \
        == list(range(1, 257)), "classes partition the positions"

    values = dict((kind, []) for kind in CORE_KINDS + EXTRA_KINDS)
    for i, key in enumerate(keys):
        pos = i + 1
        members = groups[key]
        first, last = members[0], members[-1]
        assert first <= pos <= last
        assert keys[first - 1] == key and keys[last - 1] == key
        values["first_minus1"].append(first - 1)
        values["first_mod256"].append(first % 256)
        values["last_minus1"].append(last - 1)
        values["last_mod256"].append(last % 256)
        values["rep_arm_idx0"].append((first - 1) // 2)
        values["dist_to_first"].append(pos - first)
        values["rep_arm_idx1"].append((first - 1) // 2 + 1)
        values["last_rep_arm_idx0"].append((last - 1) // 2)
        values["last_rep_arm_idx1"].append((last - 1) // 2 + 1)
        values["dist_to_last"].append(last - pos)
        values["signed_dist_first_mod256"].append((first - pos) % 256)
        values["signed_dist_last_mod256"].append((pos - last) % 256)

    streams = {}
    for kind in CORE_KINDS + EXTRA_KINDS:
        vals = values[kind]
        assert len(vals) == 256
        assert all(0 <= v <= 255 for v in vals), kind
        streams[kind] = bytes(vals)

    sizes = Counter(len(m) for m in groups.values())
    print("norm=%s distinct_actual=%d distinct_prior=%d "
          "repeat_positions=%d max_class_size=%d size_dist=%s"
          % (norm_name, len(groups), prior_distinct,
             256 - len(groups), max(sizes),
             ",".join("%dx%d" % (s, sizes[s]) for s in sorted(sizes))))
    return streams


def scopes(stream):
    """Full / arm / reversed views of a 256-byte stream."""
    assert len(stream) == 256
    arm_a = stream[0::2]
    arm_b = stream[1::2]
    assert len(arm_a) == 128 and len(arm_b) == 128
    return [
        ("full", stream),
        ("armA", arm_a),
        ("armB", arm_b),
        ("full_rev", stream[::-1]),
        ("armA_rev", arm_a[::-1]),
        ("armB_rev", arm_b[::-1]),
    ]


def dedup_identity_control(stream):
    """Reversed-scope windows are the forward windows byte-reversed,
    so a reversed window read big-endian is the same scalar as the
    matching forward window read little-endian (and vice versa).
    Generating both is coverage bookkeeping; dedup collapses them.
    The same holds for the column folds below.  Checked here on
    one stream so the unique-count bound in FINDINGS.md is honest.
    """
    fwd_le = set()
    fwd_be = set()
    for start in range(len(stream) - 31):
        window = stream[start:start + 32]
        fwd_be.add(int.from_bytes(window, "big"))
        fwd_le.add(int.from_bytes(window, "little"))
    rev = stream[::-1]
    rev_be = set()
    rev_le = set()
    for start in range(len(rev) - 31):
        window = rev[start:start + 32]
        rev_be.add(int.from_bytes(window, "big"))
        rev_le.add(int.from_bytes(window, "little"))
    assert rev_be == fwd_le and rev_le == fwd_be
    print("dedup_identity_ok=True reversed_windows_equal_forward_le_be")


# --- candidate collection --------------------------------------------------
CANDIDATES = {}          # scalar -> set of detailed family labels
GENERATED = Counter()    # coarse family -> generated count
SKIPPED = [0]            # generated scalars outside 1..n-1


def offer(coarse, label, value):
    GENERATED[coarse] += 1
    if value < 1 or value >= N:
        SKIPPED[0] += 1
        return
    labels = CANDIDATES.get(value)
    if labels is None:
        CANDIDATES[value] = set([label])
    else:
        labels.add(label)


def offer_bytes(coarse, label, data):
    offer(coarse, label + ":be", int.from_bytes(data, "big"))
    offer(coarse, label + ":le", int.from_bytes(data, "little"))


def tile(data, length=32):
    assert len(data) >= 1
    return bytes(data[i % len(data)] for i in range(length))


def fold32(stream, mode):
    """Column fold of an exact multiple of 32 bytes down to 32."""
    assert len(stream) % 32 == 0
    out = bytearray(32)
    for i, b in enumerate(stream):
        if mode == "xor":
            out[i % 32] ^= b
        elif mode == "add":
            out[i % 32] = (out[i % 32] + b) & 0xFF
        else:
            raise ValueError(mode)
    return bytes(out)


def collect(all_streams):
    sel_idx = [p - 1 for p in SEL]
    sorder_idx = [p - 1 for p in S_BYTES]
    for norm_name, streams in all_streams:
        # Windows: core kinds only, every scope, both endians.
        for kind in CORE_KINDS:
            for scope_name, scoped in scopes(streams[kind]):
                label = "window:" + norm_name + ":" + kind \
                    + ":" + scope_name
                for start in range(len(scoped) - 31):
                    offer_bytes("window", label,
                                scoped[start:start + 32])
        # Sel9 forms and folds: core + extra kinds.
        for kind in CORE_KINDS + EXTRA_KINDS:
            stream = streams[kind]
            picked_asc = bytes(stream[i] for i in sel_idx)
            picked_sorder = bytes(stream[i] for i in sorder_idx)
            assert len(picked_asc) == 9 and len(picked_sorder) == 9
            base = "sel9:" + norm_name + ":" + kind
            offer_bytes("sel9", base + ":asc_tiled32", tile(picked_asc))
            offer_bytes("sel9", base + ":sorder_tiled32",
                        tile(picked_sorder))
            offer_bytes("sel9", base + ":asc_exact9", picked_asc)
            offer_bytes("sel9", base + ":sorder_exact9", picked_sorder)
            for scope_name, scoped in scopes(stream):
                for mode in ("xor", "add"):
                    label = "fold:" + norm_name + ":" + kind \
                        + ":" + scope_name + ":" + mode
                    offer_bytes("fold", label, fold32(scoped, mode))


def main():
    started = time.time()
    anchors()
    all_streams = []
    for norm_name, fn, prior_distinct in NORMS:
        streams = representative_streams(norm_name, fn, prior_distinct)
        all_streams.append((norm_name, streams))
    dedup_identity_control(all_streams[0][1][CORE_KINDS[0]])

    collect(all_streams)

    # Exact generated counts by construction:
    #   window: 2 norms x 6 core kinds x (225 + 97 + 97) x 2
    #           (forward + reversed scopes) x 2 endians = 20,112
    #   sel9:   2 norms x 12 kinds x 4 forms x 2 endians = 192
    #   fold:   2 norms x 12 kinds x 6 scopes x 2 modes
    #           x 2 endians = 576
    assert GENERATED["window"] == 20112, GENERATED["window"]
    assert GENERATED["sel9"] == 192, GENERATED["sel9"]
    assert GENERATED["fold"] == 576, GENERATED["fold"]
    total_generated = sum(GENERATED.values())
    assert total_generated == 20880, total_generated
    assert 0 < len(CANDIDATES) <= total_generated

    hits = 0
    muls = 0
    for value, labels in CANDIDATES.items():
        muls += 1
        point = oracle.mul_jac(value)
        is_k = (point[0] % N) == R_REAL
        is_d = oracle.compress(point) == oracle.TARGET_PUBKEY
        if is_k or is_d:
            hits += 1
            print("HIT as_k=%s as_d=%s families=%s"
                  % (is_k, is_d, ",".join(sorted(labels))))
    assert muls == len(CANDIDATES)

    for coarse in ("window", "sel9", "fold"):
        print("family=%s generated=%d" % (coarse, GENERATED[coarse]))
    print("total_generated=%d total_unique=%d skipped_out_of_range=%d "
          "oracle_muls=%d hits=%d elapsed=%.2fs"
          % (total_generated, len(CANDIDATES), SKIPPED[0], muls, hits,
             time.time() - started))
    if hits:
        print("HIT")
    else:
        print("hits=0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
