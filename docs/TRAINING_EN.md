# Neural network training
[中文](TRAINING_CN.md) | [Home](../README.md)

1. In `server/`, install `pip install -r requirements-ai.txt`.
2. Place authorized clean originals in `data/train` (minimum 20 unique images) and independent originals in `data/val` (minimum 10). Hundreds of diverse photos are preferable. Never split variants of the same photo across sets. Exact normalized duplicates are rejected, but near duplicates require manual screening. Production uploads are not collected for training.
3. Run `python train.py --epochs 8 --batch 8 --threads 2`. Default device is CPU; use `--device cuda` only with compatible GPU/PyTorch. The script crops 128×128 patches, synthesizes scratches, spots and date-stamp masks, fills with Telea, and trains a four-channel residual U-Net using masked mean absolute error. Later runs initialize from the active checkpoint and reuse the complete training set.
4. Inspect `models/last_report.json`. A candidate is promoted only if masked validation MAE improves by more than 2% versus both the baseline and active model by default. `models/active.pt` is replaced atomically, and the previous checkpoint is copied to `models/previous.pt`. The server checks for changed weights at request time. Fixed synthetic validation is not proof of real-world improvement; use a separate real-photo holdout and human review.
5. For scheduling, install util-linux and use `auto_train.sh` via trusted administrator cron (example: `0 3 * * 0 cd /path/to/server && PATH=/path/to/venv/bin:$PATH ./auto_train.sh >> train.log 2>&1`). The script uses `flock`. Do not run multiple direct training processes concurrently.

Docker training (run from server directory, one training task per host/model volume):
```sh
docker run --rm -v "$PWD/data:/app/data:ro" -v "$PWD/models:/app/models" old-photo-repair:v2 python train.py --epochs 8 --threads 2
```
Rollback: stop training, copy `previous.pt` to a temporary file in the model directory and atomically rename it to `active.pt`, then restart the server. To fall back without a previous checkpoint, stop the server, remove `active.pt` and restart. Do not load untrusted model files. No mature weights are included.
