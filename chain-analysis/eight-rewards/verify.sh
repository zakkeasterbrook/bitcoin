#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
sha256sum -c SHA256SUMS
python3 -B ../extranonce-1039/verify.py
python3 -B proofs/verify_inclusion.py
python3 -B audit.py | diff - audit.txt
python3 -B controls.py | diff - controls.txt
python3 -B preview/check.py | diff - preview/results.txt
python3 -B preview/replay.py | diff - preview/replay.txt
echo 'Verified the archive, rankings, rotation counts and synthetic replay.'
