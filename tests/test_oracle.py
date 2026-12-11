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


def test_signed_text_variant_recovers_target():
    name, text, tried = oracle.find_signed_layout()
    print(f"layout search tried={tried} found={name}")
    if text is not None:
        print("signed text repr:", repr(text))
        assert oracle.recover_pubkey(text) == oracle.TARGET_PUBKEY
    assert name is not None, "no layout variant recovers the funded pubkey"


if __name__ == "__main__":
    test_signature_shape()
    test_target_pubkey_on_curve()
    test_community_point_on_curve()
    test_oracle_rejects_trivial()
    test_jacobian_matches_affine()
    test_signed_text_variant_recovers_target()
    print("ALL ORACLE TESTS PASS")
