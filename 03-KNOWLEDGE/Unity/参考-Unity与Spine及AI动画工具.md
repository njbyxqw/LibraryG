---
title: Unity与Spine及AI动画工具
date: 2026-11-02
type: reference
status: needs-review
tags: [Unity, Spine, Codex, 动画, GitHub]
---

# Unity与Spine及AI动画工具

## 来源与验证边界

2026-11-02 经 GitHub 插件检索、读取仓库元数据与主要候选 README。星数是本次查询快照，不是全站排名。适用于跨项目工具选型；未安装、运行或验证 MT / TS 兼容性，推荐属于建议。非源自项目代码结论。

## 候选清单

| 项目与来源 | Stars | 用途与选型建议 |
|---|---:|---|
| [CoplayDev/unity-mcp](https://github.com/CoplayDev/unity-mcp) | 15,640 | 连接 AI 与 Unity Editor；README 明列 Codex，可管理场景、资源、脚本与测试。建议优先验证。 |
| [IvanMurzak/Unity-MCP](https://github.com/IvanMurzak/Unity-MCP) | 4,568 | Unity 的 AI Skills、MCP、CLI 工具；作为另一连接方案候选，本次仅核对仓库元数据。 |
| [EsotericSoftware/spine-runtimes](https://github.com/EsotericSoftware/spine-runtimes) | 5,344 | 官方 Spine 骨骼动画运行库；用于播放和集成，不是动画编辑器。编辑器与运行库版本应匹配；有专用许可条款。 |
| [Demigiant/dotween](https://github.com/Demigiant/dotween) | 2,697 | Unity C# 补间引擎；建议用于界面、位移缩放、奖励演出等程序动画。 |
| [annulusgames/LitMotion](https://github.com/annulusgames/LitMotion) | 2,353 | 补间、序列、文字动画、Inspector 动画包；README 要求 Unity 2021.3+ 及 Burst / Collections / Mathematics。性能宣传未独立复测。 |
| [aseprite/aseprite](https://github.com/aseprite/aseprite) | 40,580 | 像素画和逐帧动画；支持图集、PNG 序列、Lua 与 CLI。按自身 EULA 发布，不等同于 MIT 工具。 |
| [motion-canvas/motion-canvas](https://github.com/motion-canvas/motion-canvas) | 19,646 | TypeScript 编排 2D 矢量演示动画并实时预览；建议用于机制演示、讲解视频，非 Unity 运行库。 |
| [opentoonz/opentoonz](https://github.com/opentoonz/opentoonz) | 7,899 | 完整 2D 动画创作软件；作为手绘动画制作候选，本次仅核对元数据。 |

以上仓库查询时均未归档；最近 push 不等于稳定发布或已验证可用。

## Gorest：Codex辅助精灵图集与场景制作

[NO6KIKO/gorest-2d-animation-spritesheet-generator](https://github.com/NO6KIKO/gorest-2d-animation-spritesheet-generator)：2026-11-02 查询为 1,502 星，未归档，最近 push 为 2026-09-22。依据仓库 README 与 `docs/AGENT_WORKFLOW.md`：本地优先的 2D 素材、精灵图集、场景合成和浏览器预览工作区，围绕 Codex 自然语言驱动；支持 12/16 帧图集、图层和动画元数据，另有 48 视角 Fake 3D 示例。托管入口为 [sprite.gorest.ai](https://sprite.gorest.ai/)。

其动画输出定位为位图帧与图集，不据此认定可输出 Spine 骨骼工程。角色美术先生成或导入完整位图，脚本负责清理、裁切、锚点、打包与预览；README 的“无需 API key”针对当前本地工作流，不代表内置免费离线生成模型。源码 MIT；仓库示例媒体不随 MIT 授权，README 明确限制独立复用。建议用于 Unity 前期帧动画素材探索，帧一致性、透明边缘和 Unity 导入效果尚未实测。本次仅定位与文档核对，未安装或生成。

## AI Spine 探索项

[GenielabsOpenSource/spine-animation-ai](https://github.com/GenielabsOpenSource/spine-animation-ai)：621 星，不列为高星主推荐。README 面向 Claude skill，提供部件定位、Spine JSON 生成、图集打包和 HTML 预览，标注 Spine 4.2。拆图及换皮部分依赖 Gemini；仓库采用 PolyForm Noncommercial，商业使用另需许可。将其脚本迁移到 Codex 工作流只是待验证方向，不能声称原生支持或已能稳定自动制作动画。

## 推荐组合

### Higgsfield 游戏与素材生成入口

2026-11-02 定向核对：[官方 higgsfield-ai/skills](https://github.com/higgsfield-ai/skills) 为 1,852 星（整个仓库），README 版本 0.14.0。当前主分支已无独立 `higgsfield-game-generation` 目录；游戏能力由 [higgsfield-websites](https://github.com/higgsfield-ai/skills/blob/main/higgsfield-websites/SKILL.md) 承接，使用 `higgsfield website create --type game`。该文件明确说明旧 `higgsfield game …` 命令已移除。

旧名称仍见于 [jurislm 社区插件的 0.12.0 技能](https://github.com/jurislm/higgsfield-plugin/blob/main/skills/higgsfield-game-generation/SKILL.md)，不可与官方当前入口混用。当前功能涵盖浏览器游戏，以及 spritesheet、纹理、3D 动画和游戏音频；2D 参考为 `higgsfield-websites/references/game-2d-animation.md`。官方 README 声明适用于 Codex 等 Markdown skill 代理；本次只查资料，未安装、登录或验证生成。应定位为网页游戏与素材流水线，不能据此声称输出 Unity 工程或 Spine 骨骼工程。

- Unity 游戏内界面与奖励动效：建议先用 Codex + Unity MCP + 项目已有补间库；不因本次调研替换现有依赖。
- Spine 角色：动画制作与运行集成分开考虑，官方 runtime 优先；AI Spine 工具仅作探索。
- 像素素材：Aseprite；代码驱动机制演示：Motion Canvas。
- [OpenAI MCP 文档](https://learn.chatgpt.com/docs/extend/mcp?surface=cli)作为连接机制参考；第三方 Unity 工具兼容性以仓库及本机实测为准。

## HyperFrames：HTML动画渲染视频

[heygen-com/hyperframes](https://github.com/heygen-com/hyperframes)：2026-11-02 GitHub 元数据快照 77,489 星，Apache-2.0。README 描述为 HTML / CSS / 媒体 / 可定位时间的动画转确定性 MP4；使用无头 Chrome 逐帧采集和 FFmpeg 编码，可用 GSAP、CSS、Lottie、Three.js、Anime.js、WAAPI。提供 Codex 等代理的技能、浏览器预览、可编辑动画组件及本地 CLI；本地要求 Node.js 22+、FFmpeg。

适用建议：玩法说明、活动展示、产品宣传、字幕与图表动画。主要交付为视频，与 Gorest 的精灵图集、Spine 的骨骼动画数据不同；未验证 Unity 运行时集成、透明图集导出或本机渲染。源码开源不代表外部媒体生成或托管服务免费。入口：[演示](https://hyperframes.heygen.com/showcase)、[快速开始](https://hyperframes.heygen.com/quickstart)。本次只读仓库元数据及 README，未安装。

## 2026-12-01 补查：Unity 动效、Spine 和系列美术

**接入与版本。** Unity 已提供官方 Codex 插件，可由 Unity CLI 的 MCP 模式控制运行中的编辑器。Unity Pipeline 标注 Unity 6.0 LTS 起；编辑器内 AI 菜单有独立前置条件，手册列出 6000.0.76f1 或 6.3 及以上。Windows TS 的 `ProjectSettings/ProjectVersion.txt` 是 6000.0.60f1，`Assets/3rd` 已含 DOTween，Spine 的 package.json 是 4.2.103，version.txt 标注读取 4.2.xx。建议先用同版本样例工程试 CLI；以上为版本文件对照，未连接编辑器或导入资产。[官方入口](https://unity.com/features/ai) · [CLI 能力与版本](https://docs.unity.com/en-us/unity-cli/replace-mcp-server-unity-cli) · [编辑器菜单条件](https://docs.unity.com/en-us/engine/6000.6/manual/unity-ai/ai-menu-access)

| 制作任务 | 已公开的用法 | 适合 TS 的试法与验收点（建议） |
|---|---|---|
| UI、奖励飞行、粒子 | 第三方 CoplayDev 列有 AnimationClip 曲线、Animator、精灵序列及 ParticleSystem、TrailRenderer 等接口。独立开发者也报告用 Unity MCP 进场景、运行、循环检查。 | 数值驱动的按钮与飞行沿用 DOTween；需要动画师拖关键帧的效果交付 .anim；火箭尾迹用粒子或 TrailRenderer。给出对象、触发点、关键姿态及收尾条件。录屏对比时间与遮挡，反复触发检查复位。[工具表](https://coplaydev.github.io/unity-mcp/reference/tools) · [实作复盘](https://dudungsil.com/en/devlog/ai-solo-game-dev-retrospective/) |
| Spine 角色动作 | spine-animation-ai 示例把拆件 PNG 对齐到角色整图，导出 JSON、atlas、PNG 并在浏览器预览；也可输入已有 JSON 添加动作。示例包含帽子跟随和呼吸。低纹理部件可能匹配失败，文档建议检查重组对照图。作者列出非商用许可，商业用途另行授权。 | 有原骨架时，先在副本加一个 idle；老鼠身体先起伏，红围巾晚一点跟上，脚底固定。看片关注关节露缝、遮挡、循环接点，再核对导出的 4.2 JSON 是否能在项目内播放。非人形的变色龙吐舌需要单独验证。[入门与故障说明](https://github.com/GenielabsOpenSource/spine-animation-ai/blob/main/docs/getting-started.md) · [动作演示](https://genielabsopensource.github.io/spine-animation-ai/demo/sombrero_idle.html) · [工具及许可](https://github.com/GenielabsOpenSource/spine-animation-ai) |
| 出图、固定系列风格 | Unity Sprite Generator 分别支持风格、构图、深度和线稿参考，也能从首帧制作序列帧。官方教程将其定位于原型。Wild Blueberry 用轮廓与深度控制装备形状；Nukebox 用草图和定制模型做 Food Truck Chef 的角色与活动 UI。两个工作室案例均由供应商发布。 | 同款换材质时复用原轮廓与构图；同风格换物件时锁材质、视角、光源与描边，用新的轮廓确定新物件。把批准图、固定描述词与每张的变量成组保存。把花色缩到真机尺寸、与现有花色并排核对。[Unity 教程](https://unity.com/blog/unity-ai-sprite-generator) · [Wild Blueberry](https://www.scenario.com/case-studies/wild-blueberry-games) · [Nukebox](https://www.scenario.com/case-studies/nukebox-live-ops-art-engine) |

**两条可复用的示例指令**（示例数值未定案）。

- 按钮：“在测试场景复制奖励按钮。点击后 0–0.08 秒缩至 0.90，保持到 0.13 秒，0.20 秒放大至 1.05，0.26 秒回到 1。再做一版，停顿减为 0.02 秒，总时长相同。相同输入录屏，检查连点复位。” 视觉评价由实际录屏确认。独立 Unity MCP 测试曾经通过传送检查房间，遗漏真实玩家无法离开起点，说明验收动作应经过实际入口。[实测过程](https://dev.classmethod.jp/en/articles/unity-mcp-claude-code-2d-game-verification/)
- 花色：“主体为【物件】，姿态为【方向】。匹配参考花色的圆润软陶体积、厚度、深色描边和左上柔光，右下有短接触阴影。单主体、轮廓饱满、内部细节简洁。交付 512×512 透明 PNG，主体位于中央 400×400 安全区。” 固定风格图另附；尺寸、透明通道和边缘在导出后实际检查。同形三档鸭子使用同一只鸭子的透明轮廓，单独替换材质描述。

## Unity 直接接入与 Computer Use 的选择

2026-12-04 核对官方文档：官方插件支持 Codex 等代理；旧 `com.unity.ai.assistant` 包内 MCP Server 已弃用，替代入口是 Unity CLI（直接命令或 `unity mcp`）。弃用不影响第三方 MCP 包。通过 Pipeline 控制运行中的编辑器要求 Unity 6.0 LTS 或更新版本，并安装 Pipeline 包。[官方工具入口](https://unity.com/features/ai) · [迁移与版本说明](https://docs.unity.com/en-us/unity-cli/replace-mcp-server-unity-cli) · [Pipeline 安装](https://docs.unity.com/en-us/unity-cli/unity-pipeline/unity-pipeline-package)

选型判断（非本机性能测试）：直接接入能通过对象、组件与编辑器 API 执行任务，预计在批量改参数、资源与场景查询、读取 Console、运行测试方面，比截图定位和模拟点击更方便、可核查。具体可执行动作取决于已安装工具与自定义命令。Computer Use 更适合画面观感、真实点击流程，以及未提供接口的自定义编辑器窗口。建议代码修改、编辑器接口操作与视觉检查配合使用；接口成功不等于视觉或玩法验证通过。

验证边界：本次仅核对官方网页与当前会话工具清单，未安装插件、连接编辑器、测试速度或确认 MT／TS 当前版本兼容性。当前会话未发现 Unity 专用工具；支持接入不代表本聊天已经连通。

## GitHub 上的实际用法与可借鉴流程

2026-12-04 经 GitHub 连接器读取仓库 README、技能、示例、项目任务表／测试规格和 issue 讨论。本轮仅研究资料，未安装或运行这些仓库；作者演示、文档能力与本机验证分别标注。以下当前文件会继续变化，引用保留当次分支；不以星数判断工程适用性。

| 参考 | 实际内容与证据层级 | 可借鉴到 TS 的方法（建议） |
|---|---|---|
| [Unity 官方 Pipeline 技能](https://github.com/Unity-Technologies/skills/blob/main/skills/unity-pipeline/SKILL.md)；[官方插件](https://github.com/Unity-Technologies/unity-agent-plugin) | 官方工作流：显式定位项目，改源码→编译及等待 reload→读错误→按范围运行测试；批量构造用独立磁盘脚本与 `script run`；对象、Prefab 和资源经编辑器命令修改。属于官方说明，性能数字未独立复测。 | 继续使用已连通 CLI，先发现本机命令；将一次性长 C# 变为可检查脚本，适合资源映射、引用查询、批量参数与 UI 操作。不要默认执行上游示例中的 Git 写操作。 |
| [Fruit Slice Radar 小项目](https://github.com/maowu/UnityMCP_GameDesignFlow)；[任务表](https://github.com/maowu/UnityMCP_GameDesignFlow/blob/main/docs/05-task-list.md)；[测试规格](https://github.com/maowu/UnityMCP_GameDesignFlow/blob/main/docs/04-test-spec.md) | 作者明确使用 Claude Code＋CoplayDev MCP；公开设计→任务→脚本／Prefab／UI→分阶段测试和截图流程，仓库存在 `Assets/Tests/EditMode` 与 `PlayMode`。任务表自行报告若干 PASS；本轮未运行，测试规格的人工验收清单仍未勾选，不能称已独立验收或已发布。作者保留美术／声音选择、手感／数值调整与变更审阅。 | 小任务做完回读状态、必要时运行并看图；AI 做实现与重复操作，人工继续选择资源、评审效果和调手感。客户端是 Claude，迁移到 Codex 的效果仍需实测。 |
| [CoplayDev CLI 示例](https://github.com/CoplayDev/unity-mcp/blob/beta/website/docs/guides/cli-examples.md) | 仓库提供 Prefab 修改、组件参数、UI 创建、精灵切片／序列动画、截图、测试与批量命令。该页主张用 CLI 调 HTTP server 减少重启重连；仍需其 MCP HTTP server，命令名为 `unity-mcp`。 | 参考“查找→批量操作→截图／测试”任务形态；不能把第三方 `unity-mcp` 命令当作本机官方 `unity` 命令，也不据此另装整套工具。 |
| [IvanMurzak 动画扩展](https://github.com/IvanMurzak/Unity-MCP/blob/main/extensions/Animation/README.md) | 作者公开 AnimationClip、曲线关键帧、Animator 参数／状态／过渡的示例；当前 README 说明扩展通过 RQL 模块工作，旧独立工具已改接口。属于工具作者示例。 | 参考按钮、奖励物、循环动作的“明确时间点＋属性值＋播放检查”表达；这是 Unity 动画编辑，不等于能生成 Spine 原工程。 |
| [Aura Autopilot](https://github.com/ramenvr/autopilot) | README 支持 Unity 6，并列出 Claude Code／Codex MCP 接入，包含探索、测试、动作验证和目标任务；需额外引擎包、agent service 和账号或 BYOK，属于另一套试玩系统，未独立实测。 | 仅作未来自动试玩参考，当前 TS 编辑器接入并不需要安装它；不能据此声称已可自动通过 TS 全流程。 |

**版本与使用反馈。** [官方 create-ui 技能](https://github.com/Unity-Technologies/skills/blob/main/skills/create-ui/SKILL.md)当前明确面向 `6000.7` 起，并要求先识别项目既有 UI 框架；TS Mac 的 `6000.3.29f1` 满足 CLI 接入不代表满足这份最新版技能的完整适用范围。后续应读 TS 已安装版本包文档，保留现有 uGUI 与业务绑定。当前本机版本与只读直连证据见 [[02-PROJECTS/TileScape/参考/快速定位与资源替换索引#Unity 与 Codex 接入定位|TS 接入实测]]。

[CoplayDev #1187](https://github.com/CoplayDev/unity-mcp/issues/1187)是 macOS／Codex／9.7.1 的 stdio 重连报错历史个案；issue 已关闭，报告者最后反馈 `9.7.3` 不再复现，不能推广为当前版本仍故障。实用启示是分别确认服务连通、目标实例与真正的游戏错误，勿将历史 transport 错误当作 TS 当前问题。

适合下一轮的小任务示例（仅建议，未执行）：“读取 MergeTwo 目标 Prefab 的 Image、RectTransform 与引用；先给出缺图与异常列表。按已确认映射替换指定资源，回读引用与布局，截图核对实际效果，保留业务绑定。”当前优先复用已连通的官方 CLI；只有明确缺少能力时再评估第三方扩展。

## 关联

- [[03-KNOWLEDGE/_MOC|通用知识 MOC]]
- [[01-DAILY/2026-11-02-win|本次调研日志]]
