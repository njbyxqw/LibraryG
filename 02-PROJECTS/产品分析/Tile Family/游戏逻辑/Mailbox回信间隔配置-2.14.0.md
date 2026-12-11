---
title: TileFamily Mailbox回信间隔配置
date: 2026-12-09
type: analysis
status: current
tags: [产品分析, TileFamily, Mailbox, 配置]
---

# Mailbox回信间隔配置

## 已核配置

2.14.0／21400的2026-11-27配置快照中，`config_client_game.csv` 的默认值及 U0_0、U0_2、U1_0、U2_0 四列一致：

| 字段 | 值 | 原表含义 |
|---|---|---|
| `npc_letter_time_day` | 3 | NPC回信时机：天循环 |
| `npc_letter_time_level` | 25\|45\|65\|85 | NPC回信时机：关卡1\|关卡2\|关卡3\|… |
| `npc_letter_float_range` | 0\|0\|0 | NPC回信随机浮动范围 |
| `npc_letter_duration` | 30 | NPC回信最大间隔时间：天 |
| `npc_letter_switch` | F | NPC回信开关，F=关、T=开 |

因此，按表中“天循环”的配置回答，回信循环间隔是 **3天（72小时）**。`config_story_letter.csv` 的9个字段仅覆盖信件ID、场景、文案、图片、落款与奖励，没有逐封冷却字段；不能把30天的另一参数替代为常规循环值。

## 来源与验证边界

- 本机根：`D:/LibraryG/06-PRODUCT-ASSETS/TileFamily/`。
- 主证据：`2.14.0/05-Runtime/20261127-level120/decoded/InitConfig/RemoteCSV/Config/config_client_game.csv` 第453–459行；信件表为同目录 `config_story_letter.csv`，第1–3行为表头、类型及说明。
- 同批 `decoded/RemoteCSV/Config/Temp/config_client_game.csv` 对应行一致；Temp文件不代表运行已采用。
- 旧版对照：`2.12.0/05-Runtime/2026-11-04/decoded/initial-config/Config/config_client_game.csv` 第453–459行相同。
- 本次仅核对已有明文配置及表头，未追踪原生消费者，未新采设备。计时起点、关卡触发与天循环的优先关系、30天参数的具体执行分支，以及线上账号是否覆盖开关均未确认。不能据此声称当前账号一定每72小时收到一封信。

## 关联

- [[02-PROJECTS/产品分析/Tile Family/_MOC]]
- [[02-PROJECTS/产品分析/Tile Family/资源路径索引]]
