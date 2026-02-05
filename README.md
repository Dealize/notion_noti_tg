# Notion Webhook Telegram 通知服务

当 Notion 数据库中的数据发生变更时，通过 Telegram Bot 推送通知给相关人员。

## 功能特性

- 接收 Notion Webhook 实时事件
- 自动通知相关人员（指派人、创建者、被@的人）
- 用户通过 Telegram Bot 绑定 Notion 账号
- 支持多数据库配置
- 事件去重，避免重复通知
- Docker 部署，Cloudflare Tunnel 提供 HTTPS

## 快速开始

### 1. 配置环境变量

```bash
cp .env.example .env
# 编辑 .env 填入你的配置
```

### 2. 配置数据库订阅

编辑 `config/webhook-config.yaml`，启用需要监听的数据库。

### 3. 启动服务

```bash
docker-compose up -d
```

### 4. 配置 Notion Webhook

1. 进入 Notion Integration 设置
2. 创建 Webhook 订阅
3. 填入你的 Webhook URL：`https://your-domain/webhook/notion`
4. 完成验证

### 5. 用户绑定

用户在 Telegram 中：
1. 搜索你的 Bot
2. 发送 `/start`
3. 输入 Notion 邮箱完成绑定

## 项目结构

```
notion_noti_tg/
├── docker-compose.yml      # Docker 编排
├── Dockerfile              # 镜像构建
├── requirements.txt        # Python 依赖
├── config/
│   └── webhook-config.yaml # 数据库订阅配置
├── src/
│   ├── main.py             # FastAPI 入口
│   ├── bot.py              # Telegram Bot 逻辑
│   ├── webhook.py          # Notion Webhook 处理
│   ├── notion_client.py    # Notion API 封装
│   ├── database.py         # SQLite 操作
│   ├── notifier.py         # 通知发送逻辑
│   └── models.py           # 数据模型
├── data/
│   └── app.db              # SQLite 数据库
└── .env                    # 环境变量
```

## 通知类型

- **工单变更**：状态、优先级等变更时通知指派人
- **新任务指派**：被指派新任务时通知
- **被@提及**：在任务中被@时通知

## 配置说明

详见 [设计文档](docs/plans/2026-02-05-notion-webhook-tg-notifier-design.md)
