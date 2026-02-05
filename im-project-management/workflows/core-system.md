# 系统与演化 (System & Evolution)

## 一、配置同步机制 (Config Sync)

### 1.1 双文件同步原则

配置采用 **YAML + MD 双文件** 策略：
- `*.yaml` - AI 读取（结构化、精简）
- `*.md` - 人类阅读（详细说明）

**任何配置变更必须同时更新两个文件**。

### 1.2 触发方式

| 命令 | 说明 |
|------|------|
| `@bot 同步配置` | 手动触发全量同步检查 |
| `@bot 同步 [配置名]` | 同步指定配置（如 `@bot 同步 团队`） |
| 自动触发 | 配置变更后自动执行 |

### 1.3 配置文件对照

| 配置项 | YAML 文件 | MD 文件 |
|--------|-----------|---------|
| 团队人员 | `config/team-mapping.yaml` | `config/team-mapping.md` |
| 群组配置 | `config/groups.yaml` | `config/groups.md` |
| 产品清单 | `config/im-products.yaml` | `config/im-products.md` |
| 数据库架构 | `config/database-schema.yaml` | `config/database-schema.md` |

### 1.4 同步流程

```
1. 接收变更请求
   ├─ 用户指令（如 "@bot 新增产品 XX"）
   └─ 手动同步（如 "@bot 同步配置"）

2. 确定目标配置
   └─ 识别涉及的配置文件对

3. 执行双文件更新
   ├─ 更新 YAML 文件（结构化数据）
   └─ 更新 MD 文件（人类可读表格）

4. 记录日志
   ├─ activity_log.md - 操作记录
   └─ changelog.md - 变更历史

5. 回复确认
   └─ 告知用户已同步的文件
```

### 1.5 同步检查（手动触发）

执行 `@bot 同步配置` 时：

1. **读取所有 YAML 文件**
2. **对比 MD 文件内容**
3. **报告差异**：
   - 若一致：`✅ 所有配置已同步`
   - 若不一致：列出差异项，询问是否修复

### 1.6 Schema 刷新（Notion -> 配置回填）

`database-schema.*` 里用于自动化写入/关联的 Property ID 会随 Notion 侧变更而漂移。
当发现 `database-schema.yaml` 中存在 `id: null`（或 `database-schema.md` 中出现 `-`）时，应先刷新 schema 再启用自动化。

| 命令 | 说明 |
|------|------|
| `@bot 刷新Schema` | 拉取所有数据库最新 schema 并回填 `config/database-schema.yaml` + `config/database-schema.md` |

刷新流程（建议）：

1. **从 Notion 拉取 schema**：对 `config/database-schema.yaml` 中的每个 `databases[*].id` 执行：
   - `scripts/notion_cli_fallback.sh db get <database_id>`（推荐：自动切换备用 token）
   - 或宿主 Notion 工具等价调用（若失败且疑似权限/不可见，则用 fallback token 重试一次）
2. **回填 Property ID**：
   - 以“属性名”为主键匹配（如 `状态/日期范围/关联Bug`）。
   - 将匹配到的 Property ID 回写到 `config/database-schema.yaml`。
   - 同步更新 `config/database-schema.md` 的 Property ID 列（从 `-` 回填为真实值）。
3. **记录日志**：
   - `memory/logs/activity_log.md`：记录一次 Schema Refresh（包含成功/失败的数据库列表）。
   - `memory/logs/changelog.md`：记录一次 Config 变更（Target: database-schema）。

---

## 二、全数据库关联图谱 (Unified Data Flow)

为了打破数据孤岛，通过 **Relation 字段** 将全流程打通：

```mermaid
graph TD
    subgraph "输入层 (Input)"
        CS["客诉问题收集 Page"]
        TG["TG 群聊反馈"]
    end

    subgraph "规划层 (Planning)"
        IP["🚀 迭代计划 DB"]
        GP["需求计划 Gantt"]
        NH["🔔 辅助话题 ID:49995 (创建/催办)"]
    end

    subgraph "执行层 (Execution)"
        MW["基准包主工单"]
        SW["IM 子工单"]
        DW["📅 个人汇报与计划 (总结出口)"]
        FP["备案进度"]
    end

    TG --"场景 2: 动态询问"--> IP
    CS --"关联/转化"--> MW
    IP --"场景 1: 锚定/拉取"--> MW
    GP --"排期关联"--> MW
    MW --"创建通知"--> NH
    MW --"父子任务"--> SW
    DW --"场景 3: 强校验关联"--> IP
    DW --"提炼今日进展"--> MW
    DW --"执行关联"--> FP
```

### 关联带来的优化：

1.  **自动进度汇报**：修改一个子工单状态，主工单进度条自动更新，进而带动「迭代计划」的百分比更新。
2.  **溯源分析**：从一个 Bug 可以直接追溯到它是哪个客诉引起的，或者是哪个需求排期的一部分。
3.  **开发闭环**：每日计划不再是孤立的文字，点击关联字段可直接跳转到对应的工单或备案任务。

---

## 三、系统演化与变更管理 (System Evolution)

### 3.1 变更处理流程

1. **检测变更**：当用户下达配置修改指令（如"新增一个聊天 AA"），或 AI 识别到现有配置不匹配时。
2. **执行双文件修改**：
   - 更新 YAML 文件（结构化数据）
   - 更新 MD 文件（人类可读表格）
3. **日志记录**：
   - 格式化变更条目。
   - 追加写入 `memory/logs/changelog.md`。
4. **运营日志**：
   - 记录具体操作至 `memory/logs/activity_log.md`。

---

## 四、场景案例 (Cases)

### 案例 A：新增产品（双文件同步）

**用户请求**：

> "@bot 新增一个 IM 产品 'BB'，负责人是 @tom"

**AI 执行**：

1. **更新 YAML 文件** (`config/im-products.yaml`)：
   ```yaml
   - code: BB
     color: default
     owner: tom
     dev_ios: null
     dev_android: null
   ```

2. **更新 MD 文件** (`config/im-products.md`)：
   - 在表格中追加：`| BB | default | tom | - | |`

3. **记录日志**：
   - activity_log: `| 14:00 | Config Sync | im-products | Added 'BB' | @user |`
   - changelog: `| 2024-02-02 | Config | im-products.yaml + .md | Add product BB | User |`

4. **回复用户**：
   ```
   ✅ 已添加产品 BB (负责人: @tom)

   已同步文件：
   - config/im-products.yaml
   - config/im-products.md
   ```

### 案例 B：新增团队成员

**用户请求**：

> "@bot 新增成员 alex，TG: @alex123，ID: 123456，职位: 前端"

**AI 执行**：

1. **更新 YAML** (`config/team-mapping.yaml`)：
   ```yaml
   - tg_nickname: alex
     tg_username: "@alex123"
     tg_id: 123456
     role: 前端
   ```

2. **更新 MD** (`config/team-mapping.md`)：
   - 在表格中追加新行

3. **记录日志并回复**

### 案例 C：手动同步检查

**用户请求**：

> "@bot 同步配置"

**AI 执行**：

1. **读取所有配置对**
2. **对比 YAML 与 MD 内容**
3. **输出报告**：
   ```
   📋 配置同步检查结果

   ✅ team-mapping: 已同步
   ✅ groups: 已同步
   ⚠️ im-products: 发现差异
      - YAML 有 14 个产品
      - MD 有 13 个产品
      - 缺失: BB

   是否修复差异？回复「修复」执行同步。
   ```

### 案例 D：数据库架构调整

**场景**：
用户要求在工单数据库新增一个 `Risk Level` 字段。

**AI 执行**：

1. **更新 YAML** (`config/database-schema.yaml`)
2. **更新 MD** (`config/database-schema.md`)
3. **回复**：
   ```
   ✅ 数据库 Schema 已更新

   已同步文件：
   - config/database-schema.yaml
   - config/database-schema.md

   ⚠️ 请在 Notion 侧同步添加此 Property
   ```
