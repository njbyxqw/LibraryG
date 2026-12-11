---
title: Slice Away 197 关内 Unity 实施规格
date: 2026-12-11
status: current
tags: [Slice, Unity, 实施规格, 197]
---
# 197 关内 Unity 实施规格 · 第3步/C

## 目标、证据和冻结边界

本规格供第4步在 `D:/workspace/Slice/Unity`（Unity 6000.3.29f1）实现一个可玩的 3D 关内版本。内容数量精简，**基础行为不得缩减**：输入、切割、碎片、重力与运动、11种障碍资源根、8种物品模块、回收、末刀、重试和局内反馈都要在代表场景中运行。第5步再与参考结果对照；本文件是设计和验收合同，不宣称已实现或运行验证。

规则输入：[[02-PROJECTS/产品分析/Slice Away/游戏逻辑/197玩法框架与基础要素|第1步框架]]、[[02-PROJECTS/产品分析/Slice Away/游戏逻辑/197关内基础规则|第2步六主线规则]]。原始报告位于 `06-PRODUCT-ASSETS/SliceAway/197/04-ReverseEngineering/framework-20261211/`，尤其是 `rules-cut/cut-rules.md`、`rules-config/correction.md`、`rules-gameplay/construction-cut-correction.md`、`rules-gameplay/lifecycle-correction.md`、`rules-physics/correction.md`、`rules-physics/movement-geometry-correction.md`、`rules-physics/stabilizer-rope-correction.md`、`rules-physics/portal-contact-correction.md`、`rules-ending/ending-rules.md`。配置字段和结算时序另经 `rules-config/root-review.md` 原件抽查。运行接触、共面几何、音画时机仍待 D/E。

**首版内容冻结**：以下 F01～F08 共8个原创测试布置，使用立方体、L形、环形、球形、薄片等代表网格及少量可替代材质；对象行为参数以197包体证据为准，未取得贴图/音频映射时用原创占位素材但保留事件槽。F01～F08是测试布置，不宣称与197任一原关卡布局相同。全350关、皮肤、完整音频映射及 UnlimitedSlices/FlameSword/FreeDraw/KnifeStorm 独立增强操作不在首版普通关内验收内。发现基础遗漏必须记为阻塞，不能改列扩展。

## 工程结构与模块职责

独立新入口 `Assets/Scenes/Slice197.unity`、`Assets/Scripts/Slice197/`、`Assets/Resources/Slice197/` 和独立构建菜单；旧 `Workshop.unity` 保留作0.2.0行为对照。采用 XY 游玩平面、真实 Z 厚度的 3D 网格、`Rigidbody`/3D `Collider`/`PhysicsScene`；关卡坐标与摄像机投影由关卡数据确定，不用 `Rigidbody2D` 代替参考碰撞。所有玩法读同一份 `EffectiveConfig`，单一 `StageSession` 拥有本局对象、订阅和异步任务，换关/重试先取消再新建。

| 实现模块 | 单一职责与接口边界 | 不变量、主要规则来源 | 验收 |
|---|---|---|---|
| `LevelLoader` / `EffectiveConfig` | 读关卡、模板、组别和运行覆盖，建实体与初始总权重 | 保存原始 ID/资源键；`PassPercent` clamp 0..1；模板→组→包内启用的 Debug.Pieces 覆盖→实体/模块参数，逐项记录最终来源；不由障碍 `Type` 猜形状 | F01、F04、F06 配置回读 |
| `StageSession` / `StageLifetime` | 持有本局注册表、切割队列、物理场景、事件订阅和取消令牌；负责 Load/Deactivate/Retry/Continue | 清理后旧回调不能改新局；默认 Continue 先交 Meta 路径，新试玩入口可显式选下个F场景 | T18、T19 |
| `BladeInput` / `CutSweep` | 24px起划门、预览、松手入队、逐步扫刀、多目标一次请求 | 预览/接触/受阻/几何成功/扣刀分别发事件；输入最长2000px、截短后<.5px不切；普通刀仅一划成功扣1，空划扣0 | T01～T03、T10 |
| `CutGate` / `MeshCutter3D` | 按 PassesThrough→全局验证→物体/模块门→几何次序处理；输出零至多片封闭网格与切面 | 普通固定.03宽中带不生片；请求正 MinKerf 走独立宽刃门；世界体积<.00025岛过滤；普通成功两侧有效且至少两片；支持凹面/孔洞/多岛与再次切片。默认不强制全穿，但仍须达到截面 | T02～T06、T10、T12 |
| `PieceFactory` / `PieceDynamics` | 由源生成子片，质量/材质/速度/角速度/代数与组件继承；交锚点 | 使用实际体积和有效密度，minMass=.0001/maxMass=0；新片在点速度加分离速度后乘组倍率；小片设置分阶段生效，不能回改本刀速度 | T04～T08、T13 |
| `MotionWorld` | 稳定器、路线/group携带、驱动旋转、跷跷板、弹板、防夹和复杂地形碰撞 | gravity=(0,-15,0)、固定步约.02、solver16/3；静态凹mesh保持，运动凹体拆多凸；默认稳定器不冻结，接触冲量学习；物品堵路线等待，其他阻挡反向 | T07、T09、T11～T13 |
| `Interactions` | 11障碍根和8附着模块的状态机；只向上述模块发事件/命令 | Nail使用HingeJoint，Rope使用ConfigurableJoint与独立可切弯曲点链；Portal/Spawner/Shutter/Electric等行为不能退化成统一trigger | T10～T16 |
| `ProgressLedger` / `Collectors` | 唯一写总量、已回收量和进度；篮框、粉碎器、越界分别接入 | 切口损失只改总量；小片<=.1自动计入已回收；篮框/粉碎先Claim记账再表现；Watchdog只复位不记账；权重来自实际刚体质量或排除标志 | T05、T08、T17 |
| `EndingResolver` | 末刀预测、等待、资格剔除、自动收拢、成功/失败锁定 | 不立刻判负；预测克隆3D物理并保留运动物/约束；Stuck/Unknown不能默认算待收；Conclude前正常回收仍可改胜 | T17～T19 |
| `FeedbackBus` / `Pool` | 以类型化事件驱动刀迹、断面、分离、破裂、回收、粉碎、UI、声音/粒子槽 | 玩法状态不依赖粒子完成；Grinder主体1秒、拉入.25秒、粒子尾部独立；重试撤销旧效果 | T03、T16～T19 |

外部调用只经过 `StageSession.SubmitStroke`、`StageSession.TickFixed`、`StageSession.Retry/Leave`；切割返回含 `contact/blocked/sliced/pieces/reason` 的明确结果。内部模块不得直接写他人的状态：进度仅 `ProgressLedger` 写，胜负仅 `EndingResolver` 写，刀数仅 `CutSweep` 聚合写。物理预测用独立 PhysicsScene，不能推进或污染玩家场景。

## 数据与参数来源

`LevelDef` 包含场景 ID、板/容器/粉碎器区域、初始刀数、`PassPercent`、物理/结算参数及 `EntityDef[]`；`EntityDef` 包含来源资源键、形状/网格、位置/旋转/尺寸、7组之一、是否计目标、可切标志、障碍池键/模块列表和模块配置。组合按组件而非互斥物品大类表示；同一对象可同时是目标、会动、带连接或阻刀。配置加载后输出可回读快照（数值+来源+覆盖层），D实现不得在行为代码散落“猜值”。

| 冻结项 | 首版有效值或规则 | 来源与注意 |
|---|---|---|
| 全局物理 | 3D重力(0,-15,0)、固定步约.02、solver iterations16/3；物品/障碍/动态障碍/笼/槽/粉碎器分别用层6～11 | 第1/2步；若Unity 6000 PhysX接触行为不同，E记录而不改静态规则 |
| 普通切口 | 固定kerf=.03；小岛体积<.00025过滤；默认request/模板均不要求 full crossing，maxGeneration=-1、初始validator无 | `rules-cut`、`rules-config`、`rules-gameplay`；正MinKerf另走宽刃逻辑 |
| 物品质量与速度 | 463模板Density模式，minMass=.0001/maxMass=0、继承点速度、自动激活、CloneSource；组有效密度Default/Fragile/Solid/Breakable/Bomb=100、Heavy=500、Light=50，分离倍率1/.45/1.5 | 包内 Debug.Pieces 默认开启，不能直接用资源Id7=5000；Breakable有效100已由`rules-config/correction.md`的BuildItem→SetupRuntimeOptions→SetDensity→Debug覆盖链核实 |
| 小片 | 生成前体积过滤；生成后<=.1计权并清理；<=.3的Carry6只进入该片未来切割配置；<=.2换滑材质 | 三者时机不同，UI/质量/速度测试分别断言 |
| 回收与末刀 | pass比例clamp0..1；默认预测等待3秒、有效在途可延至30秒、失败复查最多3轮且每轮>=1.5秒；场景failVelocity=.09、failRotation=8、settleWait=1、failDelay=1、winDelay=.5、simulationDelay=.2 | `rules-ending`、`rules-gameplay/lifecycle-correction`；60秒保护仅指定检查状态 |
| 表现 | 小片碎屑delay=.1、最多10粒、size=.1、scale=.4、thickness=.6、spreadSpeed=4.5、life=.5；Grinder主动画1秒、拉入.25秒 | 与真实碎片计分分离；资源不足可占位但事件不省 |

F场景保存配置快照与来源键；未知素材/音频映射写 `placeholder`，不得声称197逐帧或逐音色复现。数值比对容差在第5步按参考采样固定；第4步自测仅用工程数值容差（质量/体积相对误差<=1%、事件顺序严格一致，时间允许固定步±1帧），这些是工程验收阈值，不冒充参考包原阈值。临界共面/碰撞样本保留输入与网格，数值无法稳定时明确差异。

## 必须保持的事件顺序

1. **刀**：屏幕位移达到24px→预览→松手入队→固定步扫过目标；先发接触，再处理 PassesThrough/验证器/物体与模块门，再网格裁切；每目标回报切开/阻挡原因，整划聚合成功数，普通刀仅成功聚合后扣1。多目标仍一刀；未切开不因接触扣刀。
2. **切后**：算封闭产物与中带损失→`OnItemSliced`先分离附着路线，再改总分母，再更新进度UI，再转交锚点，再注册新片及处理<=.1小片，最后注销源。产物获得点速度、分离速度与角速度；小片Carry覆盖仅作用于将来再次切它。
3. **回收**：篮框Claim或粉碎器有效接触→`ProgressLedger`先累加实际权重→启动移除/粉碎表现→更新UI与检查结束。`killDropped=false`不取消记账；Watchdog越界复位并释放稳定状态，不进记账。自动收拢只在末刀预测判定合资格且足以达标后记账。
4. **末刀**：耗尽时先看当前进度；不足则 AwaitingEnding→预测自己/受推/由他物可落与Spawner/Portal在途→等待并剔除错预测→达标成功，或稳定/复查后失败；`Conclude`后锁定。重试/离开先撤扫刀、预测、订阅、延迟事件、粒子和物品，再装新局，禁止旧局异步写回。

## 冻结的代表内容与验收矩阵

F01～F08是有限测试关卡，可在一个入口菜单选择、重试和切换；各关至少设一个可回收目标以及可观察的成功/失败条件。原型网格可由可复现的生成器创建，同时保留来源资源键：普通立方体用 `Wooden_Cube`、凹L形用 `Lego_L_Plain`、孔洞用 `Torus`、球用 `Sphere`、薄片用原创网格；这些名字仅标对应代表形状，不把原创几何冒充原Mesh逐顶点相同。每组与模块至少有一个可观察对象，非普通组需要各自有效配置和状态。

| 场景 | 代表对象/基础行为 | 必须观察的测试ID |
|---|---|---|
| F01 输入与形状 | Default立方体、L形、环、球、薄片；不同大小、切线位置、空划、擦边、再次切片、多目标 | T01起划门，T02普通/擦边/全穿门，T03扣刀聚合与反馈，T04凹面/孔洞/多岛封闭，T05厚切与两级小片 |
| F02 质量与回收 | Heavy、Light、Breakable与Default；篮框、粉碎器、Watchdog；空中末刀 | T06速度/角速度/密度，T07重力/碰撞，T08总量与权重，T17末刀在途及自动收拢 |
| F03 地形与运动 | `Static_Cube`、`Freeform_Obstacle` 的静/动凹面；`Driven_Rect`路线/group/转动，`Interactive_Rect`跷跷板；物品夹持和非物品阻挡 | T09静凹/动凸拆，T11路线携带等待/反向，T12旋转防夹、跷跷板、稳定器 |
| F04 弹性与阻刀 | `Bouncer`、`BouncyStrip`、`BladeProofStrip`；Solid及普通/正MinKerf组合 | T10阻刀/宽刃/接触分离，T13弹射两查询与两步去重 |
| F05 危险与产出 | `Electric` off/预警/live；`Spawner`定步、堵口、半露切；`Shutter`按刀/计时开合 | T14电击失败原因2、半露重持有、门实体高度 |
| F06 传送和连接 | `Portal`成对、出口堵塞/放行；Nail与Rope连接的目标；弯绳切点和断后锚点交接 | T15完整脚印出口Clear、预测直换、钉64格/72点、绳弯曲链/Joint |
| F07 可破坏物 | Fragile组/模块、Breakable组/Hits、Ice、Bomb组/模块、FixedBomb及带Solid标志目标，分别碰撞、重复命中、冰层解除、引信 | T16撞击门槛约sqrt150、累计命中、冰恢复、炸弹失败原因1；特殊对象独立状态 |
| F08 结算与生命周期 | Basket/Grinder并行、Spawner/Portal在途、运动待回收/卡住/Unknown；末刀后重试与切场景；所有反馈事件槽 | T17预测资格/剔除/30秒上限，T18Conclude前改判与之后锁定，T19旧回调清理、粉碎曲线/尾部与声音粒子槽 |

覆盖核对：7组 `Default/Heavy/Light/Fragile/Solid/Breakable/Bomb` 均有 F 场景；8模块 `Fragile/Solid/Hits/Bomb/FixedBomb/Ice/Nail/Rope` 均在 F04/F06/F07；11障碍资源根 `Static_Cube/Freeform_Obstacle/Driven_Rect/Interactive_Rect/Bouncer/BouncyStrip/BladeProofStrip/Electric/Portal/Spawner/Shutter` 均在 F03～F06。模块与组别不能互相替代，例如 `Bomb` 组和 Bomb 组件分别验。每个 T 用例保存初始配置快照、输入、期望事件序列、数值/几何结果、截图或短录像与执行结果；D自测和E参考对照使用同一用例ID。

| 测试ID | 固定输入与最低通过条件 |
|---|---|
| T01～T03 | 23/24px、超过2000px、截短后<.5px；空划/擦边/一刀多物。分别核预览、入队、接触、切成、MovesUsed仅成功整划+1。 |
| T04～T05 | 中心与近边切立方体、L形、环形及多岛体；产物封闭且孔洞不填死，.03中带不生成片，<.00025岛过滤；再切碎片、<=.1生成后计权消除，分母仅因中带/产物差修正。 |
| T06～T08 | 同几何切Default/Heavy/Light并按点速度和组倍率算子片速度、质量；跌落/碰撞，Basket/Grinder分别检查内部记账、表现、UI先后；Watchdog复位的回收量不增。 |
| T09～T13 | 静凹支撑与运动凹碰撞分解；Solid/BladeProof普通刀与正MinKerf组合；路线物品夹住等待、非物挡反向、group同停与携带；驱动转动防夹、跷跷板清角速、稳定器释放；Bouncer两查询/两步去重。 |
| T14～T16 | 电击三态与失败2；Spawner堵口/半露切再持有和Shutter高度；Portal堵出口保持缩小等待、清空弹出及预测换位；Nail阈值与Rope弯点切；Fragile/Hits/Ice/Bomb/FixedBomb各自状态与失败1。 |
| T17～T19 | 最后一刀在途可达/受推可达/他物可达/卡住/未知五组；资格、等待3～30秒、错预测剔除、至多3轮失败复查、必要时合格待回收自动收拢；Conclude前后回收分别核改判/锁定；重试切关时旧扫刀、预测、粉碎尾粒及回调均不得写新局。 |

## 旧工程处置与第4步施工顺序

| 旧文件 | 结论 |
|---|---|
| `Workshop.cs`、`WorkshopLevel.cs`、`WorkshopLevels.json` | 仅保留0.2.0对照；旧二维关卡Schema、.5秒结算与总控混写均不能作为197运行代码 |
| `ConvexCut.cs`、`Sheet.cs`、`Receiver.cs` | 仅作旧行为/表现参考；凸二维两片切、PolygonCollider2D/Rigidbody2D与2D触发不能复用为3D切割/回收实现 |
| `WorkshopFeedback.cs`、`WorkshopArt.cs`、`OwnedMesh.cs`、`Paper.shader` | 可复用原创视觉意图、材料制作和网格释放模式；须用新3D事件、生命周期与切面材料适配，不能直接拿旧2D动画当197证据 |
| `WorkshopBuild.cs` | 维持旧0.2.0构建不变；新增197独立构建入口、版本化产物和构建报告，避免覆盖旧APK |

D按固定四批实施并在每批跑对应T用例：①新场景/数据/3D物理/场景寿命及F01～F03；②刀输入、3D厚切、碎片/组物理与F04；③11障碍、8模块、回收末刀及F05～F08；④反馈、Android试玩构建和T01～T19完整自测。前批失败先修本批阻断，再进下批；不靠删用例过关。E按相同T输入和参考证据逐项验，记录规则通过、数值/表现差异和证据不可判定三种结果。第3步集中修正额度目前0/1。
