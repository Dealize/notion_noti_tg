# Notion 数据库完整结构

> 最后更新: 2026-02-05
>
> AI 读取请使用 `database-schema.yaml`
>
> 说明：部分 Relation/Status 属性的 Property ID 可能尚未补齐（显示为 `-`）。
> 这种情况下应先执行"Schema 刷新/同步"流程，从 Notion 拉取最新 schema 后回填，再启用自动关联写入。

## 数据库清单

| #   | 名称              | Database ID                            | 用途                 |
| --- | ----------------- | -------------------------------------- | -------------------- |
| 1   | 🏆 IM重构 Bug工单 | `821305f1-139f-4220-b92f-b2c463e43c86` | IM 重构 Bug 快速追踪 |
| 2   | 📋 BugList        | `2d903d20-56ed-8172-9fea-f62cc63fb5ad` | 完整 Bug 管理        |
| 3   | 📝 需求池         | `2c403d20-56ed-808b-9acf-f06ae58ffb94` | 需求管理             |
| 4   | 💻 需求计划       | `25a03d20-56ed-8084-bb2c-d63d46820572` | 甘特图排期           |
| 5   | 📅 每日工作计划   | `2fa03d20-56ed-801c-b781-d02a44befbf5` | 个人工作计划追踪     |
| 6   | 🚀 迭代计划       | `2fa03d20-56ed-803d-b03a-e3de3cde9770` | 版本迭代管理         |
| 7   | 🌏 IM产品全景文档 | `2fa03d20-56ed-80f7-9f36-d6ae5164e294` | 知识沉淀与全景文档   |

---

## 1. IM重构 Bug工单

**Database ID**: `821305f1-139f-4220-b92f-b2c463e43c86`
**图标**: 🏆
**用途**: IM 重构相关的 Bug 快速追踪

### 属性列表

| 字段名       | Property ID  | 类型             | 选项                     |
| ------------ | ------------ | ---------------- | ------------------------ |
| 标题         | `title`      | title            | -                        |
| 任务状态     | `e%3Ert`     | status           | 见下方                   |
| 优先级       | `a%5BLr`     | select           | P0(红) / P1(黄) / P2(蓝) |
| 人员         | `V%7CQs`     | people           | -                        |
| 聊天项目     | `xlNA`       | select           | IM 代号单选              |
| 创建者       | `%3A%7B%3Cu` | created_by       | 自动                     |
| 创建时间     | `ZjFV`       | created_time     | 自动                     |
| 上次编辑者   | `p%3CsW`     | last_edited_by   | 自动                     |
| 上次编辑时间 | `xXaT`       | last_edited_time | 自动                     |

### 任务状态选项

| 状态组      | 状态名     | 颜色   |
| ----------- | ---------- | ------ |
| To-do       | 未开始     | gray   |
| To-do       | 开发中     | brown  |
| In progress | 修复中     | yellow |
| In progress | 提交测试   | orange |
| In progress | 测试不通过 | pink   |
| Complete    | 验收完成   | green  |
| Complete    | 废弃       | purple |

---

## 2. BugList

**Database ID**: `2d903d20-56ed-8172-9fea-f62cc63fb5ad`
**用途**: 完整的 Bug 管理，支持聊天项目分类

### 属性列表

| 字段名       | Property ID                            | 类型             | 选项/说明                             |
| ------------ | -------------------------------------- | ---------------- | ------------------------------------- |
| 简述         | `title`                                | title            | Bug 标题                              |
| 需求状态     | `8daa4057-9d86-443d-90dd-4ddb73c4dc53` | status           | 见下方                                |
| 开发优先级   | `5ae08972-4298-4516-bb7f-53848bc1c3ed` | select           | 0(红) / 1(红) / 2(紫) / 3(灰) / 4(橙) |
| 指派         | `KhmQ`                                 | people           | 负责人                                |
| 聊天项目     | `v%3EKe`                               | select           | **单选: 知音 / 闲云 / 量讯** 等       |
| 用户端系统   | `notion%3A%2F%2Ftasks%2Ftags_property` | multi_select     | iOS / Android / Web 等                |
| 任务同步状态 | `brgo`                                 | multi_select     | 基准包完成(绿) / 客诉包完成(蓝)       |
| 预估完成时间 | `F%3C~g`                               | date             | 截止日期                              |
| 开始时间     | `z%7Bj%5D`                             | date             | 开始时间                              |
| 上级任务     | `%3Bhu%5B`                             | relation         | 父任务关联                            |
| 子级任务     | `h%5BFY`                               | relation         | 子任务关联                            |
| 需求池       | `Fa%3E_`                               | relation         | 关联「需求池」                        |
| 迭代计划     | `%60a%3CG`                             | relation         | 关联「迭代计划」                      |
| 创建         | `to%3F%5C`                             | created_by       | 创建者                                |
| 更新         | `z%5B%3Bn`                             | last_edited_by   | 最后编辑者                            |
| 更新时间     | `%5Cdq%5B`                             | last_edited_time | 最后更新时间                          |

### 需求状态选项

| 状态组      | 状态名     | 颜色    |
| ----------- | ---------- | ------- |
| To-do       | 测了没通过 | gray    |
| To-do       | 提交BUG    | pink    |
| To-do       | 未开始     | default |
| To-do       | 安排开发   | blue    |
| In progress | 待修改     | brown   |
| In progress | 产品设计   | blue    |
| In progress | 开发中     | red     |
| In progress | 提交测试   | yellow  |
| Complete    | 已验证     | green   |
| Complete    | 放弃       | pink    |
| Complete    | 归档       | default |

---

## 3. 需求池

**Database ID**: `2c403d20-56ed-808b-9acf-f06ae58ffb94`
**用途**: 需求管理与追踪

### 属性列表

| 字段名       | Property ID                            | 类型             | 选项/说明               |
| ------------ | -------------------------------------- | ---------------- | ----------------------- |
| 简述         | `title`                                | title            | 需求标题                |
| 需求状态     | `8daa4057-9d86-443d-90dd-4ddb73c4dc53` | status           | 见下方                  |
| 开发优先级   | `5ae08972-4298-4516-bb7f-53848bc1c3ed` | select           | 0 / 1 / 2 / 3 / 4       |
| 指派         | `KhmQ`                                 | people           | 负责人                  |
| 聊天项目     | `v%3EKe`                               | multi_select     | IM 代号多选列表         |
| 用户端系统   | `notion%3A%2F%2Ftasks%2Ftags_property` | multi_select     | iOS / Android / Web 等  |
| 任务同步状态 | `brgo`                                 | multi_select     | 基准包完成 / 客诉包完成 |
| 预估完成时间 | `F%3C~g`                               | date             | 截止日期                |
| 开始时间     | `z%7Bj%5D`                             | date             | 开始时间                |
| 上级任务     | `%3Bhu%5B`                             | relation         | 父任务关联              |
| 子级任务     | `h%5BFY`                               | relation         | 子任务关联              |
| 关联bug      | `y%5E%3Bp`                             | relation         | 关联「BugList」         |
| 迭代计划     | `iSNt`                                 | relation         | 关联「迭代计划」        |
| 每日工作计划 | `%5Cq%5Es`                             | relation         | 关联「每日工作计划」    |
| 创建         | `to%3F%5C`                             | created_by       | 创建者                  |
| 创建时间     | `%3COW%7C`                             | created_time     | 创建时间                |
| 更新         | `z%5B%3Bn`                             | last_edited_by   | 最后编辑者              |
| 更新时间     | `%5Cdq%5B`                             | last_edited_time | 最后更新时间            |

### 需求状态选项

| 状态组      | 状态名     | 颜色    |
| ----------- | ---------- | ------- |
| To-do       | 未开始     | default |
| To-do       | 测了没通过 | gray    |
| To-do       | 安排开发   | blue    |
| To-do       | 未复现     | purple  |
| In progress | 产品设计   | blue    |
| In progress | 开发中     | red     |
| In progress | 提交测试   | yellow  |
| Complete    | 已验证     | green   |
| Complete    | 放弃       | pink    |
| Complete    | 归档       | default |

---

## 4. 需求计划

**Database ID**: `25a03d20-56ed-8084-bb2c-d63d46820572`
**图标**: 💻
**用途**: 需求甘特图与排期

### 属性列表

| 字段名       | Property ID                            | 类型             | 选项/说明             |
| ------------ | -------------------------------------- | ---------------- | --------------------- |
| 名称         | `title`                                | title            | 项目名称              |
| 需求状态     | `8daa4057-9d86-443d-90dd-4ddb73c4dc53` | status           | 见下方                |
| 开发优先级   | `5ae08972-4298-4516-bb7f-53848bc1c3ed` | select           | 0 / 1 / 2 / 3 / 4 / 5 |
| 指派         | `KhmQ`                                 | people           | 负责人                |
| 甘特图时间   | `F%3C~g`                               | date             | 用于甘特图显示        |
| 上级项目     | `Fmkz`                                 | relation         | 父项目关联            |
| 子级项目     | `jf%5EY`                               | relation         | 子项目关联            |
| 创建         | `to%3F%5C`                             | created_by       | 创建者                |
| 更新         | `z%5B%3Bn`                             | last_edited_by   | 最后编辑者            |
| 上次编辑时间 | `Fecw`                                 | last_edited_time | 最后更新时间          |

### 需求状态选项

| 状态组      | 状态名   | 颜色    |
| ----------- | -------- | ------- |
| To-do       | 未开始   | default |
| To-do       | 产品设计 | blue    |
| To-do       | 安排开发 | purple  |
| In progress | 开发中   | red     |
| In progress | 提交测试 | yellow  |
| Complete    | 完成     | green   |
| Complete    | 放弃     | pink    |

---

## 5. 每日工作计划

**Database ID**: `2fa03d20-56ed-801c-b781-d02a44befbf5`
**用途**: 记录和追踪成员每日工作计划完成情况

### 属性列表

| 字段名     | Property ID | 类型     | 选项/说明        |
| ---------- | ----------- | -------- | ---------------- |
| 计划内容   | `title`     | title    | 具体工作项       |
| 计划日期   | `zdQW`      | date     | 计划日期         |
| 负责人     | `%5EFi%7B`  | people   | 谁的计划         |
| 状态       | `%5B~T%60`  | status   | 见下方           |
| TG消息链接 | `Q_dN`      | url      | 原始 TG 消息链接 |
| 迭代计划   | `Rs%3B%5D`  | relation | 关联「迭代计划」 |

### 状态选项

| 状态组      | 状态名 | 颜色    |
| ----------- | ------ | ------- |
| To-do       | 待开始 | default |
| In progress | 进行中 | blue    |
| In progress | 延期   | blue    |
| Complete    | 完成   | green   |
| Complete    | 取消   | green   |

---

## 6. 迭代计划

**Database ID**: `2fa03d20-56ed-803d-b03a-e3de3cde9770`
**图标**: 🚀
**用途**: 每 1-2 周的迭代目标规划与任务拉齐

### 属性列表

| 字段名  | Property ID | 类型     | 选项/说明       |
| ------- | ----------- | -------- | --------------- |
| 名称    | `title`     | title    | 迭代名称        |
| 需求池  | `Br%60x`    | relation | 关联「需求池」  |
| BugList | `jJ%3Ck`    | relation | 关联「BugList」 |

---

## 7. IM产品全景文档

**Database ID**: `2fa03d20-56ed-80f7-9f36-d6ae5164e294`
**图标**: 🌏
**用途**: 沉淀产品功能、技术方案与业务逻辑（Knowledge Base）

### 属性列表

| 字段名   | Property ID | 类型         | 选项/说明                                |
| -------- | ----------- | ------------ | ---------------------------------------- |
| 名称     | `title`     | title        | 文档标题                                 |
| 平台     | `%3AXZk`    | multi_select | 平台分类                                 |
| 所属聊天 | `EB%5B%3E`  | multi_select | 知音/量讯/闲云/聚信通/Forium/LINKA/fudao |
| 功能描述 | `%5CZhl`    | rich_text    | 功能说明                                 |
| 功能分类 | `nR~W`      | select       | 模块(蓝)/功能(绿)/子功能(红)/层级(橙)    |
| 模块位置 | `J%5Dc%40`  | formula      | 自动计算                                 |
| 上级项目 | `%5CaNd`    | relation     | 父级文档关联                             |
| 子级项目 | `zo%7Dc`    | relation     | 子级文档关联                             |

---

## 页面清单

| #   | 名称            | Page ID                                | 说明         |
| --- | --------------- | -------------------------------------- | ------------ |
| 1   | 📞 客诉问题收集 | `2f103d20-56ed-80b6-a41b-edb40d09bbd0` | 客诉问题记录 |
| 2   | 📄 全功能说明   | `2f103d20-56ed-80b1-934b-c133cc2d019e` | IM 功能文档  |

---

## 发现的聊天项目（IM 代号）

从数据库中识别到的所有 IM 代号：

| 来源         | 代号列表                                                    |
| ------------ | ----------------------------------------------------------- |
| BugList 数据 | 知音、闲云、量讯、Forium、Fore、LINKA、聚信通、信推、基准包 |

---

## 更新日志

| 日期       | 变更内容                                                                 |
| ---------- | ------------------------------------------------------------------------ |
| 2026-02-05 | 从 Notion API 刷新全部数据库 schema，更新 ID 和属性列表，移除备案进度表 |
