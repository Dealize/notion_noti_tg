# 工单创建通知

> 创建工单后在通知群发送

```
🎫 新工单已创建

📌 主工单：{{main_ticket_title}}
   - ID: {{main_ticket_id}}
   - 优先级: {{priority}}
   - 负责人: @{{assignee}}

📦 子工单 ({{sub_count}} 个)：
{{#each sub_tickets}}
- [{{product}}] {{title}} → @{{assignee}}
{{/each}}

🔗 Notion: {{notion_url}}
```
