# Seat 088 — wallet signing-format `z` census (non-BIP)

Status: **designed, CI-pending.** No local execution was performed
(CI-only law; write + grep only). Counts below are exact by
construction; the verdict becomes final only when CI prints it on
the integrating commit. A hit prints `HIT` + family/description/
recid/count only — never a scalar, never a WIF.

Labels: **[PROVEN]** CI-checked in this repo or arithmetic ·
**[CLAIM]** author/community statement · **[INFERENCE]** follows
from labelled premises · **[RECON]** reconstructed byte shape, not
observed vendor bytes.

## Hypothesis

Seat 080's Batch 09 ranking #8, and the last cheap `z` lane that
synthesis could name. Exact signed bytes are still unrecovered
after >73k dead variants **[PROVEN, ANALYSIS.md]**: 8,192 segment
layouts, seat 006 layout/separator/digest, seat 011
source-faithful forms, seat 012 digest × layout (incl. the
Electrum equivalence), seat 025 word substitutions, seat 041 SMF
pipeline, seat 067 raw views/archive captures, seat 072 BIP322 /
BIP137 / tagged-hash / alt-prefix / armor forms. None of those
seats censused **non-BIP wallet software formats**: what a
hardware wallet, mobile wallet, or RPC/CLI tool actually puts in
front of the ECDSA signer, or what byte serialization a mistaken
or idiosyncratic implementation might have hashed instead.
Settling `z` is the highest-value non-hit event in the programme:
with `k` from the image, `d` follows by algebra only once exact
`z` is known **[PROVEN arithmetic, seats 001/010]**, and exact
`z` recovery would also kill pipeline P6's necessity (seat 080).

Two outcomes are possible per construction, and the seat is built
so both are counted, never silently dropped:

1. **Proven equivalent to a dead construction** — generated,
   payload equality asserted in code, counted
   `equiv_skipped`, never recovery-tested again.
2. **Genuinely distinct `z`** — deduplicated by `z` against a
   seed set of the 8 dead standard `z` values, then
   recovery-checked against the target pubkey at recids 0/1
   only (`r + N >= P`, so recids 2/3 have no curve point
   **[PROVEN, seat 072 fix round]**; re-asserted in code).

## Method

`run.py`: deterministic, pure stdlib, no network, exit 0.
Recovery `Q = A_recid − (z·r⁻¹)·G` with `A_recid = r⁻¹·s·R_recid`
precomputed for recids 0/1, fixed-base 5-bit window multiplier
over `G`, target x compared in Jacobian form, parity resolved
only on an x match, x-only matches counted separately — the
machinery proven in seats 012/041/067/072. Dedup by `z`, seeded
with the standard-digest `z` of all 8 text forms below (dead by
seat 072 family `f_standard_texts` over its wider TEXTS20, and by
the 8,192-layout search for the layout subset). KATs gate the
verdict: window multiplier vs `oracle.mul_jac` (5 scalars incl.
0 and `n−1`), Jacobian hit test on the target point and its
parity flip, standard-payload equivalence vs
`oracle.message_z`, protobuf LEB128 / signed-LEB128 / field-tag
encodings, CBOR map/list/text/uint/negint encodings,
`s`-complement equivalence at both valid recids, and a synthetic
recovery roundtrip under a protobuf-payload `z` plus wrong-`z`
rejection. First 32 unique-`z` recoveries are cross-checked
against the slow oracle path. Any `KAT-FAILURE` / `kat_bad>0` /
`cross_bad>0` invalidates the run. Total generated (3,496),
equivalence-skipped (224), and the recovery-check cap (≤8,000;
by construction ≤ (3,496−224)×2 = 6,544) are asserted in code.

Text subset, justified: **TEXTS8** = base single-space,
`online\n`, prime `online\n\n` (the evidenced blank line), each
with/without trailing LF, plus curly-apostrophe prime and
all-LF segment joins — the seat 072 subset, so results compose
with its closure. **TEXTS4** = base, prime, prime+LF, segment-LF
for wide grids. **PRIME only** for serialization grids
(protobuf/APDU), where the serialization axes, not the layout,
are the hypothesis. A word-level text difference under a wallet
format is therefore a named residual (below), not coverage —
the same honesty boundary seats 041/067/072 drew.

Equivalence census honesty: the census proves that the
**modelled canonical payload** of each named wallet is
byte-identical to the standard signed-message payload
(`\x18Bitcoin Signed Message:\n` + varint + message, double
SHA256), so its `z` is already dead. It does not prove any
vendor's implementation does exactly that — which is precisely
why the deviation families below exist instead of the census
standing alone. Where a vendor's real serialization is not in
evidence in this repo (BitBox/Jade/Keystone field numbers,
Ledger's newer app protocol, exact SLIP-0019 bytes), the form
is labelled **[RECON]** and the residual is named.

## Families (generated counts, exact by construction)

| Family | Construction | Generated |
|---|---|---:|
| `a_equiv_census` | Modelled canonical payload of 20 named wallets (Bitcoin Core `signmessage` + `signmessagewithprivkey`, Electrum + Electrum-hardware, Trezor, KeepKey, Ledger, Coldcard, SeedSigner, Passport, Jade, BitBox, Sparrow legacy, Specter, BlueWallet/bitcoinjs, Coinomi, Mycelium, Trust WalletCore, Exodus, Keystone) × TEXTS8; payload equality asserted, all equivalent to dead standard `z`, counted skipped | 160 |
| `a_header_equiv` | Header bases 27/31/35/39 (address-type interpretations) × recid 0/1 × `s` sign × TEXTS4; base does not enter recovery and negating `s` flips recid parity, all equivalent, counted skipped | 64 |
| `b_protobuf_trezor` | Trezor/KeepKey `SignMessage` protobuf serialization hashed as bytes, PRIME only: 6 derivation paths (44/49/84/86 purpose, change-address, legacy 0/0) × coin_name absent/`Bitcoin`/`bitcoin` × script_type absent/3/4/0-explicit × address_n unpacked/packed × 3 field orders × 3 digests (double SHA256, single SHA256, standard-prefix over the protobuf bytes) | 1,296 |
| `b_protobuf_texts8` | Canonical-ish protobuf cell (84 path, `Bitcoin`, script_type 3, unpacked, canonical order) × TEXTS8 × 3 digests; PRIME cells dedup against the grid, counted skipped | 24 |
| `c_protobuf_generic` | Generic protobuf sign-request shapes **[RECON]** (BitBox/Keystone-class): message field number 1–4 × coin enum field absent/0/1 × path-string field absent/present × message first/last, PRIME, × 2 digests | 96 |
| `d_ledger_apdu` | Ledger APDU chunk serialization hashed as bytes **[RECON]**, PRIME: 3 paths × message chunk 32/64/128 × message-length encoding (Bitcoin varint / LEB128 / LE16 / BE16) × first-chunk P1 scheme (2) × APDU headers included/excluded × 2 digests. Headerless cells dedup across chunk sizes, counted skipped | 288 |
| `e_jade_cbor` | Jade-style CBOR-RPC `sign_message` request **[RECON]**: TEXTS4 × path as int list / path string × message as text / byte string × id absent/1/`"1"` × method `sign_message`/`signMessage` × 2 digests | 192 |
| `f_cose_sig_structure` | Cardano CIP-8 / COSE `Sig_structure` (multi-coin wallet form): TEXTS4 × protected header empty/`{1:-8}`/`{1:-7}` × external_aad empty/address × payload raw/hex × SHA256 / BLAKE2b-256 | 96 |
| `g_rpc_json` | JSON-RPC serialization hashed as bytes: 6 forms (Electrum/Core `signmessage` compact/spaced, id absent/0/1, params list/dict both key orders, `signmessagewithprivkey` method name) × TEXTS4 × standard digest / double SHA256 of the JSON bytes | 48 |
| `g_cli` | CLI command-line serialization: 8 forms (Electrum and Bitcoin Core CLI, double/single/no quoting, `-named`, `signmessagewithprivkey` placeholder, Sparrow/BlueWallet command shapes) × TEXTS4 × 2 digests | 64 |
| `h_input_encoding` | Message entered as an encoding and signed as literal text, standard digest: hex lower/upper, base64, base64 wrapped 64/76, base32, urlsafe base64, JSON string literal × TEXTS8 | 64 |
| `i_altchain_prefix` | Generic `<Chain> Signed Message:\n` headers for 20 chains seat 072 did not generate (Decred, Namecoin, Peercoin, Feathercoin, Viacoin, Groestlcoin, Qtum, Ravencoin, Komodo, Horizen, Blackcoin, Bitcoin SV, eCash, PIVX, Syscoin, Stratis, Neblio, Blocknet, Energi, Firo), each with correct length byte × varint on/off × single/double SHA256 × TEXTS4 | 320 |
| `i_special_multicoin` | Multi-coin special forms × TEXTS8: EIP-191 personal (decimal length, single/double, `0x45` version byte, `0x00` + validator placeholder), TRON prefix (single/double), Stellar prefix (with/without varint), Algorand `MX` + SHA512-truncation, Polkadot `<Bytes>` wrap, raw SHA512-truncation, length-prefixed recon form, Cosmos ADR-36 JSON sign doc, Tezos-style length-prefixed BLAKE2b-256 | 112 |
| `j_length_encodings` | Standard prefix with length encodings seat 012 did not generate: LEB128, signed LEB128, ascii decimal + colon/space/LF, parenthesised/bracketed decimal, LE64, BE64, LEB128 of prefix+message length, off-by-one ±1, char-count ascii (differs from byte count only on the curly text), varint/LEB128 with NUL-terminated message, float-form decimal — 16 forms × prefix with/without its length byte × single/double SHA256 × TEXTS4 | 256 |
| `k_tagged_wallet` | Wallet-name tagged hashes: 12 tags (Trezor, Ledger, Electrum, Sparrow, BlueWallet, Coinomi, Mycelium, Trust Wallet, Exodus, Coldcard, Jade, BitBox) × tagged-hash / double-SHA256(tag+msg) / SHA256(tag+`:`+msg) × TEXTS4. BIP0322 tags are dead (seat 072) and not regenerated | 144 |
| `l_chunk_merkle` | Hardware chunk-hash forms: chunk 32/64/128/255/512 × concat-of-SHA256 then double SHA256 / pairwise merkle root / index-prefixed chunk hashes / per-chunk standard digest concat × TEXTS4 | 80 |
| `m_truncation` | Wallet textbox / device display truncation, standard digest: first 16/32/64/100/128/200/255/256/512/768/1024 chars × TEXTS4. Limits past the text length dedup against seeded/full forms, counted skipped | 44 |
| `m_first_part` | First line / first segment / last segment only, standard digest × TEXTS4 | 12 |
| `n_gui_wrap` | GUI sign-dialog copy wraps beyond seat 072's armor/address templates: 12 labelled/JSON/signed-by wraps with address and signature lines × TEXTS4, standard digest | 48 |
| `o_slip19_proof_recon` | SLIP-0019-style proof-of-ownership templates **[RECON]**: 8 wraps × TEXTS4 × standard digest / double SHA256 | 64 |
| `p_multisig_cosigner` | Multisig cosigner sign-message templates (2-of-3, cosigner index, Electrum/Sparrow multisig labels): 6 wraps × TEXTS4, standard digest | 24 |

Total generated **3,496** (asserted in code), of which **224**
are equivalence-census cells counted skipped without recovery,
leaving at most 3,272 candidate `z` constructions and at most
6,544 recovery checks (unique `z` × recids 0/1), under the
8,000 cap. CI prints per-family `generated` / `unique_z` /
`skipped_seen` / `equiv_skipped`, the equivalence census total,
`variants_generated`, `unique_z`, `recovery_checks`, `cross_bad`,
`x_only`, `hits`, and elapsed. One windowed multiplication per
unique `z` plus two Jacobian adds; bounded well under the 45 s
seat budget at seat 072's measured rate class (~5.4k unique `z`).
Expected on a negative: `kat_bad=0`, `cross_bad=0`, `hits=0`,
exit 0.

## Traps and bounded overlaps

- **Recids 2/3 do not exist here.** `r + N >= P` **[PROVEN]**;
  iterating them crashed seat 072's first CI round. This seat
  asserts `VALID_RECIDS == [0, 1]` and never constructs them.
- **`s`-complement and header base are not new checks.** Both
  collapse to recid parity / no-op and live in the equivalence
  census, KAT-asserted, not in the recovery count.
- **Dedup is by `z`, seeded.** Any deviation cell that lands on
  a dead standard `z` (truncation past end-of-text, headerless
  APDU chunk-size duplicates, PRIME protobuf cells repeated in
  the TEXTS8 family) is counted `skipped_seen`, never re-tested
  and never silently dropped.
- **Char count vs byte count** only separates on the curly
  prime text; on ascii texts that length form is a distinct
  ascii-decimal payload, not a duplicate of the varint form.
- **JSON/CLI escaping:** the text contains an apostrophe, so
  single-quote shell form and JSON string form are genuinely
  different bytes from the raw text; both are generated as a
  wallet would serialize them, not hand-escaped.
- **Bounded overlap with dead space, deliberate:** generic
  alt-chain prefixes extend seat 072's 12 headers to 20 new
  chains with the same shape; a few length forms (BE64, ascii
  decimal family) recur only crossed with the no-length-byte
  prefix and separator variants seat 012 never combined. No
  BIP322, BIP0322-tag, armor, or classic digest×layout cell is
  regenerated.
- Keyword-kwarg trap grep over `run.py` and this file: clean
  (verified by grep before delivery). No f-strings in `run.py`
  (concatenation only), so no split-f-string hazard. Base64 is
  encode-only (input-encoding family); the signature itself is
  decoded only inside `oracle.decode_signature`.

## Verdict

**Pending CI** (no local execution per laws). Read the CI
printout as: KATs clean plus a `HIT family=… desc=… recid=…`
line names the exact wallet format + text form that recovers
the target pubkey — that settles `z` exactly, hands it to the
`k`-extraction seats, and removes P6's necessity. KATs clean
with `hits=0` excludes every construction above (unique count
as printed) and closes the non-BIP wallet-format lane at the
modelled granularity: canonical wallet signing is then
equivalence-census dead, and no serialized-request, RPC/CLI,
input-encoding, multi-coin-prefix, length-encoding, tagged,
chunk-hash, truncation, GUI-wrap, proof-of-ownership, or
multisig-cosigner form of our transcription recovers the
target — leaving (1) a word-level text difference under one of
these formats, (2) a vendor serialization outside the
**[RECON]** grids, or (3) `z` is not derived from the text by
any wallet format at all (author solved for the message bytes,
seats 001/010) **[INFERENCE]**. Coordinator: record per-family
`unique_z` + HIT/`hits=0` here after the CI run before any
"not found" claim.

## Residual not covered

Named so no future seat over-claims this closure: exact vendor
serializations not in evidence here (BitBox02/Keystone protobuf
field numbers, Ledger's newer Bitcoin app protocol and its
wallet-policy sign-message flow, exact SLIP-0019 proof bytes,
Jade's real CBOR key set); Keccak-256 constructions (EIP-191
with true Keccak, EIP-712 typed data) — `hashlib.sha3_256` is
NIST SHA3, not Keccak, so those cells were skipped rather than
mislabelled, and a pure-Python Keccak would need its own KAT
seat; BIP322 full/proof-of-funds (dead lane, seat 072);
Wasabi/BTCPay BIP322-native sign-message; real xpub/WIF-bearing
serializations (no such value is in the puzzle; placeholders
only); wallet formats over text forms outside TEXTS8/TEXTS4/
PRIME (word-level differences, SMF pipeline bytes — dead under
the standard digest, reviving only if a cell here hits);
device-rejection behaviour for over-long messages (a wallet
that refuses to sign produces no `z` at all).

## Next step

If `hits=0` with KATs clean: do not widen wallet-format grids
further. The `z` question is then closed over every named
signing construction the programme can model — classic digest,
forum pipeline, raw captures, BIP322/BIP137, and now non-BIP
wallet formats — and the remaining `z` value is obtaining the
exact signed bytes from the author (seat 050 question pack) or
accepting non-text `z` and putting all effort on the
`k`-from-image route where `x(k·G) mod n == r` verifies without
`z`, noting `d` extraction then still needs `z` from somewhere.
If HIT: record the construction here and in ANALYSIS.md; never
print or commit a hitting key.
