# 工单状态更新

> 状态变更时回复

```
✅ 工单状态已更新

📌 {{ticket_id}}: {{ticket_title}}
   {{old_status}} → {{new_status}}

{{#if all_subs_complete}}
🎉 所有子工单已完成！
@{{product_owner}} 请确认是否关闭主工单。
{{/if}}
```
