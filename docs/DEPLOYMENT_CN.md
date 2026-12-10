# 部署教程
[English](DEPLOYMENT_EN.md) | [首页](../README_CN.md)

安装 Docker 后在 `server/` 执行：
```sh
docker build -t old-photo-repair:v2 .
docker run -d --restart unless-stopped --name old-photo-v2 -p 127.0.0.1:8000:8000 -v "$PWD/models:/app/models" old-photo-repair:v2
curl http://127.0.0.1:8000/health
```
仅经典算法可在构建时加入 `--build-arg ENABLE_AI=0`。默认镜像安装 CPU PyTorch，GPU 训练需要另外配置对应环境。Docker 构建尚未实测。

用 Nginx 或 Caddy 配置 HTTPS 反代到 127.0.0.1:8000，建议请求体上限约 10 MB，并配置超时、鉴权、限流及并发控制。检查日志与临时上传文件策略；项目不提供线上用户图像训练收集功能。限制数据与模型目录权限。将 `miniprogram/config.js` 的 `apiBase` 改为 HTTPS 地址，微信后台配置 uploadFile 合法域名，重新启用域名校验，完成平台隐私授权与适用备案。手机自身 localhost 无法访问电脑服务。发布前进行真机测试。

运维检查：监控 `/health`、CPU/内存、请求耗时及错误率，保存可用模型备份；升级时构建新镜像并保留模型卷，勿删除唯一可用权重。
