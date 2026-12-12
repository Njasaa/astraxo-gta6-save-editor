#!/bin/bash
# macOS：双击从源码运行
# macOS: double-click to run from source. The work is in start.sh, which Linux uses too (updates, Python check, .venv).
cd "$(dirname "$0")" || exit 1
exec /bin/sh ./start.sh "$@"
