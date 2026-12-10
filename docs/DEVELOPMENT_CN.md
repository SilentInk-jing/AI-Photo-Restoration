# 开发说明
[English](DEVELOPMENT_EN.md) | [首页](../README_CN.md)

## 架构
`miniprogram/` 为微信原生界面、配置、归一化画笔坐标、上传及预览保存逻辑；`server/main.py` 负责上传校验、掩码绘制、调用修复算法、健康检查及 Base64 JPEG 返回；`server/multimodel.py` 提供 YOLO、LaMa、GFPGAN、Real-ESRGAN 可选适配和 `/health` 静态诊断；`server/neural.py` 实现残差 U-Net 推理与经典算法回退；`server/train.py` 从授权干净原图生成模拟损伤并训练评估；`server/auto_train.sh` 提供带锁定时训练入口；`server/test_*.py` 覆盖基础图像处理、掩码外像素保持、回退和训练步骤。

## 开发步骤
1. 安装 Python 3.10–3.12、微信开发者工具和 Git，克隆或解压项目。
2. 在 `server/` 创建并激活虚拟环境，执行 `pip install -r requirements.txt`；启用 AI 则安装 `pip install -r requirements-ai.txt`。
3. 执行 `uvicorn main:app --host 127.0.0.1 --port 8000`，访问 `/health`。
4. 微信开发者工具导入项目根目录，必要时替换 `project.config.json` 的测试 AppID；在 `miniprogram/config.js` 配置服务地址，仅本地调试关闭域名校验。
5. 测试选图、涂抹、撤销、清空、算法切换、增强、对比、保存；真机验证坐标、EXIF 旋转和相册权限。
6. 安装 AI 依赖后在 `server/` 执行 `python -m unittest test_main.py test_neural.py test_multimodel.py`；仅经典算法可执行 `python -m unittest test_main.py`。项目根目录执行 `node --check miniprogram/pages/index/index.js`。

二次开发时保持界面、图像处理与训练解耦，接口变更应补充校验及测试。不要提交照片、密钥和模型权重。正式上线前需增加鉴权、限流、隐私合规、真机及性能测试。

## V3.0 下一阶段开发计划

详见 [V3.0 Alpha.3 开发路线与验收标准](V3_CN.md#下一阶段v300-alpha3开发计划)。包含多模型验收、用户权限、可视化训练后台、YOLO 自动训练、GPU 任务队列、黑白照片上色及商业化模块。目前均为计划，尚未实现。
