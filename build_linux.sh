#!/bin/sh
# Builds the Linux app: build_out/dist/GTA6SaveEditor/ and GTA6SaveEditor-linux-<cpu>.tar.gz, for this computer's CPU.
# The work is in tools/build_unix.sh, which the Mac build uses too.
cd "$(dirname "$0")" || exit 1
exec /bin/sh tools/build_unix.sh "$@"
