# cinch-siphash

SipHash in Cinch: a short tag of a message, made with a secret 16-byte key. Someone without the key
can't make a valid tag for a message of their own, which is why hash tables that hold data from
strangers use it, and why it can check who sent a short message. It is one of the
[Cinch Ports](https://github.com/pehr-net/cinch-ports).

## Status

Working status, 2026-12-25. **Don't rely on it for security yet.**

| | |
| --- | --- |
| Built | SipHash-2-4 and SipHash-1-3, tags of 64 and 128 bits, for a whole message or one in pieces, by Cinch's Stage 3 compiler |
| Tested | All 9,064 tags compared with the authors' agree, and the 6 checks of the test suite pass |
| Proved | Nothing yet |
| Not done | The seed compiler refuses this version; the compiled code has not been checked for branches that depend on the key; speed is not measured; it can't be called from Rust or Python yet |

No fault that gives a wrong tag is known. "What has been tested" and "Not done yet" below say more.

SipHash is by Jean-Philippe Aumasson and Daniel J. Bernstein. This port follows their reference code
in C ([veorq/SipHash](https://github.com/veorq/SipHash) at 32d067603), taken under CC0-1.0.
[NOTICE](NOTICE) has the full credits and [upstream.json](upstream.json) every pin.

**An independent port, owned by Pehr Anderson, in deference to the upstream authors.** It is not
affiliated with or endorsed by them or by the Cinch project. Where a tag differs from theirs, the
bug is ours.

## Scope

| Part | State |
| --- | --- |
| SipHash-2-4, the authors' default, and SipHash-1-3, with fewer rounds, for hash tables | Written |
| Tags of 64 and of 128 bits | Written |
| A message given whole, or in pieces of any length | Written |
| A key from its 16 bytes; a tag as the authors' bytes | Written |
| Checking a tag with a function of its own | Not in this version; see "Using it" |
| Calling it from Rust, Python and C | Planned |
| Other numbers of rounds, and HalfSipHash | Left out |

The form for messages in pieces is this port's own: the reference code takes only a whole message.

## Using it

A program imports `siphash/siphash`.

```
hash64 Sip24 key message          -- a 64-bit tag, one word
hash128 Sip24 key message         -- a 128-bit tag, two words
tag128 (update128 (update128 (open128 Sip24 key) first-piece) second-piece)
```

- a. Use `Sip24` for a tag that says who sent a message. `Sip13` is for hash tables.
- b. Use 128 bits for messages. Each guess at a 64-bit tag succeeds with a chance of 1 in 2^64, which
  is enough for a hash table or a short-lived check.
- c. Compare two 128-bit tags by joining both differences and testing once, as the header of
  `siphash/siphash.cinch` shows. Comparing one word and then the other tells a sender, by the time
  taken, when the first half is right.
- d. The key is 16 bytes from a secure random source, not a password. Use a separate key for each
  purpose, and never one key with both `Sip13` and `Sip24`.
- e. Whoever knows the key can make messages with equal tags, so it doesn't replace a hash without a key.
- f. Pieces are joined with no mark between them: "ab" then "c" gives the same tag as "a" then "bc".
  Where fields matter, put their lengths in the message.
- g. Keys are not wiped from memory.

## What has been tested

All on programs built by Cinch's Stage 3 compiler at dd48b4847.

- **Against the authors:** 9,064 tags, and every one agrees. They cover both numbers of rounds and both
  tag sizes, for messages of 0 to 1,100 bytes, whole and in pieces. 128 of them are checked against the
  authors' published vectors, which exist for SipHash-2-4 only. The rest, SipHash-1-3 included, are
  checked against the authors' C code, built at the same number of rounds.
- **The test suite:** 6 checks pass. They include the worked example in the SipHash paper, keys of the
  wrong length, and a 40-byte message cut into three pieces in every possible way.

## Not done yet

- a. **The seed compiler.** Cinch's other compiler, written in Rust, refuses this version. A repair is
  written and not yet run.
- b. **Proofs.** None is claimed. The aim is to prove that every read stays inside its buffer, that
  every loop ends, and that a message in pieces gives the tag of the whole.
- c. **Independence from the secret.** By reading, no branch and no memory address in the source
  depends on the key or on the state made from it. The compiled code has not been checked, and a
  compiler can add such a branch.
- d. **Speed.** Not measured. The comparison with the Rust crate `siphasher` and the Python package
  `siphash24` is written and has not run.

## Working here

Cinch, and anything third-party, runs only on a machine set aside for it, through the driver in
[cinch-ports](https://github.com/pehr-net/cinch-ports), whose README says how to name a machine of
your own. `run.py --list` shows this port's steps: `stage3` runs the test suite, and `fetch` and then
`conformance` run the comparison with the authors.

## Licence

Apache-2.0: [LICENSE](LICENSE). The authors' code that this port follows is taken under CC0-1.0:
[LICENSE.siphash](LICENSE.siphash).
