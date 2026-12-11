---
title: TileFamily Rescue Mission任务完成横幅的条件与时机
date: 2026-12-09
type: analysis
status: current
verification: static-native-verified
tags: [产品分析, TileFamily, RescueMission, WeeklyMission, 横幅]
---

# Rescue Mission任务完成横幅的条件与时机

**普通任务更新使一条任务首次从进行中变为已完成时，创建任务完成横幅；资源准备好后进入共用队列，逐条播放。无需先领取奖励，所查横幅链路没有回首页门禁或固定冷却。** 来源为2.14.0／21400同构建ARM64与metadata，未做本轮实机横幅录像。

玩家可见七日版Rescue Mission对应`WeeklyMissionLiveEvent`；四阶段版为`RescueMissionLiveEvent`。两者在本专题的状态转换、提示队列及动画组件上基本相同。

## 出现条件

| 环节 | 已核条件／行为 |
|---|---|
| 活动资格 | 普通任务事件接收协程要求活动状态为`ACTIVE=10`；未启用、预览、未激活、超时和关闭均不进入实际更新 |
| 匹配任务 | 遍历本期已生成的任务字典，匹配`MissionId`；当事件来源和任务来源字符串均非空时，还要求任务来源字符串包含事件来源 |
| 首次完成 | `State==Progress(0)`且更新后的`MissionNumber>=Requirement`，才改为`Finished(1)`并执行横幅回调 |
| 重复行为 | `Finished(1)`或`Claimed(2)`不再触发同一条任务的完成回调；未达目标只更新计数，不弹完成横幅 |
| 领取奖励 | 不作为前提；状态改为Finished后即调用提示，领奖属于后续流程 |
| 页签／阶段 | 普通更新与完成回调没有当前页签、StageIndex、当天是否解锁、是否已打开活动页的过滤；因此不能把这些条件当成横幅的必要条件。后续天任务的实际曝光仍未实拍 |
| 资源 | 先预热对应UiType的资源映射，再创建提示Prefab；加载错误或未取得有效提示组件时，不能正常入队 |

核心判断可简化为：`活动ACTIVE → 匹配任务 → 更新进度 → State为0且进度达标 → 写State=1 → 发起横幅`。同一事件可能同时完成多条已生成任务，各自生成提示；队列没有按任务ID去重或每日次数限制的分支。一次提示按单条任务状态防重，不是整期只弹一次。

## 触发时机与播放顺序

1. **普通行为事件更新时触发。** 不是等用户进入活动页或点领取才生成提示。通关、购买、资产增减和登录来源分别见下文；未列出的任务上游不据此推断精确触发帧。
2. **通关链在关卡结束事件中发送。** `Init`将`OnLevelEnd`注册到`LevelFinish`和`LevelFail`；`OnLevelEnd`先更新活动结算，再调用`SendData`。`SendData`先要求成功，首胜任务还要求`LevelPlayCount==1`，分别发送5001／5002／5029的+1。因此本次通关任务的触发点是成功的关卡结束事件处理，不是首页弹窗Flow。
3. **异步准备资源，再入队。** `OpenArtTipsPrefab → PrepareAndEnqueuePopup → WarmMapper → PrepareAndEnqueuePopupCore → TaskCompletePopupQueueManager.Enqueue`。这意味着任务完成与横幅第一帧不保证同帧；耗时受资源准备与已有提示影响。
4. **按实际入队顺序逐条播放。** 队列非处理状态时立即启动处理协程；正在播则追加队尾。当前提示协程结束后才处理下一条，没有并排叠播，也没有额外固定冷却。异步资源准备可能影响入队先后，不能把字典遍历顺序直接当成最终曝光顺序。
5. **展示及清理。** `PlayShowAnim`同时启动进度条动画并播放showAnimation，后者完成后额外等待约0.083秒，再结束并释放提示。进度子动画先等待约0.49秒，进度推到目标后等待约0.1秒，再播图标切换动画。总展示时长还取决于动画资源，不能把这些等待值当成整个横幅时长。

所查任务接收、创建和队列层没有“必须回首页”“等待结算页关闭”“活动页面关闭后才弹”的判断。**这是代码调度结论，尚不能等同于实机精确曝光帧、覆盖层次或所有场景无遮挡。**

## 非通关任务：购买、资产与登录

以下均指发送进度的时机；只有匹配的进行中任务因此达标，才生成完成横幅。

| 任务 | 已核进度发送点 | 与界面／动画的关系 |
|---|---|---|
| 购买5024 | `IAPPurchaseDealer.DoSuccessWithReceipt`执行`product_iap_purchased`；该Action更新购买记录后发送5024、+1 | 不以关闭商店为触发点。发送指令在该函数`_add_reward`之前，但异步事件、资源准备和队列使实际曝光未必早于奖励动画 |
| 获得金币5004 | `MissionListConfig.AssetChanged`收到资产100的正增量，按增量发送5004 | 金币变化时处理，无等关卡结束／回首页条件 |
| 使用磁铁5005、撤回5006、抓钩5007、洗牌5008 | 资产503、502、506、515出现负增量时，分别发送对应任务+1 | 对应道具扣减事件时处理；本消费者按一次事件+1，并非取负增量绝对值 |
| 收集紫色卡包5028 | 资产14003出现正增量时，发送5028及该增量 | 卡包入账事件时处理，不能把它等同于开包动画结束 |
| 登录5021 | `UpdateLoginDays`比较保存日期与游戏时间的`yyyy-MM-dd`，不同则发送5021、+1 | `WeeklyMissionLiveEvent.Login`调用检查并安排次日检查；不是打开任务页触发，也不是每次登录均加1 |

购买路径的顺序证据：`DoSuccessWithReceipt`的`Pigat.DoAction`在0x692cf34，后续才有`IapBuySuccess`事件0x692cfa8；`product_iap_purchased`在0x63dd8d8读取常量(5024,1)，0x63dd968调用任务事件，0x63ddafc才调用`_add_reward`。这里描述的是成功落账路径，不代表点击购买、取消或失败也完成任务；退款、恢复购买、重试和所有SKU边界未经实购验证。

资产消费者为`<AssetChanged>d__27.MoveNext` 0x679bc84；金币分支0x679bfe4，道具分支0x679bd08／0x679bdc8／0x679bf3c／0x679c098，紫包分支0x679c148。登录检查0x6797720、Weekly登录0x675dd4c、次日调度0x6797574；使用游戏时间，不能直接写成玩家本地零点。

## 界面限制复核

**在本次核对的横幅调度和UI加载链中，未发现按当前界面名称设置的禁弹名单，也未发现等待商店、活动页、结算页关闭的条件。** 可确认的是它不统一等回首页再发起；尚不能保证任意覆盖层下都能看见。

- 继续检查了`ToyActService.Act`、`WaitForAct.MoveNext`、`IArtPrefab.Open`的实际泛型协程、`UiLogic.OpenPrefab`和两个UI拦截器。该链负责分发、等待资源、挂接对象及回调，所查分支未见上述页面门禁。
- `UiLogicInterceptor.OnPrefabDidOpen`只对根对象具有`IPopup`组件的对象调用`PopupManager.Show`；不能因为项目中存在通用弹窗栈，就直接推定任务横幅受其全部规则约束。
- 原包Rescue Mission资源中，与横幅类匹配的根`Task`对象组件为Transform、`ArtMissionItemTipsPrefab`、`SortLayerOrderHelper`、`UiLogic`与SortingGroup；SortingGroup配置Order=3000，`UiLogic.sceneActiveObjects`为空。该值仅是资源配置，不足以证明对所有其他画布／原生支付界面的遮挡关系，也未穷尽运行时动态加组件。
- 共用任务提示队列仍仅见逐条等待；资源加载与队列占用是已确认的延后因素。活动非ACTIVE、任务未达标／已完成和同步进度空回调属于业务条件，不是禁弹界面。

此项是静态链路复核，未执行购买、未录像逐界面测试。操作系统支付页面覆盖游戏时的实际可见性、切场景中断及不同弹窗的遮挡关系，均保留为未验证项。

## 例外与不出现的情况

- **合成进度同步完成不一定弹。** 两版的`UpdateSpecificMergeTask`同步已有合成进度时，给`UpdateMissionTargets`传入空回调：可改为Finished并更新图标／上报，却不会由这条同步路径调用横幅。普通任务事件是否触发另行判断。
- **重新打开页面不等于重新触发。** 已完成任务的状态门禁会阻止再次调用此完成回调；本链未见“未看过横幅”的持久化补播标记。
- **完成先于加载。** State在发起异步资源准备前已写为Finished；资源失败不能据此承诺下次进度更新自动重试横幅。
- **特殊图层不是资格限制。** 准备完成后比较MissionId字符串`5013`，命中时递归设layer=7，其余设layer=0；不因此过滤任务，也不据此判断实际前后遮挡。

## 代码与证据索引

本机原始根：`D:/LibraryG/06-PRODUCT-ASSETS/TileFamily/2.14.0/`；以下地址均属于本版，未混用2.12.0地址。

| 环节 | 七日版／共用 | 四阶段版 |
|---|---|---|
| ACTIVE门禁 | `<UpdateMissionData>d__83.MoveNext` 0x6768944，0x676899c比较10 | `<UpdateMissionData>d__68.MoveNext` 0x6796d00 |
| 遍历及进度写入 | `UpdateMissionData` 0x675fd2c | 0x676f248 |
| 0→1完成判定 | `UpdateMissionTargets` 0x675fb88 | 0x676f0c4 |
| 完成回调 | `<UpdateMissionData>b__0` 0x67614b8 | 0x678ee34；动画起始进度取旧值与上阶段目标的较大者 |
| 创建提示 | `OpenArtTipsPrefab` 0x675b37c | 0x676b0c4 |
| 资源准备／入队协程 | 0x6767ce4／0x6767f98 | 0x6796024／0x6796304 |
| 同步合成进度的空回调 | `UpdateSpecificMergeTask` 0x675f9cc，0x675fae0置x2=0 | 0x676ef08，0x676f01c置x2=0 |
| 共用提示队列 | `Enqueue` 0x682fa14；`ProcessQueue.MoveNext` 0x682fe50 | 同左 |
| 共用横幅动画 | `ArtMissionItemTipsPrefab.PlayShowAnim.MoveNext` 0x30b27c8；`PlayProgressAnim.MoveNext` 0x30b25a4 | 同左 |
| 通关输入 | `ToyActivityV2ControllerDependency.Init` 0x68fbc88；`OnLevelEnd` 0x68fc3fc；`SendData` 0x68fd140 | 共用事件源 |

取证文件：`04-ReverseEngineering/mission-banner-extract.py`、`mission-banner-*.txt`、`mission-banner-calls.json`、`mission-banner-xrefs.json`、`mission-banner-bindings.json`。方法槽核对确认LevelFinish/LevelFail绑定OnLevelEnd、Weekly监听UpdateMissionData、队列泛型为Enqueue/Dequeue；枚举原值从metadata默认值区读取。直接调用交叉引用不覆盖全部泛型及间接调用。

ARM64 SHA256：`8ddf8b79c051479526c9e37f13e3fd04c6ac0b72205a5f17c1f6a8b67e72ae17`；metadata SHA256：`cf19b5516473fa2e575915cb890346624ec360db51a7ae5bb9c49650354732f8`。

REA打开本版ELF并核对摘要成功；深度反编译因provider_unavailable未取得伪代码，能力探测误用了旧版地址且无分析产物，不作为业务证据。业务结论全部由本版metadata定位后，用已有Capstone／pyelftools读取ARM64指令。诊断保留于`mission-banner-rea-evidence.json`（Evidence `ev_80deb35d90ee00344c89e7201462c6dd5c3656ce58f2db19887fbafed0c37e87`）。本轮未改账号或连接设备，未证明当前线上版本／账号仍采用同样实现。

## 关联

- [[02-PROJECTS/产品分析/Tile Family/_MOC]]
- [[02-PROJECTS/产品分析/Tile Family/游戏逻辑/Rescue Mission与七日任务-任务列表与付费任务-2.14.0]]
- [[02-PROJECTS/产品分析/Tile Family/游戏逻辑/Rescue Mission与七日任务-开启前计数-2.12.0]]
- [[02-PROJECTS/产品分析/Tile Family/资源路径索引]]
