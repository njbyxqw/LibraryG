---
title: Agent 工作流 MOC
date: 2026-09-03
type: index
status: finalized
lifecycle: current
priority: high
tags: [LibraryG, Agent, 工作流, MOC]
source: "2026-09-03 用户确认的知识归属与 MOC 路由规则；由任务包执行建立"
---

# Agent 工作流 MOC

> LG 的工作流、维护规范与 MOC / INBOX / Daily / 多项目复现的入口。规范和当前流程以 `current` 为准，报告仅作追溯，历史同步与 WorkBuddy 自动化方案不作为默认流程。

---

## 路由表

### 规范与当前入口（current）

| 需求 | 入口 |
|---|---|
| 任务产出与入库 | [[02-PROJECTS/Agent/工作流/规范-任务产出入库与维护|任务产出入库与维护规范]] |
| LG 本地 Git 冲突 / pull 覆盖保护 / 暂存保留 | [[02-PROJECTS/Agent/工作流/手册-LG本地Git冲突快速处理|LG 本地 Git 冲突快速处理]]（含 2026-11-23 已验证快进方案） |
| 本机 TS / MT 执行与 LG 桥接 | [[02-PROJECTS/Agent/工作流/规范-本机项目执行与LG知识库桥接|本机项目执行与 LG 知识库桥接规范]] |
| 多 Agent Task / Context / Worktree / Artifact | [[02-PROJECTS/Agent/工作流/规范-多Agent任务上下文与交接|多 Agent 任务上下文与交接规范]] |
| MOC / 导航层级 | [[02-PROJECTS/Agent/工作流/规范-MOC命名与导航层级|MOC 命名与导航层级规范]] |
| INBOX 整理 | [[02-PROJECTS/Agent/工作流/INBOX对话工作区工作流|INBOX 对话工作区工作流]] |
| Daily / 日志同步 | [[02-PROJECTS/Agent/工作流/工作内容日志同步规范|工作内容日志同步规范]] |
| 跨项目复现 | [[02-PROJECTS/Agent/工作流/规范-多项目工作流与复现|多项目工作流与复现规范]] |
| 知识沉淀闭环 / 自动巡检 | [[02-PROJECTS/Agent/工作流/规范-任务知识沉淀闭环与自动巡检|任务知识沉淀闭环与自动巡检]] |
| AI 协作注意事项 | [[02-PROJECTS/Agent/工作流/规范-AI协作注意事项|AI 协作注意事项]] |
| 为任意 AI 配置并验收 REA MCP | [[02-PROJECTS/Agent/工具/手册-REA MCP通用配置与验收（AI执行版）|REA MCP 通用配置与验收手册（AI 执行版）]] |
| 已授权 APK 的静态分析入口与边界 | [[02-PROJECTS/Agent/工具/指南-REA休闲游戏APK静态分析接入与边界|REA 休闲游戏 APK 静态分析接入与边界]] |

### 历史协作材料（historical / needs-review）

| 需求 | 入口 | 状态 |
|---|---|---|
| Chat 到本地 INBOX 长期任务 | [[02-PROJECTS/Agent/工作流/任务-Chat到本地INBOX交接长期任务|Chat 到本地 INBOX 交接长期任务]] | 当前主档；本地收件已通过，普通 Chat / Work 验收待完成 |
| Chat、LG 与本地执行的日常分工 | [[02-PROJECTS/Agent/工作流/指南-LGChat与本地执行协作|LG、Chat 与本地执行协作实用指南]] | historical / 已由多 Agent 规范整合 |
| Chat → 本地核实 → Codex → LG 的执行边界 | [[02-PROJECTS/Agent/工作流/协议-LGChat与本地执行协作|LG、Chat 与本地执行协作协议]] | historical / 已由多 Agent 规范整合 |
| 个人 Plus 自动 INBOX 收件器 | [[02-PROJECTS/Agent/工作流/方案-ChatGPTPlus自动INBOX收件器|ChatGPT Plus 自动 INBOX 收件器设计]] | draft / needs-review |
| 桌面端 WebMCP 自动 INBOX 理论预演 | [[02-PROJECTS/Agent/工作流/预演-ChatGPT桌面端WebMCP自动INBOX收件|ChatGPT 桌面端 WebMCP 自动 INBOX 收件理论预演]] | D1/D2 隔离实测通过；生产未接线 |
| 桌面端 WebMCP 生产 INBOX 接线 | [[02-PROJECTS/Agent/工作流/方案-桌面端WebMCP生产INBOX接线|桌面端 WebMCP 生产 INBOX 接线设计]] | historical；已被自动通知模式替代 |
| 桌面端 WebMCP 自动通知模式 | [[02-PROJECTS/Agent/工作流/方案-桌面端WebMCP自动通知模式|桌面端 WebMCP 自动通知模式]] | 复制导入与本机读取已验证；普通 Chat 自动交接待验收 |
| 个人 Plus 下的 INBOX 收件与交接 | [[02-PROJECTS/Agent/工作流/方案-ChatGPTPlus环境INBOX收件与交接|ChatGPT Plus 环境的 INBOX 收件与交接方案]] | 被自动收件器设计细化，保留为决策记录 |
| 本地 INBOX writer 组件 | [[02-PROJECTS/Agent/工作流/方案-自建INBOX收件工具|自建 INBOX 收件工具设计]] | local component；Plus 直连不适用 |

### 报告与计划（report / plan）

| 需求 | 入口 | 状态 |
|---|---|---|
| LG Git 化评估 | [[02-PROJECTS/Agent/工作流/评估-LibraryG知识库Git化现状与使用规范-2026-09-03|LibraryG Git 化现状与使用规范]] | report |
| 对话无权限选项与 ADB 恢复 | [[02-PROJECTS/Agent/工作流/复盘-Piggy任务权限误判与ADB恢复-2026-11-20|Piggy 任务权限误判与 ADB 恢复复盘]] | review / 已纠正不适用的界面指引，恢复原因边界保留 |
| LG 结构与 AI 读取稳定性 | [[02-PROJECTS/Agent/工作流/评估-LibraryG结构与AI读取稳定性-2026-08-10|LibraryG 结构与 AI 读取稳定性评估]] | report |
| 近期工作复盘与建议（2026-11-10） | [[01-DAILY/summaries/近期工作复盘与建议-2026-11-10|Mac／Windows 工作复盘与设计建议]] | review / 建议未转为排期；Windows源日志可见至11-02 |
| 近期任务梳理（2026-11-30） | [[01-DAILY/summaries/近期任务梳理-2026-11-30|TileScape、产品分析与 LG 接续点]] | review / Windows 业务记录至 11-27，Mac 至 11-25 |
| 多项目协同阶段复盘 | [[02-PROJECTS/Agent/工作流/评估-多项目工作空间协同阶段复盘-2026-08-26|多项目工作空间协同阶段复盘]] | report |
| 初始工作空间评估 | [[02-PROJECTS/Agent/工作流/评估-工作空间与工作流程现状-2026-08-05|工作空间与工作流程现状评估]] | report |
| Obsidian 链接完整性审计 | [[02-PROJECTS/Agent/工作流/报告-Obsidian链接完整性审计-2026-08-10|Obsidian 链接完整性审计报告]] | report |
| 内容归属与任务产出审查 | [[02-PROJECTS/Agent/工作流/审查-知识库内容与任务产出流程-2026-09-03|知识库内容与任务产出流程审查]] | report |
| LG 规范与入口降噪审查 | [[02-PROJECTS/Agent/工作流/审查-LG规范与入口降噪-2026-09-18|LG 规范与入口降噪审查]] | needs-review / 本次现状基线 |
| 维护降噪 / Obsidian 深化 | [[02-PROJECTS/Agent/工作流/计划-知识库维护降噪与Obsidian深化-2026-08-26|知识库维护降噪与 Obsidian 深化计划]] | plan |
| 近期任务逐项归档与全量巡检 | [[02-PROJECTS/Agent/工作流/计划-近期任务归档全量巡检-2026-09-07|近期任务归档全量巡检计划]] | scheduled，执行结果以计划勾选项及报告为准 |

### 实施任务包（implementation-task）

| 任务包 | 入口 | 状态 |
|---|---|---|
| 知识库内容归属与 MOC 路由整理 | [[02-PROJECTS/Agent/工作流/任务包-知识库内容归属与MOC路由整理-2026-09-03|知识库内容归属与 MOC 路由整理任务包]] | completed（已执行 / 已验收） |

### 历史与休眠（historical / dormant）

| 方案 | 入口 | 状态 |
|---|---|---|
| WorkBuddy 日志知识闭环自动化 | [[02-PROJECTS/Agent/工作流/方案-WorkBuddy日志知识闭环自动化实施|WorkBuddy 日志知识闭环自动化实施方案]] | dormant |
| DailyLogs 同步流程（旧 Windows / WorkBuddy） | [[02-PROJECTS/Agent/工作流/DailyLogs同步流程|DailyLogs 同步流程]] | historical |
| 2026-07-01 知识库同步比对 | [[02-PROJECTS/Agent/工作流/知识库同步比对报告-2026-07-01|知识库同步比对报告]] | historical |

> 历史与休眠方案仅作追溯，不作为默认流程。

---

## 外部 Skills 参考入口

共享执行入口：[[02-PROJECTS/Agent/Skills/README|Agent 跨设备技能库]]。2026-11-04 用户确认个人技能统一从 LG 读取，已收录本机全部 14 项个人技能（含依赖），覆盖方案与架构、归档、多语言、Obsidian、网页提取和 REA；完整清单、来源与设备依赖由共享入口维护。根 AGENTS 和 AI 总 MOC 已接入；Mac 的 14 个个人发现目录已改为指向 LG 的链接，原目录保留可回退副本。系统/插件托管技能维持原管理方式；跨设备传输与 Windows 实际执行未核验。

| Skill | 来源 | 用途与使用边界 |
|---|---|---|
| find-skills | [vercel-labs/skills](https://github.com/vercel-labs/skills/blob/main/skills/find-skills/SKILL.md) | 查找可安装技能并提供安装入口；是工具发现流程，不是外部工具本身。 |
| grill-me | [mattpocock/skills](https://github.com/mattpocock/skills/blob/main/skills/productivity/grill-me/SKILL.md) | 显式触发的方案追问入口，依赖同仓库 `skills/productivity/grilling/`；当前版按决策依赖分轮提问，同轮可有多个问题，附推荐答案。 |
| grill-with-docs | [mattpocock/skills](https://github.com/mattpocock/skills/blob/main/skills/engineering/grill-with-docs/SKILL.md) | 调用 grilling 和 domain-modeling，随讨论维护术语表与有价值的架构决策记录；若采用，须适配 LG 的已有文档归属，不能默认在 TS/MT 新建独立知识规范源。 |
| improve-codebase-architecture | [mattpocock/skills](https://github.com/mattpocock/skills/blob/main/skills/engineering/improve-codebase-architecture/SKILL.md) | 探查架构摩擦、生成含前后对比的 HTML 候选报告，用户选择后再讨论；依赖 codebase-design、grilling、domain-modeling，不等于自动完成重构。 |

选型建议：grill-me 用于有实质分歧或高返工成本的方案，避免用于普通定位和已明确授权的执行；find-skills 用于明确出现能力缺口时。后两项按专题需要使用，不改变现行 LG 工作流。

产品分析适用性评估：improve-codebase-architecture 面向可读源码的改进机会发现，适合竞品结论迁移到 TS/MT 后的模块拆分、依赖和可测试性审查。对竞品包体的活动规则、资源链路、数值和服务器策略还原帮助有限；反编译碎片缺少完整实现、历史与运行证据，不宜用“浅模块”判断替代事实还原。此为结合 [[02-PROJECTS/产品分析/方法-竞品模块分析与持续维护|竞品分析方法]] 的用途判断，未在竞品样本运行该技能。

## 关联

- [[AI总MOC|AI 总 MOC]]
- [[02-PROJECTS/Agent/Memory|Agent Memory]]
- [[03-KNOWLEDGE/_MOC|通用知识 MOC]]
- [[02-PROJECTS/TileMatch/_MOC|TileMatch MOC]]
- [[02-PROJECTS/TileScape/_MOC|TileScape MOC]]
