# Seat 058 — PGP packet bytes as selectors and pads

## Hypothesis

The PGP message may be more than a container for the proven plaintext
`2e0a` (password `already mentioned`, seat 007). Its packet bytes —
SKESK header/fields/salt/S2K count octet, SEIPD header/version/
ciphertext, armor base64 text, CRC24 checksum — could be a second
channel, in one of three shapes:

1. **Selectors**: subset bytes as 1-based positions into the 256-emoji
   draw order, exactly the proven `s`-byte mechanism (seat 003),
   read as low-byte streams.
2. **Pads**: subset bytes XORed / added / subtracted over known base
   streams (headline H body, sel9 streams, bounded arm-A windows) —
   i.e. H or an arm-A window is a masked scalar and the packet is
   the mask.
3. **Direct**: subset bytes tiled/truncated/aligned to 32 bytes, or
   read as a whole integer mod n.

Every candidate is checked in both roles: `k` iff `point.x mod n == r`
(z-free), `d` iff `compress(point) == target pubkey`. A hit prints
`HIT` plus family name and counts only — never the scalar.

## Method

`run.py` is pure stdlib, deterministic, no network, exit 0 on a clean
negative. No local execution; CI is the judge.

**Armor decode with explicit padding validation** (the signature's
missing-`J`/padding incident is the standing base64 trap): length
`% 4 == 0` guard, `=` only as 1–2 trailing pad characters, strict
alphabet (`validate=True`), and a canonical re-encode roundtrip that
rejects non-canonical trailing bits. The validator is control-tested
on synthetic bad strings (`QQ`, `Q===`, `Q=Q=`, `QR==`, `QUJ$`, …).
CRC24 is verified against the `=D+ub` checksum.

**Generic packet parsing** (RFC 4880 §4.2: old/new format headers,
definite and partial lengths); subsets are sliced from parsed fields,
not hardcoded offsets. Structure re-derived and asserted against
seat 007: SKESK tag 3 body 13 (`8c 0d`; version 4, AES-256, iterated+
salted S2K, SHA-512, salt `5708258122f19519`, count octet `ff` =
65,011,712 octets, no encrypted session key), SEIPD tag 18 body 55
(`d2 37`; version 1, 54 ciphertext octets). SEIPD has **no IV octet**
(zero IV); `zero_iv16` is an explicit subset and the first ciphertext
block is named `ct_prefix16`, not an IV.

**25 named subsets**: `raw_all` (72), `armor_b64_ascii` (96),
`checksum_bytes` (3), `skesk_raw/header/body/fields4`, `salt` (8),
`count_octet` (1), `salt_count` (9), `seipd_raw/header/body/version`,
`ciphertext` (54), `ct_prefix16/18`, `ct_after_prefix` (36),
`ct_last22`, `ct_first32`, `ct_last32`, `headers_concat`,
`zero_iv16`, plus the two known-content companions `plaintext_2e0a`
and `password_ascii`.

**Families** (generated counts by construction; unique counts are
printed by CI):

| Family | Construction | Generated |
|---|---|---|
| selector | 25 subsets × 5 modes (`skip_zero`, `wrap_zero` 0→256, `plus1`, `arma_skip`, `arma_wrap`) × 3 orders (as-is, sorted = draw order, reversed) × 2 encodings (full low bytes, first-codepoint low byte) = 750 streams, minus 12 empty (`zero_iv16` under the two skip modes) = 738 streams × 3 forms (tile32, first32/zpad-right, last32/zpad-left) × BE/LE | 4,428 |
| pad | 25 subsets × 3 pad forms (tile32, reversed-tile32, right-aligned) = 75 pads × bases × 5 ops (XOR, byte add, byte sub base−pad, int add mod n, int sub mod n; byte results read BE) | 375 × bases |
| direct | 25 subsets × (4 byte forms × BE/LE + whole-integer mod n BE/LE) | 250 |

Bases (32 bytes each): H body, sel9 s-order stream, sel9
reverse-draw stream, sel9 first-codepoint streams (sorted and
s-order) tiled, arm-A full low-byte stream in non-overlapping
32-byte chunks capped at 8 plus its last 32 bytes, and arm-A
first-codepoint stream (128 bytes) in 4 chunks. Bases therefore
number 14–18 depending on the arm-A full-stream length (printed by
CI), so pad generated is 5,250–6,750 and total generated is
9,928–11,428. Candidates are deduplicated globally by scalar value;
zero / ≥ n scalars are counted as skipped, never checked.

**Controls** (asserted; failure invalidates the verdict):
transcription shape (256 rows, arm A odd / B even), sel9 positions
`11,41,43,91,137,161,171,177,217` reproducing the H body byte-for-byte
and H on-curve under prefix `03`; the selector pipeline itself
reproducing H from the `s` bytes (skip-zero, sorted, full encoding);
base64 validator accept/reject cases; armor raw length 72, CRC24
match, checksum bytes `0feb9b`; packet tags/lengths/headers and all
SKESK/SEIPD field values above; zero-pad identity on H; and the
window-4 Jacobian multiplier agreeing with `oracle.mul_jac` on
`1, 2, 3, 15, 16, 255, 256, s, r, n−1`.

## Verdict (conditional on CI)

Written before CI ran (CI-only law); the run's own printout is the
verdict. Read it as:

- `control_ok=True` and `hits=0`: PGP packet bytes are **dead** as
  position selectors (all five zero/index conventions, both
  encodings), as XOR/add/sub pads over H, the sel9 streams and the
  bounded arm-A windows, and as direct tiled/truncated/whole-integer
  scalars — in both `k` and `d` roles. The packet then carries
  nothing beyond its proven plaintext, at least in these shapes.
- `HIT count=… families=…`: that family is the channel; the scalar
  is deliberately not printed and must be recovered by re-running
  the family construction offline under coordinator control.
- Any control assertion failure: implementation or data bug; no
  verdict counts until fixed. Prime suspects, in order: the
  mixed-addition Jacobian formula, packet slicing, base64 validator.

Known bounds of the negative, if it lands: pad byte-results are read
big-endian only; pad subtraction is base−pad only (pad−base is the
negation family, not covered); arm-A windows are non-overlapping
chunks capped at 8 plus last-32 (no sliding windows, no arm-B
bases); selector encodings are full/first low byte only (no UTF-8,
no last-codepoint). The S2K-derived key itself (SHA-512 of
salt+password iterated) is **not** used as a pad/selector here — it
is key material, and seat 007's decryption already accounts for it.

## Next step

- If CI misses with controls green: close the packet-bytes channel
  in ANALYSIS/README alongside the other dead families; the PGP
  object's remaining content is the `.`+LF reading (seat 007
  interpretation list), not its bytes.
- If a follow-up is wanted despite a miss, the cheapest uncovered
  variants are pad−base / little-endian pad results and sliding
  arm-A/arm-B windows — but each is a widening of a dead family and
  should rank behind the Batch 06 synthesis seat's ordering.
