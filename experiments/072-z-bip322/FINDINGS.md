# Seat 072 — `z` via BIP322 and signing-standard variants

Status: **designed, CI-pending.** No local execution was performed
(CI-only law; write + grep only). Counts below are exact by
construction; the verdict becomes final only when CI prints it on
the integrating commit. A hit prints `HIT` + family/description/
recid/count only — never a scalar, never a WIF.

Labels: **[PROVEN]** CI-checked in this repo or arithmetic ·
**[CLAIM]** author/community statement · **[INFERENCE]** follows
from labelled premises.

## Hypothesis

Batch 08 ranking #2 (seat 070). Exact signed bytes are still
unrecovered after >67k dead variants **[PROVEN, ANALYSIS.md]**:
segment layouts (8,192), seat 006 digest/layout, seat 011
source-faithful forms, seat 012 digest × layout, seat 025 word
substitutions, seat 041 SMF pipeline, seat 067 raw views. Every
one of those seats assumed the classic signed-message digest
(`\x18Bitcoin Signed Message:\n` + varint, double SHA256) or a
nearby digest over post-derived bytes. None tried the other
signing standard a 2026 wallet would plausibly use: **BIP322
simple**, where the signed `z` is not a hash of the text at all
but the BIP143 sighash of a `to_sign` transaction spending a
`to_spend` transaction that commits to a BIP0322 tagged hash of
the message. Settling `z` matters independently of every
`k`-side lane: with `k` from the image, `d` follows by algebra
only once exact `z` is known **[PROVEN arithmetic, seats
001/010]**. Prior is weak — the header byte 39 is a BIP137
P2WPKH header, not a BIP322 witness — but the seat is cheap and
`z` value is independent of the image lanes **[INFERENCE]**.

## Method

`run.py` (deterministic, pure stdlib, no network): recovery
`Q = r^-1 (sR - zG)` for **every unique `z` at every recid
0–3**, `A_recid = r^-1 s R_recid` precomputed per recid,
fixed-base 5-bit window multiplier over `G`, target x compared
in Jacobian form, parity only on an x match, as proven in seats
012/025/041/067. Dedup by `z`; generated-but-equivalent cells
are counted as skipped, never silently dropped. KATs gate the
verdict: window multiplier vs `oracle.mul_jac` (5 scalars incl.
0 and `n-1`), Jacobian hit test on the target point and its
parity flip, standard-prefix equivalence, tagged hash
recomputed the long way, canonical `to_spend` length/layout
(116 bytes) and BIP143 preimage length (182 bytes) asserts,
header-base mapping, `s`-complement equivalence at all 4
recids, and a **synthetic recovery roundtrip**: a synthetic key
signs a BIP322 tagged `z`, recovery returns its pubkey, the
`s`-complement at flipped recid returns the same point, and a
wrong `z` is rejected. First 32 unique-`z` recoveries are
cross-checked against the slow oracle path. Any `KAT-FAILURE` /
`kat_bad>0` / `cross_bad>0` invalidates the run.

Text forms: `TEXTS20` = 5 base forms (single-space base,
`online\n`, prime `online\n\n`, segment joins all-LF, segment
joins all-double-LF) × trailing LF on/off × curly apostrophe
on/off; `TEXTS8` = online space/LF/double-LF × trailing LF
on/off, plus curly prime and all-LF. Distinctness asserted.

Canonical BIP322 simple cell, included in family `b`:
`message_hash = tagged_hash("BIP0322-signed-message", text)`;
`to_spend` version 0, null prevout, scriptSig `OP_0 <push32
message_hash>`, sequence 0, one output of value 0 paying the
target P2WPKH scriptPubKey (`0014` + known HASH160), locktime
0; `to_sign` version 0 spending `to_spend:0`, sequence 0, one
value-0 `OP_RETURN` output; `z` = BIP143 sighash (scriptCode =
P2PKH script over the same HASH160, amount 0, sighash type 1).
The grid around it models mis-implementations and address-type
reinterpretations of that construction, all feasible in pure
Python. No RIPEMD-160 is needed anywhere (HASH160 is given), so
counts are platform-independent.

Equivalences, documented and KAT-asserted rather than
re-tested, per seats 006/012: canonical Electrum, Trezor and
legacy Bitcoin-Qt message signing all use the byte-identical
standard prefix, so they are the standard digest; BIP137
header bases 27/31/35/39 collapse to recid 0–3 (base does not
enter recovery); negating `s` at recid `r` is the same
recovery point as `+s` at recid `r^1`, so `s`-complement
recovery is generated, counted, and skipped as equivalent for
every unique `z` and recid. What is genuinely new prefix
territory: alt-coin and invented-wallet headers seat 012 never
generated, address-in-message forms (seat 012 named
prefix-containing-an-address as a leftover), and signed-message
armor wraps.

## Families (generated counts, exact by construction)

| Family | Construction | Generated |
|---|---|---:|
| `a_tagged_direct` | 10 tag spellings (canonical `BIP0322-signed-message`, BIP322/BIP-322/space/colon/case variants, `Bitcoin Signed Message`, `signed-message`) × 6 hash forms (tagged, SHA256 of tagged, tagged byte-reversed, single-tag-hash prefix, tag+msg single SHA256, tag+msg double SHA256) × `TEXTS20`, digest taken directly as `z` | 1,200 |
| `b_bip322_grid` | Full BIP322: `TEXTS8` × 4 `to_spend` scriptSig forms (`OP_0 push32`, bare `push32`, `OP_RETURN push32`, `OP_0 push32` of SHA256 of message_hash) × 5 `to_spend` output scriptPubKeys (P2WPKH, P2PKH, `OP_RETURN`, empty, P2TR x-only from target x) × `to_spend` version 0/1/2 × 3 BIP143 scriptCodes (P2PKH script, witness program, empty) × sighash type 1 / 0x81 | 2,880 |
| `c_bip322_one_axis` | Canonical `to_sign` parameters varied one axis at a time (18 parameter sets: sequence, locktime, `to_sign` version, output scriptPubKey, amount incl. 800,000 sats, txid byte-reversed, output value, sighash type 2/3) × `TEXTS8`; the canonical set dedups against family `b` and is counted skipped | 144 |
| `d_bip322_legacy` | Legacy (pre-BIP143) sighash of `to_sign`: `TEXTS8` × 3 scriptCodes × sighash 1 / 0x81 × `to_sign` version 0/1/2 × 3 output scriptPubKeys, canonical `to_spend` | 432 |
| `e_bip322_message_hash` | Canonical `to_spend`/`to_sign`, message_hash itself varied: 7 forms (canonical tagged — dedups against `b`, counted skipped — SHA256 text, double SHA256 text, SHA256 of tagged, standard signed-message digest, SHA256 of varint+text, alt-tag tagged) × `TEXTS8` | 56 |
| `f_standard_texts` | Standard digest over `TEXTS20`, actually recovery-tested at all recids. Most are dead, but double-LF segment joins and curly prime are outside the 8,192-layout space, so this seat closes them itself instead of assuming them dead | 20 |
| `f_header_recid_sign` | BIP137 header bases 27/31/35/39 × recid 0–3 × `s` sign over the standard `z` of `TEXTS20`; every cell dead or equivalent after `f_standard_texts`, generated and counted skipped | 640 |
| `g_alt_prefix` | 12 wallet headers never generated before (Litecoin, Dogecoin, Dash, Zcash, Bitcoin Cash, Bitcoin Gold, Vertcoin, DigiByte, `Electrum Signed Message`, `Trezor Signed Message`, bare `Signed Message`, `BIP322 Signed Message`), each with its correct length byte × varint on/off × single/double SHA256 × `TEXTS8` | 384 |
| `h_address_armor` | 12 address-in-message templates (address before/after text, labelled forms, `signmessage` RPC shape) + 6 armor wraps (Bitcoin signed-message armor with/without address and signature lines, PGP-style armor) × `TEXTS8`, standard digest | 144 |
| `i_tagged_payload` | Canonical BIP0322 tag over transformed payloads: 6 payloads (varint+text, full standard payload, address+text, text+address, hex of text, base64 of text) × `TEXTS20` | 120 |

Total generated **6,020** (asserted in code). Expected unique
`z` = 5,364 (6,020 minus 640 equivalent header cells, 8
canonical one-axis dedups, 8 canonical message-hash dedups;
barring hash collisions), recovery checks = unique `z` × 4
recids, header interpretations and `s`-complement cells
derived and printed by CI, with per-family `generated` /
`unique_z` / `skipped_seen`, `cross_bad`, `x_only`, `hits`,
elapsed. One windowed recovery per unique `z` plus four
Jacobian adds; bounded well under the 45 s CI budget at seat
041's measured rate class (~10k checks). Expected on a
negative: `kat_bad=0`, `cross_bad=0`, `hits=0`, exit 0.

Residual not covered, named so no future seat over-claims this
closure: BIP322 full / proof-of-funds forms (multi-input
`to_sign`, real UTXO prevouts — no UTXO data is in the puzzle,
and the 65-byte ECDSA header signature is not a BIP322 witness
in any case); BIP341 Taproot sighash (Schnorr, inapplicable to
an ECDSA signature; P2TR appears here only as a `to_spend`
output variant under the BIP143 approximation); BIP322 over
text forms outside `TEXTS8`/`TEXTS20` (word-level differences,
SMF pipeline bytes — those axes are dead under the standard
digest and only revive if a BIP322 cell here hits); SLIP-0019
proof-of-ownership and other vendor proof formats beyond the
armor/prefix forms above.

Keyword-kwarg trap grep over `run.py` and this file: clean
(verified by grep before delivery). No f-strings in `run.py`
(concatenation only), so no split-f-string hazard. Base64 is
encode-only in `run.py` (payload form); the signature itself
is decoded only inside `oracle.decode_signature`.

## Verdict

**Pending CI** (no local execution per laws). Read the CI
printout as: KATs clean plus a `HIT family=… desc=… recid=…`
line names the exact signing-standard construction and text
form that recovers the target pubkey — that settles `z`
exactly and hands it to the `k`-extraction seats. KATs clean
with `hits=0` excludes every construction above (unique count
as printed): the signed `z` is then not a BIP322 simple
sighash, tagged-hash digest, header/recid/`s`-complement
reinterpretation, alt-wallet prefix digest, address-in-message
form, or armor wrap of our transcription at the modelled
granularity — leaving (1) a word-level text difference under
one of these standards, (2) a proof format outside the
residual list above, or (3) `z` is not derived from the text
by any signing standard at all (author solved for the message
bytes, seats 001/010) **[INFERENCE]**. Coordinator: record
per-family `unique_z` + HIT/`hits=0` here after the CI run
before any "not found" claim.

## Next step

If `hits=0` with KATs clean: do not widen signing-standard
variants further; the standard-digest and BIP322 families are
then both closed over this transcription, and the remaining
`z` value is obtaining the exact signed bytes from the author
(seat 050 question pack) or accepting non-text `z` and putting
all effort on the `k`-from-image route where `x(k·G) mod n ==
r` verifies without `z` — noting `d` extraction then still
needs `z` from somewhere. If HIT: record the construction
here and in ANALYSIS.md; never print or commit a hitting key.

Fix round (CI 48843992305 red): r + N >= P, so recids 2/3 have no
curve point; recovery now iterates VALID_RECIDS = [0, 1] only.
