#!/usr/bin/env python3
"""Seat 146 -- sel9 complement checkpoint search, bounded (Batch 15).

Seat 140 ranked this seat: arm-A complement and arm-B sel9-mirrored
rows, 9-row subsets under pre-registered rules whose low bytes form
an on-curve point with no zero byte. A second checkpoint is the one
P1 variant never certified absent. Proven core (003/015/020): the 9
significant s bytes are 1-based positions 11,41,43,91,137,161,171,
177,217, all arm A; their codepoint low bytes in ascending draw
order are exactly 32 bytes, no zero byte, on-curve with prefix 03
(point H). Exact z is known (116, unique in scope 124). Batch 14
closed hits=0 (137 arm-B correspondence closure: P1 elsewhere
cannot silently mean arm B; this seat tests checkpoint FORM only).

Pools: Acomp = arm-A rows except sel9 (119 rows); B = arm B
(128 rows, which contains the sel9 mirror rows sel+1). A candidate
checkpoint is a unique rule-derived 9-row subset of one pool whose
rows carry exactly 32 codepoints in total, whose low-byte body
(ascending draw order) has no zero byte, x < p, x on-curve, and
x distinct from x_H, r and x_Q.

Pre-registered rule families (generated counts exact by
construction, asserted):
  stride_pool   circular strides in pool order, all starts,
                steps in {1,2,3,5,7,9,11,13,17,19,23,29,31}
                coprime to pool length, both directions: 5690
  byte_source   8 selector byte streams (r, z, H body, Q x,
                r^z, r^H, z^H, bytewise r+z) x 32 windows
                (24 consecutive 9-byte, 8 stride-3) x 4 mappings
                (pool index mod len, arm index mod 128,
                parity-forced direct position, scaled pool
                index) x 2 pools: 2048
  sel_transform translations, xor masks, reflections of sel9
                (256 each) and multiplications mod 257 (255),
                classified by pool: 1023
  class_rules   30 row-class filters x 6 picks x 2 pools,
                generated only where the class has >= 9 rows:
                at most 360
  gap_walk      walks from every pool row using the 8 internal
                sel9 gaps (position space and pool space) and
                the s bytes as pool steps (s order, sorted),
                both directions: 1976
Rule generated total at most 11097. Plus 4000 deterministic LCG
control subsets (2000 per pool) measuring the base rate; controls
are never oracle-checked and never candidates.

Null expectation: a random 32-byte x is on-curve with probability
about 1/2 (015), so about half of eligible (len32, no-zero, x<p)
subsets are expected on-curve by chance. Finding on-curve subsets
is therefore NOT a discovery; only an oracle hit, or a rate /
multiplicity far outside the control base rate, would be notable,
and correlated overlapping subsets invalidate naive independence.

Candidates (multiplicity-descending order) get bounded oracle
assemblies: 16 scalar forms per candidate, global dedup, cap
4000 unique scalars, each checked as k (x(vG) mod n == r), d
(compress(vG) == target) and c (vR == Q): exactly 2 muls per
unique scalar. Candidate points also get 10 small-combination
relation checks against H/Q/R/G. A hit prints HIT + family + role
only, never the scalar, never a WIF. Deterministic, pure stdlib,
exit 0 on clean negative. No local execution (CI-only law).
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
SEL_SET = set(SEL)
H_BODY = bytes.fromhex(
    "1dffd7ff0d400f0afcc3fdcefc0d400"
    "f0da10f3a390f77ff0d400f68fe0d080f")
TONES = (0x1F3FB, 0x1F3FC, 0x1F3FD, 0x1F3FE, 0x1F3FF)
SEP = "=" * 17
ORACLE_CAP = 4000
CONTROL_PER_POOL = 2000


def exact_signed_text():
    # Seat 116 construction, joins=1222 trail=0, as re-derived and
    # CI-proven by seats 130/140.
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
    assert p0.endswith("online") and p1.startswith("payments")
    assert head.startswith("The kTimesG 2026/06/05 Bitcoin")
    assert tail.startswith("looks bad") and tail.endswith("no hashing.")
    text = p0 + "\n" + p1 + "\n\n" + SEP + "\n\n" + head + "\n\n" + tail
    assert " ".join(text.split()) == base
    assert text.count("\n\n") == 3
    assert text.count("\n") == 7
    assert not text.endswith("\n")
    return text


def load_rows():
    path = os.path.join(ROOT, "experiments",
                        "002-emoji-transcription", "transcription.csv")
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            cps = [int(tok, 16) for tok in row["codepoints_hex"].split()]
            rows.append((int(row["index"]), row["arm"].strip(), cps,
                         row["name"]))
    rows.sort(key=lambda r: r[0])
    assert len(rows) == 256
    assert [r[0] for r in rows] == list(range(1, 257))
    return rows


ROWS = load_rows()
BY_POS = dict((r[0], r) for r in ROWS)
ARM_A = [r for r in ROWS if r[1] == "A"]
ARM_B = [r for r in ROWS if r[1] == "B"]
POOL_A = [r for r in ARM_A if r[0] not in SEL_SET]
POOL_B = list(ARM_B)
POOLS = [("Acomp", POOL_A), ("B", POOL_B)]
POOL_SETS = dict((name, set(r[0] for r in pool))
                 for name, pool in POOLS)


def low_bytes(rows):
    return bytes(cp & 0xFF for r in rows for cp in r[2])


def read_text(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return f.read()


def on_curve_x(x):
    if x >= P:
        return False
    y2 = (pow(x, 3, P) + 7) % P
    if y2 == 0:
        return True
    return pow(y2, (P - 1) // 2, P) == 1


def evaluate(positions):
    """Checkpoint-form stages for a sorted 9-position tuple."""
    rows = [BY_POS[p] for p in positions]
    total_cp = sum(len(r[2]) for r in rows)
    out = {"total_cp": total_cp, "len32": total_cp == 32,
           "nozero": False, "x_lt_p": False, "oncurve": False,
           "body": None}
    if total_cp == 32:
        body = low_bytes(rows)
        assert len(body) == 32
        out["body"] = body
        out["nozero"] = 0 not in body
        x = int.from_bytes(body, "big")
        out["x_lt_p"] = x < P
        out["oncurve"] = on_curve_x(x)
    return out


def anchors():
    analysis = read_text("ANALYSIS.md")
    seat140 = read_text(os.path.join(
        "experiments", "140-synthesis-batch15", "FINDINGS.md"))
    assert HEADER == 39
    assert bytes(S_BYTES).hex() == "5b890b292ba1abd9b1"
    assert all(b % 2 == 1 for b in S_BYTES)
    assert len(set(S_BYTES)) == 9
    assert SEL == [11, 41, 43, 91, 137, 161, 171, 177, 217]
    assert len(ARM_A) == 128 and len(ARM_B) == 128
    assert all(BY_POS[p][1] == "A" for p in SEL)
    assert len(POOL_A) == 119 and len(POOL_B) == 128
    assert not (POOL_SETS["Acomp"] & SEL_SET)
    mirror = [p + 1 for p in SEL]
    assert all(BY_POS[p][1] == "B" for p in mirror)
    assert set(mirror) <= POOL_SETS["B"]
    # Positive control: sel9 itself is checkpoint form.
    ev = evaluate(tuple(SEL))
    assert ev["len32"] and ev["nozero"] and ev["x_lt_p"]
    assert ev["oncurve"] and ev["body"] == H_BODY
    h_point = oracle.decompress(bytes([3]) + H_BODY)
    assert oracle.compress(h_point) == bytes([3]) + H_BODY
    # On-curve test agrees with decompress on known points, and a
    # synthetic off-curve x exists among small x (searched in code,
    # outcome not guessed).
    q_point = oracle.decompress(oracle.TARGET_PUBKEY)
    assert oracle.compress(q_point) == oracle.TARGET_PUBKEY
    assert on_curve_x(q_point[0]) and on_curve_x(h_point[0])
    assert on_curve_x(oracle.G[0])
    off = None
    for x in range(1, 200):
        if not on_curve_x(x):
            off = x
            break
    assert off is not None
    r_point = oracle.decompress(bytes([2]) + R_REAL.to_bytes(32, "big"))
    assert r_point[0] == R_REAL
    assert oracle.compress(oracle.mul_jac(1)) == bytes.fromhex(
        "0279be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798")
    text = exact_signed_text()
    assert oracle.recover_pubkey(text) == oracle.TARGET_PUBKEY
    z = oracle.message_z(text)
    assert 0 < z < 2 ** 256
    for needle in ("Batch 14 results (CI run 48918456867, green, "
                   "head e5e4a6c",
                   "Key hits: 0. Still UNSOLVED.** 33,198 generated / "
                   "27,058 unique",
                   "Arm-B correspondence closure (137):"):
        assert needle in analysis, needle
    assert ("146 \u2014 Sel9 complement checkpoint search, bounded."
            in seat140)
    print("anchor_ok=True sel=%s pools=Acomp119,B128 mirror_in_B=True "
          "exact_z=True batch14_closed=True"
          % ",".join(str(p) for p in SEL))
    return r_point, q_point, h_point, z


# ---- trial bookkeeping -------------------------------------------------
# unique[pool][positions_tuple] = {"mult": int, "families": set}
UNIQUE = dict((name, {}) for name, _pool in POOLS)
FAMILY_STATS = {}


def record(family, pool_name, positions):
    """Record one generated rule trial; returns validity string."""
    st = FAMILY_STATS.setdefault(
        family, {"generated": 0, "valid": 0, "invalid": 0})
    st["generated"] += 1
    pos = list(positions)
    if len(pos) != 9 or len(set(pos)) != 9:
        st["invalid"] += 1
        return "not_9_distinct"
    if pool_name is None:
        s = set(pos)
        if s == SEL_SET:
            st["invalid"] += 1
            return "sel9_itself"
        if s <= POOL_SETS["Acomp"]:
            pool_name = "Acomp"
        elif s <= POOL_SETS["B"]:
            pool_name = "B"
        else:
            st["invalid"] += 1
            return "out_of_pool"
    elif not set(pos) <= POOL_SETS[pool_name]:
        st["invalid"] += 1
        return "out_of_pool"
    st["valid"] += 1
    key = tuple(sorted(pos))
    ent = UNIQUE[pool_name].get(key)
    if ent is None:
        ent = {"mult": 0, "families": set()}
        UNIQUE[pool_name][key] = ent
    ent["mult"] += 1
    ent["families"].add(family)
    return "valid"


def gen_stride_pool():
    steps_all = [1, 2, 3, 5, 7, 9, 11, 13, 17, 19, 23, 29, 31]
    total = 0
    for name, pool in POOLS:
        positions = [r[0] for r in pool]
        m = len(pool)
        steps = [s for s in steps_all if math.gcd(s, m) == 1]
        for step in steps:
            for direction in (1, -1):
                for start in range(m):
                    subset = [positions[(start + direction * step * i) % m]
                              for i in range(9)]
                    record("stride_pool", name, subset)
                    total += 1
    assert total == 5690, total
    return total


def gen_byte_source(z):
    r_b = R_REAL.to_bytes(32, "big")
    z_b = z.to_bytes(32, "big")
    q_b = oracle.TARGET_PUBKEY[1:]
    assert len(q_b) == 32
    sources = [
        ("r", r_b), ("z", z_b), ("H", H_BODY), ("Qx", q_b),
        ("r_xor_z", bytes(a ^ b for a, b in zip(r_b, z_b))),
        ("r_xor_H", bytes(a ^ b for a, b in zip(r_b, H_BODY))),
        ("z_xor_H", bytes(a ^ b for a, b in zip(z_b, H_BODY))),
        ("r_plus_z", bytes((a + b) % 256 for a, b in zip(r_b, z_b))),
    ]
    assert len(sources) == 8
    windows = []
    for start in range(24):
        windows.append(list(range(start, start + 9)))
    for start in range(8):
        windows.append([start + 3 * i for i in range(9)])
    assert len(windows) == 32
    assert all(len(w) == 9 and max(w) < 32 for w in windows)
    total = 0
    for _sname, stream in sources:
        for window in windows:
            sel_bytes = [stream[i] for i in window]
            for name, pool in POOLS:
                positions = [r[0] for r in pool]
                m = len(pool)
                mapped = []
                # mapping 1: pool index mod len
                mapped.append([positions[b % m] for b in sel_bytes])
                # mapping 2: arm index mod 128 (may land on sel9
                # for Acomp, or outside the pool: invalid, no repair)
                if name == "Acomp":
                    mapped.append([2 * (b % 128) + 1 for b in sel_bytes])
                else:
                    mapped.append([2 * ((b % 128) + 1) for b in sel_bytes])
                # mapping 3: parity-forced direct position
                if name == "Acomp":
                    mapped.append([b | 1 for b in sel_bytes])
                else:
                    mapped.append([(b & 0xFE) if (b & 0xFE) != 0 else 256
                                   for b in sel_bytes])
                # mapping 4: scaled pool index
                mapped.append([positions[(b * m) // 256]
                               for b in sel_bytes])
                assert len(mapped) == 4
                for subset in mapped:
                    record("byte_source", name, subset)
                    total += 1
    assert total == 2048, total
    return total


def gen_sel_transform():
    total = 0
    for delta in range(256):
        record("sel_transform", None,
               [((p + delta - 1) % 256) + 1 for p in SEL])
        total += 1
    for mask in range(256):
        record("sel_transform", None,
               [(p ^ mask) if (p ^ mask) != 0 else 256 for p in SEL])
        total += 1
    for c in range(256):
        record("sel_transform", None,
               [((c - p - 1) % 256) + 1 for p in SEL])
        total += 1
    for a in range(2, 257):
        record("sel_transform", None, [(a * p) % 257 for p in SEL])
        total += 1
    assert total == 1023, total
    return total


def class_filters():
    filters = []
    for length in range(1, 9):
        filters.append(("len%d" % length,
                        lambda r, length=length: len(r[2]) == length))
    filters.append(("has_tone",
                    lambda r: any(cp in TONES for cp in r[2])))
    filters.append(("no_tone",
                    lambda r: not any(cp in TONES for cp in r[2])))
    for tone in TONES:
        filters.append(("tone_%x" % (tone & 0xFF),
                        lambda r, tone=tone: tone in r[2]))
    filters.append(("has_zwj", lambda r: 0x200D in r[2]))
    filters.append(("no_zwj", lambda r: 0x200D not in r[2]))
    filters.append(("has_vs16", lambda r: 0xFE0F in r[2]))
    filters.append(("no_vs16", lambda r: 0xFE0F not in r[2]))
    filters.append(("has_gender",
                    lambda r: 0x2640 in r[2] or 0x2642 in r[2]))
    filters.append(("no_gender",
                    lambda r: 0x2640 not in r[2] and 0x2642 not in r[2]))
    for par in (0, 1):
        filters.append(("namelen_par%d" % par,
                        lambda r, par=par: len(r[3]) % 2 == par))
    for mod in (0, 1, 2):
        filters.append(("namelen_mod3_%d" % mod,
                        lambda r, mod=mod: len(r[3]) % 3 == mod))
    for par in (0, 1):
        filters.append(("firstlow_par%d" % par,
                        lambda r, par=par: (r[2][0] & 1) == par))
    modifier_last = set([0x0D, 0x0F, 0x40, 0x42, 0xFB, 0xFC, 0xFD,
                         0xFE, 0xFF])
    filters.append(("lastlow_modifier",
                    lambda r: (r[2][-1] & 0xFF) in modifier_last))
    filters.append(("lastlow_plain",
                    lambda r: (r[2][-1] & 0xFF) not in modifier_last))
    assert len(filters) == 30, len(filters)
    return filters


def gen_class_rules():
    total = 0
    for _fname, pred in class_filters():
        for name, pool in POOLS:
            members = [r[0] for r in pool if pred(r)]
            m = len(members)
            if m < 9:
                continue
            picks = [members[:9], members[-9:],
                     [members[(i * (m - 1)) // 8] for i in range(9)]]
            for step in (2, 3, 5):
                picks.append([members[(i * step) % m] for i in range(9)])
            assert len(picks) == 6
            for subset in picks:
                record("class_rules", name, subset)
                total += 1
    assert total <= 360, total
    return total


def gen_gap_walk():
    gaps = [SEL[i + 1] - SEL[i] for i in range(8)]
    assert gaps == [30, 2, 48, 46, 24, 10, 6, 40]
    assert all(g % 2 == 0 for g in gaps)
    total = 0
    for name, pool in POOLS:
        positions = [r[0] for r in pool]
        m = len(pool)
        index_of = dict((p, i) for i, p in enumerate(positions))
        for direction in (1, -1):
            for start_pos in positions:
                # mode 1: sel9 gaps in position space (parity kept;
                # may land on sel9 from Acomp: invalid, no repair)
                subset = [start_pos]
                cur = start_pos
                for g in gaps:
                    cur = ((cur + direction * g - 1) % 256) + 1
                    subset.append(cur)
                record("gap_walk", name, subset)
                total += 1
                # mode 2: sel9 gaps halved in pool-index space
                start_idx = index_of[start_pos]
                subset = [positions[start_idx]]
                cur_idx = start_idx
                for g in gaps:
                    cur_idx = (cur_idx + direction * (g // 2)) % m
                    subset.append(positions[cur_idx])
                record("gap_walk", name, subset)
                total += 1
                # modes 3-4: s bytes as pool steps, s order/sorted
                for steps in (S_BYTES[:8], SEL[:8]):
                    subset = [positions[start_idx]]
                    cur_idx = start_idx
                    for step in steps:
                        cur_idx = (cur_idx + direction * step) % m
                        subset.append(positions[cur_idx])
                    record("gap_walk", name, subset)
                    total += 1
    assert total == 1976, total
    return total


def lcg_subsets(pool, count, seed):
    positions = [r[0] for r in pool]
    m = len(pool)
    state = seed
    out = []
    for _ in range(count):
        picked = []
        seen = set()
        while len(picked) < 9:
            state = (1103515245 * state + 12345) % (2 ** 31)
            idx = state % m
            if idx not in seen:
                seen.add(idx)
                picked.append(positions[idx])
        out.append(tuple(sorted(picked)))
    return out


def stage_counts(subsets):
    """subsets: iterable of sorted position tuples."""
    counts = {"unique": 0, "len32": 0, "len32_nozero": 0,
              "eligible": 0, "oncurve": 0,
              "len32_zero_oncurve": 0}
    for positions in subsets:
        counts["unique"] += 1
        ev = evaluate(positions)
        if ev["len32"]:
            counts["len32"] += 1
            if ev["nozero"]:
                counts["len32_nozero"] += 1
                if ev["x_lt_p"]:
                    counts["eligible"] += 1
                    if ev["oncurve"]:
                        counts["oncurve"] += 1
            elif ev["x_lt_p"] and ev["oncurve"]:
                counts["len32_zero_oncurve"] += 1
    return counts


def main():
    t0 = time.time()
    r_point, q_point, h_point, z = anchors()

    generated = 0
    generated += gen_stride_pool()
    generated += gen_byte_source(z)
    generated += gen_sel_transform()
    generated += gen_class_rules()
    generated += gen_gap_walk()
    assert generated <= 11097, generated
    for family in sorted(FAMILY_STATS):
        st = FAMILY_STATS[family]
        print("family=%s generated=%d valid_trials=%d invalid=%d"
              % (family, st["generated"], st["valid"], st["invalid"]))

    # Controls: base rate only, never candidates, never oracled.
    control_counts = {}
    for name, pool in POOLS:
        subsets = lcg_subsets(pool, CONTROL_PER_POOL, 146)
        again = lcg_subsets(pool, 1, 146)
        assert again[0] == subsets[0]
        assert all(len(set(s)) == 9 for s in subsets)
        uniq = sorted(set(subsets))
        control_counts[name] = stage_counts(uniq)
        c = control_counts[name]
        print("control pool=%s generated=%d unique=%d len32=%d "
              "len32_nozero=%d eligible=%d oncurve=%d "
              "len32_zero_oncurve=%d"
              % (name, CONTROL_PER_POOL, c["unique"], c["len32"],
                 c["len32_nozero"], c["eligible"], c["oncurve"],
                 c["len32_zero_oncurve"]))

    # Rule subsets: stage counts per pool and overall.
    candidates = []
    totals = {"unique": 0, "len32": 0, "len32_nozero": 0,
              "eligible": 0, "oncurve": 0, "len32_zero_oncurve": 0}
    excluded_known_x = 0
    known_x = set([int.from_bytes(H_BODY, "big"), R_REAL, q_point[0]])
    for name, _pool in POOLS:
        subsets = sorted(UNIQUE[name].keys())
        c = stage_counts(subsets)
        for key in totals:
            totals[key] += c[key]
        print("rule pool=%s unique=%d len32=%d len32_nozero=%d "
              "eligible=%d oncurve=%d len32_zero_oncurve=%d"
              % (name, c["unique"], c["len32"], c["len32_nozero"],
                 c["eligible"], c["oncurve"], c["len32_zero_oncurve"]))
        for positions in subsets:
            ev = evaluate(positions)
            if ev["len32"] and ev["nozero"] and ev["x_lt_p"] \
                    and ev["oncurve"]:
                x = int.from_bytes(ev["body"], "big")
                if x in known_x:
                    excluded_known_x += 1
                    continue
                ent = UNIQUE[name][positions]
                candidates.append((name, positions, ev["body"],
                                   ent["mult"],
                                   sorted(ent["families"])))
    eligible = totals["eligible"]
    oncurve = totals["oncurve"]
    expected = eligible / 2.0
    if eligible > 0:
        zscore = (oncurve - expected) / math.sqrt(eligible / 4.0)
    else:
        zscore = 0.0
    print("rule_total generated=%d unique=%d len32=%d eligible=%d "
          "oncurve=%d expected_oncurve=%.1f ratio=%.3f "
          "binomial_z=%.2f excluded_known_x=%d"
          % (generated, totals["unique"], totals["len32"], eligible,
             oncurve, expected,
             (oncurve / eligible) if eligible else 0.0, zscore,
             excluded_known_x))
    c_elig = sum(control_counts[n]["eligible"] for n, _p in POOLS)
    c_on = sum(control_counts[n]["oncurve"] for n, _p in POOLS)
    print("control_total eligible=%d oncurve=%d ratio=%.3f "
          "expected=%.1f"
          % (c_elig, c_on, (c_on / c_elig) if c_elig else 0.0,
             c_elig / 2.0))

    # Multiplicity: correlated families, so this is descriptive.
    mults = []
    for name, _pool in POOLS:
        for positions, ent in UNIQUE[name].items():
            mults.append((ent["mult"], len(ent["families"]), name,
                          positions))
    mults.sort(reverse=True)
    max_mult = mults[0][0] if mults else 0
    print("multiplicity max=%d subsets_mult_ge5=%d "
          "candidates=%d candidate_max_mult=%d"
          % (max_mult, sum(1 for m in mults if m[0] >= 5),
             len(candidates),
             max([c[3] for c in candidates]) if candidates else 0))
    for mult, nfam, name, positions in mults[:5]:
        print("top_mult pool=%s mult=%d families=%d positions=%s"
              % (name, mult, nfam,
                 ",".join(str(p) for p in positions)))

    # Bounded oracle assemblies over candidates, multiplicity first.
    candidates.sort(key=lambda c: (-c[3], c[0], c[1]))
    scalars = {}
    cand_oracled = 0
    cand_truncated = 0
    for name, positions, body, mult, families in candidates:
        rows = [BY_POS[p] for p in positions]
        v_be = int.from_bytes(body, "big")
        forms = [
            ("body_be", v_be),
            ("body_le", int.from_bytes(body, "little")),
            ("body_neg", (-v_be) % N),
            ("body_inv", pow(v_be % N, -1, N) if v_be % N else 0),
            ("body_xor_r", v_be ^ R_REAL),
            ("body_xor_z", v_be ^ z),
            ("body_xor_H", v_be ^ int.from_bytes(H_BODY, "big")),
            ("body_plus_r", (v_be + R_REAL) % N),
            ("body_minus_r", (v_be - R_REAL) % N),
            ("body_plus_z", (v_be + z) % N),
            ("body_minus_z", (v_be - z) % N),
            ("pos_be", int.from_bytes(
                bytes(p - 1 for p in positions), "big")),
            ("pos_le", int.from_bytes(
                bytes(p - 1 for p in positions), "little")),
            ("armidx_be", int.from_bytes(
                bytes(((p - 1) // 2) if name == "Acomp" else (p // 2 - 1)
                      for p in positions), "big")),
            ("firstlow_be", int.from_bytes(
                bytes(r[2][0] & 0xFF for r in rows), "big")),
            ("lastlow_be", int.from_bytes(
                bytes(r[2][-1] & 0xFF for r in rows), "big")),
        ]
        assert len(forms) == 16
        new_scalars = [v % N for _fn, v in forms
                       if v % N not in scalars and v % N != 0]
        if len(scalars) + len(set(new_scalars)) > ORACLE_CAP:
            cand_truncated += 1
            continue
        cand_oracled += 1
        for form_name, value in forms:
            v = value % N
            if v == 0 or v in scalars:
                continue
            scalars[v] = (name, positions, form_name, families)
    hits = 0
    muls = 0
    for v, (name, positions, form_name, families) in scalars.items():
        point = oracle.mul_jac(v)
        muls += 1
        if point is not None and point[0] % N == R_REAL:
            hits += 1
            print("HIT role=k pool=%s form=%s families=%s"
                  % (name, form_name, ",".join(families)))
        if point is not None and oracle.compress(point) \
                == oracle.TARGET_PUBKEY:
            hits += 1
            print("HIT role=d pool=%s form=%s families=%s"
                  % (name, form_name, ",".join(families)))
        c_point = oracle.mul_jac(v, r_point)
        muls += 1
        if c_point == q_point:
            hits += 1
            print("HIT role=c pool=%s form=%s families=%s"
                  % (name, form_name, ",".join(families)))
    assert muls == 2 * len(scalars)

    # Small-combination relations for oracled candidates' points.
    notable = 0
    relation_checks = 0
    targets = [q_point, r_point, h_point, oracle.G]
    # Relation checks run over the first 400 candidates in the
    # same multiplicity-first order, capped and reported as such.
    relation_candidates = candidates[:400]
    for name, positions, body, mult, families in relation_candidates:
        point = oracle.decompress(bytes([2]) + body)
        combos = [
            oracle.add(point, h_point), oracle.add(point, q_point),
            oracle.add(point, r_point),
            oracle.add(h_point, (point[0], (-point[1]) % P)),
            oracle.add(q_point, (point[0], (-point[1]) % P)),
            oracle.add(r_point, (point[0], (-point[1]) % P)),
            oracle.add(point, point),
            oracle.add(point, (h_point[0], (-h_point[1]) % P)),
            oracle.add(point, (q_point[0], (-q_point[1]) % P)),
            oracle.add(point, (r_point[0], (-r_point[1]) % P)),
        ]
        assert len(combos) == 10
        for combo in combos:
            relation_checks += 1
            if combo is not None and (combo in targets
                                      or combo[0] % N == R_REAL):
                notable += 1
                print("NOTABLE_RELATION pool=%s positions=%s"
                      % (name, ",".join(str(p) for p in positions)))
    print("candidates_total=%d candidates_oracled=%d "
          "candidates_truncated=%d unique_scalars=%d muls=%d "
          "relation_candidates=%d relation_checks=%d notable=%d"
          % (len(candidates), cand_oracled, cand_truncated,
             len(scalars), muls, len(relation_candidates),
             relation_checks, notable))
    print("subset_trials_rule=%d subset_trials_control=%d "
          "eligible=%d oncurve=%d expected_oncurve=%.1f hits=%d "
          "elapsed=%.1fs"
          % (generated, 2 * CONTROL_PER_POOL, eligible, oncurve,
             expected, hits, time.time() - t0))
    return 0


if __name__ == "__main__":
    sys.exit(main())
