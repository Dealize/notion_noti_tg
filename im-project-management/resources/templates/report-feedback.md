# 个人工作汇报反馈模板

> 当成员在汇报群发送计划时使用此模板回复

```
✅ 已收到 @{{name}} 的计划

📅 今日进展汇总 (Notion 自动提炼)：
{{#if today_completed}}
{{#each today_completed}}
- [已完成] {{title}} ({{project}})
{{/each}}
{{/if}}
{{#if today_progress}}
{{#each today_progress}}
- [进行中] {{title}} ({{project}})
{{/each}}
{{/if}}
{{#unless today_completed}}
{{#unless today_progress}}
- 今日无工单状态更新
{{/unless}}
{{/unless}}

📝 明日计划校验：
{{#each plan_items}}
- {{description}} ({{validation_status}})
{{/each}}
{{#if alignment_issue}}

⚠️ **PM 提醒**：检测到连续计划偏离当前迭代目标，建议优先处理 [{{current_iteration}}] 核心需求。
{{/if}}

{{#if is_friday}}
📊 本周个人小结：
- 本周完成工单: {{week_fixed_count}} 个
- 待处理积压: {{backlog_count}} 个
{{/if}}
```

## 变量说明

| 变量 | 说明 |
|------|------|
| `today_completed` | 今日状态变更为"已完成"或"验收完成"的工单 |
| `today_progress` | 今日有过编辑记录且处于"进行中"的工单 |
| `validation_status` | 校验结果：✅ 已关联迭代 / ⚠️ 计划外，请确认 |
| `is_friday` | 判定是否为周五，决定是否输出周汇总 |
