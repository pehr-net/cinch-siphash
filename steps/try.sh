# Probes: each entry given after -- built by Stage 3 at --opt 0 and run; prints what the
# compiler said of each (port.json, step "try").
for f in "$@"; do n=$(basename "$f" .cinch)
  s=$(date +%s)
  CINCH_SHARED_CACHE="$CINCH_STAGE3_CACHE" timeout 240 "$CINCH_PROJECT" --stage "$CINCH_STAGE3" --root . --out "$PORT_CACHE/try-$n" --opt "${OPT:-0}" "$f" > o.txt 2>&1; q=$?
  if [ $q = 0 ]; then "$PORT_CACHE/try-$n/$n" > r.txt 2>&1; echo "OK $n, runs: exit $? $(head -c 300 r.txt) ($(( $(date +%s) - s )) s)"
  else echo "REFUSED $n ($q, $(( $(date +%s) - s )) s): $(grep -aE 'bootstrap|error|refused' o.txt | head -c 900)"; fi
done
