#!/bin/sh
# Run only from a trusted administrator's cron; skip if a previous run is active.
set -eu
cd "$(dirname "$0")"
mkdir -p models
exec flock -n models/train.lock python train.py --train data/train --val data/val --epochs 8 --threads 2
