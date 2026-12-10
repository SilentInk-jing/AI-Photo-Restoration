# API 接口文档
[English](API_EN.md) | [首页](../README_CN.md)

`GET /health` 返回基础状态以及多模型静态诊断。开发环境 FastAPI 交互文档为 `/docs`。\n\n主要字段：\n\n| 字段 | 说明 |\n|---|---|\n| ok | API 进程是否正常响应 |\n| neural_ready | 残差 U-Net 模型是否已加载 |\n| advanced_available | ONNX 会话是否已加载 |\n| models_configured | 四种可选模型的权重/配置文件是否存在（兼容字段） |\n| model_diagnostics.device | 当前配置的模型设备，默认 cpu |\n| model_diagnostics.models | 各模型的静态状态、权重文件存在性及可检测的缺失依赖 |\n| model_diagnostics.note | 明确说明未执行真实权重推理 |\n\n模型状态包括 `not_configured`、`incomplete_configuration`、`missing_dependencies`、`configured_unverified`。LaMa 的 `weights_present` 表示其配置目录及检查点文件齐备；其他模型表示配置的权重文件存在。所有状态均不代表推理已经验证。

`POST /repair` 使用 multipart/form-data：

| 字段 | 类型 | 说明 |
|---|---|---|
| image | 文件 | 必填，JPEG/PNG/WEBP，最大8 MiB及2400万像素 |
| strokes | JSON 字符串 | 笔画数组，width 为相对图宽比例(0,1]，points 为归一化0–1的[x,y]坐标；默认[] |
| enhance | 布尔值 | 轻度降噪及对比度增强，默认false |
| engine | 字符串 | auto（默认）或 classic |

调用示例：
```sh
curl -X POST http://127.0.0.1:8000/repair -F 'image=@photo.jpg' -F 'strokes=[{"width":0.05,"points":[[0.1,0.9],[0.4,0.9]]}]' -F 'engine=auto' -F 'enhance=false'
```
返回 JSON 包含 `image`（Base64 JPEG）、`width`、`height` 和 `engine`（neural、opencv 或 enhance_only）。最长输出边2000像素。最多120笔、每笔1500点、总计20000点；掩码不超过45%。无笔画时必须开启增强。错误包括400无效图片或掩码、413超限、415不支持格式、422缺失或无效表单字段、500编码失败。本版未实现接口鉴权，正式部署前必须保护接口。
