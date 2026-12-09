# AI 老照片修复 V3.0 alpha.2
[English](README.md)

微信小程序原型：手动涂抹自有或获授权照片上的日期戳、水印、划痕和污渍。使用 OpenCV Telea 局部填充；可选 PyTorch 残差 U-Net 神经网络，对掩码区域进行细化。没有合格模型时自动回退经典算法。支持轻度降噪与对比度增强、前后对比和相册保存。新增实验性划痕候选区域检测、本地 ONNX 高级修复适配器、中英文界面与模型管理命令；alpha.2 新增 YOLO、LaMa、GFPGAN、Real-ESRGAN 可选本地推理适配，暂不提供训练权重及上色功能，详见 [多模型配置](docs/MULTIMODEL_CN.md)，不能保证还原被遮挡的真实细节。

## 本地运行
安装 Python 3.10–3.12 和微信开发者工具，在项目根目录运行：
```sh
cd server
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --host 127.0.0.1 --port 8000
```
Windows 使用 `.venv\Scripts\activate` 激活环境。打开 http://127.0.0.1:8000/health，未加载模型时返回 `{"ok":true,"neural_ready":false}`。微信开发者工具导入项目根目录，选择测试号或自己的 AppID。修改 `miniprogram/config.js` 配置服务地址；仅本地开发允许关闭合法域名校验。选择照片，涂抹缺陷，开始修复并对比结果；相册保存需要真机验证。

## 双语开发文档
| 中文 | English |
|---|---|
| [开发说明](docs/DEVELOPMENT_CN.md) | [Development](docs/DEVELOPMENT_EN.md) |
| [部署教程](docs/DEPLOYMENT_CN.md) | [Deployment](docs/DEPLOYMENT_EN.md) |
| [训练教程](docs/TRAINING_CN.md) | [Model training](docs/TRAINING_EN.md) |
| [接口文档](docs/API_CN.md) | [API reference](docs/API_EN.md) |

## 模型与限制
训练使用管理员离线导入的授权干净原图，不自动采集用户照片。最低20张独立训练照片和10张验证照片，建议数百张以上；候选模型默认需比 OpenCV 和旧模型的掩码验证 MAE 均降低超过2%才上线。这不证明真实照片效果提升。支持定期训练和模型回滚，详见训练文档。

输入 JPG、PNG、WEBP，最大8 MiB及2400万像素，输出 JPEG 最长边2000像素。暂不包含训练权重或私人数据、密钥。原开发记录显示7项后端测试、JS语法检查通过；合成数据训练冒烟测试正确拒绝较差的候选模型（MAE 0.033452，OpenCV 0.032548）。真实照片、微信真机、Docker 构建、GPU部署和生产负载尚未验证。生产前需增加鉴权、防滥用、限流及隐私合规措施，不应直接公开 API。文档与界面为中英文双语，API 错误详情可能仍为中文。V3 alpha 新增测试代码尚未在本分支执行。详见 [V3 开发说明](docs/V3_CN.md)。

[版本记录](CHANGELOG.md)

## 自动构建与下载
[![Build and package](https://github.com/SilentInk-jing/AI-Photo-Restoration/actions/workflows/build.yml/badge.svg?branch=v3.0-dev)](https://github.com/SilentInk-jing/AI-Photo-Restoration/actions/workflows/build.yml)

进入 [Actions](https://github.com/SilentInk-jing/AI-Photo-Restoration/actions)，选择成功的 **Build and package** 记录，在 Artifacts 中下载完整项目、小程序源码、Python 后端或中英文文档。包含 SHA-256 校验文件，保留30天，下载可能需要登录 GitHub。这些是开发源码包，不是 APK 或已发布的微信小程序。自动测试不代表第三方模型权重及真机已验证。
