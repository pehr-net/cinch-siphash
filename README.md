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
| Tested | All 10,380 tags compared with the authors' agree, the 18 checks of the test suite pass, and 64 calls from Rust and Python give the right answers |
| Proved | For a message, key and tag of any length: every read and write stays inside its buffer, nothing can trap, and every loop stops. Not proved: that the tag is right |
| Checked by hand | In the machine code of one program built for x86-64, no branch and no memory address depends on the key |
| Speed | 8% to 53% slower than the Rust crate `siphasher`, on messages of 1 KiB and 64 KiB |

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
| A number added to a message as its little-endian bytes: 8, 16, 32 or 64 bits. Rust's `write_usize` is the 64-bit one, as on x86-64; where a word is smaller, Rust's own gives another tag | Written |
| A key from its 16 bytes; a tag as the authors' bytes, as hex digits, or, for 128 bits, as one number | Written |
| Checking a tag with a function of its own, for SipHash-2-4 | Written |
| Calling it from Rust and Python | Written; see [docs/package-readme.md](docs/package-readme.md) |
| Calling it from C | Planned |
| Other numbers of rounds, and HalfSipHash | Left out |

The form for messages in pieces is this port's own: the reference code takes only a whole message.

## Using it

A program imports `siphash/siphash`.

```
hash64 Sip24 key message          -- a 64-bit tag, one word
hash128 Sip24 key message         -- a 128-bit tag, two words
tag128 (update128 (update128 (open128 Sip24 key) first-piece) second-piece)
verify128 key message tag         -- whether the tag is the message's
```

- a. Use `Sip24` for a tag that says who sent a message. `Sip13` is for hash tables.
- b. Use 128 bits for messages. Each guess at a 64-bit tag succeeds with a chance of 1 in 2^64, which
  is enough for a hash table or a short-lived check.
- c. Check a tag with `verify128`, or with `same-tag128` for a message in pieces. Comparing one word
  and then the other tells a sender, by the time taken, when the first half is right.
- d. The key is 16 bytes from a secure random source, not a password. Use a separate key for each
  purpose, and never one key with both `Sip13` and `Sip24`.
- e. Whoever knows the key can make messages with equal tags, so it doesn't replace a hash without a key.
- f. Pieces are joined with no mark between them: "ab" then "c" gives the same tag as "a" then "bc".
  Where fields matter, put their lengths in the message.
- g. Keys are not wiped from memory.

## What has been tested

All on programs built by Cinch's Stage 3 compiler at dd48b4847.

- **Against the authors:** 10,380 tags, and every one agrees. They cover both numbers of rounds and both
  tag sizes, for messages of 0 to 1,100 bytes, whole and in pieces, and for up to 200 numbers of one
  to eight bytes. Some are read back as hex digits or through one 128-bit number. 384 of them are
  checked against the authors' published vectors, which exist for SipHash-2-4 only and are 128. The
  rest, SipHash-1-3 included, are checked against the authors' C code, built at the same number of rounds.
- **The test suite:** 18 checks pass, built by either of Cinch's compilers. They include the worked
  example in the SipHash paper, keys of the wrong length, a 40-byte message cut into three pieces in
  every possible way, and the refusal of a tag with any one bit wrong.
- **From Rust and Python:** 64 calls through the Rust and Python packages, each installed
  offline as a user would, give the right answer or the right refusal, the same from both, and nothing
  leaked. The packages are not published.
- **Independence from the key:** the machine code of `ct.cinch`, built for x86-64 at optimisation
  level 2, was read by hand. Every branch and every address in it depends on a length, a count of
  bytes, a kind of object or the number of rounds, never on the key, the state or a tag. A tag is
  compared with one test of both halves. This holds for that program and that compiler only: another
  version can compile the same source differently, and the time taken was not measured.

## What has been proved

Cinch's compiler checks the first two when it builds the library, and refuses a library for which they
fail. The third is read from the types the compiler found and from the source.
[port.json](port.json) states each claim in full, and [proofs/result.json](proofs/result.json) records
the last check.

- **Memory:** every byte read or written lies inside the message, key or tag it belongs to, whatever
  their lengths. No input can make the library trap. Running out of memory is outside the claim.
- **Loops:** every loop stops.
- **No side effects:** the library does no input or output and calls no C function of its own.

For each claim there are small programs with the claim made false, such as a read allowed one byte too
far. There are 14, and the check refuses every one ([proofs/false](proofs/false)).

These claims cover `siphash/`, not `cinch-siphash.cinch`, which takes addresses from Rust and Python and
trusts the lengths given with them. They say nothing of whether a tag is right; that is tested.

## Not done yet

- a. **Proofs of the tag itself.** The next aim is that a message in pieces gives the tag of the whole.
  That is tested, not proved.
- b. **Independence from the key in the packages.** The library inside the Rust and Python packages is
  built separately, and its machine code has not been read.
- c. **The crate's speed.** The gap to the Rust crate is measured above, and its cause is not known yet.

## Speed

**Slower than the Rust crate `siphasher` in all four cases, by 8% to 53%** (2026-12-25). It takes a
third or less of the time of the Python package `siphash24` on messages of 1 KiB, where most of the
package's time is likely the call from Python, and is about level with it on 64 KiB. `compare` times
the three on the same messages, in one process and on one clock (`compare.cinch`).

These are times for whole messages of two lengths, on one machine. Shorter messages, a message in
pieces and 128-bit tags were not timed. Nor was whether the time taken depends on the key.

<!-- portbench:begin -->
<!-- DO NOT CHANGE - Autogenerated by portbench render.py. Edit the records in bench/results/ (by a bench run) instead. -->

2026-12-25 on chatg: chatg, 12 cores (Intel(R) Core(TM) Ultra X7 358H, microcode 0x11a), a KVM guest on girdwood, kernel 7.0.0-56-generic, load 1.1, 3.6, 10.3 at the start; Cinch Stage 3 at upstream `dd48b4847` (2026-12-24), unpatched; `--opt 2`, LTO thin. Milliseconds, the median of 10 launches' medians, each over 20 rounds after a warm-up; the chart shows every round and each median's 95% interval. Every implementation gave the same answer. The full report, with every run so far: [bench/report/](bench/report/README.md).

![cinch-siphash against siphasher-rs: from 1.1x slower (2-4/64KiB) to 1.5x slower (1-3/1KiB) (time per call, lower is faster): 64-bit tags of one message, one after another · siphash/compare/2026-12-25T1507-chatg](bench/report/2026-12-25T1507-chatg.svg)

Each round is a faint dot and each median a large one with its 95% interval; the axis is logarithmic.

**64-bit tags of one message, one after another, `siphash/compare/2026-12-25T1507-chatg`: time per call in milliseconds, and Cinch's time over each other's.** Cinch is faster than siphasher-rs in 0 of 4 cases and slower in 4; faster than siphash24-py in 2 of 4 cases. A time is the median of 10 launches' medians, each over 20 rounds; a ratio is each launch's median of its rounds paired, then the median over launches, and below 1 Cinch is faster.

| case: what it times | cinch-siphash, ms per call | siphasher-rs, ms per call | Cinch / siphasher-rs, time ratio, below 1 = Cinch faster | siphash24-py, ms per call | Cinch / siphash24-py, time ratio, below 1 = Cinch faster |
|---|---|---|---|---|---|
| SipHash-2-4 of 1 KiB, 6,400 times (2-4/1KiB) | 2.52 | 1.95 | 1.29 | 7.69 | 0.328 |
| SipHash-2-4 of 64 KiB, 100 times (2-4/64KiB) | 2.06 | 1.91 | 1.08 | 2.12 | ≈ 0.973 |
| SipHash-1-3 of 1 KiB, 6,400 times (1-3/1KiB) | 1.70 | 1.12 | 1.53 | 6.90 | 0.247 |
| SipHash-1-3 of 64 KiB, 100 times (1-3/64KiB) | 1.29 | 1.11 | 1.17 | 1.36 | ≈ 0.957 |

Every difference is significant at p < 0.05 (Wilcoxon's signed-rank test on the paired ratios, and the 95% interval lies beyond 1 by more than 5%, the spread between separate runs) except those marked ≈.

Not like for like: in 1-3/1KiB, siphash24-py checks key length and memory layout of the key and the message, which Cinch does not; in 1-3/64KiB, siphash24-py checks key length and memory layout of the key and the message, which Cinch does not; in 2-4/1KiB, siphash24-py checks key length and memory layout of the key and the message, which Cinch does not; in 2-4/64KiB, siphash24-py checks key length and memory layout of the key and the message, which Cinch does not.

What each checks of its input:

- every case, cinch-siphash: nothing (read in the source, siphash/siphash.cinch at 33a84aa, hash64 and key-from-words, for which every key and message is valid; its reads are proved in bounds)
- every case, siphasher-rs: nothing (read in the source, siphasher 1.0.6, src/sip.rs, new_with_keys and hash, called on bytes by competitors/src/lib.rs)
- every case, siphash24-py: key length, memory layout of the key and the message (read in the source, siphash24 1.9, siphash24.pyx.in, __init__)
<!-- portbench:end -->

## Feature coverage

<!-- coverage:begin -->
Counted by function, against the Rust crate siphasher 1.0.6, and the Python package siphash24 1.9 where it has more: 35 public functions, of which 21 are planned here.

| | of all functions | of the planned ones |
|---|---|---|
| Code | 60% (21 of 35) | 100% (21 of 21) |
| Tests | 51% (18 of 35) | 85% (18 of 21) |
| Proved in bounds | 51% (18 of 35) | 85% (18 of 21) |
| Proved never to trap | 51% (18 of 35) | 85% (18 of 21) |
| Proved to end | 51% (18 of 35) | 85% (18 of 21) |
| Proved right | 0% (0 of 35) | 0% (0 of 21) |

Code: we have it, for a program in Cinch; what Rust and Python can call is said elsewhere on this page. Tests: its answers were compared with the reference or an official test set. The three proofs of safety are counted apart: in bounds (every read and write by index stays inside its buffer), never to trap (running out of memory or stack is not counted as one), and always to end. All three hold of 51% (18 of 35), which is the one figure the results page gives. Proved right: that it gives the right answer is proved. A proof is of the port's own code: what that calls in the standard library is outside it, unless the claim says otherwise. A function with no read by index, or nothing that can trap, is ticked only where a claim covers it, and a type or a constant has nothing to prove and is not. Computed from the committed list and results, never typed in.

**Left out on purpose:**

- `sip::SipHasher13 and SipHasher24: new and default`, `sip128::SipHasher13 and SipHasher24: new and default`: a hasher under the all-zero key; a key is always asked for here, and that one can be given
- `sip::SipHasher13 and SipHasher24: keys and key`, `sip128::SipHasher13 and SipHasher24: keys and key`: hands the secret key back; whoever opened the hasher has it
- `sip::SipHasher13 and SipHasher24: Serialize and Deserialize`, `sip128::SipHasher13 and SipHasher24: Serialize and Deserialize`: writes the secret key and the state out; an option of the crate, off by default
- `sip128::SipHasher13 and SipHasher24: finish`: half of the 128-bit tag; it is the tag's second word
- `sip128::Hash128: as_u128 and as_u64`: differ from machine to machine; the crate itself points to the fields and to u128's own conversion
- `sip128::Hash128: default`: a tag of zeros, which is no message's
- `sip128::Hash128: Serialize and Deserialize`: the two words in a format of serde's; an option of the crate, off by default
- `Debug text of every type`: text for Rust's own debugging, and a hasher's would show the key
- `siphash24 (Python): intdigest`: the tag's 64 bits read as a signed number
- `siphash24 (Python): a key shorter than 16 bytes, filled up with zeros`: SipHash's key is 16 bytes; a shorter one is refused here
- `siphash24 (Python): digest_size, block_size and name`: what Python's hashlib asks a hash to say of itself
<!-- coverage:end -->

## Working here

Cinch, and anything third-party, runs only on a machine set aside for it, through the driver in
[cinch-ports](https://github.com/pehr-net/cinch-ports), whose README says how to name a machine of
your own. `run.py --list` shows this port's steps: `stage3` runs the test suite, and `fetch` and then
`conformance` run the comparison with the authors. `disasm` disassembles `ct.cinch`.

## Licence

Apache-2.0: [LICENSE](LICENSE). The authors' code that this port follows is taken under CC0-1.0:
[LICENSE.siphash](LICENSE.siphash).
