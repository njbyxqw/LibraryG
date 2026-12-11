---
title: Workshop 工程与交付索引
date: 2026-12-10
type: index
status: current
tags: [Slice, 代码定位, Android, 交付]
---

# Workshop 工程与交付索引

Windows工程 `D:/workspace/Slice/Unity`，Unity `6000.3.29f1 (96d2fe17529c)`。2026-12-11经用户授权，在上层 `D:/workspace/Slice` 建立Git仓库，`main` 首次提交 `511c7c8e871c1db852ba0c80d46da7af4c94f850`；已上传至私有仓库 [njbyxqw/Slice](https://github.com/njbyxqw/Slice)，远端main与首次提交SHA一致。历史交付仍按下方哈希与记录追溯。

## 仓库与Fork使用

> 来源：2026-12-11用户确认的独立私有仓库方案、本机Git及GitHub回读、Fork配置与界面核验。以下为已执行状态，仓库首传不等于游戏功能验收完成。

| 项目 | 当前配置 |
|---|---|
| GitHub | [njbyxqw/Slice](https://github.com/njbyxqw/Slice)，Private |
| 本机仓库根 | `D:/workspace/Slice` |
| Unity打开目录 | `D:/workspace/Slice/Unity`，6000.3.29f1 |
| 默认分支与上游 | `main` → `origin/main` |
| origin | `git@github.com:njbyxqw/Slice.git` |
| 首次提交 | `511c7c8e871c1db852ba0c80d46da7af4c94f850`，116文件、8580行 |
| Fork入口 | `Work` 工作区 → `Slice`；与LG、TS、MT并列，当前选中标签可随用户操作变化 |
| 本机命令行 | GitHub CLI 2.106.1，账号njbyxqw已登录；SSH认证已通过 |

### 内容归属与跟踪范围

- **Slice仓库**：Unity `Assets/`（含全部`.meta`）、`Packages/`、`ProjectSettings/`及忽略规则；根目录旧WebView原型`src/`、`assets/`、`tests/`、`AndroidManifest.xml`、`build.ps1`、`试玩.ps1`。README已区分当前Unity与历史原型的运行/构建入口，AGENTS提供LG桥接，`.gitattributes`固定共享文本换行。
- **LG**：开发方案、研究结论、代码定位、进度与Daily继续归本项目及产品分析目录；不复制整库到Slice，不建立LG子模块，也不把项目README/AGENTS作为独立长期规范源。
- **不跟踪**：根`build/`、`Unity-Slice197-Verify/`、Unity Library/Temp/Logs/Builds/UserSettings/.utmp、IDE生成文件、签名密钥与安装包。原始参考包和采集证据留本机资产区。APK后续按需作为Release附件，本次尚未发布Release。
- 首传前Unity核心104文件约0.32 MiB，全部候选116文件合计356374字节，无大于50 MiB文件；该批无需LFS。体积与扫描结果仅针对首次提交，不保证后续新增文件。

### 日常使用

1. 在Fork的`Work`工作区选择`Slice`，查看Local Changes；`LibraryG`标签对应知识库，两者分别提交。
2. 检查改动及待提交清单，确认后Commit，再Push到origin/main。设备切换前按LG既有同步规范提交推送，另一设备从最新远端开始工作；已有本机修改时先核对差异。
3. 用Unity Hub打开仓库内`Unity/`，不要把仓库根当作Unity工程，也不要把旧WebView的`build.ps1`当作Unity构建入口。
4. AI后续commit/push仍遵守LG授权边界；首次建仓授权不自动延伸到之后的开发提交。

## 首次入库执行状态（2026-12-11）

- **已完成**：按用户授权补根忽略/换行/README/AGENTS、初始化main、提交116文件、创建私有远端并push。API回读`isPrivate=true`、`isEmpty=false`、默认main；`git ls-remote`确认远端main与首次提交完整SHA一致。
- **已验证**：Unity `.meta`完整，常见凭据格式扫描无命中；旧WebView的`node tests/check.cjs`和`node tests/end-to-end.cjs`通过。新增四文件空白检查通过；全量检查仍有既有Unity序列化文件等行尾空白，保留原件。本次未重建Unity、未重跑游戏整体验收。
- **Fork已接入**：通过应用打开本机仓库，settings回读Work包含Slice，界面显示Slice与首次提交。Fork启动时自行完成内部Git更新。整理时活动标签已切回LibraryG，这是用户界面状态，不影响Slice已接入。
- **首传边界**：登录等待及后续开发产生的`Slice197Forecast.cs`修改、`Slice197OtherBodySmoke.cs`及其`.meta`尚未纳入首传；本轮整理回读时仍为未提交状态。该清单是当时快照，后续以Git/Fork实时状态为准，未替其他开发任务自动提交。
- **知识同步边界**：本记录、MOC、开发方案入口与Windows Daily已落到本机LG；本任务未提交/推送LG，也不宣称已同步至其他设备。
- **历史过程**：先完成方案评估与本地提交，因插件无建仓工具且CLI未登录而等待；安装CLI并由用户完成设备登录后已解决，远端创建及上传无遗留阻塞。早期“待确认/待登录”只作为Daily过程记录，不再作为当前状态。

## 文件职责

路径相对Unity工程；代码事实来自04/05实现及06集成核对。

| 入口 | 职责与当前要点 |
|---|---|
| `Assets/Scenes/Workshop.unity` | 试玩入口，运行时构造相机、材料、斜面、回收槽与UI |
| `Assets/Scripts/Workshop.cs` | 输入、每手势扣刀、生成两片、回收记账、胜负和重试；创建WorkshopFeedback，成功分割／首次回收发效果，LoadRound清效果 |
| `Assets/Scripts/ConvexCut.cs` | 凸多边形完整横穿或严格外→内补切；输出两半与真实切口端点；长度／面积门槛；玻璃使用实际有限线段 |
| `Assets/Scripts/Sheet.cs` | 材料网格、PolygonCollider2D、Rigidbody2D；本轮未改物理参数 |
| `Assets/Scripts/Receiver.cs` | 首次触发转交Collect，按材料与槽口顶线交段定位反馈；高速完全落入时最低点回退 |
| `Assets/Scripts/WorkshopFeedback.cs` | Initialize、ShowCut、ShowCollect、Clear；断边跟随两个Transform，碎屑独立；无计分／胜负写入，无延迟玩法回调 |
| `Assets/Scripts/WorkshopArt.cs`、`OwnedMesh.cs` | 现有原创几何／材质生成与网格释放，05复用未修改 |
| `Assets/Resources/Paper.shader`、`WorkshopLevels.json` | 顶点色材质、三关布局与刀数；首关提示已更新，未改变布局数值 |
| `Assets/Editor/WorkshopBuild.cs` | 菜单Slice/Build Android APK；0.2.0（2）、IL2CPP ARM64、minSdk26／targetSdk36，输出版本化APK及报告 |

## 0.2.0（2）交付

- [Unity试玩APK](D:/workspace/Slice/Unity/Builds/SliceWorkshop-0.2.0-2.apk)，`studio.slice.workshop`，15,717,756字节，2026-12-10 19:17:01（上海）生成。
- SHA-256：`fc58d780e081357f04e80d6ebbe801753cfe4015c3b599c6e2824084acd7c72d`；v2签名通过，设备安装base.apk哈希一致。
- [交付清单](D:/workspace/Slice/Unity/Builds/SliceWorkshop-0.2.0-2-manifest.json)；完整构建、源文件哈希和实录在 `D:/workspace/Slice-local/SLICE-06-2026-12-10/`。当前包与录像对应版本冻结；构建后仅修正Editor报告的时区标签与APK大小字段，运行代码／包未变化。历史WebView包不属于此交付。
- 规则回归：24项几何检查（含500组面积守恒）与12项实际方法提取桩通过；运行验收见 [[00-INBOX/2026-12-10-Slice06-Android集成验收|06用例与六段原速实录]]。
- 实测为桌面鼠标及MuMu产品分析实例1、API32、ADB注入；实体手机触感／帧率未验。现有录制文件44.77～58.85fps不作为游戏性能结论。

## 复核图

[就绪态横穿与亮边Retry](attachments/0.2.0/loaded-cross-retry.png)来自收口[07原片](D:/workspace/Slice-local/SLICE-06-2026-12-10/closure/runtime/07-loaded-cross-retry/raw.mp4)：0.00s首关已完整显示，2.40s横穿，2.45～2.50s完整亮边／Cuts0，2.55s原局复位。该片补足原06启动阶段无法证明横穿的问题；只覆盖MuMu／ADB，实体持机体验仍待测。设备、源文件与包哈希见 `D:/workspace/Slice-local/SLICE-06-2026-12-10/closure/validation-final.json` 和06收口回执。原APK未变。

[两次切割与入槽](attachments/0.2.0/two-collections.png)来自06原片05指定时刻；[快速重试清理](attachments/0.2.0/rapid-retry.png)由05从06原片04抽帧，保留视频时间标签。图片随本页进入LG，原速MP4保留执行证据目录。附件已核对存在，当前为Git未跟踪文件，未提交、未宣称跨设备已同步。

完整行为规则见 [[02-PROJECTS/Slice/游戏逻辑/Workshop行为基线|行为基线]]，设计参数取舍见 [[02-PROJECTS/Slice/开发方案#首轮开发决策|主方案]]；待真人试玩判断效果强度，结算等待仍按既有决定暂缓。

关联：[[02-PROJECTS/Slice/_MOC|Slice项目入口]]、[[00-INBOX/2026-12-10-Slice执行总表|执行总表]]。
