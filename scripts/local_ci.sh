#!/usr/bin/env bash
set -euo pipefail
python3 scripts/secret_scan.py
python3 -m pytest tests -q
find wp-content -name '*.php' -print0 | xargs -0 -n1 php -l
echo LOCAL_CI_PASS
