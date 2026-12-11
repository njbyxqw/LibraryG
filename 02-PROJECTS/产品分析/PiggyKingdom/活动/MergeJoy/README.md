---
title: Piggy Kingdom Merge Joy 功能档案
date: 2026-11-24
type: index
status: current
lifecycle: current
tags: [产品分析, PiggyKingdom, MergeJoy, 交接]
---

# Merge Joy 参考入口

本地调研：[[02-PROJECTS/产品分析/PiggyKingdom/代码框架/本地Joy调研操作手册|已验证的开启、加币步骤与备份回退方法]]；加200、重启保留、投放扣1及再次重启199已实测。换期尚未验证，入口跨重启仍不稳定。

**当前图册：[Merge Joy 全期资源图册](资源图册.html)**。收录30个当前配置主题；静态引用已解析853个对象，含运行时换图推导的引用并集886个。此为引用统计，不等于制作必需图数量。首块为资源拼合示意，实拍另作对照；HTML内嵌展示图，原件已归LG专用资源区。**制作清单尚未验收**，见[[02-PROJECTS/产品分析/PiggyKingdom/活动/背景与Spine完整资源核查-2.7.4#资源交付可信度复核|核查与待修项]]。

[2.7.4原始主题库存与改动](资源与版本改动-2.7.4.md)：秋日／圣诞两主题共155张Sprite的完整库存、原图和版本差分。后续全期画册改用已核节点引用口径；[旧版128件画册](资源图册-2.7.3.html)保留历史证据。

2.7.4资源差分：[[02-PROJECTS/产品分析/PiggyKingdom/活动/MergeJoy/资源与版本改动-2.7.4|场景29／30、完整资源列表与原图]]。相对2.7.3仅两套Joy场景表有增量；12/11取得秋日与圣诞动物10个主题包、155张Sprite，配置与代码验证范围分列。

本档案供TS需求对话及后续拆解复用。代码样本为Android 2.7.3／203原包；资源包括既有缓存和2026-11-24官方静态下载，不能把所有素材说成随原包发布。未执行游戏操作或TS实现。

| 入口 | 用途 |
|---|---|
| [[02-PROJECTS/产品分析/PiggyKingdom/活动/MergeJoy/数值配置参考-2.7.3\|数值配置参考与Docs同步稿]] | 按字段列发射口供应、两版棋盘数量与逐格配置、12级主链、奖励链、首次礼包、两版BP及预算；保留原始ID、奖励类型与输入SHA256。TS参考资料目录已有数值一致的阅读副本。 |
| [[02-PROJECTS/产品分析/PiggyKingdom/活动/MergeJoy/逻辑与配置-2.7.3\|详细逻辑与配置]] | 投放、四向解覆盖、主链、奖励链、BP、终奖留场和退出结算；有方法token／IL偏移及未知边界 |
| [[02-PROJECTS/产品分析/PiggyKingdom/活动/MergeJoy/详细内容与配置参考-2.7.3\|完整数值表]] | 既有主链、直接礼包、两版BP完整奖励与棋盘逐格表，配合主档新增证据阅读 |
| [[02-PROJECTS/产品分析/PiggyKingdom/活动/MergeJoy/数值分层与选表-2.7.3\|合成链、BP与配置分层分析]] | 按发射口、棋盘预置、奖励来源拆分：39件主链＋5件奖励链预置；12级主链、两条5级奖励链、5档进度礼包、两版10档BP。主玩法2套表的升级与奖励相同，预置等值1501／1309；人群阈值未确认。 |
| [[02-PROJECTS/产品分析/PiggyKingdom/活动/MergeJoy/完成到期与结算-2.7.3\|完成与结算专题]] | 最后机会精确条件、BP补领过滤及空列表、暂存与固定1拳套补偿、解锁统计和TS定稿依据 |
| [资源图册](资源图册-2.7.3.html) | 音乐28／秋季29主链、覆盖、场景、UI、入口、通用奖励链与BP，原始资源拼排，非实拍 |
| [[02-PROJECTS/产品分析/PiggyKingdom/活动/MergeJoy/尺寸与界面说明-2.7.3\|秋日界面复刻与尺寸]] | 图册新增区域点击说明、原始实拍对照、Play／气泡状态及尺寸开关；原图px与Prefab UI单位分别列出 |
| [Joy 已核引用原图 ZIP](Joy已核引用-128项原图.zip) | 当前交付：128 件已核 Joy 预制体引用的 PNG，含文件、对象 ID、节点与哈希。 |
| [历史包级库存 · 273张Sprite ZIP](assets/package-reference/reference-sprites.zip) | 按Bundle＋path ID保留重名资源，可逐张查看；约12MB |
| [来源清单](assets/package-reference/source-manifest.json) | 15输入Bundle、下载时间、对象ID、完整本地SHA256与清单31位MD5前缀校验 |
| [代码证据](assets/package-reference/code-evidence-index.json) | 本轮降级工具、同构建DLL身份、核心方法、关卡奖励链与浮点常量复算 |
| [配置对照](assets/package-reference/configuration-reference.json) | 原包28场景与缓存30场景；物品、奖励、棋盘等完全相同，仅新增52／53轮映射 |
| [Prefab引用](assets/package-reference/prefab-reference.json) | 主／帮助／结束、BP3／9和场景前后景等15根、247节点及组件 |
| [既有用户实拍](assets/20261123-user-screenshots/provenance.json) | 六图原件，拍摄版本和期号未知 |

图册已改为**单文件HTML（约3.08MB）**：51张唯一图片压缩后内嵌并复用，样式和交互也内嵌。单独复制HTML即可离线查看复刻、原始实拍对照、尺寸与全部资源图；PNG素材ZIP、Markdown正文和来源JSON仍为独立附件。网页图片保留原分辨率与透明度，主要采用WebP质量88压缩；原始PNG及ZIP未改动。

## 另一对话先读的规则

1. 底部角标是`coins＋暂存件数`，暂存后进先出优先；暂存为空才花1资源生成主链Lv.1，满盘不扣。
2. 10000全覆盖靠合成目标格的四向邻接一次解除；11000半覆盖要拖同级棋子入格二合。两层不由一次邻接事件连破。
3. 默认一张6×8盘面、一条12级主链，无8阶段或Fantasy式纵向移盘。主题表是跨轮内容。
   - 2026-12-04 补核本机 2.7.4 `04-ReverseEngineering/merge-inventory/mergeminiconfig.json` 与 `_1.json`，两表均为 `10101→10112`，10112 未配置下一 chain。资源包 `mergemini_item_13_v1` 中 13 对应主题编号，配置场景13的 `element=13`。二合界面对照台所收录主题1～22的 Sprite 清单未见 `_1_13`，既有主题28／29库存同样到 `_1_12`。这是已采配置和资源清单的静态核对；用户所指“13级”文件尚待提供，具体差异仍待对位。
4. Lv.7以上每次合成都产`itemRewards`，放不下进暂存；主链直接等级奖只给首次解锁。Lv.12另有逐点排11件的静态分支，尚缺操作差分，勿直接据此预算TS产出。
5. BP按Lv.2～11解锁推进10档，不消耗目标棋子；已达标后购买可领付费轨。结束自动补领过滤Joy活动资源。
6. 领终奖后留盘、隐藏Play；真正退出只补可视盘面顶层可兑现奖励物，不补暂存或自动合低级物。终奖已领且coins>0时固定换1个拳头，非按余额逐个换。

## 实现顺序建议

以下是另一对话使用研究的顺序，不代表TS方案已获确认：

- Step1：读逻辑第4、5节，先定TS资源模型、底部入口、两层覆盖和棋盘尺寸，区分竞品事实与TS取舍。
- Step2：对照第6、7节与主链／奖励链图，确定等级、首次／重复奖励、BP和总经济预算；暂不依赖未实测的Lv.12额外分支。
- Step3：按第8节决定TS终奖留场、到期、补领及余资源处理，明确暂存和异常防重的验收。
- Step4：先完成图册引用、逐层视觉及下载一致性待修项验收，再用图册和Prefab索引排UI与成套主题，回填原需求的受影响项，再制定程序实现与验收；本任务不直接改TS需求取舍。

## 验证边界

本轮REA连接关闭，改用本机PEReader／已有Obfuz静态恢复、Capstone和UnityPy，均取得实际解析产物，无新增REA ID。代码地址属原包ARMv7；11/24设备ARM64仅用于外部配置采样。未实购、未做当前开放期选择与连续游戏差分，未验证崩溃中断防重。报告附件未commit／push，未声称跨设备已同步。

## 关联

- [[02-PROJECTS/产品分析/PiggyKingdom/_MOC|Piggy Kingdom产品入口]]
- [[02-PROJECTS/TileScape/游戏逻辑/需求-MergeJoy参考下的二合功能修改|TS需求对话对应文档]]

### 2026-12-11 补充圣诞主题实拍

[全期图册](资源图册.html)已补场景30主界面及顶部细节，默认打开该主题。用户原图保存在[截图来源清单](assets/20261211-user-screenshots/sources.json)，尺寸分别为(581, 1278)和(427, 273) px。按外观对应主题，截图自身未确认版本和账号轮次；其余页面继续留空。顶部由背景Sprite、mini30 Spine角色与独立UI组合，非整张背景图；依据已核主题包mergemini_scene_30中的mini30_SkeletonData、mini30_Atlas及idle动画引用。直接Sprite清单不代表完整Spine间接用图。

### 圣诞顶部实际资源拆分

[图册场景30资源拆分](资源图册.html#scene30-top-resources)新增四张背景／舞台原图、mini30原始纹理、73个atlas区域预览及[下载包](../../../../../06-PRODUCT-ASSETS/PiggyKingdom/2.7.4/02-Art/merge-albums/scene30-top/圣诞顶部资源.zip)。糖果柱、灯、雪堆饰物及雪人／鹿均在同一Spine图集中。包内Texture2D实测1024×474，atlas坐标空间1064×492；部件展示按归一化坐标取图，非独立Sprite或最终骨骼姿态。原图、atlas、skel及对象引用链保存在[证据目录](../../../../../06-PRODUCT-ASSETS/PiggyKingdom/2.7.4/02-Art/merge-albums/scene30-top/evidence.json)。现有851件直接引用统计不变。Chrome验证原图加载、73区、主题隔离及桌面／390px布局通过；未运行Spine动画或完整还原动态UI绑定。

### 2026-12-11 全期背景与Spine补齐

[全期图册](资源图册.html#complete-theme-resources)覆盖30个当前配置主题，主题库存3449个图片对象、24套Spine、452个区域；原直接引用图更新为853件。提供逐期及全类型原始Bundle／原图／骨骼文件下载。主题导出和Spine纹理缺口均0；共用UI尚有2个图片对象未取得。验证与来源见[[02-PROJECTS/产品分析/PiggyKingdom/活动/背景与Spine完整资源核查-2.7.4]]。上述为导出阶段记录；当前原件在`06-PRODUCT-ASSETS/PiggyKingdom/2.7.4/02-Art/merge-albums/complete/`，网页可独立浏览。

组合效果补充：本册Spine条目已加入原始骨骼渲染的完整造型及效果PNG下载。Joy30另有背景＋角色整体拼合；其余为骨骼预览，非完整页面实拍。[[02-PROJECTS/产品分析/PiggyKingdom/活动/背景与Spine完整资源核查-2.7.4#2026-12-11 组合效果预览|来源、预览与验证]]。
