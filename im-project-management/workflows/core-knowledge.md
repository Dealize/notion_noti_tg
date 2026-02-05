# 知识沉淀工作流 (Knowledge Automation)

> 本流程旨在将散落在聊天记录中的技术方案、产品定义与业务逻辑，自动结构化并沉淀到 Notion 全景文档中。

---

## 一、核心链路

```mermaid
flowchart LR
    Msg[TG聊天记录] -->|识别:知识/方案| Buffer[本地记忆 Buffer]
    Buffer -->|每日定时:维度分片| Slice[结构化分片]
    Slice -->|RAG/LLM 融合| Notion[Notion 全景文档]
    Notion -->|Logs| Memory[Activity/Changelog]
```

## 二、采集阶段 (Capture)

### 2.1 触发条件

- **被动触发**：当群聊中出现长文本的技术讨论、产品逻辑确认、API 定义时。
- **主动标记**：用户回复某条消息 `@bot 记下来` 或 `@bot 沉淀到文档`。

### 2.2 存储路径

- **位置**：`./memory/snapshots/{YYYY-MM-DD}_raw.md`
- **格式**：

  ```markdown
  ## {HH:mm:ss} [Topic/Tags]

  **来源**: {User Name} in {Group Name}
  **原文**: {Message Context}
  **AI 提炼**: {Summary of the knowledge point}
  ```

---

## 三、每日清洗与分片 (Refine & Slice)

### 3.1 触发时间

- **每日 04:00** (低峰期；与其它定时任务错峰)

### 3.2 分片维度 (Dimensions)

AI 需将当天的 `raw.md` 内容按以下两个维度进行重组：

1.  **产品维度 (Product Scope)**
    - 通用/基准包 (Base)
    - 知音 (Zhiyin)
    - 闲云 (Xianyun)
    - ... (参见 `im-products.md`)

2.  **功能模块 (Feature Module)**
    - 登录注册 (Auth)
    - 单聊/群聊 (Messaging)
    - 红包/支付 (Wallet)
    - 朋友圈 (Moments)
    - ...

### 3.3 逻辑处理

- **去重**：合并同一主题的多次讨论。
- **冲突消解**：若当日讨论推翻了旧结论，标记为 **[UPDATE]**。
- **关联引用**：保留原始对话的 Message Link (如有)。

---

## 四、持久化到 Notion (Archive)

### 4.1 目标文档

- **IM产品全景文档** (`2fa03d20-56ed-80f7-9f36-d6ae5164e294`)

### 4.2 写入策略

AI 根据分片后的内容，执行以下 update 操作：

#### 策略 A：新增子功能页 (New Feature Page)

- **场景**：讨论的是一个全新的功能模块（如“群红包接龙”）。
- **动作**：在全景文档下创建一个新的 sub-page。

#### 策略 B：更新功能描述 (Update Description)

- **场景**：对现有功能的逻辑补充、边界条件明确。
- **动作**：检索全景文档下的对应 headers/blocks，追加或修正内容。
- **格式**：
  > 📅 **2024-02-02 更新**:
  > 根据 @Storm 的建议，红包预下单接口新增 `currency` 字段...

---

## 五、持久化日志 (Logging & Persistence)

每一个知识沉淀周期不仅要更新文档，还必须更新系统记忆。

### 5.1 运营日志 (Activity Log)

- **触发时机**：每次成功将内容写入 Notion 后。
- **写入目标**：`memory/logs/activity_log.md`
- **格式**：`| Time | Knowledge Refine | [Product] | Updated [Feature] section | System |`

### 5.2 演化日志 (Changelog)

- **触发时机**：当创建了**全新**的产品分支或功能子页面时（代表知识架构发生了进化）。
- **写入目标**：`memory/logs/changelog.md`
- **格式**：`| Date | Knowledge | [Page Title] | Created new doc section | AI |`

---

## 六、脚本实现参考

`skills/im-project-management/scripts/process_daily_memory.py` (参考实现；Notion 写入应走 `workflows/core-notion.md` 所述的 notion-cli/宿主 Notion 工具):

```python
def process_memory():
    raw_file = f"memory/snapshots/{today}_raw.md"
    if not exist(raw_file): return

    content = read(raw_file)
    # Step 1: Slice by dimensionality
    slices = llm_analyze(content, dimensions=["Product", "Feature"])

    # Step 2: Push to Notion (via notion-cli / host Notion tool; do not call HTTP API directly)
    for slice in slices:
        if slice.is_new_feature:
            # notion-cli page create --parent <page_id> --title "..."
            log_changelog(slice.title, "Created new doc section") # New: Log evolution
        else:
            # notion-cli block append <page_id> --markdown "..."

    # New: Log activity
    log_activity("Knowledge Refine", f"Processed {len(slices)} items")

    # Step 3: Archive
    move_to_archive(raw_file)  # e.g. memory/snapshots/archive/
```

---

## 七、场景案例 (Cases)

### 案例 A：被动式方案沉淀 (Passive Capture)

**场景**：
研发 @bob 在群里详细解释了“IM长连接心跳算法 (V2)”：“我们调整了心跳包策略，从 30s 改为 60s，并在 3 次超时后触发重连...”

**AI 执行**：

1. **识别**：Token 长度 > 50 且包含关键技术术语。
2. **记录**：追加到 `memory/snapshots/2024-xx-xx_raw.md`。
   `## 10:30 [Net/Heartbeat] ...`
3. **清洗 (04:00 Cron)**：
   - 提取知识点：心跳间隔变更、重连机制。
   - 目标：Notion -> `网络通信` -> `心跳机制` 章节。
   - 动作：Append block。
4. **日志**：Log Knowledge Refine event.

### 案例 B：主动式文档标记 (Active Command)

**场景**：
产品 @alice 发了多条消息描述“朋友圈屏蔽规则”，然后回复最后一条消息：`@bot 记下来，这是新版的屏蔽策略`。

**AI 执行**：

1. **回溯**：读取该 Reply 所指向的消息上下文（往前追溯 5 条）。
2. **提炼**：生成“朋友圈屏蔽新规”摘要。
3. **记录**：
   - 本地 Buffer 立即保存。
4. **回复**：
   `📝 已记录到知识库缓冲区 (Topic: 朋友圈屏蔽策略)。今晚将同步至全景文档。`
