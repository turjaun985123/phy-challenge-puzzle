#!/usr/bin/env python3
"""Seat 003: 9 s-bytes as emoji indices; reproduce/refute the claimed
inside-out point 031dffd7...0d080f (NotATether claim, UNCONFIRMED).

Transcription source: embedded below, fetched by this seat from
https://bitcointalk.org/index.php?topic=5584952.20
(SecretAdmirere post, 2026-08-22, draw order "1 - in-out A,B",
position/draw_order/side/glyph/name). CI uses the EMBEDDED sequence so
results are deterministic regardless of seat 002. If
../002-emoji-transcription/transcription.csv exists at run time it is
read tolerantly (glyph column by header name) and only reported
(row count / agreement with embedded), never used for variant counts.

Laws: pure stdlib, no network, deterministic. A scalar hit prints HIT
and a count only, never the value.
"""
import csv
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "tools"))
import oracle  # noqa: E402

S_BYTES = bytes.fromhex("5b890b292ba1abd9b1")
CLAIMED = bytes.fromhex(
    "031dffd7ff0d400f0afcc3fdcefc0d400f0da10f3a390f77ff0d400f68fe0d080f")
TARGET = oracle.TARGET_PUBKEY

# Embedded transcription: glyph codes, positions 1..256, order "1 - in-out A,B".
# Notation (SecretAdmirere): uXXXX base; _ = ZWJ component; .N skin tone
# (0 none, 1..5); .W/.M gender sign; .uXXXX extra ZWJ component (e.g.
# .u27A1 facing right); + joins two-person parts; .L/.R left/right marker.
GLYPHS = [
    # 1-8
    "u1F443.0", "u1F468_u2696.2", "u1F645.2.W", "u1F9D1_u1F692.1",
    "u1F646.1.M", "u1F468_u1F9AF.1", "u1F646.4.W", "u1F64B.4",
    # 9-16
    "u1F9D1.u1F430.2.L+u1F9D1.u1F430.5.R", "u1F3CB.3.W", "u261D.5",
    "u1F6B5.1", "u1F468_u1F9B2.4", "u1F6B6.5.W.u27A1", "u1F475.0",
    "u1F478.1",
    # 17-24
    "u1F469_u2696.2", "u1F448.1", "u1F44B.4", "u1F487.2.W", "u1F9B6.4",
    "u1F9D1_u1F9B0.5", "u1F468_u2695.4", "u1F9DB.0",
    # 25-32
    "u1F64E.0.M", "u1F64E.4", "u1F469_u1F527.0", "u1F4A4", "u1F595.0",
    "u26F9.1.W", "u1F6B6.3.M.u27A1", "u1F926.2.W",
    # 33-40
    "u1F64D.0.M", "u1F44D.2", "u1F9CF.4.M", "u1F9D1_u1F3EB.5",
    "u1F9D1_u1F4BB.4", "u2753", "u1F469_u1F4BC.5", "u1F9D1_u2695.2",
    # 41-48
    "u1F9D7.5.W", "u1F469_u1F692.0", "u270A.2", "u1F9D1_u1F9BD.5",
    "u1F9DD.3.M", "u1F487.0.M", "u1FAF5.3", "u1F511",
    # 49-56
    "u1F937.3", "u1F609", "u1F575.5.W",
    "u1F468.u1F430.5.L+u1F468.u1F430.4.R", "u1F385.1", "u1F918.0",
    "u1F470.1.W", "u1F645.4.M",
    # 57-64
    "u1F926.4", "u1F6B6.3.u27A1", "u1F471.2.W", "u1F9D6.0.M",
    "u1F469_u1F9AF.1.u27A1", "u1F934.3", "u1F3CB.4", "u1F90C.4",
    # 65-72
    "u1F468_u1F680.0", "u1F619", "u1F469_u1F373.4", "u1F468_u1F3EB.2",
    "u270C.5", "u1F469_u1F52C.2", "u1F596.4", "u1F468_u1F3A8.2",
    # 73-80
    "u1F487.0", "u1F44C.4", "u1F6A3.1", "u1F9B8.2", "u1F9DC.4.W",
    "u26F9.2", "u1FAC3.1", "u1F468_u1F33E.4",
    # 81-88
    "u1FAE1", "u1F9D6.1", "u1F930.2", "u1FAF3.0", "u1F6A3.2.W",
    "u1F9D1_u1F393.4", "u1F468_u1F9B3.1", "u1F9DE.W",
    # 89-96
    "u1F46E.3", "u26A0", "u1F3C3.3", "u1F62A", "u1F469_u1F9BD.3.u27A1",
    "u1F471.5.M", "u2764_u1FA79", "u1F9E9",
    # 97-104
    "u1F469_u1F393.2", "u1F931.2", "u1F3CC.2", "u1F477.5.M", "u1F9DE",
    "u1F933.2", "u1F9CD.2", "u1F647.3",
    # 105-112
    "u1F9D2.5", "u1F469_u2695.1", "u1F470.4.M", "u1F473.0", "u1F6A3.0.M",
    "u1F6B4.1.W", "u1F469_u1F9BC.4.u27A1", "u1F486.0.W",
    # 113-120
    "u1F647.3.W", "u1F468_u1F37C.2", "u1F632", "u1F91E.5", "u1F3CA.3.W",
    "u1F9DD.4", "u1F91C.1", "u1F468_u1F52C.4",
    # 121-128
    "u1F483.5", "u1F92E", "u1F47F", "u1F62F", "u1F64C.5",
    "u1F9D1_u1F9BD.1.u27A1", "u1F9D4.5", "u1F932.1",
    # 129-136
    "u1F3CB.0.M", "u1F9B9.4.W", "u1F6B6.4.W", "u1F3C3.1.u27A1",
    "u1F9CE.0.M.u27A1", "u1F9DC.4", "u1F3CC.1.M", "u1F469_u1F3A4.0",
    # 137-144
    "u1F9CE.2.W.u27A1", "u1F64B.2.W", "u1F486.3.M", "u1F9D1_u1F4BC.5",
    "u270D.0", "u1F9D9.0.M", "u1F473.0.W", "u1F628",
    # 145-152
    "u1F446.5", "u1F4AA.1", "u1FAF2.1", "u1F575.1", "u1F90F.1",
    "u1F469_u1F9B3.3", "u1F6B6.2.M", "u1F469_u1F37C.2",
    # 153-160
    "u1F469_u1F3ED.5", "u1F47C.0", "u1F61E", "u1F471.4", "u1F642",
    "u1F469_u1F9BC.5", "u1F469.4", "u1F442.5",
    # 161-168
    "u1F63A", "u1F4A1", "u1F9D1_u1F3A4.1", "u1F935.4.M",
    "u1F3C3.5.M.u27A1", "u1F482.2.W", "u1F3CC.5.W", "u1FA99",
    # 169-176
    "u1FAC4.2", "u1F469_u1F33E.1", "u2639", "u1F9B5.0", "u1F9D1_u1F527.1",
    "u1F64D.2.W", "u1F9BB.4", "u1F468_u1F9AF.1.u27A1",
    # 177-184
    "u1F477.5.W", "u1FAE8", "u1F91F.1", "u1FAF4.5", "u1F9DE.M",
    "u1F64F.1", "u1F937.1.M", "u1F9D1_u2696.4",
    # 185-192
    "u1FAF8.0", "u1F9D1_u1F9B1.1", "u1F574.5", "u1F466.4", "u2764",
    "u1F9CF.4", "u2620", "u1F645.2",
    # 193-200
    "u1F919.3", "u1F497", "u1F468_u1F9BC.1.u27A1", "u1F9D1_u1FA70.1",
    "u1F9D1.4", "u1F9D1_u1F373.1", "u1F469_u1F9B1.2", "u1F3CA.3.M",
    # 201-208
    "u1F9D9.5", "u1FAF7.4", "u1F6B4.1", "u1F590.4", "u1F3CA.3",
    "u1F482.1.M", "u1F468_u1F3A4.0", "u1FAF6.2",
    # 209-216
    "u1F9B9.2.M", "u1F513", "u1F472.3", "u1F974", "u1F449.2", "u1F9DF.W",
    "u1F469_u2708.5", "u1FAF1.5",
    # 217-224
    "u1F468_u2708.4", "u1F620", "u1F64B.5.M", "u1F9EE", "u1F639",
    "u1F575.4.M", "u1F614", "u1F608",
    # 225-232
    "u1F9CE.5.M", "u1F5A4", "u1F64D.2", "u1F9DB.1.M", "u1F481.0",
    "u1F9B8.0.M", "u1F9D1_u1F33E.0", "u1FAEA",
    # 233-240
    "u1F4AD", "u1F926.3.M", "u1FAF1.4.L+u1FAF2.3.R", "u1F477.4",
    "u1F979", "u1F64A", "u1F468_u1F373.4", "u1F3C3.2.W.u27A1",
    # 241-248
    "u1F485.0", "u1F9D7.3.M", "u1F441", 
    "u1F469.u1F430.2.L+u1F469.u1F430.3.R", "u1F935.0", "u1F6B6.5",
    "u1F64E.1.W", "u1FAC5.5",
    # 249-256
    "u1F928", "u1F49D", "u1F977.2", "u1F9DD.3.W", "u1F91B.0",
    "u1F9CD.3.W", "u1F468_u1F527.5", "u1F44F.0",
]

ZWJ = 0x200D
VS16 = 0xFE0F
SKIN = {1: 0x1F3FB, 2: 0x1F3FC, 3: 0x1F3FD, 4: 0x1F3FE, 5: 0x1F3FF}
# Bases that canonically carry VS16 when standing alone in these sequences.
VS_BASES = {0x2639, 0x2764, 0x2620, 0x26A0, 0x26F9, 0x1F441}
# Symbol components that carry VS16 after a ZWJ.
VS_SYMBOLS = {0x2695, 0x2696, 0x2708, 0x27A1, 0x2640, 0x2642, 0x2764}


def expand(glyph):
    """Glyph code -> codepoint list (documented approximation).

    Skin tone attaches after the first base of each +-part (the notation
    writes it after the last component, e.g. u1F468_u2708.4 =
    man + skin4 + ZWJ + plane + VS16). Gender .W/.M and .uXXXX become
    ZWJ components in written order.
    """
    cps = []
    for part_i, part in enumerate(glyph.split("+")):
        if part_i:
            cps.append(ZWJ)
        skin = None
        tail = []          # ZWJ components after base+skin, in order
        base = None
        for comp_i, comp in enumerate(part.split("_")):
            tokens = comp.split(".")
            head = tokens[0]
            cp = int(head[1:], 16)
            if comp_i == 0:
                base = cp
            else:
                tail.append(cp)
            for tok in tokens[1:]:
                if tok.isdigit():
                    if int(tok):
                        skin = SKIN[int(tok)]
                elif tok == "W":
                    tail.append(0x2640)
                elif tok == "M":
                    tail.append(0x2642)
                elif tok in ("L", "R"):
                    pass
                elif tok.startswith("u"):
                    tail.append(int(tok[1:], 16))
                else:
                    raise ValueError("unknown token %r in %r" % (tok, glyph))
        cps.append(base)
        if skin is not None:
            cps.append(skin)
        elif base in VS_BASES:
            cps.append(VS16)
        for cp in tail:
            cps.append(ZWJ)
            cps.append(cp)
            if cp in VS_SYMBOLS:
                cps.append(VS16)
    return cps


def report_seat002():
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..",
                        "002-emoji-transcription", "transcription.csv")
    if not os.path.exists(path):
        print("seat002_csv=absent (embedded transcription used)")
        return
    try:
        with open(path, newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        key = None
        if rows:
            for name in rows[0]:
                if name and name.strip().lower() in (
                        "glyph", "emoji", "code", "glyph_code"):
                    key = name
                    break
        glyphs = [r[key].strip() for r in rows if key and r.get(key)]
        agree = sum(1 for a, b in zip(glyphs, GLYPHS) if a == b)
        print("seat002_csv=present rows=%d glyph_col=%s agree_with_embedded=%d"
              " (reported only; embedded used for counts)"
              % (len(rows), key, agree))
    except Exception as exc:  # tolerant: never let 002 break this seat
        print("seat002_csv=present_but_unreadable (%s); embedded used"
              % type(exc).__name__)


# ---- variant axes -------------------------------------------------------

def sequences():
    full = list(GLYPHS)
    arm_a = full[0::2]            # positions 1,3,5,... (side A)
    arm_b = full[1::2]            # positions 2,4,6,... (side B)
    swap_pairs = []
    for i in range(0, 256, 2):
        swap_pairs += [full[i + 1], full[i]]
    return [
        ("full256_inout_AB", full),
        ("full256_reversed", full[::-1]),
        ("armA_only", arm_a),
        ("armB_only", arm_b),
        ("armA_then_B", arm_a + arm_b),
        ("armB_then_A", arm_b + arm_a),
        ("swap_pairs_BA_interleave", swap_pairs),
        ("armA_rev_then_B_rev", arm_a[::-1] + arm_b[::-1]),
        ("armB_rev_then_A_rev", arm_b[::-1] + arm_a[::-1]),
        ("full256_outin_rev_arms", arm_b[::-1] + arm_a[::-1]),
    ]


def select(seq, index_mode, order_mode):
    """Return list of glyphs or None if an index is out of range."""
    idx = []
    for b in S_BYTES:
        if index_mode == "1based":
            i = b - 1
        elif index_mode == "0based":
            i = b
        elif index_mode == "1based_mod":
            i = (b - 1) % len(seq)
        elif index_mode == "0based_mod":
            i = b % len(seq)
        elif index_mode == "from_end_1based":
            i = len(seq) - b
        elif index_mode == "from_end_0based":
            i = len(seq) - 1 - b
        else:
            raise ValueError(index_mode)
        if not 0 <= i < len(seq):
            return None
        idx.append(i)
    pairs = list(zip(S_BYTES, idx))
    if order_mode == "s_order":
        pass
    elif order_mode == "s_reversed":
        pairs = pairs[::-1]
    elif order_mode == "sorted_asc_by_s":
        pairs = sorted(pairs, key=lambda p: p[0])
    elif order_mode == "sorted_desc_by_s":
        pairs = sorted(pairs, key=lambda p: -p[0])
    elif order_mode == "draw_order_asc_index":
        pairs = sorted(pairs, key=lambda p: p[1])
    elif order_mode == "draw_order_desc_index":
        pairs = sorted(pairs, key=lambda p: -p[1])
    else:
        raise ValueError(order_mode)
    return [seq[i] for _, i in pairs]


def filter_cps(cps, mode):
    if mode == "full":
        return list(cps)
    if mode == "base_only":
        return cps[:1]
    if mode == "strip_skin":
        return [c for c in cps if c not in SKIN.values()]
    if mode == "strip_vs_zwj":
        return [c for c in cps if c not in (VS16, ZWJ)]
    if mode == "strip_skin_vs_zwj_gender":
        drop = set(SKIN.values()) | {VS16, ZWJ, 0x2640, 0x2642}
        return [c for c in cps if c not in drop]
    if mode == "base_plus_skin":
        return [c for c in cps[:2]]
    raise ValueError(mode)


def encode_cps(cps, mode):
    out = bytearray()
    for cp in cps:
        if mode == "cp_low_byte":
            out.append(cp & 0xFF)
        elif mode == "utf8":
            out += chr(cp).encode("utf-8")
        elif mode == "utf16be":
            out += chr(cp).encode("utf-16-be")
        elif mode == "utf16le":
            out += chr(cp).encode("utf-16-le")
        elif mode == "utf32be":
            out += cp.to_bytes(4, "big")
        elif mode == "utf32le":
            out += cp.to_bytes(4, "little")
        elif mode == "cp_min_be":
            out += cp.to_bytes(max(1, (cp.bit_length() + 7) // 8), "big")
        elif mode == "cp_min_le":
            out += cp.to_bytes(max(1, (cp.bit_length() + 7) // 8), "little")
        elif mode == "utf8_last_byte":
            out.append(chr(cp).encode("utf-8")[-1])
        elif mode == "cp_low_nibble_pair":
            out.append(((cp & 0xF) << 4) | ((cp >> 4) & 0xF))
        else:
            raise ValueError(mode)
    return bytes(out)


_NIBBLE_TABLE = bytes(((b & 0xF) << 4) | (b >> 4) for b in range(256))
_BITREV_TABLE = bytes(int("{:08b}".format(b)[::-1], 2) for b in range(256))
_EXPAND_CACHE = {}
_ENCODE_CACHE = {}


def expand_cached(glyph):
    if glyph not in _EXPAND_CACHE:
        _EXPAND_CACHE[glyph] = expand(glyph)
    return _EXPAND_CACHE[glyph]


def transform(per_emoji, mode):
    flat = b"".join(per_emoji)
    if mode == "identity":
        return flat
    if mode == "reverse_stream":
        return flat[::-1]
    if mode == "reverse_per_emoji":
        return b"".join(p[::-1] for p in per_emoji)
    if mode == "reverse_emoji_order":
        return b"".join(per_emoji[::-1])
    if mode == "nibble_swap":
        return flat.translate(_NIBBLE_TABLE)
    if mode == "reverse_stream_nibble_swap":
        return flat[::-1].translate(_NIBBLE_TABLE)
    if mode == "bit_reverse_bytes":
        return flat.translate(_BITREV_TABLE)
    if mode == "reverse_stream_bit_reverse":
        return flat[::-1].translate(_BITREV_TABLE)
    raise ValueError(mode)


def prefix_match(a, b):
    n = 0
    for x, y in zip(a, b):
        if x != y:
            break
        n += 1
    return n


_ON_CURVE_CACHE = {}


def on_curve(stream):
    if len(stream) != 33 or stream[0] not in (2, 3):
        return False
    if stream not in _ON_CURVE_CACHE:
        try:
            oracle.decompress(stream)
            _ON_CURVE_CACHE[stream] = True
        except Exception:
            _ON_CURVE_CACHE[stream] = False
    return _ON_CURVE_CACHE[stream]


def main():
    assert len(GLYPHS) == 256, len(GLYPHS)
    # Synthetic parser self-tests (known sequences, not puzzle claims).
    assert expand("u261D.5") == [0x261D, 0x1F3FF]
    assert expand("u1F468_u2708.4") == [0x1F468, 0x1F3FE, ZWJ, 0x2708, VS16]
    assert expand("u2639") == [0x2639, VS16]
    expanded = [expand_cached(g) for g in GLYPHS]
    assert all(expanded)
    print("seat=003 transcription=embedded_secretadmirere_order1 glyphs=256")
    report_seat002()
    print("s_bytes=%s claimed=%s" % (S_BYTES.hex(), CLAIMED.hex()))
    print("claimed_len=%d claimed_prefix=%02x claimed_on_curve=%s"
          % (len(CLAIMED), CLAIMED[0], on_curve(CLAIMED)))
    print("target=%s" % TARGET.hex())

    seqs = sequences()
    index_modes = ["1based", "0based", "1based_mod", "0based_mod",
                   "from_end_1based", "from_end_0based"]
    order_modes = ["s_order", "s_reversed", "sorted_asc_by_s",
                   "sorted_desc_by_s", "draw_order_asc_index",
                   "draw_order_desc_index"]
    filter_modes = ["full", "base_only", "strip_skin", "strip_vs_zwj",
                    "strip_skin_vs_zwj_gender", "base_plus_skin"]
    encode_modes = ["cp_low_byte", "utf8", "utf16be", "utf16le", "utf32be",
                    "utf32le", "cp_min_be", "cp_min_le", "utf8_last_byte",
                    "cp_low_nibble_pair"]
    transform_modes = ["identity", "reverse_stream", "reverse_per_emoji",
                       "reverse_emoji_order", "nibble_swap",
                       "reverse_stream_nibble_swap", "bit_reverse_bytes",
                       "reverse_stream_bit_reverse"]
    prefix_modes = ["none", "prepend02", "prepend03"]

    total = 0
    skipped_oob = 0
    exact_claimed = []
    exact_target = []
    len33 = 0
    len33_prefix_ok = 0
    on_curve_count = 0
    best = []          # (prefix_match, equal_bytes, -len_diff, name, stream)
    unique_streams = set()

    for seq_name, seq in seqs:
        for index_mode in index_modes:
            for order_mode in order_modes:
                glyphs = select(seq, index_mode, order_mode)
                if glyphs is None:
                    skipped_oob += (len(filter_modes) * len(encode_modes)
                                    * len(transform_modes)
                                    * len(prefix_modes))
                    continue
                # Map glyph -> cps via position in seq (first occurrence is
                # fine: expansion depends only on the glyph code).
                cps_list = [expand_cached(g) for g in glyphs]
                for filter_mode in filter_modes:
                    filtered = [filter_cps(c, filter_mode) for c in cps_list]
                    for encode_mode in encode_modes:
                        per_emoji = []
                        for c in filtered:
                            key = (tuple(c), encode_mode)
                            if key not in _ENCODE_CACHE:
                                _ENCODE_CACHE[key] = encode_cps(
                                    c, encode_mode)
                            per_emoji.append(_ENCODE_CACHE[key])
                        for transform_mode in transform_modes:
                            body = transform(per_emoji, transform_mode)
                            for prefix_mode in prefix_modes:
                                if prefix_mode == "none":
                                    stream = body
                                elif prefix_mode == "prepend02":
                                    stream = b"\x02" + body
                                else:
                                    stream = b"\x03" + body
                                total += 1
                                name = "|".join([
                                    seq_name, index_mode, order_mode,
                                    filter_mode, encode_mode,
                                    transform_mode, prefix_mode])
                                if stream == CLAIMED:
                                    exact_claimed.append(name)
                                if stream == TARGET:
                                    exact_target.append(name)
                                if len(stream) == 33:
                                    len33 += 1
                                    if stream[0] in (2, 3):
                                        len33_prefix_ok += 1
                                        if on_curve(stream):
                                            on_curve_count += 1
                                pm = prefix_match(stream, CLAIMED)
                                # Only streams that can enter the top-12
                                # need the equal-byte count.
                                if len(best) < 12 or pm >= best[-1][0]:
                                    eq = sum(1 for x, y in
                                             zip(stream, CLAIMED) if x == y)
                                    entry = (pm, eq,
                                             -abs(len(stream) - 33),
                                             name, stream)
                                    if (len(best) < 12
                                            or entry[:3] > best[-1][:3]):
                                        best.append(entry)
                                        best.sort(key=lambda e: e[:3],
                                                  reverse=True)
                                        best = best[:12]
                                unique_streams.add(stream)

    print("variants_total=%d variants_skipped_out_of_range=%d "
          "unique_streams=%d" % (total, skipped_oob, len(unique_streams)))
    print("len33=%d len33_prefix02_03=%d len33_on_curve=%d"
          % (len33, len33_prefix_ok, on_curve_count))
    print("exact_claimed_matches=%d" % len(exact_claimed))
    for name in exact_claimed:
        print("  EXACT_CLAIMED %s" % name)
    print("exact_target_matches=%d" % len(exact_target))
    for name in exact_target:
        print("  EXACT_TARGET %s" % name)
    print("best_matches_vs_claimed (prefix_match, equal_bytes, len, variant):")
    for pm, eq, _neg, name, stream in best:
        print("  prefix=%d equal=%d len=%d %s stream=%s"
              % (pm, eq, len(stream), name, stream.hex()))

    # Headline reconstruction, spelled out for the record.
    glyphs = select(GLYPHS, "1based", "sorted_asc_by_s")
    print("headline_positions_1based_sorted=%s"
          % [b for b in sorted(S_BYTES)])
    print("headline_glyphs=%s" % glyphs)
    body = b"".join(encode_cps(expand(g), "cp_low_byte") for g in glyphs)
    print("headline_body_cp_low=%s len=%d" % (body.hex(), len(body)))
    print("headline_prepend03=%s equals_claimed=%s"
          % ((b"\x03" + body).hex(), b"\x03" + body == CLAIMED))
    print("headline_prepend02_on_curve=%s prepend03_on_curve=%s"
          % (on_curve(b"\x02" + body), on_curve(b"\x03" + body)))

    # Bounded scalar oracle check: unique streams (len<=33) as big- and
    # little-endian scalars, deterministic order, cap muls. HIT only.
    candidates = []
    seen = set()
    priority = [CLAIMED, TARGET, b"\x03" + body, b"\x02" + body, body]
    priority += [e[4] for e in best]
    for stream in priority + sorted(unique_streams):
        for endian in ("big", "little"):
            if not stream or len(stream) > 33:
                continue
            d = int.from_bytes(stream, endian)
            if d in seen or not 1 <= d < oracle.N:
                continue
            seen.add(d)
            candidates.append(d)
    cap = 1200
    tried = 0
    hits = 0
    for d in candidates[:cap]:
        tried += 1
        pt = oracle.mul_jac(d)
        if pt is not None and oracle.compress(pt) == TARGET:
            hits += 1
            print("HIT")
    print("scalar_candidates_unique=%d scalar_muls_tried=%d cap=%d hits=%d"
          % (len(candidates), tried, cap, hits))
    if hits:
        print("HIT count=%d (value withheld by law)" % hits)
    else:
        print("hits=0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
