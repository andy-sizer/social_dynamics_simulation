#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
OUTPUT="${1:-scheduler-rss.jsonl}"
: > "$OUTPUT"

workloads=(
  W01-small
  W02-process-scale
  W03-large-process
  W04-horizon-scale
  W05-event-dense
  W06-event-clustered
  W07-cancel-reschedule
  W08-sparse-long-horizon
)
schedulers=(fixed_step mason_event simpy_process mesa_hybrid engine_hybrid)

# Bash, rather than the timing-runner Python process, launches each fresh
# interpreter. This avoids inheriting the benchmark parent's ru_maxrss.
for workload in "${workloads[@]}"; do
  for scheduler in "${schedulers[@]}"; do
    for _repeat in 1 2 3; do
      python "$SCRIPT_DIR/run_scheduler_scaling.py" \
        --rss-case "$scheduler" "$workload" >> "$OUTPUT"
    done
  done
done

echo "Wrote isolated RSS samples to $OUTPUT"
