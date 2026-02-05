# 轻量级待办追踪流程 (Lightweight Todo Workflow)

> 适用于：不需要 Notion 建单、不需要排期、纯粹为了不遗忘的临时性事务。

## 1. 流程图示

```mermaid
sequenceDiagram
    participant User
    participant Bot as AI Skill
    participant Memory as memory/logs/todos.json
    participant Activity as memory/logs/activity_log.md
    participant Scheduler as OpenClaw Cron

    %% 创建流程
    User->>Bot: @bot 提醒我 明早9点 发版
    Bot->>Bot: 解析时间 (2024-xx-xx 09:00)
    Bot->>Memory: Append Item (Status: pending)
    Bot->>Activity: Log (Create Todo)
    Bot-->>User: 👌 已记录：明早9点提醒发版

    %% 触发流程
    Scheduler->>Bot: Hourly Trigger
    Bot->>Memory: Scan pending items
    loop For each item due
        Bot->>User: ⏰ [提醒] 发版时间到了
        Bot->>Memory: Update status -> reminded
        Bot->>Activity: Log (Sent Reminder)
    end

    %% 完成流程
    User->>Bot: @bot 已发版
    Bot->>Memory: Search & Update -> completed
    Bot->>Activity: Log (Finish Todo)
    Bot-->>User: ✅ 待办已销项
```

## 2. 数据结构定义

文件路径：`memory/logs/todos.json`

```json
[
  {
    "id": "uuid",
    "content": "待办内容",
    "creator_id": "tg_user_id",
    "creator_name": "Display Name",
    "group_id": "tg_chat_id",
    "created_at": "ISO8601",
    "due_date": "ISO8601 (Optional, default=EOD)",
    "status": "pending | reminded | completed | expired",
    "type": "reminder | todo"
  }
]
```

## 3. 持久化与日志协议 (Persistence & Logging)

此类轻量级任务涉及两层持久化：

### 3.1 状态持久化 (State Persistence)

- **目标**: `memory/logs/todos.json`
- **动作**: 任何增删改查必须实时写回 JSON 文件，严禁只存储在内存变量中。

### 3.2 行为流水日志 (Activity Log)

- **目标**: `memory/logs/activity_log.md`
- **动作**:
  - **创建时**: `| Time | Todo Create | [Content] | Due: ... | @User |`
  - **触发时**: `| Time | Todo Remind | [Content] | Sent to Group | System |`
  - **完成时**: `| Time | Todo Finish | [Content] | Done | @User |`

## 4. 关键规则

1.  **非强制性**：此类任务不进入 Notion，不生成日报工时。
2.  **生命周期**：
    - `reminded` 状态的任务如果 24小时未处理，可自动标记为 `expired` 或忽略。
3.  **时间解析**：
    - 支持自然语言："10分钟后"、"下周一"、"明晚".
    - 缺省时间：若未指定具体时间，`@bot 待办` 默认截止时间为**当天 23:59**。

## 5. 场景案例 (Cases)

### 案例 A：临时的发版提醒 (Create Reminder)

**用户请求**：

> “@bot 提醒我 明天上午10点 还有个热更要发”

**AI 执行**：

1. **解析**：Due="Tomorrow 10:00" Content="热更要发"。
2. **记录**：写入 `todos.json` (Status: pending)。
3. **回复**：
   “👌 已设置提醒：明天 10:00 [热更要发]”
4. **日志**：Log Todo Create.

### 案例 B：任务完成 (Complete Todo)

**场景**：
第二天 10:00 机器人已发送提醒。用户处理完后：

> “@bot 热更完了”

**AI 执行**：

1. **匹配**：关键词 "热更" 匹配到 Pending/Reminded 状态的任务。
2. **更新**：`todos.json` status -> completed。
3. **回复**：
   “✅ 收到，已将 [热更要发] 标记为完成。”
4. **日志**：Log Todo Finish.
