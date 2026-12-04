---
title: Windows 持续产品分析流程
date: 2026-12-01
tags: [产品分析, Windows, 版本跟进]
---

# Royal Match 产品分析流程（Windows）

持续研究以**包体的产品差异**为主。38911 首包基线及 39781 同架构试比已验收。新版到站后先归档并生成文件差分，再从变动的关卡、活动、经济或资源定位消费位置。实际曝光、交易或状态变化另以专用模拟器取证。[38911 基线验收与同架构版本试比](38911基线验收与同架构版本试比.md)。

| 阶段 | 谁来做、何时做 | 留下什么 |
|---|---|---|
| 获取包体 | Windows 计划任务检查新包，亦可手动投递 | 版本、来源、原件、分包清单和哈希 |
| 建立首包基线（首版已验收） | 从固定原包解出全部分包与成员，重建对象清单，再逐模块还原业务含义 | 原包指纹、可重建的清单、业务字段与消费位置、已验覆盖及缺口 |
| 解释新版差异 | 用新版对照已验收的基线模块与本机相邻版 | 同一业务键的旧值、新值、触发条件、产品影响及待验证处 |
| MuMu 加载 | 需要设备证据时，在专用实例核对安装集合，按需升级并启动 | 实际安装版本、分包对应关系、账号别名和可达页面 |
| 场景采样与资源拆解 | 按问题取操作前后证据；包内分析可先行，运行下载资源在场景加载后补取 | 两次观测、配置原值、资源对象清单、触发条件和缺口 |
| 写回调研 | 在现有专题中更新结论、证据和下一项 | 可阅读的产品文档、必要附件、可复核的原始路径 |

接续工作使用[Royal Match 版本差异基础表](Royal%20Match版本差异基础表.csv)。Windows 用户登录期间每日 10:00 查源、收包、建立索引并更新这张表。重复运行保留人工研究备注和专题文档列。日常作业输出基础表与原始证据，专题文档在指定研究题目时编写。[调度结果](../../../06-PRODUCT-ASSETS/RoyalMatch/Incoming/product-report-status.json)

### 网页查看包体与交付线索

[版本对比主报告](可视化/Royal%20Match版本观察.html) 是长期固定的阅读入口，与增量基础表在同一次每日收件后刷新。首版作参照，后续版本与相邻前版比较，在同页最上方追加。每版直接展示关卡、活动与玩法、商业化、装修和资源变化；图片依据区域编号、资源包名或 Android 文件路径与条目对应，并注明所属版本。各版的研究备注从基础表带入，专题按需编写。网页可离线打开。包内图集从资源分包内的 UnityFS 文件选择 Sprite，详情含原始尺寸、序列化文件、对象 ID 和证据入口。目录新增的资源名会和各分包的成员路径、IL2CPP 元数据字符串交叉核对。只有代码命名规则时保留为线索；模板匹配具体目录键时注明关联。远端发布、下载和账号曝光由对应运行样本验收。

### 版本简报的写法

主报告每版先列两份本机样本的游戏版本、渠道日期、架构，再用玩家能观察到的变化作小标题。每条说明旧版已有的行为、新版改变的条件或结果，并尽可能给出关卡编号、前后步数或可核实的奖例。具体开放时间、账号分组与价格依证据标注。新包先从增量记录生成简报，复核后的正文保存在可视化目录的版本简报.json，按两份样本的指纹匹配。逐项资源图和方法证据留在同一版下方。

实验清单按版本比较 AbTestHelper 中名称以 Is、Get、Should、Can 或 Has 开头的查询方法，展示新增、移除、同名沿用及两版索引。方法名数量不能直接换算为实验个数，同名也不能说明方法内部行为一致。线上开测或全量开放需分配记录。

### A/B 分组影响怎样追加

从 40220 → 40700 开始，对新增查询读取新版实现，对移除查询回查旧版。每版在主报告写出触发位置、配置键与取值、同一条件下的玩家差异，并区分代码确认、推测与线上待证。多个查询可以服务于同一个实验。相关同名方法也要检查是否改写了条件。

每对样本保存 experiment-branches-from-旧样本指纹.json，记录原生库与元数据指纹、方法地址、直接调用及可还原的输入输出。自动试算限定为可读的 ARM64 简单条件，其他槽设为 0。复杂条件、其他架构或没有找到消费者的查询保留待核。复核后的玩家影响存于新版索引目录的 experiment-impact-review.json，绑定两份包的指纹；新版本重新核对，不继承上一对样本的结论。

### 活动与礼包的机制复核
     
主报告按相邻版本的目录变动定位活动与商业化模块。每个新样本从本版元数据与架构分包核对入口、触发或购买、奖励和待证数值。直接调用、配置字段、运营推测和待验证项分别标记。代码存在只证明这一版具备该机制，是否为本次新增，需两版证据。包内无法还原的价格、奖励档和曝光条件写明所缺的配置或观测。
     
各样本在 package-index 的 product-mechanics.json 保留方法名、地址、直接调用与输入指纹。已复核的重点解读可写入同目录的 mechanism-review.json，并绑定本版元数据和原生文件的 SHA-256。新版重新核对调用后才展示规则；新模块先记录可定位的行为和缺口，补充复核结果后再刷新同一页。
     
### 基础表怎么用

以 UTF-8 打开 CSV。先筛“层级＝模块核对”看每段覆盖范围，再看“业务差异”；文件、资源、关卡和程序明细可按同一版本对追查。只有一个样本时明确标为未比较。填写“人工研究备注”和“专题文档”；“记录键”用于重跑对位。初次取最近三个月，后续保留累积历史。

## 1. 获取新版本并归档

1. 将已下载完整的单个 APK、XAPK 或 APKM 放入收件目录。下载中的文件用临时扩展名，完成下载后再改名。单独提供的安装分包应集中在一个目录，通过下面的 `track` 命令整体导入。Android 包名按 Manifest 校验。
2. Windows 计划任务 `LG-ProductAnalysis-RoyalMatch-Inbox` 每天 10:00（上海）扫描一次，使用当前用户的登录会话；已启用错过运行后尽快补跑。本机收件每次执行；当日首次成功的来源检查完成后，后续轮次跳过网络请求。它按文件标识、大小、时间和成功回执跳过未变化的投递。新输入以 SHA-256 校验并存入版本目录，重复内容复用原清单。错误显示在 [last-scan.json](../../../06-PRODUCT-ASSETS/RoyalMatch/Incoming/last-scan.json)，本轮执行失败时两小时后重试一次，随后回到每日计划。
3. 版本从 APK Manifest 的 versionCode 取得。每版 `00-Package` 保存原件，`01-Decoded/package-index` 保存索引，索引下 `comparisons` 保存差异路径和简报。按分包名和包内路径比较解压字节的 SHA-256，单侧分包另列。后到的中间版本会与前后两个本机近邻补做差分。公开发行连续性另查版本列表。


### APKPure 版本来源

使用[用户提供的历史版本页](https://apkpure.com/cn/royal-match/com.dreamgames.royalmatch/versions)定位产品。本机命令行访问中文版返回 HTTP 403，采集器使用同一站点公开的 [APKPure Lite 历史列表](https://apkpure.net/royal-match/com.dreamgames.royalmatch/versions)和版本详情页的 XAPK 下载按钮。

- 从研究基线 38911 起，检查列表当前展示的版本并补本机缺版；更早的历史包仍可手动导入。默认采用详情页主下载按钮对应的变体，记录实际分包架构。只对共同分包比较内容。
- 下载在临时目录内进行。先核对网站公布的文件 SHA-256、XAPK 清单、APK Manifest 的包名和版本，再送入归档、差分和版本索引。每版的 `00-Package/APKPure-<SHA256>.json` 保存详情页、下载 URL、大小、哈希和实际分包。
- 来源每天成功检查一次；临时网络失败或页面格式变化时，将错误写入[来源状态](../../../06-PRODUCT-ASSETS/RoyalMatch/Incoming/apkpure-status.json)，执行失败时由 Windows 在两小时后重试一次。立即复查可执行下面的 `--force` 命令。[来源采集脚本](../../../scripts/product-analysis/apkpure_source.py)

### 手动入口

在 PowerShell 中可直接运行。下例使用已归档的安装集合复测。工具路径随设备变化时，`AAPT_EXE` 可指定 Android SDK 的 `aapt.exe`，`MUMU_BIN` 可指定含 MuMuManager 和 ADB 的目录。

```powershell
$pythonExe = 'D:\LibraryG\06-PRODUCT-ASSETS\_Tools\unity-analysis\Scripts\python.exe'
$packageTool = 'D:\LibraryG\scripts\product-analysis\packages.py'
& $pythonExe -B $packageTool inbox
& $pythonExe -B 'D:\LibraryG\scripts\product-analysis\apkpure_source.py' --force
& $pythonExe -B $packageTool track 'D:\LibraryG\06-PRODUCT-ASSETS\RoyalMatch\40700\00-Package\installed'
Get-ScheduledTaskInfo -TaskName 'LG-ProductAnalysis-RoyalMatch-Inbox'
```

其他 Android 产品可在子命令前传 `--product 英文目录名 --package 实际包名` 后执行 `track`。每个产品独立归档；当前后台收件只启用了 Royal Match。计划任务可在 Windows 任务计划程序中按上述名称暂停、恢复或更改周期。[包体入口](../../../scripts/product-analysis/packages.py)

## 2. 先验收基线，再解释差异

- **验收首包。** 固定原件、包名、版本和 ABI，逐分包校验成员，建立 DEX、Unity 对象和原生库索引。关卡、活动、经济和表现各自记录分母、已还原数量、业务键与未解释项。检查规则由谁读取、在什么条件下写入状态；涉及界面、声音或到账时补对应样本。解析失败要列影响的模块和最小补证动作。[38911 当前覆盖](任务-38911产品拆解与续研.md#38911基线验收)
- **保存证据。** 每条产品结论写明构建和 ABI、原包或运行批次、分包内路径、对象 ID／字段／方法、输入与产物 SHA-256、工具版本与复跑命令。记录预期、实际、适用范围；区分包内默认、客户端选择、账号实测及未知。从空目录重建，按相对路径和内容哈希复核产物。
- **跨版对位。** 先核对渠道、架构及双方共有分包。关卡用关卡标识和变体，活动用配置键，表现用资源名及引用关系；path ID 只定位各版内部对象。先比结构化字段，再查加载或消费位置。ABI、构建 GUID 或打包顺序的变化单列，暂时解释不了的差异留在简报。
- **跟新版本**时先读差分简报，再回到两个版本的成员路径和哈希。若变化只涉及构建设置，在简报中说明即可。若涉及活动配置、关卡数据、资源包或实际逻辑，写下「哪个玩家，在什么条件下做什么，预期哪一项会变」，并从旧专题找一个可对照的场景。
- **跟同版运营**时可从自然换期或新活动曝光直接开始。固定安装集合和账号样本，另记期号、截止字段及设备时间，再比对前后变化。

例如 39781 → 39933 的主包 Unity 容器发生变化。展开 9,354 个对象后，变化收敛到版本号和构建 GUID 两个设置字段；六个 DEX 的行为影响仍待单独核对。[对象级证据](../../../06-PRODUCT-ASSETS/RoyalMatch/39933/04-ReverseEngineering/39781-to-39933/objects.json)

## 3. 在专用 MuMu 加载并核对目标版本

首选已有的“产品分析”。需要保留新版账号、验证旧构建或取得干净状态时，可在 MuMu 多开管理器新建“产品分析-用途”（如“产品分析-38911”），登记实际编号。Player、主实例 0 和其他非研究设备排除在调研之外。以下命令在 Windows PowerShell 执行，编号与名称按本次使用的研究专机填写。

~~~powershell
$mumuBin = 'E:\MuMuPlayer\nx_main'
$adb = Join-Path $mumuBin 'adb.exe'
$pkg = 'com.dreamgames.royalmatch'
$instanceIndex = 1
$instanceName = '产品分析'
if ($instanceIndex -le 0 -or $instanceName -notmatch '^产品分析(?:-[^/\\]+)?$') { throw '请选择研究专机' }
$inst = & (Join-Path $mumuBin 'MuMuManager.exe') info -v $instanceIndex | ConvertFrom-Json
if ([string]$inst.index -ne [string]$instanceIndex -or $inst.name -cne $instanceName -or
    $false -ne $inst.is_main -or $inst.info_source -ne 'rpc' -or !$inst.is_android_started -or
    $inst.adb_host_ip -ne '127.0.0.1') {
    throw '请先核对并启动专用实例'
}
$serial = "127.0.0.1:$($inst.adb_port)"
& $adb connect $serial
& $adb -s $serial shell getprop ro.product.cpu.abilist
& $adb -s $serial shell dumpsys package $pkg | Select-String 'versionCode=|versionName='
& $adb -s $serial shell pm path $pkg
~~~

| 实际情况 | 加载方式 |
|---|---|
| 已有目标版本 | 按下方方法比对已装分包 SHA-256；匹配后直接启动。相同 versionCode 下仍可能有不同架构或渠道构建。 |
| 未安装或需要升级 | 先保存旧版待比较的场景、账号别名和进度。单 APK 用 `& $adb -s $serial install -r $apkFile`；XAPK/APKM 先用归档工具取出清单对应的主 APK、Unity 资源分包、适配实例 ABI 的分包及所需配置分包，把选定文件的完整路径放入 PowerShell 数组 `$apkFiles`，用 `& $adb -s $serial install-multiple -r @apkFiles` 一次安装。 |
| 已装版本高于目标、签名冲突或架构不符 | 保留当前研究账号，改用该版已有快照开展离线分析，或另行安排对应版本的独立测试实例。记录安装返回信息和本轮可核验的范围。 |

安装返回 `Success` 后，重新读版本和 `pm path`，再计算设备端每个 APK 的哈希。打开[版本索引](../../../06-PRODUCT-ASSETS/RoyalMatch/Windows版本索引.md)中的目标清单，将结果与所选分包的 `splits.*.sha256` 对位。设备上的文件名可能与 XAPK 的成员名不同。记录匹配的分包及多出或缺失项；仅匹配部分时只引用那些部分的静态结论。

~~~powershell
$paths = & $adb -s $serial shell pm path $pkg
foreach ($line in $paths) {
    if ($line -like 'package:*') {
        $deviceApk = $line.Trim().Substring(8)
        & $adb -s $serial shell sha256sum $deviceApk
    }
}
~~~

从模拟器桌面启动游戏。首次进入时等初始资源加载结束，记录实际页面、账号别名、关卡及目标活动入口。遇强更、网络错误、活动锁定或缓存尚未下发，保存当时的画面和条件，静态部分仍可继续。2026-12-01 本机复核时，专用实例已装 40700，实际三个 APK 与 40700 的归档清单全部匹配，本轮复用现有安装。

## 4. 进入场景，采前后两份证据

先写下可区分两种解释的观察。查资源加载，进场前后各记目标 Bundle 的名称、路径和哈希；查奖励，取对应库存或领取标记；查换期，取旧期与新期的 ID 和截止时间。若资源在首次启动时就会下载，基线应提前到启动前采；已存在的缓存记为本次观测的起点。


在上一步核实的研究专机上打开目标页面。根据实拍进行一个正常动作，结果稳定后取后照。填写能区别该样本的账号别名，跨期或跨会话时另行核对身份。下例沿用已核实的编号和名称。

```powershell
$pythonExe = 'D:\LibraryG\06-PRODUCT-ASSETS\_Tools\unity-analysis\Scripts\python.exe'
$sceneTool = 'D:\LibraryG\scripts\product-analysis\scene.py'
$sessionDir = & $pythonExe -B $sceneTool before --instance $instanceIndex --instance-name $instanceName --account '专用实例-样本A' --note '每日奖励面板'
if ($LASTEXITCODE -ne 0) { throw '场景前采样失败' }
# 根据当前实拍进入帮助页，再执行下一条。
& $pythonExe -B $sceneTool after --instance $instanceIndex --instance-name $instanceName --account '专用实例-样本A' --session $sessionDir --note '打开每日奖励说明'
```

入口实查实例名、RPC 返回的端口、前台应用、用户、版本和已安装分包 SHA-256。每阶段持有独立截图和时间范围；`after` 对位起始绑定，输出 `delta.json`。当前缓存采样范围为 Royal Match 的外部关卡目录 `files/RemoteLevels`，各文件逐个读取。涉及活动期号、奖励到账或其他缓存时，按问题增加相应观测，并在报告中标注来源。[场景入口](../../../scripts/product-analysis/scene.py)

## 5. 按问题拆配置、逻辑与资源

| 要回答的问题 | 去哪里取、怎么拆 | 交付到什么粒度 |
|---|---|---|
| 关卡目标、活动档位或奖励为何如此 | 从包内默认配置找到内部键，再查该账号已落盘的期次、档位和进度；必要时对位相关读取方法。涉及多个 SQLite 字段时使用同一只读事务或一致性备份。 | 表或键、原值、单位、选中条件、版本；验证到账再补动作前后库存。 |
| 某个界面、动效或声音从哪里来 | 在包内索引和场景前后的下载目录找目标 Bundle。记录设备原路径、版本、SHA-256，连同依赖及侧车文件保存。用 UnityPy 或 AssetRipper 按序列化文件、对象类型、path ID 识别对象，沿 Prefab、组件和调用者对位同状态实拍。 | 对象清单、引用关系、实际导出和未解析项。图片进 `02-Art`、声音进 `03-Audio`；原始运行下载件保留在 `05-Runtime` 的采集批次里。 |
| 哪个操作触发或恢复某个状态 | 从入口、配置字段或状态写入点定位消费者。Android 层按需查 DEX；Unity/IL2CPP 配对同构建的原生库和 metadata，跟到条件、写入及后续读取。 | 关键方法、输入条件、写入字段、样本版本和仍不可见的服务端选择。方法及核对记录归 `04-ReverseEngineering`。 |

Lava Quest 提供了可复用的资源拆解例子：历史设备样本里取到六个已下载 Bundle，先保存哈希，再按 Bundle 和 path ID 导出 238 个 Sprite，并整理了 Prefab、动画和音频清单。查某个动作时，可直接沿对象回到原 Bundle，再到场景核对触发时刻。[取证记录](<活动/Lava Quest/证据与验证-2026-10-26.md>) · [资源与表现](<活动/Lava Quest/资源与表现-38911.md>)

## 6. 写回专题并留下接续点

1. **写产品结论。** 打开已有活动、关卡、经济或运营专题，先用一句话回答本轮问题，再写适用版本、账号与期次、关键字段或对象、实际观察、边界。新发现优先修订已有章节；新模块才加专题并挂到[研究索引](_MOC.md)。
2. **归资源和证据。** 安装包、批量导出、代码索引及原始采样留在 `06-PRODUCT-ASSETS/RoyalMatch/<版本>/`，从[资源路径索引](资源路径索引.md)可追到相应批次。正文、必要截图、选用的表格或演示页随专题进入 `02-PROJECTS/产品分析/Royal Match/`。报告内的精选附件用相对链接，让其他设备也能阅读。
3. **更新接续点。** 版本简报列出已解释的变化、待验证项和来源；持续任务主档只更新研究进度及下一次具体动作。当次操作记入 Windows Daily。收尾时打开正文的附件和证据链接，核对版本、分包和采样时间。

**一轮完成的例子。** 40700 在同一安装集合上完成了“每日奖励面板 → 说明页”的实拍，前后 118 个已缓存关卡文件哈希相同。报告可以确认本次页面跳转及指定目录的结果；奖励是否入账仍需领取前后对应状态。两张选图随报告保存，原始截图、安装绑定和缓存差分可从报告回查。[版本简报与覆盖清单](Windows版本跟进-39781至39933与40700实采.md)

## 调度与维护

首轮已用 39781→39933 验收相邻版本，用 40700 实测页面切换。2026-12-01 将收件与查源统一改为每日 10:00。用户提供的最近五个版本日期相邻间隔为 1、9、8、10 天；日检可兼顾相邻两天的补丁。需要立即导入时可手动执行收件命令。同版运营仍按换期或目标场景到达触发。单个场景采样阶段本机约三秒，实际等待页面、跨期及人工核对另计。APKPure 取得的样本也进入同一版本索引。原始证据按 [[02-PROJECTS/产品分析/资源目录规范]] 保存，选入简报的画面随产品报告归档。
