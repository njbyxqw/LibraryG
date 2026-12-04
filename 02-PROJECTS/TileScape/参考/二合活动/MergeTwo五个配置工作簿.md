# TS 二合 · 五个玩法配置工作簿

核对日期为 2026-12-03。Unity 的 `Assets/Game/MergeTwo/DefineConfig/MergeTwo.asset` 绑定 5 本共享工作簿，共 19 张子表。本文依据五本 Google Sheets 的实时页签、配置说明和 Windows TS `feat-merge@6f1f2a393` 工程导出。Element 的六张子表另做线上与本地逐行比对。

| 工作簿 | 策划用它决定什么 | 换皮时的处理 |
|---|---|---|
| [Element](https://docs.google.com/spreadsheets/d/11M2ECpjHNIR41GrUD2IS1ryFAuJEKuayXuJC6PN2g7k/edit) | 棋子是什么、能合成什么、合成附带什么、点击兑什么，以及发射档和棋盘底图 | 优先检查六张子表，按源物品批次和引用关系复制。发射档共用，底图按需独立。 |
| [Effect](https://docs.google.com/spreadsheets/d/1VNLtZ0RRHAqiXroOV64InVO-w8HdUpbn7aOcFFST1NY/edit) | 棋子附着的效果使用什么表现，气泡如何开启，冰冻如何解开 | 可沿用已有效果 ID。需要独立表现时新增效果 ID，并检查对应参数和地图引用。 |
| [Common](https://docs.google.com/spreadsheets/d/1D7MnkItqgaleIDccZJP-BR9jcDTIkjCQSCN6_amMFU4/edit) | 所有皮肤共用的棋盘参数、提示节奏、气泡上限与表现资源 | 一般复用。改常量会影响使用它的其他皮肤。 |
| [Coder](https://docs.google.com/spreadsheets/d/1W5YI2Fbzr42FOWkh5yxLi_IIRyufnBjjKkWn3md2Yos/edit) | 各种物品具备哪些功能，何时禁止拖动、合成、领取，以及提示和奖励反馈 | 程序与玩法共用。单纯换图继续用已有类型与能力。 |
| [Tutorial](https://docs.google.com/spreadsheets/d/1ehk4tzjjWrPz2PAv4mtp6dsZeiSXJdDDPkc1pWzsNZs/edit) | 哪个事件启动哪组教学，每步指哪里、说什么、怎样完成或续接 | 采用独立引导时复制整组，核对新组 ID、物品和 UI 目标、启动事件及存档点。 |

**与活动、地编的分工。** `Assets/Module/Activity/MergeTwo/Config/Data` 下的活动 Main、排期映射、目标礼包、BP 等另行决定本期选什么主链和地图、通关给多少次、首次解锁给什么奖。逐格摆放、盖内藏物和产物效果在 `Assets/Game/MergeTwo/Config/Maps`。五本表定义地图和活动可引用的物品与规则。

## Element 六张子表

下表按 2026-12-03 核对到的有效主键行数统计。在线与工程共有的行，按类型解析后，各导出字段值相同。备注列不参与比较。

| 子表 | 在线／工程 | 配置项 | 当前用例与读法 |
|---|---:|---|---|
| ElementCfg | 24／38 | `ID`、`Size`、`Type`；`ChainType / Level / NextId` 定义合成链；`IconPath`、音效、特效、待机动画定义表现 | Skin1 主链 1 共 13 级，一级 `2000100` 合到 `2000101`，末级 `2000112` 的后继为 −1。奖励链 3、4 各 5 级。覆盖物用 Cover 类型。 |
| MergeRewardCfg | 12／24 | 按**合成结果物品 ID**配置 `Reward`（ID、数量）及可选 `Bubble` | 合出七级 `2000106`，附带 `2000300×1` 和 `2000400×1`；重复合出该级也读这条。首次解锁节点礼包另走活动目标表。 |
| OutPutCfg | 6／6 | 按**被点击物品 ID**配置 `clickMode`、固定产物、概率候选与权重、抽取次数、消耗、发完后的去留或转换 | 资源链五级分别兑现公共道具 ID 1 × 2／5／20／45／100。礼物链末级 `2000404` 从 61、66、71、76 中等权抽一项，数量 1。当前六行均先选中、再点领取，发完移除。 |
| StageBoxCfg | 0／0 | 以阶段箱物品 ID 配 `Reward` | 旧阶段箱功能仍有配置结构，两端都只有空表。当前单盘主链的进度礼包去活动 `joygoals` 配。 |
| GeneratorCfg | 8／8 | `ID` 为连续行号，`Strategy / Tier` 选择策略和档位，`Cost / SpawnCount / RewardPool` 决定总消耗、出几枚、每枚的等级权重 | Multiply 2 档花 2 次出 1 枚，等级 2／3／4 的权重是 92／7／1。Wave 3 档花 3 次出 3 枚一级。奖励池第一列填绝对等级。活动是否启用某档另由当期配置决定。 |
| TileCfg | 1／1 | 字符串底图组 `ID` 关联两张棋盘格图 `Tile1 / Tile2`，地图通过 `TileCfgId` 选择 | 当前底图组名为 `Common`，两张图片实际指向 `Res/Skin1/Tile/`。要做专属底图，新增底图组并让目标地图选用。 |

### 之前的调整与当前差异

| 变更 | 工程中可复查的结果 |
|---|---|
| 清理旧玩法配置 | `1960b7ca1` 将物品从 53 条减至 45 条，阶段箱从 6 条清为 0。到 `78ab92a1f`，物品进一步减至 25 条，点击产出从 21 条减至 6 条，合成附奖从 17 条减至 12 条。 |
| 资源按皮肤归位 | `3ea11b938` 更新棋子和底图路径。之后新增皮肤的主链资源按 TS 约定归 `Res/<皮肤>/Element/MainChain/`。本次核对的模拟链图标路径仍写作 `Res/SimulationSkin/MainChain/`。 |
| 发射器改表 | `ead53d19a` 改为 Multiply、Wave 两类共 8 档。旧换皮说明中的“ID 就是倍率”和旧的 Reward／Unlock 列已过时，当前以线上同名表和 GeneratorCfg 模型为准。 |
| 增加模拟主链 | `bad8b7c88` 增加链 101 的 13 个物品及 12 条合成附奖。两套主链有各自的物品 ID，当前示例继续引用原来的奖励链 3、4。例：合成结果 `2000106` 和 `2002106` 均赠 `2000300`、`2000400` 各一个。 |

**在线表与工程的具体差集**：仅工程 `ElementCfg` 有覆盖物 `2000701` 及模拟主链 `2002100–2002112`；仅工程 `MergeRewardCfg` 有 `2002101–2002112`。其余四张子表一致。若要用在线表作全量导出源并保留这些配置，需要先对齐这 14 条物品和 12 条奖励的归属。

## 另外四本的子表与字段

| 工作簿／子表 | 配什么 | 怎么用 |
|---|---|---|
| Common · GlobalConstCfg | 棋盘尺寸、地图 Prefab、合成提示间隔、气泡限制／冷却、飞行动效和公用资源路径等 | 在线按参数纵向配置，工程聚合成一份对象。当前 MapSize 为 6×8，MergeHintIntervalSeconds 为 3 秒。每期通关赠送次数在活动 Main。 |
| Effect · EffectCfg | 效果 ID、效果类型、优先级、Prefab、提示键及解除特效 | `Glass1` 是效果配置 ID，`Glass` 是程序执行的类型；盖砖本体在 ElementCfg 定义。 |
| Effect · BubbleCfg | 按气泡 ID 配存续秒数、开启消耗类型和消耗值／商品 ID | 如 `Bubble1` 存续 30 秒。 |
| Effect · BubbleLevelLimit | 按主链等级配可克隆的棋子等级闭区间 | 例如主链 3 级对应可克隆 1～2 级。 |
| Effect · FreezeCfg | 解冻所需火苗数和冰冻底层资源 | 工程 `Freeze1` 需 9 个火苗。是否在某期使用取决于当期内容。 |
| Coder · ElementTypeCfg | 每种物品类型的功能列表和禁用能力 | ElementCfg 选 Common、Cover 等类型时使用。 |
| Coder · FunctionCfg | 功能优先级、提供或禁止的能力、翻盘时如何处理与揭示 | 定义 Drag、OutPut 等功能在通用玩法中的组合规则。 |
| Coder · AbilityCfg | 能力 ID，是否为公共能力 | 给功能和效果引用统一的交互能力名称。 |
| Coder · EffectAbilityCfg | 各效果类型阻挡的能力、翻盘行为及优先级 | 配某种效果限制哪些操作；具体效果外观在 EffectCfg。 |
| Coder · RewardPresentationCfg | 奖励道具的数字颜色、字体与棋盘上浮提示 | 改“+N”表现；奖励数量在具体奖励表。 |
| Coder · PromptCfg | 提示类型、候选物品、启用、优先级、间隔、互斥组 | 控制可合成提示、无可合成提示、可领取物或暂存气泡提示。 |
| Coder · EffectBI | 纳入效果变化埋点的类型 ID | 由 ElementRecordChanges 查询；工程列出 Bubble、Freeze、Flame。 |
| Tutorial · Main | 组 ID、步骤 Order、Save、Begin／End 事件条件与动作、Target、文案、遮罩和箭头 | 工程有一组九步。第一步从 MergeTwoMainShown 触发，指向主窗底部投放按钮；新皮肤单独使用教学时需确认本组实际触发条件。 |

**核查入口。** 工作簿绑定见 `DefineConfig/MergeTwo.asset`；工程审阅文件见 `Config/{Common,Element,Effect,Coder,Tutorial}/*.json~`；字段定义见对应 `Scripts/Config/`。关键消费者有 FunctionOutPut、PreparedPendingRewardMerge、GeneratorRewardCalculator、MapFloorPattern、ElementRecordChanges、MergeTwoTutorialRegistration。以上为在线配置、Git 历史与当前本地导出核查，未修改工作簿或重新导表，未运行 Unity。

## 对照 TS 首期需求：哪些要配，哪些可以跳过

依据 [[02-PROJECTS/TileScape/游戏逻辑/需求-MergeJoy参考下的二合功能修改|TS 二合总需求]] 2.1～2.9、6.1～6.3。评审对象为 TS 的 ActMergeTwo。表中“跳过”指本期无须新增配置行，共用工作簿和程序结构继续保留。

| 工作簿 · 子表 | 本期判断 | 具体取舍 |
|---|---|---|
| Element · ElementCfg | 核定正式内容 | 单主链、两条奖励链和盖砖均依赖它。提供逐级名称、图标、等级、后继和末级。工程两条示例主链的 Name 全空，正式名称及本地化来源待落实。 |
| Element · MergeRewardCfg | 核定正式内容 | 配每次合成该级时附带的奖励棋子及顺序。本期 Bubble 列可留空。首次等级礼包归活动目标表。 |
| Element · OutPutCfg | 核定正式内容 | 逐项确认哪些等级可兑、兑什么。现有资源链五级均配兑付、礼物链仅五级有兑付行。当前结算按棋子 ID 查此表，用已落盘且符合条件的棋子算剩余奖励；固定／随机奖励都要核预览、手领和结算。 |
| Element · StageBoxCfg | 跳过 | 无阶段开箱换盘，在线及工程均为 0 行。 |
| Element · GeneratorCfg | 复用，毋须按皮肤新增 | 首期要求一次投一枚主链一级；当前两条模拟映射采用默认 MainChainLevelOne。已有 Multiply／Wave 档为共用扩展，本期不开放选倍率或多发。 |
| Element · TileCfg | 复用或换图 | 地图要选底图组。若沿用现有两张底图就用现有 ID；交付独立圣诞底图时配新组。 |
| Effect · EffectCfg | 保留受限效果 | 盖砖用 Cover 物品；揭盖仍受限靠 Glass 效果。需要专属玻璃表现才增加效果 ID。冰、火、可付费开启的克隆气泡本期不配。 |
| Effect · BubbleCfg | 跳过 | 管克隆气泡的存续和开启代价。底部手动投放气泡继续由活动主窗提供。 |
| Effect · BubbleLevelLimit | 跳过 | 当前单盘明确禁用克隆气泡生成，克隆等级范围无本期配置量。 |
| Effect · FreezeCfg | 跳过 | 当前盖砖／玻璃玩法不消耗火苗解冻。 |
| Common · GlobalConstCfg | 复用，核资源引用 | 保留棋盘、余奖等待光效、合成及飞行反馈。气泡限制和旧阶段箱参数本期毋须调整。 |
| Coder · ElementTypeCfg | 框架复用 | 沿用普通棋子与 Cover 类型。新皮肤不需再定义物品类型。 |
| Coder · FunctionCfg | 框架复用 | 沿用移动、合成相关功能、Cover 和 OutPut 的组合；无新增程序功能就不改。 |
| Coder · AbilityCfg | 框架复用 | 沿用拖动、收集等既有能力 ID。 |
| Coder · EffectAbilityCfg | 框架复用，保留 Glass 行 | Glass 阻止主动拖动、领取等，等待同物合入。结算也会读取效果限制。 |
| Coder · RewardPresentationCfg | 表现复用 | 仅当正式奖品需要新的到账数字样式时调整。 |
| Coder · PromptCfg | 部分复用，核旧提示 | MergePair 等提示可复用。当前 ElementOutput 的四个候选 ID 均不在工程 ElementCfg，StorageBubble 面向旧暂存入口。如需奖励物提示应换成实际可领对象，或在本活动停用不适用的提示。按主链等级变化的文字须另核主窗。 |
| Coder · EffectBI | 本期无新增需求 | 现有行仅有 Bubble、Freeze、Flame；用于埋点。若另有 Glass 曝光／解除指标，可按数据需求单列。 |
| Tutorial · Main | 逐步手势可选，旧组不能直接照用 | 现有组最后一步引用已不在 ElementCfg 的旧物品 2001000。若采用手势教学需修目标及选组；若仅用常设帮助，首访四步图文和帮助按钮仍须交付。 |

### 仍缺什么，在哪补

| 需求 | 已有承载 | 缺项或待验收 |
|---|---|---|
| P01 正式主链、奖励链和节点礼包 | ElementCfg、MergeRewardCfg、OutPutCfg；活动 joygoals | 线上少覆盖物 2000701、模拟主链 13 个物品和 12 条附奖。仅在正式期或后续导出要保留这些对象时同步。确认正式名称、末级、产出顺序、两条奖励链的可领等级与奖品。节点礼包、终奖已有目标类型和示例行，核定正式奖品即可。 |
| P02 初盘与来源、P06 开放 | 公共活动表、玩法 Main、ScheduleMainMap 和地图 | 公共排期 280101 已有。当前随包同 ID Main 缺有效初始阶段，三档通关次数为空；模拟期的地图映射和 4／5／6 值已有。正式期应能解析到地图、主链、三档次数和一周期次。地编由 TS 对话承接。 |
| P03 解锁关系 | 初盘、主链和活动 mission、joygoals | 这是对照验收项。核对可操作、受限、揭盖与合成对解锁、BP、礼包的影响；旧档缺记录时原受限等级的补登由程序验证。 |
| P04 BP 与购买 | 活动 battlepass、mission、Main、Purchase 商品配置及购买门禁 | 目标和免费／付费奖已有示例。280101 引用的 213 在当前随包商品目录无对应行，模拟期未绑商品。需确定正式档位、商品、售价／可售期及提醒条件；只有购买提醒时的到期回盘仍缺程序判断。 |
| P05 退出补偿及文案 | joygoals 的退出补偿行、活动结算、本地化 | 已有固定补偿示例行；确认正式奖品、文案。节点礼包不明回执、最终结算部分到账后的恢复属于发奖与存档逻辑。 |
| 主题、帮助与提示 | 皮肤资源、主窗和帮助 Prefab、本地化；逐步教学另用 Tutorial.Main | 核圣诞素材、四步帮助、首次自动打开、剩余次数和礼包提示；旧阶段箱等教学目标须与实际盘面一致。可按现有 Prefab 与语言系统交付，无已证实的独立帮助工作簿需求。 |

**配表结论。** 就当前确定的功能，没有发现必须新增第六本共享工作簿的需求。先补已明确的配置行、引用和文案。行内洗牌及逐步手势按可选处理；个人首期保护、多项余奖争用空位的次序、离线到期无重入资格时的结算入口，需产品定案后再判断是否需要配置。上述取舍不构成删除共享子表的依据。
