#!/usr/bin/env python3
"""Seat 044 emoji metadata channels (Batch 05).

Mission (seat 040 ranking #4): per-glyph emoji metadata as byte
streams/windows over full/arm/sel9 orders, checked as k (x(kG) mod n
== r, z-free) and as d (compress(dG) == target). Channels: Unicode
version-introduced era, CLDR group/subgroup and CLDR-order proxy,
general category, Unicode block, name length and other hash-free
name encodings (author: no hashing; nothing here hashes).

Provenance and limits, stated plainly:
  - stdlib unicodedata supplies category, combining class, bidi
    class, east-asian width and the base codepoint name. Its UCD
    version is printed (unidata_version). Codepoints newer than
    that UCD report category Cn and no name; those rows fall back
    to the CSV name for name length and are counted in the output.
  - stdlib carries no DerivedAge.txt and no emoji-test.txt, so
    version-introduced and CLDR order/group CANNOT be read exactly
    here. The embedded tables below are documented proxies:
    version era from codepoint-range landmarks of Unicode releases
    (individual glyphs may be off by one or more versions), CLDR
    group/subgroup from CSV-name keyword rules in CLDR top-level
    group order, and CLDR-order proxy = rank of the glyph in this
    256-set sorted by (group, subgroup, base codepoint). A negative
    kills these proxy channels only; the exact DerivedAge / exact
    CLDR sequence channels stay open until a coordinator supplies
    those data files. Nothing in the tables is presented as exact.
  - Block ranges are the standard Unicode block boundaries for the
    blocks present in the transcription; unknown codepoints get
    sentinel 255 and are counted, never silently dropped.
  - Metadata is taken from the first (base) codepoint of each
    glyph, except the per-codepoint family and the CSV name
    channels, which use the full glyph. Skin-tone modifiers, ZWJ
    and gender signs therefore enter only the per-codepoint family.
  - Name channels use the CSV name (community transcription, seat
    002) and, separately, the unicodedata base name. Seat 040
    already killed CSV name-length/word-count windows on their own;
    they are retained here only inside interleaved/sorted/sel9
    combinations and as the unicodedata-name variant, which 040
    did not test.

Deterministic, pure stdlib, bounded (8,136 generated candidates,
unique <= generated, one mul_jac each). Exit 0 on a clean negative.
A hit prints HIT plus a count only -- never the scalar, never a WIF.
No local execution was performed (CI-only law).
"""
import csv
import os
import sys
import time
import unicodedata
from collections import Counter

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


def load_rows():
    path = os.path.join(ROOT, "experiments",
                        "002-emoji-transcription", "transcription.csv")
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            cps = [int(tok, 16) for tok in row["codepoints_hex"].split()]
            rows.append({
                "index": int(row["index"]),
                "arm": row["arm"].strip(),
                "cps": cps,
                "base": cps[0],
                "name": row["name"],
            })
    rows.sort(key=lambda r: r["index"])
    assert len(rows) == 256
    assert [r["index"] for r in rows] == list(range(1, 257))
    return rows


ROWS = load_rows()
BY_POS = dict((r["index"], r) for r in ROWS)
ARM_A = [r for r in ROWS if r["arm"] == "A"]
ARM_B = [r for r in ROWS if r["arm"] == "B"]
SEL_ROWS = [BY_POS[p] for p in SEL]
SEL_SORDER_ROWS = [BY_POS[p] for p in S_BYTES]

# --- Embedded proxy tables (see module docstring for limits) ---

# Standard Unicode block boundaries for blocks present here.
BLOCKS = [
    (0x2000, 0x206F, "General Punctuation"),
    (0x2600, 0x26FF, "Miscellaneous Symbols"),
    (0x2700, 0x27BF, "Dingbats"),
    (0xFE00, 0xFE0F, "Variation Selectors"),
    (0x1F300, 0x1F5FF, "Miscellaneous Symbols and Pictographs"),
    (0x1F600, 0x1F64F, "Emoticons"),
    (0x1F650, 0x1F67F, "Ornamental Dingbats"),
    (0x1F680, 0x1F6FF, "Transport and Map Symbols"),
    (0x1F900, 0x1F9FF, "Supplemental Symbols and Pictographs"),
    (0x1FA70, 0x1FAFF, "Symbols and Pictographs Extended-A"),
]


def block_id(cp):
    for i, (lo, hi, _name) in enumerate(BLOCKS):
        if lo <= cp <= hi:
            return i
    return 255


# Approximate Unicode major version introduced, by codepoint range.
# Landmark ranges only; individual glyphs may differ. Checked in
# order, first match wins; defaults by broad range below.
VERSION_RANGES = [
    (0x2695, 0x2696, 4), (0x26A0, 0x26A0, 4),
    (0x26F9, 0x26F9, 6), (0x270A, 0x270A, 6),
    (0x1F3CB, 0x1F3CF, 7), (0x1F3FB, 0x1F3FF, 8),
    (0x1F441, 0x1F441, 7), (0x1F575, 0x1F575, 7),
    (0x1F57A, 0x1F57A, 9), (0x1F590, 0x1F596, 7),
    (0x1F641, 0x1F642, 7), (0x1F643, 0x1F644, 8),
    (0x1F918, 0x1F918, 8), (0x1F919, 0x1F91E, 9),
    (0x1F91F, 0x1F91F, 10), (0x1F920, 0x1F927, 9),
    (0x1F928, 0x1F92F, 10), (0x1F930, 0x1F930, 9),
    (0x1F931, 0x1F932, 10), (0x1F933, 0x1F93F, 9),
    (0x1F970, 0x1F970, 11), (0x1F971, 0x1F971, 12),
    (0x1F972, 0x1F972, 13), (0x1F973, 0x1F976, 11),
    (0x1F977, 0x1F978, 13), (0x1F979, 0x1F979, 14),
    (0x1F97A, 0x1F97F, 11), (0x1F9AF, 0x1F9AF, 12),
    (0x1F9B0, 0x1F9BA, 11), (0x1F9BB, 0x1F9BF, 12),
    (0x1F9C0, 0x1F9C3, 11), (0x1F9C4, 0x1F9C8, 12),
    (0x1F9CD, 0x1F9CF, 12), (0x1F9D0, 0x1F9E6, 10),
    (0x1F9E7, 0x1F9FF, 11),
    (0x1FA70, 0x1FA73, 12), (0x1FA74, 0x1FA74, 13),
    (0x1FA75, 0x1FA77, 15), (0x1FA78, 0x1FA7A, 13),
    (0x1FA7B, 0x1FA7C, 14), (0x1FA80, 0x1FA82, 12),
    (0x1FA83, 0x1FA86, 13), (0x1FA87, 0x1FA88, 15),
    (0x1FA90, 0x1FA95, 12), (0x1FA96, 0x1FAA8, 13),
    (0x1FAAC, 0x1FAAC, 14), (0x1FAC0, 0x1FAC2, 13),
    (0x1FAC3, 0x1FAC5, 14), (0x1FAE0, 0x1FAE7, 14),
    (0x1FAE8, 0x1FAE8, 15), (0x1FAEA, 0x1FAEA, 17),
    (0x1FAF0, 0x1FAF6, 14), (0x1FAF7, 0x1FAF8, 15),
]


def approx_major(cp):
    for lo, hi, major in VERSION_RANGES:
        if lo <= cp <= hi:
            return major
    if cp < 0x1F000:
        return 1
    if 0x1F300 <= cp <= 0x1F6FF:
        return 6
    if 0x1F900 <= cp <= 0x1F9FF:
        return 10
    if 0x1FA70 <= cp <= 0x1FAFF:
        return 13
    return 0


def version_era(cp):
    # 0 = pre-6.0 legacy BMP, else major - 5 (6->1, 17->12).
    major = approx_major(cp)
    if major < 6:
        return 0
    return major - 5


CATEGORIES = ["Lu", "Ll", "Lt", "Lm", "Lo", "Mn", "Mc", "Me",
              "Nd", "Nl", "No", "Pc", "Pd", "Ps", "Pe", "Pi",
              "Pf", "Po", "Sm", "Sc", "Sk", "So", "Zs", "Zl",
              "Zp", "Cc", "Cf", "Cs", "Co", "Cn"]
BIDI = ["L", "R", "AL", "EN", "ES", "ET", "AN", "CS", "B", "S",
        "WS", "ON", "LRE", "LRO", "RLE", "RLO", "PDF", "LRI",
        "RLI", "FSI", "PDI", "NSM", "BN"]
EAW = ["N", "Na", "H", "W", "F", "A"]


def table_id(table, value):
    if value in table:
        return table.index(value)
    return len(table)


# CLDR top-level groups in CLDR order (proxy classification below).
GROUPS = ["Smileys & Emotion", "People & Body", "Component",
          "Animals & Nature", "Food & Drink", "Travel & Places",
          "Activities", "Objects", "Symbols", "Flags"]
SUBGROUPS = ["face-smiling", "face-affection", "face-neutral",
             "face-sleepy", "face-unwell", "face-concerned",
             "face-negative", "face-costume", "cat-face",
             "monkey-face", "emotion", "hand-fingers-open",
             "hand-fingers-partial", "hand-single-finger",
             "hand-fingers-closed", "hands", "body-parts",
             "person", "person-gesture", "person-role",
             "person-fantasy", "person-activity", "person-sport",
             "person-resting", "family", "object", "symbol"]


def classify(row):
    """CLDR group/subgroup proxy from the CSV name. Coarse by design."""
    name = row["name"].lower()
    base = row["base"]

    def has(*words):
        return any(w in name for w in words)

    if "heart" in name and "heart hands" not in name:
        return (0, "emotion")
    if has("warning", "question mark"):
        return (8, "symbol")
    if has("grinning cat", "cat with tears", "cat face"):
        return (0, "cat-face")
    if "monkey" in name:
        return (0, "monkey-face")
    if has("skull and crossbones", "angry face with horns",
           "smiling face with horns", "genie") and "face" in name:
        return (0, "face-costume")
    if has("zzz", "thought balloon"):
        return (0, "emotion")
    if "face" in name or base in (0x1F47F, 0x1F608):
        if has("sleepy"):
            sub = "face-sleepy"
        elif has("vomiting", "woozy"):
            sub = "face-unwell"
        elif has("angry", "pouting"):
            sub = "face-negative"
        elif has("fearful", "astonished", "hushed", "pensive",
                 "disappointed", "frowning", "holding back tears",
                 "shaking", "saluting", "raised eyebrow"):
            sub = "face-concerned"
        elif has("kissing"):
            sub = "face-affection"
        elif has("winking", "grinning", "smiling"):
            sub = "face-smiling"
        else:
            sub = "face-neutral"
        return (0, sub)
    if has("key", "unlocked", "coin", "abacus", "puzzle piece",
           "light bulb"):
        return (7, "object")
    head = name.split(":")[0].split(",")[0].strip()
    if head in ("nose", "ear", "leg", "foot", "eye",
                "ear with hearing aid", "flexed biceps"):
        return (1, "body-parts")
    first = name.split(":")[0].split(",")[0]
    if has("pointing", "index") and "person" not in first:
        return (1, "hand-single-finger")
    if has("fist", "thumbs up"):
        return (1, "hand-fingers-closed")
    if has("pinched", "pinching", "crossed fingers", "horns",
           "love-you", "call me", "selfie"):
        return (1, "hand-fingers-partial")
    if has("folded hands", "clapping", "handshake", "raising hands",
           "heart hands", "palms up"):
        return (1, "hands")
    if has("waving hand", "victory hand", "ok hand", "vulcan",
           "palm down", "palm up", "leftwards hand",
           "rightwards hand", "pushing hand", "hand with fingers",
           "writing hand", "raised hand", "backhand"):
        return (1, "hand-fingers-open")
    if has("bunny ears"):
        return (1, "family")
    if has("elf", "genie", "vampire", "zombie", "mage",
           "superhero", "supervillain", "merperson", "fairy"):
        return (1, "person-fantasy")
    if has("running", "walking", "climbing", "swimming", "biking",
           "rowing", "lifting weights", "golfing", "bouncing ball",
           "kneeling", "standing", "dancing", "ballet"):
        return (1, "person-sport")
    if has("steamy room", "getting massage", "getting haircut",
           "in manual wheelchair", "in motorized wheelchair",
           "with white cane", "deaf", "feeding baby"):
        return (1, "person-activity")
    if has("gesturing", "shrugging", "facepalming", "pouting",
           "frowning", "raising hand", "bowing", "tipping hand",
           "levitating"):
        return (1, "person-gesture")
    if has("judge", "firefighter", "health worker", "teacher",
           "technologist", "office worker", "mechanic", "scientist",
           "artist", "cook", "farmer", "singer", "student",
           "factory worker", "pilot", "guard", "police",
           "construction worker", "detective", "astronaut", "ninja",
           "prince", "princess", "crown", "santa"):
        return (1, "person-role")
    return (1, "person")


# --- Channels ---

UNKNOWN_NAME = 0
CN_COUNT = 0
BLOCK_UNKNOWN = 0


def build_channels():
    global UNKNOWN_NAME, CN_COUNT, BLOCK_UNKNOWN
    per_row = []
    for row in ROWS:
        base = row["base"]
        ch = chr(base)
        category = unicodedata.category(ch)
        if category == "Cn":
            CN_COUNT += 1
        try:
            uni_name = unicodedata.name(ch)
        except ValueError:
            uni_name = row["name"]
            UNKNOWN_NAME += 1
        bid = block_id(base)
        if bid == 255:
            BLOCK_UNKNOWN += 1
        group, subgroup = classify(row)
        assert subgroup in SUBGROUPS, subgroup
        first_alpha = [c for c in row["name"].lower() if c.isalpha()]
        per_row.append({
            "version_era": version_era(base),
            "block_id": bid,
            "category_id": table_id(CATEGORIES, category),
            "combining": unicodedata.combining(ch),
            "bidi_id": table_id(BIDI, unicodedata.bidirectional(ch)),
            "eaw_id": table_id(EAW, unicodedata.east_asian_width(ch)),
            "group_id": group,
            "subgroup_id": SUBGROUPS.index(subgroup),
            "name_len_csv": len(row["name"]),
            "name_len_uni": len(uni_name),
            "name_words": len(row["name"].split()),
            "name_first_letter": (ord(first_alpha[0]) - 97
                                  if first_alpha else 255),
        })
    # CLDR-order proxy: rank in this set sorted by group, subgroup,
    # base codepoint, then transcription index (stable, total).
    order = sorted(range(256),
                   key=lambda i: (per_row[i]["group_id"],
                                  per_row[i]["subgroup_id"],
                                  ROWS[i]["base"],
                                  ROWS[i]["index"]))
    rank = [0] * 256
    for pos, i in enumerate(order):
        rank[i] = pos
    assert sorted(rank) == list(range(256))
    for i in range(256):
        per_row[i]["cldr_rank"] = rank[i]
    names = ["version_era", "block_id", "category_id", "combining",
             "bidi_id", "eaw_id", "group_id", "subgroup_id",
             "cldr_rank", "name_len_csv", "name_len_uni",
             "name_words", "name_first_letter"]
    channels = {}
    for name in names:
        values = [per_row[i][name] for i in range(256)]
        assert all(0 <= v <= 255 for v in values), name
        channels[name] = values
    return channels, per_row


CHANNELS, PER_ROW = build_channels()
CHANNEL_NAMES = sorted(CHANNELS)
assert len(CHANNEL_NAMES) == 13


def stream_for(name, rows):
    idx = dict((r["index"], i) for i, r in enumerate(ROWS))
    return bytes(CHANNELS[name][idx[r["index"]]] for r in rows)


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
    STATS[family] = (gen, uniq, hits)


def check_bytes(family, data):
    assert len(data) == 32
    check(family, int.from_bytes(data, "big"))


def windows(family, stream):
    for start in range(len(stream) - 31):
        check_bytes(family, stream[start:start + 32])


def tile(values, length=32):
    return bytes(values[i % len(values)] for i in range(length))


def anchors():
    assert HEADER == 39
    assert len(ARM_A) == 128 and len(ARM_B) == 128
    assert all(b % 2 == 1 for b in S_BYTES)
    assert len(set(S_BYTES)) == 9
    low = bytes(cp & 0xFF for r in SEL_ROWS for cp in r["cps"])
    assert low == H_BODY, "sel9 body anchor"
    assert oracle.compress(oracle.mul_jac(1)) == bytes.fromhex(
        "0279be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798")
    # Embedded-table synthetic controls (labelled synthetic).
    assert block_id(0x200D) == 0
    assert block_id(0x2764) == 2
    assert block_id(0xFE0F) == 3
    assert block_id(0x1F600) == 5
    assert block_id(0x1FA99) == 9
    assert version_era(0x2764) == 0
    assert version_era(0x1F600) == 1
    assert version_era(0x1F3FB) == 3
    assert classify({"name": "red heart", "base": 0x2764}) == \
        (0, "emotion")
    assert classify({"name": "key", "base": 0x1F511}) == (7, "object")
    print("anchor_ok=True unidata_version=%s unknown_name=%d "
          "cn_count=%d block_unknown=%d sel=%s"
          % (unicodedata.unidata_version, UNKNOWN_NAME, CN_COUNT,
             BLOCK_UNKNOWN, ",".join(str(p) for p in SEL)))
    for name in CHANNEL_NAMES:
        counts = Counter(CHANNELS[name])
        census = (sorted(counts.items()) if len(counts) <= 40
                  else "omitted_distinct_gt_40")
        print("channel=%s distinct=%d min=%d max=%d census=%s"
              % (name, len(counts), min(counts), max(counts), census))


COMBOS = [("version_era", "group_id"),
          ("block_id", "category_id"),
          ("group_id", "subgroup_id"),
          ("name_len_csv", "version_era"),
          ("version_era", "block_id", "category_id", "group_id")]


def interleaved(combo, rows):
    idx = dict((r["index"], i) for i, r in enumerate(ROWS))
    out = []
    for r in rows:
        i = idx[r["index"]]
        for name in combo:
            out.append(CHANNELS[name][i])
    return bytes(out)


def families():
    # 13 channels x (full 225 + armA 97 + armB 97) windows = 5447.
    for name in CHANNEL_NAMES:
        for rows in (ROWS, ARM_A, ARM_B):
            windows("meta_window", stream_for(name, rows))
    # Reversed full order, 3 key channels x 225 = 675.
    for name in ("version_era", "group_id", "cldr_rank"):
        windows("meta_window_rev", stream_for(name, ROWS)[::-1])
    # Interleaved metadata tuples, glyph-aligned windows, full
    # order: 4 width-2 combos x 241 + 1 width-4 combo x 249 = 1213.
    for combo in COMBOS:
        stream = interleaved(combo, ROWS)
        width = len(combo)
        for start in range(0, len(stream) - 31, width):
            check_bytes("meta_interleaved", stream[start:start + 32])
    # Metadata as permutation: sort glyphs by channel value, read
    # base low bytes. 3 keys x 225 windows = 675.
    for name in ("version_era", "group_id", "name_len_csv"):
        order = sorted(range(256),
                       key=lambda i: (CHANNELS[name][i],
                                      ROWS[i]["index"]))
        stream = bytes(ROWS[i]["base"] & 0xFF for i in order)
        windows("meta_sorted_lowbyte", stream)
    # Whole-stream integer mod n + XOR fold, per channel:
    # 13 x (3 whole + 3 fold) = 78.
    for name in CHANNEL_NAMES:
        for rows in (ROWS, ARM_A, ARM_B):
            stream = stream_for(name, rows)
            check("meta_whole_fold",
                  int.from_bytes(stream, "big") % N)
            folded = bytearray(32)
            for i, v in enumerate(stream):
                folded[i % 32] ^= v
            check_bytes("meta_whole_fold", bytes(folded))
    # Sel9 exact forms, tiled to 32: 13 channels x 2 orders
    # + 5 combos x 2 orders = 36.
    for name in CHANNEL_NAMES:
        for rows in (SEL_ROWS, SEL_SORDER_ROWS):
            check_bytes("meta_sel9", tile(list(stream_for(name, rows))))
    for combo in COMBOS:
        for rows in (SEL_ROWS, SEL_SORDER_ROWS):
            check_bytes("meta_sel9", tile(list(interleaved(combo, rows))))
    # Per-codepoint metadata (modifiers/ZWJ/gender included):
    # 3 kinds x (sel9 asc tiled + sel9 s-order tiled + armA first32
    # + armA last32) = 12.
    kinds = [("version_era", version_era), ("block_id", block_id),
             ("category_id",
              lambda cp: table_id(
                  CATEGORIES, unicodedata.category(chr(cp))))]
    for _kind, fn in kinds:
        for rows in (SEL_ROWS, SEL_SORDER_ROWS):
            values = [fn(cp) for r in rows for cp in r["cps"]]
            check_bytes("meta_percp", tile(values))
        arm_values = bytes(fn(cp) for r in ARM_A for cp in r["cps"])
        assert len(arm_values) >= 64
        check_bytes("meta_percp", arm_values[:32])
        check_bytes("meta_percp", arm_values[-32:])


EXPECTED = {
    "meta_window": 5447,
    "meta_window_rev": 675,
    "meta_interleaved": 1213,
    "meta_sorted_lowbyte": 675,
    "meta_whole_fold": 78,
    "meta_sel9": 36,
    "meta_percp": 12,
}


def main():
    started = time.time()
    anchors()
    families()
    total_gen = 0
    total_uniq = 0
    for family in sorted(STATS):
        gen, uniq, hits = STATS[family]
        total_gen += gen
        total_uniq += uniq
        print("family=%s generated=%d unique=%d hits=%d"
              % (family, gen, uniq, hits))
        assert gen == EXPECTED[family], family
    assert total_gen == 8136
    assert total_uniq == MULS
    print("total_generated=%d total_unique=%d oracle_muls=%d "
          "elapsed=%.2fs" % (total_gen, total_uniq, MULS,
                             time.time() - started))
    if HITS:
        print("HIT count=%d" % HITS)
    else:
        print("hits=0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
