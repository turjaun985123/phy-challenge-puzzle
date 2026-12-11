#!/usr/bin/env python3
"""Seat 009: structured candidate grind from the emoji transcription.

Hypothesis: the hidden scalar (private key d, or ECDSA nonce k) is a
structured byte/integer construction over the 256-emoji spiral data
(bytes, codepoints, skin tones, positions, names, sort permutation),
read in one of a few author-plausible orders (in-out, out-in, arm A/B,
arms concatenated, pairwise B,A swap). Author constraints honoured:
no hashing, ~4 ms smart approach => only counted, justified families,
no brute-force theatre.

Transcription: fetched by this seat from
https://bitcointalk.org/index.php?topic=5584952.20
(SecretAdmirere, 2026-08-22, order "1 - in-out A,B", all 256 rows).
COMMUNITY CLAIM, unvalidated: author said recoloring ~97% close;
glyph identities/order not independently verified here. Arm is
alternating A (odd position) / B (even position) in that listing.

Glyph notation in the source is not canonical Unicode: e.g.
u1F468_u2696.2, u1F645.2.W, u1F6B6.5.W.u27A1, composites joined by '+'.
Reconstruction assumption (labelled, may be wrong in ZWJ/VS16 detail):
skin-tone digit t in 1..5 -> modifier U+1F3FA+t after the first
codepoint of each '+' part (0/absent = no modifier); subsequent
codepoints joined with ZWJ U+200D; .M/.W -> ZWJ + U+2642/U+2640;
.L/.R ignored. A base-only variant (codepoints only) and, for
full/reversed, a VS16-after-BMP-codepoint variant hedge this.

Check: ONE Jacobian mul per unique candidate serves both roles:
point = x*G; d-hit iff compress(point) == target pubkey;
k-hit iff point.x == r (nonce check, independent of the still-open
signed-text layout / z; if it ever hits, d = (s*k - z)/r mod n with
z = oracle.message_z(oracle.SIGNED_TEXT) is the recovery route).
Never prints a candidate value: HIT + counts only.

Budget: 1150 generated candidates by construction (see FINDINGS.md),
unique <= generated after global dedup, so oracle muls <= 1151
including the control. Hard cap stated: 1500 muls. Deterministic,
pure stdlib, no network.
"""
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "tools"))
import oracle  # noqa: E402

S_BYTES = bytes.fromhex("5b890b292ba1abd9b1")
ROWS = """
u1F443.0|nose
u1F468_u2696.2|man judge: medium-light skin tone
u1F645.2.W|woman gesturing NO: medium-light skin tone
u1F9D1_u1F692.1|firefighter: light skin tone
u1F646.1.M|man gesturing OK: light skin tone
u1F468_u1F9AF.1|man with white cane: light skin tone
u1F646.4.W|woman gesturing OK: medium-dark skin tone
u1F64B.4|person raising hand: medium-dark skin tone
u1F9D1.u1F430.2.L+u1F9D1.u1F430.5.R|people with bunny ears: medium-light skin tone, dark skin tone
u1F3CB.3.W|woman lifting weights: medium skin tone
u261D.5|index pointing up: dark skin tone
u1F6B5.1|person mountain biking: light skin tone
u1F468_u1F9B2.4|man: medium-dark skin tone, bald
u1F6B6.5.W.u27A1|woman walking: dark skin tone, facing right
u1F475.0|old woman
u1F478.1|princess: light skin tone
u1F469_u2696.2|woman judge: medium-light skin tone
u1F448.1|backhand index pointing left: light skin tone
u1F44B.4|waving hand: medium-dark skin tone
u1F487.2.W|woman getting haircut: medium-light skin tone
u1F9B6.4|foot: medium-dark skin tone
u1F9D1_u1F9B0.5|person: dark skin tone, red hair
u1F468_u2695.4|man health worker: medium-dark skin tone
u1F9DB.0|vampire
u1F64E.0.M|man pouting
u1F64E.4|person pouting: medium-dark skin tone
u1F469_u1F527.0|woman mechanic
u1F4A4|ZZZ
u1F595.0|middle finger
u26F9.1.W|u26F9.1.W
u1F6B6.3.M.u27A1|man walking: medium skin tone, facing right
u1F926.2.W|woman facepalming: medium-light skin tone
u1F64D.0.M|man frowning
u1F44D.2|thumbs up: medium-light skin tone
u1F9CF.4.M|deaf man: medium-dark skin tone
u1F9D1_u1F3EB.5|teacher: dark skin tone
u1F9D1_u1F4BB.4|technologist: medium-dark skin tone
u2753|red question mark
u1F469_u1F4BC.5|woman office worker: dark skin tone
u1F9D1_u2695.2|health worker: medium-light skin tone
u1F9D7.5.W|woman climbing: dark skin tone
u1F469_u1F692.0|woman firefighter
u270A.2|raised fist: medium-light skin tone
u1F9D1_u1F9BD.5|person in manual wheelchair: dark skin tone
u1F9DD.3.M|man elf: medium skin tone
u1F487.0.M|man getting haircut
u1FAF5.3|index pointing at the viewer: medium skin tone
u1F511|key
u1F937.3|person shrugging: medium skin tone
u1F609|winking face
u1F575.5.W|woman detective: dark skin tone
u1F468.u1F430.5.L+u1F468.u1F430.4.R|men with bunny ears: dark skin tone, medium-dark skin tone
u1F385.1|Santa Claus: light skin tone
u1F918.0|sign of the horns
u1F470.1.W|woman with veil: light skin tone
u1F645.4.M|man gesturing NO: medium-dark skin tone
u1F926.4|person facepalming: medium-dark skin tone
u1F6B6.3.u27A1|person walking: medium skin tone, facing right
u1F471.2.W|woman: medium-light skin tone, blond hair
u1F9D6.0.M|man in steamy room
u1F469_u1F9AF.1.u27A1|woman with white cane: light skin tone, facing right
u1F934.3|prince: medium skin tone
u1F3CB.4|person lifting weights: medium-dark skin tone
u1F90C.4|pinched fingers: medium-dark skin tone
u1F468_u1F680.0|man astronaut
u1F619|kissing face with smiling eyes
u1F469_u1F373.4|woman cook: medium-dark skin tone
u1F468_u1F3EB.2|man teacher: medium-light skin tone
u270C.5|victory hand: dark skin tone
u1F469_u1F52C.2|woman scientist: medium-light skin tone
u1F596.4|vulcan salute: medium-dark skin tone
u1F468_u1F3A8.2|man artist: medium-light skin tone
u1F487.0|person getting haircut
u1F44C.4|OK hand: medium-dark skin tone
u1F6A3.1|person rowing boat: light skin tone
u1F9B8.2|superhero: medium-light skin tone
u1F9DC.4.W|mermaid: medium-dark skin tone
u26F9.2|person bouncing ball: medium-light skin tone
u1FAC3.1|pregnant man: light skin tone
u1F468_u1F33E.4|man farmer: medium-dark skin tone
u1FAE1|saluting face
u1F9D6.1|person in steamy room: light skin tone
u1F930.2|pregnant woman: medium-light skin tone
u1FAF3.0|palm down hand
u1F6A3.2.W|woman rowing boat: medium-light skin tone
u1F9D1_u1F393.4|student: medium-dark skin tone
u1F468_u1F9B3.1|man: light skin tone, white hair
u1F9DE.W|woman genie
u1F46E.3|police officer: medium skin tone
u26A0|warning
u1F3C3.3|person running: medium skin tone
u1F62A|sleepy face
u1F469_u1F9BD.3.u27A1|woman in manual wheelchair: medium skin tone, facing right
u1F471.5.M|man: dark skin tone, blond hair
u2764_u1FA79|mending heart
u1F9E9|puzzle piece
u1F469_u1F393.2|woman student: medium-light skin tone
u1F931.2|breast-feeding: medium-light skin tone
u1F3CC.2|person golfing: medium-light skin tone
u1F477.5.M|man construction worker: dark skin tone
u1F9DE|genie
u1F933.2|selfie: medium-light skin tone
u1F9CD.2|person standing: medium-light skin tone
u1F647.3|person bowing: medium skin tone
u1F9D2.5|child: dark skin tone
u1F469_u2695.1|woman health worker: light skin tone
u1F470.4.M|man with veil: medium-dark skin tone
u1F473.0|person wearing turban
u1F6A3.0.M|man rowing boat
u1F6B4.1.W|woman biking: light skin tone
u1F469_u1F9BC.4.u27A1|woman in motorized wheelchair: medium-dark skin tone, facing right
u1F486.0.W|woman getting massage
u1F647.3.W|woman bowing: medium skin tone
u1F468_u1F37C.2|man feeding baby: medium-light skin tone
u1F632|astonished face
u1F91E.5|crossed fingers: dark skin tone
u1F3CA.3.W|woman swimming: medium skin tone
u1F9DD.4|elf: medium-dark skin tone
u1F91C.1|right-facing fist: light skin tone
u1F468_u1F52C.4|man scientist: medium-dark skin tone
u1F483.5|woman dancing: dark skin tone
u1F92E|face vomiting
u1F47F|angry face with horns
u1F62F|hushed face
u1F64C.5|raising hands: dark skin tone
u1F9D1_u1F9BD.1.u27A1|person in manual wheelchair: light skin tone, facing right
u1F9D4.5|person: dark skin tone, beard
u1F932.1|palms up together: light skin tone
u1F3CB.0.M|u1F3CB.0.M
u1F9B9.4.W|woman supervillain: medium-dark skin tone
u1F6B6.4.W|woman walking: medium-dark skin tone
u1F3C3.1.u27A1|person running: light skin tone, facing right
u1F9CE.0.M.u27A1|man kneeling: facing right
u1F9DC.4|merperson: medium-dark skin tone
u1F3CC.1.M|man golfing: light skin tone
u1F469_u1F3A4.0|woman singer
u1F9CE.2.W.u27A1|woman kneeling: medium-light skin tone, facing right
u1F64B.2.W|woman raising hand: medium-light skin tone
u1F486.3.M|man getting massage: medium skin tone
u1F9D1_u1F4BC.5|office worker: dark skin tone
u270D.0|writing hand
u1F9D9.0.M|man mage
u1F473.0.W|woman wearing turban
u1F628|fearful face
u1F446.5|backhand index pointing up: dark skin tone
u1F4AA.1|flexed biceps: light skin tone
u1FAF2.1|leftwards hand: light skin tone
u1F575.1|detective: light skin tone
u1F90F.1|pinching hand: light skin tone
u1F469_u1F9B3.3|woman: medium skin tone, white hair
u1F6B6.2.M|man walking: medium-light skin tone
u1F469_u1F37C.2|woman feeding baby: medium-light skin tone
u1F469_u1F3ED.5|woman factory worker: dark skin tone
u1F47C.0|baby angel
u1F61E|disappointed face
u1F471.4|person: medium-dark skin tone, blond hair
u1F642|slightly smiling face
u1F469_u1F9BC.5|woman in motorized wheelchair: dark skin tone
u1F469.4|woman: medium-dark skin tone
u1F442.5|ear: dark skin tone
u1F63A|grinning cat
u1F4A1|light bulb
u1F9D1_u1F3A4.1|singer: light skin tone
u1F935.4.M|man in tuxedo: medium-dark skin tone
u1F3C3.5.M.u27A1|man running: dark skin tone, facing right
u1F482.2.W|woman guard: medium-light skin tone
u1F3CC.5.W|woman golfing: dark skin tone
u1FA99|coin
u1FAC4.2|pregnant person: medium-light skin tone
u1F469_u1F33E.1|woman farmer: light skin tone
u2639|frowning face
u1F9B5.0|leg
u1F9D1_u1F527.1|mechanic: light skin tone
u1F64D.2.W|woman frowning: medium-light skin tone
u1F9BB.4|ear with hearing aid: medium-dark skin tone
u1F468_u1F9AF.1.u27A1|man with white cane: light skin tone, facing right
u1F477.5.W|woman construction worker: dark skin tone
u1FAE8|shaking face
u1F91F.1|love-you gesture: light skin tone
u1FAF4.5|palm up hand: dark skin tone
u1F9DE.M|man genie
u1F64F.1|folded hands: light skin tone
u1F937.1.M|man shrugging: light skin tone
u1F9D1_u2696.4|judge: medium-dark skin tone
u1FAF8.0|rightwards pushing hand
u1F9D1_u1F9B1.1|person: light skin tone, curly hair
u1F574.5|person in suit levitating: dark skin tone
u1F466.4|boy: medium-dark skin tone
u2764|red heart
u1F9CF.4|deaf person: medium-dark skin tone
u2620|skull and crossbones
u1F645.2|person gesturing NO: medium-light skin tone
u1F919.3|call me hand: medium skin tone
u1F497|growing heart
u1F468_u1F9BC.1.u27A1|man in motorized wheelchair: light skin tone, facing right
u1F9D1_u1FA70.1|ballet dancer: light skin tone
u1F9D1.4|person: medium-dark skin tone
u1F9D1_u1F373.1|cook: light skin tone
u1F469_u1F9B1.2|woman: medium-light skin tone, curly hair
u1F3CA.3.M|man swimming: medium skin tone
u1F9D9.5|mage: dark skin tone
u1FAF7.4|leftwards pushing hand: medium-dark skin tone
u1F6B4.1|person biking: light skin tone
u1F590.4|hand with fingers splayed: medium-dark skin tone
u1F3CA.3|person swimming: medium skin tone
u1F482.1.M|man guard: light skin tone
u1F468_u1F3A4.0|man singer
u1FAF6.2|heart hands: medium-light skin tone
u1F9B9.2.M|man supervillain: medium-light skin tone
u1F513|unlocked
u1F472.3|person with skullcap: medium skin tone
u1F974|woozy face
u1F449.2|backhand index pointing right: medium-light skin tone
u1F9DF.W|woman zombie
u1F469_u2708.5|woman pilot: dark skin tone
u1FAF1.5|rightwards hand: dark skin tone
u1F468_u2708.4|man pilot: medium-dark skin tone
u1F620|angry face
u1F64B.5.M|man raising hand: dark skin tone
u1F9EE|abacus
u1F639|cat with tears of joy
u1F575.4.M|man detective: medium-dark skin tone
u1F614|pensive face
u1F608|smiling face with horns
u1F9CE.5.M|man kneeling: dark skin tone
u1F5A4|black heart
u1F64D.2|person frowning: medium-light skin tone
u1F9DB.1.M|man vampire: light skin tone
u1F481.0|person tipping hand
u1F9B8.0.M|man superhero
u1F9D1_u1F33E.0|farmer
u1FAEA|distorted face
u1F4AD|thought balloon
u1F926.3.M|man facepalming: medium skin tone
u1FAF1.4.L+u1FAF2.3.R|handshake: medium-dark skin tone, medium skin tone
u1F477.4|construction worker: medium-dark skin tone
u1F979|face holding back tears
u1F64A|speak-no-evil monkey
u1F468_u1F373.4|man cook: medium-dark skin tone
u1F3C3.2.W.u27A1|woman running: medium-light skin tone, facing right
u1F485.0|nail polish
u1F9D7.3.M|man climbing: medium skin tone
u1F441|eye
u1F469.u1F430.2.L+u1F469.u1F430.3.R|women with bunny ears: medium-light skin tone, dark skin tone
u1F935.0|person in tuxedo
u1F6B6.5|person walking: dark skin tone
u1F64E.1.W|woman pouting: light skin tone
u1FAC5.5|person with crown: dark skin tone
u1F928|face with raised eyebrow
u1F49D|heart with ribbon
u1F977.2|ninja: medium-light skin tone
u1F9DD.3.W|woman elf: medium skin tone
u1F91B.0|left-facing fist
u1F9CD.3.W|woman standing: medium skin tone
u1F468_u1F527.5|man mechanic: dark skin tone
u1F44F.0|clapping hands
""".strip().splitlines()


TOKEN = re.compile(r"u([0-9A-Fa-f]+)|\.([0-5])|\.([MW])|\.([LR])")


def parse(glyph, name):
    parts = []
    all_cps = []
    tones = []
    for part in glyph.split("+"):
        cps, tone, gender = [], 0, None
        for m in TOKEN.finditer(part):
            if m.group(1):
                cps.append(int(m.group(1), 16))
            elif m.group(2) is not None:
                tone = int(m.group(2))
            elif m.group(3):
                gender = m.group(3)
        parts.append((cps, tone, gender))
        all_cps.extend(cps)
        tones.append(tone)
    return {"glyph": glyph, "name": name, "parts": parts,
            "cps": all_cps, "tone": tones[0] if tones else 0,
            "tones": tones}


def render(e, vs16=False):
    out = []
    for i, (cps, tone, gender) in enumerate(e["parts"]):
        if i:
            out.append(0x200D)
        for j, cp in enumerate(cps):
            if j:
                out.append(0x200D)
            out.append(cp)
            if vs16 and cp < 0x1F000:
                out.append(0xFE0F)
            if j == 0 and tone:
                out.append(0x1F3FA + tone)
        if gender:
            out.append(0x200D)
            out.append(0x2642 if gender == "M" else 0x2640)
            if vs16:
                out.append(0xFE0F)
    return "".join(chr(c) for c in out).encode("utf-8")


def base_bytes(e):
    return "".join(chr(c) for c in e["cps"]).encode("utf-8")


EMOJIS = [parse(*line.split("|", 1)) for line in ROWS]
assert len(EMOJIS) == 256, len(EMOJIS)
FULL = EMOJIS
ARM_A = EMOJIS[0::2]
ARM_B = EMOJIS[1::2]
PAIRSWAP = [EMOJIS[i + 1] if i % 2 == 0 else EMOJIS[i - 1]
            for i in range(256)]
SEQ7 = [FULL, FULL[::-1], ARM_A, ARM_B, ARM_A + ARM_B, ARM_B + ARM_A,
        PAIRSWAP]
SEQ6 = SEQ7[:6]
SEQ4 = [FULL, FULL[::-1], ARM_A, ARM_B]

_, R_VAL, S_VAL = oracle.decode_signature()
# z of the documented signed-text variant: recovery route only, the
# k-check below (point.x == r) does not depend on the open layout.
Z_VAL = oracle.message_z(oracle.SIGNED_TEXT)
assert S_VAL.to_bytes(9, "big") == S_BYTES

SEEN = set()
STATS = {}
MULS = 0
HITS = 0


def check(family, x):
    """One mul checks x as d (compress == target) and as k (x-coord == r)."""
    global MULS, HITS
    st = STATS.setdefault(family, [0, 0, 0])  # generated, unique, hits
    st[0] += 1
    x %= oracle.N
    if x == 0 or x in SEEN:
        return
    SEEN.add(x)
    st[1] += 1
    MULS += 1
    point = oracle.mul_jac(x)
    if oracle.compress(point) == oracle.TARGET_PUBKEY or point[0] == R_VAL:
        HITS += 1
        st[2] += 1
        print(f"HIT family={family}")


def window(stream, offset):
    """32-byte cyclic window (streams shorter than offset+32 tile)."""
    return bytes(stream[(offset + i) % len(stream)] for i in range(32))


def offsets(stream):
    n = len(stream)
    return [0, 32, n // 2 - 16, n - 32] + list(S_BYTES)


def check_windows(family, stream, offs):
    for off in offs:
        w = window(stream, off)
        check(family, int.from_bytes(w, "big"))
        check(family, int.from_bytes(w[::-1], "big"))  # inside-out


def family_a():
    # UTF-8 byte streams: 7 orders x {reconstructed, base-only} variants,
    # plus VS16 variant for full/reversed. Offsets: start, +32, centre
    # (arm boundary region), end, and each of the 9 s-bytes. Both byte
    # orders. (7*2+2) streams * 13 offsets * 2 = 416.
    for seq in SEQ7:
        for make in (lambda e: render(e), base_bytes):
            stream = b"".join(make(e) for e in seq)
            check_windows("a_utf8", stream, offsets(stream))
    for seq in (FULL, FULL[::-1]):
        stream = b"".join(render(e, vs16=True) for e in seq)
        check_windows("a_utf8", stream, offsets(stream))


def family_b():
    # Codepoint low byte (== codepoint mod 256): first codepoint per
    # emoji, and all codepoints. 7 orders * 2 streams * 13 * 2 = 364.
    for seq in SEQ7:
        stream = bytes(e["cps"][0] & 0xFF for e in seq)
        check_windows("b_cp_low", stream, offsets(stream))
        stream = bytes(cp & 0xFF for e in seq for cp in e["cps"])
        check_windows("b_cp_low", stream, offsets(stream))


def pack3(vals, msb_first):
    bits = []
    for v in vals:
        b = [(v >> 2) & 1, (v >> 1) & 1, v & 1]
        bits.extend(b if msb_first else b[::-1])
    while len(bits) % 8:
        bits.append(0)
    return bytes(int("".join(str(x) for x in bits[i:i + 8]), 2)
                 for i in range(0, len(bits), 8))


def base_n(vals, base):
    x = 0
    for v in vals:
        x = x * base + v
    return x


def family_c():
    # Skin tones 0..5: 6 orders * 11 constructions = 66.
    for seq in SEQ6:
        tones = [e["tone"] for e in seq]
        flat = [t for e in seq for t in e["tones"]]
        check("c_tones", base_n(tones, 6))
        check("c_tones", base_n(tones[::-1], 6))
        check("c_tones", base_n([t + 1 for t in tones], 7))
        check("c_tones", base_n([t for t in tones if t], 6))
        check("c_tones", base_n(flat, 6))
        for msb in (True, False):
            packed = pack3(tones, msb)
            for off in (0, len(packed) // 2 - 16, len(packed) - 32):
                check("c_tones", int.from_bytes(window(packed, off), "big"))


def family_d():
    # Duplicates / distinct: 4 orders * 5 streams * 3 offsets * 2 = 120.
    for seq in SEQ4:
        for key in ("glyph", "base"):
            seen, dup_pos, first_pos, counts = {}, [], [], []
            for i, e in enumerate(seq):
                k = e["glyph"] if key == "glyph" else tuple(e["cps"])
                if k in seen:
                    dup_pos.append(i)
                    counts[seen[k]] += 1
                else:
                    seen[k] = len(first_pos)
                    first_pos.append(i)
                    counts.append(1)
            streams = [bytes(p & 0xFF for p in dup_pos),
                       bytes(p & 0xFF for p in first_pos),
                       bytes(c & 0xFF for c in counts)]
            if key == "glyph":
                gaps = [dup_pos[i + 1] - dup_pos[i]
                        for i in range(len(dup_pos) - 1)]
                streams.append(bytes(g & 0xFF for g in gaps))
            else:
                streams = streams[:1]  # base-identity duplicate positions
            for stream in streams:
                stream = stream or b"\x00"
                n = len(stream)
                check_windows("d_dup", stream, [0, n // 2 - 16, n - 32])


def tile(data):
    return bytes(data[i % len(data)] for i in range(32))


def family_e():
    # s-byte-selected 9 emojis: 4 orders * 2 index conventions
    # (idx = s_byte, idx = s_byte-1, both mod len) * 2 s-orders
    # * 4 tilings to 32 bytes = 64.
    for seq in SEQ4:
        for shift in (0, -1):
            for s_seq in (S_BYTES, S_BYTES[::-1]):
                sel = [seq[(b + shift) % len(seq)] for b in s_seq]
                utf8 = b"".join(render(e) for e in sel)
                check("e_s9", int.from_bytes(tile(utf8), "big"))
                check("e_s9", int.from_bytes(tile(utf8[::-1]), "big"))
                check("e_s9", int.from_bytes(
                    tile(bytes(e["cps"][0] & 0xFF for e in sel)), "big"))
                names = "".join(e["name"] for e in sel).encode()
                check("e_s9", int.from_bytes(tile(names), "big"))


def family_f():
    # Names: 4 orders * 3 streams (name initial, word initials,
    # full names no spaces) * 3 offsets * 2 byte orders = 72.
    for seq in SEQ4:
        streams = [
            "".join(e["name"][0] for e in seq).encode(),
            "".join(w[0] for e in seq for w in e["name"].split()
                    if w[0].isalpha()).encode(),
            "".join(e["name"].replace(" ", "") for e in seq).encode(),
        ]
        for stream in streams:
            n = len(stream)
            check_windows("f_names", stream, [0, n // 2 - 16, n - 32])


def family_g():
    # Sort permutation: 4 orders * 2 (order-that-sorts, rank-of-each)
    # * 3 offsets * 2 byte orders = 48. Sort key: codepoints, glyph.
    for seq in SEQ4:
        order = sorted(range(len(seq)),
                       key=lambda i: (seq[i]["cps"], seq[i]["glyph"]))
        rank = [0] * len(seq)
        for pos, idx in enumerate(order):
            rank[idx] = pos
        for perm in (order, rank):
            stream = bytes(p & 0xFF for p in perm)
            n = len(stream)
            check_windows("g_perm", stream, [0, n // 2 - 16, n - 32])


def main():
    global MULS
    # Negative/positive control: mul_jac(1) must compress to the known
    # generator point, and d=1 must be rejected against the target.
    MULS += 1
    g_point = oracle.mul_jac(1)
    g_comp = oracle.compress(g_point).hex()
    control_ok = (g_comp == "0279be667ef9dcbbac55a06295ce870b07029bfcdb"
                            "2dce28d959f2815b16f81798"
                  and oracle.compress(g_point) != oracle.TARGET_PUBKEY)
    print(f"control_ok={control_ok} rows={len(EMOJIS)} "
          f"armA={len(ARM_A)} armB={len(ARM_B)}")
    assert control_ok
    for fn in (family_a, family_b, family_c, family_d, family_e,
               family_f, family_g):
        fn()
    total_gen = total_uniq = 0
    for fam in sorted(STATS):
        gen, uniq, hits = STATS[fam]
        total_gen += gen
        total_uniq += uniq
        print(f"family={fam} generated={gen} unique={uniq} hits={hits}")
    print(f"total_generated={total_gen} total_unique={total_uniq} "
          f"oracle_muls={MULS} mul_cap=1500 hits={HITS}")
    assert MULS <= 1500
    if HITS:
        print("HIT")
    else:
        print("hits=0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
