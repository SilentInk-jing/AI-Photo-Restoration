# API reference
[中文](API_CN.md) | [Home](../README.md)

`GET /health` returns base service status and static optional-model diagnostics. FastAPI interactive docs are at `/docs` in the development environment.\n\nKey fields:\n\n| Field | Meaning |\n|---|---|\n| ok | API process responds normally |\n| neural_ready | Residual U-Net model is loaded |\n| advanced_available | ONNX session is loaded |\n| models_configured | Compatibility field indicating configured model/checkpoint files |\n| model_diagnostics.device | Configured model device; defaults to cpu |\n| model_diagnostics.models | Static per-model state, checkpoint presence and detectable missing dependencies |\n| model_diagnostics.note | Explicitly states that real checkpoint inference has not been run |\n\nStates are `not_configured`, `incomplete_configuration`, `missing_dependencies` and `configured_unverified`. For LaMa, `weights_present` means its configured directories and checkpoint files are present; for other models it means the configured weight file exists. None of these states proves successful inference.

`POST /repair` accepts multipart/form-data:

| Field | Type | Meaning |
|---|---|---|
| image | file | JPEG/PNG/WEBP; required, max 8 MiB and 24 million pixels |
| strokes | JSON string | Array of objects with width (fraction of image width, >0 and <=1) and points ([x,y] normalized 0–1); default [] |
| enhance | boolean | Optional mild denoising and contrast adjustment; default false |
| engine | string | auto (default) or classic |

Example:
```sh
curl -X POST http://127.0.0.1:8000/repair -F 'image=@photo.jpg' -F 'strokes=[{"width":0.05,"points":[[0.1,0.9],[0.4,0.9]]}]' -F 'engine=auto' -F 'enhance=false'
```
Response: JSON with `image` (base64 JPEG), `width`, `height`, and `engine` (`neural`, `opencv` or `enhance_only`). Longest output side ≤2000 px. Up to 120 strokes, 1500 points per stroke, 20000 total; mask area must not exceed 45%. An empty stroke list is accepted only with enhancement enabled. Errors include 400 invalid mask/image, 413 oversized input, 415 unsupported format, 422 malformed required fields, 500 encoding failure. Error details may be Chinese in this version. No authentication is implemented in the prototype; protect the endpoint before deployment.
