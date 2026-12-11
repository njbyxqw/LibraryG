---
title: TileMatch 知识库 MOC
tags: [TileMatch, MOC]
type: index
status: finalized
date: 2026-09-03
aliases:
  - TileMatch 知识库_MOC
---

# TileMatch 知识库 — 总入口

> 本文档是 TileMatch 知识库的导航中心。从上到下按「模块 → 子模块 → 具体文档」组织。

---

## 任务路由

| 需求 | 入口 |
|---|---|
| 项目概览 | [[02-PROJECTS/TileMatch/_项目概览|项目概览]] |
| MT 路径 / 对位 | [[参考/MT老项目路径索引|MT 老项目路径索引]] |
| 项目 AI 记忆 / 源码旁文档 | [[参考/同步-项目AI记忆与源码旁文档-2026-09-03|项目 AI 记忆与源码旁文档同步]] |
| 顺序索引 | [[知识库文档顺序索引|知识库文档顺序索引]] |
| 障碍模块 | [[局内障碍知识库_MOC|局内障碍知识库 MOC]] |
| 编辑器 | [[分析-关卡编辑器界面与功能逻辑梳理-v1|关卡编辑器界面与功能逻辑梳理]] |
| 活索引 / 快速查找 | [[参考-关卡资源路径速查|关卡资源路径速查]] · [[参考/规范-多语言配置任务与本地工作表|多语言配置任务与本地工作表]] · [[索引-HTML附件与外部链接汇总|HTML 附件与外部链接汇总]] |
| 持续任务 | [[02-PROJECTS/TileMatch/任务/任务-关卡难度ML训练数据集|任务-关卡难度ML训练数据集]] |
| 可迁移知识 | [[03-KNOWLEDGE/_MOC|通用知识 MOC]] |

---

## 快速入口

- [[02-PROJECTS/TileMatch/_项目概览|项目概览]] — TileMatch 项目基本信息
- [[局内障碍知识库_MOC|局内障碍知识库 MOC]] — 障碍系统总入口
- [[知识库文档顺序索引|知识库文档顺序索引]] — 按 cat_order 集中排序
- [[参考/MT老项目路径索引|MT 老项目路径索引]] — 当前机器 MT 代码入口与 TS 对位路径
- [[参考/同步-项目AI记忆与源码旁文档-2026-09-03|项目 AI 记忆与源码旁文档同步]] — MT `AGENTS.md`、`.workbuddy/memory` 与源码旁 Markdown 的 LG 入口
- [[03-KNOWLEDGE/Game-Logic/游戏逻辑分析|游戏逻辑分析]] — 项目事实汇总，待提炼（历史/参考，非首选入口）
- [[03-KNOWLEDGE/TileV2-Editor/TileV2 编辑器概览|TileV2 编辑器概览]] — 混合条目，待拆分（历史/参考，非首选入口）

---

## 📊 知识库仪表盘（Dataview）

> 需安装并启用 Obsidian **Dataview** 社区插件后生效。启用后下方表格会自动统计 `02-PROJECTS/TileMatch` 下的所有笔记。

### 全部文档（按修改时间）
```dataview
TABLE type, status, date
FROM "02-PROJECTS/TileMatch"
WHERE type
SORT file.mtime DESC
```

### 各分类文档数
```dataview
TABLE length(rows) AS 文档数
FROM "02-PROJECTS/TileMatch"
WHERE type
GROUP BY file.folder
```

### 最近更新（Top 10）
```dataview
TABLE date, status
FROM "02-PROJECTS/TileMatch"
WHERE date
SORT date DESC
LIMIT 10
```

### 草稿待完善（status = draft）
```dataview
TABLE date
FROM "02-PROJECTS/TileMatch"
WHERE status = "draft"
SORT date DESC
```

---

## 游戏逻辑

### Rocket 火箭牌
- [[分析-RocketV2完整逻辑-v2（重构版）|RocketV2 完整逻辑]]
- [[分析-RocketV2技术实现-v1|RocketV2 技术实现]]
- [[分析-火箭牌V2当前逻辑分析（基于代码）-v1|V2 当前逻辑（基于代码）]]
- [[报告-RocketVL闪电球视觉替换|RocketVL 闪电球视觉替换]]
- [[02-PROJECTS/TileMatch/游戏逻辑/Rocket/记录-火箭牌受击反馈两版对照与还原|0.55 秒蓄力版与 0.25 秒撞击版对照及还原]]
- [[02-PROJECTS/TileMatch/游戏逻辑/Rocket/记录-火箭牌近期动效与飞行调参-2026-12-11|近期动效与飞行调参记录]] — 当前提交参数与未采用的 Lucky 弹道试验

### Effect 牌系统
- [[Effect牌-类型全览|Effect 牌类型全览]]
- [[Effect-Ice|Effect-Ice]]
- [[Effect-Ice2x2|Effect-Ice2x2]]
- [[Effect-Chain|Effect-Chain]]
- [[Effect-Cirrus|Effect-Cirrus]]
- [[Effect-Cloud|Effect-Cloud]]
- [[Effect-Cookie|Effect-Cookie]]
- [[Effect-Crate|Effect-Crate]]
- [[Effect-Curtain|Effect-Curtain]]
- [[Effect-GiftBox|Effect-GiftBox]]
- [[Effect-Golden|Effect-Golden]]
- [[Effect-Grass|Effect-Grass]]
- [[Effect-Jelly|Effect-Jelly]]
- [[Effect-Mystery|Effect-Mystery]]
- [[Effect-Pig|Effect-Pig]]
- [[Effect-Stone|Effect-Stone]]

### 障碍牌系统
- [[障碍牌-类型全览|障碍牌类型全览]]
- [[障碍牌-Rocket|障碍牌-Rocket]]
- [[障碍牌-CandyCube系列|障碍牌-CandyCube 系列]]
- [[障碍牌-Ore系列|障碍牌-Ore 系列]]
- [[障碍牌-ShellBox|障碍牌-ShellBox]]
- [[障碍牌-特殊机制|障碍牌-特殊机制]]
- [[障碍牌-Flip|Flip]] · [[障碍牌-JokerFlip|JokerFlip]] · [[障碍牌-Switch|Switch]]
- [[障碍牌-CardBox|CardBox]] · [[障碍牌-SlotMachine|SlotMachine]] · [[障碍牌-SuitCase|SuitCase]]
- → [[局内障碍知识库_MOC|全部障碍牌 (21篇)]]

### 其他逻辑分析
- [[分析-AssignTileTypeByDepth分池打乱策略-v1|AssignTileTypeByDepth 分池打乱策略]] — **2026-07-20 新建** 完整算法流程、深度映射、提交历史
- [[分析-死局逻辑与改进方案-v1|死局逻辑与改进方案]]
- [[分析-关卡连胜与闪电球逻辑-v1|关卡连胜与闪电球逻辑]]
- [[分析-跑关机器人逻辑分析-v1|跑关机器人逻辑分析]]
- [[分析-障碍Tile生成与序列逻辑-v1|障碍Tile生成与序列逻辑]] — **2026-07-20 更新 V2 分池修复**，分池细节见 [[分析-AssignTileTypeByDepth分池打乱策略-v1|分池打乱策略]]
- [[分析-局内道具逻辑梳理|局内道具逻辑梳理]]
- [[游戏逻辑/局内道具/分析-染色炸弹实现逻辑-v1|染色炸弹实现逻辑]] — 2026-10-15 复核 dev_dyeingtest：手牌特殊优先、高亮花色深度分档、收3染6、目标9张、前50%优先及后半兜底随机选组；保留表现与重连历史记录
- [[游戏逻辑/局内道具/记录-染色炸弹任务收尾与验收-2026-10-14|染色炸弹任务收尾与验收]] — 当前完成项、本轮节奏调整、验收清单与关闭条件
- [[游戏逻辑/局内道具/记录-染色炸弹能量牌收集表现试做与回退-2026-10-12|染色炸弹能量牌收集表现试做与回退]] — 未采用的牌底缩放、螺旋 Shader 与颜料粒子方案，以及回退边界
- [[游戏逻辑/局内道具/任务-Tile超彩|任务-Tile超彩]] — 以成功匹配充能、6 次触发的长期需求与实施路线；效果规则待定
- [[游戏逻辑/其他/梳理-局内夸夸InLevelMotivation设计与发布门禁-2026-09-03|局内夸夸 InLevelMotivation 设计与发布门禁]] — MT 源码旁 V3 设计基线、deprecated 旧文档和发布门禁入口
- [[Shuffle改造AB测试方案|Shuffle 改造 AB 测试方案]]
- [[风车Shuffle优化提需|风车(Shuffle)优化提需]]

---

### BUG 记录
- → `游戏逻辑/BUG/` — 代码逻辑 BUG（独立文件）+ [[BUG-临时汇总|临时汇总（按日期追加）]]
  - [[BUG-AssignTileTypeByDepth-单花色越界崩溃-v1|单花色越界崩溃]] — **2026-07-24**

---

## 编辑器

- [[分析-关卡编辑器界面与功能逻辑梳理-v1|关卡编辑器界面与功能逻辑梳理]]
- [[分析-TileSelectionView花色加载方案-v1|TileSelectionView 花色加载方案]]
- [[分析-编辑器快捷键系统-v1|编辑器快捷键系统]]
- [[分析-编辑器统计功能|分析-编辑器统计功能]]
- [[报告-关卡文件管理工具|关卡文件管理工具]]
- [[规范-本地扩展开发|本地扩展开发规范]]
- [[报告-单牌块牌底配置功能实现记录-v1|单牌块牌底配置功能实现记录]] — 13文件+5个踩坑+复建指南
- [[复盘-牌底笔刷功能开发|牌底笔刷功能开发复盘]] — v1~v3 三次失败尝试+7条教训
- [[工具-牌局生成深度显示-v1|牌局生成深度显示工具]] — **2026-07-20 新增** Scene Gizmos + Console 统计，关联 [[分析-AssignTileTypeByDepth分池打乱策略-v1|分池打乱策略]]

---

## 打点

- [[打点/参考-TileMatch打点字典工作簿索引-2026-09-24|TileMatch 打点字典工作簿索引]] — 写 SQL 或反查上报逻辑时的工作簿 Sheet 路由、层级读表规则与验证边界；明细附件已存入 `打点/附件/`。
- [[报告-Tile打点事件梳理_2026-06-08|Tile 打点事件梳理]]
- [[分析-Tile打点解析-v1|Tile 打点解析]]
- [[分析-Tile打点事件文档SQL参考-v1|Tile 打点事件文档 SQL 参考]]
- [[报告-关卡难度分析SQL_完整版_2026-07-03|关卡难度分析 SQL]]
- [[分析-SQL审查报告_关卡难度分析|SQL 审查报告]]

---

## 工具

- [[索引-HTML附件与外部链接汇总|HTML附件与外部链接汇总]] — 所有 HTML 文件路径与可共享链接
- [[报告-关卡数据分析工具-V3-2026-07-02|关卡数据分析工具 V3]]
- [[报告-关卡数据分析工具|报告-关卡数据分析工具]]
- [[分析-三工具功能梳理与集成建议|三工具集成分析]]
- [[报告-关卡替换对照表工具|关卡替换对照表]] · [[记录-关卡替换对照表工具-工作记录|工作记录]]
- [[报告-关卡数据对比工具|关卡数据对比工具]] · [[记录-关卡数据对比工具-工作记录|工作记录]]
- [[报告-关卡文件追踪工具|关卡文件追踪工具]]
- [[报告-关卡文件变更追踪-2026-06-26|关卡文件变更追踪]]

---

## 参考

- [[02-PROJECTS/产品分析/Tile Kingdom/资源与逻辑分析总览-1.58|产品分析：Tile Kingdom 1.58]] — 图片、动效、音效与逻辑分析已迁入独立产品分析项目
- [[参考-关卡资源路径速查|关卡资源路径速查]] — **2026-07-28 新建** 花色 icon、背景、破碎特效、主题弹窗等全部磁盘路径与加载链路
- [[参考/规范-多语言配置任务与本地工作表|多语言配置任务与本地工作表]] — 固定 11 个语言列、本地追加工作表与在线表格只读边界
- [[参考/MT老项目路径索引|MT 老项目路径索引]] — 当前 macOS 路径、MT/TS TileV2 对位入口、对位文件表模板
- [[参考/同步-项目AI记忆与源码旁文档-2026-09-03|项目 AI 记忆与源码旁文档同步]] — MT 项目规则、兼容 AI 记忆和源码旁工作文档状态

---

## 规范与标准

- [[规范-项目知识库维护总纲|项目知识库维护总纲]] — 管理维护规则总入口，区分已确认 / 建议 / 待确认 / 来源版本
- [[规范-知识库文档分类标准|知识库文档分类标准]]
- [[规范-知识库健康检查|知识库健康检查规范]]
- [[规范-本地扩展开发|本地扩展开发规范]]
- [[知识库编号方案_整合v1_2026-07-08|编号方案]]
- [[待办-后续事项|后续待办]] — 知识库剩余改进项
- [[规范-自动化任务设计-v1|自动化设计规范]] — 同步与维护任务终版设计

---

## Git 工作流

- [[记录-gitignore本地忽略配置|gitignore 本地忽略配置]]

---

## 关联
- [[03-KNOWLEDGE/Game-Logic/游戏逻辑分析|游戏逻辑分析]]（项目事实汇总，待提炼）
- [[03-KNOWLEDGE/TileV2-Editor/TileV2 编辑器概览|TileV2 编辑器概览]]（混合条目，待拆分）
- [[03-KNOWLEDGE/_MOC|通用知识 MOC]]
- [[02-PROJECTS/TileMatch/_项目概览|返回项目概览]]
