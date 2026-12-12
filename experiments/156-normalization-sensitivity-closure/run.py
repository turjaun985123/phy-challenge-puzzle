#!/usr/bin/env python3
"""Seat 156: normalization sensitivity exploitation or closure (Batch 16).

Seat 150 ranked this sixth, conditional on Batch 15 outcomes unknown
when it was written: if seat 147 certifies any dead family
normalization-sensitive, rerun only those under the certified
alternate relation, pre-registered and bounded; if none, a closure
certificate.

Batch 15 actuals (ANALYSIS.md, CI 48941992676 green) decide the
branch, and they decide it for closure, generated=0:

1. Seat 147 DID certify sensitivity: a 19-family registry with
   revival rules R1-R4. But sensitivity there is explicitly
   conditional -- "a 142 diff of that kind can change the family's
   input stream", revival only as a bounded novelty rerun (R3),
   kernel diffs forbidden to rerun (R1), read-set rule (R2), sel9
   rule (R4). Sensitivity is possibility under a transcription
   diff, not a licence to re-grid under a new relation.
2. Seat 142 produced NO diffs: independent-transcription artifact
   absent, gates 3 pass / 8 fail, transcription_truth=
   NOT_ESTABLISHED, generated=0. The revival condition therefore
   never fired for any of the 19 registry families. The rerun set
   under R1-R4 is empty by the pre-registered rules themselves.
3. The one certified alternate relation, tone_vs_gender (strip
   tone+VS+gender/person, keep hair+direction), was already
   exploited by seat 147 itself: distinct=163 (partition differs
   from full-153), 5,232 generated / 3,432 unique cid/size/occ
   candidates, hits=0. Re-running those streams here would be an
   exact re-grid.
4. The remaining registry families under tone_vs_gender (novelty,
   representative, graph-edge, recurrence, cross-arm, ...) were
   explicitly not claimed by 147 for the new form, and 147 closed
   the remaining ablation lattice without author input (Q8
   unanswered): "naming it here is the certificate that it stays
   closed". Opening them now, with no diff and no Q8 answer, would
   contradict the certificate this seat was told to exploit.

So this seat is the closure certificate: machine-checked anchors,
recomputed census (asserting only CI-proven counts), the 19-family
registry with per-family disposition under the actual 142 outcome,
artifact-absence check, and ANALYSIS.md needles for the Batch 15
actuals. generated=0, unique=0, hits=0 by construction; the oracle
is exercised only on synthetic controls. A hit in any future
revival would print HIT + family + role only -- never a scalar,
never a WIF.

Laws: deterministic, pure stdlib, no network, no hashing of
candidates. Asserts only on proven invariants (prior CI) and
relations true by construction. No local execution was performed
(CI-only law); printed actuals are final only when CI runs this.
"""
import csv
import os
import sys
import time
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
sys.path.insert(0, os.path.join(ROOT, "tools"))
import oracle  # noqa: E402

ZWJ = 0x200D
VS = (0xFE0E, 0xFE0F)
TONES = range(0x1F3FB, 0x1F400)
HAIR = (0x1F9B0, 0x1F9B1, 0x1F9B2, 0x1F9B3)
GENDER_SIGNS = (0x2640, 0x2642)
DIRECTION = 0x27A1
# Person-equivalence map, identical to seats 005/018/056/147.
PERSON_MAP = {
    0x1F468: 0x1F9D1, 0x1F469: 0x1F9D1,
    0x1F474: 0x1F9D3, 0x1F475: 0x1F9D3,
    0x1F466: 0x1F9D2, 0x1F467: 0x1F9D2,
    0x1F934: 0x1FAC5, 0x1F478: 0x1FAC5,
    0x1F471: 0x1F9D1,
    0x1F9D4: 0x1F9D1,
    0x1F483: 0x1F57A,
    0x1F930: 0x1FAC4, 0x1FAC3: 0x1FAC4,
    0x1F385: 0x1F9D1, 0x1F936: 0x1F9D1,
    0x1F470: 0x1F9D1, 0x1F935: 0x1F9D1,
}
H_BODY = bytes.fromhex(
    "1dffd7ff0d400f0afcc3fdcefc0d400"
    "f0da10f3a390f77ff0d400f68fe0d080f")
SEL9 = [11, 41, 43, 91, 137, 161, 171, 177, 217]


def load_rows():
    path = os.path.join(ROOT, "experiments",
                        "002-emoji-transcription", "transcription.csv")
    rows = []
    with open(path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            cps = tuple(int(tok, 16)
                        for tok in row["codepoints_hex"].split())
            rows.append((int(row["index"]), row["arm"].strip(), cps))
    rows.sort(key=lambda r: r[0])
    assert len(rows) == 256, len(rows)
    assert [r[0] for r in rows] == list(range(1, 257))
    assert all(r[1] == ("A" if i % 2 == 0 else "B")
               for i, r in enumerate(rows))
    assert sum(1 for r in rows if r[1] == "A") == 128
    assert sum(1 for r in rows if r[1] == "B") == 128
    return rows


def anchors(rows):
    header, r_val, s_val = oracle.decode_signature()
    assert header == 39, header
    s_bytes = list(s_val.to_bytes(9, "big"))
    assert s_bytes == [0x5B, 0x89, 0x0B, 0x29, 0x2B,
                       0xA1, 0xAB, 0xD9, 0xB1], s_bytes
    assert all(b % 2 == 1 for b in s_bytes)
    assert sorted(s_bytes) == SEL9
    assert all(p % 2 == 1 for p in SEL9)
    by_pos = dict((r[0], r) for r in rows)
    body = bytes(cp & 0xFF for p in SEL9 for cp in by_pos[p][2])
    assert body == H_BODY, "sel9 low-byte body vs H"
    assert len(body) == 32
    x = int.from_bytes(H_BODY, "big")
    y2 = (pow(x, 3, oracle.P) + 7) % oracle.P
    y = pow(y2, (oracle.P + 1) // 4, oracle.P)
    assert (y * y) % oracle.P == y2, "H on curve"
    # Oracle synthetic controls only; no candidate is generated.
    assert oracle.compress(oracle.mul_jac(1)) == bytes.fromhex(
        "0279be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798")
    r_point = oracle.decompress(bytes([2]) + r_val.to_bytes(32, "big"))
    q_point = oracle.decompress(oracle.TARGET_PUBKEY)
    # Control scalar 1: not k (x(G) mod n != r), not d, not c.
    g_point = oracle.mul_jac(1)
    assert g_point[0] % oracle.N != r_val
    assert oracle.compress(g_point) != oracle.TARGET_PUBKEY
    assert oracle.mul_jac(1, r_point) != q_point
    print("anchor_ok=True sel9=%s oracle_controls_ok=True"
          % ",".join(str(p) for p in SEL9))


# --- normalizations (seat 005/147 definitions, subset needed here) ---------
def strip_tone(cps):
    return tuple(c for c in cps if c not in TONES)


def strip_vs(cps):
    return tuple(c for c in cps if c not in VS)


def strip_gender(cps):
    out = []
    for c in cps:
        if c in GENDER_SIGNS:
            if out and out[-1] == ZWJ:
                out.pop()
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


def full_equivalence(cps):
    return strip_direction(strip_hair(strip_gender(
        strip_vs(strip_tone(cps)))))


def tone_vs_gender(cps):
    """Certified alternate relation (147): hair+direction kept."""
    return strip_gender(strip_vs(strip_tone(cps)))


# (name, function, CI-proven distinct count)
NORMS = [
    ("raw", lambda c: tuple(c), 256),
    ("strip_tone", strip_tone, 256),
    ("tone_vs_gender", tone_vs_gender, 163),
    ("full_equivalence", full_equivalence, 153),
    ("base_only", lambda c: (c[0],), 141),
    ("base_gender_neutral",
     lambda c: (PERSON_MAP.get(c[0], c[0]),), 129),
]


def refines(keys_fine, keys_coarse):
    seen = {}
    for fine, coarse in zip(keys_fine, keys_coarse):
        if fine in seen:
            if seen[fine] != coarse:
                return False
        else:
            seen[fine] = coarse
    return True


def census(rows):
    keys_by_norm = {}
    for name, fn, expected in NORMS:
        keys = [fn(r[2]) for r in rows]
        keys_by_norm[name] = keys
        distinct = len(Counter(keys))
        assert distinct == expected, (name, distinct, expected)
        print("norm=%s distinct=%d expected=%d" % (name, distinct, expected))
    # tone_vs_gender refines full-153 by construction (full strips
    # strictly more); partitions differ because 163 != 153. Hence
    # 147 took its partition-differs branch and already ran the
    # bounded cid/size/occ grid on this relation: re-running it
    # here would regenerate the identical dead candidate set.
    assert refines(keys_by_norm["tone_vs_gender"],
                   keys_by_norm["full_equivalence"])
    assert not refines(keys_by_norm["full_equivalence"],
                       keys_by_norm["tone_vs_gender"])
    differing = sum(1 for a, b in zip(keys_by_norm["tone_vs_gender"],
                                      keys_by_norm["full_equivalence"])
                    if a != b)
    print("tone_vs_gender_refines_full=True partition_equal_full=False "
          "rows_key_differs_from_full=%d" % differing)
    # Kernel seam, true by construction (147 kernel matrix): hair
    # and direction diffs change tone_vs_gender, not full.
    hair_before = (0x1F9D1, 0x1F3FD, ZWJ, 0x1F9B0)
    hair_after = (0x1F9D1, 0x1F3FD)
    assert tone_vs_gender(hair_before) != tone_vs_gender(hair_after)
    assert full_equivalence(hair_before) == full_equivalence(hair_after)
    dir_before = (0x1F9D1, ZWJ, DIRECTION, 0xFE0F)
    dir_after = (0x1F9D1,)
    assert tone_vs_gender(dir_before) != tone_vs_gender(dir_after)
    assert full_equivalence(dir_before) == full_equivalence(dir_after)
    print("kernel_seam_ok=True hair_and_direction_separate_"
          "tone_vs_gender_from_full")


# --- 19-family registry disposition under the actual 142 outcome -----------
# (family, seats, class) where class is:
#   conditional = sensitive only if a transcription diff of the
#                 named kind lands (147 registry); 142 landed none.
#   never       = no revival via transcription/normalization at all.
REGISTRY = [
    ("class_id_streams_14_norms", "005", "conditional"),
    ("cid_size_occ_full153_base129", "018+056", "conditional"),
    ("tone_rank_streams", "018", "conditional"),
    ("canonical_repair_rerun", "035", "conditional"),
    ("arm_pair_relation_bits", "043", "conditional"),
    ("novelty_bitstreams", "053", "conditional"),
    ("rep_position_streams", "057", "conditional"),
    ("equivalence_graph_edges", "068", "conditional"),
    ("modifier_position_component", "076", "conditional"),
    ("unicode_normalization_forms", "087", "conditional"),
    ("rep_glyph_streams", "096", "conditional"),
    ("recurrence_gap_streams", "110", "conditional"),
    ("cross_arm_offset_tone_gender_keys", "120", "conditional"),
    ("cross_arm_class_key_full_base", "126", "conditional"),
    ("raw_lowbyte_rgi_sel9_arm", "013+017+021-023+026", "conditional"),
    ("tone_gender_digit_streams", "005+018+029", "conditional"),
    ("name_cldr_age_streams", "044+055+061+075+095+118", "conditional"),
    ("geometry_grey_coin_gated",
     "016+063+078+083+085+098+117+129+136+139", "never"),
    ("z_meta_h_algebra", "116+121+122+124+130+140", "never"),
]


def check_branch():
    assert len(REGISTRY) == 19, len(REGISTRY)
    conditional = [r for r in REGISTRY if r[2] == "conditional"]
    never = [r for r in REGISTRY if r[2] == "never"]
    assert len(conditional) == 17, len(conditional)
    assert len(never) == 2, len(never)
    for family, seats, klass in REGISTRY:
        print("registry family=%s seats=%s klass=%s "
              "revival_fired=False rerun=False" % (family, seats, klass))
    # Seat 142 artifact must still be absent: no independent
    # transcription, hence no claimed diffs, hence no revival
    # condition fired under R1-R4. If this assert ever fails, the
    # closure branch is void and the bounded novelty reruns of
    # 147 R3 must be designed instead -- that is the point of
    # asserting it rather than printing it.
    artifact = os.path.join(ROOT, "experiments",
                            "142-independent-transcription",
                            "independent_transcription.json")
    assert not os.path.exists(artifact), artifact
    print("seat142_artifact_absent=True claimed_diffs=0")
    # Batch 15 actuals, needles verified by grep pre-delivery.
    with open(os.path.join(ROOT, "ANALYSIS.md"), encoding="utf-8") as fh:
        text = fh.read()
    for needle in ("Independent transcription gate invalid (142)",
                   "artifact absent, gates 3 pass/8 fail",
                   "transcription_truth=NOT_ESTABLISHED, generated=0",
                   "tone_vs_gender equivalence form",
                   "(147: 5,232/3,432; distinct=163)",
                   "equivalence sensitivity registry 19 families",
                   "revival rules R1-R4 (147)",
                   "Key hits: 0. Still UNSOLVED."):
        assert needle in text, needle
    print("needles_ok=True registry_rows=19 conditional=17 never=2 "
          "revival_fired=0 rerun_families=0")


def main():
    started = time.time()
    print("seat=156 normalization-sensitivity-closure")
    rows = load_rows()
    anchors(rows)
    census(rows)
    check_branch()
    # Closure branch: the rerun set is empty under 147 R1-R4 with
    # zero 142 diffs, and the certified alternate relation was
    # already exploited by 147 (5,232/3,432, hits=0). No candidate
    # is generated here; k/d/c oracle exercised on controls only.
    generated = 0
    unique = 0
    hits = 0
    print("branch=closure_certificate generated=%d unique=%d hits=%d "
          "elapsed=%.1fs" % (generated, unique, hits,
                             time.time() - started))
    print("verdict=NORMALIZATION_SENSITIVITY_CLOSED_NO_DIFF_NO_RERUN "
          "revival_armed_only_by_future_claimed_diff_or_Q8")


if __name__ == "__main__":
    main()
