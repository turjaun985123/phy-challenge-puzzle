#!/usr/bin/env python3
"""Seat 096: equivalence-class representative GLYPH stream (Batch 10).

Distinction from the neighbouring class seats, stated plainly:
  - seat 056 emitted, per row, the SIZE of the row's class;
  - seat 057 emitted, per row, the POSITION of the class
    representative (first/last occurrence, arm index, distance);
  - this seat emits, per row, the representative member's actual
    GLYPH bytes: codepoint low bytes of the chosen member glyph.
Position is never emitted as a standalone byte here (that is
057, dead).  Position only (a) selects which member represents
the class, (b) orders the compressed class sequence, and
(c) appears XOR-masked into one glyph byte kind, a combined
form neither 056 nor 057 generated.

Classes are the seat 005 definitions, reimplemented so the seat
is self-contained: full equivalence (strip skin tone, variation
selector, gender sign + person map, hair, facing direction;
153 classes in prior seats) and base + gender-neutral
(person-mapped first codepoint only; 129 classes in prior
seats).  Actual distinct counts are printed, not asserted.

For each normalization and each representative choice --
first (earliest member position), min (member whose codepoint
tuple is lexicographically smallest, earliest position breaks
ties), max (lexicographically largest, earliest breaks ties) --
four per-row byte kinds are built over the 256 rows:
  rep_first_low        low byte of the representative glyph's
                       first codepoint
  rep_last_low         low byte of its last codepoint
  rep_sum_low          sum of its codepoint low bytes mod 256
  rep_first_low_xor_pos  rep_first_low XOR (representative
                       position - 1)
plus the variable-length concatenation of ALL codepoint low
bytes of the representative glyph, per row in transcription
order (the same byte reading that builds the sel9 H body).

Compressed class sequences: one entry per class, classes in
first-occurrence order (ascending first member position), the
same four byte kinds and the same all-low-bytes concatenation,
so the sequence length is the distinct-class count (or the
concatenated glyph length), not 256.

Assemblies: contiguous 32-byte windows (full / arm A / arm B
scopes for per-row kinds; forward only for concatenations and
compressed sequences -- reversed scopes are not generated
because a reversed window read big-endian is the forward
window read little-endian, seat 057's dedup identity), sel9
forms, cyclic XOR/additive folds to 32 bytes, and whole-
sequence integers mod n for the compressed sequences.  Every
unique scalar in 1..n-1 gets one oracle.mul_jac, checked as
k (x mod n == r, z-free) and as d (compressed point equals
the target pubkey).  A hit prints HIT plus family labels only,
never the scalar, never a WIF.  Deterministic, pure stdlib,
no hashing of candidates, exit 0 on a clean negative.  No
local execution was performed (CI-only law); fixed generated
counts are exact by construction, variable-length families
are asserted against their length formulas, and CI prints
unique / hits / elapsed.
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
# Person-equivalence map, identical to seats 005 / 018 / 057.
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

CHOICES = ("first", "min", "max")
KINDS = ("rep_first_low", "rep_last_low", "rep_sum_low",
         "rep_first_low_xor_pos")
WINDOW_KINDS = ("rep_first_low", "rep_first_low_xor_pos")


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
CPS_BY_POS = dict((r[0], r[2]) for r in ROWS)


def low_bytes_of(cps):
    return bytes(cp & 0xFF for cp in cps)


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
    body = b"".join(low_bytes_of(r[2]) for r in sel_rows)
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


# --- normalizations (seat 005 / 018 / 057 definitions) ---------------------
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


# --- representative selection ----------------------------------------------
def choose_rep(members, cps_by_pos, choice):
    """Representative position for one class.

    members: ascending 1-based positions.  first = earliest
    member; min / max = member whose codepoint tuple is
    lexicographically smallest / largest, earliest position
    breaking ties.
    """
    assert len(members) >= 1
    if choice == "first":
        return members[0]
    if choice == "min":
        return min(members, key=lambda p: (cps_by_pos[p], p))
    if choice == "max":
        return max(members, key=lambda p: (cps_by_pos[p], -p))
    raise ValueError(choice)


def synthetic_control():
    """Labelled synthetic check of the selection logic only."""
    fake = {1: (0x1F600, 0x1F3FB), 2: (0x1F600,), 3: (0x1F601,),
            4: (0x1F600,)}
    members = [1, 2, 4]
    assert choose_rep(members, fake, "first") == 1
    # (0x1F600,) is a proper prefix of (0x1F600, 0x1F3FB), so it
    # is lexicographically smaller; earliest of the two ties wins.
    assert choose_rep(members, fake, "min") == 2
    assert choose_rep(members, fake, "max") == 1
    assert choose_rep([3], fake, "min") == 3
    assert choose_rep([3], fake, "max") == 3
    print("synthetic_control_ok=True first_min_max_selection")


def kind_bytes(rep_pos, rep_cps):
    """The four byte kinds for one representative glyph."""
    lows = low_bytes_of(rep_cps)
    assert len(lows) >= 1
    return {
        "rep_first_low": lows[0],
        "rep_last_low": lows[-1],
        "rep_sum_low": sum(lows) % 256,
        "rep_first_low_xor_pos": lows[0] ^ (rep_pos - 1),
    }


def build_config(norm_name, fn, prior_distinct, choice):
    """All streams for one (normalization, choice) pair."""
    keys = [fn(r[2]) for r in ROWS]
    groups = defaultdict(list)
    for i, key in enumerate(keys):
        groups[key].append(i + 1)
    assert sorted(p for members in groups.values() for p in members) \
        == list(range(1, 257)), "classes partition the positions"

    # Compressed order: classes by first occurrence.
    class_order = sorted(groups.keys(),
                         key=lambda k: groups[k][0])
    firsts = [groups[k][0] for k in class_order]
    assert firsts == sorted(firsts)
    assert len(set(firsts)) == len(class_order) == len(groups)

    rep_of_key = {}
    for key in class_order:
        rep = choose_rep(groups[key], CPS_BY_POS, choice)
        assert rep in groups[key]
        assert keys[rep - 1] == key, "representative is in its class"
        rep_of_key[key] = rep
    assert len(set(rep_of_key.values())) == len(groups), \
        "one representative position per class, all distinct"
    differs = sum(1 for key in class_order
                  if rep_of_key[key] != groups[key][0])

    # Per-row streams, transcription order.
    row_values = dict((kind, []) for kind in KINDS)
    row_concat = bytearray()
    for i, key in enumerate(keys):
        rep = rep_of_key[key]
        vals = kind_bytes(rep, CPS_BY_POS[rep])
        for kind in KINDS:
            row_values[kind].append(vals[kind])
        row_concat += low_bytes_of(CPS_BY_POS[rep])
    row_streams = {}
    for kind in KINDS:
        assert len(row_values[kind]) == 256
        assert all(0 <= v <= 255 for v in row_values[kind]), kind
        row_streams[kind] = bytes(row_values[kind])

    # Compressed streams, first-occurrence class order.
    comp_values = dict((kind, []) for kind in KINDS)
    comp_concat = bytearray()
    for key in class_order:
        rep = rep_of_key[key]
        vals = kind_bytes(rep, CPS_BY_POS[rep])
        for kind in KINDS:
            comp_values[kind].append(vals[kind])
        comp_concat += low_bytes_of(CPS_BY_POS[rep])
    comp_streams = {}
    for kind in KINDS:
        assert len(comp_values[kind]) == len(groups)
        comp_streams[kind] = bytes(comp_values[kind])

    # Representative glyphs at the sel9 positions, concatenated
    # low bytes in ascending sel9 order (H-reading analogue).
    sel9_concat = b"".join(
        low_bytes_of(CPS_BY_POS[rep_of_key[keys[p - 1]]])
        for p in SEL)
    assert len(sel9_concat) >= 9

    sizes = Counter(len(m) for m in groups.values())
    print("norm=%s choice=%s distinct_actual=%d distinct_prior=%d "
          "max_class_size=%d size_dist=%s rep_differs_from_first=%d "
          "row_concat_len=%d comp_len=%d comp_concat_len=%d "
          "sel9_concat_len=%d"
          % (norm_name, choice, len(groups), prior_distinct,
             max(sizes),
             ",".join("%dx%d" % (s, sizes[s]) for s in sorted(sizes)),
             differs, len(row_concat), len(groups),
             len(comp_concat), len(sel9_concat)))
    return {
        "norm": norm_name,
        "choice": choice,
        "row_streams": row_streams,
        "row_concat": bytes(row_concat),
        "comp_streams": comp_streams,
        "comp_concat": bytes(comp_concat),
        "sel9_concat": sel9_concat,
    }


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


def offer_windows(coarse, label, seq):
    assert len(seq) >= 32, label
    for start in range(len(seq) - 31):
        offer_bytes(coarse, label, seq[start:start + 32])


def tile(data, length=32):
    assert len(data) >= 1
    return bytes(data[i % len(data)] for i in range(length))


def fold32(seq, mode):
    """Cyclic column fold of any length down to 32 bytes."""
    assert len(seq) >= 1
    out = bytearray(32)
    for i, b in enumerate(seq):
        if mode == "xor":
            out[i % 32] ^= b
        elif mode == "add":
            out[i % 32] = (out[i % 32] + b) & 0xFF
        else:
            raise ValueError(mode)
    return bytes(out)


def collect(configs):
    sel_idx = [p - 1 for p in SEL]
    sorder_idx = [p - 1 for p in S_BYTES]
    for cfg in configs:
        base = cfg["norm"] + ":" + cfg["choice"]
        # Per-row windows: the two core kinds, full/arm scopes.
        for kind in WINDOW_KINDS:
            stream = cfg["row_streams"][kind]
            assert len(stream) == 256
            offer_windows("row_window",
                          "row_window:" + base + ":" + kind + ":full",
                          stream)
            offer_windows("row_window",
                          "row_window:" + base + ":" + kind + ":armA",
                          stream[0::2])
            offer_windows("row_window",
                          "row_window:" + base + ":" + kind + ":armB",
                          stream[1::2])
        # Per-row sel9 forms and folds: all four kinds.
        for kind in KINDS:
            stream = cfg["row_streams"][kind]
            picked_asc = bytes(stream[i] for i in sel_idx)
            picked_sorder = bytes(stream[i] for i in sorder_idx)
            assert len(picked_asc) == 9 and len(picked_sorder) == 9
            label = "row_sel9:" + base + ":" + kind
            offer_bytes("row_sel9", label + ":asc_tiled32",
                        tile(picked_asc))
            offer_bytes("row_sel9", label + ":sorder_tiled32",
                        tile(picked_sorder))
            offer_bytes("row_sel9", label + ":asc_exact9", picked_asc)
            offer_bytes("row_sel9", label + ":sorder_exact9",
                        picked_sorder)
            for scope_name, scoped in (("full", stream),
                                       ("armA", stream[0::2]),
                                       ("armB", stream[1::2])):
                for mode in ("xor", "add"):
                    offer_bytes(
                        "row_fold",
                        "row_fold:" + base + ":" + kind + ":"
                        + scope_name + ":" + mode,
                        fold32(scoped, mode))
        # All-low-bytes representative glyph concatenation,
        # per row in transcription order: windows, plus the
        # sel9 concatenation and folds as extra forms.
        offer_windows("glyph_concat_window",
                      "glyph_concat_window:" + base,
                      cfg["row_concat"])
        offer_bytes("glyph_concat_extra",
                    "glyph_concat_extra:" + base + ":sel9_exact",
                    cfg["sel9_concat"])
        offer_bytes("glyph_concat_extra",
                    "glyph_concat_extra:" + base + ":sel9_tiled32",
                    tile(cfg["sel9_concat"]))
        for mode in ("xor", "add"):
            offer_bytes("glyph_concat_extra",
                        "glyph_concat_extra:" + base + ":fold:" + mode,
                        fold32(cfg["row_concat"], mode))
        # Compressed class sequence, first-occurrence order:
        # windows per kind, whole-sequence integer mod n and
        # folds; same for the compressed glyph concatenation.
        for kind in KINDS:
            seq = cfg["comp_streams"][kind]
            offer_windows("compressed_window",
                          "compressed_window:" + base + ":" + kind,
                          seq)
            label = "compressed_extra:" + base + ":" + kind
            offer("compressed_extra", label + ":whole_be",
                  int.from_bytes(seq, "big") % N)
            offer("compressed_extra", label + ":whole_le",
                  int.from_bytes(seq, "little") % N)
            for mode in ("xor", "add"):
                offer_bytes("compressed_extra",
                            label + ":fold:" + mode,
                            fold32(seq, mode))
        offer_windows("compressed_concat_window",
                      "compressed_concat_window:" + base,
                      cfg["comp_concat"])
        label = "compressed_extra:" + base + ":concat"
        offer("compressed_extra", label + ":whole_be",
              int.from_bytes(cfg["comp_concat"], "big") % N)
        offer("compressed_extra", label + ":whole_le",
              int.from_bytes(cfg["comp_concat"], "little") % N)
        for mode in ("xor", "add"):
            offer_bytes("compressed_extra",
                        label + ":fold:" + mode,
                        fold32(cfg["comp_concat"], mode))


def main():
    started = time.time()
    anchors()
    synthetic_control()
    configs = []
    for norm_name, fn, prior_distinct in NORMS:
        for choice in CHOICES:
            configs.append(build_config(norm_name, fn,
                                        prior_distinct, choice))
    assert len(configs) == 6

    collect(configs)

    # Fixed generated counts, exact by construction:
    #   row_window: 6 configs x 2 kinds x (225 + 97 + 97)
    #               windows x 2 endians = 10,056
    #   row_sel9:   6 configs x 4 kinds x 4 forms x 2 = 192
    #   row_fold:   6 configs x 4 kinds x 3 scopes x 2 modes
    #               x 2 endians = 288
    #   glyph_concat_extra: 6 configs x (sel9 exact/tiled
    #               + 2 folds) x 2 endians = 48
    #   compressed_extra: 6 configs x (4 kinds + concat)
    #               x (2 whole + 2 folds x 2 endians) = 180
    assert GENERATED["row_window"] == 10056, GENERATED["row_window"]
    assert GENERATED["row_sel9"] == 192, GENERATED["row_sel9"]
    assert GENERATED["row_fold"] == 288, GENERATED["row_fold"]
    assert GENERATED["glyph_concat_extra"] == 48, \
        GENERATED["glyph_concat_extra"]
    assert GENERATED["compressed_extra"] == 180, \
        GENERATED["compressed_extra"]
    # Variable-length families, asserted against their length
    # formulas (window count = length - 31, times 2 endians).
    expect_glyph = sum(2 * (len(cfg["row_concat"]) - 31)
                       for cfg in configs)
    assert GENERATED["glyph_concat_window"] == expect_glyph, \
        (GENERATED["glyph_concat_window"], expect_glyph)
    expect_comp = sum(2 * (len(cfg["comp_streams"][kind]) - 31)
                      for cfg in configs for kind in KINDS)
    assert GENERATED["compressed_window"] == expect_comp, \
        (GENERATED["compressed_window"], expect_comp)
    expect_comp_concat = sum(2 * (len(cfg["comp_concat"]) - 31)
                             for cfg in configs)
    assert GENERATED["compressed_concat_window"] == \
        expect_comp_concat, \
        (GENERATED["compressed_concat_window"], expect_comp_concat)

    total_generated = sum(GENERATED.values())
    assert 0 < len(CANDIDATES) <= total_generated

    hits = 0
    k_matches = 0
    muls = 0
    for value, labels in CANDIDATES.items():
        muls += 1
        point = oracle.mul_jac(value)
        is_k = (point[0] % N) == R_REAL
        is_d = oracle.compress(point) == oracle.TARGET_PUBKEY
        if is_k:
            k_matches += 1
            # z from oracle.SIGNED_TEXT; exact signed-byte layout
            # is unproven, so this derived-d check is labelled
            # as such and never prints any scalar.
            z = oracle.message_z(oracle.SIGNED_TEXT)
            derived = oracle.inv(R_REAL, N) * (S_REAL * value - z) % N
            muls += 1
            derived_is_d = 1 <= derived < N and \
                oracle.compress(oracle.mul_jac(derived)) == \
                oracle.TARGET_PUBKEY
            print("K_MATCH derived_d_hit=%s z_layout_unproven=True "
                  "families=%s"
                  % (derived_is_d, ",".join(sorted(labels))))
        if is_k or is_d:
            hits += 1
            print("HIT as_k=%s as_d=%s families=%s"
                  % (is_k, is_d, ",".join(sorted(labels))))
    assert muls >= len(CANDIDATES)

    for coarse in ("row_window", "row_sel9", "row_fold",
                   "glyph_concat_window", "glyph_concat_extra",
                   "compressed_window", "compressed_concat_window",
                   "compressed_extra"):
        print("family=%s generated=%d" % (coarse, GENERATED[coarse]))
    print("generated=%d unique=%d skipped_out_of_range=%d "
          "oracle_muls=%d k_matches=%d hits=%d elapsed=%.2fs"
          % (total_generated, len(CANDIDATES), SKIPPED[0], muls,
             k_matches, hits, time.time() - started))
    if hits:
        print("HIT")
    else:
        print("hits=0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
