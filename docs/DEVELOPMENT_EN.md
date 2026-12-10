# Development
[中文](DEVELOPMENT_CN.md) | [Home](../README.md)

## Architecture
`miniprogram/` contains native WeChat UI, configuration, normalized brush coordinates and upload/preview/save logic. `server/main.py` validates uploads, rasterizes strokes, calls the restoration engine, exposes health diagnostics and returns a base64 JPEG. `server/multimodel.py` provides optional YOLO, LaMa, GFPGAN and Real-ESRGAN adapters plus static `/health` diagnostics. `server/neural.py` contains optional residual U-Net inference and fallback. `server/train.py` creates synthetic masks from authorized clean photographs, trains and evaluates model candidates. `server/auto_train.sh` provides a locked scheduled training entry point. `server/test_*.py` covers basic image processing, mask preservation, fallback and a training step.

## Development steps
1. Install Python 3.10–3.12, WeChat DevTools and Git. Clone the repository or extract the archive.
2. In `server/`, create and activate a virtual environment, then run `pip install -r requirements.txt`. For AI training install `pip install -r requirements-ai.txt` instead.
3. Run `uvicorn main:app --host 127.0.0.1 --port 8000` and check `/health`.
4. Import the project root in DevTools. Replace the test AppID in `project.config.json` if required. Adjust `miniprogram/config.js` for your server. Disable URL validation only during local testing.
5. Test selection, strokes, undo/clear, engine selection, enhancement, preview and save. Verify touch coordinate mapping, EXIF orientation and album permission on real devices.
6. In `server/`, run `python -m unittest test_main.py test_neural.py test_multimodel.py` with AI dependencies installed. For classic-only tests run `python -m unittest test_main.py`. From root run `node --check miniprogram/pages/index/index.js`.

Extend input validation and API tests when changing the request contract. Keep image decoding and neural inference separate from the UI. Do not commit data, secrets or weights. Production authentication, rate limiting, privacy disclosure, device testing and performance testing are required before launch.

## V3.0 next-stage development plan

See [V3.0 Alpha.3 roadmap and acceptance criteria](V3_EN.md#next-stage-v300-alpha3-planned) for multi-model verification, authentication, visual training administration, automated YOLO training, GPU job queues, colorization and monetization. These are planned features, not implemented functionality.
