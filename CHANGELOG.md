# Changelog / 版本记录

## Unreleased — V3.0 alpha.3 development updates / 未发布：V3.0 alpha.3 开发更新\n- Added static `/health` diagnostics for optional YOLO, LaMa, GFPGAN and Real-ESRGAN configuration, checkpoint presence and detectable missing dependencies. This does not run inference. / `/health` 新增 YOLO、LaMa、GFPGAN、Real-ESRGAN 静态配置诊断、权重文件检查和可检测依赖缺失提示；不会执行模型推理。\n- Added unit tests for unconfigured, missing-dependency and configured-but-unverified states; execution is still pending. / 新增未配置、依赖缺失、已配置但未经验证状态的单元测试；测试尚未实际执行。\n\n## 3.0.0-alpha.2 — development preview / 开发预览
- Optional native YOLO, LaMa, GFPGAN and Real-ESRGAN adapters, editable rectangular suggestions and explicit pipeline warnings. / 四种可选模型适配、可编辑矩形建议及执行状态提示。
- New UI switches, 2× upscaling and mocked pipeline tests. / 新界面选项、2倍放大与模拟推理测试。
- Real weights and dependency integration not yet verified. / 真实权重及依赖集成未验证。

## 3.0.0-alpha.1 — development preview / 开发预览
- Experimental editable scratch suggestions; optional local ONNX adapter. / 实验性划痕建议及本地 ONNX 适配器。
- Chinese/English UI and local model administration CLI. / 中英文界面及本地模型管理命令。
- V3 tests included, not yet executed on branch. / 新增测试尚未在分支运行。

## 2.0.0 — prototype / 原型
- Optional residual U-Net and masked patch inference; OpenCV fallback. / 残差 U-Net 分块推理与 OpenCV 回退。
- Offline incremental training, validation-gated promotion, rollback and scheduled training script. / 离线增量训练、验证门槛上线、回滚与定时训练脚本。
- English and Chinese documentation. / 中英文开发文档。
- No trained weights, automatic watermark detection or production readiness claim. / 不含成熟权重、自动水印检测，未达到生产就绪标准。

## 1.0.0
- Manual mask editing, OpenCV repair, mild enhancement, comparison and album save. / 手动涂抹、经典修复、轻度增强、前后对比与相册保存。
