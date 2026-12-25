# Download what the port reads at its pins, running none of it (port.json, step "fetch"):
#   a1. the authors' siphash.c, siphash.h and vectors.h, into $PORT_SRC/siphash/<commit>/.
set -eo pipefail
commit=$(python3 -I -c 'import json; print(json.load(open("upstream.json"))["upstreams"]["siphash"]["commit"])')
d="$PORT_SRC/siphash/$commit"; mkdir -p "$d"
for f in siphash.c siphash.h vectors.h; do
  [ -s "$d/$f" ] || { curl -fsSL --retry 3 -o "$d/$f.part" "https://raw.githubusercontent.com/veorq/SipHash/$commit/$f"; mv "$d/$f.part" "$d/$f"; }
  sha256sum "$d/$f"
done
#   a2. the crates crates/Cargo.lock names, resolving the lockfile first when the tree has
#       none (kept in $PORT_SRC/Cargo.lock for the `lock` step to bring back);
#   a3. siphash24's wheel for CPython 3.14 at the version upstream.json pins, into $PORT_SRC/wheels.
if [ ! -s crates/Cargo.lock ]; then
  cargo generate-lockfile --quiet --manifest-path crates/Cargo.toml
  cp crates/Cargo.lock "$PORT_SRC/Cargo.lock"
  echo "crates/Cargo.lock resolved; the lock step brings it back"
fi
cargo fetch --locked --quiet --manifest-path crates/Cargo.toml
version=$(python3 -I -c 'import json; print(json.load(open("upstream.json"))["upstreams"]["siphash24"]["tag"].lstrip("v"))')
mkdir -p "$PORT_SRC/wheels"
ls "$PORT_SRC/wheels"/siphash24-"$version"-cp314-cp314-*manylinux*x86_64.whl >/dev/null 2>&1 || {
  python3 -m venv "$PORT_SRC/pip-venv" && "$PORT_SRC/pip-venv/bin/pip" download --quiet --only-binary=:all: --no-deps \
    --python-version 3.14 --platform manylinux_2_28_x86_64 --platform manylinux_2_17_x86_64 --platform manylinux2014_x86_64 -d "$PORT_SRC/wheels" "siphash24==$version"; }
ls -l "$PORT_SRC/wheels"
