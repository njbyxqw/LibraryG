---
title: Royal Match 活动逐项拆解 MOC
date: 2026-10-26
type: index
status: current
tags: [产品分析, RoyalMatch, 活动, MOC]
---

# Royal Match 活动逐项拆解

以 [[02-PROJECTS/产品分析/Royal Match/活动清单与简述-38911|38911 活动清单]] 为总范围。每个活动采用独立文件夹，按实际证据逐项推进，不提前为尚未分析的活动生成空文档。现有跨活动历史文档保留。

跨活动当前期限、未来开始字段与礼包/AB库存统一见 [[02-PROJECTS/产品分析/Royal Match/运营配置/排期与配置总览|运营配置总览]]；这里只作路由，不将配置库存提升为每个模块均已深度验证。

## 已建立独立档案

| 活动 | 入口 | 本轮进度 | 尚未完成 |
|---|---|---|---|
| Lava Quest | [[02-PROJECTS/产品分析/Royal Match/活动/Lava Quest/README|Lava Quest 详细拆解]] | 39781重验双期限、跨截止保留条件、清理例外和下一期准入；第五章已重整，含流程图 | 跨截止实际游玩/恢复响应、星期排期、服务端场景选择、库存到账 |
| Book of Treasure（Madness子类型） | [[02-PROJECTS/产品分析/Royal Match/活动/Book of Treasure/逻辑与配置-38911|数值与分层配置]] | 设备-1实读2203版两套25阶段；原生核验超级光球解锁分层、当前阶段档位保存及奖励覆盖；版本补取、前移48小时对照 | 全服分群、具体SLB组、完整奖励覆盖、真实跨期响应；39781未重验 |
| Daily Lightning Rush | [[02-PROJECTS/产品分析/Royal Match/活动/Daily Lightning Rush/逻辑与配置-38911|计分与默认奖励]] | 38911 开局基础分、光球与关末计分、胜利入账、确认退出和两段准入 | 同版胜负前后榜单、跨个人截止和实际领奖 |
| Team Treasure | [[02-PROJECTS/产品分析/Royal Match/活动/Team Treasure/逻辑与配置-38911|领箱、换队与贡献奖]] | 38911 团队和个人双资格、起始箱、到期名单与前三道具奖，已对照默认与历史六档 | 同版换队、最终名单、领奖前后库存与线上团队选档 |
| Train Journey | [[02-PROJECTS/产品分析/Royal Match/活动/Train Journey/逻辑与配置-38911\|车票、伙伴与到期结算]] | 38911 通关产票、每对累计门槛、Ocean Odyssey 查表键、箱奖与余票兑换 | 同版配对与终榜、跨活动实际发票、库存到账 |
| Puzzle Break | [[02-PROJECTS/产品分析/Royal Match/活动/Puzzle Break/逻辑与配置-38911\|拼块、换盘与领奖]] | 38911 胜利入账、摆放与重开、五阶段领箱、末盘名称回退及历史十盘 | 同版用户配置、远端末盘图、重开及奖后库存 |
| Hidden Temple | [[02-PROJECTS/产品分析/Royal Match/活动/Hidden Temple/逻辑与配置-38911\|斧头、宝石和阶段奖]] | 38911 赢关发斧、空格与宝石、换盘与重开，随包五盘和同版十盘缓存的领箱差异 | 同版操作录像、首盘库存和到期退出 |
| Royal Pass | [[02-PROJECTS/产品分析/Royal Match/活动/Royal Pass/逻辑与配置-38911\|双轨、补领与 Bonus Bank]] | 38911 胜利钥匙、共享门槛、购买回领、到期及分组兑换 | 同版选档、跨月领标、购买及金币库存 |
| Weekly Pass | [[02-PROJECTS/产品分析/Royal Match/活动/Weekly Pass/逻辑与配置-38911\|首档、到期与月票门控]] | 37 关、七档及存钱罐、两路计数与月票刷新门控 | 同版双活动 ID、同局双计、到期入账与库存 |
| Royal World Cup | [[02-PROJECTS/产品分析/Royal Match/活动/Royal World Cup/逻辑与配置-38911\|选国家、晋级与领奖]] | 38911 选国家、四档晋级与倍率、个人阶段和国家奖两路 | 同期报名回包、终榜、实际发奖库存 |
| Sky Race | [[02-PROJECTS/产品分析/Royal Match/活动/Sky Race/逻辑与配置-38911\|达标、终榜与领奖]] | 38911 赛中排名、胜负与截止榜、奖包入库 | 同组终榜、实际奖包和回执重试 |
| Space Mission | [[02-PROJECTS/产品分析/Royal Match/活动/Space Mission/逻辑与配置-38911\|连胜清零、领箱与重开]] | 38911 三段门槛、当段输关、终榜领先及再次报名 | 两种模式第三段后报名、同版输关、终榜与库存 |
| Balloon Rise | [[02-PROJECTS/产品分析/Royal Match/活动/Balloon Rise/逻辑与配置-38911\|收集、扣球与跨档]] | 38911 十段目标、按难度发收集物、扣球与跨档、领奖 | 同版扣球、双跨档、到期箱与余量兑换库存 |
| Pinata Party | [[02-PROJECTS/产品分析/Royal Match/活动/Pinata Party/逻辑与配置-38911\|攒糖、跨档与到期领奖]] | 38911 发糖、三档奖励、跨档余额、自动补领与到期 | 同版跨两档、到期领奖及余量兑换前后库存 |
| Magic Cauldron | [[02-PROJECTS/产品分析/Royal Match/活动/Magic Cauldron/逻辑与配置-38911\|摆药、阶段奖与到期]] | 38911 发药、锁格、阶段与末奖、最后机会 | 同版猜错与锁格、重复猜测、到期及末奖库存 |
| Dragon Nest | [[02-PROJECTS/产品分析/Royal Match/活动/Dragon Nest/逻辑与配置-38911\|魔法球、伙伴共建与到期]] | 38911 赢关与配方发球、四槽共建、终榜结算 | 同版最终名单、跨活动入账、两类到期库存 |
| Duke’s Treats | [[02-PROJECTS/产品分析/Royal Match/活动/Duke’s Treats/逻辑与配置-38911\|冷却、跳过及跨期]] | 38911 AB、前三段冷却、自动发奖和到期保留 | 同版胜利减时、扣金币、奖后库存与跨期 |
| Ocean Odyssey | [[02-PROJECTS/产品分析/Royal Match/活动/Ocean Odyssey/逻辑与配置-38911\|船、首箱与棋盘恢复]] | 38911 主线输赢与船余额、两组随包首奖盘、专用加载及重开 | 同版选档、专用原盘和首箱到账 |
| Duke’s Fortune | [转盘与余币结算](Duke’s%20Fortune/逻辑与配置-38911.md) | 86 关、转盘与余币结算；五个本版 Bundle、资源键与界面调用 | 同版 Bundle 文件、账号选表、实拍与库存 |

## 其余中央活动队列

以下中央活动保留整体队列；Madness的Book子类型已单独建立上述档案，其余主题仍按现有覆盖状态推进，分组不代表固定优先级。

| 类别 | 活动 |
|---|---|
| 长期进度、通行证、通用 | League、Madness、Super Booster、Invite Friends |
| 个人/团队竞争 | Kings Cup、Team Battle、Archery Arena、Team Tournament、Propeller Rush、Robot Rivals、Clash of Champions |
| 支线与独立玩法 | Ancient Adventure、Merge Smith、Short Expedition |
| 商业化覆盖 | [[02-PROJECTS/产品分析/Royal Match/运营配置/礼包数值与商品目录#38911 的免费领取、付费解锁与恢复\|Ladder Offer]]、Team Offer、Journey Offer、Starfall Offer |

Ancient Adventure 在 [[02-PROJECTS/产品分析/Royal Match/活动定位-Lava Quest与Ancient Adventure-38911#三、Ancient Adventure|既有主章节]] 持续维护：39781重验服务器期限、用户期失效及下一期准入；319→321配置正文一致、314→315截止约差24小时，3.2已重整。阶段连胜、防重复领奖、教程种子与洗牌主体仍按38911证据标注。剩余重点是服务端日历、跨期实际结算、教程池和奖励覆盖。队列表示尚未建立独立文件夹，不表示Ancient未分析；未另开重复主文档。

## 每个活动的交付结构

动作表现参数入口：[[02-PROJECTS/产品分析/Royal Match/活动/Lava Quest/资源与表现-38911#5. 动效、Spine 与粒子|Lava界面进入、跳台、台子下沉与发奖]]（含[[02-PROJECTS/产品分析/Royal Match/活动/Lava Quest/资源与表现-38911#胜利失败与倒计时结束的动作顺序|胜负／超时头像先后]]与[[02-PROJECTS/产品分析/Royal Match/活动/Lava Quest/资源与表现-38911#Levels与Players数字如何配合跳跃|Levels／Players刷新时间线]]）；[[02-PROJECTS/产品分析/Royal Match/活动定位-Lava Quest与Ancient Adventure-38911#活动页进入与胜利跳台的表现参数（39781）|Ancient两点代码跳跃与台子下沉]]；[[02-PROJECTS/产品分析/Royal Match/活动定位-Lava Quest与Ancient Adventure-38911#阶段发奖动画参数（39781）|Ancient阶段发奖参数]]。39781代码和38911资源分别标注，非实机计时。


Ancient复刻参数：[[02-PROJECTS/产品分析/Royal Match/参考/Ancient Adventure跳跃与台子下沉复刻参数|逐台限制、胜负时序和代码实现参数]]，附资料空间页面及曲线参数包。

Lava动作可视化：[胜利／失败并排与数字时间线](../可视化/Lava-胜利失败与数字时间线.html)，原代表台资源＋已核验时序，支持慢放、暂停与拖动；[TS在线页](https://chatgpt.com/space/page_bc06b2daa1788191bfe7ff487a7f2f0d)内嵌同版。

Ancient动作可视化：[五种下沉并排＋跳跃落地衔接](../可视化/Ancient-跳跃与台子下沉对比.html)，可切换三个阶段、慢放和拖动时间；使用原资源曲线／蒙皮，水面与头像位移保留示意边界。

机制与配置主文档按主题持续修订：新证据先判断应补充、替换还是重排已有章节，合并重复内容并同步纠正旧结论。不因每次深挖新增文档或尾部章节；调查过程留 Daily/原始证据。仅当出现独立且稳定的专题边界时拆分文档。

1. `README.md`：玩家规则、核心判断、证据层级、当前结论与后续入口。
2. `逻辑与配置-<版本>.md`：资格、进入、状态流、关卡回调、配置/覆盖、数值、奖励、存储、异常与边界。
3. `资源与表现-<版本>.md`：Bundle → Prefab → 组件/字段 → 图片/动效/音效 → 场景触发；保留 path ID 和未对位项。
4. `证据与验证-<日期>.md`：样本身份、采集来源、文件哈希、已验证与未验证、复现方法。

大文件和原始证据放 `06-PRODUCT-ASSETS/RoyalMatch/<版本>/05-Runtime/<采集批次>/`。每个结论区分官方规则、历史静态、现场读取、资源序列化、推导和未知；不得把“缓存存在”升级为“现在生效”。

## 关联

- [[02-PROJECTS/产品分析/Royal Match/_MOC|Royal Match 产品 MOC]]
- [[02-PROJECTS/产品分析/方法-竞品模块分析与持续维护|模块分析与持续维护方法]]

- [[02-PROJECTS/产品分析/_MOC|产品分析 MOC]]
- [[02-PROJECTS/产品分析/Royal Match/活动清单与简述-38911|活动总清单]]
- [[02-PROJECTS/产品分析/Royal Match/资源路径索引|资源路径索引]]

## 赛季卡册：Holiday Collection（第 16 季）

[玩家卡册目录](https://royalmatch.wiki/collections/holiday-collection-season-16) 是早期标题线索。本地 [[02-PROJECTS/产品分析/Royal Match/运营配置/附件/配置/history39781/User-SeasonalCardCollectionTableItem-CollectionConfig.json|39781历史卡册配置]]（2026-10-28）记录下一季编号16。11-03实例1实采及11-04实拍已确认38911中Holiday Collection实际开放，首轮15套135张，第二轮Grand为16套144张。
数值主档：[[02-PROJECTS/产品分析/Royal Match/活动/Holiday Collection/README|本季卡池、历史奖励及抽卡权重对照]]。
2026-11-03 实例 1 实采修正：第 16 季当前展示 15 套；配置三档 15 / 16 / 16。上文的 16 套指全目录。
2026-11-04 实例1按用户要求补齐缺卡，经过游戏结算进入Grand第二轮，阶段0→1已实拍和回读核验。该账号后续样本应标记人工补卡。详见[[02-PROJECTS/产品分析/Royal Match/活动/Holiday Collection/README#一、活动框架与流程|首轮结算与进度位域]]。
跨季入口：[[02-PROJECTS/产品分析/Royal Match/活动/赛季卡册历史/README|赛季卡册历史：Science、Holiday 与早期主题]]。
