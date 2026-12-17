#!/bin/bash
# Recreate SOURCES/xentop-ng-VERSION-vendor.tar.xz: the crates of Cargo.lock,
# for a build without network. Needs cargo and network access.
# Usage: make-vendor-tarball.sh VERSION   (from this directory)
set -euo pipefail
V=$1
OUT=$PWD/SOURCES/xentop-ng-$V-vendor.tar.xz
T=$(mktemp -d)
trap 'rm -rf "$T"' EXIT
tar xf "SOURCES/xentop-ng-$V.tar.gz" -C "$T"
cd "$T/xentop-ng-$V"
rm -f rust-toolchain.toml # upstream's pin would make rustup download it
cargo vendor --locked --versioned-dirs vendor >/dev/null
# cargo wants every crate of Cargo.lock to be there, but never compiles the
# Windows ones on Linux: keep only their manifest and an empty library.
for d in vendor/winapi* vendor/windows*; do
  [ -d "$d" ] || continue
  find "$d" -mindepth 1 ! -name Cargo.toml ! -name .cargo-checksum.json -delete
  mkdir "$d/src"
  : >"$d/src/lib.rs"
  sed -i '/^build = /d' "$d/Cargo.toml"
  python3 - "$d/.cargo-checksum.json" <<'P'
import json, sys
p = sys.argv[1]
j = json.load(open(p))
j["files"] = {}
json.dump(j, open(p, "w"), sort_keys=True)
P
done
tar --sort=name --mtime=@0 --owner=0 --group=0 --numeric-owner -cf - vendor |
  xz -T1 -9 >"$OUT"
sha256sum "$OUT"
