#!/usr/bin/env python3
"""Seat 101 (Batch 11) - meta-clue steps 1-2 reconstruction.

Seat 091 recovered the context: KarTonP said the meta-clue phrase
"gvonys fhelucrM kbZ" provides two clues about what STEPS to take
(not what the Latin alphabet says), unaimous guessed the two are
reversal and rot-13(half?), KarTonP explored both then appended
"UPD ROT-13 = No", and the author answered "The third one helps
as well." This seat reconstructs steps 1-2 only: reversal-family
order operations paired with half/rot-family operations, applied
as operations ON PUZZLE DATA (transcription streams, signed text,
the proven s-to-H pipeline), not as decodings of the phrase.
Decoding the phrase itself (all Caesar / Atbash / affine / anagram
/ base-fragment / acrostic) is already dead by seats 008 and 019;
the affine family below re-uses those maps only as index steps.

Surface correction, exact by construction: the phrase is 17
letters in words of length 6-8-3, all distinct, capitals M and Z
word-final in words 2 and 3. Seats 008/019 prose says 6-7-3 and
16 letters; their code used the real string, so their sweeps
stand, but their length-pattern trigram search used 6-7-3.

Every unique candidate scalar is checked in three roles via
oracle.mul_jac: k (x(kG) mod n == r), d (compress(dG) == target
pubkey), c (c*R == Q, R from r with recid 0 even-y, Q the
decompressed target). A hit prints HIT plus family only, never
the scalar, never a WIF. No local execution (CI-only law);
counts below are exact by construction.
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
META = "gvonys fhelucrM kbZ"
WORDS = META.split()
LETTERS = META.replace(" ", "")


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


def first_bytes(rows):
    return bytes(r[2][0] & 0xFF for r in rows)


def all_bytes(rows):
    return bytes(cp & 0xFF for r in rows for cp in r[2])


def name_initials(rows):
    out = []
    for r in rows:
        for ch in r[3]:
            if ch.isalpha():
                out.append(ord(ch.lower()))
                break
    return bytes(out)


SIGNED = oracle.SIGNED_TEXT.encode()
STREAMS = (
    ("full_first", first_bytes(ROWS)),
    ("armA_first", first_bytes(ARM_A)),
    ("armB_first", first_bytes(ARM_B)),
    ("full_allcp", all_bytes(ROWS)),
    ("name_initial", name_initials(ROWS)),
    ("signed_bytes", SIGNED),
    ("meta_a1z26", bytes(ord(ch.lower()) - 96 for ch in LETTERS)),
)
STREAM_BY_NAME = dict(STREAMS)


def rot13_alpha(data):
    out = []
    for b in data:
        if 97 <= b <= 122:
            out.append((b - 97 + 13) % 26 + 97)
        elif 65 <= b <= 90:
            out.append((b - 65 + 13) % 26 + 65)
        else:
            out.append(b)
    return bytes(out)


def anchors():
    # Phrase surface, exact by construction of the literal above.
    assert [len(w) for w in WORDS] == [6, 8, 3]
    assert len(LETTERS) == 17
    assert len(set(LETTERS.lower())) == 17
    caps = [(i, ch) for i, ch in enumerate(LETTERS) if ch.isupper()]
    assert caps == [(13, "M"), (16, "Z")]
    assert ord("M") - 64 == 13 and ord("Z") - 64 == 26
    assert rot13_alpha(b"MZ") == b"ZM"
    rev_words = META[::-1].split()
    assert [len(w) for w in rev_words] == [3, 8, 6]
    assert all(w[0].isupper() for w in rev_words[0:2])
    assert rev_words[2][0].islower()
    missing = sorted(set("abcdefghijklmnopqrstuvwxyz")
                     - set(LETTERS.lower()))
    assert missing == list("adijpqtwx")
    assert len(missing) == 9
    vowels = [ch for ch in LETTERS.lower() if ch in "aeiou"]
    assert vowels == ["o", "e", "u"]
    assert [w[0] for w in WORDS] == ["g", "f", "k"]
    assert [w[-1] for w in WORDS] == ["s", "M", "Z"]
    # Puzzle anchors (proven pipeline, seats 003/091).
    assert HEADER == 39
    assert len(S_BYTES) == 9
    assert all(b % 2 == 1 for b in S_BYTES)
    assert len(set(S_BYTES)) == 9
    assert SEL == [11, 41, 43, 91, 137, 161, 171, 177, 217]
    assert all(BY_POS[p][1] == "A" for p in SEL)
    assert len(ARM_A) == 128 and len(ARM_B) == 128
    body = bytes(cp & 0xFF for p in SEL for cp in BY_POS[p][2])
    assert body == H_BODY
    assert len(H_BODY) == 32
    assert oracle.mul_jac(1) == oracle.G
    r_point = oracle.decompress(bytes([2]) + R_REAL.to_bytes(32, "big"))
    assert r_point[0] == R_REAL and r_point[1] % 2 == 0
    q_point = oracle.decompress(oracle.TARGET_PUBKEY)
    assert oracle.compress(q_point) == oracle.TARGET_PUBKEY
    # Stream shapes.
    assert len(STREAM_BY_NAME["full_first"]) == 256
    assert len(STREAM_BY_NAME["armA_first"]) == 128
    assert len(STREAM_BY_NAME["armB_first"]) == 128
    assert len(STREAM_BY_NAME["full_allcp"]) > 256
    assert len(STREAM_BY_NAME["name_initial"]) == 256
    assert len(STREAM_BY_NAME["signed_bytes"]) > 32
    assert len(STREAM_BY_NAME["meta_a1z26"]) == 17
    return r_point, q_point


# --- Step 1: reversal-family order operations -----------------------
# Each name is a reading of "reversal" as an operation on a stream:
# whole reverse (inside-out spiral), reverse inside word-length
# blocks, reverse block order (word-order analogue), centre-out /
# outside-in (inside-out taken literally), even/odd deinterleave
# (arm separation; odd positions are arm A in the full stream).
def within_block(data, size):
    out = []
    for i in range(0, len(data), size):
        out.extend(reversed(data[i:i + size]))
    return bytes(out)


def block_order(data, size):
    blocks = [data[i:i + size] for i in range(0, len(data), size)]
    return b"".join(reversed(blocks))


def centre_out(data):
    mid = (len(data) - 1) // 2
    idx = [mid]
    step = 1
    while len(idx) < len(data):
        if mid - step >= 0:
            idx.append(mid - step)
        if len(idx) < len(data) and mid + step < len(data):
            idx.append(mid + step)
        step += 1
    assert sorted(idx) == list(range(len(data)))
    return bytes(data[i] for i in idx)


def outside_in(data):
    idx = []
    lo, hi = 0, len(data) - 1
    while lo <= hi:
        idx.append(lo)
        if hi != lo:
            idx.append(hi)
        lo += 1
        hi -= 1
    assert sorted(idx) == list(range(len(data)))
    return bytes(data[i] for i in idx)


STEP1 = (
    ("identity", lambda d: d),
    ("reverse", lambda d: d[::-1]),
    ("within6", lambda d: within_block(d, 6)),
    ("within8", lambda d: within_block(d, 8)),
    ("within3", lambda d: within_block(d, 3)),
    ("blocks6", lambda d: block_order(d, 6)),
    ("blocks8", lambda d: block_order(d, 8)),
    ("blocks3", lambda d: block_order(d, 3)),
    ("centre_out", centre_out),
    ("outside_in", outside_in),
    ("evens_odds", lambda d: d[0::2] + d[1::2]),
    ("odds_evens", lambda d: d[1::2] + d[0::2]),
)
STEP1_BY_NAME = dict(STEP1)


# --- Step 2: half / rot-family operations ---------------------------
# Readings of "rot-13(half?)": rotate positions by 13 either way,
# rotate by half the stream (half-turn / antipodal arm swap on the
# 256 stream, 64 on an arm), rotate by 128, shift byte values by
# 13 either way, xor 13, byte Atbash (255-b), alpha-only rot13.
def rotate(data, k):
    if not data:
        return data
    k %= len(data)
    return data[k:] + data[:k]


STEP2 = (
    ("identity", lambda d: d),
    ("rot_pos13", lambda d: rotate(d, 13)),
    ("rot_pos_minus13", lambda d: rotate(d, -13)),
    ("rot_half", lambda d: rotate(d, len(d) // 2)),
    ("rot128", lambda d: rotate(d, 128)),
    ("byte_add13", lambda d: bytes((b + 13) & 0xFF for b in d)),
    ("byte_sub13", lambda d: bytes((b - 13) & 0xFF for b in d)),
    ("byte_xor13", lambda d: bytes(b ^ 13 for b in d)),
    ("byte_atbash", lambda d: bytes(255 - b for b in d)),
    ("alpha_rot13", rot13_alpha),
)
STEP2_BY_NAME = dict(STEP2)

# Expected generated counts, exact by construction.
EXP_MAIN = len(STREAMS) * len(STEP1) * len(STEP2) * 2
EXP_CAESAR = 3 * 2 * 25 * 2
EXP_AFFINE = 312 * 2
EXP_PIPELINE = 2 * len(STEP1) * len(STEP2) * 1
EXP_MASK = 2 * 4 * 2 * 3 * 2
EXP_TOTAL = EXP_MAIN + EXP_CAESAR + EXP_AFFINE + EXP_PIPELINE + EXP_MASK


def windows(data):
    """First and last 32-byte windows; short streams tiled first."""
    if len(data) < 64:
        tiled = data
        while len(tiled) < 64:
            tiled = tiled + tiled
        data = tiled
    return (data[:32], data[-32:])


def main():
    t0 = time.time()
    r_point, q_point = anchors()
    print("anchor_ok=True phrase=17letters words=6-8-3 distinct=17 "
          "capitals=M@14,Z@17 missing=9 vowels=3")
    print("step1_ops=%d step2_ops=%d streams=%d"
          % (len(STEP1), len(STEP2), len(STREAMS)))

    candidates = {}
    generated_by_family = {}
    unique_by_family = {}
    zero_skipped = [0]

    def add(family, label, window):
        generated_by_family[family] = generated_by_family.get(family, 0) + 1
        scalar = int.from_bytes(window, "big") % N
        if scalar == 0:
            zero_skipped[0] += 1
            return
        if scalar not in candidates:
            candidates[scalar] = label
            unique_by_family[family] = unique_by_family.get(family, 0) + 1

    # Family main: every step1 x step2 pair on every stream,
    # first/last windows. Identity/identity is the control pair.
    for sname, stream in STREAMS:
        for rname, rop in STEP1:
            ordered = rop(stream)
            assert len(ordered) == len(stream)
            for hname, hop in STEP2:
                data = hop(ordered)
                for wi, window in enumerate(windows(data)):
                    add("main", "main:%s:%s:%s:w%d"
                        % (sname, rname, hname, wi), window)
    assert generated_by_family["main"] == EXP_MAIN

    # Family caesar: step 2 as an unknown Caesar byte shift, all
    # 25 amounts (13 included, deduplicated against main), paired
    # with identity/reverse step 1 on three streams.
    for sname in ("full_first", "armA_first", "signed_bytes"):
        stream = STREAM_BY_NAME[sname]
        for rname in ("identity", "reverse"):
            ordered = STEP1_BY_NAME[rname](stream)
            for shift in range(1, 26):
                data = bytes((b + shift) & 0xFF for b in ordered)
                for wi, window in enumerate(windows(data)):
                    add("caesar", "caesar:%s:%s:add%d:w%d"
                        % (sname, rname, shift, wi), window)
    assert generated_by_family["caesar"] == EXP_CAESAR

    # Family affine_index: all 312 affine maps on the 17 meta
    # letters (Caesar and Atbash are the a=1 / a=25 members),
    # values as 1-based transcription positions, first-codepoint
    # low bytes tiled to a window, forward and reversed. This is
    # the step reading of the cipher family, not a decoding.
    units = [a for a in range(26) if a % 2 == 1 and a % 13 != 0]
    assert len(units) == 12
    base_values = [ord(ch.lower()) - 97 for ch in LETTERS]
    for a in units:
        for b in range(26):
            positions = [(a * v + b) % 26 + 1 for v in base_values]
            stream = bytes(BY_POS[p][2][0] & 0xFF for p in positions)
            for wi, window in enumerate((windows(stream)[0],
                                         windows(stream[::-1])[0])):
                add("affine_index", "affine_index:a%d:b%d:w%d"
                    % (a, b, wi), window)
    assert generated_by_family["affine_index"] == EXP_AFFINE

    # Family pipeline: step pairs on the proven s-to-H objects
    # themselves (H body bytes; s bytes tiled), first window only.
    for sname, stream in (("h_body", H_BODY), ("s_bytes", bytes(S_BYTES))):
        for rname, rop in STEP1:
            ordered = rop(stream)
            for hname, hop in STEP2:
                add("pipeline", "pipeline:%s:%s:%s"
                    % (sname, rname, hname), windows(hop(ordered))[0])
    assert generated_by_family["pipeline"] == EXP_PIPELINE

    # Family mask: phrase surface patterns as repeating period-17
    # selection masks over the full/armA streams (capitals select
    # 2 of 17, lowercase 15, vowels 3, consonants 14), paired with
    # identity/reverse and identity/byte_add13/rot_half.
    masks = (
        ("capitals", [1 if ch.isupper() else 0 for ch in LETTERS]),
        ("lowercase", [1 if ch.islower() else 0 for ch in LETTERS]),
        ("vowels", [1 if ch.lower() in "aeiou" else 0 for ch in LETTERS]),
        ("consonants",
         [1 if ch.lower() not in "aeiou" else 0 for ch in LETTERS]),
    )
    assert [sum(m) for _n, m in masks] == [2, 15, 3, 14]
    for sname in ("full_first", "armA_first"):
        stream = STREAM_BY_NAME[sname]
        for mname, mask in masks:
            picked = bytes(stream[i] for i in range(len(stream))
                           if mask[i % 17])
            assert len(picked) > 0
            for rname in ("identity", "reverse"):
                ordered = STEP1_BY_NAME[rname](picked)
                for hname in ("identity", "byte_add13", "rot_half"):
                    data = STEP2_BY_NAME[hname](ordered)
                    for wi, window in enumerate(windows(data)):
                        add("mask", "mask:%s:%s:%s:%s:w%d"
                            % (sname, mname, rname, hname, wi), window)
    assert generated_by_family["mask"] == EXP_MASK

    total_generated = sum(generated_by_family.values())
    assert total_generated == EXP_TOTAL
    assert sum(unique_by_family.values()) == len(candidates)
    for family in ("main", "caesar", "affine_index", "pipeline", "mask"):
        print("family=%s generated=%d unique_first_seen=%d"
              % (family, generated_by_family[family],
                 unique_by_family.get(family, 0)))
    print("generated=%d unique=%d zero_skipped=%d"
          % (total_generated, len(candidates), zero_skipped[0]))

    hits = {"k": 0, "d": 0, "c": 0}
    for scalar, label in candidates.items():
        point = oracle.mul_jac(scalar)
        if point is not None and point[0] % N == R_REAL:
            hits["k"] += 1
            print("HIT family=%s role=k" % label)
        if point is not None and oracle.compress(point) == oracle.TARGET_PUBKEY:
            hits["d"] += 1
            print("HIT family=%s role=d" % label)
        c_point = oracle.mul_jac(scalar, r_point)
        if c_point is not None and c_point == q_point:
            hits["c"] += 1
            print("HIT family=%s role=c" % label)
    print("hits_k=%d hits_d=%d hits_c=%d hits=%d"
          % (hits["k"], hits["d"], hits["c"], sum(hits.values())))
    print("elapsed=%.1fs" % (time.time() - t0))
    return 0


if __name__ == "__main__":
    sys.exit(main())
