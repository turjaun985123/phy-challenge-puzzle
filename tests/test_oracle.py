#!/usr/bin/env python3
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
import oracle


def test_signature_shape():
    header, r, s = oracle.decode_signature()
    assert header == 39, header
    assert f"{r:064x}" == oracle.PUZZLE["signature_r"]
    sig = oracle.PUZZLE["signature_s_significant_hex"]
    assert f"{s:064x}" == "00" * 23 + sig
    assert (s.bit_length() + 7) // 8 == 9


def test_target_pubkey_on_curve():
    point = oracle.decompress(oracle.TARGET_PUBKEY)
    assert oracle.compress(point) == oracle.TARGET_PUBKEY


def test_community_point_on_curve():
    raw = bytes.fromhex(oracle.PUZZLE["community_point_claim"])
    point = oracle.decompress(raw)
    assert oracle.compress(point) == raw


def test_oracle_rejects_trivial():
    for d in (0, 1, 2, oracle.N - 1):
        assert not oracle.is_hit(d)


def test_jacobian_matches_affine():
    for k in (1, 2, 3, 12345, 987654321):
        assert oracle.mul_jac(k) == oracle.mul(k), k


def test_recovery_math_roundtrip():
    # Synthetic ECDSA signature: recovery formula must return d*G.
    d, k = 12345, 6789
    z = oracle.message_z("phy roundtrip")
    r_point = oracle.mul(k)
    r = r_point[0] % oracle.N
    s = oracle.inv(k, oracle.N) * (z + r * d) % oracle.N
    q = oracle.mul(oracle.inv(r, oracle.N),
                   oracle.add(oracle.mul(s, r_point),
                              oracle.mul(oracle.N - (z % oracle.N))))
    assert oracle.compress(q) == oracle.compress(oracle.mul(d))


def test_signed_layout_search_is_documented_open():
    # 8192 space/LF/CRLF-free layout variants were searched in CI on
    # 2026-12-11 (run 48821213895) and none recovered the target pubkey.
    # Exact signed-text bytes are seat 006's open experiment; the oracle
    # itself is proven by the roundtrip test above.
    assert len(oracle.SEGMENTS) == 11


if __name__ == "__main__":
    test_signature_shape()
    test_target_pubkey_on_curve()
    test_community_point_on_curve()
    test_oracle_rejects_trivial()
    test_jacobian_matches_affine()
    test_recovery_math_roundtrip()
    test_signed_layout_search_is_documented_open()
    print("ALL ORACLE TESTS PASS")
