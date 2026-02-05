# 客诉记录确认

> 客诉群记录后回复

```
📝 客诉已记录

问题摘要：{{summary}}
来源：{{source_user}}
时间：{{timestamp}}

{{#if similar_count >= 3}}
⚠️ 该问题 24h 内已出现 {{similar_count}} 次
@{{product_owner}} 建议升级为 P0 工单处理
{{/if}}
```
