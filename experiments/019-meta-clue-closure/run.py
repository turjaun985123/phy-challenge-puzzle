#!/usr/bin/env python3
"""Seat 019: bounded closure of meta-clue 'gvonys fhelucrM kbZ'.

Pre-registered decision rule (see FINDINGS.md): ELEVATE only if at least
one trigger fires -- (T1) a decoding with >=2 dictionary tokens of length
>=3 covering >=10 letters, or one dictionary token of length >=7;
(T2) a base64 completion whose decode is all-printable AND contains a
dictionary word of length >=4; (T3) an exact acrostic match in the OP
text; (T4) an exact anagram cover of the 16 letters (or 16+1 / 16-1
letters) by dictionary words; (T5) an oracle hit as d (target pubkey)
or as k (x(k*G) mod n == r, the z-free nonce test).
Otherwise the verdict printed is CLOSE-AS-BAIT.

Families: Caesar/ROT/affine/Atbash/reverse/keyboard/layout/grid
transposition decodings scored for English; anagram exact-cover search;
base64-fragment interpretations incl. missing-char insertion (the
signature J incident analogue), deletion and substitution completions,
base58/base32/base85; initials/acrostic vs OP text; byte values of the
meta-clue as s-like indices into the 256-emoji transcription, resulting
low-byte/UTF-8 streams tested as k and as d; cracking-face (U+1FAEB)
timing, transcription scan, masking/reveal semantics as instruction.

Laws: pure stdlib, deterministic, no network, no hashing of candidates.
A hit prints HIT and a count only, never a scalar value.
"""
import base64
import csv
import datetime
import itertools
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "tools"))
import oracle  # noqa: E402

META = "gvonys fhelucrM kbZ"
WORDS = META.split()
LETTERS = META.replace(" ", "")
S_BYTES = bytes.fromhex("5b890b292ba1abd9b1")
CLAIMED_BODY = bytes.fromhex(
    "1dffd7ff0d400f0afcc3fdcefc0d400f0da10f3a390f77ff0d400f68fe0d080f")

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
scalar point curve index indices arm arms coin gold redrawn normalization
equivalent classes hash hashing loose ends direct indirect clues clue plain
sight useless information logical contained easier smart approach kangaroo
fulcrum block synergy synchron frozen glucose symbol chunk frenzy vocal
monkey monkey business silver copper bronze crimson velvet marble castle
bridge forest river ocean mountain valley desert island jungle meadow harbor
lantern mirror window garden kitchen bedroom village market school church
temple palace prison tower dungeon wizard dragon knight queen king prince
royal crown jewel treasure secret hidden reveal masking crumbling breaking
tension resilience transform cracking surface beneath beyond within without
across behind beside between through against toward around under above below
before after during since until while where which whose whom what when why
how all any both each few more most other some such only own same than too
very can will just should now public private public global local final first
second third fourth single double triple square circle triangle spiral curve
angle degree radian vector matrix scalar modulo prime factor product quotient
sum difference ratio fraction decimal binary octal symbol letter number digit
random shuffle rotate reverse forward backward upward downward inward outward
center centre middle edge corner border margin frame picture image photo
color colour bright dark light shadow shade tone hue grey black white red
green blue yellow orange purple pink brown golden silver bronze copper iron
steel glass stone wood paper plastic leather cotton wool silk linen velvet
happy angry sad joyful fearful brave clever stupid funny serious quiet loud
quick slow rapid swift steady stable fragile solid liquid frozen melted
boiling burning shining glowing sparkling cracking breaking bending twisting
turning spinning rolling sliding jumping running walking standing sitting
sleeping waking dreaming thinking knowing seeing hearing feeling touching
tasting smelling speaking writing reading counting measuring building making
breaking fixing opening closing locking unlocking hiding seeking finding
losing winning playing working resting waiting watching listening smiling
laughing crying shouting whispering singing dancing swimming flying falling
rising sinking floating drifting sailing driving riding climbing digging
planting growing harvesting cooking eating drinking hungry thirsty tired
strong weak heavy light thick thin wide narrow deep shallow high low long
short tall small large huge tiny giant micro macro mega ultra hyper super
extra ordinary special normal usual common rare unique single double triple
modern ancient future past present early late soon never always often
sometimes rarely seldom frequently usually generally normally basically
actually really truly simply merely hardly barely nearly almost quite rather
pretty fairly mostly mainly largely partly fully wholly partly together alone
apart aside away back forth forward home abroad indoors outdoors upstairs
downstairs everywhere nowhere somewhere anywhere everywhere nobody somebody
anybody everybody nothing something anything everything myself yourself
himself herself itself ourselves themselves whoever whatever whenever wherever
however therefore moreover furthermore nevertheless otherwise meanwhile instead
besides finally initially recently currently previously eventually suddenly
gradually immediately directly indirectly carefully quickly slowly quietly
loudly happily sadly angrily bravely cleverly foolishly seriously jokingly
""".split())
TRIGRAMS = ("the and ing ion ent her for tha nth int ere tio ter est ers ati "
            "hat ate all eth hes ver him ten men ons eed rea res com per "
            "eve pro eve ill ine era our con eve eve").split()

attempts = Counter()
scored = []          # (score, cover, method, text)
triggers = []


def score_text(text):
    toks = [t.strip(".,;:!?()[]'\"").lower() for t in text.split()]
    toks = [t for t in toks if t.isalpha()]
    if not toks:
        return -10, 0
    hits = [t for t in toks if t in DICT]
    s = sum(len(t) ** 2 for t in hits)
    cover = sum(len(t) for t in hits if len(t) >= 3)
    letters = "".join(toks)
    s += 3 * sum(letters.count(g) for g in set(TRIGRAMS))
    vowels = sum(c in "aeiou" for c in letters)
    if letters and not (0.2 <= vowels / len(letters) <= 0.6):
        s -= 5
    return s, cover


def record(method, text):
    attempts[method.split(":")[0]] += 1
    s, cover = score_text(text)
    scored.append((s, cover, method, text))
    toks = [t.lower() for t in text.split() if t.isalpha()]
    long_hits = [t for t in toks if t in DICT and len(t) >= 3]
    if (len(long_hits) >= 2 and cover >= 10) or \
            any(t in DICT and len(t) >= 7 for t in toks):
        triggers.append("T1:" + method)


def shift_char(c, k):
    if "a" <= c <= "z":
        return chr((ord(c) - 97 + k) % 26 + 97)
    if "A" <= c <= "Z":
        return chr((ord(c) - 65 + k) % 26 + 65)
    return c


def caesar(text, k):
    return "".join(shift_char(c, k) for c in text)


print("== structure ==")
print("text=%r lengths=%s letters=%d distinct=%d vowels=%d capitals=%s"
      % (META, [len(w) for w in WORDS], len(LETTERS),
         len(set(LETTERS.lower())),
         sum(c in "aeiou" for c in LETTERS.lower()),
         [(i, c) for i, c in enumerate(META) if c.isupper()]))
print("initials=%s last_letters=%s a1z26=%s"
      % ("".join(w[0] for w in WORDS), "".join(w[-1] for w in WORDS),
         [ord(c.lower()) - 96 for c in LETTERS]))
print("ascii=%s" % [ord(c) for c in LETTERS])

# ------------------------------------------------- classical decodings
for k in range(1, 26):
    record("caesar:%+d" % k, caesar(META, k))
record("rot13", caesar(META, 13))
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
record("reverse:each_word", " ".join(w[::-1] for w in WORDS))
record("reverse:word_order", " ".join(WORDS[::-1]))
record("reverse:word_order_each", " ".join(w[::-1] for w in WORDS[::-1]))
record("inside_out:halves", LETTERS[8:] + " " + LETTERS[:8])
record("inside_out:even_odd", LETTERS[::2] + " " + LETTERS[1::2])
record("inside_out:odd_even", LETTERS[1::2] + " " + LETTERS[::2])
record("case_swap", META.swapcase())
record("lower", META.lower())
record("upper", META.upper())
record("sorted_letters", "".join(sorted(LETTERS.lower())))
# masking / reveal readings: capitals only, lowercase only, vowels only...
record("mask:capitals_only", "".join(c for c in META if c.isupper()))
record("mask:lowercase_only", "".join(c for c in META if c.islower()))
record("mask:vowels_only", "".join(c for c in META if c.lower() in "aeiou"))
record("mask:consonants_only",
       "".join(c for c in META if c.isalpha() and c.lower() not in "aeiou"))
record("mask:first_last", "".join(w[0] + w[-1] for w in WORDS))

# keyboard shifts: horizontal, vertical, layouts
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


def kb_vertical(text, delta):
    out = []
    for c in text:
        low, done = c.lower(), False
        for ri, row in enumerate(ROWS):
            if low in row:
                r2 = min(max(ri + delta, 0), len(ROWS) - 1)
                ch = ROWS[r2][min(row.index(low), len(ROWS[r2]) - 1)]
                out.append(ch.upper() if c.isupper() else ch)
                done = True
                break
        if not done:
            out.append(c)
    return "".join(out)


for d in (-2, -1, 1, 2):
    record("keyboard_h:%+d" % d, kb_shift(META, d))
for d in (-1, 1):
    record("keyboard_v:%+d" % d, kb_vertical(META, d))
DVORAK = dict(zip("qwertyuiop[]asdfghjkl;'zxcvbnm,./",
                  "',.pyfgcrl/=aoeuidhtns-;qjkxbmwvz"))
COLEMAK = dict(zip("qwertyuiopasdfghjkl;zxcvbnm",
                   "qwfpgjluy;arstdhneiozxcvbkm"))
AZERTY = dict(zip("qwertyuiopasdfghjkl;zxcvbnm",
                  "azertyuiopqsdfghjklmwxcvbn"))
QWERTZ = dict(zip("qwertyuiopasdfghjkl;zxcvbnm",
                  "qwertzuiopasdfghjklyxcvbnm"))
for name, table in (("dvorak", DVORAK), ("colemak", COLEMAK),
                    ("azerty", AZERTY), ("qwertz", QWERTZ)):
    for direction, mp in (("fwd", table),
                          ("inv", {v: k for k, v in table.items()})):
        out = []
        for c in META:
            ch = mp.get(c.lower(), c.lower())
            out.append(ch.upper() if c.isupper() else ch)
        record("layout:%s_%s" % (name, direction), "".join(out))

# 4x4 grid transpositions: all column perms, all row perms, spiral reads
grid = [LETTERS[i * 4:(i + 1) * 4] for i in range(4)]


def spaced(s):
    return s[:6] + " " + s[6:13] + " " + s[13:]


for perm in itertools.permutations(range(4)):
    record("grid_cols:%s" % "".join(map(str, perm)),
           spaced("".join(grid[r][c] for c in perm for r in range(4))))
    record("grid_rows:%s" % "".join(map(str, perm)),
           spaced("".join(grid[r] for r in perm)))
spiral = []
seen = set()
r, c, dr, dc = 0, 0, 0, 1
for _ in range(16):
    spiral.append(grid[r][c])
    seen.add((r, c))
    nr, nc = r + dr, c + dc
    if not (0 <= nr < 4 and 0 <= nc < 4) or (nr, nc) in seen:
        dr, dc = dc, -dr
        nr, nc = r + dr, c + dc
    r, c = nr, nc
record("grid:spiral_in", spaced("".join(spiral)))
record("grid:spiral_out_inside_out", spaced("".join(spiral[::-1])))
record("grid:boustrophedon",
       spaced("".join(grid[i] if i % 2 == 0 else grid[i][::-1]
                      for i in range(4))))
record("grid:diagonals",
       spaced("".join(grid[r][c] for s in range(7)
                      for r in range(4) for c in range(4) if r + c == s)))
record("grid:transpose",
       spaced("".join(grid[r][c] for c in range(4) for r in range(4))))

# ------------------------------------------------- anagram exact cover
ANA_WORDS = sorted(w for w in DICT if 3 <= len(w) <= 10 and w.isalpha())
WORD_COUNT = {w: Counter(w) for w in ANA_WORDS}
BY_LETTER = {}
for w in ANA_WORDS:
    for ch in set(w):
        BY_LETTER.setdefault(ch, []).append(w)


def anagram_cover(pool, node_cap):
    """Exact cover of letter multiset pool by dictionary words.
    Returns (solutions capped at 5, nodes visited)."""
    solutions = []
    nodes = [0]

    def rec(remaining, chosen):
        if len(solutions) >= 5 or nodes[0] >= node_cap:
            return
        nodes[0] += 1
        if not remaining:
            solutions.append(tuple(chosen))
            return
        if len(chosen) >= 5:
            return
        # branch on the rarest remaining letter (fewest candidate words)
        ch = min(remaining, key=lambda x: len(BY_LETTER.get(x, [])))
        for w in BY_LETTER.get(ch, []):
            wc = WORD_COUNT[w]
            if all(remaining.get(k, 0) >= v for k, v in wc.items()):
                nxt = remaining.copy()
                for k, v in wc.items():
                    nxt[k] -= v
                    if nxt[k] == 0:
                        del nxt[k]
                rec(nxt, chosen + [w])
                if len(solutions) >= 5 or nodes[0] >= node_cap:
                    return

    rec(Counter(pool), [])
    return solutions, nodes[0]


pool = LETTERS.lower()
sol, nodes = anagram_cover(pool, 200000)
attempts["anagram_cover_nodes"] += nodes
print("anagram exact cover (16 letters): solutions=%s nodes=%d"
      % (sol if sol else "none", nodes))
if sol:
    triggers.append("T4:exact")
# one missing letter (J-incident analogue): add each a-z, incl. J itself
add_solutions = []
for extra in "abcdefghijklmnopqrstuvwxyz":
    s2, n2 = anagram_cover(pool + extra, 60000)
    attempts["anagram_cover_add1_nodes"] += n2
    if s2:
        add_solutions.append((extra, s2))
print("anagram cover with 1 added letter: %s"
      % (add_solutions if add_solutions else "none for any a-z"))
if add_solutions:
    triggers.append("T4:add1")
# one extra letter: delete each distinct letter
del_solutions = []
for i in range(len(pool)):
    s3, n3 = anagram_cover(pool[:i] + pool[i + 1:], 60000)
    attempts["anagram_cover_del1_nodes"] += n3
    if s3:
        del_solutions.append((pool[i], s3))
print("anagram cover with 1 deleted letter: %s"
      % (del_solutions if del_solutions else "none"))
if del_solutions:
    triggers.append("T4:del1")
# per-word anagrams
for w in WORDS:
    hits_w = [v for v in ANA_WORDS
              if len(v) == len(w) and Counter(v) == Counter(w.lower())]
    attempts["anagram_word"] += len(ANA_WORDS)
    print("word %r anagram dictionary hits: %s"
          % (w, hits_w if hits_w else "none"))

# ------------------------------------------------- base64 fragments
B64 = ("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
       "0123456789+/")
B64URL = B64[:62] + "-_"
candidate_bytes = []   # (label, bytes) priority order for oracle


def add_candidate(label, data):
    if data and all(data != d for _l, d in candidate_bytes):
        candidate_bytes.append((label, data))


def decode_score(raw):
    """(all_printable, english_score, has_dict_word_len>=4)"""
    if not raw:
        return False, -1, False
    printable = all(32 <= x < 127 for x in raw)
    if not printable:
        return False, -1, False
    text = raw.decode("ascii")
    s, _cover = score_text(text)
    toks = [t.strip(".,;:!?()[]'\"").lower() for t in text.split()]
    return True, s, any(t in DICT and len(t) >= 4 for t in toks)


def b64_try(frag, urlsafe=False):
    # Length 1 mod 4 can never decode; return empty (counted as a failed
    # attempt by callers) instead of raising binascii.Error. CI run
    # 48825584416 died here on the 17-letter whole-string fragment.
    pad = "=" * (-len(frag) % 4)
    fn = base64.urlsafe_b64decode if urlsafe else base64.b64decode
    try:
        return fn(frag + pad)
    except Exception:
        return b""


frag_results = []   # (score, label, hex) for printable decodes


def frag_record(label, raw):
    attempts["base_fragment"] += 1
    printable, s, has_word = decode_score(raw)
    if printable:
        frag_results.append((s, label, raw.hex()))
        if has_word and len(raw) >= 6:
            triggers.append("T2:" + label)
    return printable, s, has_word


whole_variants = [
    ("whole", LETTERS), ("whole_reverse", LETTERS[::-1]),
    ("whole_swapcase", LETTERS.swapcase()),
    ("whole_lower", LETTERS.lower()), ("whole_upper", LETTERS.upper()),
    ("whole_rot13", caesar(LETTERS, 13)),
    ("words_reversed_order", "".join(WORDS[::-1])),
    ("each_word_reversed", "".join(w[::-1] for w in WORDS)),
]
for label, frag in whole_variants:
    for urlsafe in (False, True):
        raw = b64_try(frag, urlsafe)
        frag_record("b64_%s%s" % (label, "_url" if urlsafe else ""), raw)
        add_candidate("b64_" + label, raw)
for i, w in enumerate(WORDS):
    for label, frag in (("word%d" % i, w), ("word%d_rev" % i, w[::-1])):
        for urlsafe in (False, True):
            raw = b64_try(frag, urlsafe)
            frag_record("b64_%s%s" % (label, "_url" if urlsafe else ""), raw)
            add_candidate("b64_" + label, raw)
# delete-1 whole (one extra char) and delete-1 per word
for i in range(len(LETTERS)):
    frag_record("b64_delete1_pos%d" % i,
                b64_try(LETTERS[:i] + LETTERS[i + 1:]))
# insert-1 into each word separately (missing-char completion)
best_insert = (-1, None, None)
j_best = (-1, None, None)
printable_insert = 0
for wi, w in enumerate(WORDS):
    for pos in range(len(w) + 1):
        for ch in B64:
            raw = b64_try(w[:pos] + ch + w[pos:])
            printable, s, has_word = frag_record(
                "b64_insert1_word%d" % wi, raw)
            if printable:
                printable_insert += 1
                if s > best_insert[0]:
                    best_insert = (s, "word%d pos%d ch%s" % (wi, pos, ch),
                                   raw.hex())
                if ch == "J" and s > j_best[0]:
                    j_best = (s, "word%d pos%d" % (wi, pos), raw.hex())
                if has_word:
                    add_candidate("b64_insert1_word%d" % wi, raw)
print("b64 insert-1 per word: printable_decodes=%d best=%s J_best=%s"
      % (printable_insert, best_insert, j_best))
# insert-1 into whole, decode first16 / last16 (fragment of longer code)
best_whole_insert = (-1, None, None)
printable_whole_insert = 0
for pos in range(len(LETTERS) + 1):
    for ch in B64:
        grown = LETTERS[:pos] + ch + LETTERS[pos:]
        for tag, frag in (("first16", grown[:16]), ("last16", grown[-16:])):
            raw = b64_try(frag)
            printable, s, has_word = frag_record(
                "b64_insert1_whole_" + tag, raw)
            if printable:
                printable_whole_insert += 1
                if s > best_whole_insert[0]:
                    best_whole_insert = (s, "pos%d ch%s %s" % (pos, ch, tag),
                                         raw.hex())
                if has_word:
                    add_candidate("b64_insert1_whole", raw)
print("b64 insert-1 whole: printable_decodes=%d best=%s"
      % (printable_whole_insert, best_whole_insert))
# substitute-1 whole
best_sub = (-1, None, None)
printable_sub = 0
for pos in range(len(LETTERS)):
    for ch in B64:
        if ch == LETTERS[pos]:
            continue
        raw = b64_try(LETTERS[:pos] + ch + LETTERS[pos + 1:])
        printable, s, has_word = frag_record("b64_substitute1", raw)
        if printable:
            printable_sub += 1
            if s > best_sub[0]:
                best_sub = (s, "pos%d ch%s" % (pos, ch), raw.hex())
            if has_word:
                add_candidate("b64_substitute1", raw)
print("b64 substitute-1 whole: printable_decodes=%d best=%s"
      % (printable_sub, best_sub))
# base58 / base32 / base85 fragments
B58 = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
print("base58 possible=%s (alphabet excludes 0 O I l; meta has l=%s)"
      % (all(c in B58 for c in LETTERS), "l" in LETTERS))
for label, frag in whole_variants[:2] + [("word%d" % i, w)
                                         for i, w in enumerate(WORDS)]:
    attempts["base_fragment"] += 3
    if all(c in B58 for c in frag):
        n = 0
        for c in frag:
            n = n * 58 + B58.index(c)
        raw = n.to_bytes((n.bit_length() + 7) // 8, "big")
        frag_record("b58_" + label, raw)
        add_candidate("b58_" + label, raw)
    try:
        up = frag.upper()
        raw = base64.b32decode(up + "=" * (-len(up) % 8))
        frag_record("b32_" + label, raw)
        add_candidate("b32_" + label, raw)
    except Exception:
        pass
    try:
        raw = base64.b85decode(frag)
        frag_record("b85_" + label, raw)
        add_candidate("b85_" + label, raw)
    except Exception:
        pass
frag_results.sort(key=lambda t: (-t[0], t[1]))
print("printable fragment decodes=%d top5=%s"
      % (len(frag_results), frag_results[:5]))

# ------------------------------------------------- acrostic vs OP text
op_words = [w.strip(".,").lower()
            for w in oracle.SIGNED_TEXT.replace("-", " ").split()]
initials = "".join(w[0] for w in op_words if w)
lasts = "".join(w[-1] for w in op_words if w)
target = LETTERS.lower()
acrostic_hits = []
for name, stream in (("initials", initials), ("lasts", lasts),
                     ("initials_rev", initials[::-1]),
                     ("lasts_rev", lasts[::-1])):
    for k in range(26):
        attempts["acrostic"] += 1
        if caesar(target, k) in stream:
            acrostic_hits.append((name, k, stream.index(caesar(target, k))))
for step in range(2, 17):
    for offset in range(step):
        attempts["acrostic"] += 1
        if target in initials[offset::step]:
            acrostic_hits.append(("initials_step%d_off%d" % (step, offset),
                                  0, initials[offset::step].index(target)))
# per-word initials groups 6/7/3 as contiguous OP word initials
for wi, w in enumerate(WORDS):
    attempts["acrostic"] += 1
    pos = initials.find(w.lower())
    print("acrostic word%d %r in OP initials at %d" % (wi, w, pos))
# subsequence check (greedy) for the whole string in initials
pos, ok = -1, True
for ch in target:
    nxt = initials.find(ch, pos + 1)
    if nxt < 0:
        ok = False
        break
    pos = nxt
attempts["acrostic"] += 1
print("acrostic exact hits=%s subsequence_in_initials=%s op_words=%d"
      % (acrostic_hits if acrostic_hits else "none", ok, len(op_words)))
if acrostic_hits:
    triggers.append("T3:acrostic")
# length pattern 6-7-3 trigrams in OP text
pattern = [len(w) for w in WORDS]
tri = [" ".join(op_words[i:i + 3]) for i in range(len(op_words) - 2)
       if [len(w) for w in op_words[i:i + 3]] == pattern]
attempts["acrostic"] += len(op_words)
print("OP trigrams with lengths 6-7-3: %s" % (tri if tri else "none"))

# ------------------------------------------------- transcription indices
csv_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..",
                        "002-emoji-transcription", "transcription.csv")
rows = []
with open(csv_path, newline="", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        cps = [int(x, 16) for x in row["codepoints_hex"].split()]
        rows.append((row["name"], cps))
print("transcription rows=%d" % len(rows))
assert len(rows) == 256

# cracking-face scan + timing
for cp in (0x1FAEB, 0x1FAEA, 0x1FAE8, 0x1FAE0, 0x1FAE1):
    positions = [i + 1 for i, (_n, cps) in enumerate(rows) if cp in cps]
    attempts["cracking_scan"] += 1
    print("codepoint U+%04X in transcription at %s" % (cp, positions))
d_puzzle = datetime.date(2026, 6, 5)
d_meta = datetime.date(2026, 9, 5)
d_crack_post = datetime.date(2026, 10, 7)
d_emoji18 = datetime.date(2026, 9, 1)   # approved September 2026 (seat 008)
print("days puzzle->meta=%d puzzle->cracking_post=%d meta->cracking_post=%d"
      " emoji18_approval_month_to_cracking_post~=%d"
      % ((d_meta - d_puzzle).days, (d_crack_post - d_puzzle).days,
         (d_crack_post - d_meta).days, (d_crack_post - d_emoji18).days))
print("cracking face U+1FAEB utf8=%s keywords=breaking crumbling masking"
      " resilience reveal tension transformation"
      % chr(0x1FAEB).encode("utf-8").hex())
# masking semantics applied to the meta-clue itself
crack_bytes = chr(0x1FAEB).encode("utf-8")
for tag, fn in (("xor", lambda x, y: x ^ y),
                ("add", lambda x, y: (x + y) % 256),
                ("sub", lambda x, y: (x - y) % 256)):
    raw = bytes(fn(b, crack_bytes[i % 4])
                for i, b in enumerate(META.encode()))
    attempts["cracking_mask"] += 1
    print("meta %s cracking-utf8 -> %s printable=%s"
          % (tag, raw.hex(), all(32 <= x < 127 for x in raw)))
    add_candidate("cracking_mask_" + tag, raw)
for phrase in ("cracking face", "masking", "reveal", "breaking",
               "crumbling", "resilience", "tension", "transformation",
               chr(0x1FAEB), chr(0x1FAEA), chr(0x1FAE8)):
    add_candidate("cracking_keyword", phrase.encode("utf-8"))
    attempts["cracking_keyword"] += 1

# index sources: meta byte values as s-like indices
b64_decoded = b64_try(LETTERS)
sources = [
    ("ascii", [ord(c) for c in LETTERS]),
    ("ascii_with_spaces", [ord(c) for c in META]),
    ("a1z26", [ord(c.lower()) - 96 for c in LETTERS]),
    ("a0z25", [ord(c.lower()) - 97 for c in LETTERS]),
    ("b64_sextets", [B64.index(c) for c in LETTERS]),
    ("ascii_minus_64", [ord(c) - 64 for c in LETTERS]),
    ("b64_decoded_bytes", list(b64_decoded)),
    ("meta_xor_s", [b ^ S_BYTES[i % 9]
                    for i, b in enumerate(LETTERS.encode())]),
    ("meta_plus_s", [(b + S_BYTES[i % 9]) % 256
                     for i, b in enumerate(LETTERS.encode())]),
    ("cracking_utf8", list(crack_bytes)),
    ("masking_bytes", list(b"masking")),
    ("reveal_bytes", list(b"reveal")),
    ("s_bytes_control", list(S_BYTES)),
]
streams = {}   # bytes -> label


def select_indices(values, base_mode, order_mode):
    idx = []
    for v in values:
        if base_mode == "1based":
            i = (v - 1) % 256
        elif base_mode == "0based":
            i = v % 256
        else:  # from_end
            i = (256 - v) % 256
        idx.append(i)
    if order_mode == "sorted_asc":
        idx = sorted(idx)
    elif order_mode == "reversed":
        idx = idx[::-1]
    return idx


def stream_bytes(idx, encoding):
    out = bytearray()
    for i in idx:
        cps = rows[i][1]
        if encoding == "low_full":
            out += bytes(cp & 0xFF for cp in cps)
        elif encoding == "low_base":
            out.append(cps[0] & 0xFF)
        else:  # utf8_full
            for cp in cps:
                out += chr(cp).encode("utf-8")
    return bytes(out)


for name, values in sources:
    for base_mode in ("1based", "0based", "from_end"):
        for order_mode in ("orig", "sorted_asc", "reversed"):
            idx = select_indices(values, base_mode, order_mode)
            # emoji-name initials of the selection, scored as English
            if order_mode == "orig" and base_mode == "1based":
                record("emoji_name_initials:" + name,
                       "".join(rows[i][0][0] for i in idx))
            for encoding in ("low_full", "low_base", "utf8_full"):
                attempts["index_stream"] += 1
                data = stream_bytes(idx, encoding)
                label = "%s/%s/%s/%s" % (name, base_mode, order_mode,
                                         encoding)
                if data not in streams:
                    streams[data] = label
                if name == "s_bytes_control" and \
                        data == CLAIMED_BODY:
                    print("control: s_bytes stream reproduces claimed "
                          "point body via %s" % label)
print("unique index streams=%d lengths=%s"
      % (len(streams), sorted(set(len(d) for d in streams))))

# ------------------------------------------------- oracle checks (k and d)
_, r_sig, _s_sig = oracle.decode_signature()
scalars = {}   # scalar -> label


def add_scalar(label, value):
    v = value % oracle.N
    if v and v not in scalars:
        scalars[v] = label


def expansions(label, data):
    attempts["scalar_expansion"] += 4
    add_scalar(label + "/first32be",
               int.from_bytes(data[:32].ljust(32, b"\x00"), "big"))
    add_scalar(label + "/last32be",
               int.from_bytes(data[-32:].rjust(32, b"\x00"), "big"))
    folded = bytearray(32)
    for i, b in enumerate(data):
        folded[i % 32] ^= b
    add_scalar(label + "/xorfold32be", int.from_bytes(bytes(folded), "big"))
    add_scalar(label + "/first32le",
               int.from_bytes(data[:32].ljust(32, b"\x00"), "little"))


for data, label in sorted(streams.items(), key=lambda kv: kv[1]):
    expansions(label, data)
for label, data in candidate_bytes:
    expansions(label, data)
# raw meta variants + top decodings as byte candidates
scored.sort(key=lambda t: (-t[0], t[2], t[3]))
print("== top decodings (score, cover, method, text) ==")
for s, cover, method, text in scored[:20]:
    print("score=%d cover=%d %s %r" % (s, cover, method, text))
for variant in (META, LETTERS, META.lower(), META.upper(), META[::-1]):
    expansions("meta_raw", variant.encode())
for _s, _c, _m, text in scored[:30]:
    expansions("top_decoding", text.encode())

scalar_items = sorted(scalars.items(), key=lambda kv: kv[1])
truncated = 0
if len(scalar_items) > 2200:
    truncated = len(scalar_items) - 2200
    scalar_items = scalar_items[:2200]
print("unique candidate scalars=%d truncated=%d"
      % (len(scalar_items), truncated))

hits = 0
r_matches = 0
mul_calls = 0
for value, _label in scalar_items:
    mul_calls += 1
    pt = oracle.mul_jac(value)
    if pt is None:
        continue
    if oracle.compress(pt) == oracle.TARGET_PUBKEY:
        hits += 1
    if pt[0] % oracle.N == r_sig:
        r_matches += 1
attempts["oracle_mul"] += mul_calls
if hits or r_matches:
    triggers.append("T5:oracle")
print("attempts by family: %s" % dict(sorted(attempts.items())))
print("total attempts=%d oracle_mul_jac_calls=%d hits=%d r_matches=%d"
      % (sum(attempts.values()), mul_calls, hits, r_matches))
print("triggers=%s" % (triggers if triggers else "none"))
if hits or r_matches:
    print("HIT count=%d r_match_count=%d (values withheld by law)"
          % (hits, r_matches))
    print("VERDICT: ELEVATE")
elif triggers:
    print("hits=0")
    print("VERDICT: ELEVATE (decoding trigger, no key hit)")
else:
    print("hits=0")
    print("VERDICT: CLOSE-AS-BAIT")
sys.exit(0)
