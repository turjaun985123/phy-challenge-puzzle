#!/usr/bin/env python3
"""Seat 004: phyllotaxis geometry.

Model: theta_n = n * golden angle (2*pi/phi^2), r_n = c*sqrt(n).
Text clues under test: 'modular values', 'fractional',
'spacestamps ... carefully measuring', 'phylo-based proof-of-equivalence',
'minimal structure'; deleted-post claim: shuffle / rotate.

Four families, all deterministic, pure stdlib, no network, no image pixels
(centroid extraction is a Batch 02 proposal; see FINDINGS.md):
  1. Orderings of 0..255 / 0..127 induced by sorting on fractional parts,
     angle and radius; permutation properties; where the 9 significant
     s-bytes land under each ordering (extremal or not).
  2. Candidate scalars from geometry byte streams
     floor(frac(n*phi)*256) and relatives, assembled into 32-byte values
     over bounded index sequences, plus direct constant/s/Fibonacci scalars.
     Each value is oracle-checked three ways: as d (d*G vs target pubkey),
     as k (x(k*G) vs r; layout-independent, covers k and -k), and as k
     deriving d via s = k^-1 (z + r*d) with z from oracle.SIGNED_TEXT
     (that layout is UNPROVEN, so the third check is conditional).
  3. Shuffle/rotate permutations of the 256-order (rotations, reversal,
     bit-reversal, riffles, arm interleave, mod-257 multipliers, golden
     sort) and how s-byte-selected positions move under them.
  4. Continued-fraction / Fibonacci structure: 256 vs Fibonacci numbers,
     golden-angle convergents, s-bytes vs convergent/Fibonacci/Lucas sets.

Counts by construction: 10 byte generators x 17 index sequences = 170
streams; as-is + reversed + rotate-by-9 = 510 values; full 32-rotation
sweep of 4 distinguished streams = 128 values; 24 direct scalars.
Total 662 candidate values, at most 3 Jacobian muls each = 1986 muls.
A hitting value is NEVER printed: only HIT + family + count.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "tools"))
import oracle  # noqa: E402

PHI = (1.0 + math.sqrt(5.0)) / 2.0
ALPHA = 1.0 / (PHI * PHI)               # golden-angle fraction of a turn
GOLDEN_DEG = 360.0 * ALPHA              # 137.50776405003785...
S_BYTES = bytes.fromhex("5b890b292ba1abd9b1")
HEADER, R_INT, S_INT = oracle.decode_signature()
Z = oracle.message_z(oracle.SIGNED_TEXT)  # layout UNPROVEN; see header note
R_INV = oracle.inv(R_INT, oracle.N)

hits = 0
values_tried = 0
muls = 0
skipped = 0


def frac(x):
    return x - math.floor(x)


def check_value(v, family):
    """Oracle-check one candidate value as d, as k, and as k deriving d."""
    global hits, values_tried, muls, skipped
    values_tried += 1
    if v <= 0 or v >= oracle.N:
        skipped += 1
        return
    # as d
    muls += 1
    if oracle.compress(oracle.mul_jac(v)) == oracle.TARGET_PUBKEY:
        hits += 1
        print("HIT family=%s role=d" % family)
    # as k: x(k*G) == r is decisive and needs no message layout
    muls += 1
    pt = oracle.mul_jac(v)
    if pt is not None and pt[0] == R_INT:
        hits += 1
        print("HIT family=%s role=k" % family)
    # as k deriving d: d = (s*k - z) / r  (conditional on z layout)
    d = (S_INT * v - Z) * R_INV % oracle.N
    if d == 0:
        skipped += 1
        return
    muls += 1
    if oracle.compress(oracle.mul_jac(d)) == oracle.TARGET_PUBKEY:
        hits += 1
        print("HIT family=%s role=k-derives-d" % family)


# ---------------------------------------------------------------- family 1
def ordering(n_max, keyfn):
    return sorted(range(n_max), key=keyfn)


def perm_stats(name, perm):
    n = len(perm)
    fixed = sum(1 for i in range(n) if perm[i] == i)
    seen = [False] * n
    cycles = 0
    max_cycle = 0
    for i in range(n):
        if not seen[i]:
            cycles += 1
            length = 0
            j = i
            while not seen[j]:
                seen[j] = True
                j = perm[j]
                length += 1
            max_cycle = max(max_cycle, length)
    inversions = sum(1 for i in range(n) for j in range(i + 1, n)
                     if perm[i] > perm[j])
    images = [perm[b] for b in S_BYTES if b < n]
    mean_disp = (sum(abs(perm[b] - b) for b in S_BYTES if b < n)
                 / max(1, len(images)))
    print("perm %-28s n=%d fixed=%d cycles=%d max_cycle=%d inversions=%d "
          "s_images=%s mean_s_disp=%.1f"
          % (name, n, fixed, cycles, max_cycle, inversions, images, mean_disp))
    return fixed, cycles


KEYS = [
    ("frac(n*phi)", lambda n: frac(n * PHI)),
    ("frac(n*phi^2)", lambda n: frac(n * PHI * PHI)),
    ("frac(n/phi)", lambda n: frac(n / PHI)),
    ("frac(n/phi^2)=angle", lambda n: frac(n * ALPHA)),
    ("angle_deg_mod360", lambda n: (n * GOLDEN_DEG) % 360.0),
    ("radius_sqrt(n)", lambda n: math.sqrt(n)),
    ("frac(n*sqrt2)_control", lambda n: frac(n * math.sqrt(2.0))),
]

print("== family 1: induced orderings ==")
print("phi=%.15f alpha=1/phi^2=%.15f golden_deg=%.11f"
      % (PHI, ALPHA, GOLDEN_DEG))
orders = {}
for n_max in (256, 128):
    for kname, kfn in KEYS:
        orders[(n_max, kname)] = ordering(n_max, kfn)
    base = orders[(n_max, "frac(n*phi)")]
    for kname, _kfn in KEYS:
        same = orders[(n_max, kname)] == base
        print("order n=%d key=%-24s identical_to_frac(n*phi)=%s head=%s"
              % (n_max, kname, same, orders[(n_max, kname)][:9]))
    perm_stats("sort_frac_phi_%d" % n_max, base)
    perm_stats("sort_frac_alpha_%d" % n_max,
               orders[(n_max, "frac(n/phi^2)=angle")])

# Where do the s-bytes sit in the golden ordering? Extremal or ordinary?
p_phi = orders[(256, "frac(n*phi)")]
rank = [0] * 256
for pos, idx in enumerate(p_phi):
    rank[idx] = pos
s_ranks = [rank[b] for b in S_BYTES]
s_fracs = [frac(b * PHI) for b in S_BYTES]
print("s_bytes=%s" % list(S_BYTES))
print("s_ranks_in_frac_phi_order=%s" % s_ranks)
print("s_frac_values=%s" % ["%.4f" % f for f in s_fracs])
print("s_ranks_in_bottom9=%d top9=%d bottom_decile=%d top_decile=%d"
      % (sum(1 for r in s_ranks if r < 9),
         sum(1 for r in s_ranks if r >= 247),
         sum(1 for r in s_ranks if r < 26),
         sum(1 for r in s_ranks if r >= 230)))
print("indices_at_s_byte_ranks=%s" % [p_phi[b] for b in S_BYTES])
print("s_bytes_below_128=%d at_or_above_128=%d sum=%d"
      % (sum(1 for b in S_BYTES if b < 128),
         sum(1 for b in S_BYTES if b >= 128), sum(S_BYTES)))

# Float safety margins: byte/sort decisions must not hinge on rounding.
byte_margin = min(abs(frac(n * PHI) * 256.0 - round(frac(n * PHI) * 256.0))
                  for n in range(257))
sorted_fracs = sorted(frac(n * PHI) for n in range(256))
sort_gap = min(sorted_fracs[i + 1] - sorted_fracs[i] for i in range(255))
print("float_margins byte_boundary=%.3e min_sort_gap=%.3e"
      % (byte_margin, sort_gap))

# ---------------------------------------------------------------- family 2
def fib_table(limit):
    table = [0, 1]
    while len(table) <= limit:
        table.append(table[-1] + table[-2])
    return table


FIB = fib_table(300)


def lucas(n):
    return FIB[n - 1] + FIB[n + 1] if n >= 1 else 2


GENERATORS = [
    ("frac_phi", lambda n: int(frac(n * PHI) * 256) % 256),
    ("frac_alpha", lambda n: int(frac(n * ALPHA) * 256) % 256),
    ("frac_sqrt2", lambda n: int(frac(n * math.sqrt(2.0)) * 256) % 256),
    ("mod137_deg", lambda n: (137 * n) % 256),
    ("mod138_deg", lambda n: (138 * n) % 256),
    ("step98_turn", lambda n: (98 * n) % 256),
    ("step159_turn", lambda n: (159 * n) % 256),
    ("fib_mod256", lambda n: FIB[n] % 256),
    ("radius255", lambda n: min(255, int(255.0 * math.sqrt(n / 256.0)))),
    ("frac_phi_milli", lambda n: int(frac(n * PHI) * 1000) % 256),
]

p_alpha = orders[(256, "frac(n/phi^2)=angle")]
p_phi128 = orders[(128, "frac(n*phi)")]
SEQUENCES = [
    ("n0_31", list(range(0, 32))),
    ("n1_32", list(range(1, 33))),
    ("n224_255", list(range(224, 256))),
    ("n225_256", list(range(225, 257))),
    ("step8_from0", list(range(0, 256, 8))),
    ("step8_from7", list(range(7, 256, 8))),
    ("even_arm_low", list(range(0, 64, 2))),
    ("odd_arm_low", list(range(1, 64, 2))),
    ("even_arm_high", list(range(192, 256, 2))),
    ("odd_arm_high", list(range(193, 256, 2))),
    ("shuffle_phi_head", p_phi[:32]),
    ("shuffle_phi_tail", p_phi[224:]),
    ("shuffle_alpha_head", p_alpha[:32]),
    ("shuffle_alpha_tail", p_alpha[224:]),
    ("arm128_phi_head", p_phi128[:32]),
    ("arm128_phi_tail", p_phi128[96:]),
    ("s_bytes_cycled", [S_BYTES[i % 9] for i in range(32)]),
]
assert all(len(seq) == 32 for _name, seq in SEQUENCES)
assert len(GENERATORS) == 10 and len(SEQUENCES) == 17

print("== family 2: geometry byte-stream candidates ==")
streams = {}
for gname, gfn in GENERATORS:
    for sname, seq in SEQUENCES:
        streams[(gname, sname)] = bytes(gfn(n) for n in seq)
print("streams=%d" % len(streams))

for (gname, sname), stream in sorted(streams.items()):
    fam = "stream:%s/%s" % (gname, sname)
    check_value(int.from_bytes(stream, "big"), fam + ":asis")
    check_value(int.from_bytes(stream[::-1], "big"), fam + ":reversed")
    rot9 = stream[9:] + stream[:9]
    check_value(int.from_bytes(rot9, "big"), fam + ":rotate9")

# Full rotation sweep (the rotate half of the deleted-post claim) on the
# four most author-plausible streams.
for key in [("frac_phi", "n0_31"), ("frac_phi", "shuffle_phi_head"),
            ("frac_alpha", "n0_31"), ("frac_alpha", "shuffle_phi_head")]:
    stream = streams[key]
    for r in range(32):
        rotated = stream[r:] + stream[:r]
        check_value(int.from_bytes(rotated, "big"),
                    "fullrot:%s/%s:r%d" % (key[0], key[1], r))

# Direct scalars: scaled constants, s-derived, Fibonacci/Lucas.
direct = []
for cname, cval in [("phi-1", PHI - 1.0), ("alpha", ALPHA),
                    ("sqrt5-2", math.sqrt(5.0) - 2.0),
                    ("golden_rad-2", 2.0 * math.pi * ALPHA - 2.0),
                    ("pi-3", math.pi - 3.0), ("e-2", math.e - 2.0)]:
    direct.append(("const_%s_x2^256" % cname, int(cval * (1 << 256))))
    direct.append(("const_%s_x2^255" % cname, int(cval * (1 << 255))))
s_int = int.from_bytes(S_BYTES, "big")
tile = (S_BYTES * 4)[:32]
tile_rev = (S_BYTES[::-1] * 4)[:32]
direct += [
    ("s_int", s_int),
    ("s_int_top_aligned", s_int << 184),
    ("s_tile32", int.from_bytes(tile, "big")),
    ("s_tile32_rev", int.from_bytes(tile_rev, "big")),
    ("s_int_x_phi_floor", int(s_int * PHI)),
    ("s_int_x_alpha_floor", int(s_int * ALPHA)),
    ("s_int_x233", s_int * 233),
    ("s_int_x144", s_int * 144),
]
direct += [
    ("fib128", FIB[128]),
    ("fib256_mod_n", FIB[256] % oracle.N),
    ("lucas128", lucas(128)),
    ("fib233_mod_n", FIB[233] % oracle.N),
]
assert len(direct) == 24
for dname, dval in direct:
    check_value(dval, "direct:" + dname)
print("family2 values=%d muls=%d skipped=%d hits=%d"
      % (values_tried, muls, skipped, hits))

# ---------------------------------------------------------------- family 3
print("== family 3: shuffle / rotate permutations of the 256-order ==")


def rotation(r):
    return [(i + r) % 256 for i in range(256)]


def bit_reverse(i, bits):
    out = 0
    for _ in range(bits):
        out = (out << 1) | (i & 1)
        i >>= 1
    return out


perms256 = [("identity", list(range(256))),
            ("reversal", list(range(255, -1, -1)))]
for r in [1, 9, 128, 255] + list(S_BYTES):
    perms256.append(("rotate_%d" % r, rotation(r)))
perms256.append(("bit_reverse_8", [bit_reverse(i, 8) for i in range(256)]))
perms256.append(("riffle_out_arms",
                 [x for pair in zip(range(128), range(128, 256))
                  for x in pair]))
perms256.append(("riffle_in_arms",
                 [x for pair in zip(range(128, 256), range(128))
                  for x in pair]))
perms256.append(("deinterleave_even_odd",
                 list(range(0, 256, 2)) + list(range(1, 256, 2))))
perms256.append(("sort_frac_phi", p_phi))
perms256.append(("sort_frac_alpha", p_alpha))
perms256.append(("sort_frac_sqrt2", orders[(256, "frac(n*sqrt2)_control")]))
for mult in (137, 91, 159, 233):
    perms256.append(("mul%d_mod257" % mult,
                     [(((i + 1) * mult) % 257) - 1 for i in range(256)]))
assert len(perms256) == 26
for pname, perm in perms256:
    assert sorted(perm) == list(range(256)), pname
    perm_stats(pname, perm)

print("-- per-arm (128) permutations --")
arm_b = sorted(range(128, 256), key=lambda n: frac(n * PHI))
perms128 = [
    ("arm128_sort_frac_phi", p_phi128),
    ("arm128_sort_frac_alpha", orders[(128, "frac(n/phi^2)=angle")]),
    ("arm128_reversal", list(range(127, -1, -1))),
    ("arm128_rotate_9", [(i + 9) % 128 for i in range(128)]),
    ("arm128_bit_reverse_7", [bit_reverse(i, 7) for i in range(128)]),
]
assert len(perms128) == 5
for pname, perm in perms128:
    assert sorted(perm) == list(range(128)), pname
    perm_stats(pname, perm)
print("arm_b_128_255_frac_phi_head=%s tail=%s" % (arm_b[:9], arm_b[-9:]))

# ---------------------------------------------------------------- family 4
print("== family 4: continued fractions / Fibonacci ==")
print("fib_near_256: F12=%d F13=%d F14=%d (256=2^8, not Fibonacci)"
      % (FIB[12], FIB[13], FIB[14]))
print("fib_near_128: F11=%d F12=%d (128=2^7, not Fibonacci)"
      % (FIB[11], FIB[12]))
# Convergents of alpha = [0; 2, 1, 1, 1, ...] and of phi = [1; 1, 1, ...]
alpha_convs = [(FIB[i], FIB[i + 2]) for i in range(1, 14)]
print("alpha_convergents=%s" % ["%d/%d" % c for c in alpha_convs])
print("alpha_convergent_errors=%s"
      % ["%.2e" % abs(p / q - ALPHA) for p, q in alpha_convs])
conv_parts = set()
for p, q in alpha_convs:
    conv_parts.add(p)
    conv_parts.add(q)
fib_set = set(FIB[:20])
lucas_set = set(lucas(i) for i in range(20))
print("s_bytes_in_convergent_parts=%s"
      % [b for b in S_BYTES if b in conv_parts])
print("s_bytes_in_fibonacci=%s" % [b for b in S_BYTES if b in fib_set])
print("s_bytes_in_lucas=%s" % [b for b in S_BYTES if b in lucas_set])
print("s_consecutive_ratios=%s"
      % ["%.3f" % (S_BYTES[i + 1] / S_BYTES[i]) for i in range(8)])
print("log_phi(s_int)=%.4f s_int_bits=%d"
      % (math.log(s_int) / math.log(PHI), s_int.bit_length()))
print("best_turn_steps_mod256: 98/256=%.6f 159/256=%.6f alpha=%.6f 1/phi=%.6f"
      % (98 / 256, 159 / 256, ALPHA, 1.0 / PHI))
print("s_bytes_mod32=%s distinct=%s"
      % ([b % 32 for b in S_BYTES], sorted(set(b % 32 for b in S_BYTES))))

print("TOTAL values=%d muls=%d skipped=%d hits=%d"
      % (values_tried, muls, skipped, hits))
if hits:
    print("HIT count=%d (value withheld by law)" % hits)
else:
    print("hits=0")
