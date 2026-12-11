#!/usr/bin/env python3
"""Seat 056: equivalence class-size stream (Batch 06).

Mission (seat 050 Batch 06 ranking, item 6): per row, the size of
its equivalence class as a byte stream, windows over full/arm
orders. Seat 018 read class-id streams (first-appearance and
sorted ids, occurrence index, tone rank, class-major permutation)
and they are dead; class size alone was never read as a stream
(seat 018 carried size only as one secondary stream among many,
at coarse window steps, for the two main normalizations only).
This seat makes size the primary channel and widens it:

Normalizations (documented seat 005 / seat 018 definitions,
reimplemented here; actual class counts are printed, not
asserted, so a CSV/normalization drift shows up in the log
instead of failing the run):
  full        strip skin tones, strip variation selectors
              (VS15/VS16), strip gender signs together with a
              preceding ZWJ, person-map gendered/aged bases to
              neutral, strip hair components and the facing-
              right component (each with a preceding ZWJ);
              ZWJ role structure otherwise kept.
              Prior seats: 153 classes.
  base_gender first codepoint only, person-mapped.
              Prior seats: 129 classes.
  tone_only   strip skin tones only; everything else kept.
  base_only   first codepoint only, no person map.

Per normalization, four per-row byte streams:
  size        size of the row's class
  size_m1     size - 1
  occ         0-based occurrence index of the row within its
              class, in transcription order
  remaining   members after this row: size - 1 - occ

Assemblies per stream (256 bytes; arm streams 128 bytes):
  window      every contiguous 32-byte window over full order
              (225), arm A (97), arm B (97) and reversed full
              order (225), each read big-endian and
              little-endian: 644 windows, 1288 candidates.
  sel9_tiled  stream bytes at the 9 sel9 positions (s-byte
              positions, ascending / s-order / both reversed),
              the 9-byte sequence tiled to 32 bytes, BE and LE:
              8 candidates.
  fold        fold to 32 bytes (byte j combines stream[j::32])
              by XOR and by sum mod 256, over full / arm A /
              arm B, BE and LE: 12 candidates.
16 streams x 1308 = 20928 generated candidates. Every unique
scalar (deduped mod n) gets one mul_jac, checked as d
(compress vs target pubkey) and as k (x mod n vs r, z-free; on
an r match, d is derived with z from oracle.SIGNED_TEXT, whose
exact byte layout is unproven, and checked). A hit prints HIT
plus family and count only, never the scalar, never a WIF.

Laws: deterministic, pure stdlib, no network, no hashing of
candidates (author: "no hashing"). Asserts cover rows, arms and
the H anchor only. Exit 0 on a clean negative. No local
execution was performed (CI-only law); counts are exact by
construction and the unique count is printed by CI.
"""
import csv
import os
import sys
import time
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
sys.path.insert(0, os.path.join(ROOT, "tools"))
import oracle  # noqa: E402

ZWJ = 0x200D
VS = (0xFE0E, 0xFE0F)
TONES = range(0x1F3FB, 0x1F400)               # skin-tone modifiers
HAIR = (0x1F9B0, 0x1F9B1, 0x1F9B2, 0x1F9B3)   # red/curly/bald/white
GENDER_SIGNS = (0x2640, 0x2642)               # female / male sign
DIRECTION = 0x27A1                            # facing-right component
# Person-equivalence map, identical to seats 005 and 018.
PERSON_MAP = {
    0x1F468: 0x1F9D1, 0x1F469: 0x1F9D1,   # man, woman -> person
    0x1F474: 0x1F9D3, 0x1F475: 0x1F9D3,   # old man/woman -> older person
    0x1F466: 0x1F9D2, 0x1F467: 0x1F9D2,   # boy, girl -> child
    0x1F934: 0x1FAC5, 0x1F478: 0x1FAC5,   # prince, princess -> crown
    0x1F471: 0x1F9D1,                     # blond person -> person
    0x1F9D4: 0x1F9D1,                     # bearded person -> person
    0x1F483: 0x1F57A,                     # woman dancing -> man dancing
    0x1F930: 0x1FAC4, 0x1FAC3: 0x1FAC4,   # pregnant w/m -> pregnant person
    0x1F385: 0x1F9D1, 0x1F936: 0x1F9D1,   # Santa / Mrs Claus -> person
    0x1F470: 0x1F9D1, 0x1F935: 0x1F9D1,   # veil / tuxedo -> person
}
H_BODY = bytes.fromhex(
    "1dffd7ff0d400f0afcc3fdcefc0d400"
    "f0da10f3a390f77ff0d400f68fe0d080f")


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
    assert sum(1 for r in rows if r[1] == "A") == 128
    assert sum(1 for r in rows if r[1] == "B") == 128
    return rows


def check_h_anchor(rows):
    _header, _r, s_val = oracle.decode_signature()
    s_bytes = list(s_val.to_bytes(9, "big"))
    sel = sorted(s_bytes)
    by_pos = dict((r[0], r) for r in rows)
    body = bytes(cp & 0xFF for p in sel for cp in by_pos[p][2])
    assert body == H_BODY, "sel9 low-byte body vs H"
    x = int.from_bytes(H_BODY, "big")
    y2 = (pow(x, 3, oracle.P) + 7) % oracle.P
    y = pow(y2, (oracle.P + 1) // 4, oracle.P)
    assert (y * y) % oracle.P == y2, "H on curve"
    print("anchor_ok=True sel=%s s_order=%s"
          % (",".join(str(p) for p in sel),
             ",".join(str(p) for p in s_bytes)))
    return s_bytes, sel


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


def base_only(cps):
    return (cps[0],)


NORMS = [
    ("full", full_equivalence),
    ("base_gender", base_gender_neutral),
    ("tone_only", strip_tone),
    ("base_only", base_only),
]


def build_streams(rows, sel):
    """Return {norm_name: {kind: bytes}} and print class census."""
    all_streams = {}
    for name, fn in NORMS:
        keys = [fn(r[2]) for r in rows]
        class_size = Counter(keys)
        size_dist = Counter(class_size.values())
        seen = Counter()
        size = []
        occ = []
        remaining = []
        for k in keys:
            sz = class_size[k]
            oc = seen[k]
            seen[k] += 1
            size.append(sz)
            occ.append(oc)
            remaining.append(sz - 1 - oc)
        streams = {
            "size": bytes(v & 0xFF for v in size),
            "size_m1": bytes((v - 1) & 0xFF for v in size),
            "occ": bytes(v & 0xFF for v in occ),
            "remaining": bytes(v & 0xFF for v in remaining),
        }
        all_streams[name] = streams
        print("norm=%s distinct=%d max_size=%d singletons=%d "
              "mean_size=%.3f size_dist=%s"
              % (name, len(class_size), max(class_size.values()),
                 size_dist.get(1, 0), 256.0 / len(class_size),
                 ",".join("%dx%d" % (s, size_dist[s])
                          for s in sorted(size_dist))))
        print("norm=%s sel9_size=%s sel9_occ=%s sel9_remaining=%s"
              % (name,
                 ",".join(str(size[p - 1]) for p in sel),
                 ",".join(str(occ[p - 1]) for p in sel),
                 ",".join(str(remaining[p - 1]) for p in sel)))
    return all_streams


# --- candidate checking ------------------------------------------------------
class Checker:
    """One mul_jac per unique scalar: d check and k check share it."""

    def __init__(self):
        self.seen = set()
        self.generated = 0
        self.unique = 0
        self.muls = 0
        self.hits = 0
        self.k_matches = 0
        self.family_generated = Counter()
        self.family_unique = Counter()
        _header, self.r, self.s = oracle.decode_signature()
        self.z = oracle.message_z(oracle.SIGNED_TEXT)  # layout unproven
        self.target = oracle.TARGET_PUBKEY

    def _check_d(self, d, family):
        if not (1 <= d < oracle.N):
            return
        self.muls += 1
        pt = oracle.mul_jac(d)
        if pt is not None and oracle.compress(pt) == self.target:
            self.hits += 1
            print("HIT family=%s hits=%d" % (family, self.hits))

    def try_scalar(self, value, family):
        self.generated += 1
        self.family_generated[family] += 1
        v = value % oracle.N
        if v == 0 or v in self.seen:
            return
        self.seen.add(v)
        self.unique += 1
        self.family_unique[family] += 1
        self.muls += 1
        pt = oracle.mul_jac(v)
        if pt is None:
            return
        if oracle.compress(pt) == self.target:
            self.hits += 1
            print("HIT family=%s hits=%d" % (family, self.hits))
        if pt[0] % oracle.N == self.r:
            self.k_matches += 1
            print("K_MATCH family=%s k_matches=%d"
                  % (family, self.k_matches))
            d = oracle.inv(self.r, oracle.N) * (self.s * v - self.z) \
                % oracle.N
            self._check_d(d, family)

    def try_bytes_be_le(self, raw, family):
        self.try_scalar(int.from_bytes(raw, "big"), family)
        self.try_scalar(int.from_bytes(raw, "little"), family)


def fold32(raw, mode):
    out = bytearray(32)
    for j in range(32):
        acc = 0
        for v in raw[j::32]:
            if mode == "xor":
                acc ^= v
            else:
                acc = (acc + v) & 0xFF
        out[j] = acc
    return bytes(out)


def stream_assemblies(chk, raw, s_bytes, sel):
    orders = [raw, raw[0::2], raw[1::2], raw[::-1]]
    for order in orders:
        for off in range(0, len(order) - 31):
            chk.try_bytes_be_le(order[off:off + 32], "window")
    for positions in (sel, s_bytes, sel[::-1], s_bytes[::-1]):
        seq = bytes(raw[p - 1] for p in positions)
        tiled = (seq * 4)[:32]
        chk.try_bytes_be_le(tiled, "sel9_tiled")
    for part in (raw, raw[0::2], raw[1::2]):
        for mode in ("xor", "sum"):
            chk.try_bytes_be_le(fold32(part, mode), "fold")


def main():
    start = time.time()
    print("seat=056 class-size-stream")
    rows = load_rows()
    print("glyphs=%d source=transcription.csv order=in-out A,B"
          % len(rows))
    s_bytes, sel = check_h_anchor(rows)
    all_streams = build_streams(rows, sel)

    chk = Checker()
    for name, _fn in NORMS:
        for kind in ("size", "size_m1", "occ", "remaining"):
            stream_assemblies(chk, all_streams[name][kind],
                              s_bytes, sel)

    for family in sorted(chk.family_generated):
        print("family=%s generated=%d unique_new=%d"
              % (family, chk.family_generated[family],
                 chk.family_unique[family]))
    print("generated=%d unique=%d oracle_muls=%d k_matches=%d "
          "hits=%d elapsed=%.2fs"
          % (chk.generated, chk.unique, chk.muls, chk.k_matches,
             chk.hits, time.time() - start))
    print("verdict: see FINDINGS.md; norm lines above carry the "
          "actual class counts for all four normalizations")
    return 0


if __name__ == "__main__":
    sys.exit(main())
