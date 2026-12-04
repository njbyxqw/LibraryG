---
title: TileMatch 编辑器试关回退一步方案
type: inbox-task
id: MT-TRIAL-UNDO-20261201
project: TileMatch
state: 方案
target: MT
next_owner: Codex
next_action: 在独立对话中核对操作边界和试关道具扣除，验证一次火箭三消的回退与重试
scope: Unity 编辑器试关，回到最近一次有效手动操作之前并交还控制权
related_knowledge:
  - 02-PROJECTS/TileMatch/_MOC.md
base_ref: tile/tile_rocketNew @ a3ed4ab908
worktree: /Users/dean/Downloads/meatloaf_client/client
created: 2026-12-01
updated: 2026-12-01
tags: [inbox, task, TileMatch, 编辑器]
---

# TileMatch 编辑器试关回退一步方案

## 用户确认的体验

在试关中撤销最后一次点牌或用道具，回到操作前，立即可以手动继续。典型场景是在槽里已有两张火箭时点第三张，等三消和连锁结束后点「回退一步」。第三张应回到原位，前两张仍在槽中，被击中的牌恢复；此时可调飞行参数，再亲手点同一张牌。用户希望直接看到恢复后的棋盘，免看此前的录像。

## 推荐方案

1. 在有效的手动输入入口标记操作前的录像位置。一次输入触发的自动转发点击、三消、火箭、后续连锁都归这一步。道具要覆盖整次使用，尤其要确认恢复／扣除事件与道具记录的先后。
2. 在试关内保留初始牌型、逻辑和表现随机种子、开局配置及本次操作之前的录像前缀。当前操作结算后，用已有重连快速推进机制在内存中重建该前缀。历史越长，恢复耗时可能越高。
3. 停在上次输入之前并恢复手动操作。保留火箭窗口正在试调的参数；重试或改走另一张牌后，以新输入继续记录历史。Lucky 概率属于开局录像数据；在同一局面强制切换普通／Lucky 是独立需求，待确认。

**备选。** 每步保存完整实盘快照可让恢复耗时更稳定，但需涵盖棋盘、槽位、元素状态、随机状态、DDA 及道具。另一条思路是逐个实现效果的逆操作，遇到连锁跨波销毁、揭牌和元素联动时，维护成本较高。建议先验证录像前缀方案，再依据关卡后段的实测耗时决定是否需要快照。

## 代码依据与边界

以下相对路径以 MT 的 `client/` 为根。2026-12-01 已静态核对，功能实现和 Unity 实测留待新对话。

| 入口 | 与回退相关的事实 |
|---|---|
| `Assets/Game/TileV2/Scripts/Config/Record/TileMatchGameRecord.cs`、`Scripts/GameCore/Logic/GameLogic/Services/EventDispatchService.cs`（后者同在 `Assets/Game/TileV2/`） | 录像有点击、道具、状态和 DDA 等多种事件；点击区分玩家意图和转发，同帧事件可凭 Index 排序。 |
| `Assets/Game/TileV2/Scripts/GameRecord/Module/TileMatchGameReconnector.cs`、`Assets/Game/TileV2/Scripts/GameRecord/TileMatchRecordController.Reconnector.cs` | `StartReconnect` 手动推进历史，`TryStartReconnect` 恢复正常控制。现有重连会在末尾额外推进等待表现结束；回退到指定输入前的精确停止条件仍需核验。首步前还可能是空前缀。 |
| `Assets/Game/TileV2/Scripts/UILogic/GameUILogic.cs`、`Assets/Game/TileV2/Scripts/UILogic/UIGamePanel/Prop/TilePropUseFlowService.cs` | 前者已有同场景重新初始化流程，可评估保留当前 Trial 数据；后者处理道具扣除，棋盘恢复与库存、统计需要分别核对。 |
| `Assets/Game/TileV2/Tests/Editor/DDAV3/DDAV3PlaybackTests.cs`、`Assets/Game/TileV2/Tests/Editor/DDAV3/DDAV3RecordOrderingTests.cs` | 可复用历史恢复、随机一致性及同帧顺序的测试思路。 |

## 接手续验

- [ ] 用固定开局完成一次火箭三消，记录槽位、牌 ID 和各波目标。回退重试时用相同参数，应得到相同棋盘结果；只改飞行参数后，应能在同一触发点观察新表现。
- [ ] 从第一步退回开局；连续回退后改走另一张牌，后续只沿新分支继续。
- [ ] 回退一次道具操作，确认可以再次试用，并检查重建过程中有无重复扣道具、重复写入库存或统计。
- [ ] 核对连续快点、动作仍在播、已胜负和复活时的可用边界。首版建议只在编辑器试关处于可操作状态且上一步已结算时开放；试关历史与常规重连存档须隔离。

来源为 2026-12-01「火箭牌｜new」对话中用户确认的场景和方案评估。项目入口为 [[02-PROJECTS/TileMatch/_MOC|TileMatch 知识库]]。
