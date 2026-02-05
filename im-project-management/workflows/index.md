# IM项管 Workflows Index (按需加载)

本 skill 的细分能力拆成多个 workflow 文件。**执行任何具体任务前，只加载与当前意图相关的最小集合**，避免无关上下文污染与 token 浪费。

## 入口与约束

- Skill 入口：`../SKILL.md`
- Notion 底层支撑（必须）：`core-notion.md`
- OpenClaw 运行时调优（按需）：`core-openclaw.md`

## 何时加载哪个 workflow

- 工单创建/更新/结单：`core-ticket.md`
- 计划采集/迭代联动：`core-planning.md`
- 超期/停滞监控与风险提醒：`core-monitor.md`
- 客诉采集与升级：`core-complaint.md`
- 知识沉淀（raw -> 清洗 -> Notion）：`core-knowledge.md`
- 轻量待办：`core-todo.md`
- 配置同步与 Schema 刷新：`core-system.md`
- 自检：`core-healthcheck.md`
- 错误处理与降级：`core-error-handling.md`
- OpenClaw 运行时/幂等/调度/Topics：`core-openclaw.md`

## 模板

模板索引：`../resources/templates.md`（只在需要发对应类型消息时加载单个模板文件）
