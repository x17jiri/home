#!/usr/bin/env bash
set -euo pipefail

# Run relative to this script, including when invoked from another directory.
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"

rm -f -- projekt2.zip
zip -rq "projekt2.zip" projekt2 \
    -x 'projekt2/cache/*' 'projekt2/fan_coil_preview/*' '*/.*'
