# 客诉处理 (Complaint)

## 一、客诉整理流程

1. **监听**：实时监听客诉群消息。
2. **去噪**：过滤闲聊，提取具体 Bug 或需求建议。
3. **沉淀**：自动在 `客诉问题收集` 页面创建一条记录，包含：
   - 原始消息引用
   - 核心问题摘要
   - 涉及的 IM 代号
4. **转化**：如果 24 小时内重复出现 ≥3 次，自动 @产品 提示转化为工单。
5. **日志**：收集到的反馈写入 `memory/logs/activity_log.md` (Type: Complaint Capture)。

> Notion 写入方式：统一走 `workflows/core-notion.md`（notion-cli / 宿主 Notion Tool），不要在本流程里直接调用 Notion HTTP API。

---

## 二、场景案例 (Cases)

### 案例 A：访客反馈自动录入 (Guest Capture)

**场景**：
在 `IM-反馈群` 中，Guest 用户 (id: 123456) 发言：“红包有时候点不开，转圈圈。”

**AI 执行**：

1. **识别身份**：监测到 User 权限为 Guest。
2. **提取意图**：功能异常 (红包/性能)。
3. **Notion 写入**：
   - 目标：`客诉问题收集` 数据库
   - 标题：[Guest-123] 红包加载卡顿
   - 内容：原文 "红包有时候点不开，转圈圈。"
4. **回复**：
   ```text
   🤖 已收到您的反馈 (ID: G-123)
   我们会尽快安排排查，感谢反馈。
   ```
5. **Memory**：Log Complaint Capture.

### 案例 B：高频客诉升级 (Escalation)

**场景**：
过去 2 小时内，第 3 位用户反馈“验证码收不到”。

**AI 执行**：

1. **频次检测**：Key="验证码" Count=3 TimeWindow=2h。
2. **主动转化**：无需等待人工，直接推送建议。
3. **推送**：

   ```text
   🚨 **高频客诉预警**
   关于 "验证码" 的反馈已达 3 次。

   来源：
   - Guest A (10:00)
   - User B (11:20)
   - Guest C (11:55)

   @product_lead 建议立即转化为 P0 级 Bug 工单进行排查。
   (回复 "建单" 立即执行)
   ```

4. **Memory**：Log Complaint Escalation.
