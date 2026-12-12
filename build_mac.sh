#!/bin/bash
# 打包成 build_out/dist/GTA6SaveEditor.app 和 GTA6SaveEditor-mac.zip（架构跟随所用 Python）
# Builds the Mac app: build_out/dist/GTA6SaveEditor.app and GTA6SaveEditor-mac.zip, for the CPU of this Mac.
# The work is in tools/build_unix.sh, which the Linux build uses too.
cd "$(dirname "$0")" || exit 1
exec /bin/sh tools/build_unix.sh "$@"
