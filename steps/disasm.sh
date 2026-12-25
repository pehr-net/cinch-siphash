# Build an entry with Stage 3 and disassemble it, to read its machine code for a branch or an
# address that depends on the key. Arguments: the entry (ct.cinch) and the optimisation level (2).
# The program is run once; the disassembly comes back to scratch/disasm/ (port.json, step "disasm").
set -eo pipefail
entry=${1:-ct.cinch}; opt=${2:-2}; out="$PORT_CACHE/disasm-opt$opt"
mkdir -p "$out"
CINCH_SHARED_CACHE="$CINCH_STAGE3_CACHE" "$CINCH_PROJECT" --stage "$CINCH_STAGE3" --root . \
  --out "$out" --opt "$opt" "$entry" 2>&1 | tail -5
exe="$out/$(basename "$entry" .cinch)"
"$exe"; echo "exit $?"
objdump -d --no-show-raw-insn -C "$exe" > "$PORT_OUT/disasm.s"
