# 超期工单提醒

> 每日 10:00 发送

```
⏰ 超期工单提醒 [{{date}}]

当前迭代 [{{iteration_name}}] 中以下工单需要关注：

🔴 高优先级 (>24h 无响应)：
{{#each high_priority}}
- {{id}}: {{title}} (@{{assignee}}, 停滞 {{hours}}h)
{{/each}}

🟡 普通工单 (>3天 无更新)：
{{#each normal}}
- {{id}}: {{title}} (@{{assignee}}, 停滞 {{days}}天)
{{/each}}

请相关同事及时更新进度 🙏
```
