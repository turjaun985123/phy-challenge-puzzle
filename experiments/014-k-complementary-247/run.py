#!/usr/bin/env python3
"""Seat 014: the complementary 247 emojis (256 minus the 9 s-selected).

Proven (seat 003, CI): the 9 significant s bytes are 1-based positions
into the in-out A,B draw order; read in ascending draw order
(11, 41, 43, 91, 137, 161, 171, 177, 217), each codepoint contributes
its low byte, giving the 32-byte body of the inside-out point.

Question: does the complementary stream -- the other 247 emojis, same
low-byte encoding -- hide the scalar? Author leads in scope: deleted
post shuffle + rotate applied to the small-s observation (second-hand
claim, labelled as such); "hints are already inside-out"; skin tones
matter (modifiers stay in). Construction order (seats 001+010) says k
is image-encoded and checkable z-free: x(k*G) mod n == r. So every
32-byte window is checked BOTH as k (x-coord vs r; also covers -k)
and as d (compress vs target pubkey, the oracle.is_hit predicate).
One oracle.mul_jac per unique scalar serves both roles.

Families (all deterministic, pure stdlib, no network):
  A. Emoji-boundary circular windows (start at every emoji, wrap) over
     27 complementary orderings + 2 full-256 controls: draw asc/desc,
     arm A/B concatenations and reversals, riffle of arms, riffle of
     halves (out/in/iterated), even/odd deinterleave, halves swap,
     inside-out halves, center-out, outside-in, sort by first
     codepoint, per-emoji codepoint rotate/reverse, emoji stride
     9/32 shuffles; first-byte-per-emoji and last-byte-per-emoji
     stream variants for the plain orders.
  B. Literal rotations: emoji list and byte stream rotated by each
     s byte, by 9, 32, 247 (identity on 247 emojis), -9, -32;
     head/tail/s-offset windows.
  C. Every byte offset (non-circular) of the draw-asc stream and of
     its byte reversal.
  D. Little-endian assembly of draw-asc boundary windows.
  E. Byte-stride gathers (stride 9/32) and nibble-swapped windows.

Scalars are reduced mod n (0 skipped, counted). Global dedup: attempts
count every generated window; muls count unique scalars only, hard
capped. A hit prints HIT + role + count only -- never the value, the
window, or its location. Exit 0 on a negative result.
"""
import csv
import os
import sys
from collections import OrderedDict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
import oracle  # noqa: E402

MAX_MULS = 7000
KNOWN_BODY = bytes.fromhex(
    "1dffd7ff0d400f0afcc3fdcefc0d400f0da10f3a390f77ff0d400f68fe0d080f")

# --- load transcription -----------------------------------------------------
CSV_PATH = os.path.join(HERE, "..", "002-emoji-transcription",
                        "transcription.csv")
rows = {}
with open(CSV_PATH, newline="", encoding="utf-8") as fh:
    for rec in csv.DictReader(fh):
        pos = int(rec["index"])
        cps = tuple(int(tok, 16) for tok in rec["codepoints_hex"].split())
        chunk = bytes(cp & 0xFF for cp in cps)
        rows[pos] = (pos, rec["arm"], cps, chunk)
assert sorted(rows) == list(range(1, 257)), "transcription must be 1..256"
all_items = [rows[p] for p in range(1, 257)]

header, r_val, s_val = oracle.decode_signature()
s_bytes = list(s_val.to_bytes((s_val.bit_length() + 7) // 8, "big"))
assert len(s_bytes) == 9, "expected 9 significant s bytes"
selected = sorted(s_bytes)
complement = [it for it in all_items if it[0] not in set(selected)]
assert len(complement) == 247

sel_body = b"".join(rows[p][3] for p in selected)
print("selected_positions=" + ",".join(str(p) for p in selected))
print("selected_body_len=%d selected_body_matches_known=%s"
      % (len(sel_body), sel_body == KNOWN_BODY))
comp_stream = b"".join(it[3] for it in complement)
print("complement_emojis=%d complement_low_bytes=%d full_low_bytes=%d"
      % (len(complement), len(comp_stream),
         sum(len(it[3]) for it in all_items)))

# --- candidate registry -----------------------------------------------------
attempts = OrderedDict()
seen = {}
queue = []
stats = {"skipped_zero": 0, "capped": 0}
be_windows = set()


def add_window(window, family, endian="big"):
    assert len(window) == 32
    attempts[family] = attempts.get(family, 0) + 1
    if endian == "big":
        be_windows.add(window)
    scalar = int.from_bytes(window, endian) % oracle.N
    if scalar == 0:
        stats["skipped_zero"] += 1
        return
    if scalar in seen:
        return
    if len(queue) >= MAX_MULS:
        stats["capped"] += 1
        return
    seen[scalar] = family
    queue.append(scalar)


def chunk_of(item, mode):
    if mode == "first":
        return item[3][:1]
    if mode == "last":
        return item[3][-1:]
    return item[3]


def boundary_windows(items, family, mode="low", endian="big"):
    stream = b"".join(chunk_of(it, mode) for it in items)
    doubled = stream + stream
    offset = 0
    for it in items:
        add_window(doubled[offset:offset + 32], family, endian)
        offset += len(chunk_of(it, mode))


def offset_windows(stream, family, offsets, endian="big"):
    for off in offsets:
        if 0 <= off <= len(stream) - 32:
            add_window(stream[off:off + 32], family, endian)


# --- ordering helpers -------------------------------------------------------
def riffle(a, b):
    out = []
    for i in range(max(len(a), len(b))):
        if i < len(a):
            out.append(a[i])
        if i < len(b):
            out.append(b[i])
    return out


def halves(items):
    cut = (len(items) + 1) // 2
    return items[:cut], items[cut:]


def center_out(items):
    mid = len(items) // 2
    out = [items[mid]]
    step = 1
    while len(out) < len(items):
        if mid + step < len(items):
            out.append(items[mid + step])
        if mid - step >= 0:
            out.append(items[mid - step])
        step += 1
    return out


def outside_in(items):
    out = []
    lo, hi = 0, len(items) - 1
    while lo <= hi:
        out.append(items[hi])
        hi -= 1
        if lo <= hi:
            out.append(items[lo])
            lo += 1
    return out


arm_a = [it for it in complement if it[1] == "A"]
arm_b = [it for it in complement if it[1] == "B"]
first_half, second_half = halves(complement)
riffle_out = riffle(first_half, second_half)
fh2, sh2 = halves(riffle_out)
riffle_out_x2 = riffle(fh2, sh2)


def with_chunk(item, chunk):
    return (item[0], item[1], item[2], chunk)


cp_rotated = [with_chunk(it, it[3][1:] + it[3][:1]) for it in complement]
cp_reversed = [with_chunk(it, it[3][::-1]) for it in complement]
stride9 = [complement[(i * 9) % 247] for i in range(247)]
stride32 = [complement[(i * 32) % 247] for i in range(247)]

orderings = [
    ("draw_asc", complement, "low"),
    ("draw_desc", complement[::-1], "low"),
    ("armA_then_B", arm_a + arm_b, "low"),
    ("armB_then_A", arm_b + arm_a, "low"),
    ("armArev_then_Brev", arm_a[::-1] + arm_b[::-1], "low"),
    ("armBrev_then_Arev", arm_b[::-1] + arm_a[::-1], "low"),
    ("riffle_arms_AB", riffle(arm_a, arm_b), "low"),
    ("riffle_arms_BA", riffle(arm_b, arm_a), "low"),
    ("riffle_halves_out", riffle_out, "low"),
    ("riffle_halves_in", riffle(second_half, first_half), "low"),
    ("riffle_halves_out_x2", riffle_out_x2, "low"),
    ("deinterleave_even_odd", complement[0::2] + complement[1::2], "low"),
    ("deinterleave_odd_even", complement[1::2] + complement[0::2], "low"),
    ("halves_swap", second_half + first_half, "low"),
    ("inside_out_halves", second_half[::-1] + first_half[::-1], "low"),
    ("center_out", center_out(complement), "low"),
    ("outside_in", outside_in(complement), "low"),
    ("sort_first_cp", sorted(complement, key=lambda it: (it[2][0], it[0])),
     "low"),
    ("cp_rotate1_draw_asc", cp_rotated, "low"),
    ("cp_reverse_draw_asc", cp_reversed, "low"),
    ("stride9_emoji", stride9, "low"),
    ("stride32_emoji", stride32, "low"),
    ("draw_asc_first_byte", complement, "first"),
    ("draw_desc_first_byte", complement[::-1], "first"),
    ("armA_then_B_first_byte", arm_a + arm_b, "first"),
    ("armB_then_A_first_byte", arm_b + arm_a, "first"),
    ("draw_asc_last_byte", complement, "last"),
    ("full256_draw_asc_control", all_items, "low"),
    ("full256_draw_desc_control", all_items[::-1], "low"),
]
for name, items, mode in orderings:
    boundary_windows(items, "A:" + name, mode)

# --- B: literal rotations ---------------------------------------------------
rot_amounts = s_bytes + [9, 32, 247, -9, -32]
for amount in rot_amounts:
    shift = amount % len(complement)
    rotated_items = complement[shift:] + complement[:shift]
    stream = b"".join(it[3] for it in rotated_items)
    offsets = sorted(set([0, 9, 32, len(stream) - 32] + s_bytes))
    offset_windows(stream, "B:emoji_rotate", offsets)
    offset_windows(stream, "B:emoji_rotate_le_head", [0], endian="little")
    bshift = amount % len(comp_stream)
    bstream = comp_stream[bshift:] + comp_stream[:bshift]
    offset_windows(bstream, "B:byte_rotate", offsets)
    offset_windows(bstream, "B:byte_rotate_le_head", [0], endian="little")

# --- C: every byte offset, draw asc and byte-reversed -----------------------
offset_windows(comp_stream, "C:draw_asc_all_offsets",
               range(len(comp_stream) - 31))
rev_stream = comp_stream[::-1]
offset_windows(rev_stream, "C:byte_reverse_all_offsets",
               range(len(rev_stream) - 31))

# --- D: little-endian draw-asc boundary windows -----------------------------
boundary_windows(complement, "D:draw_asc_le", "low", endian="little")

# --- E: byte-stride gathers + nibble swap -----------------------------------
for stride in (9, 32):
    for start in range(32):
        window = bytes(comp_stream[(start + i * stride) % len(comp_stream)]
                       for i in range(32))
        add_window(window, "E:byte_stride_gather")
nibble = bytes(((b & 0x0F) << 4) | (b >> 4) for b in comp_stream)
offset_windows(nibble, "E:nibble_swap",
               sorted(set([0, 9, 32, len(nibble) - 32] + s_bytes)))

# --- window-as-x census (cheap, no mul) -------------------------------------
target_x = int.from_bytes(oracle.TARGET_PUBKEY[1:], "big")
known_x = int.from_bytes(KNOWN_BODY, "big")
on_curve = 0
x_matches = 0
for window in be_windows:
    x = int.from_bytes(window, "big")
    if x in (r_val, target_x, known_x, s_val):
        x_matches += 1
    if x < oracle.P:
        y2 = (pow(x, 3, oracle.P) + 7) % oracle.P
        if pow(y2, (oracle.P + 1) // 4, oracle.P) ** 2 % oracle.P == y2:
            on_curve += 1
print("unique_be_windows=%d on_curve_x=%d x_equals_known=%d"
      % (len(be_windows), on_curve, x_matches))

# --- oracle sweep: one mul_jac per unique scalar, both roles ----------------
control = oracle.mul_jac(1)
print("control_mul_jac_1_is_G=%s" % (control == oracle.G,))
hits_k = 0
hits_d = 0
for scalar in queue:
    point = oracle.mul_jac(scalar)
    if point is None:
        continue
    if point[0] % oracle.N == r_val:
        hits_k += 1
    if oracle.compress(point) == oracle.TARGET_PUBKEY:
        hits_d += 1

total_attempts = sum(attempts.values())
for family in attempts:
    print("family %s attempts=%d" % (family, attempts[family]))
print("attempts_total=%d unique_scalars=%d muls=%d skipped_zero=%d capped=%d"
      % (total_attempts, len(queue), len(queue) + 1,
         stats["skipped_zero"], stats["capped"]))
if hits_k or hits_d:
    print("HIT role_k_count=%d role_d_count=%d" % (hits_k, hits_d))
else:
    print("hits=0")
