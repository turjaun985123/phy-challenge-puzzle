# Artifacts, end to end

Source thread: https://bitcointalk.org/index.php?topic=5584952.0
Record: https://privatekeys.pw/puzzles/phy-challenge ·
https://puzzles.agntn.dev/collections/phy

## 1. The signed text (first post, 2026-06-05 19:15:46)

Whitepaper-abstract parody. Swapped phrases are load-bearing until proven
otherwise: *modular values*, *fractional* reserve, *prevent private key
recovery*, *spacestamps … carefully measuring*, *phylo-based
proof-of-equivalence*, *chain … serves the chain*, *minimal structure*.

> A purely P2P version of modular values would allow online payments to be
> sent directly from one party to another without going through the fractional
> reserve banking system. Digital signatures provide part of the solution, but
> the main benefits are lost if a trusted third party is still required to
> prevent private key recovery. We propose a solution to the problem using a
> peer-to-peer network. The network spacestamps information by carefully
> measuring it into an ongoing chain of phylo-based proof-of-equivalence,
> forming a record that cannot be changed without redoing the
> proof-of-equivalence. The chain not only serves as proof of the sequence of
> events witnessed, but proof that it serves the chain. The network itself
> requires minimal structure. ================= The kTimesG 2026/06/05 Bitcoin
> has worst weekly fall since 2022 looks bad this bearish cycle around and no
> end is in sight, so here's a puzzle for everyone, no loose ends, no hashing.

Exact byte layout (line breaks, the "extra LF") is an open experiment —
`tools/oracle.py` tries the documented variants and CI reports which one
recovers the funded pubkey. Community result: the complete text, no trailing
newline, verifies.

## 2. The signature

As first posted, one character short (the author's cat / BACKSPACE incident;
ASCII 8). Corrected 2026-07-29 after NotATether found the missing `J`:

```
J0d1vHyLWQXkQWZBhfQmZWu8jgXA54DgLx+bPJQNBrL4AAAAAAAAAAAAAAAAAAAAAAAAAAAAAABbiQspK6Gr2bE=
```

Decoded: 65 bytes, header `39` (BIP137 P2WPKH, recovery id 0, compressed),

- `r = 4775bc7c8b5905e441664185f426656bbc8e05c0e780e02f1f9b3c940d06b2f8`
- `s = 00…00 5b890b292ba1abd9b1` — **23 leading zero bytes**, 9 significant bytes

A random ECDSA `s` never looks like that. This signature was constructed
backwards, and the 9 significant bytes are data. That is the centre of the
puzzle.

Recovered: pubkey `02425afd…6650eb`, HASH160
`1866a383a757092447cd64051779c1dc6c16e7a5`, address
`bc1qrpn28qa82uyjg37dvsz3w7wpm3kpdea957nm9p`, funded 800,000 sats on
2026-06-21, never spent.

## 3. The image

`assets/puzzle.png`, 2048×2048, sha256
`baf3ed80ffd8d2a1c17cdc8e212910abffdda4ede0b5900d542f587ef346cdc9`.
256 grey emojis in a spiral (two arms, A/B, per community transcription)
around one gold Bitcoin coin. Skin tones are part of the data; the image was
redrawn in greyscale, and a precise normalization exists that is easier than
grayscale-to-tone conversion. A full community transcription of all 256
emojis (position, arm, glyph, name, skin tone) was posted by SecretAdmirere
on 2026-08-22 (thread page 2) — to be re-derived and validated, not trusted.

## 4. The PGP hint (2026-06-21)

```
-----BEGIN PGP MESSAGE-----

jA0ECQMKVwglgSLxlRn/0jcBn0f9h3kbilK/NDDWZCkuONpev7JZbbw+l6uVZC0N
aJFXTLG6sbLXr6t0z3scptSM3vWBCmOU
=D+ub
-----END PGP MESSAGE-----
```

Symmetrically encrypted; "the password's already mentioned". Community
decryption yields `2e0a` — a period followed by a line feed. The author
confirmed it is a hint, not the missing signature character.

## 5. What is NOT in the puzzle

No seed phrase evidence, no published key material, no range to search.
The author rejected Kangaroo explicitly (2026-07-29) and says the smart
approach finds the solution in ~4 milliseconds (2026-09-15).
