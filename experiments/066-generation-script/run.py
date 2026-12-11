#!/usr/bin/env python3
"""Seat 066 author generation-script reconstruction (Batch 07).

Question (seat 060 item 6): does the 256 set and its draw order match
a plausible author generation script -- a contiguous or
category-filtered slice of emoji-test order, a sorted/filtered emoji
table, or a library-default emoji list order?

Ordering sources encoded as data below (see FINDINGS.md):
emoji-test.txt is in CLDR order, not codepoint order; the Python
emoji package data is generated from emoji-test.txt; emoji-datasource
sort_order is a global index based on Unicode CLDR ordering. So the
library-default order and the emoji-test order are the same CLDR
family, while a sorted table is codepoint/name order. This seat has
no exact emoji-test table (that supply is seat 061); CLDR order is
tested through a documented bucket proxy plus necessary conditions
that do not need the table (codepoint span, category exceptions,
order correlation, adjacency clustering vs permutation control).

Pre-registered verdict rules (fixed before CI, printed by code):
ordered slice/table/library hypotheses need max |Spearman rho| > 0.9
over the six orderings; 0.19 < max |rho| <= 0.9 is weak signal only
(null sd of rho at n=256 is about 0.063); a codepoint-contiguous
slice is rejected if the distinct-base span exceeds 1024; a pure
People-and-Body category filter is rejected (proxy) if face+other
exceptions reach 5; sample-then-shuffle from a large pool is
consistent only if max |rho| < 0.19, subgroup adjacency is within
3 sd of the permutation control, and exact duplicates are zero.

Candidate streams: within-set rank transforms under the six script
orderings (adjacent rank delta, rank xor draw index, rank plus/minus
draw index). Plain rank windows are dead (seat 044 CLDR proxy) and
Lehmer digits are dead (seat 038); these transforms are neither.
True pool indices (rank in the full emoji-test table, needing more
than one byte) are NOT tested here and remain for seat 061 data.
Each unique candidate is checked once with mul_jac as k (x mod n
== r, z-free) and as d (target pubkey). A hit prints HIT + family
only, never the scalar. Deterministic, pure stdlib, exit 0 on a
clean negative. No local execution was performed (CI only law).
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

# Ordering-source data supplied in-seat (citations in FINDINGS.md).
SOURCES = [
    ("emoji_test_order", "CLDR order, not codepoint order",
     "https://www.unicode.org/Public/emoji/4.0//emoji-test.txt"),
    ("emoji_ordering_chart", "CLDR ordering, groups like with like",
     "https://www.unicode.org/emoji/charts-14.0/emoji-ordering.txt"),
    ("python_emoji_data", "generated from emoji-test.txt pipeline",
     "https://adamj.eu/tech/2026/08/12/python-introducing-emojet/"),
    ("emoji_datasource_sort_order", "global index, CLDR ordering",
     "https://iamcal.github.io/emoji-data/"),
    ("full_emoji_list", "ordering based on Unicode CLDR data",
     "https://unicode.org/emoji/charts-16.0/full-emoji-list.html"),
]

TONES = [0x1F3FB, 0x1F3FC, 0x1F3FD, 0x1F3FE, 0x1F3FF]
PERSON_CPS = [0x1F468, 0x1F469, 0x1F9D1]

# CLDR-proxy buckets in approximate CLDR group order: Smileys first,
# then People-and-Body subgroups (hands, body, person, gesture, role,
# fantasy, activity/sport), then everything else. Keyword rules over
# the CSV name; a proxy, not emoji-test.txt (see FINDINGS limits).
BUCKETS = ["face", "hand", "body", "person", "gesture", "role",
           "fantasy", "activity", "other"]
ROLE_WORDS = ["worker", "teacher", "cook", "farmer", "artist",
              "scientist", "technologist", "student", "firefighter",
              "police", "detective", "astronaut", "mechanic", "judge",
              "health", "office", "singer", "pilot", "guard",
              "construction", "factory", "business", "graduat"]
FANTASY_WORDS = ["vampire", "elf", "genie", "mermaid", "merman",
                 "superhero", "supervillain", "prince", "princess",
                 "santa", "claus", "fairy", "mage", "zombie", "angel",
                 "crown", "veil", "tuxedo"]
ACTIVITY_WORDS = ["climbing", "walking", "running", "swimming",
                  "lifting", "bouncing", "rowing", "biking",
                  "mountain biking", "yoga", "dancing", "surfing",
                  "golfing", "fishing", "cartwheeling", "juggling",
                  "kneeling", "standing", "wheelchair", "cane",
                  "steamy", "sauna", "bath", "sleeping", "in bed",
                  "meditat", "bowing", "massage", "haircut"]
GESTURE_WORDS = ["gesturing", "shrugging", "facepalming", "pouting",
                 "frowning", "raising hand", "tipping", "deaf",
                 "feeding", "holding", "kiss", "couple", "family",
                 "people", "men ", "women ", "handshake"]
HAND_WORDS = ["hand", "finger", "fist", "palm", "thumb", "pointing",
              "victory", "vulcan", "horns", "pinched", "pinching",
              "writing hand", "nail", "clapping", "folded", "love-you",
              "call me", "crossed", "middle finger", "backhand"]
BODY_WORDS = ["nose", "ear", "eye", "brain", "foot", "leg", "tooth",
              "bone", "tongue", "mouth", "heart", "lungs", "arm",
              "mechanical"]


def bucket_of(name):
    low = name.lower()
    if "face" in low or low == "zzz":
        return 0
    for w in ROLE_WORDS:
        if w in low:
            return 5
    for w in FANTASY_WORDS:
        if w in low:
            return 6
    for w in ACTIVITY_WORDS:
        if w in low:
            return 7
    for w in HAND_WORDS:
        if w in low:
            return 1
    for w in BODY_WORDS:
        if w in low:
            return 2
    for w in GESTURE_WORDS:
        if w in low:
            return 4
    if ("man" in low or "woman" in low or "person" in low
            or "boy" in low or "girl" in low or "pregnant" in low
            or "blond" in low or "beard" in low or "older" in low
            or "child" in low or "baby" in low):
        return 3
    return 8


def load_rows():
    path = os.path.join(ROOT, "experiments",
                        "002-emoji-transcription", "transcription.csv")
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            cps = tuple(int(tok, 16)
                        for tok in row["codepoints_hex"].split())
            tone = 0
            for cp in cps:
                if cp in TONES:
                    tone = cp - 0x1F3FB + 1
                    break
            rows.append({
                "index": int(row["index"]),
                "arm": row["arm"].strip(),
                "cps": cps,
                "base": cps[0],
                "name": row["name"].strip(),
                "skin": row["skin_tone"].strip(),
                "tone": tone,
                "bucket": bucket_of(row["name"].strip()),
            })
    rows.sort(key=lambda r: r["index"])
    assert len(rows) == 256
    assert [r["index"] for r in rows] == list(range(1, 257))
    return rows


ROWS = load_rows()
BY_POS = dict((r["index"], r) for r in ROWS)


def low_bytes(rows):
    return bytes(cp & 0xFF for r in rows for cp in r["cps"])


def on_curve_body(body):
    if len(body) != 32:
        return False
    x = int.from_bytes(body, "big")
    if x >= P:
        return False
    y2 = (pow(x, 3, P) + 7) % P
    y = pow(y2, (P + 1) // 4, P)
    return (y * y) % P == y2


def pearson(xs, ys):
    n = len(xs)
    mx = sum(xs) / n
    my = sum(ys) / n
    cov = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    vx = sum((x - mx) ** 2 for x in xs)
    vy = sum((y - my) ** 2 for y in ys)
    if vx == 0 or vy == 0:
        return 0.0
    return cov / math.sqrt(vx * vy)


def anchors():
    assert HEADER == 39
    assert all(b % 2 == 1 for b in S_BYTES)
    assert len(set(S_BYTES)) == 9
    assert SEL == [11, 41, 43, 91, 137, 161, 171, 177, 217]
    assert all(BY_POS[p]["arm"] == "A" for p in SEL)
    arms = [r["arm"] for r in ROWS]
    assert arms.count("A") == 128 and arms.count("B") == 128
    assert all(arms[i] == ("A" if i % 2 == 0 else "B")
               for i in range(256))
    assert low_bytes([BY_POS[p] for p in SEL]) == H_BODY
    assert on_curve_body(H_BODY)
    # Zero exact duplicates: proven census (ANALYSIS.md Batch 01).
    assert len(set(r["cps"] for r in ROWS)) == 256
    assert oracle.compress(oracle.mul_jac(1)) == bytes.fromhex(
        "0279be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798")
    # Synthetic statistic controls (arithmetic identities only).
    ident = list(range(256))
    assert abs(pearson(ident, ident) - 1.0) < 1e-9
    assert abs(pearson(ident, ident[::-1]) + 1.0) < 1e-9
    print("anchor_ok=True sel=%s arms=128/128 exact_dup=0"
          % ",".join(str(p) for p in SEL))


def census():
    def count(pred):
        return sum(1 for r in ROWS if pred(r))

    bases = [r["base"] for r in ROWS]
    distinct_bases = sorted(set(bases))
    mult = {}
    for b in bases:
        mult[b] = mult.get(b, 0) + 1
    mult_hist = {}
    for v in mult.values():
        mult_hist[v] = mult_hist.get(v, 0) + 1
    stripped = set(tuple(cp for cp in r["cps"] if cp not in TONES)
                   for r in ROWS)
    tone_hist = [count(lambda r, t=t: r["tone"] == t)
                 for t in range(6)]
    bucket_hist = [count(lambda r, b=b: r["bucket"] == b)
                   for b in range(len(BUCKETS))]
    skin_hist = {}
    for r in ROWS:
        skin_hist[r["skin"]] = skin_hist.get(r["skin"], 0) + 1
    span = distinct_bases[-1] - distinct_bases[0]
    print("census distinct_bases=%d base_span=%d base_min=%04X "
          "base_max=%04X density=%.6f mult_hist=%s "
          "tone_stripped_distinct=%d distinct_names=%d"
          % (len(distinct_bases), span, distinct_bases[0],
             distinct_bases[-1], len(distinct_bases) / (span + 1),
             sorted(mult_hist.items()), len(stripped),
             len(set(r["name"] for r in ROWS))))
    print("census tone_hist_0_to_5=%s multi_tone=%d skin_hist=%s"
          % (tone_hist,
             count(lambda r: sum(1 for cp in r["cps"]
                                 if cp in TONES) > 1),
             sorted(skin_hist.items())))
    print("census bucket_hist=%s"
          % list(zip(BUCKETS, bucket_hist)))
    print("census has_tone=%d has_zwj=%d has_vs16=%d gender_f=%d "
          "gender_m=%d facing_right=%d single_cp=%d person_cp=%d "
          "bmp_base=%d astral_base=%d"
          % (count(lambda r: r["tone"] > 0),
             count(lambda r: 0x200D in r["cps"]),
             count(lambda r: 0xFE0F in r["cps"]),
             count(lambda r: 0x2640 in r["cps"]),
             count(lambda r: 0x2642 in r["cps"]),
             count(lambda r: 0x27A1 in r["cps"]),
             count(lambda r: len(r["cps"]) == 1),
             count(lambda r: any(cp in PERSON_CPS
                                 for cp in r["cps"])),
             count(lambda r: r["base"] < 0x10000),
             count(lambda r: r["base"] >= 0x10000)))
    tone_bearing = sum(tone_hist[1:])
    if tone_bearing > 0:
        expect = tone_bearing / 5.0
        chi2 = sum((c - expect) ** 2 / expect for c in tone_hist[1:])
    else:
        chi2 = 0.0
    print("census tone_chi2_uniform_df4=%.3f tone_bearing=%d"
          % (chi2, tone_bearing))
    return {
        "span": span,
        "distinct_bases": len(distinct_bases),
        "exceptions": bucket_hist[0] + bucket_hist[8],
        "people_proxy": 256 - bucket_hist[0] - bucket_hist[8],
        "bucket_hist": bucket_hist,
    }


def ordering_keys():
    def utf8_key(r):
        text = "".join(chr(cp) for cp in r["cps"])
        return (text.encode("utf-8"), r["index"])

    return [
        ("base_cp", lambda r: (r["base"], r["cps"], r["index"])),
        ("tuple_lex", lambda r: (r["cps"], r["index"])),
        ("name_alpha",
         lambda r: (r["name"].lower(), r["cps"], r["index"])),
        ("utf8_lex", utf8_key),
        ("cldr_proxy",
         lambda r: (r["bucket"], r["base"], r["cps"], r["index"])),
        ("tone_then_base",
         lambda r: (r["tone"], r["base"], r["cps"], r["index"])),
    ]


def rank_sequence(key):
    ordered = sorted(ROWS, key=key)
    rank = {}
    for pos, r in enumerate(ordered):
        rank[r["index"]] = pos
    return [rank[r["index"]] for r in ROWS], rank


def order_stats():
    results = {}
    for name, key in ordering_keys():
        seq, rank = rank_sequence(key)
        assert sorted(seq) == list(range(256))
        rho = pearson(list(range(256)), seq)
        inversions = sum(1 for i in range(256)
                         for j in range(i + 1, 256)
                         if seq[i] > seq[j])
        ascents = sum(1 for i in range(255) if seq[i + 1] > seq[i])
        mean_delta = (sum(abs(seq[i + 1] - seq[i])
                          for i in range(255)) / 255.0)
        longest = 1
        run = 1
        for i in range(255):
            if seq[i + 1] > seq[i]:
                run += 1
                longest = max(longest, run)
            else:
                run = 1
        arm_rho = []
        for arm in ("A", "B"):
            sub = [seq[i] for i in range(256)
                   if ROWS[i]["arm"] == arm]
            arm_rho.append(pearson(list(range(128)), sub))
        print("order name=%s rho=%.4f rho_arm_a=%.4f rho_arm_b=%.4f "
              "inversions=%d ascents=%d mean_abs_delta=%.2f "
              "longest_ascending_run=%d"
              % (name, rho, arm_rho[0], arm_rho[1], inversions,
                 ascents, mean_delta, longest))
        results[name] = {"seq": seq, "rank": rank, "rho": rho}
    print("order_null rho_sd=0.063 ascents_mean=127.5 "
          "mean_abs_delta_mean=85.33 inversions_mean=16320")
    return results


def adjacency_stats():
    label_sets = [
        ("same_base", [r["base"] for r in ROWS]),
        ("same_bucket", [r["bucket"] for r in ROWS]),
        ("same_tone", [r["tone"] for r in ROWS]),
        ("same_first_word",
         [r["name"].lower().split(" ")[0] for r in ROWS]),
    ]

    def adjacent(labels):
        return sum(1 for i in range(255) if labels[i] == labels[i + 1])

    # Deterministic LCG permutation control, 200 shuffles.
    state = [123456789]

    def randbelow(m):
        state[0] = (1103515245 * state[0] + 12345) % (1 << 31)
        return state[0] % m

    trials = dict((name, []) for name, _ in label_sets)
    for _ in range(200):
        perm = list(range(256))
        for i in range(255, 0, -1):
            j = randbelow(i + 1)
            perm[i], perm[j] = perm[j], perm[i]
        assert sorted(perm) == list(range(256))
        for name, labels in label_sets:
            shuffled = [labels[perm[i]] for i in range(256)]
            trials[name].append(adjacent(shuffled))
    out = {}
    for name, labels in label_sets:
        obs = adjacent(labels)
        vals = trials[name]
        mean = sum(vals) / len(vals)
        var = sum((v - mean) ** 2 for v in vals) / len(vals)
        sd = math.sqrt(var)
        z = (obs - mean) / sd if sd > 0 else 0.0
        print("adjacency name=%s observed=%d control_mean=%.2f "
              "control_sd=%.2f z=%.2f" % (name, obs, mean, sd, z))
        out[name] = z
    return out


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


def check_bytes(family, data):
    assert len(data) == 32
    check(family, int.from_bytes(data, "big"))


def streams_for(seq):
    delta = [seq[0]] + [(seq[i] - seq[i - 1]) % 256
                         for i in range(1, 256)]
    return [
        ("delta", bytes(delta)),
        ("xor_draw", bytes(seq[i] ^ i for i in range(256))),
        ("plus_draw", bytes((seq[i] + i) % 256 for i in range(256))),
        ("minus_draw", bytes((seq[i] - i) % 256 for i in range(256))),
    ]


def candidates(order_results):
    for name, info in order_results.items():
        seq = info["seq"]
        rank = info["rank"]
        for tname, stream in streams_for(seq):
            assert len(stream) == 256
            for off in range(225):
                check_bytes("stream_window", stream[off:off + 32])
            if tname in ("delta", "xor_draw"):
                for arm in ("A", "B"):
                    sub = bytes(stream[i] for i in range(256)
                                if ROWS[i]["arm"] == arm)
                    assert len(sub) == 128
                    for off in range(97):
                        check_bytes("stream_arm_window",
                                    sub[off:off + 32])
            fold = bytearray(32)
            for i, b in enumerate(stream):
                fold[i % 32] ^= b
            check_bytes("stream_exact", stream[:32])
            check_bytes("stream_exact", stream[-32:])
            check_bytes("stream_exact", bytes(fold))
        for positions in (SEL, S_BYTES):
            sel_bytes = bytes(rank[p] for p in positions)
            tiled = (sel_bytes * 4)[:32]
            check_bytes("sel9_rank", tiled)


def verdicts(cen, order_results, adj):
    max_rho = max(abs(v["rho"]) for v in order_results.values())
    ordered = max_rho > 0.9
    weak = (not ordered) and max_rho > 0.19
    slice_cp_rejected = cen["span"] > 1024
    pure_filter_rejected = cen["exceptions"] >= 5
    shuffle_consistent = (max_rho < 0.19
                          and abs(adj["same_bucket"]) < 3.0)
    print("verdict max_abs_rho=%.4f ordered_match=%s weak_signal=%s"
          % (max_rho, ordered, weak))
    print("verdict slice_codepoint_contiguous=%s base_span=%d"
          % ("REJECTED" if slice_cp_rejected else "UNDECIDED",
             cen["span"]))
    print("verdict slice_cldr_ordered=%s sorted_table_ordered=%s "
          "library_default_ordered=%s"
          % ("SUPPORTED" if ordered else "REJECTED",
             "SUPPORTED" if ordered else "REJECTED",
             "SUPPORTED" if ordered else "REJECTED"))
    print("verdict pure_people_category_filter=%s exceptions=%d "
          "people_proxy=%d"
          % ("REJECTED_PROXY" if pure_filter_rejected else "UNDECIDED",
             cen["exceptions"], cen["people_proxy"]))
    print("verdict sample_shuffled_large_pool=%s "
          "bucket_adjacency_z=%.2f"
          % ("CONSISTENT" if shuffle_consistent else "UNDECIDED",
             adj["same_bucket"]))
    return max_rho


def main():
    started = time.time()
    for name, claim, url in SOURCES:
        print("source name=%s claim=%s url=%s" % (name, claim, url))
    anchors()
    cen = census()
    order_results = order_stats()
    adj = adjacency_stats()
    verdicts(cen, order_results, adj)
    candidates(order_results)
    total_gen = 0
    total_uniq = 0
    for family in sorted(STATS):
        gen, uniq, hits = STATS[family]
        total_gen += gen
        total_uniq += uniq
        print("family=%s generated=%d unique=%d hits=%d"
              % (family, gen, uniq, hits))
    # Exact generated counts by construction, 6 orderings:
    # stream_window:     6 x 4 transforms x 225 windows = 5400
    # stream_arm_window: 6 x 2 transforms x 2 arms x 97 = 2328
    # stream_exact:      6 x 4 transforms x 3 forms     =   72
    # sel9_rank:         6 x 2 position orders          =   12
    assert STATS["stream_window"][0] == 5400
    assert STATS["stream_arm_window"][0] == 2328
    assert STATS["stream_exact"][0] == 72
    assert STATS["sel9_rank"][0] == 12
    assert total_gen == 7812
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
