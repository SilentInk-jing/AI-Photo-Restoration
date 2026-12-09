# 神经网络训练教程
[English](TRAINING_EN.md) | [首页](../README_CN.md)

1. 在 `server/` 安装 `pip install -r requirements-ai.txt`。
2. 将授权干净原图放入 `data/train`（至少20张独立照片），独立验证照片放入 `data/val`（至少10张）。建议数百张多样化照片；同一照片及变体不得跨集合，程序检查规范化后完全相同的照片，近似重复需人工筛查。线上上传默认不参与训练。
3. 执行 `python train.py --epochs 8 --batch 8 --threads 2`。默认 CPU，匹配 CUDA 环境后可用 `--device cuda`。训练器生成128×128图块和模拟划痕、污渍、日期戳掩码，先用 Telea 修复，再训练四通道残差 U-Net，使用掩码区域 MAE。后续从已上线权重继续训练，并重新使用全部训练集。
4. 查看 `models/last_report.json`。默认候选模型必须较 OpenCV 和旧模型均降低超过2%的验证 MAE 才上线。`models/active.pt` 原子替换，旧版保存为 `models/previous.pt`，服务在后续请求检测权重变化。固定模拟验证不能证明真实照片效果，需另设真实留出集和人工验收。
5. 安装 util-linux 后可由管理员通过 cron 执行 `auto_train.sh`，例如 `0 3 * * 0 cd /path/to/server && PATH=/path/to/venv/bin:$PATH ./auto_train.sh >> train.log 2>&1`。脚本用 `flock` 加锁，避免并发直接执行训练任务。

Docker 训练（在 server 目录，同一模型卷仅运行一个任务）：
```sh
docker run --rm -v "$PWD/data:/app/data:ro" -v "$PWD/models:/app/models" old-photo-repair:v2 python train.py --epochs 8 --threads 2
```
回滚：停止训练，将 `previous.pt` 复制为同目录临时文件，再原子重命名为 `active.pt`，重启服务。没有旧权重时停止服务、移除 `active.pt` 后重启以回退经典算法。禁止加载不可信权重，本项目不提供成熟模型。
