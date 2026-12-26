#!/usr/bin/env bash
# Reproduce the 10k/100k icon-view load profile for Nemo 6.8.7.
# Usage: ./perf/bench.sh <nemo-pid> <dir-with-many-files> <out.data> [duration-seconds]
# Example:
#   mkdir -p /tmp/bench-10k && for i in $(seq 1 10000); do : > /tmp/bench-10k/f_$i; done
#   ./perf/bench.sh <PID> /tmp/bench-10k /tmp/nemo-10k.data 12
#   perf report -i /tmp/nemo-10k.data --stdio --no-children --sort=overhead,symbol,dso --percent-limit=0.5
set -euo pipefail
PID=${1:?nemo pid}
DIR=${2:?directory to open}
OUT=${3:?output perf.data}
DURATION=${4:-12}
perf record -F 997 -p "$PID" -o "$OUT" -- sleep "$DURATION" &
PERF_PID=$!
sleep 1
nemo "$DIR" >/dev/null 2>&1 || true
wait "$PERF_PID" || true
perf report -i "$OUT" --stdio --no-children --sort=overhead,symbol,dso --percent-limit=0.5 | head -60
