---
title: Piggy Kingdom Merge 系列活动与历史清单
date: 2026-11-19
type: research
status: current
lifecycle: current
aliases: [Piggy Kingdom 二合活动清单, Merge Joy, Merge系列历史]
tags: [产品分析, PiggyKingdom, Merge, 活动]
---

# Piggy Kingdom Merge 系列活动与历史清单

**独立全期画册入口：** [Joy](MergeJoy/资源图册.html) · [Fantasy](MergeFantasy/资源图册.html) · [Feed](MergeFeed/资源图册.html) · [Wonders](MergeWonders/资源图册.html) · [Adventure](MergeAdventure/资源图册.html)。12/11按用户指定Docs模板重整，46个当前主题逐期列位，实际界面、直接引用图片和尺寸分列；缺项留空。统计与补图边界见[[02-PROJECTS/产品分析/PiggyKingdom/活动/二合资源图册索引]]，下方旧对照台保留历史状态。

在 Android `2.7.3 / 203` 包内，活动模板和默认排期共同收录了 **5 个 Merge 玩法入口**。Merge Joy 对应 `mergemini`，Merge Fantasy 对应 `mergeani`，各有自己的棋盘和主题轮次。Milk Farm、Chick Feast、Piggy Spa 则是同一个喂养活动在不同场景使用的三种标题。公开资料还留下了 2024 年的水下 Merge Wonders，以及 2026 年的 Labor Day Woodland Merge 宣传卡。

## 五种活动的基础玩法

这里按玩家的一轮操作区分玩法。尺寸用「列 × 行」，Adventure 列阶段棋盘尺寸，Feed 和 Fantasy 同时列总盘与单屏。

| 活动 | 主关供给与产物 | 合成目的与空间推进 | 主要奖励目标 |
|---|---|---|---|
| Wonders（20） | 打关攒箱子，开箱得到来自不同物品链的材料。按当前订单选择要合成的物品。 | 将订单列出的一个或多个指定物交付，取得开格进度（heal），在 7×9 固定盘上逐步开放灰格；卖出物品也可腾位，并按物品配置贡献进度。 | 开格可取得盘面预置的奖励箱。第 63 格放终点奖励物 20008。全盘开放后还有 Merge Master 排名入口，继续做订单可争排名。 |
| Joy（37） | 打关获得投放次数。在棋盘底部点击，有暂存物就先取出一件，否则用 1 次投放生成一件主链 Lv.1。 | 两件同级主链物合成。合成落点四邻的全覆盖退为半覆盖，再用同 ID 棋子合开；始终在同一张 6×8 盘内。 | 首次合出 Lv.8–12 有阶段奖励，Lv.12 为终奖；高阶合成还产出金币、帽子两条奖励链的物品。 |
| Adventure（44） | 打关得镐，点可挖地块产出物品；不同地块的可挖次数、产物组合可不同。 | 合出当前阶段指定的历史物品即达到钥匙条件，可进入下张盘。共五段，第 1 段 5×6，后四段各 6×8；前四段的合成目标依次为 Lv.8、10、11、12。切段时可拖动的盘面物品进入暂存。 | 末段目标 Lv.13，主活动有终奖；合成相关积分另有 15 档奖励。 |
| Fantasy（45） | 打关得工具，花 1 工具点击地块采集主链材料，并按采集次数附送饲料。钥匙开更多地块可提高每次采集产量。 | 主链首次合到 Lv.5–11 依次解云。7×12 总盘、7×7 单屏，后段按 2／2／1 行上移。另可把饲料合到 Lv.5，喂动物后取 4 件动物链初级物品。 | 主链 Lv.12 对应终奖；饲料、动物产物和图鉴提供并行收集目标。 |
| Feed（51，含 Chick Feast） | 打关得主题饲料。Chick Feast 中用玉米点喂小鸡，直接产主链物。生产有四档，初档出 1 件 Lv.1，最高档一次出 Lv.1×2、Lv.2×1、Lv.3×1。 | 主链首次达到 Lv.6–12 的指定目标，依次解云。7×14 总盘、7×7 单屏，Lv.8／10／11 向上移 3／2／2 行。 | 主链共 13 级，Lv.13 对应终奖。Milk Farm、Chick Feast、Piggy Spa 是本玩法的主题。 |

**证据。** 两版本五个基础表的棋盘数据一致。2.7.4 原表位于 `06-PRODUCT-ASSETS/PiggyKingdom/2.7.4/04-ReverseEngineering/merge-inventory/`。Wonders 对照 `mergeconfig` 的 chest、task、cell、rareElement，英语引导及 `MergeDM.SubmitTask / FindAndHealBlock / SellElement / CheckAndStartRankMode` 签名；[106 关入场棋盘](../assets/activity-loading-20261124/wonders-board.png)可见 7×9 和顶部订单。各分表开格门槛可不同。Adventure 对照 `mergedig2config`、英语引导、2.7.3 的 `MergeGame.InitBoard / CheckAndCompleteStage / NextStage / ShelfCell`。按行顺序解析得到五段，两个 id 为 -4 的标记分别结束第 4、5 段。Feed 对照 `mergefeedconfig.grassOutputs / cloudGoals / rewards`、`MergefeedGameView.OnClickFarmPlantItem` 与手机画面。Fantasy、Joy 的方法与实拍见下文既有专题。以上为包内默认行为，除已注明截图外，未连续实玩五种活动至终奖；Adventure 缺本批入场实拍。

## 玩法与主题库存

### 跨活动期次与资源图册

2.7.4包内增量和场景29／30实物见[[02-PROJECTS/产品分析/PiggyKingdom/活动/MergeJoy/资源与版本改动-2.7.4|二合资源与版本改动]]（12/11复核）。相对2.7.3没有新增独立二合玩法，Joy的`scenes_new`由28增至30；场景30为圣诞冬日动物素材。本次两主题10包、155张Sprite在该报告独立交付，尚未重建下方历史对照台的37／46统计。

[按活动、轮次与场景查界面和资源](二合界面对照台.html#atlas)。2.7.4 主配置选用的场景数组共 46 行。用场景行的地图、物件、UI、入口和场景编号对照归档主题包，37 行至少有一个对应包实物。整页实拍、主题包内预制体及玩法级共用界面分列。包内组件按层级展示，尺寸标为 Unity 局部尺寸差；图像单列 Sprite Rect，Joy 原图册另有导出像素和 PPU。配置列明的轮次只用于索引。

| 活动 | 场景配置 | 有对应主题包 | 界面样本或边界 |
|---|---:|---:|---|
| Joy | 30 | 25 | 场景 28 音乐／29 秋日分别对应 2.7.4 明列的 51／52 轮。接入 TS 和 LG 既有图册的 273 条 Sprite 记录，音乐结束态保留历史图片入口，秋日有六张本地实拍。 |
| Feed | 3 | 3 | Milk Farm、Chick Feast、Piggy Spa 均有对应入口包，Chick Feast 有主棋盘实拍。 |
| Fantasy | 9 | 5 | 场景 1、4、5、6、7 有本批主题包；场景 11 有葡萄农场主棋盘实拍及历史图片入口。 |
| Wonders | 3 | 3 | 三个场景都有主题包；106 关实拍留在玩法级，场景号待核。 |
| Adventure | 1 | 1 | 主题 1 的五组部件、此前核实的五个活动面板和节点图片引用可分别查看，完整实拍待补。 |

本轮从 2.7.3 的 bundleconfig 选取 88 个有清单项的分主题包，逐包比对长度、清单摘要并记录本地 SHA-256。另复用 Adventure 六包和 Joy 旧专题。Joy 来源对应 TS 的 Docs/ActivityMigration/MergeTwo/参考资料/MergeJoy-2.7.3/资源图册-2.7.3.html 与 LG 的[专项图册](MergeJoy/资源图册-2.7.3.html)，两份的 273 行明细和整合采用的图页数据已比对一致。[下载与校验记录](../../../../06-PRODUCT-ASSETS/PiggyKingdom/hot-update/20261201-theme-atlas/sources.json) · [逐包对象清单](../../../../06-PRODUCT-ASSETS/PiggyKingdom/hot-update/20261201-theme-atlas/objects.json)


早期版本曾把当时缺整页预制体的 15 项页面／浮层增加为「组合示意」。Adventure 主棋盘用 2.7.4 默认配置中的阶段分隔行计算空网格，配上原始道具 Sprite；五段可切换，积分页可按 `progress` 表查询 15 档门槛与奖励。合成链、积分、阶段切换等页面的绑定控件来自 2.7.3 页面类。网格不含实际关卡预置，示意中的位置、留白和页面导航为研究用排版。当时其余 18 项使用已解析的预制体线框。12 月 1 日补齐 Adventure 五个面板后，33 项中有预制体的增至 23 项，另有 10 项为组合示意。

[离线界面对照台 · 页面目录](二合界面对照台.html)以包体和代码为主证，图片作独立对照。按玩法分别计算首页、主界面、独立弹窗和有证据的浮层，共 33 项（Feed 6、Joy 6、Fantasy 6、Wonders 8、Adventure 7，含各自关联的共用面板）。有预制体显示初始布局线框，有托管代码显示字段及方法内的引用；代码签名不能确定像素位置。2.7.4 本机已下载的 `ui_merge_v7` 确认 Wonders 的棋盘、帮助、说明、排行、商店、结算六个面板。2.7.3 历史下载的通行证面板与 2.7.4 包内 `passPanelType` 交叉显示，保留各自来源。已核通行证任务类型为 20、37、45、51。

早期核查未在当时的本地资源中定位 Fantasy 和 Adventure 的主棋盘。Adventure 的后续热更新取证见下文，Fantasy 的整页预制体仍待定位。2.7.4 原始资源分包分别有 `icon_home0_mergeani_1/2`、`icon_home0_mergedig_1` 和 `icon_prop_mergedig`，已按 Sprite 对象及纹理依赖提取用于核对。Fantasy 的主棋盘、帮助、图鉴、结算，以及 Adventure 的主棋盘、帮助、合成链、积分、下一阶段、结算均有 2.7.3 页面类证据。UnityFS 资源扫描未完整解析所有归档，以上仅限已核材料。

**Adventure 热更新实物（2026-12-01）。** 2.7.3 的 bundleconfig 将 Mergedig2DM 指向 ui_mergedig，预加载表列有五个活动面板。按该配置从产品 Android CDN 取得主包 ui_mergedig_v1 及同主题的 UI、棋盘、物件、场景和入口五个 v2 包，逐包核对长度及清单提供的摘要字符，并记录完整 SHA-256。[下载清单与校验记录](../../../../06-PRODUCT-ASSETS/PiggyKingdom/hot-update/20261201-adventure/provenance.json) · [预制体与 Sprite 名称清单](../../../../06-PRODUCT-ASSETS/PiggyKingdom/hot-update/20261201-adventure/inventory.json)

[Adventure 对照页](二合界面对照台.html#adventure)可查看主棋盘（49 节点）、帮助（55）、合成链（18）、下一阶段（14）和结算（22）的原始预制体线框。主棋盘另可选 76 节点的挂点组合，包含棋盘框和四层主题场景。场景挂点见 2.7.3 的 MergeGameViewBase 加载方法；组合采用静态布局，棋盘按 BoardParent 原点对齐。图库可查看六个包各一件原始 Sprite。积分有页面类、奖励表、mergedig_progress 和 mergedig_score_text 组件，本批六包未定位独立积分面板。实际遮挡、动画、设备适配和本账号是否加载同一批资源，仍待运行画面验证。

**Adventure 节点与图片引用。** 在上述六包中遍历五个面板及六个主题预制体，读取组件的 m_Sprite 和 m_Texture，再用其文件号和对象 ID 匹配目标对象，共解析出 34 件不同图像。主棋盘 1 个节点、帮助页 3 个节点的图片指针指向这六包以外。对照台支持按页面或节点查看，并从素材定位至一个已核引用节点。同一图像可以有多个使用节点。[节点、字段与目标对象清单](../../../../06-PRODUCT-ASSETS/PiggyKingdom/hot-update/20261201-adventure/panel-image-references.json)

对照台的「包体布局」按 RectTransform 的父子关系、锚点、轴心、位移、缩放和二维旋转绘制静态线框。五个 2.7.4 首页入口均已解析。Joy 还核到 2.7.3 历史下载包 `ui_mergemini_v1` 的主界面（35 节点）、帮助（30）和结算（16）三个预制体，主界面包含 BoardParent、TargetGroup、CountdownParent 和 passEntranceParent。根面板拉伸时以所选父矩形演算；渲染顺序、脚本注入的主题资源及运行时动画仍需单独核验。Feed 的 190 × 251 是首页入口的本地布局单位；Chick Feast 主棋盘的主题主面板尚未定位。

[离线界面对照台](二合界面对照台.html)可切换五种入口。2.7.4 分包中 Feed、Joy、Fantasy 各有 17 个入口 GameObject，Wonders、Adventure 各 18 个，按根对象和 Transform 子级遍历计数。2.7.3 热更程序集的 REA 托管成员结果（`ev_658129504a4fe3700622c4695324ba0ab97dd03424d75d6874bffa8eda099946`）显示 Feed、Joy、Fantasy、Adventure 的 `OnBtnPressed` 均含 `ClickEntrance` 调用点。Wonders 此处只展示旧包签名证据。网页内可查看来源、IL 偏移和对象 ID，图片与不同版本的证据独立标记。截图测量结果使用原图像素。

2.7.4／204 另按资源实物复核：从主 APK 的 Unity ResourceManager 取五个活动模板的首页入口路径，再按文件和对象 ID 逐个在同版 UnityDataAssetPack 分包找到对应对象。`prefabs/ui/home_item_` 后缀分别为 Wonders 的 `merge`、Adventure 的 `mergedig`、Joy 的 `mergemini`、Fantasy 的 `mergeani` 和 Feed 的 `mergefeed`。五项均有独立排期记录。此处核验范围为入口对象与配置，未逐件清点每期棋盘美术。

| 游戏内英文名 | 活动标识 · 默认配置 | 玩法识别点 | 包内场景与明确指定的轮次 |
|---|---|---|---|
| **Merge Joy** | `mergemini` · `MergeMiniConfig` | 放置物品，在棋盘上二合推进奖励 | `scenes_new` 有 28 个场景，其中 27 个配置指定轮次 25–51。场景 2 未填轮次。旧 `scenes` 有 25 个场景。 |
| **Merge Fantasy** | `mergeani` · `MergeAniConfig` | 用工具采集、二合，推进解云、开地及动物支链 | `scenes_new` 有 9 个场景，覆盖轮次 34–42。旧表有 7 个场景。图鉴主题线索包括薰衣草与羊毛、马戏团、珊瑚与宝藏、南瓜与幽灵等。[[02-PROJECTS/产品分析/PiggyKingdom/活动/MergeFantasy/逻辑与配置-2.7.3#7. 主题变化与“本期”确认边界\|9 个场景的图鉴品类]] |
| **Merge Wonders** | `merge2` · `MergeConfig` | 开箱获得物品，以二合产物推进任务 | 3 个场景合计覆盖轮次 26–80。2024 年版本说明提到水下主题，尚无法对应到场景编号。 |
| **Merge Adventure** | `mergedig2` · `MergeDig2Config` | 用镐挖出物品，合成拿钥匙进入下一阶段 | 1 个场景配在轮次 26、28、30、32、36、40。包内还有 `MergeDigConfig`，与 `MergeDig2Config` 的同名字段中只有棋盘表有差异。现有排期只列 `mergedig2`。 |
| **Milk Farm / Chick Feast / Piggy Spa** | `mergefeed` · `MergeFeedConfig` | 点动物喂养以取得新物品，再继续合成。通用提示使用 Merge Feed。 | 轮次 1 对应场景 1 Milk Farm，轮次 2 对应场景 2 Chick Feast，轮次 3 对应场景 3 Piggy Spa。 |

Merge Joy 的轮次可用来定位历史截图和素材。轮次 25、26、27 分别指向场景 3、4、1，轮次 28–51 依次指向场景 5–28。场景 23–28 的表内 ID 为 1023–1028。英文文本确认了统一入口标题，逐个场景的玩家可见主题名仍待取证。

喂养玩法另有 `mergefeed_title_4` 等文案键，缺少对应的英文文本和场景行。第四个主题的名字及上线情况未知。

2026-12-01，用户反馈手机上已开启 **Chick Feast**。回查 2.7.3／203 英文表，`mergefeed_title_2` 为 `Chick Feast`，缺少喂养材料时提示 `Not enough corns.`。包内 `MergeFeedConfig` 和 `MergeFeedConfig_1` 均将场景 2 的地图、入口、棋子和界面资源编号设为 2。表内 `openRounds=[2]` 是旧包默认映射，手机本期轮次和配置版本待核。同日 MuMu「产品分析」实例运行 2.7.4／204，首页为 53 关，本地 AutoP 缓存为 `mergefeed_on="false"`、`mergefeed_start="{}"`、`mergefeed_config="null"`。本次仅核对落盘值；此前 106 关的实测记录属于 Merge Wonders。

**Merge Progress**（`mergepass`，付费项显示为 Merge Pass）是随部分 Merge 玩法出现的双轨进度，**Merge Master** 是排行标题。默认排期未为两者列出独立 Merge 场次。[App Store 内购列表](https://apps.apple.com/us/app/piggy-kingdom-match-3-games/id1635337354)

## Chick Feast、Fantasy 与 Joy 的棋盘推进

尺寸均按「列 × 行」。Chick Feast 与 Fantasy 各有一张预置长盘，屏幕显示其中连续 7 行。首次解锁当前云目标指定的主链物品时，指定白云格打开、下一批指定黑云格转白；到分段节点才向上推进可见范围。Joy 在同一张盘上通过合成逐格打开空间。

| 玩法 | 整张盘 / 单屏 | 按主链等级推演的可见行，自底向上编号 |
|---|---|---|
| Chick Feast（Feed 场景 2） | 7×14 / 7×7 | 初始第 1–7 行。Lv.6、7 解云；Lv.8 上移 3 行至 4–10；Lv.9 解云；Lv.10 上移 2 行至 6–12；Lv.11 上移剩余 2 行至 8–14；Lv.12 处理最后一批云，已到顶。 |
| Fantasy | 7×12 / 7×7 | 初始第 1–7 行。Lv.5–8 依次解云；Lv.9 上移 2 行至 3–9；Lv.10 上移 2 行至 5–11；Lv.11 上移 1 行至 6–12。 |
| Joy | 6×8 / 6×8 | 共 48 格，默认开局底行 4 格为空。成功合成使落点四邻的全覆盖格退为半覆盖，把同 ID 的自由棋子拖入半覆盖格即可与底物合成。全程沿用这 8 行。 |

Chick Feast 画面的 `Stage: 4/13` 对应顶部物品进度。包内另有 7 个云目标，按默认配置可产生 3 次可见范围变化。第一个云目标虽填了移动 1 行，但未标段末或末行，故 Lv.6 不移盘。段末未填正数时，Feed 方法取 7 行再以剩余行数封顶；据此 Lv.11 剩 2 行，Lv.12 剩 0 行。两款长盘在移出底行前都会逐格检查，格顶可拖动的物品进入暂存，重叠可见行的棋子保留位置。

**来源与验证范围**　2.7.3 与 2.7.4 的 `mergefeedconfig`、`mergeaniconfig`、`mergeminiconfig` 及各自 `_1` 表，逐份比对两个版本的 `board` 和 `cloudGoals`。2.7.3 方法体定位为 `MergefeedDM.TryApplyCloudGoalsOnUnlock`（0x06001320）、`MergeGame.MoveBoard / ShelfCell`（0x06001E03 / 0x06001E15）；Fantasy 与 Joy 的方法证据分别见 [[02-PROJECTS/产品分析/PiggyKingdom/活动/MergeFantasy/逻辑与配置-2.7.3]]、[[02-PROJECTS/产品分析/PiggyKingdom/活动/MergeJoy/逻辑与配置-2.7.3]]。单屏尺寸依据[Chick Feast 手机实拍](../assets/merge-schedule-20261201/chick-feast-phone.jpg)及 [[02-PROJECTS/产品分析/PiggyKingdom/活动/MergeJoy与MergeFantasy-界面对照]]。逐级行区间为静态推演，尚无同一账号完整移盘录像。

## 五个玩法的 ID、开启状态与逐周候选

[[02-PROJECTS/产品分析/PiggyKingdom/活动/二合候选排列与全轮次配置-2.7.4|完整排列与场景表]]列出四周循环公式、五个玩法的全部包内场景行，以及自首轮至 2026 年 12 月底的逐周候选。

12/01 复核 Android 2.7.3／203 三份包内排期、2.7.4／204 五份包内排期和 MuMu 当前选表缓存。九份表的五条二合排期逐字段一致。下表按活动类型 ID 排列，数字来自旧包 `ActivityType` 枚举，且与新版本个人状态数字键和 `idx` 对上。模板 ID 来自两版本各两份模板及当前模板缓存。开场日期另由排期字段给出。

| 类型 ID | 模板 ID | 玩法 | 默认开场间隔 | 12/01 模拟器开关及条件 | 已有现场证据 |
|---:|---:|---|---:|---|---|
| 20 | 20 | Wonders · `merge2` | 7 天 | 开，106 关、活跃 1 天 | 11/24 模拟器在人工 106 关进入棋盘；12/01 个人场次未开 |
| 37 | 36 | Joy · `mergemini` | 14 天 | 关，条件为空 | 已有音乐主题 Finished 界面实拍，期号未知 |
| 44 | 32 | Adventure · `mergedig2` | 14 天 | 关，条件为空 | 已核配置与排期，本批材料缺入场实拍 |
| 45 | 43 | Fantasy · `mergeani` | 28 天 | 关，条件为空 | 已有葡萄农场棋盘和帮助实拍，画面与场景 11 相符 |
| 51 | 49 | Feed · `mergefeed` | 28 天 | 关，条件为空 | 12/01 手机实拍 Chick Feast，进度 4/13，两处倒计时均为 6d 0h |

**逐周候选（北京时间）**。每个窗口自首日 16:00 至末日 15:29:59。按各条首段起止与 `interval` 计算，周期为 `end − start + interval`。括号内是各玩法独立计算的默认轮次。同一行表示日期重叠。

| 候选窗口 | 在该周有窗口的玩法（默认轮次） |
|---|---|
| 11/23–11/30 | Wonders（105）、Joy（52） |
| 11/30–12/07 | Wonders（106）、Adventure（52）、Feed（5） |
| 12/07–12/14 | Wonders（107）、Joy（53） |
| 12/14–12/21 | Wonders（108）、Adventure（53）、Fantasy（43） |
| 12/21–12/28 | Wonders（109）、Joy（54） |
| 12/28–2027/01/04 | Wonders（110）、Adventure（54）、Feed（6） |

只看排期字段 `priority=1`，11/30 起四周依次是 Feed、Joy、Fantasy、Joy。Wonders 和 Adventure 的排期行均为 2。账号选中结果仍须开关、个人场次或画面佐证。计算沿用已核的 2.7.3 时间算法，2.7.4 核验到排期数据和账号缓存。

**账号对照**。12/01 15:28:37–15:28:39（设备时间 UTC+8），逐文件读取 MuMu「产品分析」实例，五项仅 Wonders 有公共窗口缓存：第 78 轮，11/30 16:00–12/14 15:29:59。个人状态 Wonders 轮次为 -1，其他四项为 0，五项起止均为 0。[手机原始截图](../assets/merge-schedule-20261201/chick-feast-phone.jpg)证实已在 Chick Feast 棋盘；画面缺客户端版本、拍摄时分和服务器期号。场景 2 及本周默认 Feed 第 5 轮都不能证明手机实际期号。输入摘要、轮次与数值见[核验数据](../assets/merge-schedule-20261201/schedule-evidence.json)。

清单统计有独立排期记录的二合玩法。同组的 `raise` 在英文表中为 Rescue & Raise，攻略提示养宠和转盘。另有旧类型 `mergedig=34` 和旧玩法表；九份排期均只列 `mergedig2`。通行证 `mergepass` 属模板组 46。

## 找到的公开记录

| 日期或版本 | 可确认的记录 | 来源 |
|---|---|---|
| 2024-11 · Android 1.8.6、1.8.9 | 两个版本的更新说明都称 **Merge Event**，1.8.9 还提到新增活动头像框。文案未给出具体玩法名。 | [版本更新说明存档](https://piggy-kingdom.apk.watch/1.6.0)，对应包的镜像上传日为 11-21、11-29 |
| 2024-12 · Android 1.9.1 | 更新说明明确写出 **Merge Wonders** 及水下主题。 | [版本更新说明存档](https://piggy-kingdom.apk.watch/1.6.0)，对应包的镜像上传日为 12-14 |
| 2025-03-08、2025-04-28 | 两个玩家上传的视频均以 Piggy Kingdom **Merge Wonders** 标记。日期为投稿日，轮次未核。 | [3 月投稿](https://www.youtube.com/watch?v=d2qRsUXBZxI) · [4 月投稿](https://www.youtube.com/watch?v=nywYPlkh1uY) |
| 2026-04-27 | 玩家反馈提到 **Merge Joy** 活动的结算问题。 | [4 月玩家反馈](https://outagedown.com/game/piggy-kingdom-match-rescue) |
| 2026-09 · Google Play 活动卡 | **Labor Day Woodland Merge** 显示 09/20 结束。年份采用商店快照的 2026 年 9 月上下文，活动入口与场景 ID 待核。 | [Google Play 游戏页](https://play.google.com/store/apps/details?hl=en-US&id=com.olleyo.piggy.king.free)，活动卡来自历史搜索快照 |
| 2026-10-13 | 玩家评论再次明确提到 **Merge Joy**。 | [10 月玩家评论](https://www.appbrain.com/app/piggy-kingdom/com.olleyo.piggy.king.free) |

12/01 查到开发商 Google Play 活动卡 **Thanksgiving Pie Mischief**，标注截至 12/11，解锁条件为 106 关、活跃 7 天。页面未给出客户端活动 ID；与手机 Chick Feast 或模拟器 Wonders 的对应关系未确认。[Google Play 活动详情](https://play.google.com/store/apps/eventdetails/4831138737823307749)

## 排期线索与来源

Merge Joy 与 Merge Fantasy 的默认轮次已按客户端计算更新，并与 11/18 模拟器服务器缓存逐项对照。见 [[02-PROJECTS/产品分析/PiggyKingdom/活动/MergeJoy与MergeFantasy-活动排期|Merge Joy 与 Merge Fantasy 活动排期]]。

以下为 `2.7.3` 包内三套默认排期一致的首段窗口，时间为 UTC。五项都配置为重复，归入组 11、首页位置 1。用这些日期定位旧版本或截图时，需要另取实际开服记录。场景轮次只在各自活动的配置中解释。

| 活动 | 包内默认排期的首段窗口 |
|---|---|
| `mergeani` | 2023-09-25 08:00:00 至 2023-10-02 07:29:59 |
| `merge2` | 2024-11-25 08:00:00 至 2024-12-02 07:29:59 |
| `mergemini` | 2024-12-09 08:00:00 至 2024-12-16 07:29:59 |
| `mergedig2` | 2024-12-16 08:00:00 至 2024-12-23 07:29:59 |
| `mergefeed` | 2026-08-10 08:00:00 至 2026-08-17 07:29:59 |

11/18 模拟器的五个个人场次均无有效起止；11/24 已实测进入 Wonders。12/01 两台设备的证据见上方账号对照。首发日期和全服覆盖范围待证。旧包精确文件入口见 [[02-PROJECTS/产品分析/PiggyKingdom/资源路径索引#Merge 系列活动清单（2026-11-19）|Merge 系列证据路径]]。

## 关联

- [[02-PROJECTS/产品分析/PiggyKingdom/_MOC|Piggy Kingdom 产品入口]]
- [[02-PROJECTS/产品分析/PiggyKingdom/活动/MergeFantasy/README|Merge Fantasy 功能档案]]
