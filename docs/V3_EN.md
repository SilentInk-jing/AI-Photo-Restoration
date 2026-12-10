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

## V3.0.0-alpha.3: P0 multi-model diagnostics (implemented in this commit)\n\nThe `GET /health` response now includes `model_diagnostics`, reporting configuration state, checkpoint-file presence and detectable missing dependencies for YOLO, LaMa, GFPGAN and Real-ESRGAN. States include `not_configured`, `incomplete_configuration`, `missing_dependencies` and `configured_unverified`. These checks do not load checkpoints or run inference; `configured_unverified` does not mean the model can infer successfully. The existing `models_configured` field remains for client compatibility. Unit tests cover unconfigured, missing-dependency and unverified states. Real-checkpoint inference, GPU compatibility and WeChat device acceptance remain outstanding.\n\n## Next stage: V3.0.0-alpha.3 (planned)

Alpha.2 supplies optional YOLO, LaMa, GFPGAN and Real-ESRGAN inference adapters. Actual checkpoints, dependency compatibility and end-to-end tests remain unverified. The following items are planned, not completed features.

| Priority | Module | Development objective |
|---|---|---|
| P0 | Multi-model verification | Verify dependency versions and checkpoint licenses, real-image inference, failure fallback and WeChat device behavior. |
| P0 | Authentication and permissions | WeChat sign-in, server sessions, administrator roles, task ownership checks, rate limiting and privacy protection. |
| P1 | Visual AI training administration | Dataset import, training jobs, progress and logs, metric comparison, model version management and rollback. |
| P1 | Automated YOLO training | Import authorized annotations; split by original image into train/validation/test; record precision, recall, mAP50 and mAP50-95. Require evaluation and human approval before promotion. |
| P1 | GPU acceleration and job queues | Separate inference/training workers, asynchronous job IDs, status polling, timeouts/cancellation, resource limits and CPU fallback. |
| P2 | Black-and-white photo colorization | Optional local colorization, strength adjustment and before/after comparison; explain that generated colors are not necessarily historically accurate. |
| P2 | Ads, membership and paid restoration | Add rewarded video, membership entitlements, orders and server-side payment verification after core stability and platform requirements are satisfied. |

### Proposed implementation sequence
1. Complete alpha.2 unit tests, real-checkpoint and dependency compatibility verification; retain OpenCV fallback.
2. Establish authentication, administrative isolation, job state and persistence; disallow unauthorized training controls.
3. Develop the training dashboard and dataset management. Retain existing U-Net incremental training and add an independent YOLO training pipeline. Never collect customer uploads for training by default.
4. Move long-running inference and training into resource-limited queues; report actual models used and failure reasons.
5. Integrate optional colorization, then verify WeChat devices, concurrency, privacy, model quality and rollback.
6. Implement monetization last, subject to WeChat review and applicable eligibility requirements.

### Acceptance criteria
- Existing and new tests are reproducible; real-checkpoint failures provide clear warnings or safe fallback.
- Regular users cannot access administration or other users' jobs; training data is authorized and supports deletion and retention controls.
- No unvalidated candidate replaces an active model; retain metrics, versions and rollback records.
- Chinese and English UI and developer documentation remain synchronized.
- Develop on `v3.0-dev` without merging into `main` before acceptance. Do not restore the removed GitHub Actions build workflow in this stage.

See [current multi-model setup](MULTIMODEL_EN.md). Specific dependencies, queue and database choices remain to be decided during implementation.
