# V3.0 alpha.2 multi-model setup
[中文](MULTIMODEL_CN.md)

## Pipeline
Propose regions and review manually, inpaint, then optionally enhance contrast, restore faces and upscale 2×. Optional stages are skipped or fall back if unavailable. If nothing can run, return HTTP 503 rather than pretending AI inference succeeded. CPU by default; MODEL_DEVICE may select a compatible CUDA device (official LaMa predictor uses CPU). Models can hallucinate details; only use trusted, authorized weights.

| Adapter | Configuration | Constraints |
|---|---|---|
| YOLO | YOLO_WEIGHTS=local custom detector .pt | Accepted classes: watermark,date_stamp,scratch,stain,defect; generic COCO weights are not appropriate |
| LaMa | LAMA_ROOT, LAMA_MODEL_DIR, LAMA_PYTHON | Official checkout, big-lama/config.yaml and models/best.ckpt, separate environment |
| GFPGAN | GFPGAN_WEIGHTS=local GFPGAN v1.3/v1.4 clean weights | May alter facial identity details; upstream may download auxiliary models, pre-provision them for production |
| Real-ESRGAN | REALESRGAN_WEIGHTS=local RealESRGAN_x4plus.pth | x4 architecture with 2× output; no interpolation-only substitution |

Install baseline requirements in server. YOLO: pip install -r requirements-yolo.txt. For GFPGAN/Real-ESRGAN see requirements-portrait.txt. Legacy BasicSR may be incompatible with recent Torch/Torchvision; use a separately validated matching Python/Torch/Torchvision environment. No one-click install is claimed. Set up LaMa using its upstream installation guide in a dedicated environment; LAMA_PYTHON is its absolute executable path. Avoid Hydra special characters in configured paths. Temporary PNG input/mask/output files use an isolated directory, cleaned on normal exit. Never expose unauthenticated API directly. Advanced inputs have a 1024 px longest-side limit, resulting 2× output at most 2048 px. Default Docker remains baseline and does not install these additional stacks.

## API
GET /health adds models_configured (backward-compatible file/config check) and model_diagnostics (static dependency/file diagnostics). These checks do not load checkpoints or run inference; configured_unverified does not mean real inference has passed. POST /detect returns detector=yolo or opencv_heuristic, review_required and strokes. Box strokes have kind=box, two normalized corners and width=.01. Review all proposals; combined mask remains capped at 45%. POST /repair adds engine=lama, face_restore=true/false, upscale=1/2 and returns stages and warnings arrays. Existing brush strokes remain supported. UI adds bilingual controls and stage/warning labels.

## Training and verification
Use authorized images with annotated defect/date-stamp rectangles and image-level train/val/test splits; train custom weights following Ultralytics detection training documentation. Existing V2 U-Net incremental training is independent, and no third-party models are automatically retrained. From server run python -m unittest test_main.py test_neural.py test_v3.py test_multimodel.py. Verify with real checkpoints, device performance, false positives, facial fidelity and WeChat devices. New tests mock inference; they have not been executed yet. No model weights included.

Upstream projects and license review: https://docs.ultralytics.com/ (evaluate AGPL or commercial licensing), https://github.com/advimman/lama, https://github.com/TencentARC/GFPGAN, https://github.com/xinntao/Real-ESRGAN. Verify each checkpoint license separately.
