# 消息模板索引

> 模板已拆分为独立文件，AI 按需读取以节省上下文

## 模板清单

| 场景 | 文件 | 触发时机 |
|------|------|----------|
| 工单创建 | `templates/ticket-created.md` | 创建工单后 |
| 工单更新 | `templates/ticket-updated.md` | 状态变更时 |
| 超期提醒 | `templates/overdue-reminder.md` | 每日 10:00 |
| 计划催办 | `templates/plan-reminder.md` | 每日 22:00 |
| 漏报名单 | `templates/missing-report.md` | 每日 22:30 |
| 汇报反馈 | `templates/report-feedback.md` | 收到计划时 |
| 周报反馈 | `templates/weekly-feedback.md` | 周五汇报时 |
| 待办提醒 | `templates/todo-reminder.md` | 待办到期时 |
| 客诉记录 | `templates/complaint-recorded.md` | 客诉群记录后 |
| 迭代复盘 | `templates/iteration-retrospective.md` | 迭代结束时 |

## 使用方式

AI 根据当前任务场景，仅读取对应的模板文件：

```
# 示例：发送超期提醒时
读取 resources/templates/overdue-reminder.md
```
