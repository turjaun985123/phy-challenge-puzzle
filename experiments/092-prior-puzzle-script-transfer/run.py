#!/usr/bin/env python3
"""Seat 092 prior-puzzle generation-script transfer (Batch 10).

Retrieval result (2026-12-11, search + page-text fetch only, no
live browser, author not contacted): the 2024-11-04 generation
script post itself was NOT retrieved. Search surfaces only
secondary records (writteninbitcoin, puzzles.agntn.dev) stating
that the script was posted in the Bitcointalk 1000-BTC thread on
2024-11-04; fetching the thread returns a garbled slice that does
not contain the anchored posts. This seat therefore transfers
from documented facts only, two of which seat 049 did not use:

  * the exact prior answer chunk and reconstruction form
    minKey | (chunk << 361), then mod n (agntn 80-bit record);
  * the prior compressed pubkey, letting CI verify that
    reconstruction end-to-end without encoding any prior key.

Transfer hypothesis: if the author reused the prior construction
shape, the Phy scalar k or d is a small chunk (s / sel9 positions
/ H slice, widths 63-80) embedded in a container WIDER than
256 bits (511/512-bit, known flanks both sides, chunk at shift
361 or any shift), reduced mod n; or the affine normalisation
inverse of that embedding. Seat 049 embedded only inside
256-bit bases at shifts fitting 256 bits, so the wide-container
form -- the literal prior form -- is untested. Each unique
candidate is checked once with mul_jac as k (x mod n == r,
z-free) and as d (compressed point == target, the is_hit
predicate; equivalence spot-checked on a control). A hit prints
HIT + family only, never the scalar. Deterministic, pure
stdlib, exit 0 on a clean negative. No local execution (CI law).
"""
import csv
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
TARGET_X = int.from_bytes(oracle.TARGET_PUBKEY[1:], "big")

# --- documented prior facts (see FINDINGS.md for citations) ---
PRIOR_MIN = int(
    "659756abf6c17ca70e0000000000000000000140be6ddd93e441f8d4b4a85653"
    "b20b4cdcc5c748207a0daa16191d07a425d8080c276f9412472e0429e61bc355", 16)
PRIOR_MAX = int(
    "659756abf6c17ca70fffffffffffffffffffff40be6ddd93e441f8d4b4a85653"
    "b20b4cdcc5c748207a0daa16191d07a425d8080c276f9412472e0429e61bc355", 16)
PRIOR_CHUNK = int("2d56cbf370cbeef9e80a", 16)
PRIOR_PUBKEY = bytes.fromhex(
    "03a61fc84b6429f07fc0edf25265ef7a0ced3cd9a0edea85e9f58b50b5d73f66e7")
PRIOR_SHIFT = 361
PRIOR_WIDTH = 80


def load_rows():
    path = os.path.join(ROOT, "experiments",
                        "002-emoji-transcription", "transcription.csv")
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            cps = [int(tok, 16) for tok in row["codepoints_hex"].split()]
            rows.append((int(row["index"]), row["arm"].strip(), cps))
    rows.sort(key=lambda r: r[0])
    assert len(rows) == 256
    assert [r[0] for r in rows] == list(range(1, 257))
    return rows


ROWS = load_rows()
BY_POS = dict((r[0], r) for r in ROWS)
ARM_A = [r for r in ROWS if r[1] == "A"]
ARM_B = [r for r in ROWS if r[1] == "B"]


def low_bytes(rows):
    return bytes(cp & 0xFF for r in rows for cp in r[2])


def pack(values, width):
    out = 0
    for v in values:
        assert 0 <= v < (1 << width)
        out = (out << width) | v
    return out, width * len(values)


def anchors():
    # Prior interval + reconstruction, from documented facts alone.
    assert PRIOR_MIN.bit_length() == 511
    assert PRIOR_MAX.bit_length() == 511
    mask = ((1 << PRIOR_WIDTH) - 1) << PRIOR_SHIFT
    assert (PRIOR_MAX ^ PRIOR_MIN) == mask
    assert (PRIOR_MIN & mask) == 0
    assert (PRIOR_MAX & mask) == mask
    assert PRIOR_MIN >> (PRIOR_SHIFT + PRIOR_WIDTH) != 0
    assert PRIOR_MIN & ((1 << PRIOR_SHIFT) - 1) != 0
    assert PRIOR_SHIFT % 8 != 0
    assert 0 < PRIOR_CHUNK < (1 << PRIOR_WIDTH)
    # Documented form: minKey | (chunk << 361), then mod n. Verify
    # against the documented prior pubkey; print no scalar.
    rebuilt = (PRIOR_MIN | (PRIOR_CHUNK << PRIOR_SHIFT)) % N
    assert oracle.compress(oracle.mul_jac(rebuilt)) == PRIOR_PUBKEY
    # Normalisation inverse recovers the chunk field exactly.
    assert ((PRIOR_MIN | (PRIOR_CHUNK << PRIOR_SHIFT))
            - PRIOR_MIN) >> PRIOR_SHIFT == PRIOR_CHUNK

    # Phy anchors (seat 003 reading, re-asserted).
    assert HEADER == 39
    assert all(b % 2 == 1 for b in S_BYTES)
    assert len(set(S_BYTES)) == 9
    assert S_REAL.bit_length() == 71
    assert all(BY_POS[p][1] == "A" for p in SEL)
    assert len(ARM_A) == 128 and len(ARM_B) == 128
    assert low_bytes([BY_POS[p] for p in SEL]) == H_BODY
    assert len(low_bytes(ARM_A)) >= 64
    assert len(low_bytes(ARM_B)) >= 64
    assert len(low_bytes(ROWS)) >= 64
    # is_hit predicate equivalence control (affine reference path).
    assert oracle.is_hit(1) is False
    assert oracle.compress(oracle.mul_jac(1)) != oracle.TARGET_PUBKEY
    print("anchor_ok=True prior_rebuild_pubkey_match=True "
          "prior_container_bits=511 chunk_bits=80 shift=361 "
          "script_retrieved=False")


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


def chunks():
    pos_asc, w_pos = pack(SEL, 8)
    pos_sorder, _ = pack(S_BYTES, 8)
    idx_asc, w_idx = pack([(p - 1) // 2 for p in SEL], 7)
    idx_sorder, _ = pack([(p - 1) // 2 for p in S_BYTES], 7)
    assert (w_pos, w_idx) == (72, 63)
    out = [
        ("s72", S_REAL, 72),
        ("pos8_asc72", pos_asc, 72),
        ("pos8_sorder72", pos_sorder, 72),
        ("idx7_asc63", idx_asc, 63),
        ("idx7_sorder63", idx_sorder, 63),
        ("h_head80", int.from_bytes(H_BODY[:10], "big"), 80),
        ("h_tail80", int.from_bytes(H_BODY[-10:], "big"), 80),
        ("s_shift9_80", S_REAL << 9, 80),
    ]
    for _, value, width in out:
        assert 0 < value < (1 << width)
    return out


def containers():
    h_int = int.from_bytes(H_BODY, "big")
    arm_a64 = int.from_bytes(low_bytes(ARM_A)[:64], "big")
    arm_b64 = int.from_bytes(low_bytes(ARM_B)[:64], "big")
    full64 = int.from_bytes(low_bytes(ROWS)[:64], "big")
    out = [
        ("prior_min", PRIOR_MIN),
        ("prior_max", PRIOR_MAX),
        ("r_targetx", (R_REAL << 256) | TARGET_X),
        ("targetx_r", (TARGET_X << 256) | R_REAL),
        ("h_h", (h_int << 256) | h_int),
        ("h_r", (h_int << 256) | R_REAL),
        ("r_h", (R_REAL << 256) | h_int),
        ("h_targetx", (h_int << 256) | TARGET_X),
        ("armA64", arm_a64),
        ("armB64", arm_b64),
        ("full64", full64),
        ("prior_min_flip", PRIOR_MIN ^ ((1 << 511) - 1)),
    ]
    for _, value in out:
        assert 0 < value < (1 << 512)
    return out


def embed(container, chunk, width, shift, op):
    placed = chunk << shift
    if op == "replace":
        return (container & ~(((1 << width) - 1) << shift)) | placed
    if op == "xor":
        return container ^ placed
    return container + placed


def family_container361():
    # Literal prior form: chunk at shift 361 in a wide container,
    # known flanks both sides, then mod n (in check()).
    for _, container in containers():
        for _, chunk, width in chunks():
            for op in ("replace", "xor", "add"):
                check("container361_" + op,
                      embed(container, chunk, width, PRIOR_SHIFT, op))


def family_container_allshift():
    # Same wide containers, every shift fitting a 512-bit frame,
    # replace only (the documented OR-into-zeroed-field form).
    keep = ("prior_min", "r_targetx", "targetx_r", "h_h", "armA64")
    chosen = [(n, v) for n, v in containers() if n in keep]
    assert len(chosen) == 5
    picked = [c for c in chunks()
              if c[0] in ("s72", "pos8_asc72", "idx7_asc63", "h_head80")]
    assert len(picked) == 4
    for _, container in chosen:
        for _, chunk, width in picked:
            for shift in range(0, 512 - width + 1):
                check("container_allshift_replace",
                      embed(container, chunk, width, shift, "replace"))


def family_affine_normalise():
    # Prior solve shape transferred: (X - Y) scaled by 2^shift or
    # its inverse mod n, author shifts, Phy/prior known values.
    h_int = int.from_bytes(H_BODY, "big")
    arm_a32 = int.from_bytes(low_bytes(ARM_A)[:32], "big")
    pos_asc, _ = pack(SEL, 8)
    values = [h_int, R_REAL, TARGET_X, arm_a32,
              PRIOR_MIN % N, PRIOR_MAX % N, S_REAL, pos_asc]
    assert len(values) == 8
    shifts = [37, 80, 128, 256, 361, 511]
    for i in range(len(values)):
        for j in range(len(values)):
            if i == j:
                continue
            diff = values[i] - values[j]
            for shift in shifts:
                check("affine_normalise",
                      diff * pow(1 << shift, -1, N))
                check("affine_normalise", diff * (1 << shift))


def family_embed256_widechunk():
    # 80-bit-wide chunks (prior width) inside 256-bit Phy bases,
    # every shift, replace only. Seat 049 chunks were <= 72 bits.
    h_int = int.from_bytes(H_BODY, "big")
    arm_a32 = int.from_bytes(low_bytes(ARM_A)[:32], "big")
    bases = [h_int, R_REAL, TARGET_X, arm_a32]
    pos_asc, _ = pack(SEL, 8)
    wide = [int.from_bytes(H_BODY[:10], "big"),
            int.from_bytes(H_BODY[-10:], "big"),
            S_REAL << 9, pos_asc << 8]
    for value in wide:
        assert 0 < value < (1 << 80)
    for base in bases:
        for chunk in wide:
            for shift in range(0, 256 - 80 + 1):
                check("embed256_wide80_replace",
                      embed(base, chunk, 80, shift, "replace"))


def main():
    started = time.time()
    anchors()
    family_container361()
    family_container_allshift()
    family_affine_normalise()
    family_embed256_widechunk()
    total_gen = 0
    total_uniq = 0
    for family in sorted(STATS):
        gen, uniq, hits = STATS[family]
        total_gen += gen
        total_uniq += uniq
        print("family=%s generated=%d unique=%d hits=%d"
              % (family, gen, uniq, hits))
    # Exact generated counts by construction:
    # container361: 12 containers x 8 chunks x 3 ops = 288 (96/op)
    # allshift: 5 containers x shifts (441+441+450+433) = 8825
    # affine: 8x7 ordered pairs x 6 shifts x 2 forms = 672
    # embed256 wide80: 4 bases x 4 chunks x 177 shifts = 2832
    assert STATS["container361_replace"][0] == 96
    assert STATS["container361_xor"][0] == 96
    assert STATS["container361_add"][0] == 96
    assert STATS["container_allshift_replace"][0] == 8825
    assert STATS["affine_normalise"][0] == 672
    assert STATS["embed256_wide80_replace"][0] == 2832
    assert total_gen == 12617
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
