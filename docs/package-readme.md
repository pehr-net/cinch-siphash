# cinch-siphash

SipHash, a short tag of a message made with a secret 16-byte key, from a library written in
[Cinch](https://github.com/iand675/cinch) and called from Python or Rust as an ordinary package.
The package carries the compiled library, so calling it needs no Cinch compiler.

**This is early work: don't rely on it for security yet.** This package's compiled code has not been
checked for branches that depend on the key, and it has had no outside review.

## Python

```python
import secrets
import cinch_siphash

key = secrets.token_bytes(16)
tag = cinch_siphash.siphash24_tag128(key, b"a message")      # 16 bytes
cinch_siphash.siphash24_verify128(key, b"a message", tag)    # raises CinchError if the tag is wrong
```

| function | what it gives |
| --- | --- |
| `siphash24_tag64(key, message)` | the SipHash-2-4 tag, 8 bytes |
| `siphash24_tag128(key, message)` | the SipHash-2-4 tag, 16 bytes |
| `siphash13_tag64(key, message)` | the SipHash-1-3 tag, 8 bytes |
| `siphash13_tag128(key, message)` | the SipHash-1-3 tag, 16 bytes |
| `siphash24_verify64(key, message, tag)` | nothing if the 8-byte tag is right; otherwise it refuses |
| `siphash24_verify128(key, message, tag)` | the same for a 16-byte tag |

A call that is refused raises `cinch_siphash.CinchError`, whose `code` says why.

## Rust

```rust
let tag: Vec<u8> = cinch_siphash::siphash24_tag128(&key, b"a message")?;
cinch_siphash::siphash24_verify128(&key, b"a message", &tag)?;
```

The same functions, each giving `Result<Vec<u8>, Error>` with the same `code`.

## Codes

| code | why the call was refused |
| --- | --- |
| 1 | the key is not 16 bytes |
| 2 | the tag has the wrong length |
| 3 | the tag is not this message's |

## Using it well

- Check a tag with a `verify` function, not with `==`, which can show by the time it takes how much
  of a wrong tag was right.
- Use SipHash-2-4 with 128 bits to tell who sent a message. SipHash-1-3 is for hash tables.
- Make the key from a secure random source, use one key for one purpose, and never one key with both
  kinds. A password is not a key.
- Whoever knows the key can make messages with equal tags.

## Limits

One call takes the whole message. The key is copied on every call and not wiped afterwards. The built
library is for Linux on x86-64.
