#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
g++ -Wall guard.cpp -o "$work/guard"
"$work/guard"
for name in scan phase; do
 gcc -O3 -march=native -fopenmp -Wno-deprecated-declarations "$name.c" -lcrypto -o "$work/$name"
done
python3 jobs.py | "$work/scan" >"$work/hits" 2>"$work/progress"
python3 -c 'from jobs import *; import sys;sys.stdout.buffer.write(H[78]+struct.pack("<I",200000))' | "$work/phase" >"$work/upper" 2>"$work/upper-progress"
for f in hits progress upper upper-progress; do
 diff <(LC_ALL=C sort "$f") <(LC_ALL=C sort "$work/$f")
done
python3 verify.py
