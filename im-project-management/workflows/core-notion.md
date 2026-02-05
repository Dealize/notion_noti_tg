# Notion 底层支撑 (Notion Foundation)

> 本文件来自原 `skills/notion-skill/` 的合并与本地化：IM项管的所有 Notion 读写都必须走这一层（notion-cli / 宿主 Notion 工具），不要在 IM项管里用 Python 直接调 Notion HTTP API。

## 0. 前置要求

- 环境变量：`NOTION_API_KEY`（Notion Integration Token）
- 可选环境变量：`NOTION_API_KEY_FALLBACK`（备用 Token：当某个 DB/Page 用主 token 读不到/没权限时重试）
- 集成需要被 share 到目标数据库/页面，否则 API 不可见
- 可选：`NOTION_PROFILE`（多 profile 场景）

本 skill **不从仓库文件读取明文 token**；token 只从系统环境变量获取。
如遇到 OpenClaw 宿主没有注入 env 的情况，请在运行 openclawd 的服务环境里显式设置这些 env。

## 1. 推荐执行方式

本技能默认采用“声明式 + CLI 执行”模式：

- **推荐**：`notion-cli ...`（由宿主/工具层实际执行 API 调用）
- **允许**：由宿主框架提供的 Notion Tool（效果等价于 notion-cli）
- **禁止**：在 IM项管流程里自己用 Python/requests 直连 Notion API（会引入 Token/限流/重试/Schema 漂移等问题）

当你需要“自动切换备用 token”时，优先使用包装脚本运行 notion-cli：

```bash
scripts/notion_cli_fallback.sh <notion-cli args...>
```

## 1.1 双 Token 自动切换（权限/可见性问题）

当读取某个数据库/页面失败，且错误是“权限/不可见”类问题时，允许自动切换到备用 token 重试一次：

- primary: `NOTION_API_KEY`
- fallback: `NOTION_API_KEY_FALLBACK`

建议只在这些错误码触发 fallback（避免把限流/网络错误误判为权限问题）：

- `unauthorized` / `restricted_resource`
- `object_not_found`（Notion 未授权时经常表现为 404）

若你在命令行侧使用 `notion-cli`，可用本 skill 提供的包装脚本实现一次性重试：

```bash
scripts/notion_cli_fallback.sh db get <database_id>
```

## 2. 页面 (Pages)

读取页面：

```bash
notion-cli page get <page_id>
```

追加内容（优先追加，避免重写）：

```bash
notion-cli block append <page_id> --markdown "..."
```

创建页面：

```bash
notion-cli page create --parent <page_id> --title "..."
```

## 3. 数据库 (Databases)

读取 schema（用于刷新本地 `database-schema.*`）：

```bash
notion-cli db get <database_id>
```

查询（建议少量字段 + 分页，避免限流）：

```bash
notion-cli db query <database_id> --filter <json> --sort <json>
```

创建一条记录（向 database create page）：

```bash
notion-cli page create --database <database_id> --props <json>
```

更新记录：

```bash
notion-cli page update <page_id> --props <json>
```

## 4. IM项管的数据库入口

数据库 ID 统一来源：

- `config/database-schema.yaml`（AI 读取）
- `config/database-schema.md`（人类阅读）

注意：如果 `database-schema.yaml` 中存在 `id: null` 或 `database-schema.md` 中出现 `-`，代表 property id 未回填，必须先执行“Schema 刷新”。

## 5. Schema 刷新（回填 Property ID）

目标：让 `config/database-schema.yaml` 内的 property id 变成可用值，避免“字段名变了 / id 漂移”导致写入失败。

1. 对每个 database 执行：

```bash
notion-cli db get <database_id>
```

2. 从返回的 `properties` 映射中提取所需字段的真实 property id，回填：
   - `config/database-schema.yaml`
   - `config/database-schema.md`
3. 记录日志：
   - `memory/logs/activity_log.md`：Schema Refresh（成功/失败列表）
   - `memory/logs/changelog.md`：Config 变更（Target: database-schema）

## 6. 安全与稳定性

- Notion 有限流（429），操作要批处理、要重试、要退避
- **只做追加/更新**，避免 destructive 操作
- Schema 修改必须人工确认（禁止技能自行改数据库字段）
