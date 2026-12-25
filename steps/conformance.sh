# The authors' vectors and code against the port, built by Stage 3 (conformance/judge.py says what
# is judged; port.json, step "conformance"). Argument: the optimisation level (2). Reads
# $PORT_SRC/siphash, which the fetch step fills; writes the counts, which the driver brings back.
set -eo pipefail
commit=$(python3 -I -c 'import json; print(json.load(open("upstream.json"))["upstreams"]["siphash"]["commit"])')
CINCH_SHARED_CACHE="$CINCH_STAGE3_CACHE" "$CINCH_PROJECT" --stage "$CINCH_STAGE3" --root . \
  --out "$PORT_CACHE/programs" --opt "${1:-2}" conformance.cinch 2>&1 | tail -8
"$PORT_CACHE/programs/conformance" > tags.bin
python3 -I conformance/judge.py --source "$PORT_SRC/siphash/$commit" --work "$PORT_CACHE/authors" \
  --result "$PORT_OUT/result.json" < tags.bin
