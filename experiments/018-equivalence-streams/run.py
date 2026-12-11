#!/usr/bin/env python3
"""Seat 018: equivalence-class streams (Batch 02).

Deep dive on the two class structures proven in Batch 01 (seat 005):
full_equivalence = 153 classes, base+gender-neutral = 129 classes,
over the 256-emoji in-out A,B transcription.

129 = 128 + 1 and 256 - 129 = 127 repeat positions (mean class size
1.984, near-perfect pairing).  Is that a pow2+1 structure (128 classes
plus one extra / coin class), and do class-id streams, tone-as-index
within a class, or gender/modifier bitstreams assemble into the nonce
k (checked z-free via x(k*G) mod n == r) or directly into d
(d*G vs target pubkey)?  153 = 128 + 25 gets the same treatment as a
control: it is not pow2+1, so any signal unique to 129 stands out.

Data: experiments/002-emoji-transcription/transcription.csv (glyph
token + codepoints_hex columns; community claim, tones read through
grayscale, author put recoloring at ~97%).  Normalizations are seat
005's, reimplemented here so this seat is self-contained; the 153/129
counts are asserted against the CSV codepoints as a reproduction gate.

Laws: deterministic, pure stdlib, no network, no hashing of candidates
(author: "no hashing"), one mul_jac per unique candidate serving both
the d check and the k check, bounded to a few thousand muls (CI well
under 45 s).  A hit prints HIT plus a count only, never the scalar.
Exit 0 on a negative result.
"""
import csv
import functools
import math
import os
import re
import sys
from collections import Counter, defaultdict

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_HERE, "..", "..", "tools"))
import oracle  # noqa: E402

ZWJ = 0x200D
VS = (0xFE0E, 0xFE0F)
TONES = range(0x1F3FB, 0x1F400)               # skin-tone modifiers
HAIR = (0x1F9B0, 0x1F9B1, 0x1F9B2, 0x1F9B3)   # red/curly/bald/white
GENDER_SIGNS = (0x2640, 0x2642)               # female / male sign
DIRECTION = 0x27A1                            # facing-right component
# Person-equivalence map, identical to seat 005.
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
TOKEN_RE = re.compile(r"u([0-9A-Fa-f]+)|([0-5])|([MW])|([LR])")


# --- transcription ---------------------------------------------------------
def load_items():
    path = os.path.join(_HERE, "..", "002-emoji-transcription",
                        "transcription.csv")
    items = []
    with open(path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            token = row["glyph"].strip()
            cps = tuple(int(x, 16) for x in row["codepoints_hex"].split())
            tones, genders = [], []
            for part in token.split("+"):
                tone, gender = None, None
                for m in TOKEN_RE.finditer(part):
                    if m.group(2) is not None:
                        tone = int(m.group(2))
                    elif m.group(3):
                        gender = m.group(3)
                tones.append(tone)
                genders.append(gender)
            items.append({
                "index": int(row["index"]), "arm": row["arm"].strip(),
                "token": token, "cps": cps, "tones": tones,
                "genders": genders,
                "tone": tones[0] if tones[0] is not None else 0,
                "tone_stated": tones[0] is not None,
                "gender": genders[0],
                "direction": DIRECTION in cps,
                "hair": any(c in HAIR for c in cps),
                "zwj": ZWJ in cps,
                "vs": any(c in VS for c in cps),
                "multi": len(tones) > 1,
                "base": cps[0],
            })
    items.sort(key=lambda it: it["index"])
    assert len(items) == 256, len(items)
    assert [it["index"] for it in items] == list(range(1, 257))
    assert all(it["arm"] == ("A" if i % 2 == 0 else "B")
               for i, it in enumerate(items))
    return items


# --- normalizations (seat 005 definitions) ---------------------------------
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
    ("full153", full_equivalence, 153),
    ("base129", base_gender_neutral, 129),
]


# --- class structure ---------------------------------------------------------
def build_classes(items, fn):
    """Return per-position class data under one normalization.

    cid_first: id by first appearance in position order.
    cid_sorted: id by sorted key (repr order, seat 005 convention).
    occ: 0-based occurrence index of this position within its group.
    tone_rank: rank of this member when the group is sorted by
        (tone, position); tone_rank_rev sorts by (-tone, position).
    gt_rank: rank sorted by (gender code, tone, position).
    perm_rank: rank of this position when all 256 positions are sorted
        by (cid_first, tone, position) -- a permutation of 0..255.
    class_major_pos: inverse view, the position (0-based) sitting at
        each slot of that class-major ordering, as a stream.
    """
    keys = [fn(it["cps"]) for it in items]
    groups = defaultdict(list)
    for i, k in enumerate(keys):
        groups[k].append(i)
    first_id, order = {}, []
    for k in keys:
        if k not in first_id:
            first_id[k] = len(order)
            order.append(k)
    sorted_id = {k: i for i, k in enumerate(sorted(groups, key=repr))}
    gender_code = [{"M": 1, "W": 2}.get(it["gender"], 0) for it in items]

    occ = [0] * 256
    tone_rank = [0] * 256
    tone_rank_rev = [0] * 256
    gt_rank = [0] * 256
    for members in groups.values():
        for rank, i in enumerate(members):
            occ[i] = rank
        by_tone = sorted(members, key=lambda i: (items[i]["tone"], i))
        for rank, i in enumerate(by_tone):
            tone_rank[i] = rank
        by_tone_rev = sorted(members, key=lambda i: (-items[i]["tone"], i))
        for rank, i in enumerate(by_tone_rev):
            tone_rank_rev[i] = rank
        by_gt = sorted(members,
                       key=lambda i: (gender_code[i], items[i]["tone"], i))
        for rank, i in enumerate(by_gt):
            gt_rank[i] = rank

    cid_first = [first_id[k] for k in keys]
    class_major = sorted(range(256),
                         key=lambda i: (cid_first[i], items[i]["tone"], i))
    perm_rank = [0] * 256
    for rank, i in enumerate(class_major):
        perm_rank[i] = rank
    assert sorted(perm_rank) == list(range(256))
    assert sorted(class_major) == list(range(256))

    return {
        "keys": keys, "groups": groups, "order": order,
        "cid_first": cid_first,
        "cid_sorted": [sorted_id[k] for k in keys],
        "size": [len(groups[k]) for k in keys],
        "occ": occ, "tone_rank": tone_rank,
        "tone_rank_rev": tone_rank_rev, "gt_rank": gt_rank,
        "perm_rank": perm_rank, "class_major_pos": class_major,
        "distinct": len(groups),
    }


def key_hex(key):
    return "-".join(format(c, "X") for c in key)


def report_structure(items, name, st):
    groups = st["groups"]
    sizes = Counter(len(v) for v in groups.values())
    distinct = st["distinct"]
    singletons = [v[0] for v in groups.values() if len(v) == 1]
    dup_groups = [v for v in groups.values() if len(v) > 1]
    arm_a = {st["keys"][i] for i in range(0, 256, 2)}
    arm_b = {st["keys"][i] for i in range(1, 256, 2)}
    entropy = -sum((len(v) / 256) * math.log2(len(v) / 256)
                   for v in groups.values())
    last_new_pos = max(min(v) for v in groups.values())
    last_key = st["keys"][last_new_pos]
    print("structure norm=" + name + " distinct=" + str(distinct)
          + " distinct_minus_128=" + str(distinct - 128)
          + " repeat_positions=" + str(256 - distinct)
          + " mean_size=" + format(256 / distinct, ".3f")
          + " max_size=" + str(max(sizes))
          + " pair_deficit=" + str(sum(abs(len(v) - 2)
                                        for v in groups.values())))
    print("  size_dist " + " ".join(
        str(s) + "x" + str(sizes[s]) for s in sorted(sizes))
        + " singletons=" + str(sizes.get(1, 0))
        + " pairs=" + str(sizes.get(2, 0))
        + " size_ge3=" + str(sum(c for s, c in sizes.items() if s >= 3))
        + " dup_groups=" + str(len(dup_groups))
        + " positions_in_dup=" + str(sum(len(v) for v in dup_groups)))
    print("  armA_distinct=" + str(len(arm_a))
          + " armB_distinct=" + str(len(arm_b))
          + " shared_both_arms=" + str(len(arm_a & arm_b))
          + " A_only=" + str(len(arm_a - arm_b))
          + " B_only=" + str(len(arm_b - arm_a)))
    print("  entropy_bits=" + format(entropy, ".3f")
          + " log2_distinct=" + format(math.log2(distinct), ".3f")
          + " effective_classes=" + format(2 ** entropy, ".1f"))
    print("  last_new_group first_pos=" + str(last_new_pos + 1)
          + " size=" + str(len(groups[last_key]))
          + " key=" + key_hex(last_key)
          + " token=" + items[last_new_pos]["token"]
          + " cid_first=" + str(st["cid_first"][last_new_pos]))
    # The pow2+1 overflow slot: id 128 exists only if distinct > 128.
    for id_name in ("cid_first", "cid_sorted"):
        over = [i for i in range(256) if st[id_name][i] == 128]
        if over:
            print("  overflow_id128 " + id_name + " positions="
                  + ",".join(str(i + 1) for i in over)
                  + " tokens=" + ",".join(items[i]["token"] for i in over))
    # Within-group variation: is tone/gender a free index dimension?
    tone_distinct = sum(1 for v in dup_groups
                        if len({items[i]["tone"] for i in v}) == len(v))
    tone_varies = sum(1 for v in dup_groups
                      if len({items[i]["tone"] for i in v}) > 1)
    gender_varies = sum(1 for v in dup_groups
                        if len({items[i]["gender"] for i in v}) > 1)
    dir_varies = sum(1 for v in dup_groups
                     if len({items[i]["direction"] for i in v}) > 1)
    agree = sum(1 for i in range(256) if st["tone_rank"][i] == st["occ"][i])
    print("  dup_tone_all_distinct=" + str(tone_distinct)
          + " dup_tone_varies=" + str(tone_varies)
          + " dup_gender_varies=" + str(gender_varies)
          + " dup_direction_varies=" + str(dir_varies)
          + " tone_rank_eq_occ_positions=" + str(agree) + "/256")
    print("  singleton_positions="
          + ",".join(str(i + 1) for i in sorted(singletons)))
    print("  singleton_tokens="
          + ",".join(items[i]["token"] for i in sorted(singletons)))
    for members in sorted(dup_groups, key=lambda v: v[0]):
        desc = " ".join(str(i + 1) + ":" + items[i]["token"]
                        + ":t" + str(items[i]["tone"])
                        + (items[i]["gender"] or "-") for i in members)
        print("  dup norm=" + name + " size=" + str(len(members))
              + " key=" + key_hex(st["keys"][members[0]]) + " " + desc)
    return sizes


def report_base129_extra(items, st):
    """Pow2+1 forensics specific to the 129 base groups.

    Removing any one singleton group leaves 128 groups over 255
    positions; merging any two groups leaves 128 over 256.  How many
    such candidates exist, and is one of them special (coin-like:
    non-person base, first/last position, last-appearing group)?
    Adjacent base codepoints (difference <= 2) are the plausible
    merge pairs a wider person-equivalence map would have folded.
    """
    groups = st["groups"]
    singletons = [v[0] for v in groups.values() if len(v) == 1]
    print("pow2plus1 base129 singleton_removal_candidates="
          + str(len(singletons))
          + " merge_pair_candidates=" + str(129 * 128 // 2))
    bases = sorted({k[0] for k in groups})
    adjacent = [(a, b) for a, b in zip(bases, bases[1:]) if b - a <= 2]
    print("pow2plus1 adjacent_base_pairs_diff_le2=" + str(len(adjacent))
          + " " + " ".join(format(a, "X") + "~" + format(b, "X")
                           + "(" + str(len(groups[(a,)])) + ","
                           + str(len(groups[(b,)])) + ")"
                           for a, b in adjacent))
    personish = {PERSON_MAP.get(it["base"], it["base"]) for it in items
                 if it["base"] in PERSON_MAP or it["base"] == 0x1F9D1}
    odd_single = [i for i in sorted(singletons)
                  if st["keys"][i][0] not in personish]
    print("pow2plus1 singleton_nonperson_base_positions="
          + ",".join(str(i + 1) for i in odd_single))
    # Compact table of all 129 groups: cid_first, base, size, first pos.
    rows = []
    for cid, key in enumerate(st["order"]):
        members = groups[key]
        rows.append(str(cid) + ":" + format(key[0], "X")
                    + "x" + str(len(members)) + "@" + str(members[0] + 1))
    for j in range(0, len(rows), 6):
        print("  base129_table " + " ".join(rows[j:j + 6]))


# --- candidate checking ------------------------------------------------------
class Checker:
    """One mul_jac per unique scalar: d check and k check share the point."""

    def __init__(self):
        self.seen = set()
        self.generated = 0
        self.candidates = 0
        self.muls = 0
        self.hits = 0
        self.k_matches = 0
        self.family = Counter()
        _h, self.r, self.s = oracle.decode_signature()
        self.z = oracle.message_z(oracle.SIGNED_TEXT)  # layout unproven
        self.target = oracle.TARGET_PUBKEY

    def _check_d(self, d, label):
        if not (1 <= d < oracle.N):
            return
        self.muls += 1
        pt = oracle.mul_jac(d)
        if pt is not None and oracle.compress(pt) == self.target:
            self.hits += 1
            print("HIT label=" + label + " hits=" + str(self.hits))

    def try_scalar(self, value, label, family):
        self.generated += 1
        self.family[family] += 1
        v = value % oracle.N
        if v == 0 or v in self.seen:
            return
        self.seen.add(v)
        self.candidates += 1
        self.muls += 1
        pt = oracle.mul_jac(v)
        if pt is None:
            return
        if oracle.compress(pt) == self.target:
            self.hits += 1
            print("HIT label=" + label + ":as_d hits=" + str(self.hits))
        if pt[0] % oracle.N == self.r:
            self.k_matches += 1
            print("K_X_MATCHES_R label=" + label
                  + " k_matches=" + str(self.k_matches))
            d = oracle.inv(self.r, oracle.N) * (self.s * v - self.z) % oracle.N
            self._check_d(d, label + ":k_to_d")

    def try_bytes(self, raw, label, family, also_le=False):
        if not raw:
            return
        self.try_scalar(int.from_bytes(raw, "big"), label + ":be", family)
        if also_le:
            self.try_scalar(int.from_bytes(raw, "little"),
                            label + ":le", family)


# --- packing helpers ---------------------------------------------------------
def pack_bits_msb(bits):
    out = bytearray((len(bits) + 7) // 8)
    for i, b in enumerate(bits):
        if b:
            out[i // 8] |= 1 << (7 - i % 8)
    return bytes(out)


def pack_bits_lsb(bits):
    out = bytearray((len(bits) + 7) // 8)
    for i, b in enumerate(bits):
        if b:
            out[i // 8] |= 1 << (i % 8)
    return bytes(out)


def pack_width(values, width):
    """Pack small ints MSB-first at a fixed bit width, zero-pad the tail."""
    mask = (1 << width) - 1
    acc, nbits, out = 0, 0, bytearray()
    for v in values:
        acc = (acc << width) | (v & mask)
        nbits += width
        while nbits >= 8:
            nbits -= 8
            out.append((acc >> nbits) & 0xFF)
        acc &= (1 << nbits) - 1 if nbits else 0
    if nbits:
        out.append((acc << (8 - nbits)) & 0xFF)
    return bytes(out)


def cyclic_window(raw, offset, length=32):
    n = len(raw)
    return bytes(raw[(offset + j) % n] for j in range(length))


def rotate_bytes(raw, k):
    k %= len(raw)
    return raw[k:] + raw[:k]


def synthetic_checks():
    ok = 0
    total = 0
    checks = [
        pack_bits_msb([1, 0, 1, 0, 0, 0, 0, 1]) == bytes([0xA1]),
        pack_bits_lsb([1, 0, 1, 0, 0, 0, 0, 1]) == bytes([0x85]),
        pack_width([5, 2, 7], 3) == bytes([0b10101011, 0b10000000]),
        pack_width([128], 7) == bytes([0]),          # overflow truncates
        cyclic_window(bytes([1, 2, 3]), 2, 4) == bytes([3, 1, 2, 3]),
        rotate_bytes(bytes([1, 2, 3]), 1) == bytes([2, 3, 1]),
        oracle.mul_jac(2) == oracle.mul(2),
        oracle.mul_jac(12345) == oracle.mul(12345),
        full_equivalence((0x1F468, 0x1F3FB, ZWJ, 0x2696, 0xFE0F))
        == full_equivalence((0x1F469, 0x1F3FF, ZWJ, 0x2696, 0xFE0F)),
        base_gender_neutral((0x1F468, 0x1F3FB))
        == base_gender_neutral((0x1F469, 0x1F3FF)),
    ]
    for c in checks:
        total += 1
        ok += bool(c)
    print("synthetic checks passed " + str(ok) + "/" + str(total))
    assert ok == total


def main():
    print("seat=018 equivalence-streams")
    synthetic_checks()
    items = load_items()
    print("glyphs=" + str(len(items)) + " source=transcription.csv"
          + " order=in-out A,B")
    s_bytes = bytes.fromhex(oracle.PUZZLE["signature_s_significant_hex"])
    print("s_significant_bytes=" + s_bytes.hex())

    structs = {}
    for name, fn, expected in NORMS:
        st = build_classes(items, fn)
        structs[name] = st
        print("norm=" + name + " distinct=" + str(st["distinct"])
              + " expected=" + str(expected))
        assert st["distinct"] == expected, (name, st["distinct"])
        report_structure(items, name, st)
    report_base129_extra(items, structs["base129"])

    tone = [it["tone"] for it in items]
    gender_code = [{"M": 1, "W": 2}.get(it["gender"], 0) for it in items]
    f153, b129 = structs["full153"], structs["base129"]

    # --- byte streams -----------------------------------------------------
    core = {}
    for name, st in (("full153", f153), ("base129", b129)):
        core[name + ":cid_first"] = st["cid_first"]
        core[name + ":cid_sorted"] = st["cid_sorted"]
        core[name + ":occ"] = st["occ"]
        core[name + ":tone_rank"] = st["tone_rank"]
        core[name + ":perm_rank"] = st["perm_rank"]
        core[name + ":class_major_pos"] = st["class_major_pos"]

    secondary = {
        "tone": tone,
        "gender_code": gender_code,
        "base_low_byte": [it["base"] & 0xFF for it in items],
        "codepoint_len": [len(it["cps"]) for it in items],
        "modifier_nibble": [
            tone[i] * 3 + gender_code[i] for i in range(256)],
        "full153:cid_plus1": [v + 1 for v in f153["cid_first"]],
        "base129:cid_plus1": [v + 1 for v in b129["cid_first"]],
        "full153:cid_rev_id": [152 - v for v in f153["cid_first"]],
        "base129:cid_rev_id": [128 - v for v in b129["cid_first"]],
        "full153:size": f153["size"],
        "base129:size": b129["size"],
        "full153:occ_rev": [f153["size"][i] - 1 - f153["occ"][i]
                            for i in range(256)],
        "base129:occ_rev": [b129["size"][i] - 1 - b129["occ"][i]
                            for i in range(256)],
        "full153:tone_rank_rev": f153["tone_rank_rev"],
        "base129:tone_rank_rev": b129["tone_rank_rev"],
        "full153:gt_rank": f153["gt_rank"],
        "base129:gt_rank": b129["gt_rank"],
        "base129:class_major_pos1": [v + 1 for v in b129["class_major_pos"]],
        "full153:class_major_pos1": [v + 1 for v in f153["class_major_pos"]],
        "cid_xor": [f153["cid_first"][i] ^ b129["cid_first"][i]
                    for i in range(256)],
        "base129:cid_xor_tone_rank8": [
            b129["cid_first"][i] ^ (b129["tone_rank"][i] << 5)
            for i in range(256)],
        "full153:cid_xor_tone_rank8": [
            f153["cid_first"][i] ^ (f153["tone_rank"][i] << 5)
            for i in range(256)],
        "base129:cid_plus_occ": [
            b129["cid_first"][i] + b129["occ"][i] for i in range(256)],
        "base129:perm_rank_xor_pos": [
            b129["perm_rank"][i] ^ i for i in range(256)],
    }

    chk = Checker()

    def stream_assemblies(name, stream, family, window_step, rev_step):
        raw = bytes(v & 0xFF for v in stream)
        arm_a = raw[0::2]
        arm_b = raw[1::2]
        for off in range(0, 256, window_step):
            chk.try_bytes(cyclic_window(raw, off),
                          name + ":win" + str(off), family,
                          also_le=(off == 0))
        rev = raw[::-1]
        for off in range(0, 256, rev_step):
            chk.try_bytes(cyclic_window(rev, off),
                          name + ":rev_win" + str(off), family)
        chk.try_bytes(arm_a[:32], name + ":armA32", family, also_le=True)
        chk.try_bytes(arm_b[:32], name + ":armB32", family, also_le=True)
        chk.try_bytes(arm_a[:16] + arm_b[:16], name + ":armAB16", family)
        chk.try_bytes(arm_b[:16] + arm_a[:16], name + ":armBA16", family)
        chk.try_bytes(bytes(
            functools.reduce(
                lambda acc, j: acc ^ raw[j], range(i, 256, 32), 0)
            for i in range(32)), name + ":xor_fold32", family)
        chk.try_bytes(bytes(sum(raw[i::32]) & 0xFF for i in range(32)),
                      name + ":sum_fold32", family)
        chk.try_bytes(bytes(raw[b] for b in s_bytes),
                      name + ":s_sel0", family, also_le=True)
        chk.try_bytes(bytes(raw[b - 1] for b in s_bytes),
                      name + ":s_sel1", family)
        chk.try_bytes(bytes(raw[b] for b in s_bytes)[::-1],
                      name + ":s_sel0_rev", family)

    for name in sorted(core):
        stream_assemblies(name, core[name], "core_stream", 4, 8)
        raw = bytes(v & 0xFF for v in core[name])
        for b in s_bytes:
            chk.try_bytes(cyclic_window(raw, b),
                          name + ":s_win0_" + str(b), "s_window")
            chk.try_bytes(cyclic_window(raw, b - 1),
                          name + ":s_win1_" + str(b), "s_window")
    for name in sorted(secondary):
        stream_assemblies(name, secondary[name], "secondary_stream", 8, 32)

    # --- gender / modifier bitstreams --------------------------------------
    bit_defs = {
        "tone_present": [tone[i] > 0 for i in range(256)],
        "tone_stated": [items[i]["tone_stated"] for i in range(256)],
        "tone_explicit0": [items[i]["tone_stated"] and tone[i] == 0
                           for i in range(256)],
        "tone_odd": [tone[i] % 2 == 1 for i in range(256)],
        "tone_ge3": [tone[i] >= 3 for i in range(256)],
        "gender_M": [items[i]["gender"] == "M" for i in range(256)],
        "gender_W": [items[i]["gender"] == "W" for i in range(256)],
        "gender_any": [items[i]["gender"] is not None for i in range(256)],
        "direction": [items[i]["direction"] for i in range(256)],
        "hair": [items[i]["hair"] for i in range(256)],
        "zwj": [items[i]["zwj"] for i in range(256)],
        "vs": [items[i]["vs"] for i in range(256)],
        "multi": [items[i]["multi"] for i in range(256)],
        "arm_B": [i % 2 == 1 for i in range(256)],
        "base_mapped": [items[i]["base"] in PERSON_MAP for i in range(256)],
        "cps_len_odd": [len(items[i]["cps"]) % 2 == 1 for i in range(256)],
        "full153:singleton": [f153["size"][i] == 1 for i in range(256)],
        "base129:singleton": [b129["size"][i] == 1 for i in range(256)],
        "full153:first_occ": [f153["occ"][i] == 0 for i in range(256)],
        "base129:first_occ": [b129["occ"][i] == 0 for i in range(256)],
        "full153:repeat": [f153["occ"][i] > 0 for i in range(256)],
        "base129:repeat": [b129["occ"][i] > 0 for i in range(256)],
        "full153:size_ge3": [f153["size"][i] >= 3 for i in range(256)],
        "base129:size_ge3": [b129["size"][i] >= 3 for i in range(256)],
        "full153:tone_rank_gt0": [f153["tone_rank"][i] > 0
                                  for i in range(256)],
        "base129:tone_rank_gt0": [b129["tone_rank"][i] > 0
                                  for i in range(256)],
        "base129:cid_eq128": [b129["cid_first"][i] == 128
                              for i in range(256)],
        "base129:cid_ge64": [b129["cid_first"][i] >= 64 for i in range(256)],
        "full153:cid_ge128": [f153["cid_first"][i] >= 128
                              for i in range(256)],
        "full153:cid_ge64": [f153["cid_first"][i] >= 64 for i in range(256)],
    }
    for name in sorted(bit_defs):
        bits = bit_defs[name]
        print("bits " + name + " ones=" + str(sum(bits))
              + " zeros=" + str(256 - sum(bits)))
        packed = pack_bits_msb(bits)
        variants = {
            "msb": packed,
            "lsb": pack_bits_lsb(bits),
            "msb_inverted": pack_bits_msb([not x for x in bits]),
            "msb_rev_bits": pack_bits_msb(bits[::-1]),
            "armA_armB": pack_bits_msb(bits[0::2]) + pack_bits_msb(bits[1::2]),
            "armB_armA": pack_bits_msb(bits[1::2]) + pack_bits_msb(bits[0::2]),
            "rot_byte1": rotate_bytes(packed, 1),
            "rot_byte8": rotate_bytes(packed, 8),
            "rot_byte16": rotate_bytes(packed, 16),
        }
        whole = int.from_bytes(packed, "big")
        for shift in (1, 7, 64, 128):
            rotated = ((whole << shift) | (whole >> (256 - shift))) \
                & ((1 << 256) - 1)
            variants["rot_bit" + str(shift)] = rotated.to_bytes(32, "big")
        for vname in sorted(variants):
            chk.try_bytes(variants[vname], "bits:" + name + ":" + vname,
                          "bitstream", also_le=(vname == "msb"))

    # Interleaved bit pairs: two modifier dimensions in one 512-bit stream.
    pairs = [
        ("gender_M", "gender_W"), ("tone_present", "direction"),
        ("gender_any", "hair"), ("base129:first_occ", "base129:singleton"),
        ("full153:first_occ", "base129:first_occ"),
        ("tone_present", "gender_any"),
    ]
    for a_name, b_name in pairs:
        inter = []
        for i in range(256):
            inter.append(bit_defs[a_name][i])
            inter.append(bit_defs[b_name][i])
        raw = pack_bits_msb(inter)
        label = "bits_pair:" + a_name + "+" + b_name
        for off in (0, 16, 32):
            chk.try_bytes(cyclic_window(raw, off), label + ":win" + str(off),
                          "bit_pair")
        chk.try_bytes(raw[::-1][:32], label + ":rev32", "bit_pair")
        chk.try_bytes(pack_bits_lsb(inter)[:32], label + ":lsb32", "bit_pair")

    # --- fixed-width packing: 7-bit ids (pow2+1 probe), 3-bit ranks --------
    width_seqs = {
        "base129:cid_mod128_7bit": ([v % 128 for v in b129["cid_first"]], 7),
        "base129:cid_clamp128_7bit": (
            [v if v < 128 else 0 for v in b129["cid_first"]], 7),
        "base129:cid_skip128_7bit": (
            [v for v in b129["cid_first"] if v < 128], 7),
        "base129:cid_sorted_mod128_7bit": (
            [v % 128 for v in b129["cid_sorted"]], 7),
        "full153:cid_mod128_7bit": ([v % 128 for v in f153["cid_first"]], 7),
        "base129:tone_rank_3bit": (b129["tone_rank"], 3),
        "full153:tone_rank_3bit": (f153["tone_rank"], 3),
        "base129:occ_3bit": (b129["occ"], 3),
        "full153:occ_3bit": (f153["occ"], 3),
        "tone_3bit": (tone, 3),
        "gender_2bit": (gender_code, 2),
        "modifier_5bit": (secondary["modifier_nibble"], 5),
        "base129:size_3bit": (b129["size"], 3),
        "full153:size_3bit": (f153["size"], 3),
    }
    for name in sorted(width_seqs):
        seq, width = width_seqs[name]
        raw = pack_width(seq, width)
        for off in range(0, max(1, len(raw) - 31), 16):
            chk.try_bytes(cyclic_window(raw, off),
                          name + ":win" + str(off), "width_pack",
                          also_le=(off == 0))
        chk.try_bytes(raw[::-1][:32], name + ":rev32", "width_pack")
        arm_a = pack_width(seq[0::2], width)
        chk.try_bytes(arm_a[:32], name + ":armA32", "width_pack")

    # --- base-N digit streams and mixed radix (cid, rank) -------------------
    digit_seqs = {
        "base129:cid_first": (b129["cid_first"], 129),
        "base129:cid_sorted": (b129["cid_sorted"], 129),
        "full153:cid_first": (f153["cid_first"], 153),
        "full153:cid_sorted": (f153["cid_sorted"], 153),
        "tone": (tone, 6),
        "gender": (gender_code, 3),
        "base129:tone_rank": (b129["tone_rank"],
                              max(b129["tone_rank"]) + 1),
        "full153:tone_rank": (f153["tone_rank"],
                              max(f153["tone_rank"]) + 1),
        "base129:occ": (b129["occ"], max(b129["occ"]) + 1),
        "full153:occ": (f153["occ"], max(f153["occ"]) + 1),
    }
    for name in sorted(digit_seqs):
        seq, base = digit_seqs[name]
        subs = {"all": seq, "rev": seq[::-1], "armA": seq[0::2],
                "armB": seq[1::2], "first64": seq[:64], "last64": seq[-64:],
                "s_sel0": [seq[b] for b in s_bytes],
                "s_sel1": [seq[b - 1] for b in s_bytes]}
        for sub_name in sorted(subs):
            val = 0
            for v in subs[sub_name]:
                val = (val * base + v) % oracle.N
            chk.try_scalar(val, "baseN:" + name + ":" + sub_name, "base_n")

    for name, st, distinct in (("base129", b129, 129),
                               ("full153", f153, 153)):
        for rank_name in ("occ", "tone_rank"):
            rank = st[rank_name]
            cap = max(rank) + 1
            for order in ("cid_rank", "rank_cid"):
                for sub in ("all", "rev", "armA", "armB"):
                    idx = list(range(256))
                    if sub == "rev":
                        idx = idx[::-1]
                    elif sub == "armA":
                        idx = idx[0::2]
                    elif sub == "armB":
                        idx = idx[1::2]
                    val = 0
                    for i in idx:
                        if order == "cid_rank":
                            val = (val * distinct + st["cid_first"][i]) \
                                % oracle.N
                            val = (val * cap + rank[i]) % oracle.N
                        else:
                            val = (val * cap + rank[i]) % oracle.N
                            val = (val * distinct + st["cid_first"][i]) \
                                % oracle.N
                    chk.try_scalar(
                        val,
                        "mixed:" + name + ":" + rank_name + ":" + order
                        + ":" + sub, "mixed_radix")

    print("family_generated " + " ".join(
        k + "=" + str(chk.family[k]) for k in sorted(chk.family)))
    print("generated=" + str(chk.generated)
          + " candidates_unique=" + str(chk.candidates)
          + " oracle_muls=" + str(chk.muls)
          + " k_matches=" + str(chk.k_matches)
          + " hits=" + str(chk.hits))
    assert chk.muls < 9000, chk.muls
    print("verdict: see FINDINGS.md; structure lines above carry the "
          "class-size distribution and pow2+1 evidence")
    return 0


if __name__ == "__main__":
    sys.exit(main())
