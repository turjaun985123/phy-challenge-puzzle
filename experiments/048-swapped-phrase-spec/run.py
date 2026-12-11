#!/usr/bin/env python3
"""Seat 048 (Batch 05): swapped-phrase spec literalism.

Seat 040 Batch 05 ranking item 8. The whitepaper parody swaps are
executed as an ordered formal spec, in the order they occur in
oracle.SIGNED_TEXT (asserted in controls):

  1. "modular values"          -> arithmetic domain is Z_n (secp256k1
                                  order); every combine and the final
                                  fold are mod n, not truncation and
                                  not mod 2^256 (that reading is one
                                  labelled deviation, below).
  2. "fractional"              -> index sequence from fractional parts
                                  of phi multiples (4 formula readings:
                                  frac(m*phi), frac(m/phi^2), and the
                                  two Beatty floors floor(m*phi),
                                  floor(m/phi), each taken into the
                                  pool). Note frac(m*phi) is identical
                                  to frac(m/phi) for integer m, so that
                                  pair is one reading, not two.
  3. "spacestamps ... carefully measuring"
                               -> selected positions are phyllotaxis
                                  points (radius sqrt(pos), angle
                                  2*pi*frac(pos/phi^2), seat 016
                                  geometry); the measured quantity is
                                  the chord length to the previous
                                  stamp (cyclic), quantized
                                  floor(dist*scale).
  4. "phylo-based proof-of-equivalence"
                               -> each glyph is replaced in value by
                                  its equivalence-class id under a
                                  normalization (seat 005/018
                                  definitions: full153, base129, plus
                                  tone+VS strip), combined into v.
  5. "the chain ... serves the chain"
                               -> sequence chaining iterated: each
                                  pass feeds v_i := v_i + v_{i-1}(new)
                                  (mod n) and the output sequence is
                                  the input of the next pass, prev
                                  carried across passes; T = 2 or 3
                                  passes in the main grid (T = 1 would
                                  not serve itself and is excluded).
  6. "minimal structure"       -> length channel applied last: only
                                  the glyph's codepoint count L is
                                  combined (v := v + L) after all
                                  identity-bearing stages.

Composition is the novelty: every candidate passes through all six
operations in text order, each operation load-bearing (controls count
how many one-operation deviations change the canonical scalar; gate
>= 21/23, since a quantized coincidence at one point, e.g. the
origin-measured first chord, would not make an operation dead across
the grid).
No candidate is a standalone seat 004 geometry stream, seat 005/018
class-id stream, or seat 037 length/gap stream; those families are
dead standalone and are not re-run. "prevent private key recovery"
is the outcome statement, not an operation: it is tested by the
k r-match (x(k*G) mod n == r, z-free) and the d oracle
(compress(d*G) == target pubkey) on the same single mul_jac.

Main grid (definitional ambiguities, full cross product):
  pool 3 (all256, armA, armB) x index formula 4 x multiplier start 2
  (m = 0.. or 1..) x count 2 (32, 64) x measure scale 2 (16, 64)
  x normalization 3 x chain passes 2 (2, 3) x final fold 4
  (base 256/257 x BE/LE polynomial, mod n)
  = 2304 pipelines, each emitting scalar and its negation mod n
  (negation is a distinct d candidate; the k x-check already covers
  both signs) = 4608 generated.

Deviation set (one fixed choice changed at a time, over the reduced
grid pool 3 x formula 4 x normalization 3 = 36, other axes canonical:
start 1, count 32, scale 16, passes 2, fold BE base 256):
  23 deviations x 36 x 2 (negation) = 1656 generated.
  Deviations: init LE / sum / first-low-byte; fractional rounding;
  multipliers = s bytes (9) / sorted sel9 positions (9); geometry
  angle order / radius order / first stamp measured from coin origin
  / multiplicative combine / angle instead of chord; equivalence
  sorted ids / multiplicative combine / class size instead of id;
  chain seed = s / recurrence v*257+prev / v+256*prev / 4 passes;
  minimal utf8 length / multiplicative length / modifier count;
  final fold mod 2^256 instead of mod n.

Total generated 6264, deduplicated by scalar value; one mul_jac per
unique candidate serving both checks, so muls = unique <= 6264,
well inside the 45 s seat bound (seat 037 ran 10145 unique).
Deterministic, pure stdlib, no network, no hashing of candidates.
A hit prints HIT plus a count only -- never the scalar, never its
parameters. Exit 0 on a negative result (and on a hit). No local
execution was performed; CI is the judge.
"""
import csv
import math
import os
import sys
import time

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_HERE, "..", "..", "tools"))
import oracle  # noqa: E402

P, N = oracle.P, oracle.N
HEADER, R_REAL, S_REAL = oracle.decode_signature()
S_BYTES = list(S_REAL.to_bytes(9, "big"))
SEL = sorted(S_BYTES)
HEADLINE_BODY = bytes.fromhex(
    "1dffd7ff0d400f0afcc3fdcefc0d400"
    "f0da10f3a390f77ff0d400f68fe0d080f")

PHI = (1.0 + math.sqrt(5.0)) / 2.0
ALPHA = 1.0 / (PHI * PHI)          # golden-angle fraction of a turn

ZWJ = 0x200D
VS = (0xFE0E, 0xFE0F)
TONES = range(0x1F3FB, 0x1F400)
HAIR = (0x1F9B0, 0x1F9B1, 0x1F9B2, 0x1F9B3)
GENDER_SIGNS = (0x2640, 0x2642)
DIRECTION = 0x27A1
# Person-equivalence map, identical to seats 005/018.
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
MODIFIER_CPS = tuple(TONES) + VS + HAIR + GENDER_SIGNS + (ZWJ, DIRECTION)


# --- transcription (seat 002 CSV; community claim, ~97% per author) -------
def load_rows():
    path = os.path.join(_HERE, "..", "002-emoji-transcription",
                        "transcription.csv")
    rows = []
    with open(path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            cps = tuple(int(tok, 16)
                        for tok in row["codepoints_hex"].split())
            rows.append((int(row["index"]), row["arm"].strip(), cps))
    rows.sort(key=lambda r: r[0])
    return rows


ROWS = load_rows()
BY_POS = dict((r[0], r) for r in ROWS)
POOLS = {
    "all256": ROWS,
    "armA": [r for r in ROWS if r[1] == "A"],
    "armB": [r for r in ROWS if r[1] == "B"],
}


# --- equivalence normalizations (seat 005/018 definitions) -----------------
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


def tone_vs(cps):
    return strip_vs(strip_tone(cps))


NORMS = {
    "full153": (full_equivalence, 153),
    "base129": (base_gender_neutral, 129),
    "tone_vs": (tone_vs, None),
}


def build_class_data(fn):
    """Per-position (cid_first, cid_sorted, class_size), ids 0-based."""
    keys = [fn(r[2]) for r in ROWS]
    first_id = {}
    for k in keys:
        if k not in first_id:
            first_id[k] = len(first_id)
    sorted_id = dict((k, i) for i, k in enumerate(sorted(set(keys))))
    sizes = {}
    for k in keys:
        sizes[k] = sizes.get(k, 0) + 1
    data = {}
    for r, k in zip(ROWS, keys):
        data[r[0]] = (first_id[k], sorted_id[k], sizes[k])
    return data, len(first_id)


CLASS_DATA = dict((name, build_class_data(fn))
                  for name, (fn, _exp) in NORMS.items())


# --- per-glyph quantities ---------------------------------------------------
def init_value(cps, mode):
    lows = [c & 0xFF for c in cps]
    if mode == "be":
        v = 0
        for b in lows:
            v = v * 256 + b
        return v % N
    if mode == "le":
        v = 0
        for i, b in enumerate(lows):
            v += b << (8 * i)
        return v % N
    if mode == "sum":
        return sum(lows) % N
    return lows[0] % N                     # mode == "first"


def utf8_len(cps):
    total = 0
    for cp in cps:
        if cp < 0x80:
            total += 1
        elif cp < 0x800:
            total += 2
        elif cp < 0x10000:
            total += 3
        else:
            total += 4
    return total


def frac(x):
    return x - math.floor(x)


def point_xy(pos):
    radius = math.sqrt(pos)
    theta = 2.0 * math.pi * frac(pos * ALPHA)
    return (radius * math.cos(theta), radius * math.sin(theta))


XY = dict((r[0], point_xy(r[0])) for r in ROWS)


# --- the composed pipeline ---------------------------------------------------
CANONICAL = {
    "pool": "all256", "formula": "frac_phi", "start": 1, "count": 32,
    "scale": 16, "norm": "full153", "passes": 2,
    "fold_base": 256, "fold_dir": "be",
    "init": "be", "frac_round": False, "mult_source": "range",
    "geom_order": "selection", "geom_origin": False,
    "geom_combine": "add", "geom_measure": "chord",
    "equiv_id": "first", "equiv_combine": "add",
    "chain_seed": 0, "chain_recurrence": "add_prev",
    "minimal": "cp_len_add", "final_mod": "n",
}


def index_sequence(params, pool_size):
    if params["mult_source"] == "s_bytes":
        mults = list(S_BYTES)
    elif params["mult_source"] == "sel":
        mults = list(SEL)
    else:
        mults = list(range(params["start"],
                           params["start"] + params["count"]))
    idx = []
    for m in mults:
        formula = params["formula"]
        if formula == "frac_phi":
            x = frac(m * PHI) * pool_size
        elif formula == "frac_alpha":
            x = frac(m * ALPHA) * pool_size
        elif formula == "beatty_phi":
            idx.append(int(math.floor(m * PHI)) % pool_size)
            continue
        else:                              # beatty_invphi
            idx.append(int(math.floor(m / PHI)) % pool_size)
            continue
        if params["frac_round"]:
            idx.append(int(math.floor(x + 0.5)) % pool_size)
        else:
            idx.append(int(math.floor(x)) % pool_size)
    return idx


def pipeline(params):
    """All six phrase operations, in text order. Returns scalar mod n."""
    pool = POOLS[params["pool"]]

    # 1+2. Modular domain Z_n; fractional index sequence into the pool.
    selected = [pool[i] for i in index_sequence(params, len(pool))]
    values = [init_value(r[2], params["init"]) for r in selected]

    # 3. Spacestamps / measuring: phyllotaxis points, chord to the
    #    previous stamp (cyclic), quantized, combined mod n.
    if params["geom_order"] == "angle":
        order = sorted(range(len(selected)),
                       key=lambda i: (frac(selected[i][0] * ALPHA),
                                      selected[i][0]))
    elif params["geom_order"] == "radius":
        order = sorted(range(len(selected)),
                       key=lambda i: selected[i][0])
    else:
        order = list(range(len(selected)))
    selected = [selected[i] for i in order]
    values = [values[i] for i in order]
    measured = []
    for i, r in enumerate(selected):
        if params["geom_measure"] == "angle":
            q = int(math.floor(frac(r[0] * ALPHA) * 256))
        else:
            x, y = XY[r[0]]
            if i == 0 and params["geom_origin"]:
                px, py = 0.0, 0.0
            else:
                px, py = XY[selected[i - 1][0]]
            dist = math.sqrt((x - px) ** 2 + (y - py) ** 2)
            q = int(math.floor(dist * params["scale"]))
        if params["geom_combine"] == "mul":
            measured.append(values[i] * (q + 1) % N)
        else:
            measured.append((values[i] + q) % N)
    values = measured

    # 4. Phylo proof-of-equivalence: class id (or size) combined mod n.
    class_data = CLASS_DATA[params["norm"]][0]
    combined = []
    for i, r in enumerate(selected):
        cid_first, cid_sorted, size = class_data[r[0]]
        if params["equiv_id"] == "sorted":
            cid = cid_sorted
        elif params["equiv_id"] == "size":
            cid = size
        else:
            cid = cid_first
        if params["equiv_combine"] == "mul":
            combined.append(values[i] * (cid + 1) % N)
        else:
            combined.append((values[i] + cid) % N)
    values = combined

    # 5. Chain serves the chain: iterated chaining, output sequence
    #    re-enters as input, prev carried across passes, all mod n.
    prev = params["chain_seed"] % N
    for _pass in range(params["passes"]):
        chained = []
        for v in values:
            if params["chain_recurrence"] == "mul257":
                new = (v * 257 + prev) % N
            elif params["chain_recurrence"] == "prev_scaled":
                new = (v + prev * 256) % N
            else:
                new = (v + prev) % N
            chained.append(new)
            prev = new
        values = chained

    # 6. Minimal structure: length channel last.
    final_values = []
    for i, r in enumerate(selected):
        mode = params["minimal"]
        if mode == "utf8_add":
            final_values.append((values[i] + utf8_len(r[2])) % N)
        elif mode == "cp_len_mul":
            final_values.append(values[i] * len(r[2]) % N)
        elif mode == "modifier_add":
            mods = sum(1 for c in r[2] if c in MODIFIER_CPS)
            final_values.append((values[i] + mods + 1) % N)
        else:                              # cp_len_add
            final_values.append((values[i] + len(r[2])) % N)
    values = final_values

    # Modular assembly: polynomial fold in Z_n (or the mod 2^256
    # deviation), base 256/257, BE or LE.
    modulus = N if params["final_mod"] == "n" else (1 << 256)
    base = params["fold_base"]
    acc = 0
    if params["fold_dir"] == "be":
        for v in values:
            acc = (acc * base + v) % modulus
    else:
        power = 1
        for v in values:
            acc = (acc + v * power) % modulus
            power = power * base % modulus
    return acc % N


# --- candidate generation -----------------------------------------------------
DEVIATIONS = [
    {"init": "le"},
    {"init": "sum"},
    {"init": "first"},
    {"frac_round": True},
    {"mult_source": "s_bytes"},
    {"mult_source": "sel"},
    {"geom_order": "angle"},
    {"geom_order": "radius"},
    {"geom_origin": True},
    {"geom_combine": "mul"},
    {"geom_measure": "angle"},
    {"equiv_id": "sorted"},
    {"equiv_combine": "mul"},
    {"equiv_id": "size"},
    {"chain_seed": S_REAL},
    {"chain_recurrence": "mul257"},
    {"chain_recurrence": "prev_scaled"},
    {"passes": 4},
    {"minimal": "utf8_add"},
    {"minimal": "cp_len_mul"},
    {"minimal": "modifier_add"},
    {"final_mod": "2^256"},
    {"count": 9},
]

MAIN_POOLS = ["all256", "armA", "armB"]
MAIN_FORMULAS = ["frac_phi", "frac_alpha", "beatty_phi", "beatty_invphi"]
MAIN_NORMS = ["full153", "base129", "tone_vs"]


def generate():
    """Yield every generated scalar (pipeline result + negation)."""
    for pool in MAIN_POOLS:
        for formula in MAIN_FORMULAS:
            for start in (0, 1):
                for count in (32, 64):
                    for scale in (16, 64):
                        for norm in MAIN_NORMS:
                            for passes in (2, 3):
                                for fold_base in (256, 257):
                                    for fold_dir in ("be", "le"):
                                        params = dict(CANONICAL)
                                        params.update({
                                            "pool": pool,
                                            "formula": formula,
                                            "start": start,
                                            "count": count,
                                            "scale": scale,
                                            "norm": norm,
                                            "passes": passes,
                                            "fold_base": fold_base,
                                            "fold_dir": fold_dir,
                                        })
                                        v = pipeline(params)
                                        yield v
                                        yield (N - v) % N
    for deviation in DEVIATIONS:
        for pool in MAIN_POOLS:
            for formula in MAIN_FORMULAS:
                for norm in MAIN_NORMS:
                    params = dict(CANONICAL)
                    params.update({"pool": pool, "formula": formula,
                                   "norm": norm})
                    params.update(deviation)
                    v = pipeline(params)
                    yield v
                    yield (N - v) % N


EXPECTED_GENERATED = (3 * 4 * 2 * 2 * 2 * 3 * 2 * 2 * 2 * 2
                      + len(DEVIATIONS) * 3 * 4 * 3 * 2)


# --- controls -------------------------------------------------------------------
def controls():
    # Phrase order in the signed text is the pipeline order.
    phrases = ["modular values", "fractional", "spacestamps",
               "carefully measuring", "phylo-based proof-of-equivalence",
               "proof that it serves the chain", "minimal structure"]
    offsets = [oracle.SIGNED_TEXT.index(p) for p in phrases]
    assert offsets == sorted(offsets), offsets
    assert len(set(offsets)) == len(offsets)
    print("phrase_offsets=" + str(offsets))

    assert len(ROWS) == 256
    assert [r[0] for r in ROWS] == list(range(1, 257))
    assert all(r[1] == ("A" if r[0] % 2 == 1 else "B") for r in ROWS)
    assert [len(POOLS[k]) for k in MAIN_POOLS] == [256, 128, 128]
    assert HEADER == 39
    assert S_BYTES == [0x5B, 0x89, 0x0B, 0x29, 0x2B,
                       0xA1, 0xAB, 0xD9, 0xB1]
    assert SEL == [11, 41, 43, 91, 137, 161, 171, 177, 217]
    assert all(p % 2 == 1 for p in SEL)
    sel_body = bytes(cp & 0xFF for p in SEL for cp in BY_POS[p][2])
    assert sel_body == HEADLINE_BODY, "sel9 body anchor"
    x = int.from_bytes(HEADLINE_BODY, "big")
    assert x < P
    y2 = (pow(x, 3, P) + 7) % P
    y = pow(y2, (P + 1) // 4, P)
    assert y * y % P == y2, "H on curve anchor"

    for name, (_fn, expected) in NORMS.items():
        count = CLASS_DATA[name][1]
        print("classes " + name + "=" + str(count))
        if expected is not None:
            assert count == expected, name

    # frac(m*phi) == frac(m/phi) for integer m: one reading, not two.
    max_diff = 0.0
    for m in range(0, 301):
        diff = abs(frac(m * PHI) - frac(m / PHI))
        diff = min(diff, 1.0 - diff)
        max_diff = max(max_diff, diff)
    assert max_diff < 1e-9, max_diff
    print("frac_phi_eq_frac_invphi_max_diff=%.3g" % max_diff)

    assert oracle.mul_jac(1) == oracle.G
    assert not oracle.is_hit(1)

    # Every operation load-bearing at the canonical point: each
    # one-operation deviation changes the scalar.
    canonical = pipeline(CANONICAL)
    assert 0 <= canonical < N
    differing = 0
    for deviation in DEVIATIONS:
        params = dict(CANONICAL)
        params.update(deviation)
        if pipeline(params) != canonical:
            differing += 1
    print("deviations_differing_from_canonical=%d/%d"
          % (differing, len(DEVIATIONS)))
    assert differing >= len(DEVIATIONS) - 2, differing
    print("control_ok=True")


def main():
    started = time.time()
    print("seat=048 swapped-phrase-spec")
    controls()
    assert EXPECTED_GENERATED == 6264, EXPECTED_GENERATED
    seen = set()
    generated = 0
    unique = 0
    skipped_zero = 0
    muls = 0
    hits_k = 0
    hits_d = 0
    for v in generate():
        generated += 1
        if v == 0:
            skipped_zero += 1
            continue
        if v in seen:
            continue
        seen.add(v)
        unique += 1
        muls += 1
        pt = oracle.mul_jac(v)
        if pt is not None and pt[0] % N == R_REAL:
            hits_k += 1
            print("HIT count=" + str(generated))
        if pt is not None and oracle.compress(pt) == oracle.TARGET_PUBKEY:
            hits_d += 1
            print("HIT count=" + str(generated))
    assert generated == EXPECTED_GENERATED, generated
    assert muls == unique
    print("generated=%d unique=%d duplicates=%d skipped_zero=%d muls=%d"
          % (generated, unique, generated - unique - skipped_zero,
             skipped_zero, muls))
    print("hits_k=%d hits_d=%d hits=%d" % (hits_k, hits_d,
                                           hits_k + hits_d))
    print("elapsed_s=%.1f" % (time.time() - started))
    return 0


if __name__ == "__main__":
    sys.exit(main())
