# V3.0 alpha 开发说明
[English](V3_EN.md)

## 已实现代码
- /detect：与 /repair 相同的图片输入限制，返回可编辑归一化笔画 strokes，detector 为 opencv_heuristic，review_required 为 true。形态学及 Hough 直线检测，仅启发式划痕建议，可能误识别纹理和边缘。不会自动执行修复。
- /repair 的 engine 增加 advanced；优先尝试可选 ONNX，失败回退 V2 神经网络或经典算法。/health 增加版本号及 advanced_available（仅表明会话加载，不代表实际效果已验证）。
- 用户可切换中文/English，语言本地保存。界面可撤销和清空检测建议。API 错误详情仍可能为中文。
- 在 server 运行 python model_admin.py status 查看模型状态及最近训练报告；Linux 下停止手动训练后执行 python model_admin.py rollback，从 previous.pt 恢复（与定时训练脚本共用默认锁）。不提供公网训练控制接口。

## 本地运行步骤
沿用 V2 开发及部署文档。经典修复不需要新依赖。启用 ONNX：在 server 运行 pip install -r requirements-advanced.txt，设置 INPAINT_ONNX=/absolute/path/to/model.onnx，再启动服务。Docker 构建可加 --build-arg ENABLE_ONNX=1，并只读挂载可信模型文件、设置环境变量。无模型时自动回退。

适配器要求动态尺寸 NCHW float32 输入 image (1,3,H,W) RGB [0,1]，mask (1,1,H,W) 二值 [0,1]，第一输出 (1,3,H,W) RGB [0,1]；掩码区域输入置零，尺寸填充为8的倍数。仅支持最长边≤1024的高级推理，否则回退。并非任意 LaMa ONNX 导出均兼容；需验证模型签名、许可证与真实效果，不包含任何权重。仅编辑掩码内像素（随后全图增强若开启除外）。

## 测试
在 server 安装 AI 依赖后执行 python -m unittest test_main.py test_neural.py test_v3.py。项目根执行 node --check miniprogram/pages/index/index.js 和 node --check miniprogram/i18n.js。真机测试语言切换、检测候选、手动编辑、回退、保存。高级模型需另外用真实兼容权重验收。开发分支尚未通过生产验证，不可直接暴露公网。

## V3.0.0-alpha.3：P0 多模型诊断（本次实现）\n\n新增 `GET /health` 的 `model_diagnostics` 字段，分别报告 YOLO、LaMa、GFPGAN、Real-ESRGAN 的配置状态、权重文件存在性及可检测到的依赖缺失。状态包括 `not_configured`、`incomplete_configuration`、`missing_dependencies`、`configured_unverified`。这些检查不会加载权重或运行推理；`configured_unverified` 不代表模型可正常推理。保留原有 `models_configured` 字段兼容旧客户端。新增单元测试覆盖未配置、依赖缺失及未验证状态。真实权重推理、GPU兼容性和微信真机验收仍待执行。\n\n## 下一阶段：V3.0.0-alpha.3（开发计划）

当前 alpha.2 已提供 YOLO、LaMa、GFPGAN、Real-ESRGAN 的可选推理适配，但真实模型权重、依赖环境及端到端测试尚未验证。以下为计划，不是已完成的功能。

| 优先级 | 模块 | 开发目标 |
|---|---|---|
| P0 | 多模型验证 | 核对依赖版本与权重许可，验证真实图片推理、异常回退和微信真机操作。 |
| P0 | 用户登录与权限 | 微信登录、服务端会话、管理员角色、任务归属校验、限流和隐私保护。 |
| P1 | 可视化 AI 训练管理后台 | 数据集导入、训练任务创建、进度及日志、指标对比、模型版本管理和回滚。 |
| P1 | YOLO 自动训练 | 导入授权标注数据，按原照片划分训练/验证/测试集，记录 precision、recall、mAP50 和 mAP50-95；候选模型需通过评估与人工审核才能上线。 |
| P1 | GPU 加速与任务队列 | 独立推理和训练 worker、异步任务 ID、状态查询、超时取消、资源限制及 CPU 回退。 |
| P2 | 黑白照片智能上色 | 可选本地上色模型、强度调节、前后对比；提示生成色彩不一定是真实历史颜色。 |
| P2 | 广告、会员及付费修复 | 在核心功能稳定并满足平台要求后接入激励视频、会员权益、订单及服务端支付校验。 |

### 建议实施步骤
1. 先完成 alpha.2 单元测试、真实权重及依赖兼容性验收，保留 OpenCV 回退。
2. 建立身份鉴权、管理员隔离、任务状态与持久化层，禁止未授权访问训练接口。
3. 开发训练后台和数据集管理；延续现有 U-Net 增量训练机制，新增独立 YOLO 训练流程。不得默认收集用户上传照片作为训练数据。
4. 将耗时推理与训练迁移至受限任务队列，记录实际使用模型及失败原因。
5. 集成可选上色模块，再开展微信真机、并发、隐私、模型质量及回滚测试。
6. 最后实施商业化模块；付费及广告功能须根据微信平台审核和实际资质配置。

### 阶段验收
- 基础及新增测试可重复运行；真实权重推理失败时有明确提示或安全回退。
- 普通用户不能访问管理接口或他人任务；训练数据须获得授权，支持删除及保留期限管理。
- 新候选模型不得未经验证自动替换现有模型；记录指标、版本及回滚结果。
- 中英文操作界面及开发文档同步更新。
- 在 `v3.0-dev` 分支开发，验收前不合并至 `main`；本阶段不恢复已移除的 GitHub Actions 自动构建工作流。

参考：[当前多模型配置](MULTIMODEL_CN.md)。具体依赖、队列及数据库选型将在实现阶段确定。
