# API 接口文档
[English](API_EN.md) | [首页](../README_CN.md)

`GET /health` 返回 `ok`、`neural_ready` 布尔值。开发环境 FastAPI 交互文档为 `/docs`。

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
