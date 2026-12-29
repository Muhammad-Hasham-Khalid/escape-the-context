#!/bin/sh
# Builds the static site in dist/, which is committed, because Cloudflare puts it online as it is.
set -eu
. "$(dirname -- "$0")/env.sh"
SITE=dist

# Blood needs LLVM's WebAssembly linker. A Rust toolchain ships one too.
if [ -z "${BLOOD_WASM_LD:-}" ]; then
  BLOOD_WASM_LD=$(command -v wasm-ld || true)
  if [ -z "$BLOOD_WASM_LD" ] && command -v rustc >/dev/null 2>&1; then
    BLOOD_WASM_LD=$(find "$(rustc --print sysroot)/lib/rustlib" -path '*gcc-ld/wasm-ld' | head -n 1)
  fi
fi
if [ ! -x "$BLOOD_WASM_LD" ]; then
  echo "No wasm-ld found. Install one with: brew install lld" >&2
  exit 1
fi
export BLOOD_WASM_LD

rm -rf "$SITE"
mkdir -p "$SITE"
blood build web --target wasm32-unknown-unknown --emit cdylib -o "$SITE/escape.wasm"
cp web/public/* "$SITE/"
cp CREDITS.md "$SITE/credits.txt"
echo "Built $SITE/ ($(wc -c < "$SITE/escape.wasm" | tr -d ' ') bytes of wasm)"
