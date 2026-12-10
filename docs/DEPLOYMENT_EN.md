# Deployment
[中文](DEPLOYMENT_CN.md) | [Home](../README.md)

From `server/`, with Docker installed:
```sh
docker build -t old-photo-repair:v2 .
docker run -d --restart unless-stopped --name old-photo-v2 -p 127.0.0.1:8000:8000 -v "$PWD/models:/app/models" old-photo-repair:v2
curl http://127.0.0.1:8000/health
```
For classic-only builds use `--build-arg ENABLE_AI=0`. The default Dockerfile installs CPU PyTorch; GPU training requires an appropriate separate environment. Docker builds have not been verified.

Configure an HTTPS reverse proxy (Nginx or Caddy) forwarding to 127.0.0.1:8000. Allow approximately 10 MB request bodies, with stricter concurrency and rate limits; add application authentication and abuse prevention before exposing the service. Configure timeouts for image processing and review temporary upload files and logging policies. No production user-image collection is implemented. Use restricted permissions for model and data directories. Set `apiBase` in `miniprogram/config.js` to the HTTPS host, register it as an uploadFile domain in WeChat administration, enable URL checks, and complete platform privacy and applicable filing requirements. A phone cannot reach a development computer via the phone's own localhost. Test on real devices before release.

Operational checks: monitor `/health`, CPU/RAM, request duration and error rates; retain known-good model backups. Upgrade by building a new image and recreating the container with the persistent model volume; never delete the only working checkpoint.
