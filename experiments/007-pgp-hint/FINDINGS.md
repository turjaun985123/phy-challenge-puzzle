# Seat 007 — PGP hint

## Hypothesis

The armored PGP message decrypts with a passphrase that was "already
mentioned" (author, 2026-06-21), and the plaintext is the community-claimed
`2e0a` (`.` + LF), which the author confirmed is a hint and **not** the
missing signature character (that was `J`, the ASCII-8 cat incident).
If a candidate passphrase makes the MDC verify, the claim is proven
in-repo and the exact passphrase is identified; the `.`+LF then has to be
read as an instruction about the signed text / layout.

## Method

`run.py` is pure stdlib, no network, deterministic, exit 0 on a negative
result. It implements, in-seat:

- Armor decode: base64 body + CRC24 (poly `0x1864CFB`, init `0xB704CE`)
  verification against the `=D+ub` checksum.
- Packet parsing: old- and new-format headers, definite and partial body
  lengths; SKESK (tag 3) and SEIPD (tag 18) / SED (tag 9) handling,
  including the optional encrypted-session-key branch of SKESK.
- S2K: simple / salted / iterated+salted (RFC 4880 §3.7.1), parsed from
  the packet, not assumed. Iterated material (`salt + passphrase`
  repeated to the octet count) is fed to `hashlib` in ~1 MiB blocks whose
  length is a multiple of the pattern length, preserving repetition
  alignment at C hashing speed.
- AES-128/192/256 encrypt + decrypt in pure Python. The S-box is
  **generated** from GF(2^8) inversion + the affine transform (no
  transcribed table to mistype); key expansion, ShiftRows/MixColumns and
  their inverses follow FIPS-197 state layout (`col*4+row`).
- OpenPGP CFB with prefix check bytes, with the packet-type distinction
  that matters: **SEIPD (tag 18) does no resynchronization** (plain CFB,
  zero IV, RFC 4880 §5.13); SED (tag 9) resynchronizes after the
  blocksize+2 prefix (§13.9). Both paths are implemented and self-tested.
- MDC verification for SEIPD: SHA1 over `prefix(18) || inner || d3 14`
  must equal the trailing 20 octets of the `d3 14 04 …` MDC packet.
  Inner literal packet (tag 11) extraction, with a compressed-packet
  (tag 8: ZIP/ZLIB/BZIP2) unwrap if present.

Known-answer self-tests print `KAT … PASS/FAIL` and never crash the run;
a KAT failure prints a loud `KAT-FAILURE` line, still exits 0, and
**invalidates the verdict** until fixed:

- CRC24 check value for `123456789` = `0x21CF02`.
- S-box spot values `S(0x00)=0x63`, `S(0x53)=0xED`.
- FIPS-197 vectors, encrypt and decrypt, for AES-128/192/256
  (key `000102…`, plaintext `00112233…eeff`).
- S2K block feeding vs a naive repeated-material construction.
- Hand-built CFB encrypt→decrypt roundtrips for both the SEIPD
  (no-resync) and SED (resync) modes.

Success criterion: MDC verifies (definitive), and the extracted literal
data is reported as hex and compared against `b".\n"`. A found passphrase
is a puzzle-public phrase and is printed; no key material is printed.

## Packet structure (hand-decoded from the armor; CI printout confirms)

Decoding the first base64 groups by hand (reading only, no local
execution): `jA0E…` → `8c 0d 04`, `CQMK` → `09 03 0a`, then salt and count
bytes, then `0jcB…` → `d2 37 01 9f…`. That gives:

| Field | Value | Meaning |
|---|---|---|
| Packet 1 header | `8c 0d` | old-format, tag 3 (SKESK), body length 13 |
| SKESK version | `04` | |
| Cipher algo | `09` | **AES-256** (key 32, block 16) |
| S2K type | `03` | iterated + salted |
| S2K hash algo | `0a` | **SHA-512** |
| Salt | `5708258122f19519` | 8 octets |
| S2K count octet | `ff` | (16+15) << (15+6) = **65,011,712 octets** hashed per candidate |
| Encrypted session key | — | none: body is exactly 13, so the S2K output **is** the AES-256 key (first 32 of the 64-octet SHA-512 context; no zero-preload context needed) |
| Packet 2 header | `d2 37` | new-format, tag 18 (SEIPD), body length 55 |
| SEIPD version | `01` | then 54 octets of ciphertext |
| Armor checksum | `=D+ub` | CRC24 `0x0feb9b` expected |

This is exactly the shape of a stock `gpg --symmetric` encryption
(AES-256 + SHA-512 S2K at a calibrated count + MDC). The count is the
binding constraint on candidate volume: each try hashes ~65 MB.
At C-speed SHA-512 that is roughly 0.07–0.15 s per candidate per core,
so a ~2000-candidate list cannot fit the <30 s CI budget; the list is
capped at **224 candidates** and fanned out over up to 4 worker
processes (serial fallback if multiprocessing is unavailable).
224 × 65 MB ≈ 14.6 GB of hashing total.

Size accounting (inference, labelled): 54 ciphertext octets
= 18 prefix + 14 inner + 22 MDC packet. If the literal data really is
the 2 octets `2e0a`, the literal packet overhead is 12 octets, which
fits a 2-octet packet header + format(1) + filename-length(1) +
**4-octet filename** + timestamp(4) + data(2) — i.e. the author
likely encrypted a small named file (4-char name) rather than piping
stdin, or the data is longer and the filename shorter. CI prints the
literal format/filename/data length on a hit, settling this.

## Candidates (224, prioritised, deterministic)

In order: (1) top guesses — the swapped phrases (`phylo-based
proof-of-equivalence`, `proof-of-equivalence`, `modular values`,
`fractional reserve`, `spacestamps`, `minimal structure`), the closing
line (`no loose ends`, `no hashing`, combined), `kTimesG`,
`Phy Challenge`, `final useful sign` / `useful sign` / `sign` /
`signature` (the author's own framing: "A final useful sign (the
password's already mentioned)"), the quoted phrase itself and variants,
`inside-out`, single swapped words, and other load-bearing phrases;
(2) every distinct word of the signed text in order, plus lowercase
twins of capitalised words — covering any single mentioned word;
(3) extras — dates (`2026/06/05`, `2026-06-05`, `20260605`, …), the
`=================` separator, the meta-clue `gvonys fhelucrM kbZ` and
its tokens, `This is a hint.`, `cracking face`, ASCII-8 / backspace /
`J` material, shuffle/repeat and think-outside-the-box emoji strings,
`phyllotaxis`; (4) case/separator/punctuation variants of the top
phrases (lower/upper/title, hyphen↔space, squashed, underscored,
trailing `.` / `!`) filling up to the 224 cap. The pool is deduplicated
preserving order; the script prints the exact count tried and the
check-byte pass count (false check passes expected ≈ 224/65536 ≈ 0).

Note on timing: several extras (`inside-out`, meta-clue, emoji) were
only mentioned *after* the PGP post, so they cannot be what "already
mentioned" meant on 2026-06-21; they are included at low priority
because the seat brief asked for them, behind everything from the
first post.

## Verdict (conditional on CI)

Written before CI ran (CI-only law); the run's own printout is the
verdict. Read it as:

- All `KAT … PASS` lines present **and** `RESULT HIT candidate …`
  with `mdc_ok True`: passphrase identified, plaintext hex printed,
  `plaintext_claim_2e0a True/False` settles the community claim
  byte-for-byte. MDC verification makes a false positive negligible.
- KATs pass and `RESULT no candidate verified; hits=0`: the 224
  candidates above are excluded; the `2e0a` claim remains
  community-only, neither proven nor refuted (the passphrase is some
  other mentioned phrase/formatting).
- Any `KAT … FAIL`: implementation bug; no verdict counts. Fix round
  first (AES tables/logic are the prime suspect — mitigated by the
  generated S-box and FIPS-197 vectors, but unverified until CI).

## What `.` + LF would instruct (interpretation, labelled speculation)

Cross-ref seat 006 (text-parody diff) territory; semantics only here.
Ranked readings:

1. **A sentence ends, then a line break** — i.e. in the exact signed
   bytes, some `.` is followed by `\n` instead of a space: a
   period+LF joiner between sentences/segments. This is the reading
   that interacts with the still-open exact-layout problem
   (8,192 space/LF variants in ANALYSIS.md recovered nothing, so if
   this is right, the LF sits somewhere those variants did not put
   it, or combines with another byte difference). The author's
   2026-08-28 "the extra LF cannot simply be removed / fixed" keeps
   this alive.
2. **Trailing `.\n` at the very end** — the text already ends
   `…no hashing.`, so the hint would be "add the LF after the final
   period". Weakened by the community claim that the text verifies
   with no trailing newline, and by the layout search covering
   trailing-LF variants without a recovery.
3. **"Full stop, next line" as a reading instruction** — stop at a
   period and continue on the next line / next code: e.g. the
   sentence-final words, or the line after the separator
   (`=================`), or the second code (the signature) as the
   "next line" after the text's final period. Fits "final useful
   sign": the period is the sign.
4. **`.` as a point/decimal** — fractional parts (phyllotaxis,
   `fractional`, `modular values`): the dot marks the fractional
   part, LF marks taking the next line/term. Thematic, unfalsifiable
   from this seat.
5. Dead reading (author-denied): `.` as the missing signature
   character. It was `J`.

## Next step

- If CI hits: record passphrase + plaintext + literal filename here via
  the coordinator's fix round, and hand the period+LF reading to
  seat 006 / Batch 02 layout work.
- If CI misses with KATs green: Batch 02 should widen the phrase space
  systematically (all bigrams/trigrams of the first post, headline
  variants, title/author/date concatenations) — but budget honestly:
  at ~65 MB SHA-512 per candidate, 10,000 candidates ≈ 650 GB of
  hashing ≈ 15–25 min/core, so that belongs in a dedicated parallel
  CI job or a hashcat-style GPU run, not a <30 s seat script. The
  expensive S2K count itself is evidence the passphrase was meant to
  be *guessed from the post*, not brute-forced.
