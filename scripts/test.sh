#!/bin/sh
# Type check, lint and all tests.
set -eu
. "$(dirname -- "$0")/env.sh"
blood check
blood lint
blood test --release
