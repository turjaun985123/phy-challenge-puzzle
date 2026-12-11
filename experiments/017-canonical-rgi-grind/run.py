#!/usr/bin/env python3
"""Seat 017: canonical RGI byte-stream grind (Batch 02).

Hypothesis: the hidden scalar (nonce k, or private key d) is a direct
32-byte window / rotation, or the whole-stream integer, of the emoji
spiral encoded as true Unicode bytes. Seat 009 reconstructed sequences
approximately from glyph notation; this seat instead takes the exact
codepoints_hex column of experiments/002-emoji-transcription/
transcription.csv, validates each row against RGI structural grammar
(UTS #51 shapes: ZWJ components, VS16 placement, skin-tone modifier
placement), flags non-RGI-shaped rows, and grinds both the
as-transcribed stream and a VS16-repaired canonical stream.

Encodings (full encodings only; codepoint low byte is seat 013's lane
and is deliberately not repeated): UTF-8, UTF-16LE, UTF-16BE,
UTF-32LE, UTF-32BE, codepoint as 3-byte big-endian, codepoint as
3-byte little-endian. Orders: in-out A,B; reversed; arm A; arm B;
A-then-B; B-then-A; pairwise B,A swap; reversed arms A-then-B; plus
the 9 s-byte-selected rows (seat 003, proven 1-based positions) in
draw-ascending, s-byte, and draw-descending order.

Candidates per stream: 32-byte wrap-around windows (a window at
offset o of the cyclic stream is exactly the head of the stream
rotated by o) at offsets {0, 32, centre, end} plus the 9 s-byte
values, each read big- and little-endian, plus the whole stream as a
big- and little-endian integer mod n. One Jacobian mul per unique
candidate serves both roles: d-hit iff compress(x*G) equals the
target pubkey (equivalent to oracle.is_hit, which is exercised on
the control), k-hit iff x(k*G) mod n == r (z-free, independent of
the open signed-text layout). A hit prints HIT + role + construction
label only, never the value. Pure stdlib, deterministic, no network.
"""
import csv
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
import oracle  # noqa: E402

ZWJ = 0x200D
VS16 = 0xFE0F
MODIFIERS = set(range(0x1F3FB, 0x1F400))
GENDER_SIGNS = {0x2640, 0x2642}
FACING_RIGHT = 0x27A1
HAIR_COMPONENTS = set(range(0x1F9B0, 0x1F9B4))
# Bases with text presentation by default whose RGI sequence carries
# VS16 when no skin-tone modifier follows (modifier sequences drop
# the VS16). Restricted to bases plausible in this transcription.
VS16_REQUIRED = {
    0x261D, 0x2620, 0x2639, 0x2695, 0x2696, 0x26A0, 0x26F9, 0x2708,
    0x270C, 0x270D, 0x2764, 0x27A1, 0x1F3CB, 0x1F3CC, 0x1F575,
    0x1F3F3,
}
GENERATOR_COMPRESSED = bytes.fromhex(
    "0279be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798")


def validate_row(cps):
    """Structural RGI grammar check. Returns list of flag reasons.

    Each ZWJ-separated component must have shape BASE [MODIFIER]
    [VS16], with gender signs and the facing-right arrow requiring
    VS16 and forbidding a modifier, hair components standing alone,
    VS16-required bases carrying VS16 exactly when unmodified, and
    no VS16 anywhere else. This validates sequence shape; membership
    of a specific base+modifier pairing in emoji-sequences.txt cannot
    be certified from stdlib data alone and is not claimed.
    """
    reasons = []
    if not cps:
        return ["empty-sequence"]
    for cp in cps:
        if cp > 0x10FFFF or 0xD800 <= cp <= 0xDFFF:
            reasons.append("non-scalar-codepoint")
    if cps[0] == ZWJ or cps[-1] == ZWJ:
        reasons.append("zwj-at-edge")
    components = [[]]
    for cp in cps:
        if cp == ZWJ:
            components.append([])
        else:
            components[-1].append(cp)
    for comp in components:
        if not comp:
            reasons.append("empty-zwj-component")
            continue
        base = comp[0]
        rest = comp[1:]
        if base in MODIFIERS or base == VS16:
            reasons.append("component-starts-with-modifier-or-vs16")
            continue
        has_modifier = bool(rest) and rest[0] in MODIFIERS
        if has_modifier:
            rest = rest[1:]
        has_vs16 = bool(rest) and rest[0] == VS16
        if has_vs16:
            rest = rest[1:]
        if rest:
            reasons.append("trailing-codepoints-in-component")
        if base in GENDER_SIGNS or base == FACING_RIGHT:
            if has_modifier:
                reasons.append("modifier-on-gender-or-arrow")
            if not has_vs16:
                reasons.append("gender-or-arrow-missing-vs16")
        elif base in HAIR_COMPONENTS:
            if has_modifier or has_vs16:
                reasons.append("hair-component-not-alone")
        elif base in VS16_REQUIRED:
            if has_modifier and has_vs16:
                reasons.append("vs16-after-modifier")
            if not has_modifier and not has_vs16:
                reasons.append("missing-vs16")
        elif has_vs16:
            reasons.append("unexpected-vs16")
    return reasons


def repair_row(cps):
    """Canonical repair: insert VS16 after an unmodified VS16-required
    base, drop VS16 sitting after a modifier. Nothing else changes."""
    out = []
    for i, cp in enumerate(cps):
        if cp == VS16 and i > 0 and cps[i - 1] in MODIFIERS:
            continue
        out.append(cp)
        if cp in VS16_REQUIRED:
            nxt = cps[i + 1] if i + 1 < len(cps) else None
            if nxt not in MODIFIERS and nxt != VS16:
                out.append(VS16)
    return out


def load_rows():
    path = os.path.join(HERE, "..", "002-emoji-transcription",
                        "transcription.csv")
    rows = []
    with open(path, newline="", encoding="utf-8") as handle:
        for record in csv.DictReader(handle):
            cps = [int(tok, 16)
                   for tok in record["codepoints_hex"].split()]
            rows.append({
                "index": int(record["index"]),
                "arm": record["arm"].strip(),
                "cps": cps,
                "repaired": repair_row(cps),
                "skin_tone": record["skin_tone"].strip(),
                "confidence": record["confidence"].strip(),
                "notes": record["notes"].strip(),
            })
    return rows


def encodings(cps):
    text = "".join(chr(cp) for cp in cps)
    return [
        ("utf8", text.encode("utf-8")),
        ("utf16le", text.encode("utf-16-le")),
        ("utf16be", text.encode("utf-16-be")),
        ("utf32le", text.encode("utf-32-le")),
        ("utf32be", text.encode("utf-32-be")),
        ("cp3be", b"".join(cp.to_bytes(3, "big") for cp in cps)),
        ("cp3le", b"".join(cp.to_bytes(3, "little") for cp in cps)),
    ]


def main():
    rows = load_rows()
    assert len(rows) == 256, len(rows)
    assert [r["index"] for r in rows] == list(range(1, 257))
    arm_a = [r for r in rows if r["arm"] == "A"]
    arm_b = [r for r in rows if r["arm"] == "B"]
    assert len(arm_a) == 128 and len(arm_b) == 128
    arm_mismatch = sum(
        1 for r in rows
        if r["arm"] != ("A" if r["index"] % 2 == 1 else "B"))

    flagged = []
    suspect = []
    tone_mismatch = []
    repairs = 0
    for row in rows:
        reasons = validate_row(row["cps"])
        if reasons:
            flagged.append((row["index"], ",".join(sorted(set(reasons)))))
        if row["confidence"] != "high" or "unverified" in row["notes"]:
            suspect.append(row["index"])
        if row["repaired"] != row["cps"]:
            repairs += 1
        tones = [t for t in row["skin_tone"].split("+")
                 if t not in ("default", "none", "")]
        modifiers = sum(1 for cp in row["cps"] if cp in MODIFIERS)
        if len(tones) != modifiers:
            tone_mismatch.append(row["index"])
    print(f"rows=256 armA=128 armB=128 arm_mismatch={arm_mismatch}")
    print(f"non_rgi_shaped={len(flagged)} flagged={flagged}")
    print(f"suspect_rows={len(suspect)} suspect={suspect}")
    print(f"tone_mismatch={len(tone_mismatch)} rows={tone_mismatch}")
    print(f"vs16_repairs={repairs}")

    header, r_value, s_value = oracle.decode_signature()
    s_bytes = s_value.to_bytes(32, "big")[-9:]
    assert s_bytes == bytes.fromhex("5b890b292ba1abd9b1"), s_bytes.hex()
    print(f"header={header} s_bytes={s_bytes.hex()}")

    pairswap = []
    for i in range(0, 256, 2):
        pairswap.extend([rows[i + 1], rows[i]])
    s_positions = list(s_bytes)
    orders = [
        ("inout_AB", rows),
        ("outin_rev", rows[::-1]),
        ("armA", arm_a),
        ("armB", arm_b),
        ("A_then_B", arm_a + arm_b),
        ("B_then_A", arm_b + arm_a),
        ("pairswap_BA", pairswap),
        ("arms_rev_A_B", arm_a[::-1] + arm_b[::-1]),
        ("s9_draw_asc", [rows[p - 1] for p in sorted(s_positions)]),
        ("s9_s_order", [rows[p - 1] for p in s_positions]),
        ("s9_draw_desc",
         [rows[p - 1] for p in sorted(s_positions, reverse=True)]),
    ]

    candidates = {}
    generated = 0
    streams = 0
    streams_skipped_identical = 0
    stream_lengths = []
    for order_name, order_rows in orders:
        for variant in ("asis", "vs16_repaired"):
            key = "cps" if variant == "asis" else "repaired"
            flat = [cp for row in order_rows for cp in row[key]]
            if variant == "vs16_repaired":
                plain = [cp for row in order_rows for cp in row["cps"]]
                if flat == plain:
                    streams_skipped_identical += 7
                    continue
            for enc_name, stream in encodings(flat):
                streams += 1
                stream_lengths.append(len(stream))
                label_base = order_name + "|" + variant + "|" + enc_name
                length = len(stream)
                offsets = sorted({0, 32, length // 2 - 16, length - 32}
                                 | set(s_bytes))
                windows = []
                for offset in offsets:
                    window = bytes(stream[(offset + i) % length]
                                   for i in range(32))
                    windows.append((offset, window))
                for offset, window in windows:
                    for endian in ("big", "little"):
                        generated += 1
                        value = int.from_bytes(window, endian) % oracle.N
                        label = label_base + "|win" + str(offset) + "|" + endian
                        if value and value not in candidates:
                            candidates[value] = label
                for endian in ("big", "little"):
                    generated += 1
                    value = int.from_bytes(stream, endian) % oracle.N
                    label = label_base + "|whole|" + endian
                    if value and value not in candidates:
                        candidates[value] = label
    print(f"streams={streams} skipped_identical={streams_skipped_identical}")
    print(f"stream_len_min={min(stream_lengths)} "
          f"stream_len_max={max(stream_lengths)}")
    print(f"generated={generated} unique={len(candidates)}")
    # Expected generated <= 3528 (126 streams: armB and the three s9
    # orders have no VS16 repair, so their repaired streams are
    # skipped as identical); hard cap allows every repaired stream
    # to differ, 154 streams x 28 candidates.
    assert generated <= 4312, generated
    assert len(candidates) + 1 <= 4313

    control = oracle.mul_jac(1)
    control_ok = (oracle.compress(control) == GENERATOR_COMPRESSED
                  and not oracle.is_hit(1)
                  and control[0] % oracle.N != r_value)
    print(f"control_ok={control_ok}")
    assert control_ok

    hits_d = 0
    hits_k = 0
    muls = 1
    for value in sorted(candidates):
        point = oracle.mul_jac(value)
        muls += 1
        if point is None:
            continue
        if oracle.compress(point) == oracle.TARGET_PUBKEY:
            hits_d += 1
            print("HIT role=d label=" + candidates[value])
        if point[0] % oracle.N == r_value:
            hits_k += 1
            print("HIT role=k label=" + candidates[value])
    print(f"oracle_muls={muls} hits_d={hits_d} hits_k={hits_k} "
          f"hits={hits_d + hits_k}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
