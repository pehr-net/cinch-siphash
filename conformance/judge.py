#!/usr/bin/env python3
"""Judge the port's tags (conformance.cinch, its output on standard input) by the authors' own work:

- a. their published vectors (vectors.h): SipHash-2-4, 64 and 128-bit tags, 64 lengths each;
- b. their code (siphash.c), built at 2-4 and at 1-3 rounds, on every tag the port wrote. It is
     itself held to their vectors first. They publish no vectors for SipHash-1-3.

    python3 -I conformance/judge.py --source DIR --work DIR [--result FILE] < tags

Prints a line per group and exits 1 when any tag differs, is missing or is one too many. FILE gets the
counts of the port's tags, a section per group, unless the tags are too few or too many or the authors'
code fails its own vectors: then nothing was judged.
"""
import argparse
import ctypes
import datetime
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys

MASK = (1 << 64) - 1


def mix(x):
    """SplitMix64's output function."""
    a = (x + 0x9E3779B97F4A7C15) & MASK
    b = ((a ^ (a >> 30)) * 0xBF58476D1CE4E5B9) & MASK
    c = ((b ^ (b >> 27)) * 0x94D049BB133111EB) & MASK
    return c ^ (c >> 31)


def made(n):
    """The key and message conformance.cinch makes for length n."""
    key = mix((n + 0x1111) & MASK).to_bytes(8, "little") + mix((n + 0x2222) & MASK).to_bytes(8, "little")
    seed = n * 1000003
    return key, b"".join(mix((seed + i) & MASK).to_bytes(8, "little") for i in range(n + 8))[:n]


def authors(n):
    return bytes(range(16)), bytes(range(n))


def numbers(n):
    """conformance.cinch's n numbers for length n, as the bytes they stand for."""
    seed, message = n * 7919 + 0x3333, b""
    for i in range(n):
        x = mix((seed + i) & MASK)
        wide = 1 << (x >> 62)
        message += (x & ((1 << 8 * wide) - 1)).to_bytes(wide, "little")
    return made(n)[0], message


def as_text(tag):
    return tag.hex().encode()


def vectors(text, name):
    body = re.search(rf"{name}\[64\]\[\d+\]\s*=\s*\{{(.*?)\n\}};", text, re.S).group(1)
    return [bytes(int(b, 16) for b in re.findall(r"0x[0-9a-fA-F]{2}", row)) for row in re.findall(r"\{([^{}]*)\}", body)]


def build(source, work, c, d):
    out = work / f"siphash{c}{d}.so"
    cc = next(x for x in ("cc", "gcc", "clang") if shutil.which(x))
    subprocess.run([cc, "-O2", "-shared", "-fPIC", f"-DcROUNDS={c}", f"-DdROUNDS={d}", "-o", str(out), str(source / "siphash.c")], check=True)
    f = ctypes.CDLL(str(out)).siphash
    f.argtypes = [ctypes.c_char_p, ctypes.c_size_t, ctypes.c_char_p, ctypes.c_char_p, ctypes.c_size_t]

    def tag(key, message, size):
        buffer = ctypes.create_string_buffer(size)
        f(message, len(message), key, buffer, size)
        return buffer.raw

    return tag


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--source", type=pathlib.Path, required=True, help="the authors' files, as fetched")
    parser.add_argument("--work", type=pathlib.Path, required=True, help="where their code is built")
    parser.add_argument("--result", type=pathlib.Path, help="the counts, as JSON")
    args = parser.parse_args()
    args.work.mkdir(parents=True, exist_ok=True)
    text = (args.source / "vectors.h").read_text()
    published = {8: vectors(text, "vectors_sip64"), 16: vectors(text, "vectors_sip128")}
    reference = {(1, 3): build(args.source, args.work, 1, 3), (2, 4): build(args.source, args.work, 2, 4)}
    bad, sections = 0, {}
    for size, rows in published.items():
        assert len(rows) == 64 and all(len(r) == size for r in rows)
        wrong = sum(reference[2, 4](*authors(n), size) != rows[n] for n in range(64))
        print(f"the authors' code against their {size * 8}-bit vectors: {64 - wrong} of 64")
        bad += wrong
    unsound = bad
    data, at = sys.stdin.buffer.read(), 0
    for rounds in ((1, 3), (2, 4)):
        for size in (8, 16):
            groups = [("authors' messages", 64, authors, bytes), ("made messages", 1101, made, bytes),
                      ("the same in pieces", 1101, made, bytes), ("given as numbers", 201, numbers, bytes),
                      ("as text", 64, authors, as_text)]
            if size == 16:
                groups += [("to one number", 64, authors, bytes), ("from one number", 64, authors, bytes)]
            for kind, count, case, form in groups:
                right = 0
                for n in range(count):
                    due = form(reference[rounds](*case(n), size))
                    tag = data[at:at + len(due)]
                    at += len(due)
                    good = tag == due
                    if rounds == (2, 4) and case is authors:
                        good = good and tag == form(published[size][n])
                    right += good
                bad += count - right
                by = "vectors and code" if rounds == (2, 4) and case is authors else "code"
                name = f"SipHash-{rounds[0]}-{rounds[1]}, {size * 8}-bit, {kind}, by the authors' {by}"
                sections[name] = {"passed": right, "total": count}
                print(f"{name}: {right} of {count}")
    if args.result and at == len(data) and not unsound:
        result = {"suite": "the authors' published vectors (vectors.h) and their code (siphash.c)",
                  "passed": sum(s["passed"] for s in sections.values()), "total": sum(s["total"] for s in sections.values()),
                  "date": datetime.date.today().isoformat(), "sections": sections}
        if os.environ.get("PORT_COMMIT"):
            result["port_commit"] = os.environ["PORT_COMMIT"]
        args.result.write_text(json.dumps(result, indent=1) + "\n")
    if at != len(data):
        print(f"{len(data)} bytes of tags where {at} were due")
        bad += 1
    print("every tag agrees" if not bad else f"{bad} wrong")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
