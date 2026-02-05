# OpenClaw 运行时调优 (Runtime Tuning)

> 本文件用于利用 OpenClaw 的运行时特性做“更稳、更省 token、更少误触发”的调优。只在需要处理运行时/调度/消息路由问题时按需加载。

## 1) 事件上下文字段（强建议写入 Activity Log）

OpenClaw/Telegram 事件通常能提供以下上下文（字段名按宿主实际为准）：

- `chat_id` / `group_id`
- `topic_id`（Telegram topics）
- `message_id`
- `reply_to_message_id`
- `from_user`（username/id/nickname）
- `message_link`（可选）

建议每条 activity log 都落一个可追溯的“关联键”，避免重试/重复触发时查不清：

- `source=telegram chat_id=... topic_id=... message_id=...`

## 2) Topics/Thread 回流（减少噪音）

- **永远在原 topic/thread 回复**（除非是 schedule 汇总消息）
- 汇总类/定时类消息统一发到 `config/groups.yaml` 里指定的 `target_topic`（如通知话题）

## 3) historyLimit 利用（提效）

对于 Telegram 群聊：

- 建议在 OpenClaw 配置里给该群设置合理 `historyLimit`（比如 30-80）
- 对“状态更新/结单”类命令：优先基于“reply_to 关联消息”定位工单；不要仅靠关键词模糊匹配

## 4) 幂等与重试（避免重复发消息/重复建单）

OpenClaw 的 cron/网络调用可能发生重试或重复触发，建议：

- **任何外部副作用**（发消息/建 Notion 记录）前，先做去重判断：
  - 同一 `chat_id+topic_id+message_id` 不重复处理
  - 同一 “cron job id + date bucket” 不重复推送
- 去重状态可落到：
  - `memory/logs/activity_log.md`（人肉可查，简单）
  - 或单独 `memory/logs/dedup.json`（机器好用，推荐）

### 4.1 `dedup.json` 建议结构

文件：`memory/logs/dedup.json`

```json
{
  "telegram:-100123:49995:987654": 1738560000,
  "cron:10:00:overdue-reminder:2026-02-03": 1738560000
}
```

- key 设计建议：
  - Telegram：`telegram:{chat_id}:{topic_id}:{message_id}`
  - Cron：`cron:{time}:{action}:{YYYY-MM-DD}`
- value：上次处理时间戳（秒）
- 行为：
  - 若 key 存在且未过 TTL（例如 24h），则跳过本次副作用
  - 定期清理过期 key（避免无限增长）

## 5) 调度策略（Cron）

- schedules 的单一事实源：`config/groups.yaml`
- 每个 schedule 对应 workflow：
  - 10:00 超期 -> `core-monitor`
  - 20:00 进度 -> `core-monitor`
  - 22:00/22:30/23:00 -> `core-planning`
  - 04:00 -> `core-knowledge`
  - 06:00 -> `core-healthcheck`

## 6) Notion 调用（用宿主 Tool，不要自己造轮子）

- Notion 读写统一走 `core-notion`（notion-cli / 宿主 Notion Tool）
- 避免在 workflow 里引入 Python HTTP 客户端（限流/鉴权/Schema 漂移会反复踩坑）
- OpenClaw 运行环境需注入：`NOTION_API_KEY`（可选：`NOTION_API_KEY_FALLBACK` 用于权限/可见性失败时重试）
- 若你是通过 `notion-cli` 执行读写，建议统一走：`scripts/notion_cli_fallback.sh ...`（自动重试一次）

## 7) 上下文按需加载（强制）

OpenClaw 会把 skill 文档作为上下文的一部分。
为了减少 token 和误用：

- 先读 `workflows/index.md` 再按意图加载单个 workflow
- 需要发消息才加载对应 `resources/templates/<name>.md`
