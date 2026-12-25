#!/usr/bin/env python3
"""Run compare.cinch's executable, report each library's median per case, and write the record.

The program times cinch-siphash, the siphasher crate and PyPI's siphash24 in its own
process, each around one call per case and round (compare.cinch), the competitors through
cinch-bindings' routes. This runs it with siphash24 on the embedded CPython's path, drops its
first round as warm-up, and prints every library's median time per case and its ratio to
cinch-siphash's. The libraries must give the same answer, or the run fails.
cinch-flatbuffers' bench/compare.py, adapted.

With --record, it also writes the run's record (private-runner's portbench/README.md): the
context and every measured round of every library. bench/record.py is a copy of private-runner's
portbench/record.py; private-runner's portbench/render.py makes the report and the README's speed
section from the record.

Usage: compare.py COMPARE_EXE --site DIR [--record PATH --machine NAME --compiler-tree DIR
                                          [--patches DIR] [--port-commit C] --opt N --lto KIND]
"""

import argparse
import os
import statistics
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))  # python3 -I leaves the script's own directory off the path
import record  # noqa: E402 - bench/record.py, beside this file

OURS = "cinch-siphash"
WARMUP = 1


def implementations():
    return {
        OURS: {"role": "cinch", "package": OURS, "version": None},
        "siphasher-rs": {"role": "rust", "package": "siphasher",
                       "version": record.crate_version(HERE.parent / "crates" / "Cargo.lock", "siphasher"),
                       "via": "cinch-bindings' crates route"},
        "siphash24-py": {"role": "python", "package": "siphash24", "version": record.dist_version("siphash24"),
                        "via": "cinch-bindings' pypi route, CPython embedded"},
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("exe")
    ap.add_argument("--site", required=True, help="the directory holding siphash24, for the embedded CPython")
    ap.add_argument("--record", type=Path, help="write the run's record here")
    ap.add_argument("--machine", help="the VM's name")
    ap.add_argument("--compiler-tree", help="the Stage 3 tree compare.cinch was built with")
    ap.add_argument("--patches", help="the directory of patches that tree was built with")
    ap.add_argument("--port-commit", help="the port's commit, as the workstation read it")
    ap.add_argument("--opt", type=int, default=2)
    ap.add_argument("--lto", default="thin")
    args = ap.parse_args()
    sys.path.insert(0, args.site)  # for record.dist_version("siphash24")
    if args.record:
        ctx = record.context(
            OURS, args.machine, args.exe, record.compiler(args.compiler_tree, args.patches),
            {"opt": args.opt, "lto": args.lto, "driver": "cinch-project"}, implementations(), WARMUP,
            "the Cinch runtime's monotonic clock (cinch_clock_monotonic_ns) around one call",
            port_commit=args.port_commit,
            upstreams=record.upstreams(HERE.parent / "upstream.json"),
            notes="One message of 1 KiB or 64 KiB hashed over and over, each key made from the tag "
                  "before, so no call can be skipped; the answer is the last tag. siphash24 has no "
                  "128-bit tag and the crate's is not compared. Each of the competitors' tags costs two calls through a route or "
                  "three, which the 1 KiB cases show and the 64 KiB ones hide.")
    env = dict(os.environ, PYTHONPATH=args.site)
    out = subprocess.run([args.exe], capture_output=True, text=True, check=False, env=env)
    if out.returncode:
        sys.exit(f"{args.exe} exited {out.returncode}: {out.stdout.strip()[-400:]} {out.stderr.strip()[-400:]}")
    times, answers, counts, samples = {}, {}, {}, []
    for line in out.stdout.splitlines():
        case, name, ns, answer = line.split()
        answers.setdefault(case, set()).add(int(answer))
        rnd = counts.get((case, name), 0) - WARMUP
        counts[(case, name)] = rnd + WARMUP + 1
        if rnd >= 0:  # the first round warms up
            times.setdefault(case, {}).setdefault(name, []).append(int(ns) / 1e6)
            samples.append((case, name, rnd, int(ns), int(answer)))
    wrong = {c: a for c, a in answers.items() if len(a) != 1}
    if wrong:
        sys.exit(f"the libraries disagree: {wrong}\n{out.stdout}")
    print(f"{'case':18} {'library':14} {'median ms':>11} {'x ' + OURS:>17}  answer")
    for case, libraries in times.items():
        medians = {n: statistics.median(t) for n, t in libraries.items()}
        for name, ms in medians.items():
            ratio = ms / medians[OURS]
            print(f"{case:18} {name:14} {ms:11.3f} {ratio:17.3f}  {next(iter(answers[case]))}", flush=True)
    if args.record:
        rounds = max(counts.values()) - WARMUP
        record.write(args.record, ctx, samples, rounds)
        print(f"record: {args.record}", flush=True)


if __name__ == "__main__":
    main()
