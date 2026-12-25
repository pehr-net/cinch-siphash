# Any cinch command in the shipped tree, on the seed compiler, such as
# `check slh-dsa/dsa.cinch`; the pinned seed where the runner has no patched one
# (port.json, step "cinch").
set -e
C="$CINCH"; [ -x "$C" ] || C="$(dirname "$(dirname "$(dirname "$CINCH")")")/seed/release/cinch"
exec "$C" "$@" 2>&1
