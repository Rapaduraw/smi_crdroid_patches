#!/bin/bash
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
exec python3 "$HERE/apply_patches.py" "$@"
