# AI Photo Restoration — V3.0 alpha.2
[简体中文](README_CN.md)

A WeChat Mini Program prototype for manually masking date stamps, watermarks, scratches and stains on photos you own or are authorized to edit. OpenCV Telea inpainting works without a GPU or paid AI API. An optional PyTorch residual U-Net can refine the masked area using locally trained weights; it falls back to OpenCV when no usable model is loaded. Mild denoising and contrast adjustment are optional. V3 introduces experimental automatic scratch proposals (reviewable brush strokes), an optional local ONNX inpainting adapter, a bilingual UI and a local model administration CLI. Alpha.2 adds optional native YOLO detection, LaMa inpainting, GFPGAN face enhancement and Real-ESRGAN 2× upscaling adapters. No trained weights are supplied; colorization is not implemented. See [multi-model setup](docs/MULTIMODEL_EN.md). Hidden original details cannot be guaranteed to be recovered.

## Quick start
Install Python 3.10–3.12 and WeChat DevTools. From the repository root:
```sh
cd server
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --host 127.0.0.1 --port 8000
```
On Windows activate with `.venv\Scripts\activate`. Open http://127.0.0.1:8000/health; without a model it returns `{"ok":true,"neural_ready":false}`. Import the repository root into WeChat DevTools using a test account or your own AppID. The local URL is configured in `miniprogram/config.js`; domain checking is disabled for local development only. Select a photo, brush over the defect, repair and compare the result. Album saving requires real-device verification.

## Documentation
| English | 中文 |
|---|---|
| [Development](docs/DEVELOPMENT_EN.md) | [开发说明](docs/DEVELOPMENT_CN.md) |
| [Deployment](docs/DEPLOYMENT_EN.md) | [部署教程](docs/DEPLOYMENT_CN.md) |
| [Model training](docs/TRAINING_EN.md) | [训练教程](docs/TRAINING_CN.md) |
| [API reference](docs/API_EN.md) | [接口文档](docs/API_CN.md) |

See [Changelog](CHANGELOG.md). No trained model weights, private data, or credentials are included. Training is offline using authorized clean originals, not automatic collection of customer uploads. A candidate must beat both OpenCV and the active model by more than 2% masked validation MAE by default before promotion. This does not establish real-world improvement. The original development report records seven passing backend tests, JS syntax verification, and a synthetic training smoke test that correctly rejected a worse candidate. WeChat end-to-end tests, Docker builds, GPU deployment and real-photo quality remain unverified. This prototype lacks production authentication and abuse controls; do not expose it directly to the internet. The UI and documentation support Chinese and English; API error details may remain Chinese. The V3 alpha tests are supplied but have not yet been run on this branch. See [V3 development notes](docs/V3_EN.md).

## Automated builds and downloads
[![Build and package](https://github.com/SilentInk-jing/AI-Photo-Restoration/actions/workflows/build.yml/badge.svg?branch=v3.0-dev)](https://github.com/SilentInk-jing/AI-Photo-Restoration/actions/workflows/build.yml)

Open [Actions](https://github.com/SilentInk-jing/AI-Photo-Restoration/actions), select a successful **Build and package** run, and download its Artifacts: full project, Mini Program source, Python backend, or bilingual documentation. Packages include SHA-256 checksums and expire after 30 days. GitHub sign-in may be required. These are developer ZIPs, not APKs or published Mini Programs. Automated tests do not verify real third-party model weights or WeChat devices.
