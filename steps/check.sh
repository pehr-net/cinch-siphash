# Type-check the given files (default main.cinch) on the seed compiler, the pinned one where
# the patched seed is absent (port.json, step "check").
set -e
C="$CINCH"; [ -x "$C" ] || C="$(dirname "$(dirname "$(dirname "$CINCH")")")/seed/release/cinch"
for f in "${@:-main.cinch}"; do "$C" check "$f" 2>&1 | head -40; done
