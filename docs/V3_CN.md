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

## 后续开发
YOLO 水印检测需要授权标注数据及模型训练；LaMa 具体权重集成、GFPGAN 人脸修复、Real-ESRGAN 超分辨率需独立验证和授权审查；管理网页、用户鉴权、广告及支付尚未实现。继续使用 V2 离线训练和验证门槛，不采集用户照片。
