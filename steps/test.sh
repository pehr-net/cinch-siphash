# The test suite, built by the seed compiler: cinch run main.cinch, arguments added (such as
# --opt-level 2). The patched seed where the runner has one, else the pinned seed beside it
# (port.json, step "test").
set -e
C="$CINCH"; [ -x "$C" ] || C="$(dirname "$(dirname "$(dirname "$CINCH")")")/seed/release/cinch"
echo "seed: $C"
exec "$C" run main.cinch "$@" 2>&1
