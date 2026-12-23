# 服务器重新构建并部署

把已同步的 fork 代码部署到现有服务器。适用于 1Panel 主机上的 `/root/lanhu-mcp`，服务端口 `8000`。

拉取后确认最新提交包含国内镜像 Dockerfile。`PLAYWRIGHT_CHROMIUM_DOWNLOAD_HOST` 应为：

```text
https://cdn.npmmirror.com/binaries/playwright
```

代码来源使用自己的 fork，不要改回上游原仓库，否则会丢掉国内镜像构建配置：

```text
https://github.com/EverettSy/lanhu-mcp.git
```

## 部署前确认

- 服务器已安装 Docker 和 Docker Compose
- 项目目录是 `/root/lanhu-mcp`
- 目录里已有可用的 `.env`，其中包含 `LANHU_COOKIE`
- `data/`、`logs/` 是运行数据，重新部署时保留

不要删除或覆盖：

- `.env`
- `data/`
- `logs/`

## 1. 进入项目目录

在 1Panel 打开 **终端**，或 SSH 登录服务器后执行：

```bash
cd /root/lanhu-mcp
```

确认远程、配置和当前容器：

```bash
git remote -v
ls -l .env docker-compose.yml Dockerfile
docker ps | grep -i lanhu
```

## 2. 拉取最新代码

先查看 `origin`：

```bash
git fetch origin
git remote -v
```

如果 `origin` 已经是 `EverettSy/lanhu-mcp`：

```bash
git stash push -u -m "server local changes" -- . ':!.env' ':!data' ':!logs'
git pull origin main
```

如果 `origin` 仍是 `dsphper/lanhu-mcp`，先改到自己的 fork 再拉取：

```bash
git remote set-url origin https://github.com/EverettSy/lanhu-mcp.git
git fetch origin
git checkout main
git pull origin main
```

确认已经拉到包含镜像回退的提交：

```bash
git log -1 --oneline
grep PLAYWRIGHT_CHROMIUM_DOWNLOAD_HOST Dockerfile
```

预期 `Dockerfile` 中包含：

```text
PLAYWRIGHT_CHROMIUM_DOWNLOAD_HOST=https://cdn.npmmirror.com/binaries/playwright
```

如果 `.env` 不见了，从备份恢复，不要新建一份空配置后直接启动。

## 3. 重新构建并启动

```bash
docker compose down
docker compose up -d --build
```

如果系统只有旧命令，把 `docker compose` 换成 `docker-compose`。

构建会安装 Python 依赖和 Chromium，通常需要几分钟。当前 Dockerfile 会使用：

- apt / pip：阿里云镜像
- Playwright / Chromium：npmmirror 的 `https://cdn.npmmirror.com/binaries/playwright`
- 如果国内镜像下载失败，自动回退 Playwright 官方 CDN

## 4. 验证服务

```bash
docker compose ps
docker compose logs --tail=100 lanhu-mcp
curl http://127.0.0.1:8000/health
```

容器状态应为运行中，健康检查应返回正常结果。

Cursor 或其他客户端继续使用原来的地址：

```text
http://47.98.125.106:8000/mcp?role=Developer&name=YourName
```

`role` 和 `name` 按实际使用填写。部分客户端不支持 URL 中的中文参数。

## 5. 失败时怎么查

查看构建或启动日志：

```bash
docker compose logs --tail=200 lanhu-mcp
```

常见情况：

| 现象 | 处理 |
| --- | --- |
| `git pull` 提示本地修改冲突 | 确认 `.env`、`data/`、`logs/` 已保留后，再处理代码冲突 |
| 构建时下载依赖失败 | 重试 `docker compose up -d --build`，确认服务器能访问阿里云和 npmmirror |
| Chromium 下载 404 | 确认已拉到修正后的 Dockerfile；不要再把 `PLAYWRIGHT_CHROMIUM_DOWNLOAD_HOST` 设成 `.../binaries/chrome-for-testing` |
| 容器反复重启 | 检查 `.env` 里的 `LANHU_COOKIE` 是否还在 |
| `8000` 端口被占用 | `docker ps` 查看是否还有旧的 lanhu 容器未停掉 |
| 健康检查失败 | 先看 `docker compose logs --tail=100 lanhu-mcp` |

## 6. 回滚

如果新版本不可用，回到部署前的提交后重新构建：

```bash
cd /root/lanhu-mcp
git log --oneline -10
git checkout <部署前的提交>
docker compose up -d --build
```

回滚后如需回到最新 fork 代码：

```bash
git checkout main
git pull origin main
docker compose up -d --build
```

## 相关文档

- 通用 Docker 部署说明见 [DEPLOY.md](DEPLOY.md)
- Cookie 获取方法见 [GET-COOKIE-TUTORIAL.md](GET-COOKIE-TUTORIAL.md)
