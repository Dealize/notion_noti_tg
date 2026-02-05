# 通知消息模板

## 工单变更通知

```
📌 工单更新

数据库：{database_name}
标题：{title}
状态：{old_status} → {new_status}
优先级：{priority}
操作人：{operator}
时间：{time}

🔗 查看详情
{notion_url}
```

## 新任务指派通知

```
📋 新任务指派给你

数据库：{database_name}
标题：{title}
优先级：{priority}
指派人：{assigner}
时间：{time}

🔗 查看详情
{notion_url}
```

## 被@通知

```
💬 你被提及

数据库：{database_name}
标题：{title}
提及你的人：{mentioner}
时间：{time}

🔗 查看详情
{notion_url}
```

## 绑定成功通知

```
✅ 绑定成功！

你的 Notion 账号已关联：
邮箱：{email}
用户名：{notion_username}

你将收到以下通知：
• 指派给你的任务变更
• 你创建的任务变更
• @你的任务变更
```

## 绑定失败通知

```
❌ 绑定失败

未找到邮箱为 {email} 的 Notion 用户。

请确认：
1. 邮箱地址是否正确
2. 该邮箱是否已注册 Notion
3. 是否有权限访问相关工作区
```
