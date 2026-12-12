#!/usr/bin/env python3
"""Seat 147: equivalence normalization ground-truth certificate (Batch 15).

Seat 140 ranked this seat seventh: pin the normalization relation from
the transcription data, certify which dead families are
normalization-sensitive, and state the revival condition if seat 142
(independent transcription, second renderer stack) produces diffs.
Q8 (the author's precise normalization) is unanswered; this seat
decides what a 142 diff could and could not revive, before 142 runs.

What is pinned here, recomputed from
experiments/002-emoji-transcription/transcription.csv in CI:

1. Class census for seat 005's 14 normalizations plus one new form
   (below). Asserted only where proven in prior CI: raw 256 (zero
   exact duplicates), tone-stripped 256, full equivalence 153,
   base+gender-neutral 129, base-only 141. Every other count is
   printed, not asserted.
2. Refinement lattice: partition-refinement checks between the
   normalizations, asserted where the relation holds by construction
   (composition of strip functions) and verified on the data.
3. Kernel matrix: synthetic row pairs differing by exactly one diff
   kind seat 142 could produce (tone, FE0F, gender sign, person base,
   hair segment, direction segment, role segment, pair-tail
   truncation, base identity), asserted against the exact set of
   normalizations under which each pair is invariant. This is the
   ground truth the sensitivity table in FINDINGS.md rests on: a
   diff in the kernel of a normalization leaves its key sequence,
   hence every partition-derived stream, byte-identical.

New normalization form, genuinely untested: tone_vs_gender -- strip
skin tones, variation selectors, gender signs (with preceding ZWJ)
and person-map gendered bases, but KEEP hair components and the
facing-right component. Seat 005 tested gender_neutral (tone kept),
strip_tone_vs (gender kept) and full_equivalence (hair and direction
also stripped); seat 035 tested canon_tone_kept; seat 053 tested a
tone+VS+gender-sign level without the person map, novelty bits only.
No seat read class-id / size / occurrence streams under
tone+VS+gender/person with hair and direction kept -- the form
closest to the author's stated tone/gender normalization claims.
Bounded candidate checks run on it only if its partition differs
from the full-153 partition; if the partitions coincide, its
class-id/size/occurrence streams are byte-identical to dead seats
018/056 streams and generated=0 by certificate, not by omission.

Candidate grid (only in the partition-differs branch): 4 streams
(cid_first, cid_sorted, size, occ) x windows (full 225 + arm A 97 +
arm B 97 + reversed full 225 = 644, BE and LE) = 5152, plus sel9
tiled 4 x 4 selections x 2 endians = 32, plus fold 4 x 3 parts x
2 modes x 2 endians = 48. Total generated = 5232 in that branch,
0 in the coincident branch. Every unique scalar checked as k
(x(kG) mod n == r), d (compressed kG == target) and c (c*R == Q),
the standard oracle since seat 120/140. A hit prints HIT + family +
role only, never the scalar, never a WIF.

Laws: deterministic, pure stdlib, no network, no hashing of
candidates. Asserts only on proven invariants and on relations true
by construction. No local execution was performed (CI-only law);
counts are exact by construction, the branch taken and the unique
count are printed by CI.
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
TONES = range(0x1F3FB, 0x1F400)
HAIR = (0x1F9B0, 0x1F9B1, 0x1F9B2, 0x1F9B3)
GENDER_SIGNS = (0x2640, 0x2642)
DIRECTION = 0x27A1
# Person-equivalence map, identical to seats 005/018/056.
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
H_BODY = bytes.fromhex(
    "1dffd7ff0d400f0afcc3fdcefc0d400"
    "f0da10f3a390f77ff0d400f68fe0d080f")
SEL9 = [11, 41, 43, 91, 137, 161, 171, 177, 217]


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


def anchors(rows):
    header, r_val, s_val = oracle.decode_signature()
    assert header == 39, header
    s_bytes = list(s_val.to_bytes(9, "big"))
    assert s_bytes == [0x5B, 0x89, 0x0B, 0x29, 0x2B,
                       0xA1, 0xAB, 0xD9, 0xB1], s_bytes
    assert all(b % 2 == 1 for b in s_bytes)
    assert sorted(s_bytes) == SEL9
    assert all(p % 2 == 1 for p in SEL9)
    by_pos = dict((r[0], r) for r in rows)
    body = bytes(cp & 0xFF for p in SEL9 for cp in by_pos[p][2])
    assert body == H_BODY, "sel9 low-byte body vs H"
    assert len(body) == 32
    x = int.from_bytes(H_BODY, "big")
    y2 = (pow(x, 3, oracle.P) + 7) % oracle.P
    y = pow(y2, (oracle.P + 1) // 4, oracle.P)
    assert (y * y) % oracle.P == y2, "H on curve"
    assert oracle.compress(oracle.mul_jac(1)) == bytes.fromhex(
        "0279be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798")
    # recid 0 (header 39): R has even y.
    r_point = oracle.decompress(bytes([2]) + r_val.to_bytes(32, "big"))
    q_point = oracle.decompress(oracle.TARGET_PUBKEY)
    print("anchor_ok=True sel9=%s" % ",".join(str(p) for p in SEL9))
    return s_bytes, r_val, r_point, q_point


# --- normalizations (seat 005 definitions + the new form) ------------------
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


def zwj_first(cps):
    return tuple(cps[:cps.index(ZWJ)]) if ZWJ in cps else tuple(cps)


def zwj_components(cps):
    comps, cur = [], []
    for c in cps:
        if c == ZWJ:
            comps.append(tuple(cur))
            cur = []
        else:
            cur.append(c)
    comps.append(tuple(cur))
    return tuple(sorted(comps))


def full_equivalence(cps):
    return strip_direction(strip_hair(strip_gender(
        strip_vs(strip_tone(cps)))))


def tone_vs_gender(cps):
    """NEW form: tone+VS+gender/person stripped, hair+direction kept."""
    return strip_gender(strip_vs(strip_tone(cps)))


def role_only(cps):
    full = full_equivalence(cps)
    return full[2:] if len(full) > 2 else ()


NORMS = [
    ("raw", lambda c: tuple(c), 256),
    ("strip_tone", strip_tone, 256),
    ("strip_vs", strip_vs, None),
    ("strip_tone_vs", lambda c: strip_vs(strip_tone(c)), None),
    ("zwj_first", zwj_first, None),
    ("zwj_first_strip_tone_vs",
     lambda c: strip_vs(strip_tone(zwj_first(c))), None),
    ("zwj_components_sorted", zwj_components, None),
    ("gender_neutral", lambda c: strip_vs(strip_gender(c)), None),
    ("hair_strip", lambda c: strip_vs(strip_hair(c)), None),
    ("tone_vs_gender", tone_vs_gender, None),
    ("full_equivalence", full_equivalence, 153),
    ("full_first_component",
     lambda c: zwj_first(full_equivalence(c)), None),
    ("base_only", lambda c: (c[0],), 141),
    ("base_gender_neutral",
     lambda c: (PERSON_MAP.get(c[0], c[0]),), 129),
    ("role_only", role_only, None),
]
NORM_FN = dict((name, fn) for name, fn, _exp in NORMS)


def census(rows):
    keys_by_norm = {}
    for name, fn, expected in NORMS:
        keys = [fn(r[2]) for r in rows]
        keys_by_norm[name] = keys
        classes = Counter(keys)
        distinct = len(classes)
        if expected is not None:
            assert distinct == expected, (name, distinct, expected)
        singletons = sum(1 for v in classes.values() if v == 1)
        arm_a = len(set(k for k, r in zip(keys, rows) if r[1] == "A"))
        arm_b = len(set(k for k, r in zip(keys, rows) if r[1] == "B"))
        sizes = sorted(Counter(classes.values()).items())
        print("norm=%s distinct=%d expected=%s singletons=%d "
              "max_size=%d arm_a_distinct=%d arm_b_distinct=%d "
              "size_dist=%s"
              % (name, distinct, expected, singletons,
                 max(classes.values()), arm_a, arm_b,
                 ",".join("%d:%d" % kv for kv in sizes)))
    return keys_by_norm


def refines(keys_fine, keys_coarse):
    """True iff equal fine keys always imply equal coarse keys."""
    seen = {}
    for fine, coarse in zip(keys_fine, keys_coarse):
        if fine in seen:
            if seen[fine] != coarse:
                return False
        else:
            seen[fine] = coarse
    return True


def partition_equal(keys_a, keys_b):
    return refines(keys_a, keys_b) and refines(keys_b, keys_a)


# Refinement pairs true by construction (composition / projection).
REFINEMENTS = [
    ("raw", "strip_tone"),
    ("raw", "full_equivalence"),
    ("raw", "base_only"),
    ("strip_tone", "strip_tone_vs"),
    ("strip_tone_vs", "tone_vs_gender"),
    ("tone_vs_gender", "full_equivalence"),
    ("full_equivalence", "base_gender_neutral"),
    ("base_only", "base_gender_neutral"),
    ("strip_tone", "base_only"),
    ("gender_neutral", "full_equivalence"),
    ("full_equivalence", "full_first_component"),
]


def check_refinements(keys_by_norm):
    for fine, coarse in REFINEMENTS:
        ok = refines(keys_by_norm[fine], keys_by_norm[coarse])
        print("refines fine=%s coarse=%s ok=%s" % (fine, coarse, ok))
        assert ok, (fine, coarse)
    # Distinct counts must respect the lattice direction.
    d = dict((name, len(set(keys_by_norm[name])))
             for name, _fn, _e in NORMS)
    assert d["tone_vs_gender"] >= d["full_equivalence"] == 153
    assert d["tone_vs_gender"] <= d["strip_tone_vs"]
    # Incomparability witnesses are printed, not asserted.
    for a, b in (("full_equivalence", "base_only"),
                 ("tone_vs_gender", "base_only"),
                 ("tone_vs_gender", "gender_neutral")):
        print("partition_equal a=%s b=%s equal=%s "
              "a_refines_b=%s b_refines_a=%s"
              % (a, b, partition_equal(keys_by_norm[a], keys_by_norm[b]),
                 refines(keys_by_norm[a], keys_by_norm[b]),
                 refines(keys_by_norm[b], keys_by_norm[a])))
    return d


# --- kernel matrix: synthetic diff kinds vs invariance ---------------------
KERNEL_NORMS = ["raw", "strip_tone", "strip_tone_vs", "tone_vs_gender",
                "full_equivalence", "base_only", "base_gender_neutral"]
# (diff kind, row before, row after, invariant norm set)
KERNEL_CASES = [
    ("tone_substitution",
     (0x1F44D, 0x1F3FB), (0x1F44D, 0x1F3FF),
     ("strip_tone", "strip_tone_vs", "tone_vs_gender",
      "full_equivalence", "base_only", "base_gender_neutral")),
    ("tone_insertion_default_to_toned",
     (0x1F44D,), (0x1F44D, 0x1F3FD),
     ("strip_tone", "strip_tone_vs", "tone_vs_gender",
      "full_equivalence", "base_only", "base_gender_neutral")),
    ("fe0f_drop",
     (0x2764, 0xFE0F), (0x2764,),
     ("strip_tone_vs", "tone_vs_gender", "full_equivalence",
      "base_only", "base_gender_neutral")),
    ("gender_sign_swap",
     (0x1F9D1, ZWJ, 0x2642, 0xFE0F), (0x1F9D1, ZWJ, 0x2640, 0xFE0F),
     ("tone_vs_gender", "full_equivalence",
      "base_only", "base_gender_neutral")),
    ("person_base_swap_man_woman",
     (0x1F468, ZWJ, 0x2696, 0xFE0F), (0x1F469, ZWJ, 0x2696, 0xFE0F),
     ("tone_vs_gender", "full_equivalence", "base_gender_neutral")),
    ("hair_segment_drop",
     (0x1F9D1, 0x1F3FD, ZWJ, 0x1F9B0), (0x1F9D1, 0x1F3FD),
     ("full_equivalence", "base_only", "base_gender_neutral")),
    ("direction_segment_drop",
     (0x1F9D1, ZWJ, DIRECTION, 0xFE0F), (0x1F9D1,),
     ("full_equivalence", "base_only", "base_gender_neutral")),
    ("role_segment_change",
     (0x1F9D1, ZWJ, 0x1F692), (0x1F9D1, ZWJ, 0x2696, 0xFE0F),
     ("base_only", "base_gender_neutral")),
    ("pair_tail_truncation",
     (0x1F468, 0x1F3FB, ZWJ, 0x1F430), (0x1F468, 0x1F3FB),
     ("base_only", "base_gender_neutral")),
    ("base_identity_change",
     (0x1F600,), (0x1F601,),
     ()),
]


def check_kernel():
    for kind, before, after, invariant in KERNEL_CASES:
        actual = tuple(
            name for name in KERNEL_NORMS
            if NORM_FN[name](before) == NORM_FN[name](after))
        print("kernel diff=%s invariant=%s"
              % (kind, ",".join(actual) if actual else "none"))
        assert actual == invariant, (kind, actual, invariant)
    print("kernel_cases=%d norms=%d" % (len(KERNEL_CASES),
                                        len(KERNEL_NORMS)))


# --- sensitivity registry (dead family x sensitive x revival) --------------
# (family, seats, sensitive_to, invariant_under, revival_condition)
REGISTRY = [
    ("class_id_streams_14_norms", "005",
     "any diff changing that norm key sequence",
     "kernel diffs of that norm (kernel matrix)",
     "142 diff changes the norm key sequence; bounded novelty rerun"),
    ("cid_size_occ_full153_base129", "018+056",
     "role/base-identity/pair-tail diffs (full); base/person diffs (base)",
     "tone/FE0F/gender/hair/direction diffs (full); all non-base diffs (base)",
     "partition change under full or base_gender; else identical streams"),
    ("tone_rank_streams", "018",
     "tone diffs even when partition invariant",
     "FE0F/role/base diffs that keep tones and classes",
     "any tone diff in a multi-member class; tone-rank streams only"),
    ("canonical_repair_rerun", "035",
     "diffs outside its 22-variant repair neighbourhood",
     "diffs inside the neighbourhood already rerun",
     "142 diff kind/row not covered by a 035 variant"),
    ("arm_pair_relation_bits", "043",
     "diffs flipping a pair relation bit",
     "diffs preserving every pair relation",
     "relation bit flip; changed channels only"),
    ("novelty_bitstreams", "053",
     "partition change at any of its 6 levels",
     "kernel diffs of each level",
     "first/last-occurrence pattern change at a level"),
    ("rep_position_streams", "057",
     "partition change moving first/last occurrence",
     "kernel diffs of full/base norms",
     "representative position change"),
    ("equivalence_graph_edges", "068",
     "every modifier diff (edge defined by modifier difference)",
     "base-identity diffs creating/destroying no edge",
     "edge created/destroyed; changed-edge streams only"),
    ("modifier_position_component", "076",
     "syntax diffs: tone/VS/gender/direction position, segments",
     "base-identity swap with identical syntax",
     "syntax-changing diff only"),
    ("unicode_normalization_forms", "087",
     "introduction of a decomposable codepoint (changed_rows=0 proven)",
     "all current transcription diffs of tone/FE0F/gender/role kind",
     "142 row with NFC/NFD/NFKC/NFKD change; census first"),
    ("rep_glyph_streams", "096",
     "representative member glyph diff incl tone/FE0F",
     "non-representative kernel diffs",
     "diff on a representative row, or partition change"),
    ("recurrence_gap_streams", "110",
     "partition change under its keys",
     "kernel diffs of its keys",
     "gap sequence change"),
    ("cross_arm_offset_tone_gender_keys", "120",
     "key change under tone-stripped/gender-neutral keys",
     "tone diffs (tone key); gender diffs (gender key)",
     "nearest-equivalent offset change"),
    ("cross_arm_class_key_full_base", "126",
     "partition change under full153/base129",
     "kernel diffs of full/base norms",
     "offset stream change; gated as in 126"),
    ("raw_lowbyte_rgi_sel9_arm", "013+017+021-023+026",
     "any codepoint diff inside the read set; sel9 diff breaks H body",
     "diffs outside read windows; name-only diffs",
     "new diff in read set (123/134 covered known diffs); H verdict first if sel9"),
    ("tone_gender_digit_streams", "005+018+029",
     "tone/gender diffs",
     "base/role/FE0F diffs keeping tone/gender",
     "tone or gender digit change"),
    ("name_cldr_age_streams", "044+055+061+075+095+118",
     "base/role identity diffs; pair truncation (rank/status)",
     "tone/FE0F diffs",
     "identity diff changing name/CLDR/Age channel"),
    ("geometry_grey_coin_gated", "016+063+078+083+085+098+117+129+136+139",
     "nothing in the transcription (image channels)",
     "all transcription/normalization diffs",
     "no revival via 142; new named signal or author input only"),
    ("z_meta_h_algebra", "116+121+122+124+130+140",
     "nothing in the transcription (z/meta/H algebra)",
     "all transcription/normalization diffs",
     "no revival via 142; sel9 diff reopens H anchor only"),
]


def check_registry():
    assert len(REGISTRY) == 19, len(REGISTRY)
    for family, seats, sensitive, invariant, revival in REGISTRY:
        print("registry family=%s seats=%s sensitive=%s invariant=%s "
              "revival=%s" % (family, seats, sensitive, invariant, revival))
    # Closure needles verified by grep against ANALYSIS.md pre-delivery.
    with open(os.path.join(ROOT, "ANALYSIS.md"), encoding="utf-8") as fh:
        text = fh.read()
    for needle in ("full-equivalence classes 153",
                   "base+gender-neutral classes 129",
                   "zero exact duplicates",
                   "class-size stream",
                   "equivalence graph",
                   "cross-arm 153/129 class-key",
                   "Unicode normalization (087"):
        assert needle in text, needle
    print("registry_rows=%d needles_ok=True" % len(REGISTRY))


# --- bounded candidates on the new form ------------------------------------
def build_streams(keys):
    classes = Counter(keys)
    first_id = {}
    for k in keys:
        if k not in first_id:
            first_id[k] = len(first_id)
    sorted_id = dict((k, i) for i, k in enumerate(sorted(classes, key=repr)))
    occ_count = Counter()
    cid_first, cid_sorted, size, occ = [], [], [], []
    for k in keys:
        cid_first.append(first_id[k])
        cid_sorted.append(sorted_id[k])
        size.append(classes[k])
        occ.append(occ_count[k])
        occ_count[k] += 1
    streams = [("cid_first", cid_first), ("cid_sorted", cid_sorted),
               ("size", size), ("occ", occ)]
    for name, stream in streams:
        assert len(stream) == 256, name
        # cid <= 255 (distinct <= 256); size/occ bounded because the
        # partition refines full-153, so no class holds all 256 rows.
        assert all(0 <= v <= 255 for v in stream), name
    return streams


def generate(streams, rows, s_bytes):
    """Yield (family, scalar). Counted exactly in main()."""
    arm_a = [i for i, r in enumerate(rows) if r[1] == "A"]
    arm_b = [i for i, r in enumerate(rows) if r[1] == "B"]
    for name, stream in streams:
        scopes = [("full", stream),
                  ("armA", [stream[i] for i in arm_a]),
                  ("armB", [stream[i] for i in arm_b]),
                  ("rev", list(reversed(stream)))]
        for scope_name, seq in scopes:
            for start in range(len(seq) - 31):
                window = bytes(seq[start:start + 32])
                yield ("window:%s:%s" % (name, scope_name),
                       int.from_bytes(window, "big"))
                yield ("window:%s:%s" % (name, scope_name),
                       int.from_bytes(window, "little"))
        selections = [("sel9asc", SEL9),
                      ("sel9sorder", s_bytes),
                      ("sel9asc_rev", list(reversed(SEL9))),
                      ("sel9sorder_rev", list(reversed(s_bytes)))]
        for sel_name, positions in selections:
            picked = bytes(stream[p - 1] for p in positions)
            tiled = (picked * 4)[:32]
            yield ("sel9:%s:%s" % (name, sel_name),
                   int.from_bytes(tiled, "big"))
            yield ("sel9:%s:%s" % (name, sel_name),
                   int.from_bytes(tiled, "little"))
        for scope_name, seq in scopes[:3]:
            for mode in ("xor", "sum"):
                folded = bytearray(32)
                for j in range(32):
                    vals = seq[j::32]
                    if mode == "xor":
                        acc = 0
                        for v in vals:
                            acc ^= v
                    else:
                        acc = sum(vals) % 256
                    folded[j] = acc
                yield ("fold:%s:%s:%s" % (name, scope_name, mode),
                       int.from_bytes(bytes(folded), "big"))
                yield ("fold:%s:%s:%s" % (name, scope_name, mode),
                       int.from_bytes(bytes(folded), "little"))


def main():
    started = time.time()
    print("seat=147 equivalence-certificate")
    rows = load_rows()
    s_bytes, r_val, r_point, q_point = anchors(rows)
    keys_by_norm = census(rows)
    distinct = check_refinements(keys_by_norm)
    check_kernel()
    check_registry()

    new_keys = keys_by_norm["tone_vs_gender"]
    full_keys = keys_by_norm["full_equivalence"]
    coincident = partition_equal(new_keys, full_keys)
    print("new_form=tone_vs_gender distinct=%d full_distinct=153 "
          "partition_equal_full=%s"
          % (distinct["tone_vs_gender"], coincident))
    for name, _fn, _e in NORMS:
        if name != "tone_vs_gender":
            print("new_form_partition_equal norm=%s equal=%s"
                  % (name, partition_equal(new_keys, keys_by_norm[name])))

    generated = 0
    seen = set()
    hits = 0
    oracle_muls = 0
    if coincident:
        print("certificate=new_form_partition_coincides_with_full153 "
              "streams_identical_to_018_056 generated=0")
    else:
        streams = build_streams(new_keys)
        for family, value in generate(streams, rows, s_bytes):
            generated += 1
            scalar = value % oracle.N
            if scalar == 0 or scalar in seen:
                continue
            seen.add(scalar)
            point = oracle.mul_jac(scalar)
            oracle_muls += 1
            is_k = point is not None and point[0] % oracle.N == r_val
            is_d = (point is not None
                    and oracle.compress(point) == oracle.TARGET_PUBKEY)
            c_point = oracle.mul_jac(scalar, r_point)
            oracle_muls += 1
            is_c = c_point is not None and c_point == q_point
            for role, flag in (("k", is_k), ("d", is_d), ("c", is_c)):
                if flag:
                    hits += 1
                    print("HIT family=%s role=%s" % (family, role))
        # 4 streams x (644 windows + 4 sel9 + 6 folds) x 2 endians.
        assert generated == 4 * (644 + 4 + 6) * 2 == 5232, generated
        assert oracle_muls == 2 * len(seen), (oracle_muls, len(seen))
    print("generated=%d unique=%d oracle_muls=%d hits=%d elapsed=%.1fs"
          % (generated, len(seen), oracle_muls, hits,
             time.time() - started))
    print("verdict=certificate_pinned sensitivity_table_in_FINDINGS "
          "revival_rules_R1_R4")


if __name__ == "__main__":
    main()
