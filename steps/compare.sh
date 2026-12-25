# The comparison (README, "Speed"): compare.cinch built by Stage 3 at --opt 2 with its crates and
# pypi imports bridged from crates/ (cinch-bindings' project/README.md, "Calling Rust and
# Python"), siphash24 from the fetched wheel (steps/python-path.sh), run under bench/compare.py,
# which writes the run's record to PORT_OUT for the driver to bring back into bench/results/
# (port.json, step "compare"). Arguments go to compare.py: `--launches N` and `--rounds N` make a
# shorter trial.
set -eo pipefail
. steps/python-path.sh
entry=compare.cinch
out="$PORT_CACHE/programs"
CINCH_SHARED_CACHE="$CINCH_STAGE3_CACHE" "$CINCH_PROJECT" --stage "$CINCH_STAGE3" --root . \
  --out "$out" --opt 2 --route imports --crates crates "$entry" 2>&1 | tail -8
exe="$out/$(basename "$entry" .cinch)"
[ -x "$exe" ] || { echo "$entry: build failed"; exit 1; }
python3 -I bench/compare.py "$exe" --site "$PYTHONPATH" --record "$PORT_OUT/record.json" \
  --machine "$PORT_MACHINE" ${PORT_HOST:+--host "$PORT_HOST"} --compiler-tree "$CINCH_STAGE3_TREE" --patches "$CINCH_PATCHES" \
  --port-commit "$PORT_COMMIT" --opt 2 --lto thin "$@"
