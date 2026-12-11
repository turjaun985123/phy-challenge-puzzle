#!/usr/bin/env python3
"""Seat 008: meta-clues.

Clues in scope (author statements unless labelled second-hand):
  - "gvonys fhelucrM kbZ"      2026-09-05, framed as wake-up-or-confuse-LLMs
  - "This is a hint."          2026-09-23, whole post
  - cracking face emoji        2026-10-07 (U+1FAEB, Emoji 18.0, approved
                               2026-09; see FINDINGS.md for sources)
  - think outside the box      2026-11-18 (U+1F914 U+1F4E6)
  - shuffle + repeat/rotate    2026-08-17, DELETED post, second-hand report
                               (U+1F500 U+1F504)
  - "hints are already inside-out" 2026-07-23; ASCII 8 / cat / J incident

Method: systematic classical decoding of the meta-clue scored against a
small embedded English + puzzle-vocabulary dictionary; anagram / length /
case-pattern analysis; base64/base58 fragment decodes; byte-level mixes
with the 9 significant s bytes; then bounded candidate scalars (raw bytes,
no hashing of candidates, per author) oracle-checked as d directly and as
k via d = (s*k - z)/r mod n for documented signed-text z variants.
Prints attempt counts and hits=0 / HIT only. Never prints a scalar.
Deterministic, pure stdlib, no network.
"""
import base64
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "tools"))
import oracle  # noqa: E402

META = "gvonys fhelucrM kbZ"
S_BYTES = bytes.fromhex("5b890b292ba1abd9b1")  # 9 significant s bytes

DICT = set("""
the of and a to in is you that it he was for on are as with his they i at be
this have from or one had by word but not what all were we when your can said
there use an each which she do how their if will up other about out many then
them these so some her would make like him into time has look two more write
go see number no way could people my than first water been call who oil its
now find long down day did get come made may part over new sound take only
little work know place year live me back give most very after thing our just
name good sentence man think say great where help through much before line
right too mean old any same tell boy follow came want show also around form
three small set put end does another large must big even such because turn
here why ask went men read need land different home us move try kind hand
picture again change off play spell air away animal house point page letter
mother answer found study still learn should world high every near add food
between own below country plant last school father keep tree never start city
earth eye light thought head under story saw left few while along might close
something seem next hard open example begin life always those both paper
together got group often run inside outside hint hints wake confuse puzzle
spiral emoji emojis grey gray skin tone tones golden angle phyllotaxis phylo
modular values fractional reserve private key recovery spacestamps measuring
proof equivalence chain network minimal structure bitcoin satoshi whitepaper
cracking face shuffle repeat rotate box think cat backspace signature nonce
scalar point curve order index indices order arm arms coin gold redrawn
normalization equivalent classes hash hashing loose ends direct indirect
clues clue plain sight useless information logical contained easier smart
approach milliseconds kangaroo deleted second hand report author community
fulcrum block synergy synchron golden ratio fibonacci sunflower seeds
""".split())

PUZZLE_PHRASES = [
    "modular values", "fractional reserve", "private key recovery",
    "phylo based", "proof of equivalence", "minimal structure",
    "spacestamps", "carefully measuring", "no loose ends", "no hashing",
    "inside out", "hints are inside out", "think outside the box",
    "outside the box", "this is a hint", "cracking face", "wake up",
    "confuse your llms", "plain sight", "golden spiral", "golden angle",
    "skin tones", "grey emojis", "shuffle repeat", "shuffle rotate",
    "the chain serves the chain", "prevent private key recovery",
    "peer to peer network", "worst weekly fall", "bearish cycle",
    "loose ends", "direct and indirect clues", "cannot be solved",
]
VOCAB = sorted(set(w for p in PUZZLE_PHRASES for w in p.split()) |
               set(oracle.SIGNED_TEXT.lower().replace("-", " ").split()))

attempts = Counter()
scored = []          # (score, method, text)
candidate_strings = []   # byte strings, priority order, for scalar checks


def score(text):
    toks = [t.strip(".,;:!?()[]'\"").lower() for t in text.split()]
    toks = [t for t in toks if t.isalpha()]
    if not toks:
        return -10
    s = sum(len(t) ** 2 for t in toks if t in DICT)
    letters = "".join(toks)
    vowels = sum(c in "aeiou" for c in letters)
    if letters and not (0.2 <= vowels / len(letters) <= 0.6):
        s -= 5
    return s


def record(method, text):
    attempts[method.split(":")[0]] += 1
    scored.append((score(text), method, text))


def add_candidate(data):
    if isinstance(data, str):
        data = data.encode()
    if data and data not in candidate_strings:
        candidate_strings.append(data)


def shift_char(c, k):
    if "a" <= c <= "z":
        return chr((ord(c) - 97 + k) % 26 + 97)
    if "A" <= c <= "Z":
        return chr((ord(c) - 65 + k) % 26 + 65)
    return c


def caesar(text, k):
    return "".join(shift_char(c, k) for c in text)


# ---------------------------------------------------------------- meta clue
print("== meta-clue structure ==")
words = META.split()
letters = META.replace(" ", "")
print("text=%r lengths=%s letters=%d distinct=%d all_distinct=%s"
      % (META, [len(w) for w in words], len(letters),
         len(set(letters.lower())), len(set(letters.lower())) == len(letters)))
print("capitals=%s" % [(i, c) for i, c in enumerate(META) if c.isupper()])
print("a1z26=%s" % [ord(c.lower()) - 96 for c in letters])
print("ascii=%s" % [ord(c) for c in META])
print("sorted_letters=%s" % "".join(sorted(letters.lower())))

# length pattern 6-7-3 against signed-text trigrams and puzzle phrases
signed_words = [w.strip(".,").lower()
                for w in oracle.SIGNED_TEXT.replace("-", " ").split()]
pattern = [len(w) for w in words]
matches = []
for i in range(len(signed_words) - 2):
    tri = signed_words[i:i + 3]
    if [len(w) for w in tri] == pattern:
        matches.append(" ".join(tri))
for p in PUZZLE_PHRASES:
    if [len(w) for w in p.split()] == pattern:
        matches.append(p)
attempts["length_pattern"] += len(signed_words) + len(PUZZLE_PHRASES)
print("length pattern %s matches in signed text / phrases: %s"
      % (pattern, matches if matches else "none"))

# Caesar (all 25), Atbash, affine (all 312), reversals / inside-out
for k in range(1, 26):
    record("caesar:%+d" % k, caesar(META, k))
record("atbash", "".join(
    chr(219 - ord(c)) if "a" <= c <= "z" else
    chr(155 - ord(c)) if "A" <= c <= "Z" else c for c in META))
for a in (1, 3, 5, 7, 9, 11, 15, 17, 19, 21, 23, 25):
    ainv = pow(a, -1, 26)
    for b in range(26):
        out = []
        for c in META:
            if c.isalpha():
                base = 65 if c.isupper() else 97
                out.append(chr((ainv * (ord(c) - base - b)) % 26 + base))
            else:
                out.append(c)
        record("affine:a=%d,b=%d" % (a, b), "".join(out))
record("reverse:whole", META[::-1])
record("reverse:each_word", " ".join(w[::-1] for w in words))
record("reverse:word_order", " ".join(words[::-1]))
record("reverse:word_order+each", " ".join(w[::-1] for w in words[::-1]))
record("inside_out:halves_swap",
       letters[len(letters) // 2:] + letters[:len(letters) // 2])
record("inside_out:even_odd", letters[::2] + " " + letters[1::2])
record("inside_out:odd_even", letters[1::2] + " " + letters[::2])

# Vigenere with bounded puzzle-phrase keys, both directions
KEYS = ["phy", "phyllotaxis", "cat", "hint", "insideout", "spiral",
        "emoji", "ktimesg", "modular", "fractional", "equivalence",
        "minimal", "structure", "golden", "cracking", "shuffle",
        "repeat", "rotate", "box", "wakeup", "confuse", "llm", "grey",
        "skin", "tone", "proof", "chain", "network", "bitcoin",
        "satoshi", "whitepaper", "face", "outside", "think"]
for key in KEYS:
    for sign, tag in ((1, "vig_dec"), (-1, "vig_enc")):
        out, j = [], 0
        for c in META:
            if c.isalpha():
                out.append(shift_char(c, sign * (ord(key[j % len(key)]) - 97)))
                j += 1
            else:
                out.append(c)
        record("%s:%s" % (tag, key), "".join(out))

# keyboard shifts (QWERTY rows, wrap) and layout conversions
ROWS = ["1234567890", "qwertyuiop", "asdfghjkl", "zxcvbnm"]


def kb_shift(text, delta):
    out = []
    for c in text:
        low, done = c.lower(), False
        for row in ROWS:
            if low in row:
                ch = row[(row.index(low) + delta) % len(row)]
                out.append(ch.upper() if c.isupper() else ch)
                done = True
                break
        if not done:
            out.append(c)
    return "".join(out)


record("keyboard:left", kb_shift(META, -1))
record("keyboard:right", kb_shift(META, 1))
record("keyboard:left2", kb_shift(META, -2))
record("keyboard:right2", kb_shift(META, 2))

DVORAK = dict(zip("qwertyuiop[]asdfghjkl;'zxcvbnm,./",
                  "',.pyfgcrl/=aoeuidhtns-;qjkxbmwvz"))
COLEMAK = dict(zip("qwertyuiopasdfghjkl;zxcvbnm",
                   "qwfpgjluy;arstdhneiozxcvbkm"))
for name, table in (("dvorak", DVORAK), ("colemak", COLEMAK)):
    for direction, mp in (("fwd", table),
                          ("inv", {v: k for k, v in table.items()})):
        out = []
        for c in META:
            ch = mp.get(c.lower(), c.lower())
            out.append(ch.upper() if c.isupper() else ch)
        record("layout:%s_%s" % (name, direction), "".join(out))

# anagram checks vs puzzle vocabulary (exact multiset, then closest phrases)
anagram_hits = []
for w in words:
    for v in VOCAB:
        attempts["anagram_word"] += 1
        if len(v) == len(w) and Counter(v) == Counter(w.lower()):
            anagram_hits.append((w, v))
whole = Counter(letters.lower())
closest = []
for p in PUZZLE_PHRASES + [" ".join(signed_words[i:i + 3])
                           for i in range(len(signed_words) - 2)]:
    attempts["anagram_phrase"] += 1
    pc = Counter(p.replace(" ", ""))
    if pc == whole:
        anagram_hits.append((META, p))
    closest.append((sum((whole - pc).values()) + sum((pc - whole).values()), p))
closest.sort()
print("anagram exact hits: %s" % (anagram_hits if anagram_hits else "none"))
print("closest phrases by letter-multiset distance: %s" % closest[:5])

# a1z26 values as indices into signed-text words / letters
vals = [ord(c.lower()) - 96 for c in letters]
for base in (0, 1):
    picked = [signed_words[v - base] for v in vals
              if 0 <= v - base < len(signed_words)]
    record("a1z26_index_words:base%d" % base, " ".join(picked))
    picked_l = [oracle.SIGNED_TEXT[v - base] for v in vals
                if 0 <= v - base < len(oracle.SIGNED_TEXT)]
    record("a1z26_index_chars:base%d" % base, "".join(picked_l))

# base64 / base58 / base32 fragment decodes
B58 = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"


def b58decode(text):
    n = 0
    for c in text:
        n = n * 58 + B58.index(c)
    return n.to_bytes((n.bit_length() + 7) // 8, "big")


for label, frag in (("whole_nospace", letters),) + tuple(
        ("word%d" % i, w) for i, w in enumerate(words)):
    attempts["base_decode"] += 3
    try:
        pad = "=" * (-len(frag) % 4)
        raw = base64.b64decode(frag + pad, validate=False)
        print("b64 %s -> %s printable=%s"
              % (label, raw.hex(),
                 all(32 <= x < 127 for x in raw)))
        add_candidate(raw)
    except Exception as exc:  # fragment may not be valid b64
        print("b64 %s failed: %s" % (label, type(exc).__name__))
    try:
        raw = b58decode(frag)
        print("b58 %s -> %s printable=%s"
              % (label, raw.hex(), all(32 <= x < 127 for x in raw)))
        add_candidate(raw)
    except Exception as exc:
        print("b58 %s failed: %s" % (label, type(exc).__name__))
    try:
        up = frag.upper()
        raw = base64.b32decode(up + "=" * (-len(up) % 8))
        print("b32 %s -> %s printable=%s"
              % (label, raw.hex(), all(32 <= x < 127 for x in raw)))
        add_candidate(raw)
    except Exception as exc:
        print("b32 %s failed: %s" % (label, type(exc).__name__))

# ASCII-code operations and mixes with the 9 s bytes
record("ascii_mod26", "".join(chr(ord(c) % 26 + 97) for c in letters))
record("ascii_mod26_rev", "".join(chr(122 - ord(c) % 26) for c in letters))
for sign, tag in ((1, "s_shift_plus"), (-1, "s_shift_minus")):
    out, j = [], 0
    for c in META:
        if c.isalpha():
            out.append(shift_char(c, sign * (S_BYTES[j % 9] % 26)))
            j += 1
        else:
            out.append(c)
    record(tag, "".join(out))
meta_bytes = META.encode()
for tag, fn in (("xor_s", lambda x, y: x ^ y),
                ("sub_s", lambda x, y: (x - y) % 256),
                ("add_s", lambda x, y: (x + y) % 256)):
    raw = bytes(fn(b, S_BYTES[i % 9]) for i, b in enumerate(meta_bytes))
    attempts["byte_mix_s"] += 1
    print("%s meta bytes -> %s printable=%s"
          % (tag, raw.hex(), all(32 <= x < 127 for x in raw)))
    add_candidate(raw)
for key in (b"hint", b"phy", b"cat", b"insideout"):
    raw = bytes(b ^ key[i % len(key)] for i, b in enumerate(meta_bytes))
    attempts["byte_xor_key"] += 1
    print("xor %s -> %s printable=%s"
          % (key.decode(), raw.hex(), all(32 <= x < 127 for x in raw)))
    add_candidate(raw)

scored.sort(key=lambda t: (-t[0], t[1], t[2]))
print("== top decodings (score, method, text) ==")
for s, method, text in scored[:15]:
    print("score=%d %s %r" % (s, method, text))
dict_hit_texts = [t for s, m, t in scored if s >= 9]
print("decodings with >=1 long dictionary word (score>=9): %d"
      % len(dict_hit_texts))

# ------------------------------------------------------- "This is a hint."
print("== 'This is a hint.' ==")
hint = "This is a hint."
print("len=%d len_no_period=%d words=%s pgp_plaintext_len=2 (period+LF)"
      % (len(hint), len(hint) - 1, [len(w) for w in hint.split()]))
for variant in (hint, hint + "\n", hint[:-1], hint.lower(), hint.upper(),
                "thisisahint", "hint", ".\n", ".", "\n"):
    add_candidate(variant)
    attempts["hint_variant"] += 1
record("hint_reverse", hint[::-1])

# ------------------------------------------------------- cracking face etc.
print("== emoji clues ==")
EMOJI = [
    ("cracking_face U+1FAEB", 0x1FAEB),
    ("distorted_face U+1FAEA", 0x1FAEA),
    ("shaking_face U+1FAE8", 0x1FAE8),
    ("melting_face U+1FAE0", 0x1FAE0),
    ("face_with_bags U+1FAE9", 0x1FAE9),
    ("thinking U+1F914", 0x1F914),
    ("package_box U+1F4E6", 0x1F4E6),
    ("shuffle U+1F500", 0x1F500),
    ("repeat U+1F504", 0x1F504),
    ("cat U+1F408", 0x1F408),
]
for name, cp in EMOJI:
    ch = chr(cp)
    utf8 = ch.encode("utf-8")
    utf16 = ch.encode("utf-16-be")
    print("%s utf8=%s utf16be=%s" % (name, utf8.hex(), utf16.hex()))
    for data in (utf8, utf16, name.split()[0].encode(),
                 cp.to_bytes(3, "big"), cp.to_bytes(4, "big"),
                 str(cp).encode(), ("%x" % cp).encode()):
        add_candidate(data)
        attempts["emoji_candidate"] += 1
for phrase in ("cracking face", "breaking", "crumbling", "masking",
               "resilience", "reveal", "tension", "transformation",
               "think outside the box", "outside the box"):
    add_candidate(phrase)
    attempts["emoji_keyword"] += 1
# combined emoji sequences as published / reported
for seq in ("\U0001F914\U0001F4E6", "\U0001F500\U0001F504",
            "\U0001F504\U0001F500", "\U0001FAEB\U0001F500\U0001F504"):
    add_candidate(seq)
    attempts["emoji_sequence"] += 1

# shuffle/repeat semantics applied to the 9 s bytes (literal constructions;
# permutation theory belongs to seats 003/004)
s_constructions = []
for rot in range(9):
    s_constructions.append(("s_rotate_%d" % rot, S_BYTES[rot:] + S_BYTES[:rot]))
s_constructions += [
    ("s_repeat_to_32", (S_BYTES * 4)[:32]),
    ("s_reverse", S_BYTES[::-1]),
    ("s_reverse_repeat_32", (S_BYTES[::-1] * 4)[:32]),
    ("s_even_odd", S_BYTES[::2] + S_BYTES[1::2]),
    ("s_odd_even", S_BYTES[1::2] + S_BYTES[::2]),
    ("s_riffle", bytes(x for pair in zip(S_BYTES[:5], S_BYTES[4:])
                       for x in pair)[:9]),
    ("s_sorted", bytes(sorted(S_BYTES))),
    ("s_xor_shuffle_repeat_codepoints",
     bytes(b ^ (0x1F500 >> (8 * (i % 3))) & 0xFF
           for i, b in enumerate(S_BYTES))),
]
for name, data in s_constructions:
    print("%s -> %s" % (name, data.hex()))
    add_candidate(data)
    attempts["s_construction"] += 1

# ASCII 8 / cat / J incident
for data in (b"\x08", b"J", b"cat", b"CAT", b"\x08J", b"J\x08",
             META.replace("M", "").encode(), META.replace("Z", "").encode(),
             META[:-1].encode(), META[1:].encode()):
    add_candidate(data)
    attempts["cat_j_variant"] += 1

# raw meta clue + top decodings + dictionary-hit decodings as candidates
for variant in (META, letters, META.lower(), META.upper(), META[::-1],
                " ".join(w[::-1] for w in words)):
    add_candidate(variant)
    attempts["meta_raw_variant"] += 1
for s, method, text in scored[:30]:
    add_candidate(text)
    attempts["top_decoding_candidate"] += 1
for text in dict_hit_texts[:30]:
    add_candidate(text)
    attempts["dict_hit_candidate"] += 1
for m in matches:
    add_candidate(m)

candidate_strings = candidate_strings[:240]
print("candidate byte strings: %d" % len(candidate_strings))

# ------------------------------------------------------------ oracle checks
# Expansions: raw BE/LE int, repeat-to-32, pad-right-to-32, reversed bytes.
# No hashing of candidates (author: no hashing). k-derivation uses the
# puzzle's own signed-message digest z for documented text variants only.
_, r_sig, s_sig = oracle.decode_signature()
r_inv = oracle.inv(r_sig, oracle.N)
z_variants = [(name, oracle.message_z(text))
              for name, text in oracle.text_variants()][:3]
print("z variants for k-derivation: %s" % [n for n, _ in z_variants])

scalars = set()
for data in candidate_strings:
    expansions = [
        int.from_bytes(data, "big"),
        int.from_bytes(data, "little"),
        int.from_bytes((data * (32 // len(data) + 1))[:32], "big"),
        int.from_bytes(data[:32].ljust(32, b"\x00"), "big"),
        int.from_bytes(data[::-1], "big"),
    ]
    attempts["scalar_expansion"] += len(expansions)
    scalars.update(x % oracle.N for x in expansions)
for data in candidate_strings[:120]:
    k = int.from_bytes(data, "big") % oracle.N
    for _name, z in z_variants:
        attempts["k_derivation"] += 1
        scalars.add((s_sig * k - z) * r_inv % oracle.N)
scalars.discard(0)
print("unique candidate scalars to check: %d" % len(scalars))
assert len(scalars) < 2000, "oracle budget exceeded"

hits = 0
mul_calls = 0
for d in scalars:
    mul_calls += 1
    pt = oracle.mul_jac(d)
    if pt is not None and oracle.compress(pt) == oracle.TARGET_PUBKEY:
        hits += 1
print("attempts by family: %s" % dict(sorted(attempts.items())))
print("total attempts=%d oracle_mul_jac_calls=%d hits=%d"
      % (sum(attempts.values()), mul_calls, hits))
if hits:
    print("HIT count=%d (value withheld by law)" % hits)
else:
    print("hits=0")
sys.exit(0)
