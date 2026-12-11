#!/usr/bin/env python3
"""Seat 005: equivalence normalization ("phylo-based proof-of-equivalence").

Question: under which normalization (strip skin tone / variation selector /
ZWJ tail / gender / hair / direction, person-equivalence) does the
256-emoji spiral collapse to a clean number of equivalence classes
(power of two, clean class sizes, clean tone/gender counts)?  That clean
number, if any, is the signal for the author's "much easier and precise
normalization than grayscale-to-tone" (author claim, 2026-08-22).

Sequence: community transcription by SecretAdmirere, Bitcointalk
topic 5584952 page 2 (2026-08-22), order "1 - in-out A,B", fetched
2026-12-11 by this seat.  Glyph notation as posted: uXXXX = codepoint,
.N = skin tone 0..5 (0 = explicitly none), .M/.W = man/woman variant,
_uXXXX / .uXXXX = ZWJ component, .u27A1 = facing right, A+B = two-person
glyph with .L/.R parts.  This transcription is a CLAIM, not ground truth:
the author said the recoloring was ~97% close and tones are obscured by
grayscale.  Positions 1..256 alternate arm A (odd) / B (even).

Laws: deterministic, pure stdlib, no network, <30s, bounded oracle work
(mul_jac only, well under 2000 muls).  A hit prints HIT + count only,
never the scalar.  Exit 0 on a negative result.
"""
import os
import re
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "tools"))
import oracle  # noqa: E402

# --- embedded transcription (claim; see docstring) -------------------------
GLYPHS = (
    "u1F443.0 u1F468_u2696.2 u1F645.2.W u1F9D1_u1F692.1 u1F646.1.M "
    "u1F468_u1F9AF.1 u1F646.4.W u1F64B.4 "
    "u1F9D1.u1F430.2.L+u1F9D1.u1F430.5.R u1F3CB.3.W u261D.5 u1F6B5.1 "
    "u1F468_u1F9B2.4 u1F6B6.5.W.u27A1 u1F475.0 u1F478.1 u1F469_u2696.2 "
    "u1F448.1 u1F44B.4 u1F487.2.W u1F9B6.4 u1F9D1_u1F9B0.5 u1F468_u2695.4 "
    "u1F9DB.0 u1F64E.0.M u1F64E.4 u1F469_u1F527.0 u1F4A4 u1F595.0 "
    "u26F9.1.W u1F6B6.3.M.u27A1 u1F926.2.W u1F64D.0.M u1F44D.2 u1F9CF.4.M "
    "u1F9D1_u1F3EB.5 u1F9D1_u1F4BB.4 u2753 u1F469_u1F4BC.5 u1F9D1_u2695.2 "
    "u1F9D7.5.W u1F469_u1F692.0 u270A.2 u1F9D1_u1F9BD.5 u1F9DD.3.M "
    "u1F487.0.M u1FAF5.3 u1F511 u1F937.3 u1F609 u1F575.5.W "
    "u1F468.u1F430.5.L+u1F468.u1F430.4.R u1F385.1 u1F918.0 u1F470.1.W "
    "u1F645.4.M u1F926.4 u1F6B6.3.u27A1 u1F471.2.W u1F9D6.0.M "
    "u1F469_u1F9AF.1.u27A1 u1F934.3 u1F3CB.4 u1F90C.4 u1F468_u1F680.0 "
    "u1F619 u1F469_u1F373.4 u1F468_u1F3EB.2 u270C.5 u1F469_u1F52C.2 "
    "u1F596.4 u1F468_u1F3A8.2 u1F487.0 u1F44C.4 u1F6A3.1 u1F9B8.2 "
    "u1F9DC.4.W u26F9.2 u1FAC3.1 u1F468_u1F33E.4 u1FAE1 u1F9D6.1 u1F930.2 "
    "u1FAF3.0 u1F6A3.2.W u1F9D1_u1F393.4 u1F468_u1F9B3.1 u1F9DE.W u1F46E.3 "
    "u26A0 u1F3C3.3 u1F62A u1F469_u1F9BD.3.u27A1 u1F471.5.M u2764_u1FA79 "
    "u1F9E9 u1F469_u1F393.2 u1F931.2 u1F3CC.2 u1F477.5.M u1F9DE u1F933.2 "
    "u1F9CD.2 u1F647.3 u1F9D2.5 u1F469_u2695.1 u1F470.4.M u1F473.0 "
    "u1F6A3.0.M u1F6B4.1.W u1F469_u1F9BC.4.u27A1 u1F486.0.W u1F647.3.W "
    "u1F468_u1F37C.2 u1F632 u1F91E.5 u1F3CA.3.W u1F9DD.4 u1F91C.1 "
    "u1F468_u1F52C.4 u1F483.5 u1F92E u1F47F u1F62F u1F64C.5 "
    "u1F9D1_u1F9BD.1.u27A1 u1F9D4.5 u1F932.1 u1F3CB.0.M u1F9B9.4.W "
    "u1F6B6.4.W u1F3C3.1.u27A1 u1F9CE.0.M.u27A1 u1F9DC.4 u1F3CC.1.M "
    "u1F469_u1F3A4.0 u1F9CE.2.W.u27A1 u1F64B.2.W u1F486.3.M u1F9D1_u1F4BC.5 "
    "u270D.0 u1F9D9.0.M u1F473.0.W u1F628 u1F446.5 u1F4AA.1 u1FAF2.1 "
    "u1F575.1 u1F90F.1 u1F469_u1F9B3.3 u1F6B6.2.M u1F469_u1F37C.2 "
    "u1F469_u1F3ED.5 u1F47C.0 u1F61E u1F471.4 u1F642 u1F469_u1F9BC.5 "
    "u1F469.4 u1F442.5 u1F63A u1F4A1 u1F9D1_u1F3A4.1 u1F935.4.M "
    "u1F3C3.5.M.u27A1 u1F482.2.W u1F3CC.5.W u1FA99 u1FAC4.2 u1F469_u1F33E.1 "
    "u2639 u1F9B5.0 u1F9D1_u1F527.1 u1F64D.2.W u1F9BB.4 "
    "u1F468_u1F9AF.1.u27A1 u1F477.5.W u1FAE8 u1F91F.1 u1FAF4.5 u1F9DE.M "
    "u1F64F.1 u1F937.1.M u1F9D1_u2696.4 u1FAF8.0 u1F9D1_u1F9B1.1 u1F574.5 "
    "u1F466.4 u2764 u1F9CF.4 u2620 u1F645.2 u1F919.3 u1F497 "
    "u1F468_u1F9BC.1.u27A1 u1F9D1_u1FA70.1 u1F9D1.4 u1F9D1_u1F373.1 "
    "u1F469_u1F9B1.2 u1F3CA.3.M u1F9D9.5 u1FAF7.4 u1F6B4.1 u1F590.4 "
    "u1F3CA.3 u1F482.1.M u1F468_u1F3A4.0 u1FAF6.2 u1F9B9.2.M u1F513 "
    "u1F472.3 u1F974 u1F449.2 u1F9DF.W u1F469_u2708.5 u1FAF1.5 "
    "u1F468_u2708.4 u1F620 u1F64B.5.M u1F9EE u1F639 u1F575.4.M u1F614 "
    "u1F608 u1F9CE.5.M u1F5A4 u1F64D.2 u1F9DB.1.M u1F481.0 u1F9B8.0.M "
    "u1F9D1_u1F33E.0 u1FAEA u1F4AD u1F926.3.M "
    "u1FAF1.4.L+u1FAF2.3.R u1F477.4 u1F979 u1F64A u1F468_u1F373.4 "
    "u1F3C3.2.W.u27A1 u1F485.0 u1F9D7.3.M u1F441 "
    "u1F469.u1F430.2.L+u1F469.u1F430.3.R u1F935.0 u1F6B6.5 u1F64E.1.W "
    "u1FAC5.5 u1F928 u1F49D u1F977.2 u1F9DD.3.W u1F91B.0 u1F9CD.3.W "
    "u1F468_u1F527.5 u1F44F.0"
).split()

ZWJ = 0x200D
VS = (0xFE0E, 0xFE0F)
TONES = range(0x1F3FB, 0x1F400)          # U+1F3FB..U+1F3FF
HAIR = (0x1F9B0, 0x1F9B1, 0x1F9B2, 0x1F9B3)   # red/curly/bald/white
GENDER_SIGNS = (0x2640, 0x2642)          # female / male sign
DIRECTION = 0x27A1                       # facing-right component
# Person-equivalence: gendered/aged person bases -> neutral person.
PERSON_MAP = {
    0x1F468: 0x1F9D1, 0x1F469: 0x1F9D1,   # man, woman -> person
    0x1F474: 0x1F9D3, 0x1F475: 0x1F9D3,   # old man/woman -> older person
    0x1F466: 0x1F9D2, 0x1F467: 0x1F9D2,   # boy, girl -> child
    0x1F934: 0x1FAC5, 0x1F478: 0x1FAC5,   # prince, princess -> crown
    0x1F471: 0x1F9D1,                     # blond person -> person
    0x1F9D4: 0x1F9D1,                     # bearded person -> person
    0x1F483: 0x1F57A,                     # woman/man dancing -> dancing
    0x1F930: 0x1FAC4, 0x1FAC3: 0x1FAC4,   # pregnant w/m -> pregnant person
    0x1F385: 0x1F9D1, 0x1F936: 0x1F9D1,   # Santa / Mrs Claus -> person
    0x1F470: 0x1F9D1, 0x1F935: 0x1F9D1,   # veil / tuxedo -> person
}
TOKEN_RE = re.compile(r"u([0-9A-Fa-f]+)|([0-5])|([MW])|([LR])")


def parse(token):
    """Transcription token -> dict with reconstructed codepoints + fields.

    Reconstruction (documented, deterministic): components joined by ZWJ,
    tone modifier after the first component of each person-part, gender
    sign and direction appended as ZWJ components, U+FE0F after BMP
    components.  Normalizations below strip exactly these, so the
    reconstruction choices cannot create or hide equivalence classes
    beyond what the notation itself states.
    """
    parts = []
    tones, genders = [], []
    for part in token.split("+"):
        comps, tone, gender, direction = [], None, None, False
        for m in TOKEN_RE.finditer(part):
            if m.group(1):
                cp = int(m.group(1), 16)
                if cp == DIRECTION:
                    direction = True
                else:
                    comps.append(cp)
            elif m.group(2) is not None:
                tone = int(m.group(2))
            elif m.group(3):
                gender = m.group(3)
        tones.append(tone)
        genders.append(gender)
        seq = []
        for i, cp in enumerate(comps):
            if i:
                seq.append(ZWJ)
            seq.append(cp)
            if cp < 0x10000:
                seq.append(0xFE0F)
            if i == 0 and tone:
                seq.append(0x1F3FA + tone)
        if gender:
            seq += [ZWJ, 0x2642 if gender == "M" else 0x2640, 0xFE0F]
        if direction:
            seq += [ZWJ, DIRECTION, 0xFE0F]
        parts.append(tuple(seq))
    # Two-person glyphs: parts joined by ZWJ (as in real sequences).
    flat = []
    for i, p in enumerate(parts):
        if i:
            flat.append(ZWJ)
        flat.extend(p)
    return {"token": token, "cps": tuple(flat), "parts": parts,
            "tones": tones, "genders": genders,
            "direction": DIRECTION in flat}


# --- normalization functions on codepoint tuples ---------------------------
def strip_tone(cps):
    return tuple(c for c in cps if c not in TONES)


def strip_vs(cps):
    return tuple(c for c in cps if c not in VS)


def strip_gender(cps):
    out, skip_zwj = [], False
    for c in cps:
        if c in GENDER_SIGNS:
            if out and out[-1] == ZWJ:
                out.pop()
            skip_zwj = True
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


def zwj_first(cps):
    return tuple(cps[:cps.index(ZWJ)]) if ZWJ in cps else tuple(cps)


def zwj_components(cps):
    """Sorted multiset of ZWJ components (order-free component key)."""
    comps, cur = [], []
    for c in cps:
        if c == ZWJ:
            comps.append(tuple(cur))
            cur = []
        else:
            cur.append(c)
    comps.append(tuple(cur))
    return tuple(sorted(comps))


def full_equivalence(cps):
    """Tone+VS+gender+hair+direction stripped, person-mapped, roles kept."""
    return strip_direction(strip_hair(strip_gender(
        strip_vs(strip_tone(cps)))))


NORMALIZATIONS = [
    ("raw", lambda c: tuple(c)),
    ("strip_tone", strip_tone),
    ("strip_vs", strip_vs),
    ("strip_tone_vs", lambda c: strip_vs(strip_tone(c))),
    ("zwj_first", zwj_first),
    ("zwj_first_strip_tone_vs", lambda c: strip_vs(strip_tone(zwj_first(c)))),
    ("zwj_components_sorted", zwj_components),
    ("gender_neutral", lambda c: strip_vs(strip_gender(c))),
    ("hair_strip", lambda c: strip_vs(strip_hair(c))),
    ("full_equivalence", full_equivalence),
    ("full_first_component", lambda c: zwj_first(full_equivalence(c))),
    ("base_only", lambda c: (c[0],)),
    ("base_gender_neutral", lambda c: (PERSON_MAP.get(c[0], c[0]),)),
    ("role_only", lambda c: full_equivalence(c)[2:]
     if len(full_equivalence(c)) > 2 else ()),
]


def is_pow2(n):
    return n > 0 and (n & (n - 1)) == 0


# --- synthetic machinery tests (labelled synthetic, not puzzle data) -------
def synthetic_checks():
    pairs = [
        ("tone", "\U0001F44D\U0001F3FB", "\U0001F44D\U0001F3FF", strip_tone),
        ("vs", "\u2764\uFE0F", "\u2764", strip_vs),
        ("gender_sign", "\U0001F3CB\uFE0F\u200D\u2642\uFE0F",
         "\U0001F3CB\uFE0F\u200D\u2640\uFE0F",
         lambda c: strip_vs(strip_gender(c))),
        ("person", "\U0001F468\u200D\u2696\uFE0F",
         "\U0001F469\u200D\u2696\uFE0F",
         lambda c: strip_vs(strip_gender(c))),
        ("hair", "\U0001F9D1\U0001F3FD\u200D\U0001F9B0",
         "\U0001F9D1\U0001F3FD", lambda c: strip_vs(strip_hair(c))),
        ("zwj_first", "\U0001F468\U0001F3FB\u200D\u2696\uFE0F",
         "\U0001F468\U0001F3FB", zwj_first),
    ]
    ok = 0
    for name, a, b, fn in pairs:
        same = fn(tuple(map(ord, a))) == fn(tuple(map(ord, b)))
        ok += same
        print(f"synthetic {name}: collapse={same}")
    print(f"synthetic checks passed {ok}/{len(pairs)}")
    return ok


# --- candidate checking -----------------------------------------------------
class Checker:
    def __init__(self):
        self.seen = set()
        self.muls = 0
        self.candidates = 0
        self.hits = 0
        _h, self.r, self.s = oracle.decode_signature()
        self.z = oracle.message_z(oracle.SIGNED_TEXT)  # layout unproven
        self.target = oracle.TARGET_PUBKEY

    def _check_d(self, d, label):
        if not (1 <= d < oracle.N):
            return
        self.muls += 1
        pt = oracle.mul_jac(d)
        if pt is not None and oracle.compress(pt) == self.target:
            self.hits += 1
            print(f"HIT label={label} hits={self.hits}")

    def try_scalar(self, value, label):
        """Check value as d, and as k (k*G x vs r; d from ECDSA algebra)."""
        v = value % oracle.N
        if v in self.seen or v == 0:
            return
        self.seen.add(v)
        self.candidates += 1
        self._check_d(v, label + ":as_d")
        self.muls += 1
        pt = oracle.mul_jac(v)
        if pt is not None and pt[0] % oracle.N == self.r:
            print(f"K_X_MATCHES_R label={label}")
            d = oracle.inv(self.r, oracle.N) * (self.s * v - self.z) % oracle.N
            self._check_d(d, label + ":k_to_d")


def pack_bits(bits):
    out = bytearray((len(bits) + 7) // 8)
    for i, b in enumerate(bits):
        if b:
            out[i // 8] |= 1 << (7 - i % 8)
    return bytes(out)


def main():
    print("seat=005 equivalence-normalization")
    print(f"glyphs embedded={len(GLYPHS)} source=SecretAdmirere claim "
          "order=in-out A,B")
    synthetic_checks()
    items = [parse(t) for t in GLYPHS]
    assert len(items) == 256, len(items)

    # Field distributions: clean numbers here are the signal.
    tone_first = Counter((it["tones"][0] if it["tones"][0] is not None
                          else -1) for it in items)
    print("tone_first distribution (-1=no tone digit): "
          + " ".join(f"{k}:{tone_first[k]}" for k in sorted(tone_first)))
    print(f"tone present(1-5)={sum(tone_first[k] for k in range(1, 6))} "
          f"explicit0={tone_first[0]} no_digit={tone_first[-1]}")
    all_tones = Counter(t for it in items for t in it["tones"]
                        if t is not None)
    print("all part tones: "
          + " ".join(f"{k}:{all_tones[k]}" for k in sorted(all_tones)))
    gender_first = Counter(it["genders"][0] or "-" for it in items)
    print("gender_first: "
          + " ".join(f"{k}:{gender_first[k]}" for k in sorted(gender_first)))
    n_direction = sum(it["direction"] for it in items)
    n_multi = sum(len(it["parts"]) > 1 for it in items)
    n_zwj = sum(ZWJ in it["cps"] for it in items)
    n_hair = sum(any(c in HAIR for c in it["cps"]) for it in items)
    print(f"direction_facing_right={n_direction} "
          f"multi_person={n_multi} "
          f"zwj_glyphs={n_zwj} "
          f"hair_component={n_hair}")

    # Equivalence-class census per normalization.
    streams = {}
    for name, fn in NORMALIZATIONS:
        keys = [fn(it["cps"]) for it in items]
        classes = Counter(keys)
        sizes = Counter(classes.values())
        distinct = len(classes)
        arm_a = len({k for i, k in enumerate(keys) if i % 2 == 0})
        arm_b = len({k for i, k in enumerate(keys) if i % 2 == 1})
        print(f"norm={name} distinct={distinct} pow2={is_pow2(distinct)} "
              f"armA_distinct={arm_a} armB_distinct={arm_b} "
              f"max_size={max(classes.values())} "
              f"singletons={sizes.get(1, 0)} "
              f"size_dist=" + ",".join(f"{s}x{sizes[s]}"
                                       for s in sorted(sizes)))
        # Class-id streams: first-appearance order and sorted-key order.
        first_id, order = {}, []
        for k in keys:
            if k not in first_id:
                first_id[k] = len(order)
                order.append(k)
        sorted_id = {k: i for i, k in enumerate(sorted(classes, key=repr))}
        streams[name + ":class_first"] = [first_id[k] for k in keys]
        streams[name + ":class_sorted"] = [sorted_id[k] for k in keys]

    # Duplicate-base / tone-as-variable-dimension analysis.
    for name in ("strip_tone_vs", "full_equivalence", "base_gender_neutral"):
        fn = dict(NORMALIZATIONS)[name]
        groups = defaultdict(list)
        for i, it in enumerate(items):
            groups[fn(it["cps"])].append(i)
        dup = {k: v for k, v in groups.items() if len(v) > 1}
        tone_var = sum(1 for v in dup.values()
                       if len({items[i]["tones"][0] for i in v}) > 1)
        tone_all_distinct = sum(
            1 for v in dup.values()
            if len({items[i]["tones"][0] for i in v}) == len(v))
        gender_var = sum(1 for v in dup.values()
                         if len({items[i]["genders"][0] for i in v}) > 1)
        mono = 0
        for v in dup.values():
            ts = [items[i]["tones"][0] or 0 for i in v]
            if ts == sorted(ts) or ts == sorted(ts, reverse=True):
                mono += 1
        print(f"dup_analysis norm={name} dup_groups={len(dup)} "
              f"positions_in_dup_groups={sum(len(v) for v in dup.values())} "
              f"tone_varies={tone_var} tone_all_distinct={tone_all_distinct} "
              f"gender_varies={gender_var} tone_monotonic_in_position={mono}")
        for k, v in sorted(dup.items(), key=lambda kv: kv[1][0])[:24]:
            desc = " ".join(
                f"{i + 1}:{items[i]['token']}" for i in v)
            print(f"  dup_group {name} size={len(v)} {desc}")

    # Per-position streams.
    streams["tone_first"] = [(it["tones"][0] or 0) for it in items]
    streams["tone_second"] = [(it["tones"][1] if len(it["tones"]) > 1
                               and it["tones"][1] else 0) for it in items]
    streams["gender_code"] = [{"M": 1, "W": 2}.get(it["genders"][0], 0)
                              for it in items]
    streams["base_low_byte"] = [it["cps"][0] & 0xFF for it in items]
    streams["codepoint_len"] = [len(it["cps"]) for it in items]

    s_bytes = bytes.fromhex(oracle.PUZZLE["signature_s_significant_hex"])
    print(f"s_significant_bytes={s_bytes.hex()} "
          f"as_indices0={[b for b in s_bytes]}")

    chk = Checker()
    for name, stream in sorted(streams.items()):
        b = bytes(v & 0xFF for v in stream)
        arm_a = bytes(v & 0xFF for i, v in enumerate(stream) if i % 2 == 0)
        arm_b = bytes(v & 0xFF for i, v in enumerate(stream) if i % 2 == 1)
        assemblies = {
            "first32": b[:32], "last32": b[-32:], "rev_first32": b[:32][::-1],
            "rev_all_first32": b[::-1][:32],
            "armA_first32": arm_a[:32], "armB_first32": arm_b[:32],
            "armAB_16_16": arm_a[:16] + arm_b[:16],
            "armBA_16_16": arm_b[:16] + arm_a[:16],
            "xor_fold32": bytes(
                __import__("functools").reduce(
                    lambda acc, j: acc ^ b[j], range(i, 256, 32), 0)
                for i in range(32)),
            "sum_fold32": bytes(sum(b[i::32]) & 0xFF for i in range(32)),
            "s_selected0": bytes(b[i] for i in s_bytes),
            "s_selected1": bytes(b[i - 1] for i in s_bytes),
            "s_selected0_rev": bytes(b[i] for i in s_bytes)[::-1],
        }
        for aname, raw in assemblies.items():
            if raw:
                chk.try_scalar(int.from_bytes(raw, "big"),
                               f"{name}:{aname}:be")
                if aname in ("first32", "armA_first32", "armB_first32",
                             "xor_fold32", "s_selected0"):
                    chk.try_scalar(int.from_bytes(raw, "little"),
                                   f"{name}:{aname}:le")

    # Bit streams: modifier presence, gender, direction, hair, ZWJ, arm.
    bit_defs = {
        "tone_present": [bool(it["tones"][0]) for it in items],
        "tone_explicit": [it["tones"][0] is not None for it in items],
        "gender_M": [it["genders"][0] == "M" for it in items],
        "gender_W": [it["genders"][0] == "W" for it in items],
        "gender_any": [it["genders"][0] is not None for it in items],
        "direction": [it["direction"] for it in items],
        "hair": [any(c in HAIR for c in it["cps"]) for it in items],
        "zwj": [ZWJ in it["cps"] for it in items],
        "multi_person": [len(it["parts"]) > 1 for it in items],
        "arm_B": [i % 2 == 1 for i in range(256)],
    }
    for name, bits in sorted(bit_defs.items()):
        print(f"bits {name}: ones={sum(bits)} zeros={256 - sum(bits)}")
        for aname, raw in {
                "packed": pack_bits(bits),
                "packed_rev_bits": pack_bits(bits[::-1]),
                "packed_inverted": pack_bits([not x for x in bits]),
                "armA_armB": pack_bits(bits[0::2]) + pack_bits(bits[1::2]),
                "armB_armA": pack_bits(bits[1::2]) + pack_bits(bits[0::2]),
                "s_selected_bits": pack_bits([bits[i] for i in s_bytes]),
        }.items():
            chk.try_scalar(int.from_bytes(raw, "big"), f"bits:{name}:{aname}")

    # Tone as base-6 / 3-bit packing (precise-normalization probe: tone is
    # an exact small digit, not a grayscale estimate, once normalized).
    tones = streams["tone_first"]
    for aname, seq in {"all": tones, "rev": tones[::-1],
                       "armA": tones[0::2], "armB": tones[1::2],
                       "first64": tones[:64],
                       "s_selected": [tones[i] for i in s_bytes]}.items():
        val = 0
        for t in seq:
            val = val * 6 + t
        chk.try_scalar(val, f"tone_base6:{aname}")
        packed = 0
        for t in seq[:85]:
            packed = (packed << 3) | t
        chk.try_scalar(packed, f"tone_3bit:{aname}")
    # Gender as base-3 digit, class ids of full equivalence as base-N.
    for sname in ("gender_code", "full_equivalence:class_first",
                  "full_equivalence:class_sorted", "base_only:class_first"):
        seq = streams[sname]
        base = max(seq) + 1
        for aname, sub in {"all": seq, "rev": seq[::-1],
                           "armA": seq[0::2], "armB": seq[1::2]}.items():
            val = 0
            for v in sub:
                val = val * base + v
                val %= oracle.N
            chk.try_scalar(val, f"base{base}:{sname}:{aname}")

    print(f"candidates={chk.candidates} oracle_muls={chk.muls} "
          f"hits={chk.hits}")
    print("verdict: see FINDINGS.md; class-count table above is the signal "
          "to inspect for clean numbers")
    return 0


if __name__ == "__main__":
    sys.exit(main())
