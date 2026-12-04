---
title: TileMatch 火箭调参录像时序待评估
type: inbox-task
id: MT-ROCKET-REPLAY-TIMING-20261203
project: TileMatch
state: 待与程序评估
base_ref: tile/tile_rocketNew @ aab08828ef
created: 2026-12-03
tags: [TileMatch, 火箭牌, 回放, 编辑器]
---

# 火箭调参后的录像复现

**当前判断（2026-12-03）**　编辑器主要用来比较火箭手感，用户判断这项影响有限，本轮暂缓处理。后续与程序确认是否需要支持跨参数还原调试对局。

**已核对的行为**　一次攻击开始时取当时的飞行参数；波间额外等待在上一波结束时读取。录像保存 Lucky 概率与玩家操作时间，未保存当次飞行时长、连发间隔和波间等待。即使选中的目标相同，重新播放时的命中时刻仍可能不同。

**供评估的例子**　将主波单枚飞行调为 0.20 秒，命中 A 后立即点击刚露出的 B；再以默认 0.55 秒回放同一局，观察点击 B 时 A 是否已移除。重点比较棋盘状态和输入结果。这个例子来自代码分析，尚未实局复现。

源码定位（MT 客户端，提交 `aab08828ef`）：

- `RocketViewAction.DoAction / PlayWave / DestroyTarget` 读取飞行参数、等待并发布销毁。
- `TileMatchRecordController.SetDataBridgeInfo` 写入当局 Lucky 概率。
- `TileMatchGameRecordPlayer.TryPlayNextMove` 与 `TileMatchGameReconnector.TryExecuteNextMove` 按录像时间派发历史输入。

项目入口：[[02-PROJECTS/TileMatch/_MOC|TileMatch]]
