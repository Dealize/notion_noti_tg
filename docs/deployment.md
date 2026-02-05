# 部署与容器化说明

## 环境变量

- `TG_BOT_TOKEN`：Telegram Bot 的 token。
- `NOTION_API_KEY` / `NOTION_WEBHOOK_SECRET`：Notion API 凭证与 Webhook 签名 secret。
- `WEBHOOK_HOST` / `WEBHOOK_PATH`：外部可访问的域名与路径（供 Cloudflare Tunnel 或反向代理使用）。
- `DATABASE_PATH`：本地数据文件路径（默认 `./data/app.db`）。
- `LOG_LEVEL`：日志等级，默认 `INFO`。
- `CLOUDFLARE_TUNNEL_TOKEN`：可选，若使用 cloudflared 容器需要提供。

务必通过 `cp .env.example .env` 并填入真实值，Docker Compose 会自动注入 `.env` 文件。

## 构建与运行

1. 先确保 Docker 引擎和 Compose 可用。
2. 运行 `docker compose build` 构建镜像（Dockerfile 使用 multi-stage，依赖在 builder 阶段编译）。
3. 启动服务：`docker compose up -d`。此命令会拉起 `notion-tg-bot` 和可选的 `cloudflared`。
4. `notion-tg-bot` 暴露 8000 端口，健康检查通过 `/health`。
5. 验证一切正常后，`docker compose logs -f notion-tg-bot` 观察启动日志。
6. 关闭：`docker compose down`。

> **本地测试提醒：** 任何需要调用 Notion/Telegram 相关的本地测试前，先用 `docker compose up -d` 启动依赖服务（数据库文件、配置、Cloudflare Tunnel 等），测试完毕再用 `docker compose down` 清理，确保环境一致。

## Cloudflare Tunnel

- `cloudflared` 服务可选，用于暴露本地 8000 端口到 Cloudflare 提供的子域。
- 需要在 `.env` 中填入 `CLOUDFLARE_TUNNEL_TOKEN`，Compose 会自动传给容器。
- Tunnel 会通过 `.env` 中的 `WEBHOOK_HOST` / `WEBHOOK_PATH` 映射到 Notion Webhook 注册的地址，例如 `https://your-domain/webhook/notion`。

## 其他提示

- 代码变动后重新运行 `docker compose build` 以确保镜像同步。
- `.env` 中的敏感信息请不要提交到版本库，Compose 已经通过卷挂载把完整配置投影到容器内。
