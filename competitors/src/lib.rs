//! The siphasher crate's side of compare.cinch. The loops are here and not in Cinch, so the crate
//! pays for no call through the route but one per timed case.
pub mod clocks;

use siphasher::sip::{SipHasher13, SipHasher24};

/// The rounds a launch makes: `PORTBENCH_ROUNDS`, else `default`.
pub fn rounds(default: i64) -> i64 {
    clocks::portbench_rounds(default)
}

/// The last of `times` SipHash-2-4 tags of `message`, each key's first word the tag before it.
pub fn tags24(message: &[u8], key1: i64, times: i64) -> i64 {
    (0..times).fold(0u64, |tag, _| SipHasher24::new_with_keys(tag, key1 as u64).hash(message)) as i64
}

/// The same with SipHash-1-3.
pub fn tags13(message: &[u8], key1: i64, times: i64) -> i64 {
    (0..times).fold(0u64, |tag, _| SipHasher13::new_with_keys(tag, key1 as u64).hash(message)) as i64
}
