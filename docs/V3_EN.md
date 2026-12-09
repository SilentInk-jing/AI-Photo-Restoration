# V3.0 alpha development
[中文](V3_CN.md)

## Implemented source
- POST /detect accepts the same image constraints as /repair and returns editable normalized strokes, detector=opencv_heuristic and review_required=true. Morphology and Hough line heuristics propose possible scratches, may mistake textures or edges, and never automatically apply repair.
- /repair accepts engine=advanced; attempts the optional ONNX adapter, then falls back to V2 neural/classic repair. /health reports version and advanced_available (session loaded, not proof of quality).
- Chinese/English UI switch with a locally stored preference, undo and clear for proposals. API errors may still contain Chinese.
- In server run python model_admin.py status for model/report status. On Linux stop manually launched training and run python model_admin.py rollback to restore previous.pt (shared default lock with scheduled training). No remote training-control endpoint.

## Setup
Follow V2 development/deployment instructions. Classic repair needs no new dependencies. For ONNX, install pip install -r requirements-advanced.txt from server, set INPAINT_ONNX=/absolute/path/to/model.onnx and start the service. Docker build supports --build-arg ENABLE_ONNX=1; mount a trusted model read-only and set the environment variable. Missing models fall back.

Adapter contract: dynamic spatial NCHW float32 inputs image (1,3,H,W), RGB [0,1], mask (1,1,H,W), binary [0,1]; first output (1,3,H,W) RGB [0,1]. Masked input pixels are zeroed; spatial dimensions are padded to multiples of eight. Advanced inference is limited to 1024 px longest side; larger images fall back. Not every LaMa ONNX export matches this contract. Verify signatures, license and real-photo quality separately. No weights included. Only masked pixels are replaced unless subsequent whole-image enhancement is enabled.

## Verification
Install AI dependencies and run python -m unittest test_main.py test_neural.py test_v3.py from server. From root run node --check miniprogram/pages/index/index.js and node --check miniprogram/i18n.js. Test localization, proposals, editing, fallback and saving on real devices. Advanced inference requires separate tests with actual compatible weights. The development branch is not production verified; do not expose directly to the internet.

## Roadmap
Trained YOLO watermark detection needs authorized labeled data and training. Specific LaMa weights, GFPGAN face restoration and Real-ESRGAN super-resolution require separate integration, verification and license review. Web administration, authentication, ads and payments are not implemented. Existing V2 offline gated training remains in place; no collection of customer uploads.
