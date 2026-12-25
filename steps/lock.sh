# Hand the lockfile the fetch step resolved to the driver, which brings it back into crates/
# (port.json, step "lock"). Run once after a fetch that printed "crates/Cargo.lock resolved".
set -e
cp "$PORT_SRC/Cargo.lock" "$PORT_OUT/Cargo.lock"
