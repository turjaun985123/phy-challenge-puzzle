#!/usr/bin/env python3
"""Seat 068: equivalence graph edge stream (Batch 07, seat 060 rank 8).

Hypothesis: "proof-of-equivalence" names a pairwise structure, not
only the class structures seats 005/018/056/057 read (class ids,
sizes, representatives -- all dead).  Build the graph over the 256
transcription rows whose edges join rows differing by exactly one
modifier unit, then read the degree stream and the edge-endpoint
streams in draw order as candidate scalars for k (x(k*G) mod n == r,
z-free) and d (d*G vs target pubkey), one oracle.mul_jac per unique
scalar serving both checks.

Edge definition (precise; classify() below is the definition).
Rows are codepoint tuples from transcription.csv.  A row splits
into ZWJ parts at U+200D: part 0 is the base component, parts >= 1
are ZWJ components (role, gender sign, direction, hair, second
person, ...).  Modifier units attach after the base codepoint,
never before it.  Two distinct rows have an edge iff exactly one of
these single-unit differences separates them, finer type winning
when several descriptions fit the same pair (one edge, one type):

  tone      one skin-tone codepoint (U+1F3FB..U+1F3FF) substituted
            for another, inserted, or deleted; rest identical.
  gender    one of: gender sign U+2640 <-> U+2642 substituted;
            a gender segment (ZWJ + sign, optional VS) inserted or
            deleted; or one base codepoint substituted within a
            gender group (man/woman/person, old man/woman/older
            person, boy/girl/child, prince/princess/crown person,
            pregnant man/woman/person, woman/man dancing,
            Santa/Mrs Claus, veil/tuxedo -- GENDER_GROUPS below);
            rest identical.  Blond/bearded person are NOT gender
            variants here: they differ by more than gender.
  direction a facing-right segment (ZWJ + U+27A1, optional VS,
            seat 005's direction component) inserted or deleted;
            rest identical.
  vs        one variation selector U+FE0E/U+FE0F inserted, deleted,
            or substituted for the other; rest identical.  A VS
            inside an inserted gender/direction segment belongs to
            that segment, not to a second difference.
  zwj_part  exactly one whole ZWJ component (part index >= 1)
            substituted, inserted, or deleted, all other parts
            identical.  The component is one unit, so a role swap
            whose parts also differ in VS (e.g. U+2696 U+FE0F vs
            U+1F692) is still one zwj_part difference; but if the
            parts differ only by tone/gender/direction/VS, the
            finer type above claims the edge.  Hair components are
            zwj_part units.  A part-0 (base) difference that is not
            tone/gender/VS is never an edge, and two differences in
            two parts (or tone+gender in part 0) are never an edge.

Consequences asserted in CI (proven by construction): every edge
lies inside one base+gender-neutral class (129 classes, seat 018),
and every non-zwj_part edge lies inside one full-equivalence class
(153 classes, seats 005/018).  Components therefore refine the
129 classes; the census prints how far.

Streams (draw order = transcription index 1..256, arm A odd):
  degree streams (256 bytes each): total degree and per-type
    degree for the five types, one byte per row.
  endpoint streams (edges sorted by (lo, hi) 1-based positions):
    lo-1, hi-1, interleaved lo-1/hi-1, interleaved hi-1/lo-1,
    hi-lo, edge type code 0..4, per-type interleaved lo-1/hi-1;
    plus adjacency in draw order: neighbour-1 flattened over
    rows 1..256 (neighbours ascending), and directed pairs
    (row-1, neighbour-1) flattened the same way.  Position 256
    encodes as 255 (minus-1), never wrapping to 0.
Windows: degree streams get every contiguous 32-byte window over
full / arm-A / arm-B scopes; endpoint streams get 32-byte windows
at a pre-registered stride (smallest power of two keeping total
window starts <= 2500, last start always included) so the mul
count is bounded whatever the edge count turns out to be.
Reversed windows are not generated: a reversed window read
big-endian is the forward window read little-endian.  Exact forms
per stream: whole stream and first/last 32 bytes (tiled if
shorter), sel9 byte picks (s-byte values as indices modulo stream
length, s order and ascending; degree streams also pick the
proven sel9 row positions) tiled to 32 and exact 9 bytes, and
cyclic xor/add column folds to 32 -- all big- and little-endian.

Laws: deterministic, pure stdlib, no network, no hashing of
candidates, bounded generated count (asserted <= 11000), exit 0
on a clean negative.  A hit prints HIT plus family labels only,
never the scalar, never a WIF.  No local execution was performed
(CI-only law); edge counts are printed by CI, not asserted here.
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
VS_SET = (0xFE0E, 0xFE0F)
HAIR = (0x1F9B0, 0x1F9B1, 0x1F9B2, 0x1F9B3)
GENDER_SIGNS = (0x2640, 0x2642)
DIRECTION_CPS = (0x27A1,)
TYPES = ("tone", "gender", "direction", "vs", "zwj_part")
TYPE_CODE = dict((name, i) for i, name in enumerate(TYPES))

# Gender groups: substitution inside one group is one gender
# difference.  Neutral forms included where Unicode has one.
GENDER_GROUPS = (
    (0x1F468, 0x1F469, 0x1F9D1),   # man / woman / person
    (0x1F474, 0x1F475, 0x1F9D3),   # old man / old woman / older person
    (0x1F466, 0x1F467, 0x1F9D2),   # boy / girl / child
    (0x1F934, 0x1F478, 0x1FAC5),   # prince / princess / person with crown
    (0x1F930, 0x1FAC3, 0x1FAC4),   # pregnant woman / man / person
    (0x1F483, 0x1F57A),            # woman dancing / man dancing
    (0x1F385, 0x1F936),            # Santa / Mrs Claus
    (0x1F470, 0x1F935),            # person with veil / in tuxedo
)
GENDER_GROUP_ID = {}
for _gid, _group in enumerate(GENDER_GROUPS):
    for _cp in _group:
        assert _cp not in GENDER_GROUP_ID
        GENDER_GROUP_ID[_cp] = _gid

GENDER_PARTS = frozenset(
    [(sign,) for sign in GENDER_SIGNS]
    + [(sign, vs) for sign in GENDER_SIGNS for vs in VS_SET])
DIRECTION_PARTS = frozenset(
    [(cp,) for cp in DIRECTION_CPS]
    + [(cp, vs) for cp in DIRECTION_CPS for vs in VS_SET])

# Person-equivalence map, identical to seats 005 / 018, used only
# for the full-equivalence / base class census anchors.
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


def is_tone(cp):
    return 0x1F3FB <= cp <= 0x1F3FF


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
    # Proven in ANALYSIS.md (seats 002+005): zero exact duplicates.
    assert len(set(r[2] for r in rows)) == 256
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
    assert not oracle.is_hit(1)
    print("anchor_ok=True sel=%s h_body_len=32 h_on_curve=True"
          % ",".join(str(p) for p in SEL))


# --- class keys (seats 005 / 018 definitions) ------------------------------
def strip_tone(cps):
    return tuple(c for c in cps if not is_tone(c))


def strip_vs(cps):
    return tuple(c for c in cps if c not in VS_SET)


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
        if c == 0x27A1:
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


# --- edge classification -----------------------------------------------------
def parts_of(cps):
    parts = [[]]
    for c in cps:
        if c == ZWJ:
            parts.append([])
        else:
            parts[-1].append(c)
    return [tuple(p) for p in parts]


def classify(a, b):
    """Edge type between codepoint tuples a and b, or None.

    Implements the definition in the module docstring exactly.
    Symmetric by construction; synthetic checks assert it.
    """
    if a == b:
        return None
    # One codepoint substituted, rest identical: finer types first.
    if len(a) == len(b):
        diffs = [i for i in range(len(a)) if a[i] != b[i]]
        if len(diffs) == 1:
            x, y = a[diffs[0]], b[diffs[0]]
            if diffs[0] >= 1 and is_tone(x) and is_tone(y):
                return "tone"
            if set((x, y)) == set(GENDER_SIGNS):
                return "gender"
            if (x in GENDER_GROUP_ID and y in GENDER_GROUP_ID
                    and GENDER_GROUP_ID[x] == GENDER_GROUP_ID[y]):
                return "gender"
            if diffs[0] >= 1 and set((x, y)) == set(VS_SET):
                return "vs"
    else:
        # One contiguous segment inserted/deleted.  Try every
        # alignment: repeated codepoints can make the segment
        # ambiguous, and any alignment that is a single modifier
        # segment counts (priority gender, direction, tone, vs).
        shorter, longer = (a, b) if len(a) < len(b) else (b, a)
        seg_len = len(longer) - len(shorter)
        found = set()
        # Modifier segments attach after the base codepoint, never
        # before it (pos >= 1), which is what makes every edge lie
        # inside one base+gender-neutral class by construction.
        for pos in range(1, len(shorter) + 1):
            segment = longer[pos:pos + seg_len]
            if longer[:pos] + longer[pos + seg_len:] != shorter:
                continue
            if seg_len == 1 and is_tone(segment[0]):
                found.add("tone")
            elif seg_len == 1 and segment[0] in VS_SET:
                found.add("vs")
            elif (segment[:1] == (ZWJ,)
                    and segment[1:] in GENDER_PARTS):
                found.add("gender")
            elif (segment[:1] == (ZWJ,)
                    and segment[1:] in DIRECTION_PARTS):
                found.add("direction")
        for name in ("gender", "direction", "tone", "vs"):
            if name in found:
                return name
    # One whole ZWJ component (part index >= 1) substituted,
    # inserted, or deleted; every other part identical.
    pa, pb = parts_of(a), parts_of(b)
    if len(pa) == len(pb):
        diff_parts = [i for i in range(len(pa)) if pa[i] != pb[i]]
        if len(diff_parts) == 1 and diff_parts[0] >= 1:
            return "zwj_part"
    else:
        shorter, longer = (pa, pb) if len(pa) < len(pb) else (pb, pa)
        if len(longer) - len(shorter) == 1:
            for idx in range(1, len(longer)):
                if longer[:idx] + longer[idx + 1:] == shorter:
                    part = longer[idx]
                    if part in GENDER_PARTS:
                        return "gender"
                    if part in DIRECTION_PARTS:
                        return "direction"
                    return "zwj_part"
    return None


def synthetic_checks():
    man_judge = (0x1F468, 0x1F3FB, ZWJ, 0x2696, 0xFE0F)
    cases = [
        # tone substitution / insertion
        ((0x1F468, 0x1F3FB), (0x1F468, 0x1F3FF), "tone"),
        ((0x1F468,), (0x1F468, 0x1F3FB), "tone"),
        # tone in a second-person part is still tone, not zwj_part
        ((0x1F9D1, ZWJ, 0x1F9D1, 0x1F3FB),
         (0x1F9D1, ZWJ, 0x1F9D1, 0x1F3FF), "tone"),
        # gender sign substitution / segment insertion / base group
        ((0x1F9D1, ZWJ, 0x2640, 0xFE0F),
         (0x1F9D1, ZWJ, 0x2642, 0xFE0F), "gender"),
        ((0x1F9D1,), (0x1F9D1, ZWJ, 0x2640, 0xFE0F), "gender"),
        (man_judge, (0x1F469, 0x1F3FB, ZWJ, 0x2696, 0xFE0F), "gender"),
        ((0x1F468, 0x1F3FB), (0x1F9D1, 0x1F3FB), "gender"),
        # direction segment insertion; VS inside it alone is vs
        ((0x1F9D1, 0x1F3FB),
         (0x1F9D1, 0x1F3FB, ZWJ, 0x27A1, 0xFE0F), "direction"),
        ((0x1F9D1, ZWJ, 0x27A1),
         (0x1F9D1, ZWJ, 0x27A1, 0xFE0F), "vs"),
        # VS insertion / substitution
        ((0x2696,), (0x2696, 0xFE0F), "vs"),
        ((0x2696, 0xFE0E), (0x2696, 0xFE0F), "vs"),
        # ZWJ component substitution / insertion / hair component
        (man_judge, (0x1F468, 0x1F3FB, ZWJ, 0x1F373, 0xFE0F),
         "zwj_part"),
        ((0x1F468, 0x1F3FB), man_judge, "zwj_part"),
        ((0x1F9D1, ZWJ, 0x1F9B0), (0x1F9D1, ZWJ, 0x1F9B1), "zwj_part"),
        # component swap whose parts also differ in VS: one unit
        ((0x1F468, ZWJ, 0x2696, 0xFE0F),
         (0x1F468, ZWJ, 0x1F692), "zwj_part"),
        # non-edges: identical, base difference, two modifiers
        (man_judge, man_judge, None),
        ((0x1F443,), (0x1F442,), None),
        (man_judge, (0x1F469, 0x1F3FF, ZWJ, 0x2696, 0xFE0F), None),
        (man_judge, (0x1F468, 0x1F3FF, ZWJ, 0x1F373, 0xFE0F), None),
        ((0x1F471,), (0x1F9D4,), None),
    ]
    for a, b, expected in cases:
        assert classify(a, b) == expected, (a, b, expected)
        assert classify(b, a) == expected, (b, a, expected)
    print("synthetic_ok=True classify_cases=%d" % len(cases))


# --- graph -------------------------------------------------------------------
def build_graph():
    edges = []                       # (lo, hi, type), 1-based, lo < hi
    adjacency = dict((p, set()) for p in range(1, 257))
    typed_adjacency = dict(
        (name, dict((p, set()) for p in range(1, 257)))
        for name in TYPES)
    for i in range(256):
        for j in range(i + 1, 256):
            kind = classify(ROWS[i][2], ROWS[j][2])
            if kind is None:
                continue
            lo, hi = i + 1, j + 1
            edges.append((lo, hi, kind))
            adjacency[lo].add(hi)
            adjacency[hi].add(lo)
            typed_adjacency[kind][lo].add(hi)
            typed_adjacency[kind][hi].add(lo)
    edges.sort()
    return edges, adjacency, typed_adjacency


def census(edges, adjacency, typed_adjacency):
    total = len(edges)
    by_type = Counter(kind for _lo, _hi, kind in edges)
    degree = dict((p, len(adjacency[p])) for p in range(1, 257))
    assert sum(degree.values()) == 2 * total
    assert sum(by_type.values()) == total
    assert all(0 <= degree[p] <= 255 for p in degree)
    for p in range(1, 257):
        for q in adjacency[p]:
            assert p in adjacency[q]
    print("graph nodes=256 edges=%d edges_by_type=%s"
          % (total, ",".join("%s:%d" % (name, by_type.get(name, 0))
                             for name in TYPES)))
    touched = dict(
        (name, sum(1 for p in range(1, 257)
                   if typed_adjacency[name][p]))
        for name in TYPES)
    print("nodes_touched_by_type=%s"
          % ",".join("%s:%d" % (name, touched[name]) for name in TYPES))
    dist = Counter(degree.values())
    isolated = [p for p in range(1, 257) if degree[p] == 0]
    print("degree min=%d max=%d mean=%.3f dist=%s"
          % (min(degree.values()), max(degree.values()),
             2.0 * total / 256,
             ",".join("%dx%d" % (d, dist[d]) for d in sorted(dist))))
    print("isolated_count=%d isolated_positions=%s"
          % (len(isolated), ",".join(str(p) for p in isolated)))
    # Components (BFS over adjacency).
    seen = set()
    components = []
    for start in range(1, 257):
        if start in seen:
            continue
        stack, comp = [start], []
        seen.add(start)
        while stack:
            node = stack.pop()
            comp.append(node)
            for nbr in adjacency[node]:
                if nbr not in seen:
                    seen.add(nbr)
                    stack.append(nbr)
        components.append(sorted(comp))
    assert sum(len(c) for c in components) == 256
    sizes = sorted((len(c) for c in components), reverse=True)
    size_dist = Counter(sizes)
    print("components=%d largest=%d size_dist=%s"
          % (len(components), sizes[0],
             ",".join("%dx%d" % (s, size_dist[s])
                      for s in sorted(size_dist, reverse=True))))
    # Triangles and arm placement of edges.
    triangles = 0
    for lo, hi, _kind in edges:
        triangles += sum(1 for q in adjacency[lo] & adjacency[hi]
                         if q > hi)
    arm_counts = Counter()
    for lo, hi, _kind in edges:
        arm_counts[BY_POS[lo][1] + BY_POS[hi][1]] += 1
    print("triangles=%d edge_arms AA=%d BB=%d AB=%d BA=%d"
          % (triangles, arm_counts.get("AA", 0), arm_counts.get("BB", 0),
             arm_counts.get("AB", 0), arm_counts.get("BA", 0)))
    print("sel9_degrees=%s"
          % ",".join("%d:%d" % (p, degree[p]) for p in SEL))
    print("sel9_neighbours=%s"
          % ";".join("%d>%s" % (p, ",".join(
              str(q) for q in sorted(adjacency[p]))) for p in SEL))
    # Class containment: asserted consequences of the definition.
    full_keys = [full_equivalence(r[2]) for r in ROWS]
    base_keys = [base_gender_neutral(r[2]) for r in ROWS]
    assert len(set(full_keys)) == 153, len(set(full_keys))
    assert len(set(base_keys)) == 129, len(set(base_keys))
    within_full = Counter()
    cross_full = Counter()
    for lo, hi, kind in edges:
        assert base_keys[lo - 1] == base_keys[hi - 1], (lo, hi, kind)
        if full_keys[lo - 1] == full_keys[hi - 1]:
            within_full[kind] += 1
        else:
            cross_full[kind] += 1
            assert kind == "zwj_part", (lo, hi, kind)
    print("classes full153=153 base129=129 edges_within_full=%d "
          "edges_cross_full=%d cross_by_type=%s"
          % (sum(within_full.values()), sum(cross_full.values()),
             ",".join("%s:%d" % (name, cross_full.get(name, 0))
                      for name in TYPES)))
    return degree


# --- streams -------------------------------------------------------------------
def build_streams(edges, adjacency, typed_adjacency, degree):
    streams = []   # (name, bytes, kind) kind in degree/endpoint
    streams.append(("degree_total",
                    bytes(degree[p] for p in range(1, 257)), "degree"))
    for name in TYPES:
        streams.append((
            "degree_" + name,
            bytes(len(typed_adjacency[name][p]) for p in range(1, 257)),
            "degree"))
    if not edges:
        print("endpoint_streams=0 reason=no_edges")
        return streams
    lo = bytes(e[0] - 1 for e in edges)
    hi = bytes(e[1] - 1 for e in edges)
    inter_lo_hi = bytearray()
    inter_hi_lo = bytearray()
    for e in edges:
        inter_lo_hi += bytes((e[0] - 1, e[1] - 1))
        inter_hi_lo += bytes((e[1] - 1, e[0] - 1))
    streams.append(("edge_lo_minus1", lo, "endpoint"))
    streams.append(("edge_hi_minus1", hi, "endpoint"))
    streams.append(("edge_interleave_lo_hi", bytes(inter_lo_hi),
                    "endpoint"))
    streams.append(("edge_interleave_hi_lo", bytes(inter_hi_lo),
                    "endpoint"))
    streams.append(("edge_gap", bytes(e[1] - e[0] for e in edges),
                    "endpoint"))
    streams.append(("edge_type_code",
                    bytes(TYPE_CODE[e[2]] for e in edges), "endpoint"))
    for name in TYPES:
        typed = [e for e in edges if e[2] == name]
        if not typed:
            print("endpoint_stream_skipped type=%s reason=no_edges"
                  % name)
            continue
        buf = bytearray()
        for e in typed:
            buf += bytes((e[0] - 1, e[1] - 1))
        streams.append(("edge_interleave_" + name, bytes(buf),
                        "endpoint"))
    adj_neighbour = bytearray()
    adj_pair = bytearray()
    for p in range(1, 257):
        for q in sorted(adjacency[p]):
            adj_neighbour.append(q - 1)
            adj_pair += bytes((p - 1, q - 1))
    assert len(adj_neighbour) == 2 * len(edges)
    assert len(adj_pair) == 4 * len(edges)
    streams.append(("adjacency_neighbour", bytes(adj_neighbour),
                    "endpoint"))
    streams.append(("adjacency_pair", bytes(adj_pair), "endpoint"))
    for name, data, kind in streams:
        print("stream name=%s kind=%s len=%d" % (name, kind, len(data)))
    return streams


# --- candidate collection ------------------------------------------------------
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
    """Cyclic column fold of any nonempty stream down to 32 bytes."""
    assert len(stream) >= 1
    out = bytearray(32)
    for i, b in enumerate(stream):
        if mode == "xor":
            out[i % 32] ^= b
        elif mode == "add":
            out[i % 32] = (out[i % 32] + b) & 0xFF
        else:
            raise ValueError(mode)
    return bytes(out)


def collect(streams):
    degree_streams = [s for s in streams if s[2] == "degree"]
    endpoint_streams = [s for s in streams if s[2] == "endpoint"]
    assert len(degree_streams) == 6
    # Degree windows: every start, full / arm-A / arm-B scopes.
    for name, data, _kind in degree_streams:
        assert len(data) == 256
        for scope_name, scoped in (("full", data),
                                   ("armA", data[0::2]),
                                   ("armB", data[1::2])):
            label = "window:" + name + ":" + scope_name
            for start in range(len(scoped) - 31):
                offer_bytes("window", label, scoped[start:start + 32])
    # Endpoint windows: pre-registered stride bounding total starts.
    starts_total = sum(max(0, len(data) - 31)
                       for _n, data, _k in endpoint_streams)
    stride = 1
    while starts_total // stride > 2500:
        stride *= 2
    endpoint_starts = 0
    for name, data, _kind in endpoint_streams:
        if len(data) < 32:
            continue
        starts = list(range(0, len(data) - 31, stride))
        if starts[-1] != len(data) - 32:
            starts.append(len(data) - 32)
        endpoint_starts += len(starts)
        label = "window:" + name
        for start in starts:
            offer_bytes("window", label, data[start:start + 32])
    print("endpoint_window_stride=%d endpoint_window_starts=%d"
          % (stride, endpoint_starts))
    # Exact forms per stream.
    for name, data, kind in streams:
        assert len(data) >= 1
        base = "exact:" + name
        offer("exact", base + ":whole_be",
              int.from_bytes(data, "big") % N)
        offer("exact", base + ":whole_le",
              int.from_bytes(data, "little") % N)
        offer_bytes("exact", base + ":first32", tile(data[:32]))
        offer_bytes("exact", base + ":last32", tile(data[-32:]))
        picked_sorder = bytes(data[b % len(data)] for b in S_BYTES)
        picked_asc = bytes(data[b % len(data)] for b in SEL)
        offer_bytes("exact", base + ":sel9idx_sorder_tiled32",
                    tile(picked_sorder))
        offer_bytes("exact", base + ":sel9idx_asc_tiled32",
                    tile(picked_asc))
        offer_bytes("exact", base + ":sel9idx_sorder_exact9",
                    picked_sorder)
        offer_bytes("exact", base + ":fold_xor", fold32(data, "xor"))
        offer_bytes("exact", base + ":fold_add", fold32(data, "add"))
        if kind == "degree":
            picked_pos = bytes(data[p - 1] for p in SEL)
            offer_bytes("exact", base + ":sel9pos_tiled32",
                        tile(picked_pos))
            offer_bytes("exact", base + ":sel9pos_exact9", picked_pos)
    return endpoint_starts


def main():
    started = time.time()
    print("seat=068 equivalence-graph")
    anchors()
    synthetic_checks()
    edges, adjacency, typed_adjacency = build_graph()
    degree = census(edges, adjacency, typed_adjacency)
    streams = build_streams(edges, adjacency, typed_adjacency, degree)
    endpoint_starts = collect(streams)

    # Exact generated counts by construction:
    #   degree windows: 6 streams x (225 + 97 + 97) starts x 2
    #     endians = 5028
    #   endpoint windows: endpoint_starts x 2 endians, with
    #     endpoint_starts <= 2500 + number of endpoint streams
    #   exact: 16 per stream + 4 extra per degree stream (24)
    assert GENERATED["window"] == 5028 + 2 * endpoint_starts, \
        GENERATED["window"]
    assert GENERATED["exact"] == 16 * len(streams) + 24, \
        GENERATED["exact"]
    total_generated = sum(GENERATED.values())
    assert total_generated <= 11000, total_generated
    assert 0 < len(CANDIDATES) <= total_generated

    hits = 0
    k_matches = 0
    muls = 0
    for value, labels in CANDIDATES.items():
        muls += 1
        point = oracle.mul_jac(value)
        if point is None:
            continue
        is_k = (point[0] % N) == R_REAL
        is_d = oracle.compress(point) == oracle.TARGET_PUBKEY
        if is_k:
            k_matches += 1
        if is_k or is_d:
            hits += 1
            print("HIT as_k=%s as_d=%s families=%s"
                  % (is_k, is_d, ",".join(sorted(labels))))
    assert muls == len(CANDIDATES)

    for coarse in ("window", "exact"):
        print("family=%s generated=%d" % (coarse, GENERATED[coarse]))
    print("total_generated=%d total_unique=%d skipped_out_of_range=%d "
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
