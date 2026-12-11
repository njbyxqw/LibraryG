---
title: Royal Match 产品分析 MOC
date: 2026-10-26
type: index
status: current
lifecycle: current
tags: [产品分析, RoyalMatch, MOC]
aliases: [Royal Match 产品分析入口, RoyalMatch调研专栏]
---

# Royal Match 产品分析

**接续研究从[[02-PROJECTS/产品分析/Royal Match/任务-RoyalMatch持续调研|RoyalMatch调研持续任务]]开始。** 查现有成果按下表选专题；查新包和差分见[本机版本索引](../../../06-PRODUCT-ASSETS/RoyalMatch/Windows版本索引.md)。

## Android 版本差异

[Royal Match 版本对比主报告](可视化/Royal%20Match版本观察.html) 持续收录本机归档版本。同页查看相邻版的产品变化，展开每一版可复核包内原图、资源线索及逐项数据。日常研究入口为[Royal Match 版本差异基础表](Royal%20Match版本差异基础表.csv)。持续追加新包差异，人工备注和专题链接按记录键保留。已有三个月汇总见[2026-09-03 至 12-03 · 六版差异报告](近三个月版本差异-20260903至20261203.md)。基线是 Royal Match Android 38911（2026-09-28）。持续报告按相邻可比构建编写。首例为 [2026-11-23 · Royal Match 40700 对比 40220](版本差异-40220至40700.md)，后续各版见[报告索引](../../../06-PRODUCT-ASSETS/RoyalMatch/Windows版本索引.md#产品差异报告)。

## 专题目录

机制与资源基线为38911；两活动周期、入场、结束及恢复链已用39781实际安装代码重新核验。Ancient观察到314→315及约24小时截止间距；Lava代码支持个人计时跨服务器截止，但服务器恢复/禁用存在清理例外。近期引用优先读两活动现有周期章节；未将局部复核升级为全模块重验。原文件名与历史证据保留。

| 主题 | 当前入口 |
|---|---|
| Windows 逐版跟进 | [[02-PROJECTS/产品分析/Royal Match/Windows版本跟进-39781至39933与40700实采\|版本简报与覆盖清单]] · [[02-PROJECTS/产品分析/Royal Match/Windows持续产品分析流程\|Windows 执行流程]] |
| 38911 首包基线验收 | [38911 基线验收与同架构版本试比](38911基线验收与同架构版本试比.md)，含五类模块边界与下一版核对方法 |
| 全产品拆解与持续研究 | [[02-PROJECTS/产品分析/Royal Match/任务-38911产品拆解与续研\|38911 任务主档、逐轮记录与下一项]] |
| 38911 → 39781 普通关卡差异 | [[02-PROJECTS/产品分析/Royal Match/关卡版本差异-38911至39781\|14,700 个同号关卡、第 8 关木箱与基础步数改动]] |
| 产品资源与代码基线 | [[02-PROJECTS/产品分析/Royal Match/资源与逻辑分析总览-38911\|资源与逻辑总览]] |
| 系统、关卡与主场景 | [[02-PROJECTS/产品分析/Royal Match/系统活动关卡与主场景框架-38911\|整体框架]] |
| 前 20 关教学 | [[02-PROJECTS/产品分析/Royal Match/系统活动关卡与主场景框架-38911#前 20 关的新手教学与放手时点\|首次投放、输入限制与跳过条件]] · 第 7 关局前道具、第 8 关锤子唯一目标，以及草地、橱柜、弓箭、火炮和小丑帽 |
| 第 11 关橱柜 | [[02-PROJECTS/产品分析/Royal Match/系统活动关卡与主场景框架-38911#第 11 关橱柜的受击与目标计数\|柜门、盘子、目标计数与四格清理]] · 各柜 1 扇门、10 只盘子，附可在普通初盘复核的一次邻消 |
| 局内火箭音画 | [[02-PROJECTS/产品分析/Royal Match/游戏逻辑/火箭合成发射与TNT组合-38911\|合成、双向发射与 TNT 六线组合]] · 3 段音效、Prefab、动画与棋盘命中先后 |
| 续步与退出 | [[02-PROJECTS/产品分析/Royal Match/系统活动关卡与主场景框架-38911#步数耗尽、退出与活动到期\|900 金币续步、损失提醒与活动结算]] · Lava Quest 与超级光球的双项提醒、最终失败和个人超时 |
| 装修成长 | [[02-PROJECTS/产品分析/Royal Match/系统活动关卡与主场景框架-38911#首区装修、宝箱与第二区解锁\|Castle 完工、首箱入账和 Throne Room 解锁]] · 最后一项耗 2 星，点开首箱入账 250 金币与四种道具各 1 |
| 弹窗 | [[02-PROJECTS/产品分析/Royal Match/系统拆解-弹窗框架-38911#模块与逐项检查顺序（39781）\|39781模块与逐项优先级]] · [[02-PROJECTS/产品分析/Royal Match/系统拆解-弹窗框架-38911#39781代表性速览\|登录／胜利／失败流程图]]；36项自动活动、35项领奖、30项开启介绍、24项进度基础排序及礼包/提醒，292类全量清单仍为38911 |
| 弹窗可视化与说明 | [交互图](可视化/首页弹窗优先级-39781.html)：登录/胜利/失败默认检查链与让位规则分开；逐项查看同组继续或停止、后续继续模块与整组跳过，原始证据展开追溯；[[02-PROJECTS/产品分析/Royal Match/说明-Royal Match首页弹窗检查顺序\|客户端固化的展示策略说明]]与交互图同口径，独立于证据底稿维护 |
| 分辨率与横竖屏 | [[02-PROJECTS/产品分析/Royal Match/系统拆解-设备分辨率与横竖屏适配-38911\|适配机制]] → [[02-PROJECTS/产品分析/Royal Match/参考/活动全屏界面适配实现参考-Ancient与Lava\|Ancient与Lava实现参考方案及示意图]]：含六项核验及Ancient三画幅原资源模拟；39781 Android方向锁为空实现，Ancient ExtraTall无反向恢复；强制改尺寸与动画冲突待实测 |
| 首页活动图标适配 | [[02-PROJECTS/产品分析/Royal Match/系统拆解-设备分辨率与横竖屏适配-38911#主界面活动入口图标：双列定位与可用高度缩放（39781）\|左右双列、长屏倍率与短屏高度预算]]：39781代码核验；逐入口步长、0.97／1基础倍率、安全区与Madness占位，5个为容量基准，未做多尺寸实拍 |
| 活动覆盖清单 | [[02-PROJECTS/产品分析/Royal Match/活动清单与简述-38911\|活动清单]] |
| 活动排期、礼包数值与AB | [[02-PROJECTS/产品分析/Royal Match/运营配置/排期与配置总览\|运营配置总览]] → [[02-PROJECTS/产品分析/Royal Match/运营配置/礼包数值与商品目录\|礼包与价格]] / [[02-PROJECTS/产品分析/Royal Match/运营配置/分层与AB实验\|分层及AB]]；设备-1与历史备份分源，69份配置/43种正文、81个AB ID及完整选定附件 |
| 活动逐项档案和队列 | [[02-PROJECTS/产品分析/Royal Match/活动/_MOC\|活动 MOC]] |
| Ladder Offer | [[02-PROJECTS/产品分析/Royal Match/运营配置/礼包数值与商品目录#38911 的免费领取、付费解锁与恢复\|首付门槛、后续免费项与恢复]] · 四份随包阶梯、商品键与历史欧元缓存 |
| Daily Lightning Rush | [[02-PROJECTS/产品分析/Royal Match/活动/Daily Lightning Rush/逻辑与配置-38911\|关内计分、胜利入账与阶段奖励]] · 含开局 10 基础分、难度倍率、关末两项折算和 38911 两段准入 |
| Team Treasure | [[02-PROJECTS/产品分析/Royal Match/活动/Team Treasure/逻辑与配置-38911\|三个团队箱、个人贡献、换队与到期]] · 含中途入队起始箱、前三名道具奖和六档门槛对照 |
| Train Journey | [[02-PROJECTS/产品分析/Royal Match/活动/Train Journey/逻辑与配置-38911\|车票、三组伙伴与到期结算]] · 含双方合计门槛、Ocean Odyssey 实际发票键、九轨大奖与余票兑换 |
| Puzzle Break | [[02-PROJECTS/产品分析/Royal Match/活动/Puzzle Break/逻辑与配置-38911\|拼块消耗、换盘与领箱]] · 五阶段先换盘、末盘自动补领、第五盘名称回退 |
| Hidden Temple | [[02-PROJECTS/产品分析/Royal Match/活动/Hidden Temple/逻辑与配置-38911\|发斧、挖掘与换盘]] · 空格同扣斧、随包五盘先换盘、同版十盘缓存即时发奖分支 |
| Ocean Odyssey | [[02-PROJECTS/产品分析/Royal Match/活动/Ocean Odyssey/逻辑与配置-38911\|船、首箱与棋盘恢复]] · 随包第 4／5 盘首奖、专用棋盘、设备历史配置和回主线攒船 |
| Royal Pass | [[02-PROJECTS/产品分析/Royal Match/活动/Royal Pass/逻辑与配置-38911\|双轨、补领与 Bonus Bank]] · 含共用钥匙、购买回领、阶段门槛和 38911 分组换算 |
| Weekly Pass | [[02-PROJECTS/产品分析/Royal Match/活动/Weekly Pass/逻辑与配置-38911\|七档奖励、存钱罐与月票刷新门控]] · 含分别计数的条件和同 ID 刷新分支 |
| Royal World Cup | [[02-PROJECTS/产品分析/Royal Match/活动/Royal World Cup/逻辑与配置-38911\|选国家、晋级与领奖]] · 资格赛四档倍率、阶段最终榜和国家总榜 |
| Sky Race | [[02-PROJECTS/产品分析/Royal Match/活动/Sky Race/逻辑与配置-38911\|达标、终榜与领奖]] · 默认 15 局终点，常规三名额与日赛单名额，含到期和奖包来源 |
| Space Mission | [[02-PROJECTS/产品分析/Royal Match/活动/Space Mission/逻辑与配置-38911\|连胜清零、领箱与重开]] · 独立 3／5／7 连胜、当段输关、阶段奖及日赛重开门控 |
| Balloon Rise | [[02-PROJECTS/产品分析/Royal Match/活动/Balloon Rise/逻辑与配置-38911\|收集、扣球与跨档]] · 39 关、十段、正进度扣球、末球清当前段与余量跨档 |
| Pinata Party | [[02-PROJECTS/产品分析/Royal Match/活动/Pinata Party/逻辑与配置-38911\|攒糖、跨档与到期领奖]] · 第 39 关、四档基础发糖、领时扣糖和多档自动领 |
| Magic Cauldron | [[02-PROJECTS/产品分析/Royal Match/活动/Magic Cauldron/逻辑与配置-38911\|摆药、阶段奖与到期]] · 第 39 关、摆满提交、配方匹配发奖、到期最后机会 |
| Dragon Nest | [[02-PROJECTS/产品分析/Royal Match/活动/Dragon Nest/逻辑与配置-38911\|魔法球、伙伴共建与到期]] · 第 76 关、四槽共建、配方活动发球、到期补发与余球 |
| Duke’s Treats | [[02-PROJECTS/产品分析/Royal Match/活动/Duke’s Treats/逻辑与配置-38911\|冷却、跳过及跨期]] · 达标即开始冷却、金币与减时分组、24 小时与换期 |
| Book of Treasure | [[02-PROJECTS/产品分析/Royal Match/活动/Book of Treasure/逻辑与配置-38911\|25阶段数值与分层]]：两套目标+43.17%、超级光球门槛与当前阶段档位保存；设备-1版本补取及时间对照 |
| 新方法首例 | [[02-PROJECTS/产品分析/Royal Match/活动/Lava Quest/README\|Lava Quest]] → [[02-PROJECTS/产品分析/Royal Match/活动/Lava Quest/逻辑与配置-38911\|持续主文档]] |
| Ancient Adventure | [[02-PROJECTS/产品分析/Royal Match/活动定位-Lava Quest与Ancient Adventure-38911#三、Ancient Adventure\|持续主章节]]：10-27 配置与位域实读、连胜检查点、防重复领奖、教程种子和条件概率 |
| Ancient到期与新期流程说明 | [资料空间独立页面](https://chatgpt.com/space/page_3bc17d3c39ac8191a493bf01babb0cbe)：六类到期场景、旧期奖励收尾、新期自动参加与自动／手动介绍，含两张流程图；39781静态证据，实机跨期曝光待验证 |
| Ancient跳跃与下沉复刻 | [TS空间文档与附件入口](https://chatgpt.com/space/page_6aec790fa76c81918408b13d39d710ed) · [在线参数页面](https://chatgpt.com/space/page_0f8bc53c1958819180467c117333a73c) · [[02-PROJECTS/产品分析/Royal Match/参考/Ancient Adventure跳跃与台子下沉复刻参数\|LG参数与实现说明]]：逐台随机限制、胜负并行时序、跳跃/阴影/水波/碎块参数；TS保存11-09文档和15片段曲线附件快照，在线页因跨空间移动受限仍归个人 |
| Ancient动作对比 | [五种台子下沉＋跳跃落地顺序](可视化/Ancient-跳跃与台子下沉对比.html)：三个阶段的原资源曲线与蒙皮可视化，慢放、拖动、完整流程；非实机录像 |
| Lava跳台与数字时序 | [TS空间说明与证据附件](https://chatgpt.com/space/page_bc06b2daa1788191bfe7ff487a7f2f0d) · [[02-PROJECTS/产品分析/Royal Match/活动/Lava Quest/资源与表现-38911#胜利失败与倒计时结束的动作顺序\|LG持续维护章节]]：胜利本人先跳、失败幸存头像先跳，超时不直接令本人跌落；Levels→Players独立数字时钟、旧台下沉与七胜收尾。39781静态核验 |
| Lava头像跳跃层级 | [[02-PROJECTS/产品分析/Royal Match/活动/Lava Quest/资源与表现-38911#头像跳跃的层级切换与穿帮排查\|逐片段切层与穿帮排查]]：头像整组排序、动画层与排序值区别、Step2／5具体切换点；失败遮罩与粒子单独联动。39781代码／38911原资源 |
| 两活动数值与发奖策略 | [[02-PROJECTS/产品分析/Royal Match/数值与发奖策略-Lava Quest与Ancient Adventure\|Lava／Ancient奖励对照]]：七胜分奖、固定奖与Heist互斥、条件期望；第6节深挖实验组、本期配置隔离、联动完成度及龙珠／车票库存上限，未发现主金币按消耗／余额补偿公式；Ancient金额为历史样本，Lava配置33有39933现场对照，后台分层未知 |
| Lava胜者分配与当前观测 | [[02-PROJECTS/产品分析/Royal Match/活动/Lava Quest/逻辑与配置-38911#2026-11-16：分配协议、画像通道与39933实测\|分配、画像与字段采集]]：39933当前安装代码/metadata与39781同哈希；第一关前已取得整条曲线及3名其他胜者，完整七胜分配／配置采样未变，实际到账2500；末关续步14500、测试补币5000单列。本地推进／续步／发奖条件已补；另确认历史9人曲线与本轮4人曲线，未找到完整候选表，服务端分层仍未知 |
| 本机资源、配置与代码证据 | [[02-PROJECTS/产品分析/Royal Match/资源路径索引\|资源路径索引]] |
| 本地系统与表现复刻 | [[02-PROJECTS/产品分析/Royal Match/本地复刻/任务-系统框架与表现复刻#分阶段计划与验收\|长期任务、里程碑与验收]] · [[02-PROJECTS/产品分析/Royal Match/本地复刻/任务-系统框架与表现复刻#注意事项与操作边界\|操作注意事项]]：M0六入口＋狗狗占位已完成；当前M1静态收敛，随后M2流程/M3逐活动内容；现实采样贯穿，无建造和复杂动效 |

Lava 与 Ancient 已形成运行存储和静态代码相互印证的分析；两者覆盖范围不同，其他模块不因此升级为同等验证状态。两活动周期章节已纳入用户观察的静态窗口/每日一期/参与后动态计时模型，并与已验证缓存及待验证服务器规则分开。覆盖状态与缺口在对应模块维护，本页仅作路由。

## 上级与方法

- [[02-PROJECTS/产品分析/_MOC|产品分析总 MOC]]
- [[02-PROJECTS/产品分析/任务-竞品调研体系建设与持续维护|长期任务与三条主线]]
- [[02-PROJECTS/产品分析/方法-竞品模块分析与持续维护|以 Lava Quest 为范例的方法]]
