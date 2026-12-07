#!/usr/bin/env bash
set -euo pipefail

# Run relative to this script, including when invoked from another directory.
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"

test -d official
rm -f -- official.zip
zip -r official.zip official
