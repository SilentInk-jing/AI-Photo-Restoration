# API reference
[中文](API_CN.md) | [Home](../README.md)

`GET /health` returns `ok` and `neural_ready` booleans. FastAPI interactive docs are at `/docs` in the development environment.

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
