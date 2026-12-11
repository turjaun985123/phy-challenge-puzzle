#!/usr/bin/env python3
"""Seat 054 (Batch 06): r / hash160 / pubkey-x bytes as position
selectors, in the same role the 9 significant s-bytes play for sel9.

Families:
  A byte selectors: source bytes as 1-based row positions under
    skip0 / wrap0->256 / shift-mod256 maps, in given / ascending /
    descending / reverse-given order; selected rows' codepoint low
    bytes (all / first-only / last-only per row) concatenated, then
    scalar forms pad/tile/truncate/fold to 32 bytes, BE and LE, plus
    the raw stream as an integer mod N in both endians.
  B nibble selectors: hi/lo nibbles (both orders) mapped to rows
    n+1, n*16+1, (n+1)*16; given / ascending order; reduced forms.
  C byte-pair selectors: adjacent pairs (overlapping and
    non-overlapping) combined add/sub/xor/mul mod 256, then skip0 /
    wrap0->256 maps; given / ascending order; reduced forms.
  D selector bytes as pads: xor / bytewise add / bytewise sub both
    ways / integer add / integer sub over the H body and sel9-derived
    bases, pad aligned by tile / reversed tile / left-zero /
    right-zero; BE and LE.
  E direct selector scalars: source bytes raw / tiled / reversed,
    BE and LE (control family).

Every unique scalar is checked once with mul_jac both as k
(x mod N == r, z-free) and as d (compressed point == target pubkey).
A hit prints HIT plus its family label only, never the scalar.

Pure stdlib, deterministic, no network. CI only; not run locally.
Raw candidate count is 5538 by construction (see FINDINGS.md), so
unique muls are at most 5538, inside the 6000 budget.
"""
import csv
import glob
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "tools"))
import oracle  # noqa: E402

N = oracle.N
TARGET = oracle.TARGET_PUBKEY

R_BYTES = bytes.fromhex(
    "4775bc7c8b5905e441664185f426656bbc8e05c0e780e02f1f9b3c940d06b2f8")
HASH160_BYTES = bytes.fromhex("1866a383a757092447cd64051779c1dc6c16e7a5")
PUBX_BYTES = bytes.fromhex(
    "425afdd1716149faf414b6fdb96d5e7afc8ce42496042f4df559c80a7c6650eb")
S_BYTES = bytes.fromhex("5b890b292ba1abd9b1")
H_BODY = bytes.fromhex(
    "1dffd7ff0d400f0afcc3fdcefc0d400f0da10f3a390f77ff0d400f68fe0d080f")
SEL9_POSITIONS = [11, 41, 43, 91, 137, 161, 171, 177, 217]

SOURCES = [("r", R_BYTES), ("hash160", HASH160_BYTES),
           ("pubx", PUBX_BYTES)]

FAMILY_NAMES = ["A_byte_selectors", "B_nibble_selectors",
                "C_pair_selectors", "D_selector_pads",
                "E_direct_scalars"]


def load_rows():
    """Transcription rows 1..256 as codepoint lists, from seat 002 CSV."""
    pattern = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "..", "002-*", "transcription.csv")
    paths = sorted(glob.glob(pattern))
    assert len(paths) == 1, paths
    with open(paths[0], newline="", encoding="utf-8") as f:
        records = list(csv.DictReader(f))
    assert len(records) == 256, len(records)
    rows = []
    for rec in records:
        index = int(rec["index"])
        cps = [int(tok, 16) for tok in rec["codepoints_hex"].split()]
        assert cps, index
        rows.append((index, cps))
    rows.sort(key=lambda item: item[0])
    assert [index for index, _cps in rows] == list(range(1, 257))
    return [cps for _index, cps in rows]


ROWS = load_rows()
ALL_LOW = [bytes(cp & 0xFF for cp in cps) for cps in ROWS]
FIRST_LOW = [bytes([cps[0] & 0xFF]) for cps in ROWS]
LAST_LOW = [bytes([cps[-1] & 0xFF]) for cps in ROWS]


def positions_from_bytes(seq, map_name):
    if map_name == "skip0":
        return [b for b in seq if b != 0]
    if map_name == "wrap0_256":
        return [b if b != 0 else 256 for b in seq]
    if map_name == "shift_mod256":
        return [(b % 256) + 1 for b in seq]
    raise ValueError(map_name)


def order_positions(positions, order_name):
    if order_name == "given":
        return list(positions)
    if order_name == "ascending":
        return sorted(positions)
    if order_name == "descending":
        return sorted(positions, reverse=True)
    if order_name == "reverse_given":
        return list(reversed(positions))
    raise ValueError(order_name)


def streams_for(positions, kinds):
    tables = {"all_low": ALL_LOW, "first_low": FIRST_LOW,
              "last_low": LAST_LOW}
    out = []
    for kind in kinds:
        table = tables[kind]
        out.append((kind, b"".join(table[p - 1] for p in positions)))
    return out


def byte_forms(stream, full):
    """(name, bytes) scalar byte forms; full set or reduced set."""
    if not stream:
        return []
    tile = (stream * ((32 // len(stream)) + 1))[:32]
    fold_xor = bytearray(32)
    for i, b in enumerate(stream):
        fold_xor[i % 32] ^= b
    forms = [("trunc_first32", stream[:32]),
             ("trunc_last32", stream[-32:]),
             ("tile32", tile),
             ("fold_xor32", bytes(fold_xor))]
    if full:
        fold_add = bytearray(32)
        for i, b in enumerate(stream):
            fold_add[i % 32] = (fold_add[i % 32] + b) & 0xFF
        forms += [("pad_right_zero32", stream[:32].ljust(32, b"\x00")),
                  ("pad_left_zero32", stream[:32].rjust(32, b"\x00")),
                  ("pad_right_ff32", stream[:32].ljust(32, b"\xff")),
                  ("pad_left_ff32", stream[:32].rjust(32, b"\xff")),
                  ("fold_add32", bytes(fold_add))]
    return forms


class Collector(object):
    def __init__(self):
        self.seen = {}
        self.stats = {}
        for name in FAMILY_NAMES:
            self.stats[name] = {"raw": 0, "new_unique": 0,
                                "duplicate": 0, "skipped_zero": 0,
                                "hits_k": 0, "hits_d": 0}

    def add(self, value, family, label):
        st = self.stats[family]
        st["raw"] += 1
        v = value % N
        if v == 0:
            st["skipped_zero"] += 1
            return
        if v in self.seen:
            st["duplicate"] += 1
            return
        self.seen[v] = (family, label)
        st["new_unique"] += 1

    def add_stream(self, stream, family, label, full):
        for form_name, form in byte_forms(stream, full):
            for endian in ("big", "little"):
                self.add(int.from_bytes(form, endian), family,
                          label + "|" + form_name + "|" + endian)
        for endian in ("big", "little"):
            self.add(int.from_bytes(stream, endian), family,
                     label + "|raw_mod_n|" + endian)


def family_a(col):
    family = "A_byte_selectors"
    for src_name, src in SOURCES:
        for map_name in ("skip0", "wrap0_256", "shift_mod256"):
            base_positions = positions_from_bytes(src, map_name)
            for order_name in ("given", "ascending", "descending",
                               "reverse_given"):
                positions = order_positions(base_positions, order_name)
                label = "|".join([family, src_name, map_name, order_name])
                kinds = ("all_low", "first_low", "last_low")
                for kind, stream in streams_for(positions, kinds):
                    col.add_stream(stream, family, label + "|" + kind,
                                   full=True)


def family_b(col):
    family = "B_nibble_selectors"
    for src_name, src in SOURCES:
        for nib_order in ("hi_lo", "lo_hi"):
            nibbles = []
            for b in src:
                if nib_order == "hi_lo":
                    nibbles += [b >> 4, b & 0x0F]
                else:
                    nibbles += [b & 0x0F, b >> 4]
            maps = [("nib_plus1", [n + 1 for n in nibbles]),
                    ("nib_block_start", [n * 16 + 1 for n in nibbles]),
                    ("nib_block_end", [(n + 1) * 16 for n in nibbles])]
            for map_name, base_positions in maps:
                for order_name in ("given", "ascending"):
                    positions = order_positions(base_positions, order_name)
                    label = "|".join([family, src_name, nib_order,
                                      map_name, order_name])
                    for kind, stream in streams_for(
                            positions, ("all_low", "first_low")):
                        col.add_stream(stream, family,
                                       label + "|" + kind, full=False)


def family_c(col):
    family = "C_pair_selectors"
    for src_name, src in SOURCES:
        pairings = [("overlap", list(zip(src, src[1:]))),
                    ("nonoverlap",
                     [(src[i], src[i + 1])
                      for i in range(0, len(src) - 1, 2)])]
        for pairing_name, pairs in pairings:
            ops = [("add", [(a + b) % 256 for a, b in pairs]),
                   ("sub", [(a - b) % 256 for a, b in pairs]),
                   ("xor", [a ^ b for a, b in pairs]),
                   ("mul", [(a * b) % 256 for a, b in pairs])]
            for op_name, seq in ops:
                for map_name in ("skip0", "wrap0_256"):
                    base_positions = positions_from_bytes(seq, map_name)
                    for order_name in ("given", "ascending"):
                        positions = order_positions(base_positions,
                                                    order_name)
                        label = "|".join([family, src_name, pairing_name,
                                          op_name, map_name, order_name])
                        for kind, stream in streams_for(
                                positions, ("all_low", "first_low")):
                            col.add_stream(stream, family,
                                           label + "|" + kind, full=False)


def tile32(data):
    return (data * ((32 // len(data)) + 1))[:32]


def family_d(col, bases):
    family = "D_selector_pads"
    for base_name, base in bases:
        assert len(base) == 32, base_name
        base_int = int.from_bytes(base, "big")
        for src_name, src in SOURCES:
            aligns = [("tile", tile32(src)),
                      ("rev_tile", tile32(src[::-1])),
                      ("left_zero", src.rjust(32, b"\x00")),
                      ("right_zero", src.ljust(32, b"\x00"))]
            for align_name, pad in aligns:
                assert len(pad) == 32, align_name
                pad_int = int.from_bytes(pad, "big")
                forms = [
                    ("xor", bytes(a ^ b for a, b in zip(base, pad))),
                    ("byte_add",
                     bytes((a + b) & 0xFF for a, b in zip(base, pad))),
                    ("byte_sub",
                     bytes((a - b) & 0xFF for a, b in zip(base, pad))),
                    ("byte_rsub",
                     bytes((b - a) & 0xFF for a, b in zip(base, pad))),
                    ("int_add",
                     ((base_int + pad_int) % (1 << 256)).to_bytes(
                         32, "big")),
                    ("int_sub",
                     ((base_int - pad_int) % (1 << 256)).to_bytes(
                         32, "big")),
                ]
                for op_name, form in forms:
                    label = "|".join([family, base_name, src_name,
                                      align_name, op_name])
                    for endian in ("big", "little"):
                        col.add(int.from_bytes(form, endian), family,
                                label + "|" + endian)


def family_e(col):
    family = "E_direct_scalars"
    for src_name, src in SOURCES:
        variants = [("raw", src), ("tile32", tile32(src)),
                    ("reversed", src[::-1])]
        for variant_name, data in variants:
            for endian in ("big", "little"):
                col.add(int.from_bytes(data, endian), family,
                        "|".join([family, src_name, variant_name, endian]))


def is_k_point(point, r_target):
    return point is not None and point[0] % N == r_target


def main():
    started = time.time()

    # --- controls: constants against the oracle / puzzle data ---
    _header, r_int, s_int = oracle.decode_signature()
    assert R_BYTES.hex() == oracle.PUZZLE["signature_r"]
    assert int.from_bytes(R_BYTES, "big") == r_int
    assert HASH160_BYTES.hex() == oracle.PUZZLE["hash160"]
    assert PUBX_BYTES == TARGET[1:]
    assert s_int.to_bytes(9, "big") == S_BYTES
    assert sorted(S_BYTES) == SEL9_POSITIONS
    assert len(H_BODY) == 32

    # --- control: sel9 ascending low bytes reproduce the H body ---
    sel9_asc = b"".join(ALL_LOW[p - 1] for p in SEL9_POSITIONS)
    assert sel9_asc == H_BODY, sel9_asc.hex()
    oracle.decompress(b"\x03" + H_BODY)  # H is on-curve
    sel9_given_positions = list(S_BYTES)
    sel9_given = b"".join(ALL_LOW[p - 1] for p in sel9_given_positions)
    sel9_desc = b"".join(ALL_LOW[p - 1]
                         for p in sorted(SEL9_POSITIONS, reverse=True))
    assert len(sel9_given) == 32 and len(sel9_desc) == 32
    sel9_first_low = b"".join(FIRST_LOW[p - 1] for p in SEL9_POSITIONS)
    assert len(sel9_first_low) == 9

    # --- controls: oracle arithmetic and the k-check itself ---
    assert oracle.mul_jac(1) == oracle.G
    point2 = oracle.mul_jac(2)
    assert oracle.mul_jac(N - 2)[0] == point2[0]  # negation keeps x
    assert is_k_point(point2, point2[0] % N)  # synthetic k detection
    assert not is_k_point(point2, (point2[0] + 1) % N)

    print("seat=054 r=%s" % R_BYTES.hex())
    print("hash160=%s pubx=%s" % (HASH160_BYTES.hex(), PUBX_BYTES.hex()))
    print("control sel9_ascending_low_bytes == H_body: True "
          "H_on_curve=True rows=256")
    for src_name, src in SOURCES:
        print("source %s len=%d zero_bytes=%d distinct_bytes=%d"
              % (src_name, len(src), src.count(0), len(set(src))))

    bases = [("H_body", H_BODY),
             ("sel9_given", sel9_given),
             ("sel9_descending", sel9_desc),
             ("H_body_reversed", H_BODY[::-1]),
             ("sel9_first_low_tiled", tile32(sel9_first_low))]

    col = Collector()
    family_a(col)
    family_b(col)
    family_c(col)
    family_d(col, bases)
    family_e(col)

    total_raw = sum(col.stats[name]["raw"] for name in FAMILY_NAMES)
    unique_muls = len(col.seen)
    print("candidates_raw=%d unique_scalars=%d mul_budget=6000"
          % (total_raw, unique_muls))
    assert unique_muls <= 6000, unique_muls

    hits_k = 0
    hits_d = 0
    for value, (family, label) in col.seen.items():
        point = oracle.mul_jac(value)
        hit_k = is_k_point(point, r_int)
        hit_d = (point is not None
                 and oracle.compress(point) == TARGET)
        if hit_k:
            hits_k += 1
            col.stats[family]["hits_k"] += 1
            print("HIT family=%s role=k" % label)
        if hit_d:
            hits_d += 1
            col.stats[family]["hits_d"] += 1
            print("HIT family=%s role=d" % label)

    for name in FAMILY_NAMES:
        st = col.stats[name]
        print("family %s raw=%d new_unique=%d duplicate=%d "
              "skipped_zero=%d hits_k=%d hits_d=%d"
              % (name, st["raw"], st["new_unique"], st["duplicate"],
                 st["skipped_zero"], st["hits_k"], st["hits_d"]))
    print("unique_muls_tried=%d hits_k=%d hits_d=%d hits=%d"
          % (unique_muls, hits_k, hits_d, hits_k + hits_d))
    print("elapsed_s=%.2f" % (time.time() - started))
    if hits_k + hits_d:
        print("HIT count=%d (scalar values withheld by law)"
              % (hits_k + hits_d))
    else:
        print("hits=0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
