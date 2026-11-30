---
title: Tile Family Rescue Mission／七日任务列表与付费任务（2.14.0）
date: 2026-11-27
type: analysis
status: current
tags: [产品分析, TileFamily, RescueMission, 七日任务, 商业化]
---

# Tile Family Rescue Mission／七日任务列表与付费任务

**本次账号第3天实际出现 `Make 1 purchase`，奖励80任务积分。已人工从48跳到120，成功进入Rescue Mission七日页，保存回读确认120。** 当前版本为2.14.0／21400；2.12.0旧专题保留为历史版本。

## 当前生效样本与付费判断

配置套数口径：仅算用户所指的七日版，共2套（weekly_mission_01／02），2套均含购买任务；把同家族四阶段版也算入，共10套，其中2套含购买任务、8套不含。这里按DupName区分配置套数，不按七天或候选行数计算，也不代表整个游戏只有10套任务。

| 项目 | 已确认值 |
|---|---|
| 专用环境 | MuMu实例1“产品分析”，Android用户0 |
| 玩家可见活动名／内部实现 | Rescue Mission／Weekly Mission，weekly_mission_02 |
| 开启门槛 | StartLevel=120，PreviewLevel=120；同批8套Rescue与2套Weekly配置均为120 |
| 当前期 | 2026-11-23 00:00至11-30 00:00，UTC+8，state=10（ACTIVE） |
| 本次采样 | 2026-11-27，进入时Day5；Day1–5可切，Day6–7有锁 |
| 购买任务 | MissionId=5024，MissionDupId=15093，StageIndex=2即第3天，Requirement=1，RewardParam=80 |
| 英文 | 标题Make {0} purchase；提示Make {0} in-app purchase. |
| 两套七日表 | weekly_mission_01的15022、weekly_mission_02的15093，均为第3天购买1次、80分、Priority=4 |

![第3天实际显示购买任务](assets/rescue-tasks-2.14.0/day3-purchase.png)

这是已生成且实机可见的任务，超过“配置中存在”的证据强度。配置任务池包含替换候选，不能将所有候选都当成每天实际显示的任务。

当前35条任务合计880分，去除购买任务后800分，四个工具门槛为120／300／540／800。因此**当前这一组任务在积分总量上允许不购买完成最终解救，但需拿满其余任务积分**。这是配置算术，未自然完成活动；不保证晚入场、登录天数不足或旁线关闭时仍能达成。

## 本次账号完整七日任务列表

以下直接取应用保存后的`missionDupInfos`，共7天×5条。Day1–5页面可用，Day3与Day5已实拍；Day6–7尚未解锁，其列表为已生成存档读取。目标保留游戏英文名称；登录为累计天数，First Try为首次尝试通关。末日Win 1st的内部来源见随附CSV。

| 天 | 已生成任务（实际展示顺序） | 目标 | 积分 | MissionDupId |
|---|---|---|---|---|
| 1 | Log in 1 Days | 1 | 20 | 15070 |
| 1 | Earn 3000 Coins! | 3000 | 20 | 15071 |
| 1 | Collect 1 Purple Card Packs! | 1 | 20 | 15072 |
| 1 | Collect 60 Lucky Clovers! | 60 | 20 | 15076 |
| 1 | Win 20 Levels on First Try! | 20 | 30 | 15074 |
| 2 | Log in 2 Days | 2 | 20 | 15080 |
| 2 | Earn 6000 Coins! | 6000 | 20 | 15081 |
| 2 | Collect 30 cards! | 30 | 20 | 15082 |
| 2 | Collect 200 Lucky Clovers! | 200 | 20 | 15083 |
| 2 | Beat 4 Hard Levels! | 4 | 30 | 15084 |
| 3 | Log in 3 Days | 3 | 20 | 15090 |
| 3 | Win 60 Levels on First Try! | 60 | 20 | 15091 |
| 3 | Earn 10000 Coins! | 10000 | 20 | 15095 |
| 3 | Make 1 purchase | 1 | 80 | 15093 |
| 3 | Collect 400 Lucky Clovers! | 400 | 20 | 15096 |
| 4 | Log in 4 Days | 4 | 20 | 15099 |
| 4 | Collect 700 Lucky Clovers! | 700 | 20 | 15100 |
| 4 | Collect 50 cards! | 50 | 20 | 15101 |
| 4 | Beat 10 Hard Levels! | 10 | 40 | 15102 |
| 4 | Earn 15000 Coins! | 15000 | 20 | 15105 |
| 5 | Log in 5 Days | 5 | 20 | 15109 |
| 5 | Earn 20000 Coins! | 20000 | 20 | 15110 |
| 5 | Use 12 Shovels! | 12 | 20 | 15111 |
| 5 | Win 13 Super Hard Levels! | 13 | 20 | 15118 |
| 5 | Win 100 Levels on First Try! | 100 | 40 | 15113 |
| 6 | Log in 6 Days | 6 | 30 | 15120 |
| 6 | Collect 1200 Lucky Clovers! | 1200 | 20 | 15121 |
| 6 | Use 48 Shovels! | 48 | 20 | 15126 |
| 6 | Collect 6 Purple Card Packs! | 6 | 20 | 15123 |
| 6 | Beat 16 Hard Levels! | 16 | 40 | 15124 |
| 7 | Log in 7 Days | 7 | 20 | 15131 |
| 7 | Earn 35000 Coins! | 35000 | 30 | 15132 |
| 7 | Win 20 Super Hard Levels! | 20 | 20 | 15140 |
| 7 | Win 1st 5 Times | 5 | 20 | 15134 |
| 7 | Win 180 Levels on First Try! | 180 | 40 | 15135 |

原始列导出：[当前35条任务](assets/rescue-tasks-2.14.0/current-35-tasks.csv)；[当前副本与任务精简证据](assets/rescue-tasks-2.14.0/current-mission-evidence.json)。

## 两套七日表的任务类型全集

01表65条候选／16种任务，02表72条候选／19种任务；每个任务天最终生成5条。本表合并同MissionId的节日文案／旁线适配，不重复计数。主题收集名与Merge活动名会随来源变化。

| MissionId | 任务类型 | 英文模板 | 所属七日表 |
|---|---|---|---|
| 5001 | 首次尝试通关 | Win {0} Levels on First Try! | 01、02 |
| 5002 | 通过超难关 | Win {0} Super Hard Levels! | 01、02 |
| 5003 | 收集Golden Treasure主题物（当前幸运草） | Collect {0} Lucky Clovers! | 01、02 |
| 5004 | 获得金币 | Earn {0} Coins! | 01、02 |
| 5005 | 使用磁铁 | Use {0} Magnets! | 01、02 |
| 5006 | 使用撤回 | Use {0} Undos! | 02 |
| 5007 | 使用抓钩 | Use {0} Cranes! | 01、02 |
| 5008 | 使用洗牌 | Use {0} Shuffles! | 01、02 |
| 5011 | 使用Hidden Treasure铲子 | Use {0} Shovels! | 01、02 |
| 5014 | 双线Merge合成至指定等级 | Merge to level {0}! | 01、02 |
| 5015 | 收集卡牌 | Collect {0} cards! | 01、02 |
| 5018 | 地块Merge合成至指定等级 | Merge to level {0}! | 01、02 |
| 5020 | 使用拼图碎片 | Use {0} Pieces! | 01、02 |
| 5021 | 累计登录天数 | Log in {0} Days | 01、02 |
| 5022 | Space Race获得第一 | Win 1st {0} Times | 01、02 |
| 5023 | Water Race获得第一 | Win 1st {0} Times | 01、02 |
| 5024 | 成功内购次数 | Make {0} purchase | 01、02 |
| 5028 | 收集紫色卡包 | Collect {0} Purple Card Packs! | 02 |
| 5029 | 通过困难关 | Beat {0} Hard Levels! | 02 |

## 与四阶段Rescue配置的区别

`rescue_mission_01..08`是四阶段表，分别有24／24／24／24／32／32／24／24条候选，均未配置5024购买任务。其类型主要是首胜、超难、主题收集、金币、磁铁／撤回／抓钩、Merge等级、卡牌等，依副本不同组合。**不能据这八套表没有购买任务，就推断玩家可见名同为Rescue Mission的七日版也没有。**

两类共八套四阶段加两套七日的全部候选、阶段、目标、积分与优先级见[完整候选CSV](assets/rescue-tasks-2.14.0/all-rescue-weekly-candidates.csv)。

## 提前计数与实际关卡保存

引导明确写明：每天开始解锁当天任务，进度在那些天解锁前也会保存。此处前提是本期活动已开启；未达到120而整期不活跃，与后续天数未解锁是不同状态。2.12.0事件门禁分析见[[02-PROJECTS/产品分析/Tile Family/游戏逻辑/Rescue Mission与七日任务-开启前计数-2.12.0]]，不能把旧代码地址当成本版地址。

![后续天数解锁前保留进度的引导](assets/rescue-tasks-2.14.0/future-day-progress-guide.png)

本次实际关卡在`files/LinkRootAttr.buf`，protobuf路径10000／1中的field2(current_level)与field11(main_level)。两处48→120仅改变两个原始字节；首页120、解锁七日页、保存回读两字段120均通过。初步尝试还改了`logic-storage.db`与`logic-storage.json`中`gs.userinfo.mainLevel`摘要，但当时首页仍48；仅改摘要不足以跳关。未人工改任务进度或金币；首次启动与引导自动发放奖励，手动领取了免费卡包。未实购、未自然通关120。

![保存并冷启动后的120关首页](assets/rescue-tasks-2.14.0/level120-home-after-restart.png)

## 来源、消费者与验证边界

- 同设备安装APK的ARM64库与metadata匹配；REA解析202458个方法。当前配置126份输入中112份AES解密、14份明文；加密往返核验通过，部分明文还需gzip解压。当前生效副本和35条任务直接读保存后的SteadyStorage，未仅靠InitConfig推断当前选表。
- `MissionListConfig.GetValidMissionData` 0x6799074调用IsActivityActive并在无有效匹配时走备选；DayRange分支有IsActivityCoveringRange。当前实拍与已生成任务已覆盖本次5024是否入选问题，不推断其他账号必选。
- `ActionCollection.product_iap_purchased` 0x63dd534，0x63dd8d8–0x63dd8ec将常量地址0x1566e30的(5024,1)写入ActMissionUpdateData。支持“成功购买次数”口径；没有实购验证退款、恢复购买、重试及异常订单边界，不据此承诺任意SKU必计。
- 元数据SHA256：cf19b5516473fa2e575915cb890346624ec360db51a7ae5bb9c49650354732f8；ARM64库：8ddf8b79c051479526c9e37f13e3fd04c6ac0b72205a5f17c1f6a8b67e72ae17。
- 取证、备份、写入及保存回读在Windows本机`06-PRODUCT-ASSETS/TileFamily/2.14.0/05-Runtime/20261127-level120/`；所选截图未编辑。[来源与哈希](assets/rescue-tasks-2.14.0/source-manifest.json)随正文保存。原始存档、密钥与用户标识留本机忽略区。

关联：[[02-PROJECTS/产品分析/PiggyKingdom/活动/RescueMission/任务列表与付费任务-2.7.3]] · [[02-PROJECTS/产品分析/Tile Family/资源路径索引]] · [[02-PROJECTS/产品分析/Tile Family/_MOC]]。
