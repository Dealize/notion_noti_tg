# Notion Webhook Telegram 通知服务设计方案

> 创建日期：2026-02-05

## 概述

当 Notion 数据库中的数据发生变更时，通过 Telegram Bot 推送通知给相关人员。

## 技术决策

| 项目 | 决定 |
|------|------|
| 架构 | Notion Webhook → FastAPI → Telegram Bot |
| 技术栈 | Python + FastAPI + python-telegram-bot |
| 部署 | Docker + Cloudflare Tunnel |
| 存储 | SQLite（用户绑定 + 事件去重） |
| Bot 模式 | Webhook（保留接收消息能力） |
| 用户绑定 | `/start` → 输入 Notion 邮箱 → 自动关联 |
| 通知触发 | 指派给我、我创建的、@我的 |
| 通知格式 | 详细模式 |
| 数据库订阅 | 配置文件控制，每个数据库独立字段映射 |
| 去重 | 基于 event_id，7 天自动清理 |
| 重试 | 失败重试 3 次，间隔递增 |
| 静默时段 | 无，24 小时通知 |

## 系统架构

```
┌─────────────┐     Webhook      ┌─────────────────┐
│   Notion    │ ───────────────→ │  FastAPI 服务   │
│  Databases  │                  │  (Docker)       │
└─────────────┘                  └────────┬────────┘
                                          │
                    ┌─────────────────────┼─────────────────────┐
                    │                     │                     │
                    ▼                     ▼                     ▼
             ┌──────────┐          ┌──────────┐          ┌──────────┐
             │  SQLite  │          │ 去重逻辑  │          │ TG Bot   │
             │ 用户绑定  │          │ 事件记录  │          │ 发送通知  │
             └──────────┘          └──────────┘          └──────────┘
                                                               │
                    Cloudflare Tunnel (HTTPS)                  │
                    ◄──────────────────────────────────────────┘
                                                               │
                                                               ▼
                                                        ┌──────────┐
                                                        │ Telegram │
                                                        │  用户    │
                                                        └──────────┘
```

## 数据模型

### SQLite 表结构

```sql
-- 用户绑定表
CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    tg_id INTEGER UNIQUE NOT NULL,      -- Telegram 用户 ID
    tg_username TEXT,                    -- Telegram 用户名
    notion_email TEXT NOT NULL,          -- Notion 邮箱
    notion_user_id TEXT,                 -- Notion 用户 ID（通过 API 查询获取）
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 事件去重表
CREATE TABLE sent_events (
    id INTEGER PRIMARY KEY,
    event_id TEXT UNIQUE NOT NULL,       -- Notion 事件 ID
    page_id TEXT NOT NULL,               -- 页面 ID
    sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### 去重逻辑

- 收到 Webhook 后检查 `event_id` 是否已存在
- 存在则跳过，不存在则处理并记录
- 定期清理 7 天前的记录

## 核心流程

### 1. 用户绑定流程

```
用户 /start
    ↓
Bot 提示输入 Notion 邮箱
    ↓
用户输入邮箱
    ↓
调用 Notion API 查询用户列表
    ↓
匹配邮箱 → 获取 notion_user_id
    ↓
存入 SQLite
    ↓
返回绑定成功
```

### 2. Webhook 处理流程

```
收到 Notion Webhook
    ↓
验证签名 (HMAC-SHA256)
    ↓
检查 event_id 是否已处理（去重）
    ↓
解析事件，获取 page_id
    ↓
调用 Notion API 获取页面详情
    ↓
根据配置文件找到对应数据库的字段映射
    ↓
提取：标题、状态、指派人、创建者
    ↓
确定通知对象：
  - 指派人 (assignee)
  - 创建者 (creator)
  - 被@的人 (mentions)
    ↓
查询 SQLite 获取对应的 tg_id
    ↓
发送 Telegram 通知（失败重试 3 次）
    ↓
记录 event_id 到去重表
```

## 项目结构

```
notion_noti_tg/
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
├── config/
│   └── webhook-config.yaml      # 数据库订阅配置
├── src/
│   ├── main.py                  # FastAPI 入口
│   ├── bot.py                   # Telegram Bot 逻辑
│   ├── webhook.py               # Notion Webhook 处理
│   ├── notion_client.py         # Notion API 封装
│   ├── database.py              # SQLite 操作
│   ├── notifier.py              # 通知发送逻辑
│   └── models.py                # 数据模型
├── data/
│   └── app.db                   # SQLite 数据库文件
└── .env                         # 环境变量
```

## 配置文件格式

### webhook-config.yaml

```yaml
databases:
  - id: 821305f1-139f-4220-b92f-b2c463e43c86
    name: IM重构 Bug工单
    enabled: true
    fields:
      title: 标题
      assignee: 人员
      creator: 创建者
      status: 任务状态

  - id: 2d903d20-56ed-8172-9fea-f62cc63fb5ad
    name: BugList
    enabled: true
    fields:
      title: 简述
      assignee: 指派
      creator: 创建
      status: 需求状态

  - id: 2c403d20-56ed-808b-9acf-f06ae58ffb94
    name: 需求池
    enabled: true
    fields:
      title: 简述
      assignee: 指派
      creator: 创建
      status: 需求状态

  - id: 25a03d20-56ed-8084-bb2c-d63d46820572
    name: 需求计划
    enabled: true
    fields:
      title: 名称
      assignee: 指派
      creator: 创建
      status: 需求状态

  - id: 2fa03d20-56ed-801c-b781-d02a44befbf5
    name: 每日工作计划
    enabled: true
    fields:
      title: 计划内容
      assignee: 负责人
      creator: null
      status: 状态

  - id: 2fa03d20-56ed-803d-b03a-e3de3cde9770
    name: 迭代计划
    enabled: false
    fields:
      title: 名称
      assignee: null
      creator: null
      status: null

  - id: 2fa03d20-56ed-80f7-9f36-d6ae5164e294
    name: IM产品全景文档
    enabled: false
    fields:
      title: 名称
      assignee: null
      creator: null
      status: null
```

### 环境变量 (.env)

```env
# Telegram
TG_BOT_TOKEN=your_bot_token

# Notion
NOTION_API_KEY=your_notion_api_key
NOTION_WEBHOOK_SECRET=your_webhook_secret

# 服务
WEBHOOK_HOST=your-tunnel-domain.trycloudflare.com
```

## 通知消息格式

### 工单变更通知

```
📌 工单更新

数据库：IM重构 Bug工单
标题：修复登录闪退问题
状态：开发中 → 提交测试
优先级：P0
操作人：storm
时间：2026-02-05 14:30

🔗 查看详情
```

### 新工单指派通知

```
📋 新任务指派给你

数据库：BugList
标题：iOS端消息列表卡顿
优先级：P1
指派人：911
时间：2026-02-05 15:00

🔗 查看详情
```

### 被@通知

```
💬 你被提及

数据库：需求池
标题：新增群聊@全体成员功能
提及你的人：titi
时间：2026-02-05 16:20

🔗 查看详情
```

## 实现步骤

1. 创建项目结构和配置文件
2. 实现 SQLite 数据库操作
3. 实现 Notion API 客户端
4. 实现 Telegram Bot（/start 绑定流程）
5. 实现 Webhook 接收和验证
6. 实现通知发送逻辑
7. 编写 Dockerfile 和 docker-compose.yml
8. 配置 Cloudflare Tunnel
9. 测试完整流程
