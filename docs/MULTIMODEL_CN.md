# V3.0 alpha.2 多模型配置
[English](MULTIMODEL_EN.md)

## 管线
先检测候选区域并人工确认，再调用局部修复，随后按需全图增强、人脸增强、2倍超分辨率。各模块默认关闭或缺权重自动回退。缺少全部所选模型且未执行任何处理时返回503，不伪造AI结果。所有高级推理默认使用CPU；MODEL_DEVICE可配置兼容CUDA设备（原版LaMa预测脚本使用CPU）。仅用可信来源权重；模型可能产生虚构细节。

| 模块 | 配置 | 限制 |
|---|---|---|
| YOLO | YOLO_WEIGHTS=本地定制检测.pt | 仅接受类别 watermark,date_stamp,scratch,stain,defect；不要使用普通COCO权重 |
| LaMa | LAMA_ROOT、LAMA_MODEL_DIR、LAMA_PYTHON | 官方源码、big-lama/config.yaml、models/best.ckpt、独立Python环境 |
| GFPGAN | GFPGAN_WEIGHTS=本地GFPGAN v1.3/v1.4 clean 权重 | 人脸增强可改变身份细节；辅助模型可能由上游库下载，生产预先准备 |
| Real-ESRGAN | REALESRGAN_WEIGHTS=本地 RealESRGAN_x4plus.pth | x4架构输出2倍，非普通插值替代 |

从 server 安装基础依赖。YOLO 可另装 pip install -r requirements-yolo.txt；GFPGAN/Real-ESRGAN 使用 requirements-portrait.txt，BasicSR旧版和新版torch/torchvision可能不兼容，须单独验证匹配的Python/torch/torchvision版本，不承诺一键安装。LaMa 使用官方项目安装步骤和独立虚拟环境，LAMA_PYTHON 为该环境Python绝对路径；目录路径避免Hydra特殊字符。临时PNG输入、掩码及输出在独立目录处理，正常结束后清理。不要暴露未鉴权API。高级模型最长边限制1024；2倍输出最长2048。Docker默认仍为基础版，不自动安装这些模型依赖。

## API
GET /health 增加 models_configured（兼容字段，仅文件配置检查）及 model_diagnostics（依赖/文件状态诊断）。状态只代表静态检查，不加载模型权重、不执行推理；configured_unverified 绝不等同真实推理已通过。POST /detect 可能返回 detector=yolo 或 opencv_heuristic；strokes 新增 kind=box、两个归一化角点、width=.01；必须人工审核，仍限制总掩码45%。POST /repair 新增 engine=lama、face_restore=true/false、upscale=1/2；返回 stages 及 warnings 数组，engine 保留兼容性。旧版画笔仍支持。小程序已加入开关及双语结果提示。

## 训练及验收
使用授权的旧照、划痕和日期戳样本为YOLO标注矩形，按原照片划分train/val/test，使用Ultralytics检测训练文档训练自定义权重。V2 U-Net增量训练继续独立运行，不自动训练第三方模型。运行 python -m unittest test_main.py test_neural.py test_v3.py test_multimodel.py（server目录），并验证真实权重、GPU/CPU速度、误检、脸部真实性与微信真机。新增测试为模拟接口测试，未实际执行；不包含任何权重。

上游项目与许可证： https://docs.ultralytics.com/ （商业分发需评估AGPL或商业许可）； https://github.com/advimman/lama ; https://github.com/TencentARC/GFPGAN ; https://github.com/xinntao/Real-ESRGAN 。各权重授权另行核实。
