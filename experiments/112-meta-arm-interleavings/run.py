#!/usr/bin/env python3
"""Seat 112 (Batch 12) - meta-letter-indexed arm interleavings.

Mission (seat 110 Batch 12 ranking, seat 2): the meta-clue phrase
'gvonys fhelucrM kbZ' (6-8-3, 17 letters) as an interleave program
between the arm-A and arm-B transcription streams. Letter values
and the case pattern select arm, offset, and run length in the
pre-registered bounded forms below; every unique candidate is
checked in roles k (x(kG) mod n == r, covering recid 0 and 1),
d (point == Q), and c (c*R == Q).

Why this is not seats 101/102/105: 101 applied reversal x half
operation pairs to whole streams, 102 composed 3-step pipelines
(order x value x assembly) over single streams, and 105 used the
phrase numeric surface as starts/steps/strides/selectors over
single streams (arm A and arm B separately). None let the letters
drive a two-pointer merge of arm A against arm B, where each
letter chooses which arm supplies the next run of bytes. Arm
interleaving is also not in the ANALYSIS dead list: transpose
(094) and geometric pairing (086) are other correspondences.

No hashing of candidates. A hit prints HIT + family/role only,
never the scalar, never a WIF. No local execution was performed
(CI-only law); generated counts are exact by construction and
asserted, unique/hits are printed by CI.
"""
import base64
import csv
import itertools
import json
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

META_WORDS = ("gvonys", "fhelucrM", "kbZ")
META = "".join(META_WORDS)
LOWER = META.lower()
A1 = [ord(ch) - 96 for ch in LOWER]
ASCII = [ord(ch) for ch in META]
SORTED_LETTERS = sorted(set(LOWER))
RANK = [SORTED_LETTERS.index(ch) + 1 for ch in LOWER]
WORDLEN = [6] * 6 + [8] * 8 + [3] * 3

SEQS = (
    ("a1z26", A1),
    ("ascii", ASCII),
    ("rank_sorted", RANK),
    ("wordlen_per_letter", WORDLEN),
)
SEQ_BY_NAME = dict(SEQS)

# Arm selectors: 0 = arm A, 1 = arm B. Letter properties only,
# except alternation, which uses the step count.
SELECTORS = ("alternate_A", "alternate_B", "parity_a1",
             "case_upper_B", "vowel_B", "half_gt13_B")
SELECTORS_F2 = ("alternate_A", "alternate_B", "parity_a1",
                "case_upper_B")
SELECTORS_F6 = ("alternate_A", "alternate_B", "parity_a1",
                "case_upper_B")

# Direction pairs (arm A step, arm B step).
DIRS = ((1, 1), (-1, -1), (1, -1), (-1, 1))
DIRS_F2 = ((1, 1), (-1, -1))
DIRS_F6 = ((1, 1), (-1, -1))

RUN_MODS = (2, 3, 4, 6, 8, 13)
RUN_MODS_F6 = (2, 3, 6, 8)
OFFSETS_F1 = (0, 13, 26)
SKIP_MODS = (8, 13, 17, 26, 128)
RUN_FIXED = (1, 2, 4)
OFFSETS_F3 = (0, 3, 6, 8, 13, 17, 26)
OFFSETS_F4 = (0, 3, 6, 8, 13, 26)
OFFSETS_F5 = (0, -1, 13)
INDEX_MODES = ("absolute", "cumulative", "mirrored")
RUN_LENS_F5 = (1, 2)

BLOCK_SEQS = (list(itertools.permutations((6, 8, 3)))
              + [(13, 26), (26, 13), (3, 13, 26), (26, 13, 3)])

# Period-17 masks: bit 1 means take from arm B at that letter.
MASKS = (
    ("case_B", [1 if ch.isupper() else 0 for ch in META]),
    ("case_A", [0 if ch.isupper() else 1 for ch in META]),
    ("vowel_B", [1 if ch.lower() in "aeiou" else 0 for ch in META]),
    ("vowel_A", [0 if ch.lower() in "aeiou" else 1 for ch in META]),
    ("parity_a1_B", [1 if v % 2 == 0 else 0 for v in A1]),
    ("half_gt13_B", [1 if v > 13 else 0 for v in A1]),
    ("rank_odd_B", [1 if v % 2 == 1 else 0 for v in RANK]),
    ("word_initial_B",
     [1 if i in (0, 6, 14) else 0 for i in range(17)]),
)
ADVANCE_MODES = ("taken_only", "both")

EXPECTED = {
    # 3 stream pairs x 4 seqs x 6 run mods x 6 selectors
    # x 4 direction pairs x 3 offsets, first 32 bytes.
    "run_program": 3 * 4 * 6 * 6 * 4 * 3,
    # 3 pairs x 3 seqs x 4 selectors x 5 skip mods
    # x 3 fixed runs x 2 direction pairs, first 32 bytes.
    "skip_program": 3 * 3 * 4 * 5 * 3 * 2,
    # 3 pairs x 8 masks x 7 offsets x 4 direction pairs
    # x 2 advance modes, first 32 bytes.
    "mask_interleave": 3 * 8 * 7 * 4 * 2,
    # 3 pairs x 10 block sequences x 2 start arms
    # x 4 direction pairs x 6 offsets, first 32 bytes.
    "word_block": 3 * 10 * 2 * 4 * 6,
    # 3 pairs x 4 seqs x 6 selectors x 3 index modes
    # x 3 offsets x 2 run lengths, first 32 bytes.
    "index_interleave": 3 * 4 * 6 * 3 * 3 * 2,
    # (3 pairs x 2 seqs x 4 run mods x 4 selectors
    # x 2 direction pairs) merged streams x 3 windows
    # (first/centre/last) x 2 byte orders.
    "full_merge_windows": (3 * 2 * 4 * 4 * 2) * 3 * 2,
}
EXPECTED_TOTAL = sum(EXPECTED.values())
UNIQUE_CAP = 11496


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


def arm_stream(rows, kind):
    if kind == "first_cp":
        return bytes(r[2][0] & 0xFF for r in rows)
    if kind == "last_cp":
        return bytes(r[2][-1] & 0xFF for r in rows)
    return bytes(cp & 0xFF for r in rows for cp in r[2])


STREAM_PAIRS = tuple(
    (kind, (arm_stream(ARM_A, kind), arm_stream(ARM_B, kind)))
    for kind in ("first_cp", "all_cp", "last_cp"))


def on_curve_body(body):
    x = int.from_bytes(body, "big")
    if x >= P:
        return False
    y2 = (pow(x, 3, P) + 7) % P
    y = pow(y2, (P + 1) // 4, P)
    return (y * y) % P == y2


def arm_for(name, step, letter_pos):
    ch = META[letter_pos]
    a1 = A1[letter_pos]
    if name == "alternate_A":
        return step % 2
    if name == "alternate_B":
        return 1 - (step % 2)
    if name == "parity_a1":
        return 0 if a1 % 2 == 1 else 1
    if name == "case_upper_B":
        return 1 if ch.isupper() else 0
    if name == "vowel_B":
        return 1 if ch.lower() in "aeiou" else 0
    if name == "half_gt13_B":
        return 1 if a1 > 13 else 0
    raise ValueError(name)


def make_pointers(pair, dirs, offset):
    pointers = []
    for arm in (0, 1):
        ln = len(pair[arm])
        if dirs[arm] == 1:
            pointers.append(offset % ln)
        else:
            pointers.append(ln - 1 - (offset % ln))
    return pointers


def take(pair, pointers, dirs, arm, count, out):
    ln = len(pair[arm])
    for _ in range(count):
        out.append(pair[arm][pointers[arm]])
        pointers[arm] = (pointers[arm] + dirs[arm]) % ln


def run_collect(pair, seq, run_mod, selector, dirs, offset, target):
    """Cycle the 17 letters; each letter picks an arm and supplies
    run = ((value - 1) mod run_mod) + 1 bytes from that arm."""
    pointers = make_pointers(pair, dirs, offset)
    out = bytearray()
    step = 0
    while len(out) < target:
        assert step < 10000
        letter_pos = step % 17
        arm = arm_for(selector, step, letter_pos)
        run = ((seq[letter_pos] - 1) % run_mod) + 1
        take(pair, pointers, dirs, arm, run, out)
        step += 1
    return bytes(out[:target])


def anchors():
    # Phrase shape (seats 101/102/105 correction): 6-8-3, 17
    # distinct letters, capitals word-final M and Z.
    assert tuple(len(w) for w in META_WORDS) == (6, 8, 3)
    assert len(META) == 17
    assert len(set(LOWER)) == 17
    assert SORTED_LETTERS == list("bcefghklmnorsuvyz")
    assert [i for i, ch in enumerate(META) if ch.isupper()] == [13, 16]
    assert A1 == [7, 22, 15, 14, 25, 19, 6, 8, 5, 12, 21, 3, 18,
                  13, 11, 2, 26]
    assert RANK == [5, 15, 11, 10, 16, 13, 4, 6, 3, 8, 14, 2, 12,
                    9, 7, 1, 17]
    assert len(BLOCK_SEQS) == 10
    assert len(set(BLOCK_SEQS)) == 10
    assert len(MASKS) == 8
    assert all(len(bits) == 17 for _name, bits in MASKS)
    mask_by_name = dict(MASKS)
    assert sum(mask_by_name["case_B"]) == 2
    assert sum(mask_by_name["vowel_B"]) == 3
    assert sum(mask_by_name["word_initial_B"]) == 3
    # Selector synthetic controls, hand-checked against the phrase.
    assert arm_for("alternate_A", 0, 0) == 0
    assert arm_for("alternate_A", 1, 1) == 1
    assert arm_for("alternate_B", 0, 0) == 1
    assert arm_for("parity_a1", 0, 0) == 0      # g = 7, odd, arm A
    assert arm_for("parity_a1", 1, 1) == 1      # v = 22, even, arm B
    assert arm_for("case_upper_B", 13, 13) == 1  # M
    assert arm_for("case_upper_B", 0, 0) == 0
    assert arm_for("vowel_B", 2, 2) == 1         # o
    assert arm_for("half_gt13_B", 13, 13) == 0   # M = 13, not over
    assert arm_for("half_gt13_B", 16, 16) == 1   # Z = 26
    # Run-length formula controls.
    assert ((13 - 1) % 13) + 1 == 13
    assert ((26 - 1) % 13) + 1 == 13
    assert ((7 - 1) % 6) + 1 == 1
    # Two-pointer take control on a synthetic pair.
    pair = (b"abcd", b"WXYZ")
    pointers = make_pointers(pair, (1, 1), 0)
    out = bytearray()
    take(pair, pointers, (1, 1), 0, 2, out)
    take(pair, pointers, (1, 1), 1, 1, out)
    take(pair, pointers, (1, 1), 0, 1, out)
    assert bytes(out) == b"abWc"
    pointers = make_pointers(pair, (-1, -1), 0)
    out = bytearray()
    take(pair, pointers, (-1, -1), 0, 2, out)
    take(pair, pointers, (-1, -1), 1, 2, out)
    assert bytes(out) == b"dcZY"
    # Base64 guard: the stored signature must decode strictly and
    # agree with the oracle decode, byte for byte in its fields.
    with open(os.path.join(ROOT, "data", "puzzle.json"),
              encoding="utf-8") as f:
        puzzle = json.load(f)
    raw = base64.b64decode(puzzle["signature_b64_corrected"],
                           validate=True)
    assert len(raw) == 65
    assert raw[0] == HEADER
    assert int.from_bytes(raw[1:33], "big") == R_REAL
    assert int.from_bytes(raw[33:65], "big") == S_REAL
    # Recid: header 39 gives recid 0; r + N >= P, so recid 2/3
    # would put x out of field and only recid 0/1 are possible.
    # The k check x(kG) mod N == r covers both parities of y.
    recid = HEADER - 39
    assert recid in (0, 1)
    assert R_REAL + N >= P
    # Proven s -> H pipeline (seat 003) validates the CSV read.
    assert len(S_BYTES) == 9
    assert all(b % 2 == 1 for b in S_BYTES)
    assert len(set(S_BYTES)) == 9
    assert SEL == [11, 41, 43, 91, 137, 161, 171, 177, 217]
    assert all(BY_POS[p][1] == "A" for p in SEL)
    assert len(ARM_A) == 128 and len(ARM_B) == 128
    assert all(r[1] == ("A" if r[0] % 2 == 1 else "B") for r in ROWS)
    body = bytes(cp & 0xFF for p in SEL for cp in BY_POS[p][2])
    assert body == H_BODY
    assert on_curve_body(H_BODY)
    # Stream pairs: first/last are 128 per arm by construction;
    # all_cp lengths are printed by CI, not asserted here.
    assert len(STREAM_PAIRS) == 3
    for kind, pair in STREAM_PAIRS:
        if kind in ("first_cp", "last_cp"):
            assert len(pair[0]) == 128 and len(pair[1]) == 128
        else:
            assert len(pair[0]) > 128 and len(pair[1]) > 128
    # Oracle / R / Q anchors.
    assert oracle.mul_jac(1) == oracle.G
    assert not oracle.is_hit(1)
    r_point = oracle.decompress(bytes([2 + recid])
                                + R_REAL.to_bytes(32, "big"))
    assert r_point[0] == R_REAL
    assert (r_point[1] & 1) == recid
    assert oracle.mul_jac(1, r_point) == r_point
    q_point = oracle.decompress(oracle.TARGET_PUBKEY)
    assert oracle.compress(q_point) == oracle.TARGET_PUBKEY
    assert q_point != r_point
    assert EXPECTED_TOTAL == 11496
    assert EXPECTED_TOTAL <= UNIQUE_CAP
    return r_point, q_point


def main():
    t0 = time.time()
    r_point, q_point = anchors()
    print("anchor_ok=True")
    print("meta_words=gvonys/fhelucrM/kbZ lengths=6-8-3 letters=17 "
          "distinct=17 capitals_idx0=13,16")
    for kind, pair in STREAM_PAIRS:
        print("stream_pair %s lenA=%d lenB=%d"
              % (kind, len(pair[0]), len(pair[1])))

    candidates = {}
    generated = dict((name, 0) for name in EXPECTED)
    new_unique = dict((name, 0) for name in EXPECTED)
    skipped_zero = [0]

    def add(family, raw32):
        assert len(raw32) == 32
        generated[family] += 1
        scalar = int.from_bytes(raw32, "big") % N
        if scalar == 0:
            skipped_zero[0] += 1
            return
        if scalar not in candidates:
            candidates[scalar] = family
            new_unique[family] += 1

    # F1 run_program: letter value sets the run length, letter
    # properties (or alternation) pick the arm.
    for _kind, pair in STREAM_PAIRS:
        for _qname, seq in SEQS:
            for run_mod in RUN_MODS:
                for selector in SELECTORS:
                    for dirs in DIRS:
                        for offset in OFFSETS_F1:
                            add("run_program",
                                run_collect(pair, seq, run_mod,
                                            selector, dirs, offset,
                                            32))

    # F2 skip_program: letter value sets a skip within the chosen
    # arm (offset jump), then a fixed run is taken.
    for _kind, pair in STREAM_PAIRS:
        for qname in ("a1z26", "ascii", "rank_sorted"):
            seq = SEQ_BY_NAME[qname]
            for selector in SELECTORS_F2:
                for skip_mod in SKIP_MODS:
                    for run_fixed in RUN_FIXED:
                        for dirs in DIRS_F2:
                            pointers = make_pointers(pair, dirs, 0)
                            out = bytearray()
                            step = 0
                            while len(out) < 32:
                                assert step < 10000
                                letter_pos = step % 17
                                arm = arm_for(selector, step,
                                              letter_pos)
                                skip = seq[letter_pos] % skip_mod
                                ln = len(pair[arm])
                                pointers[arm] = (
                                    pointers[arm]
                                    + dirs[arm] * skip) % ln
                                take(pair, pointers, dirs, arm,
                                     run_fixed, out)
                                step += 1
                            add("skip_program", bytes(out[:32]))

    # F3 mask_interleave: period-17 letter-property mask picks the
    # arm one byte at a time; pointers advance only when taken, or
    # both advance every step (synchronous read).
    for _kind, pair in STREAM_PAIRS:
        for _mname, bits in MASKS:
            for offset in OFFSETS_F3:
                for dirs in DIRS:
                    for advance in ADVANCE_MODES:
                        pointers = make_pointers(pair, dirs, offset)
                        out = bytearray()
                        step = 0
                        while len(out) < 32:
                            assert step < 10000
                            arm = bits[step % 17]
                            if advance == "taken_only":
                                take(pair, pointers, dirs, arm, 1,
                                     out)
                            else:
                                out.append(pair[arm][pointers[arm]])
                                for a in (0, 1):
                                    pointers[a] = (
                                        pointers[a] + dirs[a]
                                    ) % len(pair[a])
                            step += 1
                        add("mask_interleave", bytes(out[:32]))

    # F4 word_block: block lengths from the word-length triple
    # (all permutations) and the capital values 13/26, arms
    # alternating per block from a chosen start arm.
    for _kind, pair in STREAM_PAIRS:
        for blocks in BLOCK_SEQS:
            for start_arm in (0, 1):
                for dirs in DIRS:
                    for offset in OFFSETS_F4:
                        pointers = make_pointers(pair, dirs, offset)
                        out = bytearray()
                        step = 0
                        while len(out) < 32:
                            assert step < 10000
                            arm = (start_arm + step) % 2
                            take(pair, pointers, dirs, arm,
                                 blocks[step % len(blocks)], out)
                            step += 1
                        add("word_block", bytes(out[:32]))

    # F5 index_interleave: letter value is an index into the arm
    # the letter selects (absolute, cumulative sum, or mirrored),
    # taking 1 or 2 bytes per letter.
    for _kind, pair in STREAM_PAIRS:
        for _qname, seq in SEQS:
            for selector in SELECTORS:
                for mode in INDEX_MODES:
                    for offset in OFFSETS_F5:
                        for run_len in RUN_LENS_F5:
                            out = bytearray()
                            cum = 0
                            step = 0
                            while len(out) < 32:
                                assert step < 10000
                                letter_pos = step % 17
                                arm = arm_for(selector, step,
                                              letter_pos)
                                ln = len(pair[arm])
                                cum += seq[letter_pos]
                                if mode == "absolute":
                                    pos = (seq[letter_pos]
                                           + offset) % ln
                                elif mode == "cumulative":
                                    pos = (cum + offset) % ln
                                else:
                                    pos = ln - 1 - (
                                        (seq[letter_pos] + offset)
                                        % ln)
                                for t in range(run_len):
                                    out.append(pair[arm][(pos + t)
                                                         % ln])
                                step += 1
                            add("index_interleave",
                                bytes(out[:32]))

    # F6 full_merge_windows: merge 256 bytes under the run
    # program, then read first/centre/last 32-byte windows in
    # both byte orders (little-endian via reversed bytes).
    for _kind, pair in STREAM_PAIRS:
        for qname in ("a1z26", "rank_sorted"):
            seq = SEQ_BY_NAME[qname]
            for run_mod in RUN_MODS_F6:
                for selector in SELECTORS_F6:
                    for dirs in DIRS_F6:
                        merged = run_collect(pair, seq, run_mod,
                                             selector, dirs, 0, 256)
                        assert len(merged) == 256
                        for start in (0, (256 - 32) // 2, 256 - 32):
                            window = merged[start:start + 32]
                            add("full_merge_windows", window)
                            add("full_merge_windows", window[::-1])

    for name in EXPECTED:
        assert generated[name] == EXPECTED[name], name
    total_generated = sum(generated.values())
    assert total_generated == EXPECTED_TOTAL
    assert len(candidates) <= UNIQUE_CAP
    assert len(candidates) + skipped_zero[0] <= total_generated
    for name in EXPECTED:
        print("family %s generated=%d new_unique=%d"
              % (name, generated[name], new_unique[name]))
    print("generated=%d unique=%d duplicates=%d skipped_zero=%d"
          % (total_generated, len(candidates),
             total_generated - len(candidates) - skipped_zero[0],
             skipped_zero[0]))

    hits = {"k": 0, "d": 0, "c": 0}
    for scalar, family in candidates.items():
        point = oracle.mul_jac(scalar)
        if point is not None and point[0] % N == R_REAL:
            hits["k"] += 1
            print("HIT family=%s role=k" % family)
        if point is not None and point == q_point:
            assert oracle.is_hit(scalar)
            hits["d"] += 1
            print("HIT family=%s role=d" % family)
        c_point = oracle.mul_jac(scalar, r_point)
        if c_point is not None and c_point == q_point:
            hits["c"] += 1
            print("HIT family=%s role=c" % family)
    total_hits = hits["k"] + hits["d"] + hits["c"]
    print("hits_k=%d hits_d=%d hits_c=%d hits=%d"
          % (hits["k"], hits["d"], hits["c"], total_hits))
    print("oracle_muls=%d elapsed=%.1fs"
          % (2 * len(candidates), time.time() - t0))
    return 0


if __name__ == "__main__":
    sys.exit(main())
