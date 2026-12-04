# Piggy Kingdom客户端跳关适配

适用于已明确授权的本机调研模拟器。先从LG产品MOC进入：`02-PROJECTS/产品分析/PiggyKingdom/_MOC.md`，再读`资源路径索引.md`的人工关卡样本与回退。以下路径相对当前设备LG根目录解析，不能沿用另一设备绝对路径。

## 已验证的产品字段

| 对象 | 已核位置或规则 |
|---|---|
| 包名 | `com.olleyo.piggy.king.free` |
| 模拟器 | 专用名称“产品分析”；历史为实例1／ADB 16416，每次通过MuMuManager实时RPC和ADB复核 |
| 当前版本 | 按当次`dumpsys package`实读，不假定仍为2.7.3 |
| 私有存档 | 实际`dataDir`下`shared_prefs/com.olleyo.piggy.king.free.v2.playerprefs.xml` |
| 偏好节点 | `string name="UserInfo_FIXK"` |
| 解码 | XML节点取文本→URL解码→Base64→AES-CBC／PKCS7→UTF-8 JSON |
| 唯一人工改动 | JSON顶层整数`level`改成用户目标值，其他用户字段与其他偏好节点保留 |
| 配套备份 | 已有成功批次备份`shared_prefs`与`files/Databases`，不是全部应用或下载资源 |

加密材料保存在本机忽略区`06-PRODUCT-ASSETS/PiggyKingdom/2.7.3/04-ReverseEngineering/merge-fantasy/crypto-material-local.json`，文件含`key`与`iv`。只能把文件路径传给脚本，不打印其内容，不把真实密钥、原始用户JSON或完整偏好写进共享技能。该路径不存在时先核对同产品本机材料和既有解码工具，找不到再说明实际缺口。

## 版本与历史实证

| 版本 | 已验证跳关 | 本机批次，相对产品版本根目录 |
|---|---|---|
| 2.7.3／203 | 40→53 | `05-Runtime/20261125-level53/` |
| 2.7.3／203 | 80→106 | `05-Runtime/20261124-level106/` |
| 2.7.4／204 | 53→120 | `05-Runtime/20261201-level120/` |
| 2.7.4／204 | 120→204 | `05-Runtime/20261201-level204/` |

2.7.4已实际复用上述材料解码当前存档、只改level并回写，冷启动画面与保存回读均为120，金币6106／体力5／建造0不变。**不需要120关或103关的现成存档。** 这证明2.7.4这一采样格式兼容，不保证未来所有版本都兼容；未来版本先只读解码和结构核验，不能仅因版本号改变便拒绝或盲写。

2026-12-01写前画面为个人资料弹窗、背景53关，修改后首页显示120并出现救援引导；未点击引导、未打120关。其他对话此前对2.7.4未执行是历史状态，不能据此否定本次成功记录。目标只改主线，未强开Merge Joy或改变活动服务端分组。

同日后续 120→204 已完成。备份归档 140 个成员，仅改 level，写前摘要与写后权限、所有者、标签核验通过；冷启动首页显示 204，正常促保存后两次读取字节一致，回读为 level=204、gold=6106、energy=5、build=0。启动时继续服务条款提示，完成排行帮助引导并关闭 Team Chest 弹窗后返回首页，未进入 204 关对局。

## 本机补丁工具

脚本要求PowerShell 7.2+／可用.NET AES，不依赖Python加密包；当前Windows已实测。其他系统先核对`pwsh`，不可用时按既有解码器实现相同保护，不安装无关环境。以下占位符按现场解析：

```powershell
# 只读核对当前备份，输出必要摘要与源SHA256，不生成补丁
pwsh -NoProfile -File <skill>/scripts/patch-piggy-level.ps1 -Source <batch>/private-before/shared_prefs/com.olleyo.piggy.king.free.v2.playerprefs.xml -CryptoMaterialPath <local-material.json> -ReadOnly

# 只生成本机补丁；ExpectedLevel必须是本次刚读取的值
pwsh -NoProfile -File <skill>/scripts/patch-piggy-level.ps1 -Source <backup.xml> -CryptoMaterialPath <local-material.json> -ExpectedLevel 53 -TargetLevel 120 -Output <batch>/playerprefs-level120.xml

# 游戏启动并促保存后，使用新拉取的文件验证持久化
pwsh -NoProfile -File <skill>/scripts/patch-piggy-level.ps1 -Source <batch>/playerprefs-after-save.xml -CryptoMaterialPath <local-material.json> -ReadOnly
```

脚本不会写设备。设备端仍须按主技能核对停进程、写前SHA256及写后元数据／字节，再启动并读取新存档。解码旧备份或刚生成的补丁不能冒充启动后的保存验证。

## 回退

先停应用并备份回退时的新状态，再恢复该批次原偏好内容，保留所有者／权限／SELinux标签。恢复整份旧偏好会回退其中后续变化；无法撤销其他文件、资源下载或服务器状态。不要在正常验证成功后自动回退。
