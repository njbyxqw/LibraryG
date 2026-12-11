---
title: Piggy本地Joy调研操作手册
date: 2026-12-11
type: reference
status: current
tags: [产品分析, PiggyKingdom, MergeJoy, 本地实验]
---

# 本地Joy调研操作手册

适用已授权的本机产品分析模拟器。已验证样本为2.7.4／204；机制解释部分引用2.7.3恢复方法体，不视为两版代码完全一致。本文记录可复用步骤，不是任意期次一键开启脚本。

## 已验证结果与限制

2026-12-11，产品分析实例1、主线60关，Joy原本已开启且个人轮次53已存在。只将AutoP内Joy门槛106改60，曾进入冬日棋盘；没有人工改Joy开关或期次。联网启动后磁盘门槛恢复106，重复启动入口不稳定。移走一个已有board包后游戏自动补回，不能区分CDN新请求与HTTP缓存，也不能声称六个包均是此次新下载。

详细证据：[[02-PROJECTS/产品分析/PiggyKingdom/代码框架/活动配置与资源加载-2.7.3#本地Joy开启实验（2.7.4／204）]]。

## 备份、修改与验收

1. 用MuMuManager核实实例名、运行状态与ADB端口；本次是实例1“产品分析”、`127.0.0.1:16416`。每次调用前确认ADB连接，不把此端口当固定值。核对包`com.olleyo.piggy.king.free`、版本与Android用户。
2. 强停应用，确认`pidof`为空。保存私有`shared_prefs`与`files/Databases`，以及外部files根目录的文本存档和两个并列目录`config/`、`config_remote/`，不是`config/config_remote`子目录。备份须能解包、记录SHA256与成员清单。另存bundle清单；本轮没有全量备份bundle。
3. 读取实时AutoP密文`/sdcard/Android/data/com.olleyo.piggy.king.free/files/M3.M3AutoPInfo_FIXK.txt`。按已有本地材料解密：Base64→AES-CBC→PKCS7。密钥材料仅留在本机原始证据，不复制到正文。
4. 解析外层JSON，再解析字符串字段`config`，再解析其`mergemini_start`字符串。先核实开关、选表、等级和活跃天数；本次原值为level106、day1。仅把level改为当前主线60，保留字符串嵌套格式。不得盲目覆盖其他活动、开关或服务器字段。
5. 校验差分：外层其余字段、config其余字段、start除level外字段均不变；加密后再解密回读一致。保留源密文、目标密文、解密JSON和校验记录。
6. 再次确认应用停止，设备源文件SHA与取样一致才写入。先推到`/data/local/tmp/`，再以`cat 临时文件 > 原路径`覆盖内容，核对原路径权限／所有者和写入SHA。源已变化则重新取样，不覆盖更新后的存档。
7. 使用显式组件冷启动：`com.olleyo.piggy.king.free/com.unity3d.player.MainActivity`。截图核实入口和实际棋盘；随后回读AutoP与个人存档，区分“内存已消费”“磁盘仍保留”“入口跨重启稳定”三种结果。
8. 对照主线、金币、体力、建造等基线，记录游戏自行初始化产生的变化。本轮最终主线60、金币5607、体力5、建造4；停留Joy棋盘。不要据此声称全部存档字节不变。

PowerShell调用解密脚本前设`$ErrorActionPreference='Stop'`；检查ADB退出码、输入存在且非空、输出可解析。既有解密脚本在缺输入时可能输出误导性成功提示，不能只看末行文字。

## 单包缺失恢复实验

只选择已备份的目标包及其CompareInfo边车：记录原路径、长度、SHA；拉到主机后校验，再移到应用files根目录临时held路径。验证bundle目录目标缺失后启动，观察游戏自动恢复，并比对恢复文件。不要手工推回原包后将其描述为自动下载。最后确认主机备份及恢复文件均正确，再清理对应held副本。

本轮目标`mergemini_board_30`为10902字节，自动恢复与原始SHA一致；缺网络请求证据，下载来源未确认。

## 回退与网络

仅回退门槛时：强停、备份当前值、按同样哈希和元数据校验流程恢复对应原AutoP。若线上已刷新，应先比较差分，避免旧AutoP覆盖新配置。完整恢复私有／外部备份会撤销实验后的进度，必须按恢复目标选择，不自动整库回退。

本次尝试关Wi-Fi导致TCP ADB失联，未取得有效离线结果；不作为成功方法复用。恢复通道为MuMuManager的实例shell，例如本机`E:/MuMuPlayer/nx_main/MuMuManager.exe sh -v 1 -c 'svc wifi enable'`，恢复后重新连接ADB并回读网络状态。本轮最终wifi_on与mobile_data均为1。

## 指定期次或主题：可行性与待验证步骤

| 目标 | 当前结论 |
|---|---|
| 当前已存在的Joy轮次进入棋盘 | 已实测，但门槛会恢复，入口不保证跨重启稳定 |
| 选择配置中已有主题做本地体验 | 有配置与资源基础，尚未实际切换验证 |
| 任意历史期次完整复现 | 未证明；当期配置、资源、排期、棋盘与BP领奖状态可能不同 |
| 配置未列明的新期次 | 不推算映射，不承诺可开启 |

2.7.4的`scenes_new`示例：轮次52→配置行1029→视觉场景29（秋季）；轮次53→配置行1030→视觉场景30（冬日）。个人存档`scene=1030`是配置行ID，不能写成30。配置表新旧映射不能混用。

选期验证需要依次确认：实际选用配置与映射→本地ActivityPlan优先排期→活动时间窗／开关→个人curRound与锁定配置→棋盘、isViewed、完成／领奖状态→主题包与相关BP。`GetSystemOpenItem`优先选有效本地排期，单改服务器窗口缓存不保证生效；`EnterGame`在isViewed已真时恢复旧盘，单改scene可能仍见旧棋盘。不能把删除整个个人存档当成无损换期方法。

下一次试验应单独备份，选一个已有映射主题，以进入正确新盘、回读映射、资源齐全和重启结果为验收；此方案尚未执行。

## Joy代币：字段与验证边界

前一轮开启实验最终快照中：coins=0、totalGetCoins=2、totalCostCoins=2、curRound=53、scene=1030、isViewed=true。随后按用户授权完成加200与扣币验证，见下一节；不要把前一轮0余额当当前值。

`coins`是Joy投放代币，不是主线金币。底部角标为coins加暂存件数；暂存后进先出且优先取出，不扣coins。暂存为空且棋盘有空位才花1币投放；满盘不扣。正常关卡奖励除增加coins，还增加累计获得数、阶段获得数与通关计数，所以直接设余额不等同真实关卡发奖或服务端发放。

已验证流程：停应用并独立备份个人存档→仅将coins增加指定数量→加密往返与语义差分校验→启动回读→在暂存为空且有空格时投放一次→切Android后台并确认保存落盘→再次冷启动回读余额、棋子及消费计数。不要为了模拟自然奖励任意改累计数或伪造通关事件。

其它二合需分别核对其存档、币种与发放消费者，不能把Joy字段直接推广到所有玩法。

## 加200代币、重启与扣除实测（2026-12-11）

用户授权：先备份当前Joy，加200，验证重启保留和正常投放扣除，通过后保存方法。本轮为产品分析实例1、Android用户0、2.7.4／204，19:52起；未切期、未改主线或普通金币。

| 验收点 | 观测 |
|---|---|
| 起点 | coins=0，轮53，scene行1030，MergeMiniConfig_1；暂存为空，棋盘有3个空格 |
| 备份 | 停应用后私有108成员、外部98成员；所有归档成员完整读取与SHA256校验通过 |
| 人工代币改动 | 仅MergeminiUserInfo_FIXK.txt的coins由0→200；加密往返、其余JSON语义相等、源SHA与写后SHA通过；权限／属主仍660／10070／1078 |
| 首次冷启动 | 回读coins=200；进入棋盘后实际角标200 |
| 投放一次 | 点击底部投放口一次；角标200→199，空格索引3生成id10101，其余格不变；暂存仍为空 |
| 保存 | 点击后约3秒及关闭棋盘再等10秒的文本快照仍200；发送Android HOME键后等5秒，回读199，整体及stageInfo的totalCostCoins均2→3 |
| 不再改余额的冷启动 | coins仍199，消费计数3，新增棋子保留；重新进入棋盘显示199 |
| 最终状态 | 留在Joy第53轮冬日棋盘，199代币；totalGetCoins仍2，未伪造获得统计或通关事件；首页可见主线60、金币5607、建造4 |

**保存要点：** UI变化不等于外部文本立即落盘。本轮在Android HOME后取得已保存199的快照；没有定位全部定时／生命周期保存触发，不能断言只有HOME能保存。以后投放后先切后台、回读确认，再强停验证，避免把仍未落盘的200误判为扣币无效。

**入口单独处理：** 两次未改AutoP的冷启动均未见Joy入口，因此为进入棋盘分别从实时AutoP只改`config.mergemini_start.level`106→60，记录独立源／目标和校验。没有重复发币。最终AutoP磁盘值再次为106；币余额保存成功不等于入口永久开放。

### 本轮可复用操作与回退

实际脚本：`06-PRODUCT-ASSETS/PiggyKingdom/2.7.4/05-Runtime/20261211-joy-coins200/experiment.ps1`，有backup、patch、snapshot、launch、screen、tap、stop及单独unlock动作；`verify.py`核对快照链、格子差分、归档和附件哈希。脚本绑定本批次、实例和+200，重复patch会拒绝；下一次必须创建新批次、重新核实实例及实时源，不能删除防重复记录后重跑。

关键文件是外部`/sdcard/Android/data/com.olleyo.piggy.king.free/files/MergeminiUserInfo_FIXK.txt`。复用原AES-CBC／PKCS7／Base64方式，修改`coins=原值+增量`，其余字段不动。写入前检查停进程和源SHA，临时推送后覆盖原文件内容，再回读SHA；币数校验应使用存档及UI，不只看包含暂存件数的角标。

若撤销整个本次棋盘实验，停应用后恢复本批次`before-MergeminiUserInfo_FIXK.txt`会同时撤销投放棋子和实验内该存档进展；若只调余额，则必须重新取实时存档做新的最小差分，不能覆盖整份旧档。相关AutoP辅助补丁独立回退，当前已自然恢复106。本轮按用户要求保留199与新增棋子，未执行回退。

原始批次：`06-PRODUCT-ASSETS/PiggyKingdom/2.7.4/05-Runtime/20261211-joy-coins200/`，含归档、前后密文／JSON、两次AutoP辅助补丁、脚本、逐阶段截图与`verification.json`。私有SHA256为`be117ff0720d087557121c665900cf077d2177aba48afb18ea558af5b6ac3965`；外部为`2f9cf7ae81d4d8f0dfee1c20844b4b94b87de3fc3f5ed8a6f966715e3787e289`。

共享证据：`02-PROJECTS/产品分析/PiggyKingdom/assets/joy-coins200-20261211/`含200、投放后199、重启后199三张实拍和安全验收JSON。仅本机本轮一次投放验证，不证明跨期、云同步或所有二合均有效。

![重启后Joy棋盘保留199代币](../assets/joy-coins200-20261211/final-board.png)

## 来源与复用材料

- 原始批次：`06-PRODUCT-ASSETS/PiggyKingdom/2.7.4/05-Runtime/20261211-joy-local/`；包含`private-before.tgz`、`external-before.tgz`、`autop-prepatch.*`、`autop-joy60.*`、`patch-verification.json`、`cleanup.json`与最终快照。主机备份归属本轮，不覆盖复用。
- 私有备份SHA256：`9599735e6f87fbcf481ac0d8998aca33144c4d3e26de898b011c96b45347cc3c`；外部备份：`e8f8a46e889c1b20f26d514dcd87967f39d27ad5ec8269fda1e8ddc06506c0e4`。
- 本地解密工具及材料目录：`06-PRODUCT-ASSETS/PiggyKingdom/2.7.3/04-ReverseEngineering/merge-fantasy/`，`decrypt_one.ps1`与`crypto-material-local.json`。
- 规则证据：[[02-PROJECTS/产品分析/PiggyKingdom/活动/MergeJoy/逻辑与配置-2.7.3]]；`MergeDataModelBase_1.il.txt`的TryReceiveLevelReward（0x060011ba），Joy的EnterGame（0x06001DF8）与ConvertCoinToDefaultItem（0x06001E18）。
- 映射：[[02-PROJECTS/产品分析/PiggyKingdom/活动/二合候选排列与全轮次配置-2.7.4]]。截图及安全验收摘要：`02-PROJECTS/产品分析/PiggyKingdom/assets/joy-local-20261211/`。

初次手册归档未操作设备；后续加200实验已按上节独立记录。仍未切换期次，不推断服务端作弊判定或分组已改变。
