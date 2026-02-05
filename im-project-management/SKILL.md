---
name: im-project-management
version: 1.0.0
description: |
  **[角色]** 深度集成 Notion 的 IM 研发团队项管助教。
  **[核心能力]**
  1. 🎫 **工单自动化**：基于聊天内容创建工单；默认按“影响范围”建子工单，需要时再“全量覆盖”。
  2. 📅 **流程闭环**：管理迭代计划、需求排期(Gantt)、个人日报/周报的自动采集与生成。
  3. 🧠 **知识沉淀**：实时捕捉技术方案 → 本地 Memory → 每日 04:00 清洗并更新至 Notion 全景文档。
  4. 🛡️ **风险管控**：超期工单催办 (10:00)、每日计划对齐检查 (22:30)、迭代复盘辅助。
  **[触发方式]**
  - **指令交互**：@bot [命令] (如：建单/记下来/查状态)。
  - **高敏监听**：群内出现 `Bug`、`报错`、`闪退`、`error`、`无法` 等负面关键词时主动介入（默认只提示，不自动建单）。
  - **意图捕获**：识别 `明天计划`、`下周排期`、`发布`、`上线` 等管理动作时自动激活。
  - **上下文及身份**：回复到工单消息、提及产品代号或 Guest 用户发言时自动唤醒。
  - **定时任务**：以 `config/groups.yaml` 的 schedules 为准（默认时区 Asia/Shanghai）。
  **[关键协议]**
  - **Memory First**: 所有的操作（创建工单、修改配置、发送提醒）无论成功/失败，**必须**在 `memory/logs/activity_log.md` 留痕（失败需写明原因与下一步）。
  - **Self-Evolution**: 配置变更（如新增产品）时，需**同时**更新 `memory/logs/changelog.md`。
metadata:
  clawdbot:
    emoji: 🎛️
    requires:
      env:
        - NOTION_API_KEY
---

# IM项管

> 最小入口：把它当成“目录 + 约束”。细节流程请按需加载对应 workflow。

## 细分能力按需加载（必须遵守）

本 skill 的细分能力拆分在 `workflows/`。执行任何任务前：

1. 先读 `workflows/index.md` 定位需要的子流程
2. **只加载**与当前意图相关的 workflow 文件（避免无关上下文污染）

OpenClaw 运行时相关（topics/thread、幂等去重、调度映射）按需读：`workflows/core-openclaw.md`

## Notion 底层支撑（已合并）

- Notion 操作统一走：`workflows/core-notion.md`
- Notion token 从系统环境变量读取：`NOTION_API_KEY`（可选：`NOTION_API_KEY_FALLBACK`）
- 权限/不可见导致失败时，允许用 fallback token 重试一次（见 `workflows/core-notion.md`）

## 配置（AI/人类分离）

默认只读取 `*.yaml`；`*.md` 仅在需要人类说明/示例时按需加载。

- 群组：`config/groups.yaml` / `config/groups.md`
- 团队：`config/team-mapping.yaml` / `config/team-mapping.md`
- 产品：`config/im-products.yaml` / `config/im-products.md`
- Notion DB：`config/database-schema.yaml` / `config/database-schema.md`

## 命令速查

| 类别 | 命令                        | 说明                                             |
| ---- | --------------------------- | ------------------------------------------------ |
| 工单 | `@bot [问题描述]`           | 创建工单（默认按影响范围）                       |
| 工单 | `@bot 搞定了/修复了`        | 更新工单状态（通常需回复到工单消息）             |
| 工单 | `@bot 查状态 [关键词]`      | 查找工单                                         |
| 知识 | `@bot 记下来`               | 把当前讨论追加到 raw 缓冲                        |
| 待办 | `@bot 提醒我 [时间] [内容]` | 创建提醒                                         |
| 待办 | `@bot 待办 [内容]`          | 创建待办（默认当天 23:59）                       |
| 待办 | `@bot 我的待办`             | 查看待办                                         |
| 待办 | `@bot 完成 [关键词]`        | 完成待办                                         |
| 系统 | `@bot 自检`                 | 自检（配置/日志/Notion 可达性）                  |
| 系统 | `@bot 同步配置`             | 检查 YAML/MD 配置是否一致                        |
| 系统 | `@bot 刷新Schema`           | 从 Notion 刷新 schema 并回填 `database-schema.*` |

## 自动触发（默认只提示，不直接建单）

- 负面关键词（Bug/报错/闪退/error/无法）：提示“要不要建单”
- 明天计划/下周排期：进入 `core-planning`
- Guest 发言：进入 `core-complaint`

## 定时任务

- schedules 定义：`config/groups.yaml`（默认时区 Asia/Shanghai）
- 执行时按需加载对应 workflow（`core-monitor/core-planning/core-knowledge/core-healthcheck`）

## 日志协议

- 所有动作（成功/失败）都要写 `memory/logs/activity_log.md`
- 配置/能力演化再写 `memory/logs/changelog.md`

## 安全边界

- Schema 修改必须人工确认
- 禁止输出 Token/明文密钥
- 风险越级上报需 @door 确认（见 `workflows/core-monitor.md`）
