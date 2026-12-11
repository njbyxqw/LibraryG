---
title: Piggy 二合背景与Spine完整资源核查 2.7.4
date: 2026-12-11
status: current
tags: [产品分析, PiggyKingdom, 二合, Spine, 资源]
---

# 背景与Spine完整资源核查

## 资源交付可信度复核

<!-- delivery-claims-audit-20261211 -->
**当前状态：可作资源研究和主题浏览，尚未通过制作清单及逐层视觉验收。** 上轮“230视图验收通过”只证明网页加载与交互；不能据此判断画面完整、逐图用途正确或可以直接交给美术／程序批量制作。此前将这些层级混用，责任在资源分析与验收结论，不能转嫁给使用者复查。

### 旧结论的处理

| 旧表述／隐含判断 | 本次复核 | 当前可采用的结论 |
|---|---|---|
| “主题导出错误0”“完整资源已补齐” | 检查分母来自已扫描对象，未涵盖所有动态加载路径；基础包通用进度图曾在扫描外 | 只能说所列对象导出成功；不能保证所需资源全部已发现 |
| “已核引用图片”可直接当本期制作清单 | 静态Prefab引用可能是模板、隐藏态或备用态；动态换图证据另有版本边界 | 引用证据与当前状态实际显示分开；库存未对位项不能称为无用，也不能作为必做项 |
| 拼图使用精确原对象／按同一布局换图即可 | 整页脚本仍按名称选最小Sprite，使用人工面板、示例棋子；场景／Spine的精确对象链不代表整页也已逐层对位 | 场景组合与整页示意分级，禁止由局部已核推广全页已核 |
| BP颜色修正后可以认为BP相关图均正确 | 共用BP面板配色已修；Joy主界面30期入口仍请求`img_mergepass_task_*`，实际入口Prefab为`ui_mergepass_rukou_*` | **新确认待修：主界面BP入口选图**，这轮记录问题，未改动其图像 |
| “82套Spine已渲染”可理解为网页全部可看 | 数据含80套主题Spine及2套共用Spine；当前网页只迭代atlas_ids，未展示shared_atlas_ids | **新确认待修：共用Spine展示入口遗漏**。mergepass_npc_Atlas（五类共用）和Mergedig_End_Atlas（Adventure）原件／数据在，完整造型及部件未接入当前分组 |
| 新补资源已同步所有交付物 | Joy30网页含green原图，总类型ZIP有补充；单期manifest无该对象，单期ZIP无该文件 | **新确认待修：网页、单期清单、ZIP不一致**。原单期“完整资源”名称不能证明内容完整 |
| 已核原图与库存／内嵌图片数量可混用 | 原始对象、Texture与Sprite、引用集合、组合图、压缩内容各用不同分母 | 按下表分别统计；重复像素可去重，引用身份与用途关系不可合并丢失 |
| 只剩3张图未取得 | 3个是已有静态指针中的唯一未解析对象；运行时依赖未穷尽 | 保留“已知3个静态缺口”，撤回“其余必然全部齐全”的含义 |
| 其他主题未更新 | 14份已比二合／BP配置复核：Joy两份仅scenes_new增加29／30，其他12份各自跨版本相等 | 仅支持包内配置差分；未独立复核全部远端Bundle历史、2.7.4方法体与线上账号状态，不能断言远端美术未变 |

### 数量重新对账

以下按“序列化文件＋path ID”去重，统计当前五册数据；不同类型共享对象仍可重复计入各行。运行时补充列是额外纳入的对象数，并非新增导出文件数；Joy的33件＝30个已在库存中的主题底槽＋3张新补全局填充；Fantasy的18件为9主题各两张既有库存图。

| 类型 | 主题数 | 静态引用已解析对象 | 运行时换图推导补充 | 引用集合并集 | 包级图片库存对象 |
|---|---:|---:|---:|---:|---:|
| Joy | 30 | 853 | 33 | 886 | 3643 |
| Fantasy | 9 | 607 | 18 | 625 | 2196 |
| Feed | 3 | 212 | 0 | 212 | 683 |
| Wonders | 3 | 352 | 0 | 352 | 1081 |
| Adventure | 1 | 90 | 0 | 90 | 369 |

静态指针原始记录2655条；当前图像索引2009条，五册选用的静态对象跨类型去重1989件；加入51个运行时补充对象共2040件。这2040件逐文件回读尺寸及已有SHA256无差异；它证明文件完整性，**不证明2040件都在同屏使用或已经覆盖全部状态**。原“2000件”是旧导出阶段数，851／605等也是旧阶段快照，不能与当前数量混作同一次验收。8538件图片及8702件原件仍指既定246来源导出快照，不自动包含后补的基础包图。

包级库存中，尚未被本轮指针／进度换图证据覆盖的对象不能直接判为未使用：其中可能含整张Texture、Spine纹理、动态棋子、特效、其它状态或备用资源。判“多给了哪些制作项”，须查具体界面／状态到对象的用途，不能用库存减引用数量得出废图数量。Joy库存有128个Sprite名称对应多个对象，进一步说明同名选图不可靠。

### 影响范围与未通过项

- 受影响：制作所需原图清单、资源工作量估计、逐期复用关系、按预览还原布局，以及“资源已齐可转下游”的判断。当前图册页首已标为研究资料、制作清单未验收。
- 未被这次漏图直接推翻：上述包内配置差分；玩法数值／行为结论需各自代码、配置或实验支撑。本轮未重验全部机制，不以“未发现影响”宣布其全部正确。
- 主界面、帮助、棋盘、BP、结算的230个入口仍可浏览，但没有230份独立逐页资源／层级验收。原音乐28实拍目前仍是历史链接，本机无原件，不能称已内嵌或已做图像比对。
- 已知3个静态原件缺口、2.7.4运行时等价性、Blue主题远端替换、整页精确选图与位置、2套共用Spine展示入口、单期ZIP同步均保留为未完成项。本轮是可信度审计和表述纠正，不把它写成上述问题已全部修复。

### 已执行的检查与后续准入

本次从原始组件引用独立重算各期应有集合，再与图册对账；运行时进度用已核消费者＋配置单独推导，避免以图册自身列表为唯一分母。执行了3个仅在内存中的故意缺陷样例：删去全局绿色条、加入无引用对象、以同名错误对象替换正确对象，均能报出具体缺项／多项；未修改源资源。检查不覆盖尚未发现的动态分支，也不能自动判断视觉布局或状态含义。

后续同类任务按[[02-PROJECTS/产品分析/方法-竞品模块分析与持续维护#资源图册的证据与交付检查|引用双向对账、代表界面分层验收、交付同步检查]]执行。现有脚本`audit_delivery_claims.py`是本产品当前证据的对账检查；`--require-production`对现有未解决项返回失败，**不是通用视觉验收器**，不能靠改状态字段或删缺项强制通过。

证据：[本次对账记录](assets/resource-delivery-audit-20261211.json)，含输入与最终HTML哈希、逐主题数量、具体对象缺口、BP入口选图差异、单期ZIP回读及3个缺陷样例。原始脚本与完整证据在`06-PRODUCT-ASSETS/PiggyKingdom/2.7.4/04-ReverseEngineering/merge-diff-20261211/`。来源为本地已保存配置／Prefab引用／生成脚本与文件回读；本轮未操作模拟器、未重新联网验证历史截图、未进行全部游戏逻辑复核。

## 2026-12-11 进度组件补齐与实际引用复核

<!-- progress-reference-fix-20261211 -->
Joy圣诞期漏掉的绿色条来自基础包通用UI：`ui_common_schedule_green`，原始42×68px、四边16px九宫格；底槽是当期`ui_mergemini_jindu`（场景30为56×66px）。它与BP的`ui_mergepass_jindu_green`（54×76px）不是同一对象。此前只扫描活动Bundle，漏了基础包动态加载图，同时组合脚本没有画出进度层。

已从2.7.4基础包补出darkgreen／green／orange三张通用原图，各保存一份于`06-PRODUCT-ASSETS/PiggyKingdom/2.7.4/02-Art/merge-albums/complete/shared_progress/`；Joy整类型原图ZIP含补充图及引用审计。五册各期“目标进度与共用BP”显示底槽／填充／衬底原图、尺寸与引用依据，这些图也进入“本期已核引用原图”。

| 类型 | 每主题进度组件引用数 | 处理 |
|---|---:|---|
| Joy（30主题） | 2 | 主题底槽＋全局填充，补进主界面预览 |
| Fantasy（9主题） | 6 | 主题底槽／衬底及既有darkgreen填充，补预览 |
| Feed（3主题） | 8 | 既有进度底槽／衬底／填充，补预览 |
| Wonders（3主题） | 2 | 整理实际治疗元素进度组件，不套Joy目标条 |
| Adventure（1主题） | 4 | 整理既有进度组件，补`ui_piggypass_schedule`填充预览 |

共用BP预览按Prefab实际引用纠正配色：Panel_2蓝、Panel_3洋红、Panel_4绿、Panel_6粉、Panel_9紫；仍按面板编号只保存一份，不按期复制。未配置编号的期次只展示未映射参考。

**证据与边界：** 2.7.4配置、Prefab及基础包图像为本版直接证据；Joy运行时换图依据2.7.3归一化CIL `MergeminiGameView_Asm.il.txt`和ARM函数`PanelBaseView.LoadProgressSprite`（0x2EBD070）。函数按`UITextures/ui_common_schedule_`＋ColorType小写名加载，失败回退darkgreen；Joy先尝试主题`ui_mergemini_jindu_fill`。全2.7.4基础包检索只有上述三种通用色，配置为Blue的主题预览使用已知回退，未验证远端资源是否替换。48%填充为展示示例，不代表玩家状态；未声称穷尽所有运行时状态。原有3个共用UI原件缺口继续明确保留。

复现顺序：`add_progress_references.py` → `compose_interface_previews.py` → `deduplicate_pass_previews.py` → `build_album_v2.py`。证据在同一`04-ReverseEngineering/merge-diff-20261211/`下的`progress-reference-audit.json`、`progress-full-package-search.json`及各类型`references.json`；新原图继续只在LG专用资源区保存，最终HTML内嵌去重展示图。

最终验收：五册单独复制至无附件目录后，46主题×5视图加载、进度组件逐期进入已核原图、折叠／筛选／弹窗／Spine及390px适配均通过；验收记录`type-browser-qa/v2-validation.json`。

## 当前交付：内嵌图册、界面预览与资源归位

<!-- portable-merge-albums-20261211 -->
用户于2026-12-11明确：首块应按主题素材生成主界面、帮助、棋盘等完整界面预览，不等待实拍；音乐主题的已有截图不能丢入口。LG跟踪交付图册，批量源资源放专用本机资源区；共用BP等只保存一份，各期注明引用。

五册首块默认显示原始资源拼合界面，共46主题×5视图＝230个浏览入口。主界面、帮助、棋盘、BP、结算可切换；背景与角色组合在第二块。Joy主界面以已核6×8棋盘、852×1136盘面、1028.54×1384主体底板为共同骨架逐期换图；其余类型按各自布局参考组合。文字、倒计时、棋子位置和奖励是展示示例；帮助、BP、结算为素材排版预览，未声称像素级复原或实际玩家状态。

音乐28的Finished历史实拍入口已恢复；来源为[[02-PROJECTS/产品分析/PiggyKingdom/活动/MergeJoy与MergeFantasy-界面对照]]中的ChatGPT原图链接。本机尚未取得该原图副本，不称作已内嵌实拍；音乐期的资源拼合图可离线直接查看。已有本机实拍仍嵌入，可切换对照。

### 共用与去重

- Joy30期只引用4种BP面板（2／3／4／9），共用模板按编号保存一次。全类型已明列5个不同面板编号，另有1份未映射参考；未配置编号时只标共用参考，不确认本期采用该样式。主题任务图和奖励状态不写死为共用事实。
- HTML内部对压缩后图片内容做哈希去重，原始图、缩略图和跨期重复图引用同一数据；不同皮肤／布局不按近似名称合并。每册独立离线可读，因此不同HTML之间保留各自必要的内嵌数据。
- 展示图WebP压缩：界面／场景最长边1200px、单件素材最长边640px；尺寸表仍保留原始对象像素、Rect、PPU与UI布局数据。压缩图尺寸不能当作原始资源尺寸。

| 图册 | 当前配置主题 | 唯一内嵌图片 | HTML大小 |
|---|---:|---:|---:|
| Joy | 30 | 3277 | 60.94 MiB |
| Fantasy | 9 | 1684 | 29.65 MiB |
| Feed | 3 | 534 | 7.54 MiB |
| Wonders | 3 | 945 | 11.21 MiB |
| Adventure | 1 | 342 | 4.31 MiB |

### LG保存与Git边界

- 最终交付仍为`活动/Merge<类型>/资源图册.html`，图片、样式和交互内嵌，不依赖旁边资源文件。Joy的`资源图册-2.7.4.html`仅保留转跳入口，避免另一份大HTML；历史2.7.3未改。
- 本机批量资源已移动至`06-PRODUCT-ASSETS/PiggyKingdom/2.7.4/02-Art/merge-albums/`：`complete/`含原始导出、Spine、组合图和ZIP；`references/<类型>/`含引用原图、原始截图副本、清单与每期ZIP；`portable-cache/`为压缩缓存。原数据保留，不删源资产。
- 这6个迁移目录此前均未被Git跟踪；06资源根已有忽略规则，并为知识树旧导出路径增加防回流忽略。HTML与必要Markdown保持可跟踪。仅整理提交范围，未执行git add、commit、push，不等于已跨设备同步。
- 图册里的原始Bundle／PNG／Spine和ZIP下载标为本机资料；单文件离线浏览无需这些下载。其它报告选用的少量证据附件继续随报告保留。

### 复现与验收

脚本在`06-PRODUCT-ASSETS/PiggyKingdom/2.7.4/04-ReverseEngineering/merge-diff-20261211/`。`compose_interface_previews.py`生成整页组合，`deduplicate_pass_previews.py`归并共用BP；随后按类型依次运行`build_album_v2.py Joy`（或Fantasy／Feed／Wonders／Adventure），该入口在资源归位后自动调用`pack_portable_albums.py`，不可只运行旧批量导出脚本后当作最终交付。

`resource-relocation-plan.json`记录精确迁移对位；`interface-previews.json`记录230视图、使用资源与示意边界；`shared-pass-previews.json`记录模板及跨期引用；`portable-albums-validation.json`记录体积与去重计数。浏览器逐期切换五视图、折叠、搜索、Spine部件、原图弹窗及390px适配通过；单独复制HTML到无附件目录再次验证。完整原资产的既有3个共用UI依赖缺口仍保留，没有用示意图伪装成补齐原件。

后文早期“首块等实拍／未拼整页／图片放项目assets”属于迭代历史；当前行为和路径以本节为准。



五本独立图册现覆盖当前配置的46个主题，每期在实际界面后展示背景／场景图片、主题Spine原始纹理及全部部件、共用Spine、完整主题图片库存、共用与依赖图片、原始文件下载及核查结果。主界面、帮助、BP和结算的实拍缺口仍保留，不以资源拼图顶替。

| 图册 | 当前配置主题 | 主题图片对象 | 主题Spine套数 | 主题图集区域 | 已核组件直接引用图片 |
|---|---:|---:|---:|---:|---:|
| [Joy](MergeJoy/资源图册.html) | 30 | 3449 | 24 | 452 | 853 |
| [Fantasy](MergeFantasy/资源图册.html) | 9 | 1990 | 49 | 459 | 607 |
| [Feed](MergeFeed/资源图册.html) | 3 | 515 | 6 | 204 | 212 |
| [Wonders](MergeWonders/资源图册.html) | 3 | 545 | 1 | 43 | 352 |
| [Adventure](MergeAdventure/资源图册.html) | 1 | 189 | 0 | 0 | 90 |

图片对象包含Sprite与Texture2D，不等于独立美术数量；保留整图、切图、同名不同对象及Prefab未直接使用的包级库存。原来的直接引用清单继续单独保留，补入此前漏掉的共享图片后计数有所增加。主题合计80套Spine、1158个区域；连同共用包共82套、1168个区域。无Spine的主题不强造图集，其Unity动画与其它对象仍在原始Bundle中。

## 完整性结果与尚存缺口

- 输入238个主题／活动共用资源包，补入2.7.4 XAPK的7个共享Bundle与unity_builtin_extra，共246个来源、46980个Unity对象。
- 全量导出8538张有像素的Sprite／Texture2D及164个TextAsset，共8702件原件；原图、缩略图、atlas、skel和完整对象索引均保留。另有1个Font Texture对象为0×0、数据长度0，无可导出的像素，单独列为包内空占位，未生成假原图。
- 46个主题包的图像导出错误为0，Spine纹理解析缺口为0。所有1168个atlas区域边界均在图集声明范围内，旋转0／90／180／270度分别为776／359／18／15个。
- 还有**3个共用UI图片对象**无法对位到原件，不能宣称整个依赖链全部无缺。Joy帮助页2个、Fantasy宝箱图1个（2处引用）；Feed、Wonders、Adventure没有本次静态指针扫描中的图片缺口。每本图册、本期manifest和下载包均保留精确对象ID与来源。
- 其它未解析外部对象为Unity内置Mesh 10210／10202及Shader 10101，独立列在依赖核查，不当作主题美术漏图。未从引擎二进制还原内置对象。

| 共用图片缺口 | 引用位置 | 精确对象 |
|---|---|---|
| Joy帮助页第2步图片 | ui_mergemini：/MergeminiGuidePanel/Parent/2/Image | cab-572c65f010de0e3fd96467f9f41af41b / 581655820544654619 |
| Joy帮助页第3步图标 | ui_mergemini：/MergeminiGuidePanel/Parent/3/icon | cab-2bc8afc7e816d097e6bc6814d082377f / -7855388436507449288 |
| Fantasy共用宝箱图 | ui_mergeani：MergeaniEndPanel及MergeaniGamePanel的TargetGroup/ItemTemplate/Img_Box/Img_Box (1) | cab-572c65f010de0e3fd96467f9f41af41b / -4370722285536882657 |

已检查2.7.4共享资源、2.7.3原始共享图集及既有运行归档；重新取得ui_mergemini_v1与原来源SHA256一致。按已知共享包名尝试CDN清单返回403，未绕过访问控制。没有用同名或相似图替换未知对象。

## 部件与尺寸口径

atlas通过AtlasAsset → atlasFile／Material → _MainTex精确关联纹理，再反查SkeletonData与SkeletonGraphic组件，保留骨骼数据、节点名、初始皮肤和动画。跨包引用按序列化文件＋path ID解析，不按名字挑图。

预览使用原始纹理、atlas坐标及旋转信息，裁切范围独立限制，避免相邻部件露出。atlas声明坐标与实际Texture2D尺寸分别展示；Joy30即1064×492坐标空间对应1024×474实际纹理。修剪偏移等原始属性完整保存在atlas文件，当前部件预览显示裁切区域，并非原始未裁切画布或骨骼最终姿态。预乘Alpha／材质混合可影响最终边缘，未运行全部动画。

## 下载与复现

导出原件共用目录：`assets/merge-complete-20261211/`（相对PiggyKingdom）。每个类型目录内有各期manifest、每期完整资源ZIP及类型全期ZIP，共46＋5＝51包。ZIP包含原始Bundle全部字节、导出原图／TextAsset、对象清单、资源来源及引用表；材质、Prefab、AnimationClip、ParticleSystem、AudioClip、脚本等保留在原始Bundle中，未将其误称为已转成网页可播放格式。

浏览图册时保留整个PiggyKingdom目录的相对路径；新资源为五册共用，不只依赖MergeJoy目录。

原始工作目录：`06-PRODUCT-ASSETS/PiggyKingdom/2.7.4/04-ReverseEngineering/merge-diff-20261211/`。

- `index_complete_assets.py`、`export_complete_assets.py`、`repair_complete_exports.py`：对象索引、导出与跨包纹理修复。
- `complete-theme-assets/`：records、edges、atlases、sources、missing-pointers、coverage-summary、artifact-validation；保留原始错误和修复记录。
- `complete_album_pages.py`、`complete-gallery.js`、`complete-gallery.css`：每期图册补充和ZIP。基础生成脚本`build_type_albums.py`末尾已接入补充生成，避免下次重建丢失。
- `complete_albums_qa.py`及`type-browser-qa/complete-validation.json`：五册46主题切换、库存／背景／Spine数量、部件展开、原图弹窗、筛选、1440／390px布局验证通过，无JS异常。
- `verify_complete_artifacts.py`：8702原件SHA256回读、51个ZIP完整CRC、清单对象与ZIP成员逐项核验通过。

来源混合历史缓存与12/11按2.7.4配置定位的资源，不等于全量最新CDN快照；当前配置主题不代表全部历史运营期次，也不证明所有库存都在每个账号实际显示。原始截图与实拍归属边界保留。

## 2026-12-11 组合效果预览

用户要求直接看到拼合效果。五册新增“先看组合效果”，82套Spine均按原始atlas／skel／初始皮肤与动画渲染完整造型，置于原始图集与零件之前。默认动画不存在时选idle或首个可用动画；通常采样0.5秒，Joy6烟花和Joy23云特效选2秒可见帧并使用深色底显示叠加光效，逐图metadata保存实际时刻。不是AI重绘或手工拼零件。

Joy30另有[圣诞整体效果PNG](../../../../06-PRODUCT-ASSETS/PiggyKingdom/2.7.4/02-Art/merge-albums/complete/rendered/Joy-30-scene-composite.png)：4张场景原图＋mini30骨骼帧；背景中心依据Prefab，横幅宽度1000及角色整体比例1按用户实拍校对（不同于Prefab初始807／0.78），不冒充Unity逐像素复现。未叠加标题文字、帮助／关闭／BP按钮、倒计时、奖励条与雪花粒子，实拍继续保留。其余主题此次增加的是骨骼完整造型预览，未合成为完整游戏页面。

原件在`assets/merge-complete-20261211/rendered/`，83张PNG（82骨骼＋1场景）、缩略图与preview-manifest.json。五个类型分别提供“效果预览.zip”，与原始资源ZIP区分。atlas声明尺寸与实际纹理不同时，在临时渲染画布按声明尺寸取样，原始PNG不修改；实际Unity材质／粒子效果仍可能有差异。

使用[官方Spine WebGL runtime](https://www.npmjs.com/package/@esotericsoftware/spine-webgl)4.0.29，本地工具副本保留原许可声明，交付为静态PNG。过程见`render-preview/`、`render_spine_previews.py`、`render_scene30_composite.py`、`repair_additive_previews.py`、`add_assembled_previews.py`；后者已挂到`complete_album_pages.py`末尾，重建不会丢失效果图。

83张预览尺寸、Alpha非空与SHA256校验、5个效果ZIP的CRC通过；五册46主题切换、原图弹窗、筛选和桌面／390px布局通过。仅采样每套一个动画时刻，未遍历所有动画和皮肤，不代替实机曝光验证。


## 2026-12-11 全主题整体预览与折叠图册

<!-- merge-album-v2-20261211 -->
- 已完成当前配置收录的46个主题整体预览：Joy 30、Fantasy 9、Feed 3、Wonders 3、Adventure 1。各册首先展示整体图，提供单图和整类型效果图ZIP下载；不要求先补实机截图。
- 图册按场景与角色、棋盘与合成物、入口与界面、进度奖励与通行证、已核引用原图、完整库存、可选实拍、尺寸来源完整性分组，默认折叠。原始图片、82套Spine组合预览及部件、清单与原始资源ZIP继续保留，历史2.7.3图册不变。
- 组合依据原始Prefab的锚点、层级、缩放、镜像和九宫格，以及原始Spine骨骼与动画帧。取景范围按主题选取；Joy30沿用已核展示组合，横幅和角色比例作展示调整。Fantasy含背景、角色和代表作物，Feed含建筑与主角色，Adventure展示顶部场景。
- 验证边界：这是资源还原图，不是完整运行UI，未还原动态文字、按钮状态、棋盘和粒子。Wonders2使用原始完整海底背景，环境Spine贴合未确认，避免重复景片，单独保留在场景与角色分组。既有3个唯一共用UI图片依赖缺口仍明确列出；没有新增主题图片或Spine纹理导出缺口。46主题代表当前配置，不等于完整运营历史。
- 来源与复现：`06-PRODUCT-ASSETS/PiggyKingdom/2.7.4/04-ReverseEngineering/merge-diff-20261211/prepare_scene_composites.py`、`render_all_scenes.py`、`build_album_v2.py`；`render-preview/scene-jobs.json`保留逐层来源和取景，`assets/merge-complete-20261211/{类型}/scene-composites.json`保留组合清单。原图来源沿用246包完整资源核查。
- 验收：46主题切换和预览加载、五册8个功能折叠组、库存数量、Spine部件展开、搜索及原图弹窗、390px窄屏无溢出通过，无JavaScript异常；46张图片尺寸和SHA256、5份效果图ZIP CRC、Joy兼容页一致通过。浏览器记录为`type-browser-qa/v2-validation.json`。


### 布局更正：整体界面优先（2026-12-11）

<!-- merge-interface-first-20261211 -->
按用户纠正，首块恢复整体界面预览：主界面、帮助、棋盘、Progress / BP、结算切换。已有界面图沿用原始截图及来源，未收录的页面保留空位；主题美术的背景与角色组合置于第二块，功能资源继续折叠，尺寸资料仍在末尾。此顺序取代上文“美术组合图第一位”的布局描述。五类型同步，Joy兼容页同步；历史2.7.3不改。生成器与浏览器检查已同步覆盖界面标签、空位状态和先后顺序。
