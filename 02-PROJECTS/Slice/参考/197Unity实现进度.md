---
title: Slice197 Unity 实现进度
date: 2026-12-11
status: in-progress
tags: [Slice, Unity, 实现, 验证]
---
# Slice197 Unity 实现进度 · 第4步/D

## 当前状态

**本轮执行中，尚未收尾。** 已发现并纠正build17的预测分类偏差：原件`rules-ending/ending-rules.md`的EndTrial明确基线落入标Verdict1，只有开启额外推试时才区分2/3；当前shakeEnabled=false。此前把自然物体接触另跑独立试验并改标FallsWithOthers，属于实现偏差，相关“修复完成”结论撤回。已删除附加试验，保留同场碰撞与单独卡住的场景对照，下面历史回执仅保留追踪用途。当前代码正在补运动机关周期与失败复查；预览APK仍是build17，待本轮通过后替换。

五步总进度仍 **3/5**；D在施工，未首交验收，集中修正额度仍0/1。本页记录工程事实，不把可编译或APK构建成功等同于基础玩法完整。D验收合同见[[02-PROJECTS/Slice/开发方案-197关内Unity实施规格]]。

2026-12-11建立独立 `D:/workspace/Slice/Unity/Assets/Scenes/Slice197.unity`、`Assets/Scripts/Slice197/`、`Assets/Resources/Slice197/Levels.json` 及 `Assets/Editor/Slice197Build.cs`；旧 `Workshop.unity` 与0.2.0构建未改。JSON有F01～F08、23个初始物品和19个障碍实例（F03新增成组Driven、snapped乘载物、动凹地形及折线路线，F05新增按刀门）；所列种类有数据实例，**实例存在不等于行为通过**。

| 范围 | 已实做及有限验证 | 尚未达到合同的部分 |
|---|---|---|
| 3D几何 | 非重叠凸单元组成方、L、环和多岛形状；每单元封闭3D Mesh与凸MeshCollider，共享3D刚体；沿XY线裁两侧并去.03中带，连通聚类及.00025体积过滤；普通刀要求过滤后正负两侧各留有效块，正MinKerf支持单边保留或全物烧除；多岛擦边和再次切片几何自测通过 | 全部源网格、共面/薄边/非凸切面临界、有限刀迹覆盖及更多形状组合未对照；当前仅作者生成的棱柱形 |
| 数据/物理 | 8关JSON、组别密度/倍率有效值、重力-15、步长.02、求解16/3、移动后的刚体碎片；切后按来源实际密度调整总量、小片后处理；Breakable有效密度100及Debug.Pieces来源已按原件补正；F03初始snapped且kinematic的物品经三点支撑射线挂载平台，随路线位移，Unsnap继承速度并恢复碰撞，预测副本同步随动；Interactive跷跷板的100倍接触质量与按原公式设置的惯量分开 | 特殊材质、稳定器、复杂动态接触、驱动旋转及多体防夹未完成 |
| 输入/回收/反馈 | 24px门、最长2000px、实际刀线预览、队列在FixedUpdate处理、多目标聚合扣刀、Basket/Grinder触发记账、Watchdog复位不记账；末刀清待处理划切；F01关键事件顺序和输入像素边界、F02组质量比/记账→表现→UI→结算、F04普通刀挡Solid而正MinKerf可单边切、重试/F07装载有限自测通过。新增类型化反馈事件、音频空槽、篮框.35秒视觉、粉碎器1秒主体/.25秒拉入及.5秒粒子尾；换关清旧视觉的F02自测通过 | 素材与音频映射未取得，反馈暂用原创占位；全部事件槽、模块碰撞临界及视觉逐帧对照仍缺 |
| 障碍/模块 | 11根和8模块均有代表数据；BladeProof/Electric切线判定，Electric按原`StateAt`区分off/预警/live且F05刀触live失败原因2已跑；Driven组共用参数、逐.025步查阻挡、物品堵整组等待/硬物堵整组反向及snapped乘载/释放已在F03有限自测；Freeform静态凹L网格用非凸MeshCollider、动态凹L拆两个凸碰撞体并参与路线/预测；Interactive跷跷板质量/惯量分离及初版旋转硬阻挡停速；Shutter定时保持/过渡及按有效刀触发实体闭合有限自测；F04 Bouncer顶面薄盒/预测高度盒及BouncyStrip接触弹射有限自测；Portal堵出口等待/弹出、跨越线段入口判定及Spawner半露切后重持有已跑；Nail真实HingeJoint、切后64格面积/72点包围角及小片脱钉，Rope真实ConfigurableJoint、悬链线/Verlet点链、刀线断连和断口双链半秒淡出，切后Nail择片移交已跑；F07刀触Fragile/Ice/Hits/Bomb/FixedBomb有限状态自测通过 | Shutter全物体inactive及移动防夹尚未精确；Portal完整footprint的3D边界/GJK、Spawner更多堵塞与队列临界仍待对照；Nail视角投影及GripTorque精确数值、Rope预测joint/极端曲线、FixedBomb锚点移交尚未实测；驱动旋转与完整CrushGuard、复杂接触、弹板负scale/边缘临界及模块表现仍未通过。不得把有限自测标全通过 |
| 结束/生命周期 | 末刀停止后续划切；Spawner有效产出和Portal在途先挡预测；独立PhysicsScene克隆物品、场景碰撞体及Nail/Rope约束，回放Driven/Shutter位姿与Interactive铰链，预测自落入篮/粉碎、卡住与未知，必要进展可延伸至30秒模拟且不推进玩家场景；Respawn不当作可回收重量；初版Pending轨迹核对、3～30秒等待、最多3轮静置复查、Conclude前回收改赢与之后锁结果已接入。单目标及两个仍在途目标等待后自动收拢、静止目标复查后失败、双目标之一错预测冻结后剔除且因重量不足失败，以及F01/F03/F08有限自测通过 | 受推/他物带动预测、运动机关与目标的复杂接触、Portal完整穿越临界、更多错预测及多目标资格临界、全部异步取消仍缺；T17～T19未通过整套验收 |


### 连续执行批次：补行为与整套回归（2026-12-11）

- 已新增`Slice197MotionTrack/Input/Stabilizer/CrushGuard/Rotation/FixedBomb/Footprint`。扫刀按接触距离串行推进、受阻不碰后方目标；重试立即停用旧场景并撤销在途刀。基线预测保留自然碰撞但删除未获原件支持的独立反事实分类。
- 已跑通过：`motion-cycle.log`、`ending-cycles.log`、`input-clamp.log`、`sweep-order2.log`、`play-sweep3.log`、`physics-stabilizer.log`、`stabilizer-release.log`、`guard-shared.log`、`rotation-assembly.log`。日志目录均为`D:/workspace/Slice/Unity-Slice197-Verify/`。
- 本批`boundary-complete.log`实测通过3D Box/Sphere/Capsule/旋转Mesh，.003/.005穿入边界、完整缩小前footprint、层/trigger/Z深度过滤、固定炸弹近点内最大块/唯一归属/世界锚点与状态、.2体积滑材质；`modules-complete.log`通过模块状态与固定炸弹独立触点。新增门叶完全inactive及外部controller、防夹闭合、钉扭矩、Rope预测角自由度、弧面侧边弹射、.55秒小片收缩/.1秒碎屑和切口短闪待整套回归。
- 回归中发现测试通过名字取得同帧退役旧场景，改为显式`CurrentStage`；不删预测隔离断言。当前仍在执行D，预览APK尚未重建。F03现有21个障碍实例（全8关），23初始目标；原网格逐点、完整音色/皮肤/350关不是冻结D内容要求。
- 旧表的“缺”含历史状态；本批最终T矩阵与E对照形成前不宣称全通过。无设备或Git写入，10分钟调度未恢复。
## 构建与验证

- [预览APK](D:/workspace/Slice/Unity/Builds/Slice197-0.3.0-3-preview.apk)：16,796,366字节，SHA-256 `E523A4E063C940A8276A25BBCEBB91C106CE6C7F3CB805114B07D6804B9EE228`。在隔离副本 `D:/workspace/Slice/Unity-Slice197-Verify` 用Unity 6000.3.29f1批处理`build17.log`构建成功、0错误，再复制到主工程Builds并核对哈希。含本页记录的末刀、路线组/折线、有限让位/跷跷板、反馈、绳钉、弹板、宽刃、Breakable及F05电/门/产出有限行为；**未在设备上试玩或验收**，D最终交付须在全部行为完成后重建。
- [预览构建清单](D:/workspace/Slice/Unity/Builds/Slice197-0.3.0-3-preview-manifest.json)：包身份、哈希、自测与未通过范围；与上述APK同一构建。
- [几何自测](D:/workspace/Slice/Unity/Builds/Slice197-smoke.txt)：F01～F08 JSON、方/L/环/多岛切开、棱柱网格、.03中带体积、双侧有效门、宽刃单边/全烧、碎片再切及Breakable有效配置通过。
- [运行自测](D:/workspace/Slice/Unity/Builds/Slice197-play-smoke.txt)：Unity批处理Play Mode中，F01屏幕输入23/24/2000px门、有效划切扣1及关键事件顺序、Retry、F07装载、F06钉/绳真实joint及刀线断开、切后Nail只移交一片、传送堵出口/放行、F05产出队列及半露切后持有、F02组别质量比与Claim先记账顺序、F04普通刀挡Solid而正MinKerf单边切通过。半露用例曾因产出物太小，两片均走<=.1自动回收；扩大代表物尺寸后同一用例验证持有分支。未运行T01～T19整套，不宣称所有场景可玩正确。
- [模块自测](D:/workspace/Slice/Unity/Builds/Slice197-modules-smoke.txt)：F07 Fragile直接破碎、Ice两层、Bomb/FixedBomb第三次触碰引信、Hits激活/冷却/两次破碎通过。测试证实状态写入顺序，未覆盖各模块碰撞边界或表现。Bomb外显引信延时当前由配置显式提供，测试配置0，不把未知视觉延时猜为.3秒。
- [末刀状态自测](D:/workspace/Slice/Unity/Builds/Slice197-ending-smoke.txt)：F08产出队列挡住预测，F01隔离预测启动、Conclude前正常回收可赢、Conclude后结果锁定通过。它不证明完整Pending分支或自动收拢正确。
- [末刀等待到自动收拢自测](D:/workspace/Slice/Unity/Builds/Slice197-ending-flow-smoke.txt)：独立构造单目标落篮场景，显式推进真实物理，验证预测落篮→进入Waiting→满3秒后保留资格→选中目标自动收拢；静止kinematic目标不误收，3轮复查后失败。首次批处理因测试只推进结算时钟、真实物理几乎未动而误报失败；修正测试驱动后通过。后续双目标增量见下条。
- 末刀增加两个仍在途目标同场预测/自动收拢用例：两者都预测落篮，3秒后`Ready`恰为二者，`ending-multi4.log`通过。此前双目标测试让真实物理落过篮筐却未连接实际回收回调，导致模拟目标静止而被正确剔除；修正为隔离预测先完成、真实物理仍在途中。继续在相同双目标条件下冻结其中一块，`ending-mispredict.log`验证它被`EndingDropped`剔除、另一块重量不足时最终失败。此项不证明目标已穿槽口但未记账时也该收拢，亦不覆盖受推/他物带动或全部错预测情形。
- [反馈与重试自测](D:/workspace/Slice/Unity/Builds/Slice197-feedback-smoke.txt)：F02粉碎器先计权、类型化事件发出、主体视觉短时存在后结束，重试清旧视觉与粒子尾通过。声音槽尚无参考音频映射。
- [路线组自测](D:/workspace/Slice/Unity/Builds/Slice197-routes-smoke.txt)：F03两个Driven成员同步位移，初始snapped乘载物随动，硬障碍前整组反向，固定目标堵其中一员时整组等待，Unsnap继承平台速度并恢复碰撞通过；测试换关当帧旧对象残留导致的首次误报已通过延后一帧读取修正。不证明动态普通接触、曲线/旋转与完整防夹。
- [弹板自测](D:/workspace/Slice/Unity/Builds/Slice197-bouncer-smoke.txt)：F04顶面薄盒、预测高度盒与BouncyStrip接触均能把动态下降目标弹起并记录物理步。初测在弹起后的较晚时刻用瞬时速度断言误报，改为读取发射记录并限制第二入口触发步数后通过；边缘/斜面/负scale与完整重复抑制仍待验。
- F06绳索断口改为两条独立LineRenderer并半秒淡出；钉子切后采用64格面积、72点周围角采样和面积阈值决定脱钉。`play-nail2.log`对较大片保留及人工小片释放有限通过；这些用本版正交视角与原创棱柱网格验证，不等同197参考网格与视角临界。
- [隔离预测自测](D:/workspace/Slice/Unity/Builds/Slice197-forecast-smoke.txt)：F01下落目标预测落篮，真实场景位置未被预测推进；悬空kinematic目标未被误判为自落；F03 Driven平台、snapped乘载物及动凹网格在预测中随动，静态凹L网格复制且凹口保持，真实场景不被推进。它不覆盖受推、他物带动或运动机关复杂接触。
- F06传送入口加上局部XY线段裁剪，快速穿越两步端点都在外的入口仍可被识别；`play-portalclip.log`验证穿过/擦外的区分，并保留堵出口等待及放行用例。尚未验证旋转入口、完整footprint及GJK边界。
- `geometry-breakable.log`再次通过：多岛擦边必须在过滤后正负两侧各留合格块；正MinKerf可仅保留一侧或全物烧除；碎片可再次切。`play-wide4.log`通过F04普通刀被Solid拦住且不扣刀、正MinKerf从边缘只留一片并扣一次刀。Breakable有效密度100已由原包`rules-config/correction.md`确认，F02运行自测验证Default/Heavy/Light同形质量比1/5/.5、Claim先于表现/UI/结算；F01屏幕23/24/2000px门也已跑。此为工程有限自测，不等于T01～T08完整通过。
- `play-multicut.log`通过F01同一划切中方块与L形目标、只扣一刀，且切后总量修正事件早于进度显示；此测试将两个目标保持在原位以隔离刀数聚合，仍需测真实下落时不同接触帧的扫刀过程。
- `shutter-geometry.log`通过Electric六个时间点的关闭/预警/通电和Shutter定时闭合分段；`play-shutter.log`通过F05通电刀线失败原因2及有效扣刀令按刀门从无碰撞开态开始闭合。当前定时门和按刀门代表参数为原创F05布置；按刀门在高度近零时禁用碰撞体/渲染器，尚未做到原包整个门GameObject inactive及完整CrushGuard移动避让。
- `play-electric4.log`再验F05关闭态刀线不触发惩罚、通电态产生失败原因2；预警态由`shutter-geometry.log`的状态函数时间点单测覆盖，未做真实刀扫到达预警边界。`forecast-shutter.log`验证最初打开的按刀门仍被复制到独立预测场景，预测中闭合不会推动真实门。`spawner-block4.log`验证F05半露左右切后的两片均仍由产出器持有，外部物品堵口时同停，清障后同进/释放；已修复兄弟片互相误判堵口。
- `play-watchdog.log`增加F02物品跌出下边界后复位到场内、回收量不增且有效物品数不变的用例；同一运行回归涵盖此前F01/F04/F05/F06/F07局部路径。
- `play-portalz2.log`把F06出口堵塞者留在相同XY位置、仅移到不相交的Z深度后验证传送弹出；同场的同平面堵塞等待仍通过。首次重跑因F02 Watchdog测试用绝对编辑器时刻，未等待新局物理步即断言而误报；改为按`Time.fixedTime`等待两步后全链通过。当前仍以原创XY棱柱和2D投影+深度区间求出口相交，未实现原包全3D footprint/GJK。
- `routes-free2.log`验证F03折线Driven沿XY两段往返、预测位置同向前进，普通动态目标可被物理推出而锚定目标使整组等待；受阻检测改成真实穿透深度>.015，普通目标最多6轮、总位移<=.3的有限让位空间检查。`routes-turn.log`检查跷跷板100倍接触质量与原公式惯量分离，人工硬障碍挡住本步旋转时清角速度；实现逐.025弧程采样的硬物/锚定物旋转停速保护。仅覆盖单目标有限几何，不包括原包多物推挤链、绕锚让位、完整旋转assembly和稳定器。`play-build16c.log`、`forecast-build16.log`回归通过；一次Play重跑因Watchdog测试用Transform瞬移刚体造成原位置被物理同步覆盖而误报，改为Rigidbody.position瞬移后通过。`build16.log`构建成功。此处是D局部增量，T11/T12仍不整条通过。
- 末刀预测增加同场接触候选的单独反事实试验，比较相同初始刚体位置/速度：单独卡住、同场落篮时标`FallsWithOthers`，单独预测未决时保留`Unknown`，最多24次附加试验。`other-body5.log`的目标单独停在平台、被第二个目标撞离后落篮并标`FallsWithOthers`；原多目标自动收拢/错预测`ending-others.log`回归通过。当前只在无运动障碍的场景启动反事实试验；另用`other-body-mover2.log`验证Driven机关在隔离预测中推目标入篮、真实场景保持原位，真实目标接触机关/离开机关的检测也通过。机关周期、持续推挤及多体循环仍是T17缺口，不把这项说成全部末刀预测完成。
- 验证副本关键最新日志为 `D:/workspace/Slice/Unity-Slice197-Verify/shutter-geometry.log`、`play-electric4.log`、`forecast-shutter.log`、`spawner-block4.log`、`ending-contact2.log`、`routes-rider2.log`、`bouncer-smoke4.log`、`modules-feedback2.log`、`feedback-smoke1.log`、`build14.log`。关键有限用例与预览构建成功。Unity Search启动偶发内部 `ArgumentOutOfRangeException`，本次编译/构建/上述自测仍完成；若后续复现影响编辑器操作再处理。

## 下一批明确工作

### T01～T19 尚未闭合的验收点

下表以第3步合同的**整条用例**判定，局部自测通过不等于整条通过；同一T编号的原包对照属于第5步，当前尚未启动。

| 用例 | D当前状态 | 还需验的具体条件 |
|---|---|---|
| T01 | 局部通过 | 23/24/2000px已跑；上边界截短及截短后<.5px缺 |
| T02 | 局部通过 | 普通两侧有效门已跑；有限刀迹覆盖、擦边/全穿及共面临界缺 |
| T03 | 局部通过 | F01多目标一刀扣1与事件次序已跑；逐步扫刀及受阻后续目标缺 |
| T04 | 局部通过 | 生成方/L/环/多岛棱柱已跑；原Mesh及孔洞切面拓扑临界缺 |
| T05 | 局部通过 | .03厚切、.00025过滤及<=.1清理局部已跑；多尺寸阈值等值与分母精算缺 |
| T06 | 局部通过 | F02同形组质量1/5/.5及配置源已跑；点速度/角速度/切后倍率数值缺 |
| T07 | 局部通过 | 重力与3D碰撞在有限场景运行；普通多体、复杂地形接触与稳定器缺 |
| T08 | 局部通过 | F02 Claim→视觉→UI→结算、粉碎/重试与Watchdog无计分复位已跑；多重量合计数值和其他回收边界缺 |
| T09 | 局部通过 | 静态凹L与运动双凸分解已跑；复杂接触/cooking边界缺 |
| T10 | 局部通过 | Solid普通挡刀/宽刃单边切、几何全烧已跑；BladeProof组合和接触分离缺 |
| T11 | 局部通过 | 直线group同停/反向、snapped承载释放、F03折线XY推进/预测和单个自由物有限让位已跑；曲线复杂配置、驱动旋转及多体堵塞缺 |
| T12 | 局部通过 | 跷跷板接触质量/惯量数值已跑，硬物/锚定物旋转停速已接入；完整旋转防夹、稳定器释放未验 |
| T13 | 局部通过 | Bouncer两查询及BouncyStrip已跑；边缘/负缩放和完整两步去重缺 |
| T14 | 局部通过 | F05产出/半露重持有与双片堵口/恢复、Electric三态/关闭无惩罚/通电失败2、Shutter按刀/定时高度与预测副本已跑；门移动防夹、预警到达快照及全部时序边界缺 |
| T15 | 局部通过 | Portal同平面堵口/Z深度放行与快穿、Nail/Rope真实Joint/移交局部已跑；完整3D出口GJK、透视面积/扭矩、绳极端曲线缺 |
| T16 | 局部通过 | Fragile/Hits/Ice/Bomb/FixedBomb刀触状态已跑；碰撞门槛、固定炸弹独立锚点/表现缺 |
| T17 | 局部通过 | 自落/双目标等待收拢、一个错预测剔除及无运动机关时单目标被他物带动分类已跑；Driven推目标入篮与真实接触开关已跑；机关周期、持续推挤和更多多体资格缺。原包当前`shakeEnabled=false`，不可凭名字开启摇晃试推 |
| T18 | 局部通过 | Conclude前正常Claim改判与之后锁结果已跑；更多异步交错缺 |
| T19 | 局部通过 | 重试清视觉/粒尾局部已跑；全部旧回调、音效/粒子槽及表现时序缺 |

按冻结T矩阵先补末刀运动机关接触、周期与更多多体资格边界；再补驱动旋转/完整CrushGuard与稳定器、Nail视角/扭矩、Rope预测joint、FixedBomb锚归属、模块碰撞边界、Portal/Spawner临界与反馈事件全覆盖。让F01～F08全部行为可运行后逐项跑T01～T19，再进入E对照；任何基础项未过则D保持进行中。未操作参考设备或Git，本机10分钟调度继续停止。




