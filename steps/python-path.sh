# Sourced by the steps that call siphash24: unpack the wheel the fetch step downloaded into
# PORT_CACHE/py (once per wheel) and put it on PYTHONPATH for the embedded CPython.
version=$(python3 -I -c 'import json; print(json.load(open("upstream.json"))["upstreams"]["siphash24"]["tag"].lstrip("v"))')
wheel=$(ls "$PORT_SRC"/wheels/siphash24-"$version"-*cp314-cp314-*manylinux*x86_64.whl | head -1)
py="$PORT_CACHE/py/siphash24-$version"
ls "$py"/siphash24* >/dev/null 2>&1 || { mkdir -p "$py" && python3 -I -m zipfile -e "$wheel" "$py"; }
export PYTHONPATH="$py"
