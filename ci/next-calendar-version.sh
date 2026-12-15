#!/usr/bin/env bash
# Serialize allocation in callers and reserve versions on automation branches.
set -euo pipefail
python3 "$(dirname "$0")/calendar_version.py" next
