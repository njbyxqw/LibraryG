---
title: TileScape 知识库 MOC
tags: [TileScape, MOC]
type: index
status: finalized
project: TileScape
lifecycle: current
date: 2026-09-03
aliases:
  - TileScape 知识库_MOC
---

# TileScape 知识库 — 总入口

> 本文档是 TileScape 知识库的导航中心。从上到下按「模块 → 子模块 → 具体文档」组织。

---

## 任务路由

| 需求 | 入口 |
|---|---|
| 项目概览 | [[02-PROJECTS/TileScape/_项目概览|项目概览]] |
| 代码框架 | [[代码框架/代码框架总览|代码框架总览]] |
| Docs 索引 | [[参考/Docs文档索引|Docs 文档索引]] |
| 项目 AI 记忆 / Docs 入口 | [[参考/同步-项目AI记忆与Docs入口-2026-09-03|项目 AI 记忆与 Docs 入口同步]] |
| 快速定位 / 资源替换 | [[参考/快速定位与资源替换索引|快速定位与资源替换索引]] |
| 新用户关卡风险 / SQL 设计 | [[参考/分析-新用户关卡风险与首次挫败监控方案-2026-09-08|新用户关卡风险与首次挫败监控方案]] |
| 打点字段 / 上报语义 | [[参考/参考-TileScape打点字典工作簿索引-2026-09-24|TileScape 打点字典工作簿索引]] |
| GM 模块 | [[GM工具/_MOC|GM 工具 MOC]] |
| 游戏逻辑 | 见下方「游戏逻辑」节（无独立 MOC，逐条列于本文档） |
| 元素牌 / 磁铁牌持续任务 | [[03-KNOWLEDGE/Game-Logic/任务-元素牌开发|磁铁牌与元素牌开发任务]]：TS 当前实现与 Trial 验证，MT 仅作历史机制对照 |
| 竞品原始调研 | [[02-PROJECTS/产品分析/_MOC\|产品分析 MOC]]，如 TF 道具礼包、RM 活动与 Resort Match 相册 |
| 可迁移知识 | [[03-KNOWLEDGE/_MOC|通用知识 MOC]] |

---

## 快速入口

- [[02-PROJECTS/TileScape/_项目概览|项目概览]] — TileScape 项目基本信息
- [[代码框架/代码框架总览|代码框架总览]] — 程序集职责 / 目录架构 / 关键类索引
- [[代码框架/梳理-GM工具注册与扩展链路-2026-08-26|GM 工具注册与扩展链路]] — `MODULE_GM` 门控、注册中心、面板执行与后续新增工具边界
- [[GM工具/_MOC|GM 工具]] — 新增与使用规则、具体 GM 工具说明与验证边界
- [[参考/Docs文档索引|Docs 文档索引]] — Docs/ + Doc/ 未迁移文档分类清单
- [[参考/同步-项目AI记忆与Docs入口-2026-09-03|项目 AI 记忆与 Docs 入口同步]] — TS `AGENTS.md`、`Docs/Knowledge`、`.workbuddy/memory` 与 LG 的入口边界
- [[参考/快速定位与资源替换索引|快速定位与资源替换索引]] — 多语言、配置、UI 与资源替换入口
- [[02-PROJECTS/Agent/工作流/规范-多项目工作流与复现|多项目工作流与复现]] — MT / TS 同源代码下的记录、对照与复现闭环

## 游戏逻辑

- [[02-PROJECTS/TileScape/游戏逻辑/背景-MT二合活动迁移|MT 二合活动迁移背景]] — MT原始流程、六阶段数值、模块、结算与恢复、数据归属及源码索引。LG为主档，项目背景副本尚未提交、本轮Joy无需补交；[[02-PROJECTS/TileScape/参考/Docs文档索引#二合迁移文档用途与维护边界（2026-11-24）|迁移文档分类与阅读入口]]已整理，程序方案和证据继续在项目维护。

- [[02-PROJECTS/TileScape/游戏逻辑/方案-道具礼包功能逻辑|道具礼包 · 功能逻辑评审入口]] — 11月19日独立整理，仅含触发、首位展示、购买、成功回流及异常处理；区分用户明确要求、提案和11月18日静态代码依据，不含数值与美术。

- [[02-PROJECTS/TileScape/游戏逻辑/需求-道具礼包BannerUI美术|道具礼包Banner · UI美术需求]] · [[02-PROJECTS/TileScape/游戏逻辑/TS_Prop_Banner_Art.html|图文网页与四版本布局]] — 11月19日更新V2：样式以用户TS商城截图为准，奶油圆框／红底栏主稿与蓝框／橙底栏对照，绿按钮，含三组奖励分区、四道具版本、状态与切图交付；关联强需求礼包功能主档，待美术评审。

- [[02-PROJECTS/TileScape/游戏逻辑/方案-强需求道具礼包功能与美术设计|强需求道具礼包 · 功能与美术设计]] · [[02-PROJECTS/TileScape/游戏逻辑/TS_Prop_Offer_Design.html|图文阅读版与四类Banner示意]] — 无可用道具且主动购买货币不足时，商城首位定向承接；成功回流刷新、不自动使用。核心方向来自用户，正式数量/价格及细化建议待评审，未实施；TF原资料独立保留。

- [[02-PROJECTS/TileScape/游戏逻辑/需求-旅行手册UI拆解-2026-11-11.html|旅行手册 UI 拆解需求（三列表）]] — 以 LG Resort Match / Resort Story 为主参考；5 项参考转化与33项 UI 部件，保留棕褐书壳和通用背景，图片内容不在范围。卡牌已按用户确认统一为915∶1440竖版；交付为本地三列表格网页，已嵌入按用户指定右页／装订环构图制作的UI效果图；钉钉暂不处理。

- [[02-PROJECTS/TileScape/游戏逻辑/任务-二合活动迁移与改造|二合活动迁移与改造]] · [[02-PROJECTS/TileScape/游戏逻辑/需求-MergeJoy参考下的二合功能修改#2 玩法规则|Merge Joy 活动总需求]] — 总稿汇集九个模块的功能、界面表现、配表和验收。第二章按功能分节，分稿原文见文末附录。12 月 1 日已更新[钉钉正式需求正文](https://alidocs.dingtalk.com/i/nodes/dQPGYqjpJYgQOl67F9dOzm9QWakx1Z5N)。11 月 24 日的拆分稿曾同步至项目 `Docs/ActivityMigration/MergeTwo/需求/MergeJoy/`。正式商品与完整验收待补，Fantasy 另案轮换。
  - [[02-PROJECTS/TileScape/游戏逻辑/MergeJoy/首期棋盘地编-v1|首期棋盘地编 v1]] · 280102 的 6×8 棋盘配置包、逐格表和 Unity 地编说明（12 月 3 日）。
  - [[02-PROJECTS/TileScape/游戏逻辑/任务-二合活动迁移与改造#12 月 3 日 TS 二合活动分支验收复核|12 月 3 日 TS 二合活动分支验收复核]] · 随包选期、投放、BP、节点发奖及结算续办。
  - [[02-PROJECTS/TileScape/参考/二合活动/MergeTwo五个配置工作簿|MergeTwo 五个配置工作簿]] · 19 张子表、Element 调整记录及在线表与工程差集。
  - [[02-PROJECTS/TileScape/参考/二合活动/圣诞换皮/当前二合功能用图规格与四版对照.html|当前二合功能用图规格与四版对照]] · 当前 TS 功能、逐图规格与四版位置数量。
  - [[02-PROJECTS/TileScape/参考/二合活动/圣诞换皮/四版资源对照.html|圣诞二合四版效果与 Joy 资源对照]] · [[02-PROJECTS/TileScape/参考/二合活动/圣诞换皮/圣诞二合四版资源包.zip|整理后资源包]]。
  - [[02-PROJECTS/TileScape/参考/二合活动/圣诞换皮/圣诞二合四版资源整理记录|圣诞二合四版资源整理记录]] · 四版独立网页、Obsidian 效果图及取图依据。 [[02-PROJECTS/TileScape/参考/二合活动/圣诞换皮/圣诞二合四版资源使用说明|Joy 已核 128 件图片的实际用途与缺项]]。
  - 11 月 30 日分支核查记录：普通二合已恢复人工测试入口，Joy 当时按要求关闭。见 [[02-PROJECTS/TileScape/游戏逻辑/任务-二合活动迁移与改造#11 月 30 日分支核查|分支进度]]、[[02-PROJECTS/TileScape/游戏逻辑/任务-二合活动迁移与改造#11 月 30 日主题美术工具|主题资源生成流程与六张校样]]。

- [[02-PROJECTS/TileScape/游戏逻辑/TS前期任务.html|TS 前期任务 · 双目标线交互方案]] — 世界上色主线、任务卡收藏、小鸟筑巢、地图意外事件及原版/拓展图鉴；设计演示，未作为正式配置或游戏实现验收。来源、历史版本与可编辑源见 [[02-PROJECTS/TileScape/游戏逻辑/任务-买量承接与章节拆分长期任务#TS 前期任务：双目标线交互方案（2026-11-04 归位）|长期任务归位记录]]。
- [[02-PROJECTS/TileScape/游戏逻辑/方案-旅行手册每章四图收集与美术需求|旅行手册每章四图收集与美术需求]] — TileScape 章节四图方案；含收集状态、页面、逐章内容与共用美术清单，具体内容节点待确认。
- [[02-PROJECTS/TileScape/游戏逻辑/设计-旅行手册章节美术需求-2026-11-09.html|旅行手册章节美术需求网页]] — 结合当前六章配置与 Forest 路径概念图，浏览单页草图、逐章四图构图提案、通用界面与交付清单；场景提案待正式地图校对。
- [[02-PROJECTS/TileScape/游戏逻辑/任务-首页弹窗规则设计|弹窗管理与 Flow 配置任务]] — 2026-12-10 接回礼包曝光实施记录；五类 2 次／1 小时、去广告 3 次／1 小时为原记录参数，与此前目标待对齐；构建、完整流程与发布未闭合。
- [[02-PROJECTS/TileScape/游戏逻辑/需求-关卡内牌块自适应|关卡内牌块自适应]] — 12 月 9 日需求归位；接回既有代码框架总览，区分原需求与后续实施，原始适配日志本机缺失。
- [[02-PROJECTS/TileScape/游戏逻辑/说明-Flow弹窗配置与QA验收|Flow 配置讲解与 QA 验收说明]] — 四表用途、当前 ID 编排、额度和条件、登录与胜败完整链路、BP 子链及验收场景。 [图文流程与名额说明](游戏逻辑/说明-Flow弹窗流程与名额规则.html)。 该说明保留 11 月 25 日额度快照（首页 4、胜败不限），后续差异及接续见 Flow 主档；本次未核对线上。

- [[02-PROJECTS/TileScape/游戏逻辑/需求-钻石联盟每日三阶段活动|浪花夺宝 · 策划需求]] — 玩法与流程、入口到期与重启、弹窗、结算、挽留、数值、体验验收和待办。

- [[02-PROJECTS/TileScape/游戏逻辑/任务-钻石联盟每日三阶段改造|浪花夺宝 · 实施主档]] — 持续主档；2026-11-18汇总11个相关活跃／已归档对话，当前三档、未采用方案、表现与兼容边界及收尾清单。
- [[02-PROJECTS/TileScape/游戏逻辑/任务-钻石联盟每日三阶段改造#当前进度与剩余待办|浪花夺宝 · 当前进度与剩余待办]] — 11 月 18 日导出版基础总奖为 2573／3720／4787，11 月 30 日在线表快照见[[02-PROJECTS/TileScape/游戏逻辑/任务-钻石联盟每日三阶段改造#发放模拟计算器（2026-11-30 在线表快照）|发放模拟计算器]]；11月25日三阶段起点保留预制体船身露边和头像摆位，Unity 专项 73 项通过；真机整体验收未闭合，R05／R13继续暂缓。
- [[02-PROJECTS/TileScape/游戏逻辑/归档-SplashQuest旧数值体系问题与重设计交接-2026-11-16|旧数值体系问题与重设计交接]] — 历史旧模型问题与试算；已补11月18日新三档后续入口，旧阈值／旧保护组不作为当前配置。
- [[02-PROJECTS/TileScape/游戏逻辑/任务-钻石联盟每日三阶段改造#迁移初版动画对照留档（2026-11-09）|水上夺宝 · 迁移原版动图对照]] — 固定 8ebcd7990 旧资源与动画时序，成功/失败两份动图及源码证据；V2 节奏待新参考重调。

- 浪花夺宝 TS 仓库交付副本：`Docs/SplashQuest_Implementation_Plan.md`；本轮仅更新LG，未同步写TS副本。当前以LG主档11月18日收尾状态及实际分支为入口；B1至V1.1历史证据保留，未采用3000候选另标，不自动改游戏配置。

> [!important] 当前持续主线（用户确认，2026-09-23）
> 1. [[02-PROJECTS/TileScape/游戏逻辑/任务-买量承接与章节拆分长期任务|买量承接与章节拆分]]：广告素材到首关、Chapter0 与章节体验的产品方案及研发验证入口。
> 2. [[03-KNOWLEDGE/Game-Logic/任务-元素牌开发|磁铁牌与元素牌开发]]：磁铁牌的编辑器放置、局内行为与 Trial 验证；MT 只提供历史对照。
> 3. [[02-PROJECTS/TileScape/游戏逻辑/任务-DLC全链路梳理与维护|DLC 全链路梳理与维护]]：启动、Home、画廊、解锁、Endless 与活动资源链路。
>
> [[02-PROJECTS/Agent/工作流/方案-WorkBuddy日志知识闭环自动化实施|WorkBuddy 工作模式]] 是独立的知识落盘流程，不属于上述任何一条产品任务；磁铁牌仅曾作为其小样本任务包。

- [[02-PROJECTS/TileScape/游戏逻辑/设计-TS买量承接方案-2026-09-16.html|TS 买量承接方案（视觉方案页）]] — 基于 Royal Match、Royal Kingdom、Tile Family 的公开资料；广告素材至长期循环的承接链，以及“剧情衔接 / 特殊任务系统”两种方案与验证边界。对话整理与外部公开资料，待结合 TS 当前首屏/关卡/活动实现确认。原 Canvas 仅保留为编辑索引，不建议用于阅读。

- [[02-PROJECTS/TileScape/游戏逻辑/任务-买量承接与章节拆分长期任务|买量承接与章节拆分长期任务]] — 长期主线：片头视频为第一阶段，记录方案 owner / 程序交付 / 本地探索的边界、当前代码基线、问题、验证状态以及与 Chapter0 拆分方案的关系。

- [[02-PROJECTS/TileScape/游戏逻辑/分析-DDAV3场景反例与迭代选项-2026-09-13|DDAV3 场景反例与迭代选项]] — `DDA-V3-Test@cd3` 的历史静态矩阵；现行适用性见旧文档核对。

- [[02-PROJECTS/TileScape/游戏逻辑/方案-死局拓展及应用-2026-10-28|死局拓展及应用]] — 10 月 28 日主档已记录第一阶段实现及 EditMode 验证；Unity/设备、性能及数据平台验收仍未完成。历史交付不代表当前分支或线上状态。
- [[02-PROJECTS/TileScape/游戏逻辑/参考-磁铁战前道具表现与调参-2026-10-29|磁铁战前道具表现与调参]] — 原误放 TS Docs 的说明已从对话写入正文恢复；关联既有元素牌主档，参数与测试状态按历史边界读取。

- [[02-PROJECTS/TileScape/游戏逻辑/任务-DDAV3逻辑策略持续研究|DDAV3 逻辑策略持续研究]] — 六个研究目标与历史版本证据；补充2026-11-16活动策略接缝及后续入口，首版不接入活动调控。

- [[02-PROJECTS/TileScape/游戏逻辑/更新-DDAV3-dev逻辑与策略评估-2026-09-20|DDAV3 在 dev 的逻辑与策略评估]] — `dev@842093623` 的独立 V3 策略、回放/曲线/观测能力、风险与运行验证入口。

- [[02-PROJECTS/TileScape/游戏逻辑/核对-DDAV3旧文档与dev实现-2026-09-20|DDAV3 旧文档与 dev 实现核对]] — 旧评估、反例矩阵和持续主档在新版实现下的失效、保留与待验证项。

- [[02-PROJECTS/TileScape/游戏逻辑/评估-DDAV3逻辑与实现策略-2026-09-11|DDAV3 逻辑与实现策略评估]] — `DDA-V3-Test@9be` 的历史基线；当前 dev 请使用 9 月 20 日评估与核对文档。

- [[02-PROJECTS/TileScape/游戏逻辑/任务-DLC全链路梳理与维护|DLC 全链路梳理与维护]] — DLC 唯一长期主档：启动/Home/画廊/解锁/Endless/活动全链路、当前配置、差距与验收入口

- [[游戏逻辑/设计-活动DLC扩展框架-2026-08-25|活动 DLC 扩展框架]] — 活动内容按基础包 / DLC 投递、请求下载校验开启链路与展示门禁的讨论稿
- [[游戏逻辑/设计-风车Shuffle单组保底-v1|风车 Shuffle 单组保底]] — 局内风车道具：仅定向保证一个牌型可补齐，其余随机换位
- [[游戏逻辑/梳理-局内四道具表现与逻辑-v1|局内四道具表现与逻辑]] — 撤回、风车、手套、磁铁的玩家表现与底层行为
- [[游戏逻辑/梳理-新增障碍元素开发流程-2026-09-08|新增障碍元素开发流程]] — 新增 Blocker 障碍的逻辑 / 资源 / 落地三段式流程（元素牌开发任务执行手册）
- [[道具系统/手套道具MoveToOverBar表现层分析|手套 MoveToOverBar 表现层历史审计]] — `feat-new_movetooverbar_prop` 的提交、表现层与 0.1s 停留补丁；非当前代码结论
- [[02-PROJECTS/TileScape/游戏逻辑/梳理-HomeDLC与Endless最大关卡更新流程-2026-08-20|Home DLC 与 Endless 最大关卡更新流程]] — 2026-08-20 历史重启链路；当前行为以 DLC 长期主档为准
- [[游戏逻辑/梳理-Home章节解锁镜头预览流程-2026-08-21|Home 章节解锁镜头预览流程]] — 新章节末关预览、停留与首关回程镜头链路
- [[02-PROJECTS/TileScape/游戏逻辑/梳理-ActivityDLC现状与设计差异-2026-08-26|Activity DLC 现状与设计差异]] — 2026-08-26 FirstPay 试点历史静态对照；当前范围以 DLC 长期主档为准
- [[游戏逻辑/审计-音效实际使用与未接入项-2026-08-12|音效实际使用与未接入项审计]] — 已接入、替代和未接入音效的历史静态审计

## 代码与配置定位

- [[02-PROJECTS/TileScape/参考/核对-道具购买缺货跳商店与支付回流-2026-11-18|道具缺货、跳商店与支付回流核对]] — 本机购买弹窗→扣费失败路由、限时库存统一判定、Banner第0项及奖励完成关闭商城；标明与用户描述直购版本的差异，附源文件SHA-256和方法行号。

- [[代码框架/梳理-音效配置与播放链路-2026-08-24|音效配置与播放链路]] — AudioCfg、配置音量覆盖规则与 MT 对照
- [[游戏逻辑/梳理-Home普通关云层推进与镜头表现-2026-08-24|Home 普通关云层推进与镜头表现]] — Forest 1-50 节点、云层、角色与镜头表现，以及目标解锁节奏
- [[游戏逻辑/梳理-解锁动画时机调整-2026-08-24|解锁动画时机调整]] — 主界面关卡按钮、结算新障碍、局内道具教程解锁的飞行、特效与切换时序

---

## 📊 知识库仪表盘（Dataview）

> 需安装并启用 Obsidian **Dataview** 社区插件后生效。启用后下方表格会自动统计 `02-PROJECTS/TileScape` 下的所有笔记。

### 全部文档（按修改时间）
```dataview
TABLE type, status, date
FROM "02-PROJECTS/TileScape"
WHERE type
SORT file.mtime DESC
```

### 各分类文档数
```dataview
TABLE length(rows) AS 文档数
FROM "02-PROJECTS/TileScape"
WHERE type
GROUP BY file.folder
```

### 最近更新（Top 10）
```dataview
TABLE date, status
FROM "02-PROJECTS/TileScape"
WHERE date
SORT date DESC
LIMIT 10
```

### 待验证 / 待反馈
```dataview
TABLE type, status, verification, date
FROM "02-PROJECTS/TileScape"
WHERE contains(string(verification), "pending") OR contains(string(status), "needs")
SORT date DESC
```

### 代码逻辑沉淀
```dataview
TABLE type, status, verification, date
FROM "02-PROJECTS/TileScape"
WHERE type = "game-logic" OR type = "analysis" OR type = "tool"
SORT date DESC
```

### 设计草稿
```dataview
TABLE status, verification, date
FROM "02-PROJECTS/TileScape"
WHERE status = "draft"
SORT date DESC
```

### 属性约定

| 字段 | 用途 |
|---|---|
| `project` | 固定项目归属，便于跨项目检索时过滤。 |
| `type` | 文档类型：`index`、`reference`、`game-logic`、`analysis`、`spec`、`guide`、`tool` 等。 |
| `status` | 文档当前状态：`current`、`finalized`、`draft`、`needs-review` 等。 |
| `lifecycle` | 生命周期：`current`、`draft`、`historical`、`deprecated`。历史材料只标注，不直接删除。 |
| `verification` | 证据边界：静态梳理、已实施但待运行反馈、纯讨论稿等。 |

---

## 目录结构

```
02-PROJECTS/TileScape/
├─ _MOC.md              总入口（本文档）
├─ _项目概览.md         基本信息
├─ 代码框架/
│  └─ 代码框架总览.md   程序集 / 目录 / 关键类索引
│  └─ 梳理-GM工具注册与扩展链路-2026-08-26.md  GM 注册、面板与扩展边界
├─ GM工具/
│  └─ _MOC.md          新增规则与具体工具入口
│  └─ 规范-GM工具新增与使用规则.md
│  └─ 工具-屏蔽关卡动更开关.md
├─ 参考/
│  └─ Docs文档索引.md   TS 仓库 Docs/ + Doc/ 索引
│  └─ 快速定位与资源替换索引.md  路径、引用与资源替换入口
├─ 游戏逻辑/
│  └─ 设计-风车Shuffle单组保底-v1.md  风车单组保底规则
│  └─ 梳理-局内四道具表现与逻辑-v1.md  四道具表现与实际逻辑
│  └─ 梳理-HomeDLC与Endless最大关卡更新流程-2026-08-20.md  DLC 与 Endless 更新链路
│  └─ 梳理-Home章节解锁镜头预览流程-2026-08-21.md  章节解锁镜头预览链路
│  └─ 设计-活动DLC扩展框架-2026-08-25.md  活动 DLC 分包、门禁与展示设计讨论稿
```

## 待办 / 后续扩展

- [x] Docs/ 与 Doc/ 文档整理备注（见 [[参考/Docs文档索引|Docs 文档索引]]）
- [x] 多项目工作流与复现规范（见 Agent 工作流）
- [ ] 按需迁移高价值设计文档（参考索引中的迁移优先级）
- [ ] 补充具体模块文档（如编辑器、DDA、打点）

## 打点与 SQL

- [[02-PROJECTS/TileScape/参考/资源产销统计/分析-资源产销统计口径-2026-10-23|资源产销统计口径与 SQL]] — `report_item` 资源产出、消耗、净产出、期末库存及三份区间汇总 SQL；当前为待 TA 运行验证版本。
- [[02-PROJECTS/TileScape/参考/参考-TileScape打点字典工作簿索引-2026-09-24|TileScape 打点字典工作簿索引]] — 打点工作簿的 Sheet 路由、核心事件入口和 SQL/代码反查边界；明细附件已存入 `参考/附件/`。
- [[02-PROJECTS/TileScape/参考/参考-TA游戏分析SQL基础-2026-09-08|TA 游戏分析 SQL 基础]] — 当前常用 TA 数据源、事件语义、时间与新用户口径、查询骨架、筛选和复核清单。
- [[02-PROJECTS/TileScape/参考/分析-新用户关卡风险与首次挫败监控方案-2026-09-08|新用户关卡风险与首次挫败监控方案]] — 新用户关卡风险、首次挫败、复活和重试的分析设计。
