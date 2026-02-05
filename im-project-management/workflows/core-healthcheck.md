# Healthcheck 自检流程

> 用于验证 IM项管 Skill 各组件是否正常工作。

## 一、触发方式

- **手动触发**：`@bot 自检` 或 `@bot healthcheck`
- **定时触发**：每日 06:00 自动执行（可选）

## 二、检查项清单

### 2.1 配置文件完整性

| 检查项 | 路径 | 验证规则 |
|--------|------|----------|
| 团队映射 | `config/team-mapping.md` | 文件存在且包含表格 |
| 群组配置 | `config/groups.md` | 文件存在且包含群组 ID |
| 产品列表 | `config/im-products.md` | 文件存在且包含产品定义 |
| 数据库架构 | `config/database-schema.md` | 文件存在且包含数据库 ID |

### 2.2 Memory 目录结构

| 检查项 | 路径 | 验证规则 |
|--------|------|----------|
| 活动日志 | `memory/logs/activity_log.md` | 文件存在 |
| 变更日志 | `memory/logs/changelog.md` | 文件存在 |
| 待办存储 | `memory/logs/todos.json` | 文件存在且为有效 JSON |
| 离线队列 | `memory/logs/offline_queue.json` | 文件存在且为有效 JSON |
| 暂存工单 | `memory/logs/pending_tickets.json` | 文件存在且为有效 JSON |
| 去重状态 | `memory/logs/dedup.json` | 文件存在且为有效 JSON |
| 快照目录 | `memory/snapshots/` | 目录存在 |

### 2.3 Notion 连接性

| 检查项 | 验证方式 | 预期结果 |
|--------|----------|----------|
| API 可达 | `scripts/notion_cli_fallback.sh db get <database_id>`（或宿主 Notion Tool 等价调用） | 命令成功返回 |
| 权限验证 | 对 IM重构Bug工单执行一次读（可选：创建测试行需人工确认） | 有读权限；写权限按需验证 |
| 数据库 ID 有效 | 验证 database-schema.md 中的 ID 均可 `db get` | 全部可访问 |
| Schema 完整性（弱校验） | 检查 `database-schema.yaml` 中 Property ID 是否存在 `null` | 存在则告警（不阻断） |

> 本地快速检查脚本（不写 token、不输出 token）：
>
> - `scripts/check_notion_access.py`（读取 env 的 `NOTION_API_KEY`，逐个 `retrieve` 本 skill 配置里的 database/page id）

### 2.4 Telegram 连接性

| 检查项 | 验证方式 | 预期结果 |
|--------|----------|----------|
| Bot Token 有效 | getMe API | 返回 bot 信息 |
| 群组可达 | 向测试群发送消息 | 发送成功 |

## 三、执行流程

```
1. 读取所有配置文件
   ├─ 检查文件是否存在
   ├─ 检查格式是否正确
   └─ 提取关键 ID（数据库 ID、群组 ID）

2. 验证 Memory 结构
   ├─ 检查 logs/ 目录
   ├─ 检查 snapshots/ 目录
   └─ 验证 todos.json 格式

3. 测试 Notion 连接
   ├─ 尝试读取每个数据库
   └─ 记录权限状态

4. 测试 Telegram 连接
   ├─ 验证 Bot Token
   └─ 检查群组访问权限

5. 生成报告
   ├─ 汇总所有检查结果
   ├─ 标记失败项
   └─ 输出到群组或日志
```

## 四、输出格式

### 4.1 成功报告

```
[IM项管 Healthcheck] 自检完成 ✓

配置文件: 4/4 ✓
Memory结构: 4/4 ✓
Notion连接: 3/3 ✓
Telegram连接: 2/2 ✓

状态: 全部正常
```

### 4.2 异常报告

```
[IM项管 Healthcheck] 自检发现问题 ⚠

配置文件: 3/4
  ✗ config/team-mapping.md: 文件不存在

Memory结构: 4/4 ✓
Notion连接: 2/3
  ✗ IM重构Bug工单: 无访问权限

Telegram连接: 2/2 ✓

建议操作:
1. 检查 config/team-mapping.md 是否被误删
2. 在 Notion 中重新授权 IM重构Bug工单 数据库
```

## 五、日志记录

执行完成后，在 `memory/logs/activity_log.md` 追加：

| 时间 | 动作 | 目标 | 详情 | 用户 |
|------|------|------|------|------|
| {timestamp} | healthcheck | system | 自检完成: {pass}/{total} 通过 | system |
