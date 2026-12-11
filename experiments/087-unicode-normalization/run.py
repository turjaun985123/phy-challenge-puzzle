#!/usr/bin/env python3
"""Seat 087 Unicode normalization-form streams (Batch 09).

Hypothesis: the author's "precise normalization" is literal Unicode
normalization. Per-row NFC/NFD/NFKC/NFKD forms (unicodedata) of the
glyph strings reconstructed from seat 002 codepoints_hex are read as
low-byte / UTF-8 / UTF-16LE / UTF-16BE streams over full, arm and
reversed orders, plus delta-vs-original streams, whole-string
normalization, and sel9 exact forms. The changed-row census per form
is printed FIRST: if almost no row changes form, the census itself
closes the lane cheaply, but the counted candidate set still runs
(stream-byte dedup then collapses the duplicate forms).

Why not already dead: seats 005/035 stripped tones, gender signs and
modifiers -- equivalence collapsing, not Unicode normalization.
Seat 017 read raw RGI UTF-8/16/32 streams. No seat has read the
normalization forms, which are a distinct dataset in principle.

Version dependence, stated honestly: normalization tables come from
the running interpreter. CI pins Python 3.12; this script prints
sys.version and unicodedata.unidata_version at runtime and asserts
NEITHER, and asserts no exact changed-row count. Codepoints newer
than the interpreter's Unicode version (the transcription contains
possible Emoji 17 codepoints, seats 017/061) are unassigned there
and normalize to themselves, so a near-zero census under an old
Unicode version does not prove the author saw identity forms.
Counts below are printed from data read at runtime, not asserted,
except stream counts and internal accounting identities, which hold
by construction.

Every unique candidate: one mul_jac, checked as k (x mod n == r,
z-free) and as d (compress == target). A hit prints HIT + family +
construction label only, never the scalar, never a WIF.
Deterministic, pure stdlib, exit 0 on a clean negative. No local
execution was performed (CI-only law).
"""
import csv
import os
import sys
import time
import unicodedata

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
FORMS = ("NFC", "NFD", "NFKC", "NFKD")


def load_rows():
    path = os.path.join(ROOT, "experiments",
                        "002-emoji-transcription", "transcription.csv")
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            cps = [int(tok, 16) for tok in row["codepoints_hex"].split()]
            assert cps, "empty codepoints row"
            for cp in cps:
                assert 0 <= cp <= 0x10FFFF
                assert not 0xD800 <= cp <= 0xDFFF, "surrogate in csv"
            rows.append((int(row["index"]), row["arm"].strip(), cps))
    rows.sort(key=lambda r: r[0])
    assert len(rows) == 256
    assert [r[0] for r in rows] == list(range(1, 257))
    return rows


ROWS = load_rows()
BY_POS = dict((r[0], r) for r in ROWS)
ARM_A = [r for r in ROWS if r[1] == "A"]
ARM_B = [r for r in ROWS if r[1] == "B"]
GLYPH = dict((r[0], "".join(chr(cp) for cp in r[2])) for r in ROWS)
# NORM[form][pos] = normalized glyph string for that row.
NORM = dict(
    (form, dict((r[0], unicodedata.normalize(form, GLYPH[r[0]]))
                for r in ROWS))
    for form in FORMS)

ORDERS = (
    ("full", [r[0] for r in ROWS]),
    ("rev_full", [r[0] for r in reversed(ROWS)]),
    ("armA", [r[0] for r in ARM_A]),
    ("armB", [r[0] for r in ARM_B]),
    ("rev_armA", [r[0] for r in reversed(ARM_A)]),
    ("rev_armB", [r[0] for r in reversed(ARM_B)]),
)


def cps_of(text):
    return [ord(ch) for ch in text]


def low_bytes_of_texts(texts):
    return bytes(ord(ch) & 0xFF for text in texts for ch in text)


def on_curve_body(body):
    if len(body) != 32:
        return False
    x = int.from_bytes(body, "big")
    if x >= P:
        return False
    y2 = (pow(x, 3, P) + 7) % P
    y = pow(y2, (P + 1) // 4, P)
    return (y * y) % P == y2


def synthetic_controls():
    # Labelled synthetic, not puzzle data: proves the normalize calls
    # do what the labels claim on any supported Unicode version.
    decomposed = "e\u0301"
    composed = "\u00e9"
    assert unicodedata.normalize("NFC", decomposed) == composed
    assert unicodedata.normalize("NFD", composed) == decomposed
    assert unicodedata.normalize("NFKC", "\ufb01") == "fi"
    assert unicodedata.normalize("NFKD", "\ufb01") == "fi"
    assert unicodedata.normalize("NFC", "\ufb01") == "\ufb01"
    # Properties that hold for every row/form by the definition of
    # normalization, independent of Unicode version: idempotence,
    # is_normalized of the output, and canonical/compatibility
    # recomposition roundtrips.
    for form in FORMS:
        for pos in range(1, 257):
            out = NORM[form][pos]
            assert unicodedata.normalize(form, out) == out
            assert unicodedata.is_normalized(form, out)
    for pos in range(1, 257):
        glyph = GLYPH[pos]
        assert unicodedata.normalize(
            "NFC", unicodedata.normalize("NFD", glyph)) == \
            unicodedata.normalize("NFC", glyph)
        assert unicodedata.normalize(
            "NFKC", unicodedata.normalize("NFKD", glyph)) == \
            unicodedata.normalize("NFKC", glyph)


def census():
    """Changed-row census per form. Printed first; nothing asserted
    about the counts -- they are whatever this interpreter's Unicode
    tables do to this transcription."""
    print("python_version=%s" % sys.version.split()[0])
    print("unicodedata_version=%s" % unicodedata.unidata_version)
    orig_concat = "".join(GLYPH[r[0]] for r in ROWS)
    orig_distinct = len(set(GLYPH[r[0]] for r in ROWS))
    orig_cp_total = sum(len(r[2]) for r in ROWS)
    print("census rows=256 distinct_orig=%d cp_total_orig=%d"
          % (orig_distinct, orig_cp_total))
    for form in FORMS:
        changed = [r[0] for r in ROWS if NORM[form][r[0]] != GLYPH[r[0]]]
        changed_a = [p for p in changed if BY_POS[p][1] == "A"]
        changed_b = [p for p in changed if BY_POS[p][1] == "B"]
        changed_sel = [p for p in changed if p in SEL]
        len_changed = [r[0] for r in ROWS
                       if len(NORM[form][r[0]]) != len(GLYPH[r[0]])]
        cp_total = sum(len(NORM[form][r[0]]) for r in ROWS)
        distinct = len(set(NORM[form][r[0]] for r in ROWS))
        already = sum(1 for r in ROWS
                      if unicodedata.is_normalized(form, GLYPH[r[0]]))
        pairs = set((GLYPH[p], NORM[form][p]) for p in changed)
        per_row_concat = "".join(NORM[form][r[0]] for r in ROWS)
        whole = unicodedata.normalize(form, orig_concat)
        sel_low = low_bytes_of_texts([NORM[form][p] for p in SEL])
        shown = ",".join(str(p) for p in changed[:32])
        print("census form=%s changed_rows=%d changed_armA=%d "
              "changed_armB=%d changed_sel9=%d len_changed_rows=%d "
              "cp_total=%d distinct=%d already_normalized_rows=%d "
              "distinct_change_pairs=%d whole_eq_per_row=%s "
              "whole_changed_vs_orig=%s sel9_low_len=%d "
              "sel9_low_eq_H=%s sel9_low_on_curve=%s "
              "changed_positions_first32=%s"
              % (form, len(changed), len(changed_a), len(changed_b),
                 len(changed_sel), len(len_changed), cp_total, distinct,
                 already, len(pairs), whole == per_row_concat,
                 whole != orig_concat, len(sel_low),
                 sel_low == H_BODY, on_curve_body(sel_low), shown))
        if changed_sel:
            print("census form=%s changed_sel9_positions=%s"
                  % (form, ",".join(str(p) for p in changed_sel)))


def anchors():
    assert HEADER == 39
    assert all(b % 2 == 1 for b in S_BYTES), "s bytes all odd"
    assert len(set(S_BYTES)) == 9
    assert SEL == [11, 41, 43, 91, 137, 161, 171, 177, 217]
    orig_sel_low = bytes(cp & 0xFF for p in SEL for cp in BY_POS[p][2])
    assert orig_sel_low == H_BODY
    assert on_curve_body(H_BODY), "H on curve"
    assert len(ARM_A) == 128 and len(ARM_B) == 128
    assert all(BY_POS[p][1] == "A" for p in SEL), "sel9 all arm A"
    assert [len(positions) for _name, positions in ORDERS] == \
        [256, 256, 128, 128, 128, 128]
    assert oracle.compress(oracle.mul_jac(1)) == bytes.fromhex(
        "0279be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798")
    assert oracle.mul_jac(1)[0] % N != R_REAL
    print("anchor_ok=True sel=%s" % ",".join(str(p) for p in SEL))


STATS = {}
SEEN = set()
HITS = 0
MULS = 0
STREAMS = {}  # family -> [total, unique_bytes, skipped_duplicate]
SEEN_STREAMS = dict()


def check(family, label, value):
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
        print("HIT family=%s label=%s as_k=%s as_d=%s"
              % (family, label, is_k, is_d))
    STATS[family] = (gen, uniq, hits)


def submit_stream(family, label, stream, exact_only=False):
    """Dedup identical stream bytes within a family (the cheap
    closure when forms are identity), then generate candidates:
    stride-32 windows plus exact forms (first/last/centre 32 and
    whole-stream integer), each read BE and LE. exact_only streams
    (sel9) generate first-32 and whole-stream, BE and LE."""
    total, unique, skipped = STREAMS.get(family, (0, 0, 0))
    total += 1
    seen = SEEN_STREAMS.setdefault(family, set())
    if stream in seen:
        STREAMS[family] = (total, unique, skipped + 1)
        return
    seen.add(stream)
    STREAMS[family] = (total, unique + 1, skipped)
    if exact_only:
        if len(stream) >= 32:
            body = stream[:32]
            check(family, label + "/first32/be",
                  int.from_bytes(body, "big"))
            check(family, label + "/first32/le",
                  int.from_bytes(body, "little"))
        check(family, label + "/whole/be", int.from_bytes(stream, "big"))
        check(family, label + "/whole/le",
              int.from_bytes(stream, "little"))
        return
    if len(stream) >= 32:
        offsets = list(range(0, len(stream) - 31, 32))
        if offsets[-1] != len(stream) - 32:
            offsets.append(len(stream) - 32)
        for offset in offsets:
            body = stream[offset:offset + 32]
            assert len(body) == 32
            check(family, "%s/win%d/be" % (label, offset),
                  int.from_bytes(body, "big"))
            check(family, "%s/win%d/le" % (label, offset),
                  int.from_bytes(body, "little"))
        centre = (len(stream) - 32) // 2
        for name, body in (("first32", stream[:32]),
                           ("last32", stream[-32:]),
                           ("centre32", stream[centre:centre + 32])):
            check(family, label + "/" + name + "/be",
                  int.from_bytes(body, "big"))
            check(family, label + "/" + name + "/le",
                  int.from_bytes(body, "little"))
    if stream:
        check(family, label + "/whole/be", int.from_bytes(stream, "big"))
        check(family, label + "/whole/le",
              int.from_bytes(stream, "little"))


def encodings(text):
    return (
        ("low", low_bytes_of_texts([text])),
        ("utf8", text.encode("utf-8")),
        ("utf16le", text.encode("utf-16-le")),
        ("utf16be", text.encode("utf-16-be")),
    )


def family_norm_streams():
    # 4 forms x 6 orders x 4 encodings = 96 streams by construction.
    for form in FORMS:
        for order_name, positions in ORDERS:
            text = "".join(NORM[form][p] for p in positions)
            for enc_name, stream in encodings(text):
                submit_stream("norm_stream",
                              "%s/%s/%s" % (form, order_name, enc_name),
                              stream)
    assert STREAMS["norm_stream"][0] == 96


def delta_streams(form, positions):
    """Two delta-vs-original byte streams over one order:
    aligned codepoint subtraction (zero-padded to the longer row)
    and a per-row summary (changed flag, length delta, codepoint
    sum delta). Identity forms give all-zero streams, whose window
    and whole values are 0 and are skipped by check()."""
    sub = []
    summary = []
    for pos in positions:
        orig = BY_POS[pos][2]
        norm = cps_of(NORM[form][pos])
        width = max(len(orig), len(norm))
        for i in range(width):
            o = orig[i] if i < len(orig) else 0
            v = norm[i] if i < len(norm) else 0
            sub.append((v - o) & 0xFF)
        summary.append(1 if NORM[form][pos] != GLYPH[pos] else 0)
        summary.append((len(norm) - len(orig)) & 0xFF)
        summary.append((sum(norm) - sum(orig)) & 0xFF)
    return (("cp_sub", bytes(sub)), ("row_summary", bytes(summary)))


def family_delta_streams():
    # 4 forms x 6 orders x 2 delta types = 48 streams.
    for form in FORMS:
        for order_name, positions in ORDERS:
            for delta_name, stream in delta_streams(form, positions):
                submit_stream("delta_stream",
                              "%s/%s/%s" % (form, order_name, delta_name),
                              stream)
    assert STREAMS["delta_stream"][0] == 48


def family_whole_string():
    # Normalizing the concatenated full-order string as one string
    # can differ from per-row normalization at row boundaries
    # (combining-mark reordering). Low-byte and UTF-8 only.
    # 4 forms x 2 encodings = 8 streams.
    orig_concat = "".join(GLYPH[r[0]] for r in ROWS)
    for form in FORMS:
        whole = unicodedata.normalize(form, orig_concat)
        for enc_name, stream in encodings(whole)[:2]:
            submit_stream("whole_string",
                          "%s/full/%s" % (form, enc_name), stream)
    assert STREAMS["whole_string"][0] == 8


def family_sel9_exact():
    # 4 forms x 3 sel9 orders x 4 encodings = 48 exact-only streams.
    sel_orders = (("sel_asc", SEL),
                  ("sel_s_order", S_BYTES),
                  ("sel_desc", list(reversed(SEL))))
    for form in FORMS:
        for order_name, positions in sel_orders:
            text = "".join(NORM[form][p] for p in positions)
            for enc_name, stream in encodings(text):
                submit_stream("sel9_exact",
                              "%s/%s/%s" % (form, order_name, enc_name),
                              stream, exact_only=True)
    assert STREAMS["sel9_exact"][0] == 48


def main():
    started = time.time()
    synthetic_controls()
    census()
    anchors()
    family_norm_streams()
    family_delta_streams()
    family_whole_string()
    family_sel9_exact()
    total_gen = 0
    total_uniq = 0
    for family in sorted(STATS):
        gen, uniq, hits = STATS[family]
        total_gen += gen
        total_uniq += uniq
        streams = STREAMS[family]
        print("family=%s streams=%d streams_unique=%d "
              "streams_skipped_dup=%d generated=%d unique=%d hits=%d"
              % (family, streams[0], streams[1], streams[2],
                 gen, uniq, hits))
    assert sum(STREAMS[f][0] for f in STREAMS) == 200
    assert MULS == total_uniq
    assert total_uniq <= total_gen
    print("total_streams=200 total_generated=%d total_unique=%d "
          "oracle_muls=%d hits=%d elapsed=%.2fs"
          % (total_gen, total_uniq, MULS, HITS, time.time() - started))
    if HITS:
        print("HIT")
    else:
        print("hits=0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
